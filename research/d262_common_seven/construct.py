"""Explicit common-seven constructions. No search, state cache or solver."""

from research.d259_small_return import core
from research.d261_exceptional_basis import basis
from .targets import SEVEN


require = core.require

# L3 maximum and the designated L4(2,1) are inserted independently.
LITERALS = {
    (3, 1): (("L2",8,9),("H3",7,0),("L6",9,6),("H4",4,2),("H2",0,8),("L5",6,4)),
    (5, 1): (("L2",6,7),("H4",5,3),("H3",1,8),("L5",11,9),("L6",7,4),("H2",10,0)),
    (7, 1): (("L2",12,13),("H3",11,0),("L5",13,11),("H2",9,3),("H4",1,9),("L6",7,4)),
    (3, 3): (("L2",10,11),("H3",9,0),("L6",11,8),("L4",6,5),("L4",3,2),("H2",0,10),("L5",8,6),("H4",4,4)),
    (5, 3): (("L2",12,13),("H3",11,0),("L5",13,11),("L4",9,8),("H2",6,6),("L4",4,3),("H4",1,9),("L6",7,4)),
    (9, 3): (("L2",16,17),("H3",15,0),("L6",17,14),("L5",12,10),("L4",8,7),("L4",5,4),("H2",7,9),("H4",6,8)),
}
BLOCK = (2, 0, 3, 1)


def demand(q, t, u):
    return dict.fromkeys(SEVEN, u) | {"L1": q, "L4": t}


def fill(q, t, exceptional, charge):
    width = q+t+7
    occupied = {i for _, i, _ in exceptional}
    require(len(occupied) == len(exceptional), "exceptional input collision")
    require(len({w for _, _, w in exceptional}) == len(exceptional), "exceptional output collision")
    require({width-2, width-1} <= occupied and occupied <= set(range(width)), "exact exceptional input domain")
    require({w for _, _, w in exceptional} == {0, 1} | {i+2 for i in occupied if i < width-2},
            "exact exceptional complementary outputs")
    rows = core.with_indices([*exceptional, *(("L1", i, i+2) for i in range(width) if i not in occupied)])
    require(basis.width_check(rows, charge) == demand(q, t, 1), "exact normalized host counts")
    charge(8*width)
    return rows


def ray(n, t, charge):
    require(type(n) is int and ((t == 1 and n >= 8) or (t == 3 and (n == 8 or n >= 11))),
            "director ray exact domain")
    m = 2*n
    exceptional = [("L4", 2, 1), ("L3", m, m), ("H2", m-2, 0), ("L6", m-1, m-4),
                   ("L2", m-6, m-5), ("L5", n-1, n-3), ("H4", n-5, n+1)]
    if t == 1:
        exceptional.append(("H3", m-7, 4))
    else:
        exceptional.extend([("L4", m-7, m-8), ("H3", m-10, 7), ("L4", 5, 4)])
    return fill(m-t-6, t, exceptional, charge)


def alternate_t3(n, charge):
    require(type(n) is int and n >= 10, "alternate ray exact domain")
    m = 2*n
    exceptional = [("L4", 2, 1), ("L3", m, m), ("L5", m-2, m-4), ("L6", m-6, m-9),
                   ("H3", m-11, 8), ("L2", 6, 7), ("L4", 5, 4), ("L4", m-1, m-2),
                   ("H4", m-4, 0), ("H2", n-2, n)]
    return fill(m-9, 3, exceptional, charge)


def literal(q, t, charge):
    if (q, t) == (11, 3):
        return alternate_t3(10, charge)
    body = LITERALS[q, t]
    return fill(q, t, [("L4", 2, 1), ("L3", q+t+6, q+t+6), *body], charge)


def balanced(v, charge):
    a = (v-1)//2
    old, i, w = basis.bank_seed(a-1, a-1, charge)
    count = basis.width_check(old, charge)
    n = 4*a
    g = 2*n
    rows = [(h, x+g*(x>=i), y+g*(y>=w), e) for h, x, y, e in old]
    require(sorted(BLOCK) == list(range(4)), "exact four-position block")
    for base in range(0, n, 4):
        for f, e in enumerate(BLOCK):
            h = core.SHIFT_TO_HOST[e-f]
            rows.append((h, i+base+e, w+base+f, count[h]))
            rows.append((h, i+g-1-base-f, w+g-1-base-e, count[h]+1))
            count[h] += 2
    cut = i+n, w+n
    core.verify(rows, *cut, charge, shared=True)
    require(basis.width_check(rows, charge) == demand(1, 1, v), "exact balanced common demand")
    charge(8*len(rows))
    return rows, cut


def supplied(q, t, u, charge):
    require(all(type(v) is int and v > 0 and v%2 for v in (q, t, u)), "odd common-seven profile")
    steps = 0
    balanced_source = []
    if q >= u:
        common = (u-1)//2
        q0 = q-u+1
        steps = min((q0-1)//2, (t-1)//4)
        left, exterior = q0-2*steps, t-4*steps
        if left == 1:
            unit, i, w = core.seed("unit", charge)
            rows = core.exterior(unit, i, w, exterior, charge)
            method = "unit"
        elif (left, exterior) in LITERALS or (left, exterior) == (11, 3):
            rows = literal(left, exterior, charge)
            method = "finite-literal"
        else:
            rows = ray((left+exterior+6)//2, exterior, charge)
            method = "director-ray"
    else:
        common = (q-1)//2
        v = u-q+1
        balanced_source, (i, w) = balanced(v, charge)
        rows = core.exterior(balanced_source, i, w, t, charge)
        method = "balanced"
    log = {"method": method, "balanced": balanced_source, "seed": rows, "joint": [], "common": []}
    for _ in range(steps):
        rows = basis.joint(rows, charge)
        log["joint"].append(rows)
    for _ in range(common):
        rows = core.neutral_small(rows, charge)
        log["common"].append(rows)
    require(basis.width_check(rows, charge) == demand(q, t, u), "exact common-seven final demands")
    return rows, log
