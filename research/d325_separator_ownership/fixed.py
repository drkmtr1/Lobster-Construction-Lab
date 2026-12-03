"""Bounded disjoint controls for the exact predicates and resource stops."""
from itertools import permutations

from lcl.verify import verify_certificate
from .cohort import adjacency, graph, identity, need, path_record, verify_named
from .model import (all_paths, augment, geometry, min_width, normalizations,
                    ownership, retained_inputs, validate_routes)
from .search import Budget, Traversal, witness


def rejected(operation, message):
    try:
        operation()
    except ValueError as exc:
        need(message in str(exc),"exact adverse reason")
    else:
        raise ValueError("expected exact adverse rejection: "+message)


def literal_key(row, root, leaf, values, charge):
    # No production gap equations or signature encoder, just actual weight ownership.
    charge(24*len(values)**2)
    n=len(values)
    m=n-1
    a=values[root]
    keep={v:x for v,x in values.items() if v!=leaf and not v.startswith("augmentation:")}
    high={x-a:v for v,x in keep.items() if x>2*a}
    ordered=tuple(sorted(keep,key=keep.__getitem__))
    lows=tuple(x for v in ordered if (x:=keep[v])<=2*a)
    edges=[]
    for u,v in row["original"]["edges"]:
        if leaf in (u,v):
            continue
        w=abs(keep[u]-keep[v])
        edges.append(("low",w) if w<=a else ("upper",w-(m-a)) if w>m-a else ("middle",high[w]))
    return (a,ordered,lows,tuple(edges))


def literal_graceful(row,budget):
    names=row["original"]["vertices"]
    edges=row["original"]["edges"]
    max_value=len(names)-1
    results=[]
    for perm in permutations(range(len(names))):
        budget.attempt(final=True)
        budget.charge(18+8*len(edges))
        labels=dict(zip(names,perm,strict=True))
        weights=sorted(abs(labels[u]-labels[v]) for u,v in edges)
        if weights==list(range(1,max_value+1)):
            results.append(labels)
    return results


def literal_comparison(row,budget):
    originals=literal_graceful(row,budget)
    checks=0
    for root, host in row["hosts"].items():
        variants=literal_graceful(host,budget)
        for leaf in host["leaves"]:
            targets={}
            for values in variants:
                if values[root]*2<=len(values)-1:
                    key=literal_key(row,root,leaf,values,budget.charge)
                    targets.setdefault(key,[]).append(values)
            for actual in originals:
                if actual[root]*2>len(actual)-1:
                    continue
                key=literal_key(row,root,leaf,actual,budget.charge)
                found={"I":False,"Z":False,"S":False}
                for target in targets.get(key,()):
                    budget.charge(40+len(actual)*8)
                    high=[v for v in key[1] if actual[v]>2*actual[root]]
                    steps=[target[v]-actual[v] for v in high]
                    found["S"]=True
                    if all(step in (0,1) for step in steps):
                        found["Z"]=True
                        if steps==sorted(steps):
                            found["I"]=True
                answer=min_width(row,root,leaf,actual,budget.charge)
                need(found=={k:k in answer["pairs"] for k in found},
                     "independent literal small q2 placements agree on I Z S")
                checks+=1
    need(checks>0,"nonvacuous disjoint literal comparison")
    return checks


