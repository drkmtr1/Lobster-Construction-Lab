"""Prespecified controls, with no scientific target discovery."""

from research.d293_compact_spectrum import fixed as historical
from research.d293_compact_spectrum.model import graph_row, need
from research.d293_compact_spectrum.search import Case, check_final
from research.d294_core_spectrum.model import Exchange, coarse, components, matching
from research.d294_core_spectrum.search import classify, endpoint, inverse_engine, main_engine

rejected=historical.rejected


def with_pendants(edges, quotas):
    roster=list(edges)
    order=len(quotas)
    for host,q in enumerate(quotas):
        for leaf in range(order,order+q):
            roster.append((host,leaf))
        order+=q
    return historical.graph(order,roster)


def originals():
    all_old=historical.originals()
    fixtures={k:all_old[k] for k in ("singleton","edge","star","two-host","n159","n225")}
    for key, graph in (
        ("adverse-coarse",with_pendants([(0,1),(1,2)],(2,2,2))),
        ("adverse-residue",with_pendants([(0,1)],(2,2))),
        ("direct-only",with_pendants([(0,1),(0,2),(0,3)],(1,1,1,1))),
        ("zero-unequal",with_pendants([(0,1),(1,2)],(1,0,2))),
    ):
        fixtures[key]=graph_row(key,graph)
    return fixtures


def selection(ex, h, order, lowmap, meter):
    resources=ex.resources(h,meter.charge)
    need(resources is not None,"exact fixed core placement")
    used,R,low=resources
    rows=ex.banks(order,used)
    need(all(len(lowmap[u])==count for u,_,_,_,count in rows) and
         sorted(d for values in lowmap.values() for d in values)==list(low),"exact fixed partitions")
    tokens=ex.tokens(rows,lowmap,h,R,meter.charge)
    a,details=components(tokens,R,meter.charge)
    b=matching(tokens,R,meter.charge)
    need((a is None)==(b is None),"orientation and independent matching agreement")
    return tokens,details,coarse(h,ex.parents,tokens,R,meter.charge),endpoint(ex,h,used,R,rows,lowmap,meter.charge)


def evaluate(roster,folder,meter):
    fixed_labels={"singleton":[0],"edge":[0,1],"star":[0,1,2,3,4]}
    for key,labels in fixed_labels.items():
        check_final(roster[key],labels,meter)

    ex=Exchange(roster["two-host"])
    _,_,valid,two=selection(ex,{0:3,1:6},(0,1),{0:(1,),1:()},meter)
    need(valid==(True,True) and two["labels"]==[3,6,4,5,2,1,0],"fixed D293 double-star exchange")
    two.update(classify(ex,(0,1),meter.charge))
    need(two["classification"]=="SOURCE_COMPATIBLE","double-star source order")
    check_final(roster["two-host"],two["labels"],meter)
    bad,_,_,denied=selection(ex,{0:0,1:1},(0,1),{0:(),1:()},meter)
    need(denied is None and any(not choices for _,_,choices in bad),"forbidden fixed core and absent options")

    ex=Exchange(roster["direct-only"])
    order=(2,0,3,1)
    _,_,valid,direct=selection(ex,{0:6,1:0,2:2,3:4},order,{0:(),1:(),2:(3,),3:(1,)},meter)
    need(valid==(True,True) and direct["labels"]==[6,0,2,4,1,7,5,3],"fixed arbitrary order corona")
    direct.update(classify(ex,order,meter.charge))
    need(direct["classification"]=="DIRECT_BYPASS","proved direct-only order")
    check_final(roster["direct-only"],direct["labels"],meter)

    ex=Exchange(roster["adverse-coarse"])
    bad,details,valid,denied=selection(ex,{0:3,1:0,2:8},(0,1,2),{0:(1,),1:(),2:(2,)},meter)
    need(valid==(True,True) and denied is None and all(c for _,_,c in bad),"unbalanced component beyond coarse screens")
    coarse_record=dict(tokens=bad,checked_components=details,screens=valid)
    ex=Exchange(roster["adverse-residue"])
    bad,_,valid,denied=selection(ex,{0:1,1:5},(0,1),{0:(),1:(1,)},meter)
    need(valid==(True,False) and denied is None,"residue sharpens parity")
    residue_record=dict(tokens=bad,screens=valid)
    isolate=[(0,1,(2,)),(0,2,(2,))]
    a,logs=components(isolate,{1,2},meter.charge)
    need(a is None and logs[0]=={"vertices":[1],"tokens":[]} and matching(isolate,{1,2},meter.charge) is None,"isolated unused label")
    forced=[(0,1,(1,)),(1,2,(1,3))]
    a,logs=components(forced,{1,3},meter.charge)
    need(a==matching(forced,{1,3},meter.charge)==[1,3],"balanced loop and forced outgoing edge")

    ex=Exchange(roster["zero-unequal"])
    case=Case(meter,120_000)
    a=main_engine(ex,case)
    case.flush()
    alternate=Case(meter,120_000)
    b=inverse_engine(ex,alternate)
    alternate.flush()
    need(a["status"]==b["status"]=="POSITIVE" and tuple(ex.q.values())==(1,2) and ex.leaves[1]==(),
         "independent fixed selectors on unequal and zero quotas")
    for result in (a,b):
        check_final(roster["zero-unequal"],result["certificate"]["labels"],meter)
    cap=Case(meter,1)
    outcome=main_engine(ex,cap)
    cap.flush()
    need(outcome["status"]=="INCOMPLETE" and not cap.events,"cap before first generated placement")

    previous=historical.historical(roster,meter)
    meter.write(folder/"CONTROL_RESULTS.json",dict(two_host=two,direct_only=direct,coarse=coarse_record,
                 residue=residue_record,fixed_primary=a,fixed_independent=b,counter=outcome,historical=previous))
    return dict(fixture_groups=len(roster),fixed_matching=True,science_starts=0)
