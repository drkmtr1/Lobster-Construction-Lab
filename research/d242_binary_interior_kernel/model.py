"""D242 registered operands and primary numerical row generator."""
from dataclasses import dataclass
from itertools import combinations, product

BITS = (0, 1)


def free(g):
    return tuple(k for k in range(1, g - 1) if k != g - 4)


def core_keys():
    return tuple((g, c, *a) for g in range(6, 10)
                 for c in range(g - 2) for a in product(BITS, repeat=4))


def cap_keys():
    return tuple(product(BITS, repeat=4))


def placements(key):
    return combinations(free(key[0]), key[1])


def core_demands(key, placement):
    g, _, a1, a2, a3, a4 = key
    demands = {("L", g - 1): 1, ("L", g - 4): 1 + 2*a1,
               ("H", g - 1): 1 + 2*a2, ("L", g): 1 + 2*a3, ("L", g + 1): 1 + 2*a4}
    for k in free(g):
        demands["L", k] = demands["H", k] = 1 + 2*(k in placement)
    return demands


def cap_demands(key):
    b, d1, d2, d4 = key
    demands = {("L", 3): 1, ("H", 3): 1 + 2*b}
    for k, bit in zip((1, 2, 4), (d1, d2, d4), strict=True):
        demands["L", k] = demands["H", k] = 1 + 2*bit
    return demands


def cuts(key):
    g, c, *a = key
    size = 2*g - 1 + 4*c + 2*sum(a)
    offsets = sorted(range(g - 2, size), key=lambda i: (abs(2*i-size+1), i))
    return tuple((i, i + 4 - g) for i in offsets)


@dataclass
class Problem:
    demands: dict
    inputs: tuple
    weights: tuple
    rows: tuple
    fixed: tuple = ()


def core_problem(key, placement, cut, charge):
    demands = core_demands(key, placement)
    size = sum(demands.values())
    fixed = ((("L", 3), ("C", size-1), ("C", size-1)),
             (("L", 4), ("C", 2), ("C", 1)))
    demands["L", 3] -= 1
    demands["L", 4] -= 1
    inputs = tuple(("C", x) for x in range(size) if x not in (2, size-1))
    weights = tuple(("C", y) for y in range(size) if y not in (1, size-1))
    allowed = set(weights)
    i_cut, w_cut = cut
    rows = []
    for host, q in demands.items():
        if not q:
            continue
        side, k = host
        for ic in inputs:
            charge(1)
            x = ic[1]
            y = x + 3 - k if side == "L" else size - 1 - k - x
            wc = ("C", y)
            same_side = (x < i_cut) == (y < w_cut)
            if wc in allowed and same_side == (side == "L"):
                rows.append((host, ic, wc))
    return Problem(demands, inputs, weights, tuple(rows), fixed)


def cap_problem(key, charge):
    demands = cap_demands(key)
    n = sum(demands.values()) // 2
    demands["L", 7] = demands["L", 8] = 1
    inputs = tuple([("L", x) for x in range(n)] + [("L", n+2)]
                   + [("U", x) for x in range(n-1, 2*n)])
    weights = tuple([("L", y) for y in range(n-4)] + [("L", n-3)]
                    + [("U", y) for y in range(n-5, 2*n)])
    allowed = set(weights)
    rows = []
    for host in demands:
        side, k = host
        for ic in inputs:
            charge(1)
            tag, x = ic
            if side == "L":
                wc = tag, x + 3 - k
            else:
                wc = ("U" if tag == "L" else "L"), 2*n - 1 - k - x
            if wc in allowed:
                rows.append((host, ic, wc))
    return Problem(demands, inputs, weights, tuple(rows))
