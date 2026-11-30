"""Transport a supplied exceptional pattern. Contains no search."""

from collections import Counter

from research.d259_small_return import core
from research.d253_size_six_cap.named import exact_rows


SHIFTS = {"L1": 2, "L4": -1}
HOSTS = frozenset(("L1", "L2", "L3", "L4", "L5", "L6", "H2", "H3", "H4"))
require = core.require


def width_check(rows, charge):
    exact_rows(rows, charge, True)
    counts = Counter(h for h, *_ in rows)
    require(counts.keys() == HOSTS and all(q % 2 for q in counts.values()), "exact odd g5 demands")
    actual = {(h, e) for h, _, _, e in rows}
    require(actual == {(h, e) for h, q in counts.items() for e in range(q)}, "exact branch terminal identities")
    return counts


def bank_seed(b, d, charge):
    require(type(b) is int and type(d) is int and min(b, d) >= 0, "exact H4 source magnitudes")
    s = 2*b+d
    i, w = 6+s, 5+s
    lu = {x: (4, x+4) for x in range(i) if x != 2}
    ul = {y: (4, y+4) for y in range(w) if y != 1}

    def move(lane, z, steps):
        for k in steps:
            low = z-k
            require(lane.get(low) == (4, low+4), "unused H4 default neighbor")
            lane[low] = k, z
            z = low+4
        return z

    move(lu, 2, (2,))
    last_lu = move(lu, 6, (3, 3, 3, *([2]*b), *([3]*d)))
    last_ul = move(ul, 2, (2, 2, *([2]*b), *([3]*d)))
    require((last_lu, last_ul) == (9+s, 6+s), "exact H4 final holes")
    tagged = [("LL", "L4", 2, 1), ("UU", "L3", 0, 0), ("UU", "L1", 3, 1),
              ("UU", "L2", 5, 4), ("UU", "L5", 1, 3), ("UU", "L6", last_ul, last_lu)]
    tagged.extend(("LU", f"H{k}", x, y) for x, (k, y) in lu.items())
    tagged.extend(("UL", f"H{k}", x, y) for y, (k, x) in ul.items())
    rows = core.with_indices(core.decode(tagged))
    require(len(rows) == 2*i+3, "H4 source width")
    core.verify(rows, i, w, charge, shared=True)
    require(width_check(rows, charge) == (dict.fromkeys(HOSTS, 1) |
            {"H2": 3+2*b, "H3": 3+2*d, "H4": 3+2*b}), "exact H4 source counts")
    return rows, i, w


def joint(old, charge):
    counts = width_check(old, charge)
    f = len(old)
    exterior = counts["L4"]
    rows = []
    for h, x, y, e in old:
        if (h, e) == ("L3", 0):
            rows.append((h, f+5, f+5, e))
        else:
            rows.append((h, x+3, y+3, exterior if (h, e) == ("L4", 0) else e))
    for base in (0, f+2):
        rows.append(("L1", base, base+2, counts["L1"] + int(base != 0)))
        rows.append(("L4", base+1, base, exterior+1+(base != 0)))
    rows.extend([("L4", 2, 1, 0), ("L4", f+4, f+3, exterior+3)])
    require(width_check(rows, charge) == counts+Counter({"L1": 2, "L4": 4}), "exact joint low gains")
    return rows


def boundary(m, d):
    return ((m-1, m), (0, 1)) if d == 2 else ((0,), (m,))


def equation(host, d):
    k = int(host[1:])
    return (1, 3-k-d) if host[0] == "L" else (-1, -k-d)


def extract(rows, dominant, charge):
    counts = width_check(rows, charge)
    d = SHIFTS[dominant]
    m = len(rows)-1
    starts, ends = boundary(m, d)
    exceptions = sorted((h, e, x, y) for h, x, y, e in rows if h != dominant)
    by_input = {x: j for j, (_, _, x, _) in enumerate(exceptions)}
    pattern = {
        "dominant": dominant,
        "vertices": [(h, e) for h, e, _, _ in exceptions],
        "starts": [by_input[x] for x in starts],
        "out": [("t", ends.index(y)) if y in ends else ("v", by_input[y-d])
                for _, _, _, y in exceptions],
    }
    require(len(exceptions) == len(rows)-counts[dominant], "exact exceptional cardinality")
    charge(10*len(rows))
    return pattern


