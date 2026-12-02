"""Fixed named shared-reservoir controls and independent-engine fixtures."""

from research.d293_compact_spectrum.fixed import rejected
from research.d293_compact_spectrum.model import need
from research.d293_compact_spectrum.search import Case, check_final
from research.d297_consistent_bases import fixed as prior
from research.d297_consistent_bases.model import consistent, integer_point
from research.d298_two_extreme_packing import model, search


BALANCED = [["0","MAX",1,0,1],["2","MAX",1,2,4],["5","MAX",1,5,11],
            ["6","ROOT",1,6,7],["7","ROOT",2,0,3]]
GAPPED = [["w","MAX",1,0,2]]
GAP_LABELS = {"u":0,"v":4,"w":2,"leaf:w:1":1}


def originals(d297_roster, d297_fixed):
    case = next(row for row in d297_roster["rows"] if row["row"]["case"]=="E")
    row = case["row"]
    quotas = dict(zip(row["core"],(3,37,3,0,38,2,3,3)))
    balanced = model.original("balanced",row["core"],row["core_edges"],quotas,"4","1",case["retained"])
    need(balanced["base"]==case["base"] and balanced["base_digest"]==case["digest"],
         "exact retained D297 E identities")
    def gap(name, u, v, w):
        return model.original(name,["u","v","w"],[["u","v"],["v","w"]],
                              {"u":u,"v":v,"w":w},"u","v",{"w":"leaf:w:1"})
    gapped = gap("gapped",6,6,3)
    need(gapped["base"]==d297_fixed["append"]["base"],"exact D297 gapped fixture base")
    return dict(balanced=balanced,gapped=gapped,empty=gap("zero-packets",2,4,1),
                absent=gap("absent-maximum",12,0,3),root_budget=gap("root-budget",2,10,3),
                top_budget=model.original("maximum-budget",row["core"],row["core_edges"],
                                         quotas|{"1":3,"4":72},"4","1",case["retained"]),
                midpoint=model.original("free-midpoint",["u","v"],[["u","v"]],
                                        {"u":1,"v":2},"u","v",{}),
                prior=d297_fixed)


def certify(spec, f, scale, packets, meter):
    cert = model.restore(spec,f,scale,packets,meter.charge)
    row = spec["row"]
    check_final(row,[cert["labels"][v] for v in row["graph"]["vertices"]],meter)
    return cert


def evaluate(roster, old_e, folder, meter):
    old_report = prior.evaluate(roster["prior"],folder,meter)
    f = {"0":1,"1":12,"2":2,"3":5,"4":0,"5":6,"6":11,"7":9,
         "leaf:0:1":3,"leaf:1:1":7,"leaf:2:1":10,"leaf:6:1":4,"leaf:7:1":8}
    need(old_e["certificate"]["base_labels"]==f and old_e["base"]==roster["balanced"]["base_digest"],
         "frozen external operand and actual assigned extremes")
    balanced = certify(roster["balanced"],f,8,BALANCED,meter)
    gapped = certify(roster["gapped"],GAP_LABELS,4,GAPPED,meter)
    empty = certify(roster["empty"],GAP_LABELS,2,[],meter)
    midpoint = certify(roster["midpoint"],{"u":0,"v":1},4,[],meter)
    need(not balanced["tail"] and not balanced["singletons"] and len(balanced["pairs"])==32
         and gapped["tail"]==[17] and gapped["singletons"]==[12] and len(gapped["pairs"])==4
         and empty["tail"]==[9] and empty["singletons"]==[6] and len(empty["pairs"])==2
         and midpoint["singletons"]==[2],"all four forced/asymmetric/midpoint palettes")
    bad_slots = [BALANCED[0],["2","MAX",1,1,3],*BALANCED[2:]]
    refusals = [
        (roster["absent"],GAP_LABELS,4,GAPPED,"both reservoir quotas positive"),
        (roster["gapped"] | {"top":"w"},GAP_LABELS,4,GAPPED,"actual adjacent reservoirs"),
        (roster["gapped"],GAP_LABELS,6,GAPPED,"scaled base capacity"),
        (roster["gapped"],GAP_LABELS,3,GAPPED,"even scale"),
        (roster["root_budget"],GAP_LABELS,4,[["w","ROOT",1,0,2]],"root reservoir budget"),
        (roster["top_budget"],f,8,BALANCED,"maximum reservoir budget"),
        (roster["balanced"],f,8,bad_slots,"same-column slot collision"),
        (roster["balanced"],f,8,BALANCED[:-1],"all actual nonreservoir quotas"),
    ]
    for spec,labels,d,packet,error in refusals:
        rejected(lambda:model.restore(spec,labels,d,packet,meter.charge),error)

    glued = {"r":0,"u":1,"w":4,"t":8}
    branch = dict(vertices=list(glued),edges=[["r","u"],["r","t"],["t","w"]])
    need(consistent(branch,"r",glued,charge=meter.charge) and max(glued,key=glued.get)=="t","exact branch gluing")
    det = integer_point([[0,-2,1],[1,0,0],[-1,1,0]],[0,1,1],meter.charge)
    need(det==(1,[1,2,4]) and consistent(branch,"r",dict(zip(glued,[0,*det[1]])),charge=meter.charge),
         "exact determinant preserves designated extremes")
    sizes = [model.distance_reserve(11,ell,meter.charge) for ell in range(1,6)]
    need(sizes==[5,5,5,4,5],"exact fixed distance matching numbers")

    arithmetic = []
    for distances,expected in (([2,2],"POSITIVE"),([4,4],"EXHAUSTED")):
        one,two = Case(meter,35_000),Case(meter,35_000)
        a = search.primary(5,distances,one,35_000)
        b = search.adverse(5,distances,two)
        one.flush()
        two.flush()
        need(a["status"]==b["status"]==expected,"fixed independent traversal agreement")
        if expected=="POSITIVE":
            need(all(search.verify_pairs(5,distances,result["pairs"],meter.charge) for result in (a,b)),
                 "both literal certificate inventories")
        arithmetic.append(dict(L=5,distances=distances,primary=a,adverse=b))
    below=Case(meter,35_000)
    capped=search.primary(5,[2,2],below,0)
    need(capped["status"]=="INCOMPLETE" and capped["events"]==0
         and not search.verify_pairs(5,[2,2],[(0,2),(2,4)],meter.charge),"counter and invalid slot reuse")
    need(search.resolve("EXHAUSTED","POSITIVE")=="CONTRADICTION_REVIEW_REQUIRED"
         and search.resolve("EXHAUSTED","EXHAUSTED")=="EXCLUDED"
         and search.resolve("EXHAUSTED","INCOMPLETE")=="INCOMPLETE","D297 disagreement stop and adverse cap")
    meter.write(folder/"D298_CONTROLS.json",dict(balanced=balanced,gapped=gapped,empty=empty,midpoint=midpoint,
                arithmetic=arithmetic,matching_sizes=sizes,branch=branch,glued=glued,
                determinant=det,refusals=[a[-1] for a in refusals],counter=capped,
                prior=old_report,contradiction="CONTRADICTION_REVIEW_REQUIRED"))
    return dict(fixture_groups=old_report["fixture_groups"]+12,science_starts=0,named_checks=meter.named)
