"""Fixed physical controls for marked selection, partial growth and affine readiness."""

from research.d293_compact_spectrum.fixed import rejected
from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count
from research.d303_core_spectrum_exchange.search import endpoint
from research.d304_folded_column_growth import strip
from research.d305_consistent_band_supply import affine

from . import cohort, growth, search, symbolic


BOUNDS = dict(events=200_000, proposals=600, allocations=75, generated=6000, expanded=6000,
              cpu_seconds=30, wall_seconds=60)
RECIPE = {"recipe": "F96/F97/F112 supplied; marked DP and rational grid; two-root fixed affine and cap controls"}


def literal_fixture(key, rows, meter):
    count = Count(meter, BOUNDS)
    case = rows[key]
    core = Core(case, count)
    h, retained, expected, increments = cohort.FIXED_GROWTH[key]
    q = core.q
    zero = core.names.index(case["root"])
    growing = {core.names.index(u) for u in case["growing"]}
    used = set(h) | {x for _, x in retained}
    arcs = [(x, abs(x - h[v]), v) for v, x in retained]
    arcs.extend((x, x, zero) for x in range(1, core.m + 1) if x not in used)
    base = search.named_certificate(case, core, h, core.magnitudes(h, count), arcs, meter, count)
    need(base["threshold"] == list(expected) and q[1] == expected[1] == 1, "exact independent fixed threshold")
    bigger = rows[key + "-grown"]
    large = Core(bigger, count)
    args = (core, h, base["allocation"], case["B"], case["seam"], zero)
    bad = list(increments)
    bad[1] = 1
    rejected(lambda: growth.grow(*args, bad, large.goal["pools"], growing, count),
             "actual marked hosts and selected increments")
    roles = strip.types(h, core.m, case["B"])
    rejected(lambda: growth.plan(core, roles, zero, case["B"], growing, increments, count, buffer=1),
             "actual opposite buffer in grow set")
    broken = [a.copy() for a in base["allocation"]]
    broken[0]["leaf"] = base["allocation"][-1]["leaf"]
    rejected(lambda: growth.grow(core, h, broken, case["B"], case["seam"], zero, increments,
                                 large.goal["pools"], growing, count), "physical old receipt names")
    h2, names, info = growth.grow(*args, increments, large.goal["pools"], growing, count)
    new_arcs = [(a["label"], a["difference"], core.names.index(a["host"])) for a in names]
    final = endpoint(large, h2, large.magnitudes(h2, count), new_arcs, meter, count)
    need(final["allocation"] == names and large.q[1] == q[1], "exact retained names and fixed quota")
    for cut in info["outer_cuts"]:
        _, mask = strip.certify(large, h2, new_arcs, case["B"], cut, zero, count)
        need(not mask, "both guarded outer pure zero seams")
    return {"base": base, "grown": final | {"core": h2}, "increments": increments, "splice": info}


def exercise(rows, meter):
    out = {key: literal_fixture(key, rows, meter) for key in cohort.FIXED_GROWTH}
    c = Count(meter, BOUNDS)
    full = Core(rows["F112-grown"], c)
    arithmetic = {}
    for key in ("F96", "F97", "F112"):
        row = rows[key + "-grown"]
        actual = Core(row, c)
        selected = {actual.names.index(u) for u in row["growing"]}
        kept = symbolic.retained(actual, 0, selected, c)
        need(kept["quota"][1] == 1 and set(kept["high"]) & (selected - {0}) and
             all(k <= q for k, q in zip(kept["quota"], actual.q, strict=True)),
             "literal fixed high count, actual retained names and marked path")
        if key in ("F96", "F97"):
            need(kept["midpoints"] and kept["m"] % 2 == actual.m % 2, "delayed midpoint of either parity")
        arithmetic[key] = kept
    adverse = Core(rows["Unmarked"], c)
    _, e, p, _, picked = symbolic.marked(adverse, 0, {0, 4}, c)
    need(e[1] == (2,) and e[3] is None and p[1] is None and picked is None,
         "E without P and inactive midpoint refusal")
    need(symbolic.marked(full, 0, {0}, c)[4] is None, "single grow host needs separate append")
    rejected(lambda: symbolic.marked(full, 0, set(), c), "actual active marked roots")
    need(symbolic.reduction_trace((1, 3, 20), lambda j, P: 4 + P + j, c) ==
         ([(0, 4, 0), (1, 6, 1), (4, 10, None)], [2]), "literal frozen-coordinate reduction")
    singleton = Core(rows["Singleton"], c)
    need(search.screen(singleton, (0,), 0, c) == ("retained", ()), "empty spectrum guard")
    need(search.screen(full, (False, 112, 108, 2), 0, c)[0] == "coordinates", "boolean label refused")
    rejected(lambda: affine.position(0, 1.5, 0), "literal integer band type and offset")
    rejected(lambda: affine.difference((1, 0), (0, 48), 48), "coincident distinct affine expressions")

    small = rows["Fsmall"]
    positive = search.reconstruct(small, meter, BOUNDS)
    need(positive["status"] == "PROVISIONAL_SUPPLIED", "literal disjoint two-root positive")
    depth = search.reconstruct(small, meter, BOUNDS, local=(5_000_000, 1))
    need(depth["status"] == "INCOMPLETE" and len(depth["capped_allocations"]) >= 2 and
         all(x["expanded"] == 1 and x["reason"] == "allocation expanded" for x in depth["capped_allocations"]),
         "exact local node refusal and continuation")
    events = search.reconstruct(small, meter, BOUNDS, local=(1, 100_000))
    need(len(events["capped_allocations"]) >= 2 and all(x["events"] <= 1 and x["reason"] == "allocation events"
                                                       for x in events["capped_allocations"]),
         "exact local event refusal and continuation")
    shared = search.reconstruct(small, meter, BOUNDS | {"proposals": 4})
    need(shared["shared_cap"] == "proposals" and shared["counters"]["proposals"] == 4 and
         {p["root"]: p["attempts"] for p in shared["patterns"].values()} == {"r": 1, "w": 1},
         "both root streams receive first offset under one prospective cap")
    spec = small["branches"][0]
    core = Core(spec, c)
    a = ((0, 0), (2, 1))
    need(affine.allocate(core, a, ((2, 1),), 0, spec["B"], c)[0] is None,
         "prior tagged Count regression and absent unique midpoint for odd host")
    guard = Count(meter, BOUNDS | {"events": 1})
    guard()
    try:
        guard()
    except CaseCap as fault:
        need(str(fault) == "events" and guard.totals["events"] == 1, "prospective event refusal")
    else:
        raise ValueError("missing face guard")
    return dict(fixed_groups=30, supplied=out, arithmetic=arithmetic, searched=positive,
                local_depth=depth, local_events=events, shared_schedule=shared)


def repair_fixture(rows, meter):
    """Repeat only the affected F112 splice through the fresh native admission."""
    return dict(fixed_groups=5, supplied={"F112": literal_fixture("F112", rows, meter)})
