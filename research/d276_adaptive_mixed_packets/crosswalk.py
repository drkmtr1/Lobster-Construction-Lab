"""Constructive growth only. No generation of an unknown packet row cover."""

from collections import Counter, deque
from itertools import product
from pathlib import Path

from research.d276_adaptive_mixed_packets import catalog as c

ARCHIVE = Path("evidence/validation/D275_MIXED_PACKETS")
HARD = (("L1","LL",0,2), ("H2","LU",1,0), ("L4","UU",-2,-1), ("L2","UU",-1,-2),
        ("H3","UL",0,0), ("H1","UL",1,3), ("H1","UL",2,4),
        ("H1","LU",3,1), ("L2","UU",3,2), ("H3","LU",4,4), ("L2","UU",4,3),
        ("H3","LU",5,5), ("L4","UU",5,6), ("L2","LL",6,7), ("H3","LU",7,7),
        ("H4","LU",8,9), ("L7","LL",9,5), ("H1","LU",12,10), ("L8","UU",6,11), ("L4","UU",7,8))

HARD_ODD = (
    ("H3","LU",0,0), ("L1","LL",1,3), ("H1","UL",-2,0), ("L2","UU",-1,-2),
    ("L2","UU",0,-1), ("H2","UL",1,2), ("H1","UL",2,4), *HARD[7:13],
    ("H4","LU",6,7), ("H4","LU",7,8), ("H4","LU",8,9), ("L7","LL",9,5),
    ("H1","LU",12,10), ("L8","UU",6,11), ("H3","UL",7,7))


def hard_seeds():
    switches = (
        ({("H1","LU",3,1), ("L2","UU",3,2)}, (("H2","LU",3,2), ("L1","UU",3,1))),
        ({("H3","LU",5,5), ("L4","UU",5,6)}, (("H4","LU",5,6), ("L3","UU",5,5))),
    )
    for bits in product((0,1),repeat=2):
        rows = HARD
        for bit, (old, new) in zip(bits,switches,strict=True):
            if bit:
                c.require(old <= set(rows), "exact literal two-row replacement")
                rows = tuple(row for row in rows if row not in old) + new
        yield rows, ("D276-hand-four-mark-14", bits)


def extend_four(meter):
    # Both hand seeds and their two-row switches cover all five choices
    # for the number of even-enlarged pairs among four mixed pairs.
    seeds = list(hard_seeds())
    changed = {("H1","LU",3,1), ("L2","UU",3,2)}
    seeds += [(HARD_ODD, ("D276-hand-four-mark-odd",)),
              (tuple(row for row in HARD_ODD if row not in changed)+(
                  ("H2","LU",3,2), ("L1","UU",3,1)), ("D276-hand-four-mark-odd", "switch"))]
    alternate = tuple(row for row in HARD if row not in changed) + (
        ("H2","LU",3,2), ("L1","UU",3,1))
    alternate = tuple(row for row in alternate if row not in {("L4","UU",-2,-1),("H3","UL",0,0)}) + (
        ("H1","UL",-2,0), ("L2","UU",0,-1))
    seeds.append((alternate, ("D276-hand-four-mark-homogeneous-pairs",)))
    result = four_closure(seeds,meter)
    c.require(len(result["physical"])==22,"14 all-mixed and eight homogeneous-pair four-mark patterns")
    return result


def extend_four_mixed_homogeneous(meter):
    wanted = {("H1","LU",3,1), ("L2","UU",3,2)}
    hybrid = HARD_ODD[:7] + tuple(row for row in HARD[7:] if row not in wanted) + (
        ("H2","LU",3,2), ("L1","UU",3,1))
    prefix = (("L3","LL",0,0), ("L1","LL",1,3), ("H1","UL",0,2), ("H1","UL",2,4),
              ("L4","UU",-2,-1), ("L2","UU",-1,-2), ("L2","UU",1,0))
    centre = (("H1","LU",3,1), ("L2","UU",3,2), ("H2","LU",4,3), ("L3","UU",4,4),
              ("H4","LU",5,6), ("L3","UU",5,5))
    even = prefix + centre + HARD_ODD[13:]
    odd = tuple(row for row in even if row not in {("L3","LL",0,0),("H1","UL",0,2)}) + (
        ("L1","LL",0,2), ("H3","UL",0,0))
    result = four_closure([(rows,("D276-hand-four-mark-OO-EE-OE-OE", kind))
                           for rows,kind in ((hybrid,"mixed"),(even,"even"),(odd,"odd"))],meter)
    c.require(len(result["physical"])==23,"23 four-mark OO EE OE OE patterns")
    return result