def components(pattern):
    vertices = [tuple(v) for v in pattern["vertices"]]
    k = len(vertices)
    d = SHIFTS[pattern["dominant"]]
    starts = pattern["starts"]
    out = pattern["out"]
    q = abs(d)
    require(len(set(vertices)) == k == len(out) and len(set(starts)) == len(starts) == q
            and all(type(j) is int and 0 <= j < k for j in starts), "exact pattern identities and starts")
    expected = {("v", j) for j in range(k) if j not in starts} | {("t", j) for j in range(q)}
    require({tuple(item) for item in out} == expected, "exact pattern output bijection")
    unseen = set(range(k))
    paths = []
    for root in starts:
        j = root
        path = []
        while True:
            require(j in unseen, "disjoint boundary paths")
            unseen.remove(j)
            path.append(j)
            tag, j = out[j]
            if tag == "t":
                break
        paths.append(path)
    cycles = []
    while unseen:
        root = j = min(unseen)
        cycle = []
        while j in unseen:
            unseen.remove(j)
            cycle.append(j)
            tag, j = out[j]
            require(tag == "v", "cycle target kind")
        require(j == root, "closed directed cycle")
        cycles.append(cycle)
    return paths, cycles


def signed_coordinates(component, vertices, d):
    sign, offset = 1, 0
    coordinates = []
    for j in component:
        coordinates.append((sign, offset))
        a, b = equation(vertices[j][0], d)
        sign, offset = a*sign, a*offset+b
    return coordinates, sign, offset


def place(pattern, n, charge):
    """Construct a representative at a specified tail width, then verify it."""
    dominant = pattern["dominant"]
    d = SHIFTS[dominant]
    vertices = [tuple(v) for v in pattern["vertices"]]
    k = len(vertices)
    require(type(n) is int and n >= (6 if d == 2 else 3)*k+3 and 2*n+1 > k,
            "verified tail threshold")
    paths, cycles = components(pattern)
    m = 2*n
    starts, ends = boundary(m, d)
    centered = {}
    for start, path in zip(starts, paths, strict=True):
        expr, _, _ = signed_coordinates(path, vertices, d)
        for j, (a, b) in zip(path, expr, strict=True):
            centered[j] = a*(start-n)+b
    stats = Counter(paths=len(paths), fixed=0, free=0)
    free = []
    for cycle in cycles:
        expr, sign, offset = signed_coordinates(cycle, vertices, d)
        if sign == -1:
            require(offset % 2 == 0, "integral fixed cycle")
            centered.update((j, a*(offset//2)+b) for j, (a, b) in zip(cycle, expr, strict=True))
            stats["fixed"] += 1
        else:
            require(offset == 0, "closed free cycle")
            free.append((cycle, expr))
            stats["free"] += 1
    last = max((abs(centered[j]) for cycle in cycles if all(j in centered for j in cycle) for j in cycle),
               default=0)
    for cycle, expr in free:
        offsets = [a*b for a, b in expr]
        root = last+1-min(offsets)
        centered.update((j, a*root+b) for j, (a, b) in zip(cycle, expr, strict=True))
        last = root+max(offsets)
    raw = {j: z+n for j, z in centered.items()}
    require(len(set(raw.values())) == k and all(0 <= v <= m for v in raw.values()), "distinct exceptional inputs")
    require(set(starts) <= set(raw.values()) and (dominant != "L4" or 2 not in raw.values()),
            "exact boundary and dominant anchor exclusion")
    rows = []
    for j, (h, e) in enumerate(vertices):
        tag, target = pattern["out"][j]
        y = ends[target] if tag == "t" else raw[target]+d
        rows.append((h, raw[j], y, e))
    occupied = set(raw.values())
    default = [x for x in range(m+1) if x not in occupied]
    if dominant == "L4":
        default.remove(2)
        default.insert(0, 2)
    rows.extend((dominant, x, x+d, e) for e, x in enumerate(default))
    width_check(rows, charge)
    require(extract(rows, dominant, charge) == pattern, "same reconstructed exceptional pattern")
    return rows, dict(stats)
