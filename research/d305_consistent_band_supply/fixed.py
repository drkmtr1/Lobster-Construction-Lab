"""Fixed-only D.1 controls for the used affine and named reconstruction paths."""

from research.d293_compact_spectrum.fixed import rejected
from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count
from research.d303_core_spectrum_exchange.search import endpoint

from . import affine, search, symbolic


BOUNDS = dict(events=90_000, proposals=300, allocations=50, generated=3000, expanded=3000,
              cpu_seconds=30, wall_seconds=60)
RECIPE = {"recipe": "given F96/F97, independent Fsmall and FPair, exact local and shared limits"}


def literal_positive(spec, meter):
    count = Count(meter, BOUNDS)
    core = Core(spec, count)
    T, eta = divmod(core.m, 2)
    h = ((0, 0), (2, 0), (0, 4), (2, -4))
    w = tuple(affine.difference(h[u], h[v], T) for u, v in core.edges)
    route = [("host", 2, (0, 2), (0, 2), 2), ("host", 3, (1, -2), (1, -2), 3)]
    candidate = search.certificate(spec, core, h, w, 0, route, meter, count)
    need(candidate["core"] == [0, 96, 4, 92] and candidate["eta"] == eta and not candidate["mask"],
         "literal handed physical odd/even control")
    return candidate


def exercise(rows, meter):
    fixtures = {r["key"]: r for r in rows}
    charge = meter.charge
    certs = {key: literal_positive(fixtures[key], meter) for key in ("F96", "F97")}
    rational = {}
    for key in ("F96", "F97", "FPair"):
        core = Core(fixtures[key], charge)
        result = symbolic.retained(core, 0, charge)
        choices = {}
        for v, q in enumerate(result["quotas"]):
            names = core.goal["pools"][core.names[v]]
            need(q <= len(names), "fixed actual retained names are available")
            for i in range(q):
                choices[f"retained:{core.names[v]}:{i}"] = names[i]
        rational[key] = result | {"name_map": choices}
    need(rational["F96"]["m"] % 2 == 0 and rational["F97"]["m"] % 2 == 1 and
         rational["F96"]["midpoints"] and not rational["FPair"]["midpoints"],
         "rational singleton, pair and parity paths")

    adverse = Core(fixtures["P3adverse"], charge)
    h = (0, 1, 3)
    need(adverse.check(h, 0, charge)[0] == "retained", "earlier capacity and parity pass")
    need(search.screen(adverse, h, 0, charge)[0] == "maximum core adjacency",
         "strict maximum-core adjacency rejection at H<m")
    need(symbolic.selection(adverse, 0, charge)[2] is None, "inactive odd child count")
    singleton = Core(fixtures["Singleton"], charge)
    need(search.screen(singleton, (0,), 0, charge) == ("retained", ()), "singleton empty spectrum")
    need(search.screen(adverse, (False, 1, 3), 0, charge)[0] == "coordinates", "boolean label rejected")
    need(search.screen(adverse, (0, 1, 1), 0, charge)[0] == "coordinates", "repeated coordinate rejected")
    rejected(lambda: affine.position(True, 1, 0), "literal integer band type and offset")
    rejected(lambda: affine.position(0, 1.5, 0), "literal integer band type and offset")
    rejected(lambda: affine.position(3, 1, 0), "literal integer band type and offset")
    rejected(lambda: affine.difference((1, 0), (0, 48), 48), "coincident distinct affine expressions")
    rejected(lambda: affine.difference((2, -100), (0, 1), 48), "affine sign order stable at scale")

    charge(8)
    f = Core(fixtures["F96"], charge)
    h = ((0, 0), (2, 0), (0, 5), (2, -2))
    w = tuple(affine.difference(h[u], h[v], 48) for u, v in f.edges)
    need(affine.allocate(f, h, w, 0, 5, Count(meter, BOUNDS))[0] is None, "missing weight defect option")
    rejected(lambda: endpoint(f, (0, 96, 4, 92), (96, 92, 4), [(2, 2, 3)], meter, charge),
             "exact residual label, weight and physical host")

    positive = search.reconstruct(fixtures["Fsmall"], meter, BOUNDS)
    need(positive["status"] == "PROVISIONAL_SUPPLIED", "actual restricted fixed positive, no supplied seed")
    depth_cap = search.reconstruct(fixtures["Fsmall"], meter, BOUNDS, local=(1_000_000, 1))
    need(depth_cap["status"] == "INCOMPLETE" and depth_cap["shared_cap"] is None and
         len(depth_cap["capped_allocations"]) >= 2 and
         all(row["expanded"] == 1 and row["reason"] == "allocation expanded"
             for row in depth_cap["capped_allocations"]), "prospective call cap and predetermined continuation")
    event_cap = search.reconstruct(fixtures["Fsmall"], meter, BOUNDS, local=(1, 20_000))
    need(len(event_cap["capped_allocations"]) >= 2 and all(row["events"] <= 1 and
          row["reason"] == "allocation events" for row in event_cap["capped_allocations"]),
         "prospective call event stop before affine options")
    shared = search.reconstruct(fixtures["F96"], meter, BOUNDS | {"proposals": 10})
    need(shared["status"] == "INCOMPLETE" and shared["shared_cap"] == "proposals" and
         shared["counters"]["proposals"] == 10 and
         [r["attempts"] for r in shared["patterns"].values() if r["mixed"]] == [2, 2, 2],
         "production schedule interleaves partial attempts under one shared cap")

    small = Count(meter, BOUNDS | {"events": 1})
    small()
    try:
        small()
    except CaseCap as err:
        need(str(err) == "events" and small.totals["events"] == 1, "prospective event refusal")
    else:
        raise ValueError("missing exact case guard")
    return dict(fixed_groups=24, supplied=certs, arithmetic=rational, searched=positive,
                local_depth=depth_cap, local_events=event_cap, shared_schedule=shared)
