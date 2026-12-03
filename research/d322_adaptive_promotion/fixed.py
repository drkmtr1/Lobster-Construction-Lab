"""Executed disjoint controls with a separately written literal assignment oracle."""
from collections import Counter
from itertools import product

from research.d293_compact_spectrum.fixed import rejected
from research.d311_global_release import admission
from research.d322_adaptive_promotion.cohort import certify, need, verify_named
from research.d322_adaptive_promotion.model import Budget, Capped, Supports
from research.d322_adaptive_promotion.search import execute, frame, promotion, source
from research.d310_core_edge_split.cohort import graph
from research.d314_mirror.cohort import with_reverse


def oracle(labels,weights,coords,fixed,terminal,budget):
    mask=0
    for hosts in product(sorted(coords), repeat=len(labels)):
        budget.charge(6+4*len(labels))
        counts=Counter(hosts)
        if any(counts[u]!=q for u,q in fixed.items()):
            continue
        if sorted(abs(x-coords[u]) for x,u in zip(labels,hosts,strict=True))==sorted(weights):
            mask|=1<<counts[terminal]
    return mask


def enumerate_fixed(row,h,budget):
    labels,weights=frame(row,h,budget)
    f=source(row,h,labels,weights,budget)
    need(f.support()==oracle(labels,weights,h,row["fixed"],None,budget)==1,"fixed independent source")
    records=[]
    for b in labels:
        budget.state("promotions")
        table=promotion(row,h,labels,weights,b,budget)
        if table is None:
            continue
        residual_weights=tuple(d for d in weights if d!=abs(b-h[row["donor"]]))
        coords=h|{row["terminal"]:b}
        mask=table.support()
        need(mask==oracle(tuple(x for x in labels if x!=b),residual_weights,
                          coords,row["fixed"],row["terminal"],budget),"direct support-versus-oracle")
        for t in range(len(row["movable"])+1):
            if mask>>t&1:
                records.append((b,certify(row,t,coords,table.witness(t),budget)))
    return records


def exact_masks(records):
    masks={}
    for b,witness in records:
        masks[b]=masks.get(b,0)|(1<<witness["t"])
    return masks


def exercise(bundle,meter,folder):
    budget=Budget(meter,limits=dict(frames=100_000,promotions=100_000,generated=100_000,expanded=100_000))
    cases={r["id"]:r for r in bundle["rows"]}
    a,b,c,p=(cases[k] for k in ("A","B","C","P"))
    ar=enumerate_fixed(a,{"u":0},budget)
    am=exact_masks(ar)
    need(am[6]==63 and am[5]==21,"independent A masks with and without midpoint")
    br=enumerate_fixed(b,{"u":0,"w":6},budget)
    bm=exact_masks(br)
    need(bm=={1:1,2:1,4:3,5:1},"independent B masks, including empty b=3 support")
    # Published exact named source orders for the one-defect and alternate pin checks.
    v0={"u":0,"w":6,"v":1,"leaf:v:1":5,"leaf:w:1":2,"leaf:w:2":3,"leaf:w:3":4}
    v1={"u":0,"w":6,"v":4,"leaf:v:1":2,"leaf:w:1":1,"leaf:w:2":3,"leaf:w:3":5}
    e0=verify_named(b["variants"][0],v0,budget.charge,meter)
    e1=verify_named(b["variants"][0],v1,budget.charge,meter)
    e2=verify_named(b["variants"][1],v1,budget.charge,meter)
    prior={(1,1,"u"),(5,5,"u"),(2,4,"w"),(3,3,"w"),(4,2,"w")}
    kept=prior-{(4,2,"w"),(2,4,"w")}
    new=kept-{(1,1,"u"),(5,5,"u")} | {(1,5,"w"),(5,1,"w"),(2,2,"v")}
    need(len(kept)==3 and new=={(1,5,"w"),(2,2,"v"),(3,3,"w"),(5,1,"w")},
         "actual delta-one path and alternating two-color cycle")
    cr=enumerate_fixed(c,dict(zip(("p0","p1","p2","p3","p4"),(2,8,0,4,6),strict=True)),budget)
    cm=exact_masks(cr)
    bad = [
        (cases["C0"],dict(p1=8,p2=0,p3=4,p4=2,v=6)),
        (cases["C4"],dict(p0=2,p1=4,p2=0,p3=8,v=6)),
    ]
    c_masks={"C":cm}
    for row,h in bad:
        mask=exact_masks(enumerate_fixed(row,h,budget))
        c_masks[row["id"]]=mask
    need(all(m and set(m.values())=={1} for m in c_masks.values()),
         "every C bad projection has zero promotion capacity")
    pr=enumerate_fixed(p,{"u":0,"w":4},budget)
    pm=exact_masks(pr)
    need(pm=={1:1,2:2,3:1},"symbolic P5 same-pin separation")
    empty=Supports((),(),{"u":0},{}, "u",None,budget)
    need(empty.support()==1 and empty.witness(0)=={},"empty exact support")
    rejected(lambda:Supports((1,2),(1,1),{"u":0},{},"u",None,budget),"exact residual palettes")
    rejected(lambda:Supports((1,2),(1,2),{"other":0},{},"u",None,budget),"exact residual palettes")
    rejected(lambda:certify(p,1,{"u":0,"w":4,"v":2},{"w":[1,1],"v":[]},budget),"exact actual host demand")
    rejected(lambda:verify_named(b["variants"][1],v0,budget.charge,meter),"unchanged original/reversal checker")
    single=with_reverse("singleton",graph(["x"],[]),[],[],{},[])
    edge=with_reverse("edge",graph(["x","y"],[("x","y")]),[],[],{},[])
    verify_named(single,{"x":0},budget.charge,meter)
    verify_named(edge,{"x":0,"y":1},budget.charge,meter)
    thin=Budget(meter,limits=dict(frames=1,promotions=50,generated=100,expanded=100))
    stopped=execute(p,meter,thin)
    need(stopped["status"]=="INCOMPLETE" and stopped["cursor"]["ordinal"]==1
         and stopped["counts"]["frames"]==1,"exact prefix on prospective frame cap")
    f=Supports((1,),(1,),{"u":0},{},"u",None,
               Budget(meter,limits=dict(frames=0,promotions=0,generated=1,expanded=1)))
    try:
        f.support()
    except Capped:
        need(f.budget.counts["generated"]==1 and not f.memo,"in-flight suffix never sealed as infeasible")
    else:
        raise ValueError("prospective memo cap did not stop")
    legacy=admission.controls(folder/"publication-controls",meter)
    return dict(science_starts=0,fixture_invocations=16,A=am,B=bm,C=c_masks,P=pm,
                B_rows=dict(source=e0,alternate=e1,restored=e2,kept=sorted(kept),completion=sorted(new)),
                singleton_edge=True,stale_handled_by_outer=True,cap_cursor=stopped["cursor"],
                nonreplacing_publication=legacy)
