"""Disjoint fixed positive and adverse controls, without registered case search."""

from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.allocator import allocate, options
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count
from research.d303_core_spectrum_exchange.search import endpoint, reconstruct


EXPECTED = {
    "P4": ((0, 2), (3, 1)),
    "A12fixed": ((9, 2, 11, 0, 10, 1), (6, 8, 4, 5, 3, 7)),
    "P5root": ((4, 0, 2), (1, 3)),
    "Star": ((0,), (1, 2, 3)),
    "Edge": ((0, 1), ()),
    "Singleton": ((0,), ()),
}


def refuses(action, message):
    try:
        action()
    except ValueError as error:
        need(str(error) == message, "specific adverse reason")
    else:
        raise ValueError("expected adverse control rejection")


def exercise(cases, seed_rows, meter):
    bound = dict(events=100_000, proposals=128, allocations=64, generated=4096, expanded=4096,
                 wall_seconds=30, cpu_seconds=20)
    count = Count(meter, bound)
    cores = {g["key"]: Core(g, count) for g in cases}
    primary = {}
    for name, (h, supplied) in EXPECTED.items():
        core = cores[name]
        verdict, w = core.check(h, h.index(0), count)
        need(verdict == "retained", "fixed positive core screen")
        before = dict(count.totals)
        arcs = allocate(core, h, w, h.index(0), count)
        need(arcs is not None, "fixed constructive residual agrees with exact allocator")
        known = []
        values = iter(supplied)
        for v, q in enumerate(core.q):
            for _ in range(q):
                x = next(values)
                known.append((x, abs(x - h[v]), v))
        need(next(values, None) is None, "fixed supplied physical quotas")
        record = endpoint(core, h, w, sorted(known), meter, count)
        # Check the actual output of the allocation branch as a second genuine endpoint.
        alternate = endpoint(core, h, w, arcs, meter, count)
        primary[name] = dict(supplied=record, primary=alternate, coords=h,
                             solver_cost={k: count.totals[k] - before[k] for k in before})

    p4 = cores["P4"]
    need(p4.check((0, 3), 0, count)[0] == "parity" and p4.marked(0, count) == {0}
         and p4.marked(1, count) == {0}, "odd size cut parity and rerooting")
    p3 = cores["P3core"]
    need(p3.parity((0, 2, 3), count) == 0 and p3.check((0, 2, 3), 0, count)[0] == "tail",
         "parity-passing forced tail control")
    need(p3.check((0, 2, 5), 0, count)[0] == "extreme", "actual missing extreme core edge")
    reason, weights = p3.check((2, 0, 5), 1, count)
    need(reason == "retained" and weights == (2, 5) and
         allocate(p3, (2, 0, 5), weights, 1, count) is None, "parity-passing missing residual difference")
    p5 = cores["P5root"]
    need(p5.marked(1, count) == {0, 1} and p5.marked(0, count) == {1}, "even size rooted cut changes")
    forward, _ = options(p4, (0, 2), (2,), 0, count)
    need(forward[1] == [(1, 1, 0), (1, 1, 1)], "retained distinct parallel actual colors")
    need(p4.check((0, 0), 0, count)[0] == "coordinates"
         and p3.check((0, 1, 2), 0, count)[0] == "spectrum"
         and p4.check((False, 2), 0, count)[0] == "coordinates", "label/weight/type guards")
    a = cores["A12fixed"]
    h = (0, 5, 2, 3, 1, 4)
    need(tuple(seed_rows["A12fixed"]["L"]) == h, "fixed independent core seed")
    exchanges = []
    for core, before, cuts, eps, signed, after, shifts in (
            (p4, (0, 3), (0,), (1, -1), (2,), (0, 2), (0, 5)),
            (a, h, (0, 2), (1, -1, 1), (1, 6), (0, 1, 4, 10, 5, 2), (0, 6, 7))):
        old = core.magnitudes(before, count)
        frame = core.frame(cuts, before.index(0), count)
        need(core.checked_edit(before, frame, cuts, eps, signed, old, count) == (after, shifts),
             "fixed signed exchange and reflected components")
        exchanges.append(dict(case=core.goal["row"]["case"], seed=before, core=after, cuts=cuts,
                              eps=eps, signed=signed, offsets=shifts))

    refuses(lambda: a.frame((0, 0), 0, count), "actual ordered core cuts")
    refuses(lambda: a.checked_edit(h, a.frame((0, 2), 0, count), (0, 2), (1, 1, 1), (3, 5),
                                  a.magnitudes(h, count), count), "distinct core replacement weights")
    refuses(lambda: endpoint(p4, (0, 2), (2,), [(1, 1, 0), (3, 3, 0)], meter, count), "literal host quota")
    refuses(lambda: endpoint(p4, (0, 2), (2,), [(1, 1, 1), (1, 3, 0)], meter, count),
            "exact residual label, weight and physical host")
    for key in ("proposals", "allocations", "generated", "expanded", "events"):
        tiny = Count(meter, bound | {key: 1})
        kind = None if key == "events" else key
        tiny(1, kind)
        try:
            tiny(1, kind)
        except CaseCap as error:
            need(str(error) == key and tiny.totals[key] == 1, "prospective cap")
        else:
            raise ValueError("counter accepted overrun")
    one = Count(meter, bound)
    tiny_edits = list(p4.proposals("P", (0, 3), 1, one))
    need(len(tiny_edits) == 12 and sum(not item[-1] for item in tiny_edits) == 4,
         "both signed orientations and parity candidates on a fixed original")
    probe = reconstruct(cases[0], seed_rows["P4"], meter, bound)
    need(probe["status"] == "PROVISIONAL_SUPPLIED" and
         all(row["proposed"] == 1 for row in probe["strata"]["0"].values()) and
         all(row["proposed"] > 0 for row in probe["strata"]["1"].values()) and
         not any(row["proposed"] for row in probe["strata"]["2"].values()), "fixed fair stage traversal")
    return dict(endpoints=primary, exchanges=exchanges, proposal_control=one.record(),
                fixed_fixture_groups=26, counters=count.record(), shared_schedule=probe)
