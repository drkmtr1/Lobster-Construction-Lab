"""Exact folded slots, crossing-mask insertion and physical pair redistribution."""

from research.d293_compact_spectrum.model import need


def fold(m, value):
    need(type(value) is int and 0 <= value <= m, "literal numerical slot in range")
    return (0, value) if 2 * value <= m else (1, m - value)


def unfold(m, slot):
    lane, r = slot
    x = r if lane == 0 else m - r
    need(type(lane) is int and lane in (0, 1) and type(r) is int and fold(m, x) == slot,
         "unique literal folded slot")
    return x


def types(h, m, B):
    need(type(B) is int and B >= 1 and m >= 16 * B, "affine scale and band width")
    roles = []
    for x in h:
        need(type(x) is int and (0 <= x <= B or m - B <= x <= m), "actual endpoint-band coordinate")
        roles.append(fold(m, x))
    need(len(set(roles)) == len(h) and (0, 0) in roles, "distinct types and actual low zero")
    return roles


def pure(role, source):
    side, off = role
    lane, r = source
    return (lane ^ side, r - off if side == lane else r + off)


def mask_expected(role, B, cut, charge):
    items = []
    for r in range(cut - B + 1, cut + B + 1):
        for side in (0, 1):
            charge()
            source = (side, r)
            target = pure(role, source)
            if (r <= cut) != (target[1] <= cut):
                items.append((source, target))
    return sorted(items)


def certify(core, h, arcs, B, cut, anchor, charge):
    roles = types(h, core.m, B)
    charge(core.m + core.s)
    need(3 * B + 1 <= cut <= core.m // 2 - 3 * B - 1 and core.q[anchor] > 0 and
         {role[0] for role, quota in zip(roles, core.q, strict=True) if quota} == {0, 1},
         "actual guarded interior seam and mixed active hosts")
    w = core.magnitudes(h, charge)
    need(len(set(w)) == len(w) and all(1 <= x <= core.m for x in w), "exact original core weight palette")
    R, D = set(range(core.m + 1)).difference(h), set(range(1, core.m + 1)).difference(w)
    counts = [0] * core.n
    crossing = []
    for x, d, v in arcs:
        charge()
        need(type(v) is int and 0 <= v < core.n and type(x) is type(d) is int and x in R and d in D
             and d == abs(x - h[v]), "literal distinct exact arc and actual host")
        R.remove(x)
        D.remove(d)
        counts[v] += 1
        a, b = fold(core.m, x), fold(core.m, d)
        need(abs(a[1] - b[1]) <= B, "radial displacement bound")
        if (a[1] <= cut) != (b[1] <= cut):
            need(v == anchor, "nonanchor crossing the claimed seam")
            crossing.append((a, b))
    need(not R and not D and tuple(counts) == core.q, "complete literal palettes and exact quotas")
    expected = mask_expected(roles[anchor], B, cut, charge)
    need(sorted(crossing) == expected, "literal pure seam crossing pattern")
    return roles, expected


def pair_indices(roles, u, v, start, length, count):
    a, b = roles[u], roles[v]
    need(a[0] != b[0], "opposite actual host types for paired switch")
    low, high = (a, b) if a[0] == 0 else (b, a)
    delta = high[1] - low[1]
    stop = start + length - 1
    first = max(start, start - delta)
    last = min(stop, stop - delta)
    need(0 <= count <= max(0, 1 + last - first), "available disjoint actual source pairs")
    return delta, range(first, first + count)


def plan(core, roles, u, B, increments):
    need(len(increments) == core.n and all(type(t) is int and t >= 0 and (q > 0 or t == 0)
                                             for t, q in zip(increments, core.q, strict=True)), "active integer increments only")
    opp = [v for v, q in enumerate(core.q) if q and roles[v][0] != roles[u][0]]
    same = [v for v, q in enumerate(core.q) if q and v != u and roles[v][0] == roles[u][0]]
    need(bool(opp), "actual opposite buffer")
    w = opp[0]
    cost = [0] * core.n
    cost[u] = 2 * B
    blocks = []
    for v in opp:
        d = abs(roles[u][1] - roles[v][1])
        cost[u] += d
        blocks.append((v, increments[v] + d, None))
    for v in same:
        d = abs(roles[u][1] - roles[w][1])
        inner = increments[v] + abs(roles[w][1] - roles[v][1]) + 1
        cost[u] += d
        cost[w] += inner - increments[v] + d
        blocks.append((v, inner + 2 * d, inner))
    N = 2 * B + increments[u] + sum(block[1] for block in blocks)
    need(N == sum(cost) + sum(increments), "exact physical count in inserted columns")
    return w, cost, blocks, N


def grow(core, h, named, B, cut, u, incr, new_pools, charge):
    old = [(a["label"], a["difference"], core.names.index(a["host"])) for a in named]
    roles, _ = certify(core, h, old, B, cut, u, charge)
    w, cost, blocks, N = plan(core, roles, u, B, incr)
    enlarged = core.m + 2 * N
    h2 = [unfold(enlarged, role) for role in roles]
    charge(2 * N + core.n)
    new = {(lane, r): u for r in range(cut + 1, cut + N + 1) for lane in (0, 1)}

    def swap(donor, target, delta, indices):
        for r in indices:
            charge()
            slots = ((0, r), (1, r + delta))
            need(all(new.get(a) == donor for a in slots), "actual paired source occurrences")
            need({pure(roles[donor], a) for a in slots} == {pure(roles[target], a) for a in slots},
                 "exact same two numerical target slots")
            for a in slots:
                new[a] = target

    first = cut + 1 + B + incr[u]
    for v, length, inner in blocks:
        charge()
        if inner is None:
            d, indices = pair_indices(roles, u, v, first, length, incr[v])
            swap(u, v, d, indices)
        else:
            duw = (length - inner) // 2
            delta, indices = pair_indices(roles, u, w, first, length, inner + duw)
            swap(u, w, delta, indices)
            K = first + abs(delta)
            d, indices = pair_indices(roles, w, v, K, inner, incr[v])
            swap(w, v, d, indices)
        first += length
    need(first + B == cut + N + 1, "actual disjoint blocks and guards")

    def transport(slot):
        lane, r = slot
        return (lane, r + (N if r > cut else 0))

    out = []
    for a, (x, d, v) in zip(named, old, strict=True):
        charge()
        left, right = fold(core.m, x), fold(core.m, d)
        x2 = transport(left)
        d2 = pure(roles[u], x2) if (left[1] <= cut) != (right[1] <= cut) else transport(right)
        X, D = unfold(enlarged, x2), unfold(enlarged, d2)
        need(abs(X - h2[v]) == D, "literal retained incidence in enlarged original")
        out.append(a | dict(label=X, difference=D))
    tails = [iter(new_pools[name][q:]) for name, q in zip(core.names, core.q, strict=True)]
    for source, v in sorted(new.items()):
        charge()
        X = unfold(enlarged, source)
        D = unfold(enlarged, pure(roles[v], source))
        leaf = next(tails[v], None)
        need(leaf is not None and abs(X - h2[v]) == D, "actual new pendant occurrence")
        out.append(dict(label=X, difference=D, host=core.names[v], leaf=leaf))
    need(all(next(it, None) is None for it in tails), "exact named enlarged quotas")
    return h2, out, dict(buffer=core.names[w], overhead=cost, columns=N)
