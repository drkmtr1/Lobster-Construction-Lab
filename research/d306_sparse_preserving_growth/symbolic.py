"""Construct actual high and marked witnesses and compact retained-tree controls."""

from fractions import Fraction
from math import lcm

from research.d293_compact_spectrum.model import need
from research.d305_consistent_band_supply.symbolic import dyadic, rooted


def marked(core, root, growing, charge):
    need(type(root) is int and root in growing and all(type(v) is int and 0 <= v < core.n and core.q[v] > 0
                                                       for v in growing), "actual active marked roots")
    children, order = rooted(core, root, charge)
    eligible = [None] * core.n
    picked = [None] * core.n
    high_quota = list(core.q)
    for v in reversed(order[1:]):
        kids = children[v]
        k = len(kids)
        charge(2 + len(kids))
        if v in growing:
            high_quota[v] = k + 2 + ((core.q[v] - k - 2) % 2)
        f = high_quota[v]
        d, e = divmod(k + f, 2)
        ok = [u for u in kids if eligible[u] is not None]
        lo, hi = max(0, d - f + e), min(k, d, len(ok))
        if e > f or lo > hi:
            continue
        eligible[v] = tuple(ok[:lo])
        if v in growing:
            picked[v] = eligible[v]
        elif hi >= max(1, lo):
            match = next((u for u in ok if picked[u] is not None), None)
            if match is not None:
                picked[v] = (match, *[u for u in ok if u != match][:max(1, lo) - 1])
    p = next((v for v in children[root] if picked[v] is not None), None)
    return children, eligible, picked, high_quota, p


def retained(core, root, growing, charge):
    children, eligible, picked, high_quota, p = marked(core, root, growing, charge)
    need(p is not None, "actual marked eligible neighbor")
    high = {p: True}
    offset = {p: Fraction(0)}
    low, midpoint, parent = {}, {}, {p: root}
    quota = [0] * core.n
    P = sum(q for v, q in enumerate(core.q) if v not in growing)
    N = 5 * core.s + P + 1
    D0 = 12 * (N + 1)

    def fresh(a=None, pair=False):
        grid = range(D0 // 3 + 1, 2 * D0 // 3) if pair else range(D0 + 1, 2 * D0)
        for j in grid:
            x = a * Fraction(j, D0) if pair else Fraction(j, D0)
            choices = (x, a - x) if pair else (x,)
            charge(3 + len(low) * len(choices) + len(offset))
            if len(set(choices)) == len(choices) and not any(dyadic(v, y) for v in choices for y in low.values()):
                if pair or a is None or a + x not in offset.values():
                    return choices
        raise ValueError("reviewed finite grid exhausted")

    for u in children[root]:
        if u != p:
            low[u], = fresh()
            parent[u] = root
    visit = list(children[root])
    for u in visit:
        parts = children[u]
        visit.extend(parts)
        charge(1 + len(parts))
        q = (high_quota[u] if u in high else 1 + (core.q[u] % 2 == 0)) if u in growing else core.q[u]
        quota[u] = q
        leaves = [f"leaf:{core.names[u]}:{i}" for i in range(1, q + 1)]
        for v in (*parts, *leaves):
            parent[v] = u
        if u in high:
            witness = (picked if high[u] else eligible)[u]
            if witness is None:
                raise ValueError("missing actual high child witness")
            tagged = u not in growing and high[u]
            tagged_child = next((v for v in witness if picked[v] is not None), None) if tagged else None
            for v in witness:
                high[v] = v == tagged_child
            d, e = divmod(len(parts) + q, 2)
            if e:
                midpoint[leaves.pop()] = offset[u]
            extra = d - len(witness)
            lows = [v for v in parts if v not in witness] + leaves[extra:]
            highs = [*witness, *leaves[:extra]]
            for v, w in zip(lows, highs, strict=True):
                x, = fresh(offset[u])
                low[v], offset[w] = x, offset[u] + x
        else:
            kids = [*parts, *leaves]
            for i in range(0, len(kids) - 1, 2):
                low[kids[i]], low[kids[i + 1]] = fresh(low[u], True)
            if len(kids) % 2:
                low[kids[-1]] = low[u] / 2
    D = 2 * lcm(*(x.denominator for x in (*low.values(), *offset.values())))
    B = 1 + max(int(D * x) for x in (*low.values(), *offset.values()))
    eta = (core.s + sum(core.q)) % 2
    m = max(16 * B, core.s + sum(quota) + 1 + (core.q[root] % 2 == 0))
    m += (eta - m) % 2
    H = m - eta
    coords = {root: 0} | {v: int(D * x) for v, x in low.items()} | {
        v: H - int(D * x) for v, x in offset.items()} | {v: (H - int(D * x)) // 2 for v, x in midpoint.items()}
    charge(3 * len(coords))
    actual = sorted(abs(coords[v] - coords[u]) for v, u in parent.items())
    need(len(coords) == len(set(coords.values())) and actual == sorted(x for x in coords.values() if x),
         "literal actual equal positive retained palettes")
    return dict(coordinates=list(coords.items()), parents=list(parent.items()), high=sorted(high),
                quota=quota, m=m, B=B, D=D, N=N, midpoints=list(midpoint))


def reduction_trace(quotas, supplier, charge):
    """Small fixed controls use a monotone test oracle, never the theoretical tower."""
    held = list(range(len(quotas)))
    fixed = 0
    history = []
    for j in range(len(quotas)):
        charge(len(held) + 1)
        bound = supplier(j, fixed)
        failing = next((i for i in held if quotas[i] < bound), None)
        history.append((fixed, bound, failing))
        if failing is None:
            return history, held
        fixed += quotas[failing]
        held.remove(failing)
    return history, held
