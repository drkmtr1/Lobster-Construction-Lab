"""Prespecified D288 operands and independent named-spectrum audit."""
from collections import Counter
from itertools import permutations, product
from math import factorial

from research.d281_sibling_inflation import model as named
from research.d284_dormant_banks.audit import require, spectra
from research.d288_paired_reduction import model

FIXTURES = ("strict", "singleton-host", "singleton-leaf", "base-cases",
            "unit-sweeps", "dilation", "opposite-positive", "star",
            "invalid-allocation", "components", "structural-census", "structural-guards",
            "retained-regressions", "raw-receipt", "stale", "interrupted")
STRICT = [[3,3],[]]
STRICT_G = {"s:0":0,"b:0:0":4,"b:0:1":2,"l:0:0:1":1,"l:0:1:1":3}
REGISTRY = [[[3,5],[]],[[3],[3],[],[]],[[3],[],[],[5]],[[3,0],[3,0]],
            [[2],[],[3]],[[3,0,0],[],[],[3]],[[3],[],[1],[],[3],[]]]


def roster(charge):
    cases = (
        ("strict",STRICT,None),
        ("singleton-host",[[0,0,0,0]],"s:0"),
        ("singleton-leaf",[[0,0]],"b:0:1"),
        ("single",[[]],"s:0"),
        ("edge",[[],[]],None),
        ("even-units",[[1,1],[],[1],[]],None),
        ("odd-units",[[1],[],[],[1,1],[]],"s:4"),
        ("dilation",[[3,3]+[0]*18,[]],None),
        ("opposite-positive",[[3],[],[3,1,1,1],[]],None),
        ("star-negative",[[1,1,0,0,0]],None),
        ("star-residue-one",[[0,0,0]],None),
        ("star-residue-two",[[1,0,0,0]],None),
    )
    rows = []
    for id, profile, singleton in cases:
        g = [named.original(p) for p in (profile,profile[::-1])]
        charge(sum(len(row["vertices"]) for row in g))
        rows.append(dict(id=id,profile=profile,singleton=singleton,digests=[named.identity(x) for x in g]))
    return {"cases":rows,"fixtures":list(FIXTURES),"science":{
            "disposition":"ANALYTICAL_EXCLUSION","named_views_frozen":0,"traversals":0}}


def rejected(call, reason):
    try:
        call()
    except ValueError as err:
        require(str(err) == reason, f"unexpected adverse path: {err}")
    else:
        raise ValueError(f"unexpected pass: {reason}")


def literal(core, labels, flip, charge):
    """Independently permute supplied fixed pool labels over actual extra identities."""
    singleton = core["singleton"]
    m = 2*len(labels)-1-2*int(singleton is not None)
    missing = {abs(m-4*labels[e]) for e in core["extras"]}
    extras = [[(labels[e],v) for e,v in core["extras"].items()
               if core["parity"][v] ^ flip == bit] for bit in (0,1)]
    values = [[x for x,_ in pool] for pool in extras]
    for left, right in product(*(permutations(pool) for pool in values)):
        charge(1)
        mates, weights = {}, []
        for perm, pool in zip((left,right),extras,strict=True):
            for x, (_,v) in zip(perm,pool,strict=True):
                mates[x] = v
                b = labels[core["representative"][v]]
                weights.append(abs(m-2*(x+b)))
        if set(weights) == missing and len(weights) == len(missing):
            return mates
    return None


def allocation(core, g, flip, meter):
    _, _, quotas, _, options = model.inventory(core,g,flip)
    result = model.components(set(options),options,quotas,meter.charge)
    direct = literal(core,g,flip,meter.charge)
    require((result is None) == (direct is None), "literal/component feasibility agreement")
    return result


def case_program(row, meter):
    key, profile, singleton = (row[x] for x in ("id","profile","singleton"))
    core = model.quotient(profile,singleton)
    if key == "star-negative":
        extra = "b:0:3"
        for g in ({"s:0":0,"b:0:0":2,"b:0:1":3,extra:1},
                  {"s:0":3,"b:0:0":0,"b:0:1":1,extra:2}):
            require(all(allocation(core,g,flip,meter) is None for flip in (0,1)), "exact star fixtures")
        out = {"s:0":0,"b:0:0":2,"b:0:1":4,"l:0:0:0":3,"l:0:1:0":1,
               "b:0:2":5,"b:0:3":6,"b:0:4":7}
        return [{"kind":"ordinary","labels":out}]
    if key == "dilation":
        g = {v:3*x for v,x in STRICT_G.items()}
        fresh = sorted(set(range(14))-set(range(0,14,3)))
        g.update(zip((f"b:0:{j}" for j in range(2,20,2)),fresh,strict=True))
        mates = {3:"b:0:1",9:"b:0:0"} | {x:"s:0" for x in fresh}
        _,_,_,_,options = model.inventory(core,g)
        require(not any(v=="b:0:0" and out==3 for out,v in options[3]), "scaled fixed output")
        return [dict(kind="dilation",g=g,mates=mates,flip=0,labels=model.lift(core,g,mates))]
    if key == "strict":
        g = STRICT_G
    elif key == "singleton-host":
        g = {"s:0":2,"b:0:0":0,"b:0:2":1}
    elif key == "singleton-leaf":
        g = {"s:0":0,"b:0:1":1}
    elif key == "opposite-positive":
        g = {"s:0":4,"s:2":0,"b:0:0":2,"l:0:0:1":5,"b:2:0":8,
             "l:2:0:1":3,"b:2:1":1,"b:2:2":6,"b:2:3":7}
    elif key == "star-residue-one":
        g = {"s:0":0,"b:0:1":1}
    elif key == "star-residue-two":
        g = {"s:0":2,"b:0:0":0,"b:0:2":1}
    else:
        g = model.sweep(core, singleton or core["spine"][0])
    results = []
    for flip in ((0,1) if key in ("strict","opposite-positive") else (0,)):
        mates = allocation(core,g,flip,meter)
        require(mates is not None,"independently specified positive")
        out = model.lift(core,g,mates,flip)
        if key == "strict":
            require(mates=={1:"b:0:1",3:"b:0:0"} and
                    [model.tau(1,4,9),model.tau(3,2,9)]==[2,2],"same-auxiliary strict witness")
            expected = {"s:0":0,"s:1":9,"b:0:0":8,"b:0:1":4}
            expected.update((f"l:0:{j}:{k}",x) for j,values in enumerate(((1,2,3),(5,6,7)))
                            for k,x in enumerate(values))
            require(out==({v:9-x for v,x in expected.items()} if flip else expected),
                    "Director's exact named labels")
        results.append(dict(kind="paired",g=g,mates=mates,flip=flip,labels=out))
    return results


