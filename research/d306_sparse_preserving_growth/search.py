"""Schedule all root/type streams for one face under one case meter."""

from collections import deque

from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count
from research.d303_core_spectrum_exchange.search import endpoint
from research.d304_folded_column_growth.strip import certify
from research.d305_consistent_band_supply.affine import AllocationCap, CallCount, allocate, value
from research.d305_consistent_band_supply.search import patterns, placements, screen

from .growth import plan


def named_certificate(case, core, h, w, arcs, meter, count, cut=None):
    root = core.names.index(case["root"])
    chosen_cut = case["seam"] if cut is None else cut
    roles, mask = certify(core, h, arcs, case["B"], chosen_cut, root, count)
    need(not mask, "literal zero-anchor identity seam")
    growing = {core.names.index(v) for v in case["growing"]}
    buffer, overhead, _, columns = plan(core, roles, root, case["B"], growing, [0] * core.n, count)
    count(core.n)
    return endpoint(core, h, w, arcs, meter, count) | dict(
        core=list(h), weights=list(w), root=core.names[root], B=case["B"], cut=chosen_cut,
        types=roles, growing=case["growing"], buffer=core.names[buffer], mask=mask,
        overhead=overhead, columns_at_zero_increment=columns,
        threshold=[q + 2 * c for q, c in zip(core.q, overhead, strict=True)])


def certificate(case, core, h_expr, w_expr, root, route, meter, count):
    T, eta = divmod(core.m, 2)
    count(core.m + core.n + len(route))
    h = tuple(value(x, T) for x in h_expr)
    w = tuple(value(x, T) for x in w_expr)
    arcs = [(value(x, T), value(y, T), host) for _, _, x, y, host in route]
    available = set(range(1, core.m + 1)) - set(h) - {x for x, _, _ in arcs}
    arcs.extend((x, x, root) for x in sorted(available))
    return named_certificate(case, core, h, w, arcs, meter, count) | dict(
        core_expr=h_expr, weight_expr=w_expr, eta=eta, T=T, affine_route=route)


def reconstruct(face, meter, bounds, local=(5_000_000, 100_000)):
    count = Count(meter, bounds)
    stats = {}
    capped = []
    result = None
    limit = None
    reason = "registered menu terminated without supplied base"
    winner = None
    try:
        untyped = deque()
        pending = deque()
        for branch in face["branches"]:
            core = Core(branch, count)
            root = core.names.index(branch["root"])
            selected = tuple(core.names.index(v) for v in face["growing"])
            untyped.append((branch, core, root, selected, patterns(core, root, count)))
        while untyped:
            count()
            branch, core, root, selected, stream = untyped.popleft()
            pattern = next(stream, None)
            if pattern is None:
                continue
            untyped.append((branch, core, root, selected, stream))
            roles, order, mixed = pattern
            count(len(roles) + len(selected))
            key = branch["root"] + ":" + "".join(map(str, roles))
            admitted = mixed and any(roles[v] for v in selected)
            stats[key] = dict(root=branch["root"], attempts=0, outcomes={}, done=not admitted, mixed=admitted)
            if admitted:
                pending.append((key, branch, core, root, placements(core, root, roles, order, branch["B"], count)))
        while pending:
            count()
            key, branch, core, root, stream = pending.popleft()
            row = stats[key]
            item = next(stream, None)
            if item is None:
                row["done"] = True
                continue
            pending.append((key, branch, core, root, stream))
            row["attempts"] += 1
            why, data = item
            if data is not None:
                affine_core, affine_weights = data
                T = core.m // 2
                count(core.n + core.s)
                h = tuple(value(x, T) for x in affine_core)
                why, w = screen(core, h, root, count)
                if why == "retained":
                    need(w == tuple(value(x, T) for x in affine_weights), "actual affine core weight identities")
                    count(3 + core.n, "allocations")
                    call = CallCount(count, *local)
                    try:
                        path, why = allocate(core, affine_core, affine_weights, root, branch["B"], call)
                    except AllocationCap as exc:
                        why = "allocation INCOMPLETE"
                        capped.append(dict(pattern=key, core=h, reason=str(exc), events=call.events,
                                           expanded=call.expanded, attempt=row["attempts"]))
                    else:
                        if path is not None:
                            result = certificate(branch, core, affine_core, affine_weights, root, path, meter, count)
                            winner = branch["key"]
                            reason = "one retained exact affine base"
            row["outcomes"][why] = row["outcomes"].get(why, 0) + 1
            if result is not None:
                break
    except CaseCap as exc:
        limit = str(exc)
        reason = "shared face cap: " + limit
    return dict(case=face["key"], winner=winner, status="PROVISIONAL_SUPPLIED" if result else "INCOMPLETE",
                reason=reason, shared_cap=limit, counters=count.record(), patterns=stats,
                capped_allocations=capped, certificate=result)
