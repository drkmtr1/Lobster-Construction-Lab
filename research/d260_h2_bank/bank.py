"""Construct the closed-prefix H2 sources and exact skew transports."""

from collections import Counter

from research.d259_small_return import core


PREFIX = (
    ("LL", "L4", 2, 1), ("LL", "L2", 1, 2),
    ("LU", "H2", 0, 2), ("UL", "H2", 2, 0),
    ("UU", "L3", 0, 0), ("UU", "L3", 1, 1),
)
TAIL = (("UU", "L1", 2, 0), ("UU", "L5", 0, 2), ("UU", "L3", 1, 1))
HOSTS = frozenset(("L1", "L2", "L3", "L4", "L5", "L6", "H2", "H3", "H4"))
SHIFT_HOST = {-3: "L1", -2: "L2", 1: "L5", 2: "L6"}
require = core.require


def demands(rows):
    return Counter(h for h, *_ in rows)


def tagged_check(rows, inputs, outputs):
    require(Counter((tag[0], x) for tag, _, x, _ in rows) == Counter(inputs)
            and Counter((tag[1], y) for tag, _, _, y in rows) == Counter(outputs),
            "complete tagged palettes")
    for tag, host, x, y in rows:
        k = int(host[1:])
        if host[0] == "L":
            correct = tag[0] == tag[1] and y-x == (3-k) * (1 if tag == "LL" else -1)
        else:
            correct = tag[0] != tag[1] and y-x == k * (1 if tag == "LU" else -1)
        require(correct, "exact reflected row equation")


def shared(rows, i, w, charge):
    core.verify(rows, i, w, charge)
    require(i+w == len(rows)-2, "exact H2 shared sum")
    for h, count in demands(rows).items():
        require(sorted(e for host, _, _, e in rows if host == h) == list(range(count)),
                "exact actual terminal index set")


def midpoint(n, b=0, d=0):
    s = b+2*d
    require(type(n) is int and n >= s+4 and min(b, d) >= 0, "exact midpoint bounds")
    lu = {x: ("H2", x+2) for x in range(n) if x != s+3}
    ul = {y: ("H2", y+2) for y in range(n-1) if y != s}
    for lane, z, steps in ((lu, s+5, [3]*(b+1)+[4]*(d+1)),
                           (ul, s+2, [3]*b+[4]*d)):
        for k in steps:
            low = z-k
            require(lane.get(low) == ("H2", low+2), "unused default H2 neighbor")
            lane[low] = (f"H{k}", z)
            z = low+2
        require(z == 2, "exact last upper hole")
    rows = [("LL", "L6", s+3, s), *TAIL]
    rows.extend(("LU", h, x, y) for x, (h, y) in lu.items())
    rows.extend(("UL", h, x, y) for y, (h, x) in ul.items())
    tagged_check(rows, [("L", x) for x in range(n)]+[("U", x) for x in range(n+1)],
                 [("L", y) for y in range(n-1)]+[("U", y) for y in range(n+2)])
    return rows


def closed_block(a, b, d):
    offsets = [3]*b+[4]*d
    require(min(a, b, d) >= 0 and a >= max(offsets, default=0), "exact L3 padding guard")
    g = a+b+d
    crossed = [x+k for x, k in enumerate(offsets)]
    rows = [("LU", f"H{k}", x, x+k) for x, k in enumerate(offsets)]
    rows.extend(("UL", f"H{k}", x+k, x) for x, k in enumerate(offsets))
    rows.extend(("LL", "L3", x, x) for x in range(len(offsets), g))
    rows.extend(("UU", "L3", x, x) for x in sorted(set(range(g))-set(crossed)))
    slots = [(tag, x) for tag in "LU" for x in range(g)]
    tagged_check(rows, slots, slots)
    return rows, g


def assemble(n, a, b, d, method, charge):
    require(method in ("block", "holes"), "registered independent source method")
    ob, od = (b, d) if method == "holes" else (0, 0)
    middle = midpoint(n, ob, od)
    block, g = closed_block(a, b-ob, d-od)
    prefix_slots = [(tag, x) for tag in "LU" for x in range(3)]
    tagged_check(PREFIX, prefix_slots, prefix_slots)
    tagged = list(PREFIX)
    tagged.extend((tag, h, x+3, y+3) for tag, h, x, y in block)
    tagged.extend((tag, h, x+3+g, y+3+g) for tag, h, x, y in middle)
    charge(12*len(tagged))
    i = n+3+g
    rows = core.with_indices(core.decode(tagged))
    w = i-1
    shared(rows, i, w, charge)
    expected = dict.fromkeys(HOSTS, 1) | {"H2": 2*n-3-2*ob-2*od, "H3": 1+2*b,
                                         "H4": 1+2*d, "L3": 3+2*a}
    require(demands(rows) == expected, "exact independent H2 source demands")
    return rows, (i, w)


def reservoir(old, cut, desired, charge):
    i, w = cut
    shared(old, i, w, charge)
    count = demands(old)
    changing = (*SHIFT_HOST.values(), "H2")
    gains = {h: desired[h]-count[h] for h in changing}
    require(set(desired) == set(count) == HOSTS and all(type(q) is int and q > 0 and q % 2 for q in desired.values())
            and all(delta >= 0 and delta % 2 == 0 for delta in gains.values())
            and all(desired[h] == count[h] for h in HOSTS-set(changing)), "exact H2 reservoir demands")
    shifts = [r for r in sorted(SHIFT_HOST) for _ in range(gains[SHIFT_HOST[r]]//2)]
    reserve = gains["H2"]//2
    c, p = max(0, -min(shifts, default=0)), max(0, max(shifts, default=0))
    require(reserve >= c+p, "exact H2 reserve guard")
    n = len(shifts)+reserve
    matches = [(c+j+r, c+j) for j, r in enumerate(shifts)]
    require(len({e for e, _ in matches}) == len({f for _, f in matches}) == len(shifts)
            and all(0 <= e < n and 0 <= f < n for e, f in matches), "exact H2 disjoint exchanges")
    gap = 2*n
    weights = list(range(gap-1, -1, -1))
    hosts = ["H2"]*gap
    for e, f in matches:
        mate = gap-1-f
        hosts[e] = hosts[mate] = SHIFT_HOST[e-f]
        weights[e], weights[mate] = weights[mate], weights[e]
    rows = [(h, x+gap*(x >= i), y+gap*(y >= w), e) for h, x, y, e in old]
    for x, (h, y) in enumerate(zip(hosts, weights, strict=True)):
        rows.append((h, i+x, w+y, count[h]))
        count[h] += 1
    cut = i+n, w+n
    charge(12*len(rows))
    shared(rows, *cut, charge)
    require(count == desired, "exact post-exchange demands")
    return rows, cut


def fit(desired, t, method, charge):
    a, b, d = ((desired[h]-base)//2 for h, base in (("L3", 3), ("H3", 1), ("H4", 1)))
    n = 4+b+2*d if method == "holes" else 4
    source, start_cut = assemble(n, a, b, d, method, charge)
    banked, bank_cut = reservoir(source, start_cut, desired, charge)
    rows = core.exterior(banked, *bank_cut, t, charge)
    cut = tuple(x+(t-1)//2 for x in bank_cut)
    shared(rows, *cut, charge)
    return rows, {"source": source, "source_cut": start_cut, "banked": banked,
                  "bank_cut": bank_cut, "cut": cut}
