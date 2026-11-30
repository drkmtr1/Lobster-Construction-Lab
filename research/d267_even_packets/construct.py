"""Literal operands and exact returning-packet splices. No allocation search."""

from collections import Counter
from itertools import combinations_with_replacement

from research.d253_size_six_cap import named
from research.d259_small_return.core import require
from research.d262_common_seven.joins import PUMP


HOSTS = tuple(f"{tag}{k}" for k in range(1, 5) for tag in "LH")
ALPHABET = dict(zip("ABCDEF", ((2, 2), (2, 4), (2, 6), (4, 4), (4, 6), (6, 6)), strict=True))
PAIR_CODE = {pair: symbol for symbol, pair in ALPHABET.items()}

# The two fresh S2 designations are implicit in these reflected tables.
P2 = (
    ("L1","LL",0,2), ("L2","LL",4,5), ("L1","UU",1,-1), ("L2","UU",5,4),
    ("L3","UU",-2,-2), ("L4","UU",-1,0), ("L7","UU",2,6), ("L8","UU",3,8),
    ("H1","LU",5,3), ("H1","LU",7,5), ("H2","LU",10,9), ("H2","LU",3,2),
    ("H3","LU",1,1), ("H4","LU",6,7), ("H3","UL",0,0), ("H4","UL",4,3),
)
PARITY = {
    0: (("L1","LL",0,2), ("L4","LL",1,0), ("H2","LU",2,1), ("H3","LU",3,3),
        ("L3","UU",0,0), ("H1","UL",1,3), ("H4","UL",2,1), ("L2","UU",3,2)),
    1: (("H3","LU",0,0), ("L2","UU",0,-1), ("L1","LL",1,3), ("L3","UU",1,1),
        ("L4","LL",2,1), ("H1","UL",2,4), ("H2","LU",3,2), ("H4","UL",3,2)),
}
NL = (("L2","LL",0,1), ("L4","LL",1,0), ("L4","UU",0,1), ("L2","UU",1,0))
NH = (("H4","LU",0,1), ("H2","LU",1,0), ("H2","UL",0,1), ("H4","UL",1,0))
T = (("L1","LL",0,2), ("L1","UU",2,0), ("H4","LU",1,2), ("H2","LU",2,1),
     ("H2","UL",0,1), ("H4","UL",1,0))
B0 = (("H3","LU",0,0), ("H3","UL",0,0))
DPRIME = (("L2","LL",0,1), ("H3","UL",0,0), ("L2","UU",1,0), ("H3","LU",1,1))


def width(rows):
    require(len(rows) % 2 == 0, "packet half-width must be integral")
    return len(rows) // 2


def quotas(rows):
    counts = Counter(h for h, *_ in rows)
    return tuple(counts[h] + (h in {"L3", "L4"}) for h in HOSTS)


def key(demands):
    pairs = [tuple(sorted(demands[i:i+2])) for i in range(0, 8, 2)]
    return "".join(sorted(PAIR_CODE[pair] for pair in pairs))


def registry():
    adjacent = tuple("".join(p) for p in combinations_with_replacement("ABD", 4)
                     if p not in (("A",)*4, ("D",)*4))
    wide = tuple("".join(p) for p in combinations_with_replacement(ALPHABET, 4)
                 if any(s in p for s in "ABC") and any(s in p for s in "CEF") and p.count("C") <= 2)
    require(len(adjacent) == 13 and len(wide) == 91, "exact finite registry")
    return adjacent, wide


def palettes(n):
    return (
        {("L", x) for x in (set(range(n)) - {2}) | {n+2}} |
        {("U", x) for x in range(-2, n-2)},
        {("L", y) for y in (set(range(n-4)) | {n-3}) - {1}} |
        {("U", y) for y in range(-2, n+2)},
    )


def slots(rows):
    return ({(tag[0], x) for _, tag, x, _ in rows},
            {(tag[1], y) for _, tag, _, y in rows})


def check(rows, charge, demands=None):
    n = width(rows)
    for h, tag, x, y in rows:
        require(h in (*HOSTS, "L7", "L8") and tag in {"LL","UU","LU","UL"},
                "authorized reflected host and tag")
        require(type(x) is int and type(y) is int, "exact integer reflected endpoints")
        s = 3-int(h[1:])
        require((tag[0] != tag[1]) == h.startswith("H") and
                y-x == (s if tag[1] == "L" else -s), "exact reflected equation")
    require(n >= 4 and slots(rows) == palettes(n), "exact post-anchor packet inventories")
    counts = Counter(h for h, *_ in rows)
    actual = quotas(rows)
    require(counts["L7"] == counts["L8"] == 1 and all(q > 0 for q in actual),
            "exact fresh and inherited hosts")
    require(demands is None or actual == tuple(demands), "exact prescribed demands")
    charge(8*len(rows))
    return actual


def signs(s):
    return ("L", "U") if s >= 0 else ("U", "L")


def marks(rows, charge):
    n = width(rows)
    _, outputs = palettes(n)
    found = {}
    for c in range(3, n-3):
        used = {(tag[1], y) for _, tag, x, y in rows if x < c}
        early = {(tag, z) for tag, z in outputs if z < c}
        for s in (0, 1, -1, 2):
            plus, minus = signs(s)
            free = {(minus, z) for z in range(c-abs(s), c)}
            scheduled = {(plus, z) for z in range(c, c+abs(s))}
            if free <= early and scheduled <= outputs and used == (early-free) | scheduled:
                found.setdefault(s, c)
        charge(2*len(rows))
    return found


