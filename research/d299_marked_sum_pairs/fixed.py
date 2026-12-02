"""Prespecified marked, pooled and physical restoration fixtures."""

from fractions import Fraction

from research.d293_compact_spectrum.fixed import rejected
from research.d293_compact_spectrum.model import need
from research.d293_compact_spectrum.search import Case, check_final
from research.d297_consistent_bases.model import consistent, integer_point
from research.d298_two_extreme_packing import fixed as prior
from research.d299_marked_sum_pairs import model, search


ENDPOINT = {"r":0,"w":2,"t":1}
DISPERSED = {"0":1,"1":12,"2":2,"3":5,"4":0,"5":6,"6":11,"7":9,
             "leaf:0:1":3,"leaf:1:1":7,"leaf:2:1":10,"leaf:6:1":4,"leaf:7:1":8}


def originals(d297, d298):
    case = next(row for row in d297["rows"] if row["row"]["case"]=="E")
    core,edges = case["row"]["core"],case["row"]["core_edges"]
    dispersed = model.original("dispersed",core,edges,"4","7",list(case["retained"]),
                              dict(zip(core,(1,1,1,0,42,2,1,41))))
    need(dispersed["base"]==case["base"] and dispersed["digest"]==case["digest"],
         "exact D297 base retained")
    path = [["r","w"],["w","t"]]
    endpoint = model.original("endpoint",["r","w","t"],path,"r","t",[],{"r":8,"w":0,"t":6})
    empty = model.original("zero-layer",["r","w","t"],path,"r","t",["t"],{"r":3,"w":0,"t":1})
    neg = model.original("fixed-consecutive-negative",["r","w","t","a"],path+[["t","a"]],
                         "r","t",[],{"r":2,"w":0,"t":2,"a":2}) | {"cap":3}
    return dict(endpoint=endpoint,dispersed=dispersed,empty=empty,negative=neg,prior=d298)


def verify_full(spec, cert, meter):
    row = spec["row"]
    check_final(row,[cert["labels"][v] for v in row["graph"]["vertices"]],meter)


def evaluate(roster, prior_e, folder, meter):
    historical = prior.evaluate(roster["prior"],prior_e,folder,meter)
    need(prior_e["certificate"]["base_labels"]==DISPERSED and prior_e["base"]==roster["dispersed"]["digest"],
         "exact audited prior labels")
    endpoint = [["t",j,0,0] for j in range(1,4)]
    dispersed = [["5",1,0,5],["7",1,1,7],["7",1,2,6]]
    dispersed += [["7",j,i,8-i] for j in (2,3) for i in range(9)]
    no_layer = {"r":0,"w":3,"t":1,"leaf:t:1":2}
    certs = {}
    for key,f,d,plan in (("endpoint",ENDPOINT,8,endpoint),("dispersed",DISPERSED,8,dispersed),
                         ("empty",no_layer,2,[])):
        spec = roster[key]
        cert = model.restore(spec,f,d,plan,meter.charge)
        verify_full(spec,cert,meter)
        certs[key] = cert
    bad = [dispersed[0],["7",1,0,8],*dispersed[2:]]
    rejected(lambda:model.restore(roster["dispersed"],DISPERSED,8,bad,meter.charge),"used residue row cell")
    rejected(lambda:model.restore(roster["endpoint"],ENDPOINT,8,endpoint[:-1],meter.charge),"all exact actual nonroot quotas")
    rejected(lambda:model.restore(roster["endpoint"],ENDPOINT,10,endpoint,meter.charge),"exact even scale capacity")

    ranks,demands = {"s":1,"h":3},{"s":1,"h":4}
    real = [["s",0,0,1],["h",0,2,1],["h",1,1,2],["h",2,0,1]]
    pooled = model.pooled_layers(3,2,ranks,demands,real,meter.charge)
    histogram = {}
    for host,layer,i,k in pooled:
        meter.charge()
        key = (host,i,k)
        histogram[key] = histogram.get(key,0)+1
    need(len(pooled)==5 and len({(j,i) for _,j,i,k in pooled})==5
         and len({(j,k) for _,j,i,k in pooled})==5
         and histogram=={(u,i,k):count for u,i,k,count in real},"exact real decomp and repeated edges")
    need(model.pooled_layers(1,0,{"s":1},{"s":0},[],meter.charge)==[],"zero regular graph")
    rejected(lambda:model.pooled_layers(3,1,ranks,demands,real,meter.charge),"exact pooled row capacity")
    screens = [model.screenings(*args,meter.charge) for args in
               ((2,1,{1:1,2:1}),(3,1,{2:1,3:1}),(3,0,{2:1}),(3,0,{}))]
    need(screens==[[True,False],[True,True],[False,False],[True,True]],"independent exact prefix and moment")

    def dyadic(a,b):
        ratio = max(a,b)/min(a,b)
        return ratio.denominator==1 and ratio.numerator & (ratio.numerator-1)==0
    def valid_split(x):
        y = 1-x
        return 0<x<1 and not any(dyadic(a,b) for a,b in ((x,y),(1,x),(1,y)))
    x=Fraction(7,9)
    need(valid_split(x) and not valid_split(Fraction(4,5)) and not valid_split(Fraction(7,8)),
         "exact old and mutual dyadic exclusions")
    star=dict(vertices=["r","w","t","side"],edges=[["r","w"],["w","t"],["w","side"]])
    star_labels={"r":0,"w":9,"t":7,"side":2}
    need(consistent(star,"r",star_labels,charge=meter.charge) and 3*star_labels["t"]>=2*star_labels["w"],
         "nonunary marked rational threshold")
    det=integer_point([[-2,1],[1,0]],[0,1],meter.charge)
    need(det==(1,[1,2]) and 2*det[1][0]==det[1][1] and model.marked(roster["endpoint"],ENDPOINT,meter.charge),
         "unary tight marked row and actual midpoint")
    rejected_a={"r":0,"w":4,"t":3,"leaf:t:1":1}
    need(not consistent(roster["empty"]["base"],"r",rejected_a,charge=meter.charge),
         "strict above-half path-tail obstruction")

    engines = {}
    for name,fn in (("primary",search.primary),("adverse",search.adverse)):
        conf = []
        for key in ("endpoint","negative"):
            counter=Case(meter,35_000)
            got=fn(roster[key],counter)
            counter.flush()
            need(got["status"]==("POSITIVE" if key=="endpoint" else "EXHAUSTED"),
                 "both exact marked traversal branches")
            if key=="endpoint":
                need(model.marked(roster[key],got["labels"],meter.charge),"actual independently marked assignment")
            conf.append(got)
        engines[name]=conf
    refusal=Case(meter,1)
    cap_result = search.primary(roster["endpoint"],refusal)
    refusal.flush()
    need(cap_result["status"]=="INCOMPLETE","exact prospective traversal cap")
    meter.write(folder/"D299_CONTROLS.json",dict(certificates=certs,ranks=ranks,demands=demands,
                real=real,pooled=pooled,screens=screens,branch=star,branch_labels=star_labels,
                determinant=det,engines=engines,counter=cap_result,prior=historical))
    return dict(science_starts=0,named_checks=meter.named,fixture_groups=historical["fixture_groups"]+12)
