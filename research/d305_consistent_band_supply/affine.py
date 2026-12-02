"""Stable affine palettes and exact bounded physical-color allocation."""

from research.d293_compact_spectrum.model import need


class AllocationCap(Exception):
    """A local call limit, distinct from a shared case stop."""


class CallCount:
    def __init__(self, outer, event_limit, node_limit):
        self.outer = outer
        self.event_limit = event_limit
        self.node_limit = node_limit
        self.events = 0
        self.expanded = 0

    def __call__(self, amount=1, kind=None):
        if self.events + amount > self.event_limit:
            raise AllocationCap("allocation events")
        if kind == "expanded" and self.expanded >= self.node_limit:
            raise AllocationCap("allocation expanded")
        self.outer(amount, kind)
        self.events += amount
        self.expanded += kind == "expanded"


def value(expr, T):
    return expr[0] * T + expr[1]


def position(high, offset, eta):
    need(type(high) is int and high in (0, 1) and type(offset) is int and offset >= 0 and
         type(eta) is int and eta in (0, 1), "literal integer band type and offset")
    return (2, eta - offset) if high else (0, offset)


def difference(x, y, T):
    a, b = x[0] - y[0], x[1] - y[1]
    actual = a * T + b
    if actual == 0:
        need((a, b) == (0, 0), "coincident distinct affine expressions")
        return (0, 0)
    need(not a or (a > 0) == (actual > 0), "affine sign order stable at scale")
    return (a, b) if actual > 0 else (-a, -b)


def palette(B, eta):
    return [*(position(0, a, eta) for a in range(1, 2 * B + 1)),
            *(position(1, a, eta) for a in range(2 * B + 1)),
            *((1, c) for c in range(-2 * B, 2 * B + 1))]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def allocate(core, h, weights, root, B, charge):
    T, eta = divmod(core.m, 2)
    need(T >= 8 * B, "stable affine scale")
    remain = [q if v != root else 0 for v, q in enumerate(core.q)]
    charge(3 * core.n + 2 * core.s)
    labels = set(h) - {(0, 0)}
    used_weights = set(weights)
    imbalance = sum(a == 2 for a, _ in labels) - sum(a == 2 for a, _ in used_weights)
    if abs(imbalance) > sum(k for host, k in zip(h, remain, strict=True) if host[0] == 2):
        return None, "slope"
    charge(8 * B + 2)
    menu = palette(B, eta)
    arcs = []
    resources = labels | used_weights
    for host, quota in enumerate(remain):
        charge()
        if not quota:
            continue
        for x in menu:
            charge()
            y = difference(x, h[host], T)
            if y != (0, 0) and x not in labels and y not in used_weights:
                arcs.append((x, y, host))
                resources.add(x)
                resources.add(y)
    charge(len(resources) ** 2 + 6 * len(arcs) + 2 * core.n)
    values = sorted(resources)
    index = {z: i for i, z in enumerate(values)}
    src, dst = [0] * len(values), [0] * len(values)
    colors = [0] * core.n
    endpoints = []
    for j, (x, y, host) in enumerate(arcs):
        u, v = index[x], index[y]
        bit = 1 << j
        src[u] |= bit
        dst[v] |= bit
        colors[host] |= bit
        endpoints.append((u, v, host))
    A = sum(1 << index[x] for x in labels)
    S = sum(1 << index[y] for y in used_weights)
    total = sum(remain)
    route = []

    def walk(a, s, live, left):
        charge(1, "generated")
        charge(3, "expanded")
        want_weight, want_label = a & ~s, s & ~a
        if max(want_weight.bit_count(), want_label.bit_count()) > left:
            return False
        if not left:
            return a == s
        choice = None
        if want_weight or want_label:
            for mask, choices, kind in ((want_weight, dst, "weight"), (want_label, src, "label")):
                for i in bits(mask):
                    charge(3)
                    opts = live & choices[i]
                    if not opts:
                        return False
                    candidate = (opts.bit_count(), opts, kind, values[i])
                    if choice is None or candidate[0] < choice[0]:
                        choice = candidate
        else:
            for v, q in enumerate(remain):
                charge(3)
                if q:
                    opts = live & colors[v]
                    if opts.bit_count() < q:
                        return False
                    candidate = (opts.bit_count(), opts, "host", v)
                    if choice is None or candidate[0] < choice[0]:
                        choice = candidate
        _, options, kind, pivot = choice
        for k in bits(options):
            charge(6)
            u, v, host = endpoints[k]
            remain[host] -= 1
            after = live & ~(src[u] | dst[v] | (0 if remain[host] else colors[host]))
            route.append((kind, pivot, *arcs[k]))
            if walk(a | (1 << u), s | (1 << v), after, left - 1):
                return True
            route.pop()
            remain[host] += 1
        return False

    ok = walk(A, S, (1 << len(arcs)) - 1, total)
    return (route, "supplied") if ok else (None, "bounded menu allocation absent")