def extend_four_six_even(meter):
    middle = (("H2","LU",3,2), ("L1","UU",3,1), ("H2","LU",4,3), ("L3","UU",4,4),
              ("H4","LU",5,6), ("L3","UU",5,5))
    tail = (("L1","LL",6,8), ("H4","LU",7,8), ("H4","LU",8,9), ("L7","LL",9,5),
            ("H3","LU",10,10), ("H2","LU",13,12), ("L8","UU",6,11), ("H4","UL",7,6), ("L2","UU",8,7))
    result = four_closure([(HARD[:7]+middle+tail,("D276-hand-four-mark-six-even",))],meter)
    c.require(len(result["physical"])==8,"eight six-even four-mark patterns via the odd-endpoint pair")
    return result


def four_closure(seeds,meter):
    supplied = {}
    for base, trace in seeds:
        q = c.packet.check(base, meter.charge)
        marks = c.true_marks(base, meter.charge)
        c.require(set(marks) == {-1,0,1,2}, "complete four-mark literal")
        sites = [h for h,v in zip(c.HOSTS,q,strict=True) if v<3]
        for mask in range((1<<len(sites))-1):
            rows, path = base, trace
            for j,h in enumerate(sites):
                if mask & (1<<j):
                    s = 3-int(h[1:])
                    at = c.packet.marks(rows,meter.charge)[s]
                    rows = c.packet.splice(rows,at,c.packet.loop(h),meter.charge)
                    path = (*path,("loop",h,s,at))
            q2 = c.packet.quotas(rows)
            key = c.physical(q2)
            if key not in supplied:
                verified = c.true_marks(rows,meter.charge)
                c.require(set(verified) == {-1,0,1,2}, "four independently retained marks")
                supplied[key] = {"quota":q2,"rows":rows,"marks":verified,"trace":path,
                                 "required":list(c.required(q2))}
    return {"schema":"lcl.d276.constructive-four.v1","physical":supplied}


def archive_seeds(meter):
    receipt, _, _ = meter.read(ARCHIVE/"science-001/receipt.json",
                              "454b10d0e47fc0bae0a120a6d5c83d116d63776a95c23fc2ec3aa53b9ecae866")
    records = receipt["records"]
    count = 0
    for name, seal in records.items():
        row, _, size = meter.read(ARCHIVE/"science-001/cases"/(name+".json"), seal["sha256"])
        c.require(size == seal["bytes"], "accepted archived byte length")
        if not row.get("certificate"):
            continue
        original = row["certificate"]
        rows = tuple(map(tuple, original["reflected"]))
        c.packet.check(rows, meter.charge)
        marks = c.true_marks(rows, meter.charge)
        c.require({s: min(at) for s, at in marks.items()} == {int(s): at for s, at in original["marks"].items()},
                  "independently recovered complete set of true marks")
        count += 1
        yield rows, ("D275:"+name,)
    c.require(count == 120, "all 120 archived positive donors")


def nonuniform(rows):
    """Replay the exact width-six boundary repair on any meeting the identity."""
    if len(rows) != 12:
        return
    _, outs = c.packet.palettes(6)
    prior = {p for p in outs if p[1] < 3}
    used = {(tag[1], y) for _, tag, x, y in rows if x < 3}
    translated = c.packet.translated(rows, 3, 1)
    if used == prior | {("U", 3)}:
        for h in ("L4", "H4"):
            yield translated + tuple((k, tag, x+3, y+3) for k,tag,x,y in c.packet.loop(h)), ("boundary", h)
        if ("L4","UU",2,3) in rows:
            yield tuple(r for r in translated if r != ("L4","UU",2,3)) + (
                ("H3","UL",2,2), ("H3","LU",3,3), ("L4","UU",3,4)), ("boundary-neutral", "U3")
    if used == prior | {("L", 3)} and ("H2","UL",2,3) in rows:
        yield tuple(r for r in translated if r != ("H2","UL",2,3)) + (
            ("H3","UL",2,2), ("H2","UL",3,4), ("H3","LU",3,3)), ("boundary-neutral", "L3")


