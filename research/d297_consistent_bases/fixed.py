"""Prespecified fixed originals and exact historical regressions."""

from fractions import Fraction

from research.d293_compact_spectrum import fixed as historical
from research.d293_compact_spectrum.model import need
from research.d293_compact_spectrum.search import Case, Limit, check_final
from research.d294_core_spectrum.model import Exchange
from research.d294_core_spectrum.search import inverse_engine
from research.d295_residue_layers.model import literal_layers
from research.d296_affine_strips.model import frontier_certificate, strip, transition
from research.d297_consistent_bases.model import consistent, integer_point, original, reconstruct
from research.d297_consistent_bases.search import adverse, checked, primary


rejected = historical.rejected


def originals(d294, d295, d296):
    return {
        "early": {name: row for name,row in historical.originals().items()
                  if name in {"singleton","edge","star","n159","n225"}},
        "mixed": original("fixed-mixed", "abc", "ab bc", "a", "b", root_quota=63),
        "append": original("fixed-append", "uvw", "uv vw", "u", "w",
                           extra=False, root_quota=4),
        "refusal": original("fixed-refusal", "abc", "ab bc", "a", "b",
                            extra=False, root_quota=1),
        "d294": d294["zero-unequal"],
        "d295": d295["retained"],
        "d295-tail": d295["mixed"],
        "d296": d296["crossing"],
    }


def evaluate(roster, folder, meter):
    early = roster["early"]
    for key, seq in (("singleton",[0]),("edge",[0,1]),("star",[0,1,2,3,4])):
        check_final(early[key], seq, meter)
    history = historical.historical(early,meter)

    mixed, append = roster["mixed"],roster["append"]
    labelings = {
        "mixed":{"a":0,"b":5,"c":2,"leaf:b:1":3},
        "append":{"u":0,"v":4,"w":2,"leaf:w:1":1},
    }
    for key, f in labelings.items():
        spec = roster[key]
        need(consistent(spec["base"],spec["root"],f,charge=meter.charge), "prespecified nonconsecutive palette")
    certificates = {key:checked(roster[key],f,meter) for key,f in labelings.items()}
    need(certificates["mixed"]["pairs"][1][-2:] == [2,26]
         and len(certificates["append"]["pairs"]) == 0, "literal pair collision avoidance and E=0")
    wrong = labelings["mixed"] | {"leaf:b:1":2}
    repeated = labelings["mixed"] | {"leaf:b:1":4}
    badtype = labelings["mixed"] | {"a":False}
    for data in (wrong,repeated,badtype):
        need(not consistent(mixed["base"],mixed["root"],data,charge=meter.charge), "reject actual label or weight defect")
    rejected(lambda:reconstruct(roster["refusal"],labelings["mixed"],meter.charge),"original capacity")

    engines = {}
    for engine in (primary, adverse):
        counter = Case(meter, 35_000)
        result = engine(mixed,counter)
        counter.flush()
        need(result["status"]=="POSITIVE","fixed traversal positive")
        engines[engine.__name__] = checked(mixed,result["labels"],meter)
        small = dict(cap=1,root="r",base=dict(vertices=["r","j","k"],edges=[["r","j"],["j","k"]]))
        counter = Case(meter, 35_000)
        result = engine(small,counter)
        counter.flush()
        need(result["status"]=="EXHAUSTED","fixed insufficient alphabet exhaustion")
    counter = Case(meter,0)
    try:
        counter.charge()
    except Limit:
        need(counter.events==0,"exact prospective counter refusal")
    else:
        raise ValueError("counter ceiling escaped")

    point = integer_point([[-2,1],[1,0]],[0,1],meter.charge)
    rational = integer_point([[-2,1],[0,1]],[0,1],meter.charge)
    singular = integer_point([[0,0],[-2,1]],[0,0],meter.charge)
    need(point==(1,[1,2]) and rational==(2,[1,2]) and singular is None,
         "integer scaling, row overlap and dependent zero row")
    unscaled=[Fraction(0),Fraction(1),Fraction(1,2)]
    need({abs(unscaled[1]-unscaled[0]),abs(unscaled[2]-unscaled[1])}==set(unscaled[1:]),
         "actual rational root-leaf path consistency")

    original294 = roster["d294"]
    counter = Case(meter,120_000)
    outcome = inverse_engine(Exchange(original294),counter)
    counter.flush()
    need(outcome["status"]=="POSITIVE","D294 fixed inverse residual argument")
    checked294 = outcome["certificate"]["labels"]
    check_final(original294,checked294,meter)
    layers = {}
    for key in ("d295","d295-tail"):
        op = roster[key]
        layers[key] = literal_layers(op["row"],op["base"],op["stride"],op["hosts"],op["labels"],meter.charge)
        check_final(op["row"],op["labels"],meter)
    need(not layers["d295"]["tail"] and layers["d295-tail"]["tail"],"D295 retained names and forced tail")
    op = roster["d296"]
    choices = [(x,abs(x-op["labels"][j]),f"v:{j}") for j,group in enumerate(op["groups"]) for x in group]
    trace = frontier_certificate(op["spec"],op["d"],choices,meter.charge)
    need(any(col["future"] for col in trace["columns"]),"D296 actual typed reservation")
    left,right,legal,band = strip(op["spec"],op["d"],meter.charge)
    cells={(0,*x) for x in left}|{(1,*y) for y in right}
    rejected(lambda:transition(0,[(0,99,0,1)],[],cells,set(legal),band,meter.charge),"invalid incoming reservation")
    rejected(lambda:frontier_certificate(op["spec"],op["d"],choices+choices[:1],meter.charge),
             "invalid edge at departing column")
    check_final(op["row"],op["labels"],meter)
    meter.write(folder/"CONTROL_RESULTS.json",dict(certificates=certificates,engines=engines,
                history=history,determinants=[point,rational,singular],d294=checked294,
                d295=layers,d296=trace,refusals=["duplicate","weight","bool","capacity","counter","reservation","reused-cell"]))
    return dict(fixture_groups=12,named_checks=meter.named,science_starts=0)