def translated(rows, c, g):
    return tuple((h, tag, x+g*(x >= c), y+g*(x >= c)) for h, tag, x, y in rows)


def splice(rows, c, block, charge):
    g = width(block)
    require(g > 0 and 3 <= c <= width(rows)-4, "real uniform splice boundary")
    require(slots(block)[0] == {(tag, x) for tag in "LU" for x in range(g)}, "two complete input bands")
    inserted = tuple((h, tag, c+x, c+y) for h, tag, x, y in block)
    result = translated(rows, c, g) + inserted
    check(result, charge)
    return result


def loop(host):
    s = 3-int(host[1:])
    return ((host,"LL",0,s), (host,"UU",0,-s)) if host[0] == "L" else (
        (host,"UL",0,s), (host,"LU",0,-s))


def excursion(first, second, descending=False):
    """A two-column round trip between two adjacent states."""
    require(first[0] != second[0] and abs(int(first[1])-int(second[1])) == 1,
            "adjacent states with one low and one high")
    block = []
    for host in (first, second):
        tags = ("LL","UU") if host[0] == "L" else ("UL","LU")
        for column, tag in enumerate(reversed(tags) if descending else tags):
            s = 3-int(host[1:])
            block.append((host, tag, column, column + (s if tag[1] == "L" else -s)))
    return tuple(block)


def corner(charge):
    check(P2, charge, (2,)*8)
    old = ("L7","UU",2,6)
    rows = translated(tuple(row for row in P2 if row != old), 3, 1)
    rows += (("L7","UU",3,7), ("L3","LL",3,3), ("L3","UU",2,2))
    check(rows, charge, (2,2,2,2,4,2,2,2))
    require(marks(rows, charge).get(0) == 3, "true empty frontier of adjacent hard corner")
    return rows


def adjacent_seeds(charge):
    base = corner(charge)
    recipes = {
        (1,0): (), (3,0): (NL,), (4,0): (T,), (0,1): (B0,), (1,1): (DPRIME,),
        (2,1): (B0,NL), (3,1): (B0,T), (1,2): (NL,NH), (2,2): (T,NL),
        (0,3): (B0,NL,NH), (1,3): (B0,T,NL),
    }
    result = {}
    for (b, d), blocks in recipes.items():
        rows = base
        for block in blocks:
            rows = splice(rows, 3, block, charge)
        result["A"*(4-b-d)+"B"*b+"D"*d] = rows
    rows = splice(base, 3, B0, charge)
    remove = {("L3","LL",4,4), ("L3","UU",2,2), ("H3","LU",3,3), ("H3","UL",3,3)}
    require(remove <= set(rows), "exact reclassification source")
    ab = tuple(row for row in rows if row not in remove) + (
        ("L2","LL",3,4), ("L4","LL",4,3), ("L4","UU",2,3), ("L2","UU",3,2))
    result["AABB"] = ab
    result["AADD"] = splice(ab, 3, (
        ("H2","LU",0,-1), ("H4","LU",1,2), ("H2","UL",0,1), ("H4","UL",1,0)), charge)
    for label, rows in result.items():
        require(key(check(rows, charge)) == label, "literal adjacent key")
    require(set(result) == set(registry()[0]), "all adjacent recipes")
    return result


def raw(rows):
    n = width(rows)
    m = 2*n-4
    return tuple((h, tag, m-x if tag[0] == "U" else x, m-y if tag[1] == "U" else y)
                 for h, tag, x, y in rows) + (("L4","LL",2,1), ("L3","UU",2*n-1,2*n-1))


def common(rows, charge):
    before = check(rows, charge)
    n = width(rows)
    high = 2*n+8
    shifted = [(h, tag, x+8, y+8) for h, tag, x, y in raw(rows)[:-2]]
    shifted.extend((h, tag, x+high*(tag[0]=="U"), y+high*(tag[1]=="U")) for h, tag, x, y in PUMP)
    m = 2*(n+8)-4
    result = tuple((h, tag, m-x if tag[0] == "U" else x, m-y if tag[1] == "U" else y)
                   for h, tag, x, y in shifted)
    check(result, charge, tuple(q+2 for q in before))
    return result


def attach(old, packet, charge, *, mixed=False):
    demands = check(packet, charge)
    require(mixed or all(q % 2 == 0 for q in demands), "positive even returning demands")
    f = len(old)
    require(f >= 9, "exact width-four incoming minimum")
    named.exact_rows(old, charge, True)
    decoded = [(h, x+f*(tag[0]=="U"), y+f*(tag[1]=="U")) for h, tag, x, y in raw(packet)]
    new, log = named.append_packet(old, decoded, width(packet), 4, True)
    named.exact_rows(new, charge, True)
    require(set(log) == {(h,x,y,0) for h,x,y in decoded if h in {"L7","L8"}},
            "exact two old same-parent replacement identities")
    carries = {(named.shift(h,4),x+width(packet),y+width(packet)-4,e) for h,x,y,e in old
               if (h,e) not in {("L3",0),("L4",0)}}
    require(carries | set(log) <= set(new), "all old terminals carried exactly")
    for h, q in Counter(h for h, *_ in new).items():
        require(sorted(e for host,_,_,e in new if host == h) == list(range(q)), "exact terminal indices")
    return new, log
