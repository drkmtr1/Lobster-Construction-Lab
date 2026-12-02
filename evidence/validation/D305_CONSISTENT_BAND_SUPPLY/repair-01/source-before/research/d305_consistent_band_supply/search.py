"""Interleave the registered type streams by attempted partial placement."""

from collections import deque
from itertools import product

from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count
from research.d303_core_spectrum_exchange.search import endpoint
from research.d304_folded_column_growth.strip import certify, plan

from .affine import AllocationCap, CallCount, allocate, difference, position, value


def screen(core, h, root, charge):
    why, w = core.check(h, root, charge)
    if why == "retained":
        charge(core.n + len(core.adj[root]))
        H = max(h)
        if H > 0 and all(h[v] != H for v, _ in core.adj[root]):
            why = "maximum core adjacency"
    return why, w


def patterns(core, root, charge):
    need(len(core.adj[root]) == 1, "registered actual sole core neighbor")
    near = core.adj[root][0][0]
    order = (near, *(i for i in range(core.n) if i not in (root, near)))
    for mask in product((0, 1), repeat=core.n - 2):
        charge(1, "proposals")
        charge(core.n)
        roles = [0] * core.n
        roles[near] = 1
        for v, high in zip(order[1:], mask, strict=True):
            roles[v] = high
        yield tuple(roles), order, any(t and q for t, q in zip(roles, core.q, strict=True))


def placements(core, root, roles, order, B, charge):
    T, eta = divmod(core.m, 2)
    coords = [None] * core.n
    coords[root] = (0, 0)
    ws = [None] * core.s
    active = {(0, 0)}
    weights = set()

    def assign(i, peak):
        u = order[i]
        start = peak if roles[u] else 1
        for off in range(start, B + 1):
            charge(1, "proposals")
            charge(1, "generated")
            charge(2 + len(core.adj[u]), "expanded")
            x = position(roles[u], off, eta)
            if x in active:
                yield "coordinates", None
                continue
            new = [(e, difference(x, coords[v], T)) for v, e in core.adj[u] if coords[v] is not None]
            rows = {y for _, y in new}
            if len(rows) != len(new) or (0, 0) in rows or weights & rows:
                yield "spectrum", None
                continue
            coords[u] = x
            active.add(x)
            weights.update(rows)
            for e, y in new:
                ws[e] = y
            if i + 1 == len(order):
                charge(core.n + core.s)
                yield "placement", (tuple(coords), tuple(ws))
            else:
                yield "partial", None
                yield from assign(i + 1, off if i == 0 else peak)
            coords[u] = None
            active.remove(x)
            weights.difference_update(rows)
            for e, _ in new:
                ws[e] = None

    yield from assign(0, 0)


def certificate(case, core, affine_core, affine_weights, root, route, meter, count):
    T, eta = divmod(core.m, 2)
    h = tuple(value(x, T) for x in affine_core)
    w = tuple(value(x, T) for x in affine_weights)
    count(core.m + core.n + len(route))
    arcs = [(value(x, T), value(y, T), host) for _, _, x, y, host in route]
    used = set(h) | {x for x, _, _ in arcs}
    available = set(range(1, core.m + 1)) - used
    arcs += [(x, x, root) for x in sorted(available)]
    roles, mask = certify(core, h, arcs, case["B"], case["seam"], root, count)
    count(3 * core.n)
    need(not mask, "literal zero-anchor identity seam")
    v, overhead, _, N = plan(core, roles, root, case["B"], [0] * core.n)
    return endpoint(core, h, w, arcs, meter, count) | dict(
        core=list(h), weights=list(w), core_expr=affine_core, weight_expr=affine_weights,
        eta=eta, T=T, root=core.names[root], B=case["B"], cut=case["seam"], types=roles,
        affine_route=route, buffer=core.names[v], mask=mask, overhead=overhead, columns_at_zero_increment=N,
        threshold=[q + 2 * c for q, c in zip(core.q, overhead, strict=True)])


def reconstruct(case, meter, bounds, local=(1_000_000, 20_000)):
    count = Count(meter, bounds)
    core = Core(case, count)
    T = core.m // 2
    root, B = core.names.index(case["root"]), case["B"]
    stats = {}
    capped = []
    result = None
    reason = "registered menu returned without supplied base"
    limit = None
    try:
        pending = deque()
        for roles, order, mixed in patterns(core, root, count):
            key = "".join(map(str, roles))
            stats[key] = dict(attempts=0, outcomes={}, done=not mixed, mixed=mixed)
            if mixed:
                pending.append((key, placements(core, root, roles, order, B, count)))
        while pending:
            count()
            key, stream = pending.popleft()
            row = stats[key]
            item = next(stream, None)
            if item is None:
                row["done"] = True
                continue
            pending.append((key, stream))
            row["attempts"] += 1
            why, data = item
            if data is not None:
                affine_core, affine_weights = data
                count(core.n + core.s)
                h = tuple(value(x, T) for x in affine_core)
                why, w = screen(core, h, root, count)
                if why == "retained":
                    need(w == tuple(value(x, T) for x in affine_weights), "actual affine core weight identities")
                    count(3 + core.n, "allocations")
                    call = CallCount(count, *local)
                    try:
                        path, why = allocate(core, affine_core, affine_weights, root, B, call)
                    except AllocationCap as exc:
                        why = "allocation INCOMPLETE"
                        capped.append(dict(pattern=key, core=h, reason=str(exc), events=call.events,
                                           expanded=call.expanded, attempt=row["attempts"]))
                    else:
                        if path is not None:
                            result = certificate(case, core, affine_core, affine_weights, root, path, meter, count)
                            reason = "one retained exact affine base"
            row["outcomes"][why] = row["outcomes"].get(why, 0) + 1
            if result is not None:
                break
    except CaseCap as exc:
        limit = str(exc)
        reason = "shared case cap: " + limit
    return dict(case=case["key"], status="PROVISIONAL_SUPPLIED" if result else "INCOMPLETE",
                reason=reason, shared_cap=limit, counters=count.record(), patterns=stats,
                capped_allocations=capped, certificate=result)
