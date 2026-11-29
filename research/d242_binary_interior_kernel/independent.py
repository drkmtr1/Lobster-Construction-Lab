"""Endpoint-derived numerical audit and independent host-subset traversal."""
from collections import Counter
from itertools import combinations
from math import comb


def specification(kind, key, placement, cut, charge):
    if kind == "core":
        g, c, a1, a2, a3, a4 = key
        allowed_pairs = set(range(1, g - 1)) - {g-4}
        if len(placement) != c or len(set(placement)) != c or set(placement) - allowed_pairs:
            raise ValueError("wrong core placement")
        singles = {("L", g-4): a1, ("L", g-1): 0, ("H", g-1): a2,
                   ("L", g): a3, ("L", g+1): a4}
        hosts = [("L", i) for i in range(1, g+2)]
        hosts += [("H", i) for i in range(1, g) if i != g-4]
        demands = {v:1+2*singles.get(v, int(v[1] in placement)) for v in hosts}
        size = sum(demands.values())
        i_cut, w_cut = cut
        if not (2 < i_cut < size and 1 < w_cut < size and w_cut-i_cut == 4-g):
            raise ValueError("wrong cut thresholds")
        palette = {("C", j):j for j in range(size)}
        fixed = ((("L", 3), ("C", size-1), ("C", size-1)),
                 (("L", 4), ("C", 2), ("C", 1)))
        return g, size, demands, palette, dict(palette), fixed

    if kind not in ("cap", "retained_x") or placement or cut:
        raise ValueError("wrong cap identity")
    q3, q1, q2, q4 = (1+2*b for b in key)
    demands = {(side, k):q for k, q in enumerate((q1, q2, q4), 1)
               for side in ("L", "H")}
    # The three free offsets are 1,2,4, and L3/H3 are separate.
    for side in ("L", "H"):
        demands[side, 4] = demands.pop((side, 3))
    demands["L", 3] = 1
    demands["H", 3] = q3
    if kind == "retained_x":
        demands["L", 1] = 3
    added = sum(demands.values())
    demands["L", 7] = demands["L", 8] = 1
    old = 11
    n = added // 2
    # Construct complements from actual carried coordinates, then tag them.
    prior_i = {j+n for j in range(old) if j not in (2, old-1)}
    prior_w = {j+n-4 for j in range(old) if j not in (1, old-1)}
    charge(2*(old+added))
    inputs = {(("L", j) if j < old+n-1 else ("U", j-old)):j
              for j in range(old+added) if j not in prior_i}
    weights = {(("L", j) if j < old+n-5 else ("U", j-old)):j
               for j in range(old+added) if j not in prior_w}
    return 10, old+added, demands, inputs, weights, ()


def endpoint(h, size, host, i):
    side, k = host
    branch = k if side == "L" else 2*h+2+size-k
    leaf = h+3+i
    return abs(leaf-branch)-h


def lawful(host, i, w, cut):
    if not cut:
        return True
    return (i >= cut[0]) == ((w >= cut[1]) if host[0] == "L" else (w < cut[1]))


def verify(kind, key, placement, cut, rows, charge):
    h, f, demands, inputs, weights, fixed = specification(kind, key, placement, cut, charge)
    charge(len(rows)*4+len(fixed))
    if Counter(row[0] for row in rows) != demands:
        raise ValueError("wrong host demands")
    if Counter(row[1] for row in rows) != Counter(inputs.keys()):
        raise ValueError("input inventory")
    if Counter(row[2] for row in rows) != Counter(weights.keys()):
        raise ValueError("weight inventory")
    if not set(fixed).issubset(rows):
        raise ValueError("missing anchors")
    for host, ic, wc in rows:
        if not all(type(v[1]) is int for v in (host, ic, wc)):
            raise ValueError("integer coordinates required")
        i, w = inputs[ic], weights[wc]
        if endpoint(h, f, host, i) != w or not lawful(host, i, w, cut):
            raise ValueError("actual endpoint or cut mismatch")
    return rows


def exhaust(problem, charge):
    """Host-first subsets over immutable actual endpoint rows."""
    demands, inputs, weights, choices, fixed = problem
    rank = sorted((host for host in demands if demands[host]),
                  key=lambda host: (comb(len(choices[host]), demands[host]), host))
    path = []

    def visit(level, used_i, used_w):
        charge(1)
        if level == len(rank):
            return fixed + tuple(path) if len(used_i) == len(inputs) and len(used_w) == len(weights) else None
        host = rank[level]
        charge(len(choices[host]))
        options = [row for row in choices[host] if row[1] not in used_i and row[2] not in used_w]
        for group in combinations(options, demands[host]):
            charge(1)
            ii = {row[1] for row in group}
            ww = {row[2] for row in group}
            if len(ii) != len(group) or len(ww) != len(group):
                continue
            path.extend(group)
            found = visit(level+1, used_i | ii, used_w | ww)
            if found is not None:
                return found
            del path[-len(group):]
        return None

    return visit(0, set(), set())


def negative_spec(kind, key, placement, cut, charge):
    h, f, demands, inputs, weights, fixed = specification(kind, key, placement, cut, charge)
    for host, i, w in fixed:
        del inputs[i]
        del weights[w]
        demands[host] -= 1
    reverse_w = {w:k for k, w in weights.items()}
    choices = {host: [] for host in demands}
    for host, count in demands.items():
        if not count:
            continue
        for ic, i in inputs.items():
            charge(1)
            w = endpoint(h, f, host, i)
            if w in reverse_w and lawful(host, i, w, cut):
                choices[host].append((host, ic, reverse_w[w]))
    if sum(map(len, choices.values())) > 4096 or len(demands) + 1 > 64:
        raise ValueError("audit model/frame bound")
    return demands, inputs, weights, choices, fixed


def independent_domain(key):
    g, c, *a = key
    offsets = [k for k in range(1, g-1) if k != g-4]
    size = 2*g-1+4*c+2*sum(a)
    for mask in range(1 << len(offsets)):
        # Counting the mask work occurs in the caller via its fixed up-front charge.
        if mask.bit_count() == c:
            place = tuple(offset for j, offset in enumerate(offsets) if (mask >> j) & 1)
            for w in range(2, size+4-g):
                yield place, (w+g-4, w)
