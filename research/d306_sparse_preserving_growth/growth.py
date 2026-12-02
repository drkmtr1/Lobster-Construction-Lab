"""Partial-growth planner with the unchanged D304 splice and switch algebra."""

from research.d293_compact_spectrum.model import need
from research.d304_folded_column_growth import strip


def plan(core, roles, anchor, width, growing, increments, charge, buffer=None):
    charge(6 * core.n)
    need(type(anchor) is int and 0 <= anchor < core.n and type(width) is int and width >= 1
         and len(growing) >= 2 and anchor in growing and len(increments) == core.n
         and all(type(v) is int and 0 <= v < core.n and core.q[v] > 0 for v in growing)
         and all(type(t) is int and t >= 0 and (v in growing or t == 0)
                 for v, t in enumerate(increments)), "actual marked hosts and selected increments")
    opposite = [v for v in range(core.n) if v in growing and roles[v][0] != roles[anchor][0]]
    same = [v for v in range(core.n) if v in growing and v != anchor and roles[v][0] == roles[anchor][0]]
    need(opposite and (buffer is None or type(buffer) is int and buffer in opposite),
         "actual opposite buffer in grow set")
    w = opposite[0] if buffer is None else buffer
    overhead = [0] * core.n
    overhead[anchor] = 2 * width
    blocks = []
    for v in opposite:
        charge()
        gap = abs(roles[anchor][1] - roles[v][1])
        overhead[anchor] += gap
        blocks.append((v, increments[v] + gap, None))
    for v in same:
        charge()
        gap = abs(roles[anchor][1] - roles[w][1])
        inner = increments[v] + abs(roles[w][1] - roles[v][1]) + 1
        overhead[anchor] += gap
        overhead[w] += inner - increments[v] + gap
        blocks.append((v, inner + 2 * gap, inner))
    columns = 2 * width + increments[anchor] + sum(length for _, length, _ in blocks)
    need(columns == sum(overhead) + sum(increments), "exact selected-grow physical count")
    return w, overhead, blocks, columns


def grow(core, h, named, B, cut, u, incr, new_pools, growing, charge):
    charge(len(named) * (2 + core.n) + core.n)
    need(all(new_pools[name][:q] == core.goal["pools"][name]
             for name, q in zip(core.names, core.q, strict=True)), "literal old names preserved")
    observed = {name: set() for name in core.names}
    for a in named:
        need(a["host"] in observed and a["leaf"] not in observed[a["host"]], "physical old receipt names")
        observed[a["host"]].add(a["leaf"])
    need(all(observed[name] == set(core.goal["pools"][name]) for name in core.names), "physical old receipt names")
    old = [(a["label"], a["difference"], core.names.index(a["host"])) for a in named]
    roles, _ = strip.certify(core, h, old, B, cut, u, charge)
    w, cost, blocks, N = plan(core, roles, u, B, growing, incr, charge)
    enlarged = core.m + 2 * N
    h2 = [strip.unfold(enlarged, role) for role in roles]
    charge(2 * N + core.n)
    new = {(lane, r): u for r in range(cut + 1, cut + N + 1) for lane in (0, 1)}

    def swap(donor, target, delta, indices):
        for r in indices:
            charge()
            slots = ((0, r), (1, r + delta))
            need(all(new.get(a) == donor for a in slots), "actual paired source occurrences")
            need({strip.pure(roles[donor], a) for a in slots} == {strip.pure(roles[target], a) for a in slots},
                 "exact same two numerical target slots")
            for a in slots:
                new[a] = target

    first = cut + 1 + B + incr[u]
    for v, length, inner in blocks:
        charge()
        if inner is None:
            d, indices = strip.pair_indices(roles, u, v, first, length, incr[v])
            swap(u, v, d, indices)
        else:
            duw = (length - inner) // 2
            delta, indices = strip.pair_indices(roles, u, w, first, length, inner + duw)
            swap(u, w, delta, indices)
            K = first + abs(delta)
            d, indices = strip.pair_indices(roles, w, v, K, inner, incr[v])
            swap(w, v, d, indices)
        first += length
    need(first + B == cut + N + 1, "actual disjoint blocks and guards")

    def transport(slot):
        lane, r = slot
        return (lane, r + (N if r > cut else 0))

    out = []
    for a, (x, d, v) in zip(named, old, strict=True):
        charge()
        left, right = strip.fold(core.m, x), strip.fold(core.m, d)
        x2 = transport(left)
        d2 = strip.pure(roles[u], x2) if (left[1] <= cut) != (right[1] <= cut) else transport(right)
        X, D = strip.unfold(enlarged, x2), strip.unfold(enlarged, d2)
        need(abs(X - h2[v]) == D, "literal retained incidence in enlarged original")
        out.append(a | dict(label=X, difference=D))
    tails = [iter(new_pools[name][q:]) for name, q in zip(core.names, core.q, strict=True)]
    for source, v in sorted(new.items()):
        charge()
        X = strip.unfold(enlarged, source)
        D = strip.unfold(enlarged, strip.pure(roles[v], source))
        leaf = next(tails[v], None)
        need(leaf is not None and abs(X - h2[v]) == D, "actual new pendant occurrence")
        out.append(dict(label=X, difference=D, host=core.names[v], leaf=leaf))
    need(all(next(it, None) is None for it in tails), "exact named enlarged quotas")
    return h2, out, dict(buffer=core.names[w], overhead=cost, columns=N, outer_cuts=[cut,cut+N])
