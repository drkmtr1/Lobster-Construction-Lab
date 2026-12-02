"""Rational grid construction for retained named bases, used only on fixed controls."""

from fractions import Fraction
from math import lcm

from research.d293_compact_spectrum.model import need


def rooted(core, root, charge):
    children = [[] for _ in core.names]
    parent = {root: None}
    order = [root]
    for u in order:
        charge(1 + len(core.adj[u]))
        for v, _ in core.adj[u]:
            if v not in parent:
                parent[v] = u
                children[u].append(v)
                order.append(v)
    need(len(order) == core.n, "actual connected retained tree")
    return children, order


def selection(core, root, charge):
    children, order = rooted(core, root, charge)
    eligible = [False] * core.n
    for u in reversed(order):
        k = len(children[u])
        charge(1 + k)
        eligible[u] = bool(core.q[u]) or (k % 2 == 0 and sum(eligible[v] for v in children[u]) >= k // 2)
    p = next((v for v in children[root] if eligible[v]), None)
    if not core.q[root] or p is None:
        return children, eligible, None
    high = {p}
    for u in order:
        charge(1 + len(children[u]))
        if u in high and not core.q[u]:
            high.update([v for v in children[u] if eligible[v]][:len(children[u]) // 2])
    return children, eligible, high


def dyadic(x, y):
    ratio = x / y
    a, b = ratio.numerator, ratio.denominator
    return a & (a - 1) == 0 and b & (b - 1) == 0


def retained(core, root, charge):
    children, eligible, high = selection(core, root, charge)
    need(high is not None, "actual eligible child for retained construction")
    p, = (u for u in children[root] if u in high)
    high_offsets = {p: Fraction(0)}
    low = {}
    midpoint = {}
    full = set()
    parent = {p: root}
    qstar = [0] * core.n
    D0 = 12 * (4 * core.s + 2)

    def new_low(a, pair):
        choices = range(D0 // 3 + 1, 2 * D0 // 3) if pair else range(D0 + 1, 2 * D0)
        for j in choices:
            x = a * Fraction(j, D0) if pair else Fraction(j, D0)
            values = (x, a - x) if pair else (x,)
            charge(2 + len(low) * len(values) + len(high_offsets))
            if (len(set(values)) == len(values) and
                    not any(dyadic(v, y) for v in values for y in low.values()) and
                    (pair or a is None or a + x not in high_offsets.values())):
                return values
        raise ValueError("bounded rational grid exhausted")

    def check_invariant():
        for u, y in low.items():
            for v, z in low.items():
                charge()
                if y > z and dyadic(y, z):
                    need(u in full, "dyadic larger actual ancestor is full")
                    w = v
                    while w in parent and w != u:
                        charge()
                        w = parent[w]
                    need(w == u, "dyadic larger coordinate is an actual ancestor")

    for u in children[root]:
        if u != p:
            low[u], = new_low(None, False)
            parent[u] = root

    visit = list(children[root])
    for u in visit:
        parts = children[u]
        visit.extend(parts)
        charge(1 + len(parts))
        k = len(parts)
        mu = (1 if core.q[u] % 2 else 2) if core.q[u] else 0
        if u in high and mu:
            qstar[u] = max(k, 1) + ((mu - max(k, 1)) % 2)
        else:
            qstar[u] = mu
        leaves = [f"retained:{core.names[u]}:{i}" for i in range(qstar[u])]
        for child in (*parts, *leaves):
            parent[child] = u
        if u in high:
            old = high_offsets[u]
            left = [v for v in parts if v not in high]
            right = [v for v in parts if v in high]
            if mu:
                right = leaves[:k]
                extra = leaves[k:]
                left += extra[::2][:len(extra) // 2]
                right += extra[1::2]
                if len(extra) % 2:
                    midpoint[extra[-1]] = old
            for v, w in zip(left, right, strict=True):
                x, = new_low(old, False)
                low[v], high_offsets[w] = x, old + x
                check_invariant()
        else:
            kids = [*parts, *leaves]
            for i in range(0, len(kids) - 1, 2):
                x, y = new_low(low[u], True)
                low[kids[i]], low[kids[i + 1]] = x, y
                check_invariant()
            if len(kids) % 2:
                low[kids[-1]] = low[u] / 2
        full.add(u)
        check_invariant()
    charge(1 + len(low) + len(high_offsets))
    D = 2 * lcm(*(x.denominator for x in (*low.values(), *high_offsets.values())))
    B = 1 + max(int(D * x) for x in (*low.values(), *high_offsets.values()))
    eta = (core.s + sum(core.q)) % 2
    root_min = 1 if core.q[root] % 2 else 2
    m = max(16 * B, core.s + sum(qstar) + root_min)
    m += (eta - m) % 2
    H = m - eta
    nums = {root: 0} | {v: int(D * a) for v, a in low.items()} | {
        v: H - int(D * b) for v, b in high_offsets.items()} | {v: (H - int(D * b)) // 2 for v, b in midpoint.items()}
    charge(2 * len(parent) + len(nums))
    weights = [abs(nums[u] - nums[v]) for u, v in parent.items()]
    need(len(set(nums.values())) == len(nums) and sorted(weights) == sorted(x for x in nums.values() if x),
         "literal retained named consistent alphabets")
    return dict(B=B, m=m, scale=D, high=sorted(high), quotas=qstar, edges=list(parent.items()),
                coordinates=list(nums.items()), midpoints=list(midpoint), eligible=eligible)
