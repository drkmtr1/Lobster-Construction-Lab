"""Independently specified D295 fixture labels, separate from the science registry."""

from collections import Counter
from lcl.model import build_graph

from research.d293_compact_spectrum import fixed as historical
from research.d293_compact_spectrum.model import graph_row, need
from research.d293_compact_spectrum.search import Case, Limit, check_final
from research.d294_core_spectrum import fixed as d294
from research.d294_core_spectrum.model import Exchange
from research.d294_core_spectrum.search import inverse_engine
from research.d295_residue_layers.model import arcs, covers, direct_small, literal_layers

rejected=historical.rejected


def fixture(key, graph, labels, base=None, d=None, hosts=None):
    row=graph_row(key,graph)
    return dict(row=row,labels=labels,base=base,stride=d,hosts=hosts)


def names(*ranks):
    return {f"v:{j}":i for j,i in enumerate(ranks)}


def originals():
    previous=historical.originals()
    result={k:dict(row=previous[k],labels=values,base=None) for k,values in
            (("singleton",[0]),("edge",[0,1]),("star",[0,1,2,3,4]))}
    result.update({k:dict(row=previous[k]) for k in ("n159","n225")})
    both=["v:0","v:1"]
    all3=both+["v:2"]
    path3=[(0,1),(1,2)]
    result["double-star"]=fixture("double-star",d294.with_pendants([(0,1)],(2,3)),
                                  [0,4,5,6,1,2,3],names(0,1),4,both)
    result["empty-pair"]=fixture("empty-pair",d294.with_pendants([(0,1)],(1,1)),
                                  [0,2,3,1],names(0,1),2,both)
    result["uniform"]=fixture("uniform",d294.with_pendants(path3,(2,2,2)),
                               [0,6,3,8,7,2,1,5,4],names(0,2,1),3,all3)
    result["mixed"]=fixture("mixed",d294.with_pendants(path3,(8,3,3)),
                             [0,12,6,4,8,9,11,13,14,15,16,2,5,10,1,3,7],names(0,2,1),6,all3)
    result["retained"]=fixture("retained",historical.graph(7,path3+[(0,3),(0,4),(1,5),(1,6)]),
                                [0,6,3,2,4,1,5],names(0,2,1),3,both)
    induced=build_graph([[4,5,6]])
    root={"s:0":18,"b:0:0":6,"b:0:1":0,"b:0:2":12}
    label=root.copy()
    for j,group in enumerate(((7,8,10,11),(13,14,15,16,17),(1,2,3,4,5,9))):
        label.update({f"l:0:{j}:{k}":x for k,x in enumerate(group)})
    result["dense-control"]=fixture("dense-control",induced,[label[v] for v in induced["vertices"]],
                                     {u:x//6 for u,x in root.items()},6,list(root))
    obstruction=historical.graph(9,[(i,i+1) for i in range(4)]+[(0,5),(0,6),(0,7),(4,8)])
    result["boundary-obstruction"]=fixture("boundary-obstruction",obstruction,[0,5,1,4,2,8,7,6,3])
    sparse=historical.graph(6,[(0,1),(1,2),(2,3),(0,4),(3,5)])
    result["sparse"]=fixture("sparse",sparse,[5,1,4,2,0,3])
    result["d294-regression"]=dict(row=d294.originals()["zero-unequal"])
    return result


def color_profile(cover):
    return Counter(color for _,color in cover)


def run_boundary(meter):
    # The predetermined s=4 theorem control, with only same-parity endpoint ranks.
    checked=0
    for i in range(5):
        for j in range(5):
            if i==j or (i-j)%2:
                continue
            for singleton in range(4):
                meter.charge(6)
                profile=[abs((2*a+1)-2*(j if a==singleton else i)) for a in range(4)]
                need(sorted(profile)!=[1,3,5,7],"literal boundary arithmetic refusal")
                checked+=1
    return checked


def evaluate(roster,folder,meter):
    history=historical.historical({k:roster[k]["row"] for k in ("n159","n225")},meter)
    operands={}
    for name,case in roster.items():
        if "labels" not in case:
            continue
        check_final(case["row"],case["labels"],meter)
        if case["base"] is not None:
            operands[name]=literal_layers(case["row"],case["base"],case["stride"],case["hosts"],case["labels"],meter.charge)

    mixed=operands["mixed"]
    aggregates=Counter(color for layer in mixed["pooled_matchings"] for _,color in layer)
    need(aggregates==Counter({0:3,1:2,2:3}) and color_profile(mixed["central"])==Counter({0:1,1:1})
         and mixed["tail"]==[13,14,15,16],"literal pooled mixed layers and forced tail")
    need(not operands["empty-pair"]["pair_layers"] and len(operands["empty-pair"]["central"])==1,"zero pair degree")
    parallel=arcs(1,{0,1},False,meter.charge)
    need(parallel==(((0,0),(0,1)),) and list(covers(parallel,meter.charge))==[((0,0),),((0,1),)],
         "both color identities at one self-row position")
    parity_only=list(covers(arcs(2,{0,2},True,meter.charge),meter.charge))
    need(parity_only and all(color_profile(row)[2]%2==0 for row in parity_only),"pair restrictions beyond weighted parity")
    nozero=direct_small(2,3,{2:5},meter.charge)
    adverse=direct_small(2,3,{0:3,2:1},meter.charge)
    retaining=direct_small(2,3,{0:2,2:2},meter.charge)
    doubled=direct_small(1,4,{0:2,1:3},meter.charge)
    need(not nozero and not adverse and retaining and doubled,"independent fixed residual allocations")

    dense=operands["dense-control"]
    parent_weights=sorted(x["weight"] for x in dense["physical"] if x["host"]=="b:0:1")
    need(parent_weights==list(range(13,18)) and len(dense["pair_layers"])==2 and bool(dense["central"]),"dense fixed bank nonfit and self row")
    sparse=roster["sparse"]["row"]
    need(len(sparse["leaf_pools"])==4 and sum(map(len,sparse["leaf_pools"].values()))<len(sparse["core_edges"]),"actual sparse capacity")
    rare=roster["boundary-obstruction"]["labels"]
    retained=[rare[i] for i in (0,1,2,3,4,8)]
    need(retained[0]==0 and sorted(retained)==list(range(6))
         and sorted(abs(v-u) for u,v in zip(retained,retained[1:]))==list(range(1,6))
         and sorted(rare[5:8])==[6,7,8],"explicit stride-one path and tail")

    row=roster["d294-regression"]["row"]
    fixed_case=Case(meter,120_000)
    prior=inverse_engine(Exchange(row),fixed_case)
    fixed_case.flush()
    need(prior["status"]=="POSITIVE","D294 exact residual argument path")
    check_final(row,prior["certificate"]["labels"],meter)
    cap=Case(meter,1)
    try:
        arcs(2,{0,1},True,cap.charge)
    except Limit:
        cap.flush()
        need(cap.events==1,"exact pre-operation counter refusal")
    else:
        raise ValueError("missing controlled counter refusal")
    record=dict(operands=operands,boundary_rank_checks=run_boundary(meter),sparse=True,parallel=True,
                missing_zero=nozero,parity_only=adverse,direct=[retaining,doubled],history=history,
                d294_regression=prior["certificate"]["labels"],counter=cap.events)
    meter.write(folder/"CONTROL_RESULTS.json",record)
    return dict(fixture_groups=len(roster),lift_operands=len(operands),science_starts=0)
