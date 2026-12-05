"""Frozen D350 unions, exact query roster and independent literal evaluation."""
from math import factorial
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent / "D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE"
NATIVE = HERE.parent / "D337_CORE_FIBER_REPAIR"
sys.path[:0] = [str(HERE), str(PREVIOUS), str(NATIVE), str(PREVIOUS / "RECOVERY_2")]

from fiber import read, record, require, sha
from regions350 import PORTFOLIO, QUOTAS, SECTORS, admitted, uncovered
from threshold350 import from_json


def compact(raw, free):
    if type(raw) is bool:
        return raw
    kind = raw[0]
    if kind in ("and", "or"):
        return kind, tuple(compact(k, free) for k in raw[1])
    if kind == "not":
        return kind, compact(raw[1], free)
    return (*raw[:-2], tuple(raw[-2][i] for i in free), raw[-1])


def truth(node, coords):
    if type(node) is bool:
        return node
    operator = node[0]
    if operator == "not":
        return not truth(node[1], coords)
    if operator == "and":
        return all(truth(n, coords) for n in node[1])
    if operator == "or":
        return any(truth(n, coords) for n in node[1])
    c, b = node[-2:]
    value = b + sum(a*z for a,z in zip(c, coords, strict=True))
    if operator == "ge":
        return value >= 0
    require(operator == "div" and type(node[1]) is int and node[1] >= 1, "BAD_MODULUS")
    return value % node[1] == 0


def stats(node, k):
    unique = set()
    def descend(row):
        if row in unique:
            return
        unique.add(row)
        if type(row) is bool:
            return
        if row[0] == "not":
            descend(row[1])
        elif row[0] in ("and", "or"):
            for child in row[1]:
                descend(child)
    descend(node)
    atoms = [r for r in unique if type(r) is not bool and r[0] in ("ge", "div")]
    I = sum(r[0] == "ge" for r in atoms)
    J = len(atoms)-I
    H = max([1]+[a for r in atoms for a in
                 (abs(r[-1])+1, *(abs(x) for x in r[-2]), r[1] if r[0] == "div" else 1)])
    v = k+I+4*J+1
    R = min(I+2*J,v)
    return {"input_nodes": len(unique), "inequalities": I, "divisibilities": J,
            "free_coordinates": k, "v": v, "R": R, "H": H,
            "proved_bound_bit_length": (v*factorial(R)*H**R).bit_length()}


def rows():
    initial_file = PREVIOUS / "PORTFOLIO.json"
    final_file = PREVIOUS / "FINAL_SUFFICIENT_UNIONS.json"
    initial, final = read(initial_file), read(final_file)
    require(initial["ordered_keys"] == list(PORTFOLIO) and
            [r["skeleton"] for r in final["portfolio"]] == list(PORTFOLIO), "WRONG_ROSTER")
    output, canonical = [], {}
    for role in ("initial","final"):
        for name, edges in PORTFOLIO.items():
            group = initial["skeletons"][name]
            require(group["edges"] == [list(e) for e in edges] and group["quota"] == QUOTAS[name] and
                    [tuple(s) for s in group["sectors"]] == list(SECTORS[name]), "NAMED_ROSTER_CHANGED")
            last = next(r for r in final["portfolio"] if r["skeleton"] == name)
            require(last["union"][:len(group["initial"])] == group["initial"], "INITIAL_UNION_CHANGED")
            src = group["initial"] if role == "initial" else last["union"]
            for index, unit in enumerate(SECTORS[name], 1):
                query = uncovered(name, unit, [from_json(item["formula"]) for item in src])
                if role == "final":
                    expected = last["uncovered_by_sector"][index-1]
                    require(tuple(expected["unit_slots"]) == unit and
                            from_json(expected["formula"]) == query, "FINAL_QUERY_DRIFT")
                free = tuple(i for i in range(len(edges)) if i not in unit)
                raw = compact(query, free)
                key = f"{role}-{name}-{index}"
                same = canonical.setdefault((name,unit,raw), key)
                output.append({"id": key, "same_as": same, "role": role, "skeleton":name,
                               "sector":unit, "free":free, "formula":raw,
                               "full_normalized_formula":query,
                               "union_source_count":len(src), "sizes":stats(raw,len(free))})
    require(len(output) == 42, "QUERY_COUNT_CHANGED")
    return {"portfolio_sha256":sha(initial_file), "final_unions_sha256":sha(final_file),
            "queries":output, "name_rule":initial["name_rule"]}


def verified_vector(row, witness):
    free = tuple(row["free"])
    name = row["skeleton"]
    dim = len(PORTFOLIO[name])
    require(type(witness) in (list,tuple) and len(witness) == len(free) and
            all(type(x) is int and x >= 0 for x in witness), "INVALID_NONNEGATIVE_WITNESS")
    x = [0]*dim
    for i, value in zip(free,witness,strict=True):
        x[i] = value
    lengths = [t+1 for t in x]
    first = read(PREVIOUS/"PORTFOLIO.json")["skeletons"][name]["initial"]
    last = next(a["union"] for a in read(PREVIOUS/"FINAL_SUFFICIENT_UNIONS.json")["portfolio"]
                if a["skeleton"] == name)
    union = first if row["role"] == "initial" else last
    require(admitted(name,lengths) and all(lengths[i] == 1 for i in row["sector"]) and
            truth(row["full_normalized_formula"], x) and
            not any(truth(item["formula"], x) for item in union), "LITERAL_ORIGINAL_QUERY_REJECTED_WITNESS")
    return lengths


def cell_aux(node, coords, branch):
    """Construct local equality witnesses for the recorded truth, or reject it."""
    require(type(branch) is bool and type(node) is not bool, "BAD_TRUTH_CELL")
    require(truth(node, coords) == branch, "INCORRECT_TRUTH_CELL")
    a, b = node[-2:]
    value = sum(i*j for i,j in zip(a,coords,strict=True))
    if node[0] == "ge":
        s = value+b if branch else -value-b-1
        require(s >= 0 and ((value-s == -b) if branch else (-value-s == b+1)), "BAD_INEQUALITY_ROW")
        return (s,)
    d = node[1]
    q,u = divmod(value+b,d)
    plus,minus = max(q,0),max(-q,0)
    if branch:
        require(value-d*(plus-minus) == -b, "BAD_DIVISIBILITY_ROW")
        return plus,minus
    r,t = u-1,d-1-u
    require(r >= 0 and t >= 0 and r+t == d-2 and value-d*(plus-minus)-r == 1-b, "BAD_RESIDUE_ROW")
    return plus,minus,r,t
