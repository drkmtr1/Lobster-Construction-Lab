"""Executed disjoint exact-arithmetic, original and partial-growth fixture controls."""

from fractions import Fraction

from research.d293_compact_spectrum.fixed import rejected
from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import Core
from research.d303_core_spectrum_exchange.search import endpoint
from research.d304_folded_column_growth.strip import certify
from research.d306_sparse_preserving_growth.growth import grow
from research.d306_sparse_preserving_growth.symbolic import marked

from .cohort import barriers
from .linear import Budget, LocalCap, feasibility, kernel, operand
from .search import Retained, SYSTEM, count_for, finish, formal, reconstruct, solve_system


BOUNDS = dict(events=1_200_000, proposals=4000, systems=300, rows=8000, generated=10000, expanded=10000,
              cpu_seconds=70, wall_seconds=100)
RECIPE = {"fixed": "literal F96/F97 and grown F126/F129; formal-wide F1024; P3; two structural and exact arithmetic controls"}
SLOPES = (0, 2, 0, 2, 2, 1)
OFFSETS = (0, 0, 2, -2, -4, -1)
SIGNATURE = ((0, 1, 1), (2, 1, 3), (2, 3, 4), (4, 3, 2), (5, 3, 5))


def exact(rows, slopes, count):
    local = Budget(count, SYSTEM)
    forms = kernel(rows, len(slopes) - 1, local)
    return operand([(0,) * len(forms[0]), *forms], slopes, local)


def expect_stop(reason, thunk):
    try:
        thunk()
    except LocalCap as exc:
        need(str(exc) == reason, "literal local refusal reason")
    else:
        raise ValueError("missing prospective local refusal")


def supplied(rows, key, target, meter, count):
    spec = rows[key]
    inst = Retained(spec, count)
    h = finish(inst, SLOPES, SIGNATURE, OFFSETS, {"given": True}, meter, count)
    expected = [115, 0, 0, 2] if key == "F96" else [118, 0, 0, 2]
    need(h["B"] == 5 and h["threshold"] == expected, "independent fixed growth threshold and bounds")
    core = Core(spec, count)
    big = Core(rows[target], count)
    rec = h["literal"]
    H, named, splice = grow(core, rec["core"], rec["allocation"], 5, 20, 0, (1, 0, 0, 2),
                            big.goal["pools"], {0, 3}, count)
    triples = [(a["label"], a["difference"], big.names.index(a["host"])) for a in named]
    grown = endpoint(big, H, big.magnitudes(H, count), triples, meter, count)
    need(grown["allocation"] == named and all(not certify(big, H, triples, 5, c, 0, count)[1]
                                            for c in splice["outer_cuts"]), "literal fixed leaf names and renewed seams")
    return dict(begin=h, grown=grown | {"core": H}, splice=splice)


