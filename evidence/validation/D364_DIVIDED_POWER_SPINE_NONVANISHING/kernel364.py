"""Exact grouped resource-mask evaluator and matched D364 traversal."""

from itertools import permutations
import json
from pathlib import Path

from compare364 import FLAGS, evaluate as compare
from fiber import verifier


UNIT = {(0, 0): 1}


def carryless(left, right):
    out = 0
    while left:
        bit = left & -left
        out ^= right << (bit.bit_length()-1)
        left ^= bit
    return out


class Algebra:
    def __init__(self, m, labels, weights, charge):
        self.m = m
        self.labels = labels
        self.weights = weights
        self.charge = charge
        self.resident = 0

    def xor(self, table, key, value, extra):
        old = table.get(key, 0)
        result = old ^ value
        self.charge(0, 16, self.resident + extra + len(table) + int(bool(result) and not old))
        if result:
            table[key] = result
        elif old:
            del table[key]

    def pool(self, a, quota, blocked_label=0, blocked_weight=0):
        """Choose increasing actual free labels and enforce both resources."""
        if quota == 0:
            return dict(UNIT)
        out = {}

        def choose(recurse, first, need, xmask, dmask, grade):
            if need == 0:
                self.xor(out, (xmask, dmask), 1 << grade, 0)
                return
            for x in range(first, self.m+1):
                self.charge(1, 32, self.resident+len(out))
                if self.m-x+1 < need:
                    break
                if x == a:
                    continue
                lx, ld = 1 << x, 1 << abs(x-a)
                if ((self.labels | blocked_label | xmask) & lx or
                        (self.weights | blocked_weight | dmask) & ld):
                    continue
                recurse(recurse, x+1, need-1, xmask | lx, dmask | ld, grade+int(a>0 and x>a))

        choose(choose, 1, quota, 0, 0, 0)
        return out

    def accumulate(self, left, right, out, extras):
        """Join two homogeneous levels into out with exact mask disjointness."""
        for (xl, dl), pl in left.items():
            for (xr, dr), pr in right.items():
                self.charge(1, 22, self.resident+extras+len(out))
                if xl & xr or dl & dr:
                    continue
                self.charge(0, 12+12*pl.bit_count(), self.resident+extras+len(out))
                self.xor(out, (xl | xr, dl | dr), carryless(pl, pr), extras)

    def group(self, a, quota, multiplicity):
        """Select each center coordinate at most once by descending transitions."""
        tables = [dict(UNIT)] + [{} for _ in range(multiplicity)]
        resident = self.resident
        for b in range(self.m+1):
            sizes = sum(map(len, tables))
            self.charge(1, 44, resident+sizes)
            if b == a:
                continue
            label, weight = 1 << b, 1 << abs(b-a)
            if self.labels & label or self.weights & weight:
                continue
            self.resident = resident+sizes
            pools = self.pool(b, quota, label, weight)
            # Insert the singleton center and its actual bridge on each support.
            words = {}
            for (x,w), mask in pools.items():
                self.xor(words,(x|label,w|weight),mask,len(pools))
            del pools
            self.resident = resident
            for count in range(multiplicity, 0, -1):
                extras = sum(len(table) for i, table in enumerate(tables) if i != count)+len(words)
                self.accumulate(tables[count-1], words, tables[count], extras)
            del words
        return tables[-1]


def evaluate(case, pin, charge):
    """Return projected grade bitmask, or None for an invalid duplicate edge pin."""
    path = case["path"]
    m = len(case["original"]["vertices"])-1
    if (len(pin)!=len(path) or len(set(pin))!=len(pin)
            or any(type(v) is not int or not 0<=v<=m for v in pin)):
        raise ValueError("D364 pin is not a normalized path injection")
    ds = [abs(x-y) for x,y in zip(pin,pin[1:])]
    charge(1, 50+20*len(pin), 0)
    if len(ds)!=len(set(ds)):
        return None
    reserved_labels = sum(1 << x for x in pin)
    reserved_weights = sum(1 << d for d in ds)
    algebra = Algebra(m, reserved_labels, reserved_weights, charge)
    coords = dict(zip(path,pin,strict=True))
    factors = []
    used = 0
    for u in path:
        if case["quotas"][u]:
            factors.append((case["quotas"][u], algebra.pool(coords[u],case["quotas"][u])))
            algebra.resident += len(factors[-1][1])
    for group in case["groups"]:
        r = group["quota"]
        g = len(group["centers"])
        factors.append(((1+r)*g,algebra.group(coords[group["parent"]],r,g)))
        algebra.resident += len(factors[-1][1])
    b = m+1-len(path)
    if sum(width for width,_ in factors)!=b:
        raise ArithmeticError("D364 wrong residual factor degree")
    if any(not table for _,table in factors):
        return 0
    factors.sort(key=lambda row:len(row[1]))
    top = ((1<<(m+1))-1)^reserved_labels, ((1<<(m+1))-2)^reserved_weights
    joined = dict(UNIT)
    for width,factor in factors:
        if used+width == b:
            value = 0
            for (x,w),pm in joined.items():
                charge(1, 24, algebra.resident+len(joined))
                qm = factor.get((top[0]^x,top[1]^w),0)
                if qm:
                    charge(0, 12+12*pm.bit_count(), algebra.resident+len(joined))
                    value ^= carryless(pm,qm)
            return value
        after={}
        algebra.accumulate(joined,factor,after,len(joined))
        joined=after
        used+=width
    if used != b:
        raise ArithmeticError("D364 wrong residual factor degree")
    return joined.get(top,0)


