"""Verify durable V2 records without importing a search, registry, audit, or checker."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import sys


ROLE = (
    ("L1",), ("H1", "L9"),
    ("L2", "L3", "L4", "H2", "H3", "H4", "L5", "L6", "L7", "L8", "L12", "H5", "H6", "H7", "H8"),
    ("L10",),
)
SOURCE = {
    "L1": (5, 7), "L2": (7, 8), "L3": (10, 10), "L4": (2, 1), "L5": (8, 6),
    "L6": (3, 0), "L8": (9, 4), "H1": (0, 9), "H2": (6, 2), "H3": (4, 3), "H4": (1, 5),
}
PAIR_NAMES = dict(zip(((1, 1), (1, 3), (1, 5), (3, 3), (3, 5), (5, 5)), "ABCDEF", strict=True))
FOLD = {("s:0", "b:0:0"): ("s:1", "b:0:0"), ("s:3", "b:3:0"): ("s:2", "b:3:0")}


def read(path):
    return json.loads(path.read_bytes())


def digest(payload):
    return sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode()).hexdigest()


def placements_by_key():
    ledger = defaultdict(list)
    for low_high in product((1, 3, 5), repeat=8):
        if not {1, 5} <= set(low_high):
            continue
        low, high = low_high[:4], low_high[4:]
        key = "".join(sorted(PAIR_NAMES[tuple(sorted(pair))] for pair in zip(low, high, strict=True)))
        ledger[key].append((low, high))
    assert len(ledger) == 97 and sum(map(len, ledger.values())) == 6050
    return ledger


def original(profile):
    spine = [f"s:{s}" for s in range(4)]
    edges = list(zip(spine[:-1], spine[1:], strict=True))
    roles = {name: {"kind": "spine", "section": s} for s, name in enumerate(spine)}
    for s, section in enumerate(profile):
        for k, q in enumerate(section):
            parent = f"b:{s}:{k}"
            roles[parent] = {"kind": "branch", "section": s, "branch": k}
            edges.append((spine[s], parent))
            for t in range(q):
                leaf = f"l:{s}:{k}:{t}"
                roles[leaf] = {"kind": "leaf", "section": s, "branch": k, "leaf": t}
                edges.append((parent, leaf))
    graph_only = {"vertices": sorted(roles), "edges": sorted(sorted(edge) for edge in edges),
                  "spine": spine, "roles": roles, "profile": profile}
    return edges, graph_only


def reverse_name(name):
    first, section, *rest = name.split(":")
    return ":".join((first, str(3 - int(section)), *rest))


def verify_positive(placement, witness, cert):
    lo, hi = placement
    profile = [[lo[0]], [hi[0], 1], [*lo[1:], *hi[1:], *([1] * 9)], [1]]
    n = (sum(lo) + sum(hi)) // 2
    F, m = 11 + 2*n, 33 + 2*n
    assert cert["profile"] == profile and cert["m"] == m
    inputs = {0: (set(range(n)) - {2}) | {n + 2}, 1: set(range(-2, n - 2))}
    outputs = {0: (set(range(n - 4)) - {1}) | {n - 3}, 1: set(range(-2, n + 2))}
    center = lambda host, m: int(host[1:]) if host[0] == "L" else m - int(host[1:])
    demand = Counter({f"L{k}": q for k, q in enumerate(lo, 1)})
    demand.update({f"H{k}": q for k, q in enumerate(hi, 1)})
    demand["L3"] -= 1
    demand["L4"] -= 1
    demand["L7"] = demand["L8"] = 1
    count = Counter()
    normalized = []
    for host, lane, x, dest, y in witness:
        assert (type(host) is str and all(type(z) is int for z in (lane, x, dest, y))
                and host in demand and lane in inputs and dest in outputs)
        inputs[lane].remove(x)
        outputs[dest].remove(y)
        i = x if lane == 0 else F - 4 - x
        w = y if dest == 0 else F - 4 - y
        assert (lane == dest) == host.startswith("L")
        assert abs(13 + i - center(host, m)) == 10 + w
        normalized.append((host, i, w))
        count[host] += 1
    assert all(not v for v in (*inputs.values(), *outputs.values()))
    assert count == demand and len(normalized) == 2*n
    cuts = {int(k): c for k, c in cert["growth_cuts"].items()}
    wanted = {k for k, (a,b) in enumerate(zip(lo, hi, strict=True), 1) if max(a,b) == 5}
    assert set(cuts) == wanted
    for k,c in cuts.items():
        assert type(c) is int and 3 <= c <= n - 4
        # Across a cut, compare the actual assignments whose other endpoint is across the cut.
        future = {(dest, y) for _,_,x,dest,y in witness if x < c <= y}
        earlier = {(dest, y) for _,_,x,dest,y in witness if y < c <= x}
        displacement = 3-k
        size = abs(displacement)
        forward_lane = int(displacement < 0)
        assert future == {(forward_lane, c + j) for j in range(size)}
        assert earlier == {(1-forward_lane, c - j) for j in range(1,size + 1)}

    for host, (i,w) in SOURCE.items():
        assert abs(9 + i - center(host, 25)) == 6 + w
        if host not in {"L3","L4"}:
            normalized.append((host[0] + str(int(host[1:]) + 4), i+n, w+n-4))
    normalized.extend((("L3", F-1,F-1), ("L4",2,1)))
    assert sorted(i for _,i,_ in normalized) == sorted(w for _,_,w in normalized) == list(range(F))
    assert count["L7"] == count["L8"] == 1
    by_role = defaultdict(list)
    for host,i,w in normalized:
        assert abs(13+i - center(host,m)) == 10+w
        by_role[host].append(i+13)
    labels = {f"s:{s}": value for s,value in enumerate((m-9,0,m,11))}
    for s, (roles, quotas) in enumerate(zip(ROLE,profile,strict=True)):
        for k,(host,q) in enumerate(zip(roles,quotas,strict=True)):
            assert len(by_role[host]) == q
            labels[f"b:{s}:{k}"] = center(host,m)
            for t,z in enumerate(sorted(by_role[host])):
                labels[f"l:{s}:{k}:{t}"] = z
    assert labels == cert["labels"] and set(by_role) == {host for rs in ROLE for host in rs}
    reverse = {reverse_name(name): value for name,value in labels.items()}

    digests, graph_only = [], []
    for p,l in ((profile,labels),(profile[::-1],reverse)):
        edges, graph = original(p)
        assert len(edges) == m and set(l) == set(graph["vertices"]) and sorted(l.values()) == list(range(m+1))
        folded = [FOLD.get(edge,edge) for edge in edges]
        assert set(FOLD) <= set(edges)
        folded_change = [abs(l[a]-l[b]) for a,b in FOLD.values()]
        original_change = [abs(l[a]-l[b]) for a,b in FOLD]
        assert sorted(folded_change) == [1,m-10] and folded_change == original_change[::-1]
        for incidence in (edges,folded):
            assert sorted(abs(l[a]-l[b]) for a,b in incidence) == list(range(1,m+1))
            digests.append(digest({"edges": incidence, "labels": l}))
        graph_only.append(digest(graph))
    assert digests == cert["graph_and_label_digests"]
    # These equal the two unchanged checker-return graph identities in the durable audit.
    assert graph_only == cert["protected_original_digests"]
    return {"residual_rows": 2*n, "full_rows": F, "marked_cuts": len(cuts),
            "edge_differences": 4*m, "whole_type_growth_ready": True}


def compare_identity(row, key, rank, values):
    assert row["key_index"] == key and row["placement_index"] == rank
    assert tuple(map(tuple, row["placement"])) == values


def main(run, registration):
    reg = read(registration)
    ledger = placements_by_key()
    keys = reg["residual"]
    assert (len(keys), sum(len(ledger[k]) for k in keys)) == (30, 2136)
    records = {path.name: read(path) for path in run.iterdir() if path.is_file() and path.suffix == ".json"}
    primary_pattern = re.compile(r"key-(\d{3})-placement-(\d{3})-(primary|audit)\.json")
    attempts = defaultdict(dict)
    for name in records:
        match = primary_pattern.fullmatch(name)
        if match:
            i, j, phase = match.groups()
            attempts[int(i), int(j)][phase] = records[name]
        else:
            assert name in {"session.json","summary.json"} or re.fullmatch(r"key-\d{3}\.json",name), name
    durable_pairs = set(attempts)
    positions = Counter()
    cap_reasons = Counter()
    positives = {}
    total = Counter()
    per_key = []
    for i,key in enumerate(keys):
        states = Counter()
        table = []
        for j, placement in enumerate(ledger[key]):
            record = attempts.pop((i,j), {})
            primary, audit = record.get("primary"), record.get("audit")
            if not primary:
                assert not audit
                disposition = "NO_DURABLE_OBSERVATION"
            else:
                compare_identity(primary, i, j, placement)
                if audit:
                    compare_identity(audit, i, j, placement)
                    end, start = audit["status"], primary["status"]
                    if end == "VERIFIED_POSITIVE":
                        assert start == "WITNESS_PENDING_AUDIT" and key not in positives
                        measure = verify_positive(placement, primary["rows"], audit["certificate"])
                        total.update({k:v for k,v in measure.items() if type(v) is int})
                        positives[key] = {"placement_index":j, "placement":placement, **measure}
                        disposition = end
                    elif end == "CORROBORATED_EXCLUSION":
                        assert start == "EXHAUSTION_PENDING_AUDIT"
                        disposition = end
                    elif end == "INCOMPLETE":
                        assert start == "EXHAUSTION_PENDING_AUDIT"
                        disposition = "AUDIT_INCOMPLETE"
                    elif end in {"REJECTED","CONTRADICTION"}:
                        disposition = end
                    else:
                        raise ValueError(end)
                else:
                    assert primary["status"] in {"INCOMPLETE","EXHAUSTION_PENDING_AUDIT","WITNESS_PENDING_AUDIT"}
                    disposition = "PRIMARY_INCOMPLETE" if primary["status"] == "INCOMPLETE" else primary["status"]
                    if disposition == "PRIMARY_INCOMPLETE":
                        cap_reasons[primary["reason"]] += 1
            states[disposition] += 1
            table.append(disposition)
        positions.update(states)
        missing = states["NO_DURABLE_OBSERVATION"]
        assert (not missing) or table[-missing:] == ["NO_DURABLE_OBSERVATION"] * missing
        if key in positives:
            assert positives[key]["placement_index"] == len(table) - missing - 1
            result = "COVERED"
        elif states["CORROBORATED_EXCLUSION"] == len(table):
            result = "ARCHITECTURE_EXCLUDED"
        else:
            result = "UNRESOLVED"
        ag = records.get(f"key-{i:03d}.json")
        if ag:
            assert (ag["aggregate"],ag["placement_count"],ag["disposition"]) == (key,len(table),result)
            assert ag["positive_placement_index"] == (positives[key]["placement_index"] if key in positives else None)
            translation = {"PRIMARY_INCOMPLETE":"UNRESOLVED", "AUDIT_INCOMPLETE":"UNRESOLVED"}
            assert ag["statuses"] == [translation.get(s,s) for s in table[:len(table)-missing]]
        per_key.append({"key":key,"registered":len(table),"disposition":result,
                        "recorded_aggregate_summary":bool(ag),"placement_status_counts":dict(states),
                        "durable_placement_statuses": table[:len(table)-missing]})
    assert not attempts
    assert sum(positions.values()) == 2136
    groups = dict(Counter(obj["disposition"] for obj in per_key))
    summary = records.get("summary.json")
    expected_schedule = [(i,j) for j in range(max(len(ledger[k]) for k in keys))
                         for i,k in enumerate(keys)
                         if j < len(ledger[k]) and (k not in positives or j <= positives[k]["placement_index"])]
    assert durable_pairs == set(expected_schedule[:len(durable_pairs)])
    first_absent = (None if len(durable_pairs) == len(expected_schedule)
                    else expected_schedule[len(durable_pairs)])
    interrupted = None
    if summary and summary["stop_reason"] == "SHARED_NODES":
        assert first_absent is not None
        prefix = expected_schedule[:len(durable_pairs)]
        final_positive = max(prefix.index((i,row["placement_index"])) for i,k in enumerate(keys)
                             if (row := positives.get(k)) is not None)
        i,j = prefix[final_positive]
        last_audit = records[f"key-{i:03d}-placement-{j:03d}-audit.json"]
        last_total = last_audit["counters"]["nodes"]["primary"]
        subsequent = prefix[final_positive+1:]
        assert all(records[f"key-{i:03d}-placement-{j:03d}-primary.json"]["reason"]
                   == "PRIMARY_PLACEMENT_NODES" for i,j in subsequent)
        nodes = summary["counters_before_summary"]["nodes"]
        assert nodes == {"primary":reg["max_all_nodes"]}
        tail = nodes["primary"] - last_total - len(subsequent)*reg["max_primary_nodes_per_placement"]
        assert 0 < tail < reg["max_primary_nodes_per_placement"]
        i,j = first_absent
        interrupted = {"key":keys[i],"key_index":i,"placement_index":j,"placement":ledger[keys[i]][j],
                       "inferred_primary_charges":tail,"last_positive_cumulative_primary":last_total,
                       "intervening_durable_primary_caps":len(subsequent)}
    return {"run_id":reg["run_id"],"run_record_count":len(records), "aggregate_counts":groups,
            "primary_incomplete_reasons":dict(cap_reasons),"first_absent_scheduled_placement":first_absent,
            "interrupted_without_durable_placement_record":interrupted,
            "unvisited_after_charge_reconciliation":positions["NO_DURABLE_OBSERVATION"] - int(interrupted is not None),
            "placement_counts":dict(positions),"arithmetic_totals":dict(total),
            "positives":positives,"per_key":per_key,"driver_summary":summary}


if __name__ == "__main__":
    print(json.dumps(main(*(Path(a) for a in sys.argv[1:])),indent=2,sort_keys=True))