def fixed(meter, originals):
    rows={r["id"]:r for r in originals["rows"]}
    budget=Budget(meter,99_800,19_300_000,54,108,99_000)
    charge=budget.charge
    controls={}
    path=rows["P6"]
    adj=adjacency(path["original"])
    root="p1"
    labels=dict(zip(path["original"]["vertices"],(5,0,4,1,3,2),strict=True))
    check=verify_named(path,labels,charge,meter)
    paths=all_paths(adj,charge)
    geom=geometry(adj,root,paths)
    data=ownership(adj,root,labels,paths,geom,charge)
    need(data["max"]==1 and data["flows"]=={"p0":0,"p2":0,"p3":0,"p4":1,"p5":1}
         and data["ownership"]=={"p0":"p0","p2":"p2","p3":"p4","p4":"p5","p5":"p3"}
         and labels["p2"]==max(labels[v] for v in geom[1]["p3"])+labels["p3"],
         "literal P6 width, actual owners and closed parent equation")
    controls["P6"]={"literal":check,"ownership":data}
    rejected(lambda:validate_routes(adj,root,geom[0],data["ownership"]|{"p3":"p3"},
                 data["routes"],data["flows"],charge),"actual ownership permutation")
    rejected(lambda:validate_routes(adj,root,geom[0],data["ownership"],
                 data["routes"],data["flows"]|{"p4":0},charge),"balanced strands")
    rejected(lambda:validate_routes(adj,root,geom[0],data["ownership"],
                 data["routes"]|{"p3":("p3","p2","p3","p4")},data["flows"],charge),
             "no immediate backtracking")
    controls["routing_adverses"]=["permutation","unbalanced","backtracking"]

    tiny=rows["B"]
    seed={"p0":2,"p1":1,"p2":3,"p3":0}
    entry=min_width(tiny,"p1","p0",seed,charge)
    need(entry["a"]==entry["p"]==1 and entry["gaps"]==(0,0)
         and entry["pairs"]==dict.fromkeys(("I","Z","S"),(0,)),
         "D323 Control B exact nonzero-root low-vacancy signature")
    target=augment(tiny,"p1","p0",seed,entry,entry["pairs"]["Z"],charge)
    controls["D323_B"]=dict(source=verify_named(tiny,seed,charge,meter),
                         augmented=verify_named(tiny["hosts"]["p1"],target,charge,meter),
                         signature=entry)
    aug=tiny["hosts"]["p1"]
    bad=graph(aug["original"]["vertices"],[*tiny["original"]["edges"],("p2",aug["fresh"])])
    charge(3000)
    need(not verify_certificate(bad,target,identity(bad))["valid"]
         and not verify_certificate(aug["original"],target,identity(bad))["valid"]
         and not verify_certificate(tiny["original"],seed|{"p0":1},tiny["original_digest"])["valid"],
         "wrong host, wrong original binding and repeated label reject")
    controls["literal_adverses"]=["wrong host","wrong original","repeated label"]
    rejected(lambda:min_width(tiny,"p1","p3",seed,charge),"actual selected pendant")
    controls["tiny_independent_checks"]=literal_comparison(tiny,budget)
    mid=rows["P5"]
    h={"p0":3,"p1":2,"p2":0,"p3":4,"p4":1}
    verify_named(mid,h,charge,meter)
    normalized=normalizations(h,"p1")
    need(len(normalized)==2 and normalized[1]=={v:4-x for v,x in h.items()},
         "both literal midpoint orientations")
    controls["midpoint"]=[min_width(mid,"p1","p0",values,charge) for values in normalized]

    capped=Budget(meter,2,500_000,12,18)
    result=Traversal(tiny,capped).execute()
    need(result["status"]=="INCOMPLETE" and result["counts"]["generated"]==2
         and result["cursor"]["stage"]=="assignment" and result["cursor"]["assigned"],
         "exact soft stop and unattempted candidate cursor")
    charge(200)
    controls["soft_cap"]={"counts":result["counts"],"cursor":result["cursor"]}
    return dict(science_starts=0,fixture_groups=9,controls=controls,
                states=budget.counts["generated"]+capped.counts["generated"])


def roster():
    return {"rows":[path_record("P6",6),path_record("B",4),path_record("P5",5)]}


def repaired(meter, originals):
    row = originals["rows"][0]
    budget = Budget(meter, 10, 500_000, 15, 30)
    label = {"p0": 2, "p1": 1, "p2": 3, "p3": 0}
    legacy_input = label.copy()
    legacy = verify_named(row, legacy_input, budget.charge, meter)
    legacy_input.pop("p0")
    need(legacy["labels"] != label and legacy["reversal"] == {row["reverse_map"][v]:3-x for v,x in label.items()},
         "exact pre-repair captured labels follow caller mutation only")
    corrected_input = label.copy()
    corrected = witness(row, corrected_input, budget)
    corrected_input.pop("p0")
    need(corrected["labels"] == label and corrected["reversal"] == legacy["reversal"]
         and corrected["differences"] == legacy["differences"],
         "corrected actual witness is an immutable snapshot of checked values")
    inferred = {u:len(label)-1-legacy["reversal"][v] for u,v in row["reverse_map"].items()}
    need(inferred == label and witness(row,inferred,budget) == corrected,
         "exact inverse named reversal restores both independently verified palettes")
    return dict(science_starts=0, fixture_groups=1, states=0, controls={"predecessor_alias":legacy,
                "corrected_snapshot":corrected,"recovered_original":inferred})