def encode(value):
    return (json.dumps(value,separators=(",",":"),sort_keys=True,ensure_ascii=True)+"\n").encode("ascii")


def certificate(case, witness, checker):
    h = witness["h"]
    labels = dict(h)
    pools = {u:[] for u in h}
    for x,u in zip(witness["free"],witness["word"],strict=True):
        pools[u].append(x)
    adj = {u:[] for u in h}
    for u,v in case["original"]["edges"]:
        if u in h and v not in h:
            adj[u].append(v)
        if v in h and u not in h:
            adj[v].append(u)
    for u in h:
        labels.update(zip(sorted(adj[u]),sorted(pools[u]),strict=True))
    reversed_labels = {case["reversal_map"][u]: x for u,x in labels.items()}
    if not checker.verify_certificate(case["original"],labels,case["original_sha256"])["valid"]:
        raise ArithmeticError("D364 unchanged checker rejected original")
    if not checker.verify_certificate(case["reversal"],reversed_labels,case["reversal_sha256"])["valid"]:
        raise ArithmeticError("D364 unchanged checker rejected reversal")
    grade = sum(int(h[u]>0 and x>h[u]) for x,u in zip(witness["free"],witness["word"],strict=True))
    if grade != witness["grade"]:
        raise ArithmeticError("D364 corrupt grade")
    return {**witness,"labels":labels,"reversal_labels":reversed_labels}


def retain_evidence(result, flag):
    first = result["first"]
    pairs = result["pairs"]
    if flag == "odd_and_aggregate_odd":
        return [first["odd"]]
    if flag == "odd_but_aggregate_even":
        return list(pairs["ungraded"])
    if flag == "graded_rescue":
        return [w for _,w in sorted(result["aggregate_grade_witnesses"].items())][:2]
    if flag == "graded_but_aggregate_zero":
        return list(pairs["grades"][min(pairs["grades"])])
    if flag == "positive_all_individual_graded_zero":
        return list(pairs["within_zero_polynomial"])
    return []


def traverse(case, out, charge):
    """Meter one primary and independent comparator per deterministic pin."""
    where=Path(out)
    checker=verifier()
    n=len(case["original"]["vertices"])
    visited=placements=admissible=retained=0
    categories={flag:0 for flag in FLAGS}
    with (where/"trace.jsonl").open("xb",buffering=0) as trace, \
            (where/"fibers.jsonl").open("xb",buffering=0) as fibers, \
            (where/"witnesses.jsonl").open("xb",buffering=0) as witnesses:
        for ordinal,pin in enumerate(permutations(range(n),len(case["path"])),1):
            charge(1,48+8*len(pin),0)
            primary=evaluate(case,pin,charge)

            def record(row):
                data=encode([ordinal,*row])
                charge(0,128+12*len(data),0)
                if len(data)>256:
                    raise ArithmeticError("D364 fiber encoding exceeds limit")
                fibers.write(data)

            literal=compare(case,pin,charge,record)
            if (primary is None)!=literal["invalid"] or (
                    primary is not None and primary!=literal["mask"]):
                error={"pin_ordinal":ordinal,"pin":pin,"primary":primary,
                       "comparator_mask":literal["mask"],"comparator_counts":literal["counts"]}
                with (where/"discrepancy.json").open("xb") as stream:
                    stream.write(encode(error))
                raise ArithmeticError("D364 primary/comparator disagreement")

            flags = literal["flags"]
            bits = sum(int(flags[name])<<i for i,name in enumerate(FLAGS))
            row = encode([ordinal,pin,literal["invalid"],literal["placements"],
                          literal["admissible"],literal["counts"],literal["mask"],bits])
            pending=[]
            for flag in FLAGS:
                if not flags[flag] or categories[flag]:
                    continue
                want=retain_evidence(literal,flag)
                if want:
                    charge(len(want),len(want)*(6500+240*n*n),0)
                    items=[certificate(case,w,checker) for w in want]
                    pending.append(encode({"pin_ordinal":ordinal,"pin":pin,"flag":flag,
                                           "aggregate_mask":literal["mask"],"items":items}))
            charge(0,200+12*(len(row)+sum(map(len,pending))),0)
            if len(row)>256 or any(len(data)>16384 for data in pending):
                raise ArithmeticError("D364 pin or witness encoding exceeds limit")
            trace.write(row)
            for data in pending:
                witnesses.write(data)
            for flag in FLAGS:
                categories[flag]+=int(flags[flag])
            visited+=1
            placements+=literal["placements"]
            admissible+=literal["admissible"]
            retained+=len(pending)
    if visited!=case["pins"] or placements!=case["placements"]:
        raise ArithmeticError("D364 normalized total misses issued roster")
    return {"pins_completed":visited,"placements":placements,"admissible":admissible,
            "witnesses":retained,"categories":categories}
