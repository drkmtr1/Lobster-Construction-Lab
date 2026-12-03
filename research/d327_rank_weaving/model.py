"""Exact independent branch references and named interval membership."""
from collections import Counter
from fractions import Fraction

from research.d320_direct_classes.cohort import need


MODES = ("F", "B", "C")


def dyadic(x, y):
    ratio = x / y
    n, d = ratio.numerator, ratio.denominator
    return (n & (n - 1)) == (d & (d - 1)) == 0


def traversal(adj, root):
    children = {}
    parent = {}

    def visit(v, p):
        parent[v] = p
        children[v] = sorted((w for w in adj[v] if w != p),
                             key=lambda w: (len(adj[w]) != 1, w))
        for w in children[v]:
            visit(w, v)

    visit(root, None)
    need(set(parent) == set(adj), "exact connected rooted incidence")
    return children, parent


def orders(children, first):
    f, b = [], []

    def visit(v):
        f.append(v)
        for w in children[v]:
            visit(w)
        b.append(v)

    visit(first)
    return f, b


def consistent(root, first, children, names, parent, charge):
    coordinates = {root: Fraction(0), first: Fraction(1)}
    trial_records = []
    while len(coordinates) != len(names) + 1:
        unfinished = [(u, [v for v in children[u] if v not in coordinates])
                      for u in sorted(coordinates) if u != root]
        u, missing = next((u, items) for u, items in unfinished if items)
        old = [x for x in coordinates.values() if x]
        charge(160 + 12 * len(names) ** 2)
        if len(missing) == 1:
            new = [coordinates[u] / 2]
            j = 0
        else:
            for j in range(1, 2 * len(old) + 2):
                charge(200 + 100 * len(old))
                x = coordinates[u] * Fraction(4 * j - 1, 8 * j)
                y = coordinates[u] - x
                if not any(dyadic(x, z) or dyadic(y, z) for z in old):
                    new = [x, y]
                    break
            else:
                raise ValueError("proved dyadic trial bound exhausted")
        for v, x in zip(sorted(missing)[:len(new)], new, strict=True):
            coordinates[v] = x
        trial_records.append({"parent": u, "trial": j})
    values = {coordinates[v] for v in names}
    weights = {abs(coordinates[v] - coordinates[parent[v]]) for v in names}
    need(len(values) == len(names) and values == weights and all(values),
         "exact independent C consistency")
    source = {v: [x.numerator, x.denominator] for v, x in coordinates.items()}
    return sorted(names, key=coordinates.__getitem__, reverse=True), source, trial_records


def references(adj, charge):
    refs = {}
    for root, neighbors in sorted(adj.items()):
        if len(neighbors) < 2:
            continue
        children, parent = traversal(adj, root)
        branches = []
        for first in sorted(neighbors):
            charge(120 + 20 * len(adj) ** 2)
            f, b = orders(children, first)
            c, literal, trials = consistent(root, first, children, f, parent, charge)
            branches.append({"first": first, "parents": {v: parent[v] for v in f},
                             "orders": {"F": f, "B": b, "C": c}, "source": literal,
                             "trials": trials})
        refs[root] = branches
    return refs


def token(v, adj):
    return ("leaf", adj[v][0]) if len(adj[v]) == 1 else ("vertex", v)


def membership(reference, pool, adj, mark):
    """Pool is the actual source-name list sorted by increasing original label."""
    n = len(pool)
    need(len(reference) == n and set(reference) == set(pool) and len(set(pool)) == n,
         "exact actual branch reference permutation")
    mark("setup", n)
    ref_tokens = [token(v, adj) for v in reference]
    pool_tokens = [token(v, adj) for v in pool]
    need(Counter(ref_tokens) == Counter(pool_tokens), "literal physical token inventory")
    dead = set()

    def walk(lo, hi):
        if lo > hi:
            mark("state", 1, (lo, hi))
            return ()
        state = (lo, hi)
        if state in dead:
            return None
        mark("state", 1, (lo, hi))
        index = n - (hi - lo + 1)
        for pos, step, new_lo, new_hi in ((lo, "low", lo + 1, hi), (hi, "high", lo, hi - 1)):
            mark("transition", 1, (lo, hi, pos, step))
            if pool_tokens[pos] != ref_tokens[index]:
                continue
            result = walk(new_lo, new_hi)
            if result is not None:
                return ((step, pool[pos]), *result)
        dead.add(state)
        return None

    found = walk(0, n - 1)
    if found is None:
        return None
    return {"steps": [step for step, _ in found],
            "transport": {v: u for v, (_, u) in zip(reference, found, strict=True)}}
