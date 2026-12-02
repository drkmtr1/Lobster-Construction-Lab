"""Finite interleaved reference-coordinate screen and exact named base receipts."""

from itertools import combinations, product

from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count
from research.d303_core_spectrum_exchange.search import endpoint

from .allocator import allocate
from .strip import certify, plan


def candidate_bound(s, B, seeds):
    d = 4 * (B + 1)
    return seeds * (1 + s * d + (s * (s - 1) // 2) * d * d)


def proposals(core, h, root, B, radius, charge):
    if radius == 0:
        charge(1, "proposals")
        yield h, (), (), ((tuple(range(core.n))),)
        return
    palette = list(range(B + 1)) + list(range(core.m - B, core.m + 1))
    charge(len(palette))
    for cuts in combinations(range(core.s), radius):
        group, components, _ = core.frame(cuts, root, charge)
        charge(radius * len(palette) ** 2)
        choices = []
        for block in components[1:]:
            ref = block[0]
            order = sorted(palette, key=lambda z: (abs(z - h[ref]), z))
            choices.append([(e, z) for z in order for e in (1, -1)])
        for polarity in product(*choices):
            charge(1 + core.n + radius, "proposals")
            charge(1, "generated")
            eps = [1] + [e for e, _ in polarity]
            dt = [0] + [z - e * h[block[0]] for block, (e, z) in zip(components[1:], polarity, strict=True)]
            moved = tuple(eps[j] * x + dt[j] for j, x in zip(group, h, strict=True))
            yield moved, cuts, tuple(zip(eps, dt, strict=True)), components


def reconstruct(case, seed_rows, meter, bounds):
    count = Count(meter, bounds)
    core = Core(case, count)
    B, cut = case["B"], case["seam"]
    anchor = core.names.index(case["anchor"])
    seen = set()
    result = None
    inventory = {str(i): {key: dict(proposed=0, done=False, outcomes={}) for key in seed_rows}
                 for i in range(3)}
    reason = "restricted menu returned"
    try:
        for radius in range(3):
            streams = [(src, iter(proposals(core, tuple(h), h.index(0), B, radius, count)))
                       for src, h in seed_rows.items()]
            while streams and result is None:
                remaining = []
                for src, stream in streams:
                    count()
                    stats = inventory[str(radius)][src]
                    item = next(stream, None)
                    if item is None:
                        stats["done"] = True
                        continue
                    remaining.append((src, stream))
                    stats["proposed"] += 1
                    h, cuts, maps, blocks = item
                    if not radius:
                        count(1, "generated")
                    count(core.n, "expanded")
                    root = seed_rows[src].index(0)
                    if any(not (0 <= x <= B or core.m - B <= x <= core.m) for x in h):
                        why = "bands"
                    elif len({int(x > B) for x, q in zip(h, core.q, strict=True) if q}) != 2:
                        why = "active types"
                    else:
                        why, w = core.check(h, root, count)
                    if why == "retained":
                        if h in seen:
                            why = "duplicate"
                        else:
                            seen.add(h)
                            arcs = allocate(core, h, w, anchor, B, cut, count)
                            why = "no seam allocation" if arcs is None else "supplied"
                            if arcs is not None:
                                roles, mask = certify(core, h, arcs, B, cut, anchor, count)
                                v, overhead, _, N = plan(core, roles, anchor, B, [0] * core.n)
                                count(core.n + core.s)
                                candidate = endpoint(core, h, w, arcs, meter, count)
                                transforms = maps if radius else ((1, 0),)
                                candidate.update(source=src, seed=seed_rows[src], root=core.names[root], core=list(h),
                                              weights=w, cuts=cuts, components=[dict(names=[core.names[i] for i in block],
                                                  sign=e, offset=dt, reference=core.names[block[0]])
                                                  for block, (e, dt) in zip(blocks, transforms, strict=True)],
                                              anchor=core.names[anchor], buffer=core.names[v], types=roles, mask=mask,
                                              cut=cut, B=B, overhead=overhead, columns_at_zero_increment=N,
                                              threshold=[q + 2 * c for q, c in zip(core.q, overhead, strict=True)])
                                result = candidate
                                reason = "one audited base candidate sealed"
                    stats["outcomes"][why] = stats["outcomes"].get(why, 0) + 1
                    if result is not None:
                        break
                streams = remaining
            if result is not None:
                break
    except CaseCap as error:
        reason = str(error)
    return dict(case=case["key"], status="PROVISIONAL_SUPPLIED" if result is not None else "INCOMPLETE",
                reason=reason, strata=inventory, counters=count.record(), retained_distinct=len(seen),
                proposal_bound=candidate_bound(core.s, B, len(seed_rows)), certificate=result)