def controls(meter):
    core = model.quotient([[3],[3]])
    g = {"s:0":0,"b:0:0":4,"l:0:0:1":1,"b:1:0":2,"l:1:0:1":3}
    require(all(allocation(core,g,f,meter) is None for f in (0,1)), "opposite pool output clash")
    strict = model.quotient(STRICT)
    rejected(lambda:model.lift(strict,STRICT_G,{1:"s:0",3:"b:0:1"}),
             "exact mate indices and actual host quotas")
    rejected(lambda:model.lift(strict,STRICT_G,{1:"b:0:0"}),
             "exact mate indices and actual host quotas")
    # Two legal options collide on output two; output three remains uncovered.
    shared = {2:[(2,"a")],3:[(2,"b")]}
    require(model.components({2,3},shared,{"a":1,"b":1},meter.charge) is None,
            "global output imbalance across parity pools")
    pair = {5:[(1,"a"),(2,"b")],6:[(1,"b"),(2,"a")]}
    require(model.components({1,2},pair,{"a":2,"b":0},meter.charge)=={5:"a",6:"a"} and
            model.components({1,2},pair,{"a":0,"b":2},meter.charge)=={5:"b",6:"b"} and
            model.components({1,2},pair,{"a":1,"b":1},meter.charge) is None,"parallel cycle and quotas")
    tree = {4:[(1,"a"),(1,"b")],5:[(1,"a"),(2,"b")],6:[(2,"a"),(3,"b")]}
    require(model.components({1,2,3},tree,{"a":1,"b":2},meter.charge)=={4:"a",5:"b",6:"b"},
            "forced tree and coincident output menu")
    rejected(lambda:model.quotient([[2,2,0]]),"unavailable forced spine parent")
    rejected(lambda:model.quotient([[0,0]],"b:0:9"),"actual singleton")
    rejected(lambda:model.quotient([[0,0]]),"singleton order parity")
    rejected(lambda:model.quotient([[0],[],[0],[]]),"odd eligible spine run")
    cases = [model.quotient(p) for p in REGISTRY]
    pools = [[sum(c["parity"][v]==b for v in c["extras"].values()) for b in (0,1)] for c in cases]
    orders = [len(c["members"]) for c in cases]
    require(pools==[[3,0],[1,1],[3,0],[2,0],[0,2],[3,0],[2,0]] and orders==[6,6,7,6,5,7,8],
            "exact structural registry")
    require(all(named.is_caterpillar({"vertices":c["members"],"edges":c["edges"]}) for c in cases),
            "paired auxiliary caterpillars")
    leaves = sum(factorial(n) for n in orders)
    prefixes = sum(sum(factorial(n)//factorial(j) for j in range(n+1)) for n in orders)
    require((leaves,prefixes)==(52680,143198),"registry permutation and prefix ceilings")
    return {"orders":orders,"pools":pools,"potential_permutations":leaves,
            "potential_prefixes":prefixes,"fixed_controls":"PASS","science_visits":0}


def audit(roster, records, meter):
    require(records.keys() == {row["id"] for row in roster["cases"]}, "exact archive case roster")
    totals = Counter()
    for row in roster["cases"]:
        key = row["id"]
        count = 2 if key in ("strict","opposite-positive") else 1
        require(len(records[key]) == count, "exact archive orientation count")
        for rec in records[row["id"]]:
            spectra(row["profile"],rec["labels"],row["digests"],rec["certificates"],meter,totals,"fixed")
    return dict(totals)


def run(roster, path, meter):
    records = {}
    for row in roster["cases"]:
        evidence = case_program(row,meter)
        for rec in evidence:
            rec["certificates"] = named.exact_pair(row["profile"],rec["labels"],row["digests"],meter)
        records[row["id"]] = evidence
    meter.write(path/"CONTROLS.json",controls(meter))
    meter.write(path/"NAMED_CERTIFICATES.json",records)
    reopened,_,_ = meter.read(path/"NAMED_CERTIFICATES.json")
    report = audit(roster,reopened,meter)
    meter.write(path/"FIXED_AUDIT.json",report)
    return report | {"fixtures":len(FIXTURES),"scientific_nodes":0}