def exercise(rows, meter):
    count = count_for(meter, BOUNDS)
    pair = {key: supplied(rows, key, target, meter, count)
            for key, target in (("F96", "F126"), ("F97", "F129"))}
    wide = finish(Retained(rows["F1024"], count), SLOPES, SIGNATURE, tuple(100 * x for x in OFFSETS),
                  {"given": True}, meter, count)
    need(wide["B"] == 401 and wide["literal"] is None and wide["minimum_m"] == 6416,
         "wide affine operand without enlarged original or checker")

    structure = {}
    for key in ("OddPath", "TwoOffPath", "P3"):
        spec = rows[key]
        core = Core(spec, count)
        chosen = {core.names.index(v) for v in spec["growing"]}
        _, e, p, _, child = marked(core, core.names.index(spec["root"]), chosen, count)
        z, pieces = barriers(spec, count)
        admits = child is not None
        need(admits == any(len(set(component) & set(spec["growing"])) >= 2 for component in pieces)
             and admits == (key != "P3"), "literal barrier and marked construction comparison")
        if key == "TwoOffPath":
            need(e[2] is None and e[3] is None and p[1] == (6,), "two off-path unavailable nonleaf children")
        structure[key] = dict(Z=z, components=pieces, marked=admits)

    forced = exact(((1, -1),), (0, 2, 2), count)
    need(forced == (None, "forced collision"), "same-coefficient forced collision")
    infeasible = exact(((1, 1, 0),), (0, 0, 0, 2), count)
    need(infeasible == (None, "positive lows infeasible"), "nontrivial kernel with contradictory positive lows")
    z, diag = exact((), (0, 0, 2, 2), count)
    need(z[1] > 0 and z[2] != z[3] and diag["epsilon"] != [0, 1], "generic perturbation needed")
    z2, no_lows = exact((), (0, 2, 2), count)
    need(z2[1] != z2[2] and no_lows["low_point"] == [[0, 1], [0, 1]], "vacuous positive lows")
    lc = Budget(count, SYSTEM)
    x = feasibility([(Fraction(1), Fraction(0)), (Fraction(-1, 2), Fraction(1)), (Fraction(0), Fraction(1)), (Fraction(2), Fraction(-1, 2))], 2, lc)
    need(x == [Fraction(1), Fraction(3, 2)] and lc.rows > 4, "mixed-pivot exact rational reverse bounds")
    stale_operand = list(SIGNATURE)
    stale_operand[0] = (0, 1, 3)
    inst = Retained(rows["F96"], count)
    rejected(lambda: formal(inst, SLOPES, stale_operand, OFFSETS, count), "actual edge ownership bijection")
    stale_operand[0] = (0, True, 1)
    rejected(lambda: formal(inst, SLOPES, stale_operand, OFFSETS, count), "literal signed indices")
    stale_operand[0] = SIGNATURE[0]
    stale_operand[1] = (3, 1, 3)
    rejected(lambda: formal(inst, SLOPES, stale_operand, OFFSETS, count), "exact signed edge equation")
    rejected(lambda: formal(inst, SLOPES, SIGNATURE, (0,) * 6, count), "physical marked injectivity")
    z3, solved = solve_system(inst, SLOPES, SIGNATURE, Budget(count, SYSTEM))
    need(z3 is not None, "fixed actual exact kernel")
    formal(inst, SLOPES, SIGNATURE, z3, count)

    p3 = Retained(rows["P3"], count)
    p3_options = (
        ((0, 0, 2, 1), ((0, 1, 1), (1, 2, 2), (3, 2, 3))),
        ((0, 2, 2, 0), ((0, 1, 1), (1, 2, 3), (3, 2, 2))),
    )
    for slopes, signed in p3_options:
        bad, reason = solve_system(p3, slopes, signed, Budget(count, SYSTEM))
        need(bad is None and reason == "forced collision", "coefficient-count pass with impossible actual offset")
    mux = dict(key="fixed-formal-menu", branches=[rows["F1024"]])
    positive = reconstruct(mux, meter, BOUNDS)
    need(positive["status"] == "PROVISIONAL_SUPPLIED", "fixed disjoint production search")
    local = reconstruct(mux, meter, BOUNDS | {"systems": 4}, SYSTEM | {"events": 1})
    need(local["shared_cap"] == "systems" and len(local["capped_systems"]) == 4,
         "local cap stays incomplete and prospective bounded continuation")
    expect_stop("elimination rows", lambda: feasibility([(Fraction(1),)], 1, Budget(count, SYSTEM | {"rows": 0})))
    expect_stop("simultaneously live rows", lambda: feasibility([(Fraction(1),)], 1, Budget(count, SYSTEM | {"live": 1})))
    expect_stop("rational bit size", lambda: Budget(count, SYSTEM | {"bits": 8}).mul(Fraction(128), Fraction(4)))
    small = reconstruct(mux, meter, BOUNDS | {"proposals": 1})
    need(small["shared_cap"] == "proposals" and small["counters"]["proposals"] == 1,
         "prospective shared proposal refusal")
    return dict(fixed_groups=29, supplied=pair, formal_wide=wide, structure=structure,
                arithmetic=dict(perturbation=diag, no_lows=no_lows, reverse_point=[[z.numerator, z.denominator] for z in x],
                                fixed_kernel=solved),
                production=positive, capped=local, shared=small)