def bridge_two(a, b):
    lower = tuple((f"{tag}{3-s}", "LL" if tag == "L" else "UL", x, x+s)
                  for x, shifts in enumerate(((a,b),(b,a))) for tag,s in zip("LH",shifts,strict=True))
    upper = tuple((h, "UU" if tag == "LL" else "LU", 3-x, 3-y) for h,tag,x,y in lower)
    block = lower + upper
    if a > b:
        return tuple((h, tag, x+2 if x<2 else x-2, y+2 if x<2 else y-2)
                     for h,tag,x,y in bridge_two(b,a))
    return block


def templates(marks):
    for s in marks:
        for kind in "LH":
            host = f"{kind}{3-s}"
            yield s, c.packet.loop(host), ("loop", host, s)
        for target in (s-1, s+1):
            if target not in (-1,0,1,2):
                continue
            for first, second in (("L","H"),("H","L")):
                a,b = f"{first}{3-s}", f"{second}{3-target}"
                yield s, c.packet.excursion(a,b,descending=target<s), ("edge", a, b, s, target)
        for target in (s-2,s+2):
            if target in (-1,0,1,2):
                yield s, bridge_two(s,target), ("gap-two", s, target)


def prepare(meter):
    by_type = c.placements()
    permitted = {q for qs in by_type.values() for q in qs}
    states = set()
    final = {}
    queue = deque()

    def retain(rows, trace, premarks=None):
        q = c.packet.quotas(rows)
        if q not in permitted:
            return
        key = c.physical(q)
        # The predicted marks are proved by the construction. Recompute the
        # complete realized set only if this path can improve the crosswalk.
        if premarks is not None and any((q, frozenset(premarks) | more) in states
                                        for more in SUBSETS):
            return
        c.packet.check(rows, meter.charge, q)
        marks = c.true_marks(rows, meter.charge)
        c.require(premarks is None or premarks <= marks.keys(), "preserved actual marks")
        state = (q, frozenset(marks))
        if state in states:
            return
        states.add(state)
        required = set(c.required(q))
        if key not in final and required <= marks.keys():
            final[key] = {"quota": q, "rows": rows, "marks": marks, "trace": trace,
                          "required": sorted(required)}
        queue.append((rows, q, marks, trace))

    for rows, trace in archive_seeds(meter):
        retain(rows, trace)
    for rows, trace in hard_seeds():
        retain(rows, trace)
    while queue:
        rows,q,marks,trace = queue.popleft()
        for grown, detail in nonuniform(rows):
            meter.charge()
            retain(grown, (*trace, detail))
        for s,block,detail in templates(marks):
            meter.charge()
            increment = Counter(h for h,*_ in block)
            target = tuple(v+increment[h] for h,v in zip(c.HOSTS,q,strict=True))
            if target not in permitted:
                continue
            expected = set(marks)
            if detail[0] in ("edge","gap-two"):
                expected.add(detail[-1])
            if any((target, frozenset(expected)|more) in states for more in SUBSETS):
                continue
            cut = min(marks[s])
            result = c.packet.splice(rows, cut, block, meter.charge)
            retain(result, (*trace, (*detail,cut)), expected)
    return {"schema": "lcl.d276.constructive.v1", "physical": final, "states_retained": len(states),
            "upstream_positives": 120, "hand_operand": c.physical(c.packet.quotas(HARD)),
            "scope": "constructive subset only"}


SUBSETS = tuple(frozenset(s for s,inc in zip((-1,0,1,2), selection, strict=True) if inc)
                for selection in product((False,True),repeat=4))
