"""Independently supplied fixed seams and both zero/unequal growth controls."""

from lcl.verify import verify_certificate
from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count
from research.d303_core_spectrum_exchange.search import endpoint

from .allocator import allocate
from .search import proposals, reconstruct
from .strip import certify, fold, grow, pair_indices, types, unfold


def initial(m, first=3):
    h = (0, m, 1)
    owner = {x: 2 for x in range(2, m)}
    for x in (first, first + 1, m + 1 - first, m - first):
        owner[x] = 1
    owner[first] = owner[m - first] = 0
    return h, [(x, abs(x - h[v]), v) for x, v in owner.items()]


def enlarged_endpoint(core, h, receipts, meter, charge):
    f = dict(zip(core.names, h, strict=True))
    row = core.goal["row"]
    for item in receipts:
        charge()
        x, d, v, leaf = (item[k] for k in ("label", "difference", "host", "leaf"))
        need(leaf not in f and v in core.goal["pools"] and leaf in core.goal["pools"][v] and d == abs(x - f[v]),
             "actual enlarged name and host")
        f[leaf] = x
    r = {row["reverse_map"][v]: core.m - x for v, x in f.items()}
    for graph, lab, seal in ((row["graph"], f, row["digest"]), (row["reversed"], r, row["reverse_digest"])):
        charge(2 * len(lab))
        need(meter.named < meter.limits["named_evaluations"], "protected checker allowance")
        meter.named += 1
        need(verify_certificate(graph, lab, seal)["valid"], "literal frozen enlarged original")
    return dict(case=row["case"], original_digest=row["digest"], reverse_digest=row["reverse_digest"],
                labels=f, reversed_complement=r, core=h, allocation=receipts)


def refuses(action, reason):
    try:
        action()
    except ValueError as ex:
        need(str(ex) == reason, "specific fixed adverse disposition")
    else:
        raise ValueError("expected fixed rejection")


def exercise(cases, meter):
    bounds = dict(events=350_000, proposals=256, allocations=32, generated=4096, expanded=4096,
                  wall_seconds=30, cpu_seconds=20)
    count = Count(meter, bounds)
    named = {x["key"]: x for x in cases}
    cores = {k: Core(x, count) for k, x in named.items()}
    out = {}
    costs = {}
    for k in ("F31", "F32"):
        c = cores[k]
        h, arcs = initial(c.m)
        roles, mask = certify(c, h, arcs, 1, 8, 2, count)
        need(roles == [(0, 0), (1, 0), (0, 1)] and mask == [((0, 9), (0, 8)), ((1, 8), (1, 9))],
             "both literal seam directions and coincident opposite offsets")
        record = endpoint(c, h, c.magnitudes(h, count), arcs, meter, count)
        before = dict(count.totals)
        derived = allocate(c, h, c.magnitudes(h, count), 2, 1, 8, count)
        need(derived is not None, "exact fixed-window qualified allocator")
        _, derived_mask = certify(c, h, derived, 1, 8, 2, count)
        costs[k] = {n: count.totals[n] - before[n] for n in before}
        checked = endpoint(c, h, c.magnitudes(h, count), derived, meter, count)
        out[k] = record | dict(core=h, mask=mask, solver=checked | dict(core=h, mask=derived_mask))

    for k, origin, t in (("F43", "F31", (0, 0, 0)), ("F55", "F31", (2, 1, 3)), ("F50", "F32", (1, 2, 0))):
        c, target = cores[origin], cores[k]
        past = out[origin]
        pools = target.goal["pools"]
        need(all(pools[name][:q] == c.goal["pools"][name] for name, q in zip(c.names, c.q, strict=True)),
             "frozen matching old physical names")
        h, arcs, p = grow(c, past["core"], past["allocation"], 1, 8, 2, t, pools, count)
        need(p["overhead"] == [0, 2, 4] and p["columns"] == 6 + sum(t), "zero and independent quota growth")
        out[k] = enlarged_endpoint(target, h, arcs, meter, count) | dict(origin=origin, increments=t, plan=p)

    for k, h, arcs in (("P5zero", (4, 0, 2), [(1, 3, 0), (3, 1, 2)]), ("Singleton", (0,), [])):
        c = cores[k]
        verdict, w = c.check(h, h.index(0), count)
        need(verdict == "retained", "inherited zero quota or m=0 guard")
        out[k] = endpoint(c, h, w, arcs, meter, count) | dict(core=h)

    c = cores["F31"]
    h, arcs = initial(31)
    need(fold(32, 0) == (0, 0) and fold(32, 32) == (1, 0) and fold(32, 16) == (0, 16)
         and fold(31, 16) == (1, 15), "zero and midpoint parity slots")
    refuses(lambda: unfold(32, (1, 16)), "unique literal folded slot")
    refuses(lambda: types((0, 30, 2), 31, 1), "actual endpoint-band coordinate")
    refuses(lambda: pair_indices([(0, 0), (1, 0), (0, 1)], 0, 2, 8, 3, 1),
            "opposite actual host types for paired switch")
    wrong_h, wrong = initial(31, 8)
    need(not any((fold(31, x)[1] <= 8) != (fold(31, d)[1] <= 8) for x, d, _ in wrong),
         "adverse seam has no crossing arcs at all")
    refuses(lambda: certify(c, wrong_h, wrong, 1, 8, 2, count), "literal pure seam crossing pattern")
    refuses(lambda: certify(c, h, arcs[:-1] + [arcs[0]], 1, 8, 2, count), "literal distinct exact arc and actual host")
    a, b, _ = arcs[0]
    refuses(lambda: certify(c, h, [(a, b, 99)] + arcs[1:], 1, 8, 2, count), "literal distinct exact arc and actual host")
    refuses(lambda: certify(c, h, arcs, 1, 3, 2, count), "actual guarded interior seam and mixed active hosts")
    probe = reconstruct(named["F31"], {"bounded_low": (0, 2, 1), "supplied": h}, meter, bounds)
    need(probe["certificate"]["source"] == "supplied" and
         [p["proposed"] for p in probe["strata"]["0"].values()] == [1, 1], "actual fixed interleaving and allocator")
    enumerated = []
    for radius, expected in ((1, 16), (2, 64)):
        frame = list(proposals(c, h, 0, 1, radius, count))
        need(len(frame) == expected and all(len(x[1]) == radius and x[0][0] == 0 for x in frame),
             "bounded actual reference-coordinate proposal menu")
        enumerated.append(expected)
    for key in ("proposals", "allocations", "generated", "expanded", "events"):
        counter = Count(meter, bounds | {key: 1})
        kind = None if key == "events" else key
        counter(1, kind)
        try:
            counter(1, kind)
        except CaseCap as error:
            need(str(error) == key and counter.totals[key] == 1, "prospective exact cap")
        else:
            raise ValueError("fixed cap overrun accepted")
    return dict(certificates=out, fixed_costs=costs, counters=count.record(), probe=probe["certificate"],
                schedule=probe["strata"], one_two_counts=enumerated, fixed_fixture_groups=23)
