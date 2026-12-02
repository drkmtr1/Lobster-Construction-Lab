"""Prespecified literal fixtures, complete tiny cross-checks and symbolic tables."""

from collections import Counter
from itertools import permutations, product

from research.d293_compact_spectrum import fixed as historical
from research.d293_compact_spectrum.model import graph_row, need
from research.d293_compact_spectrum.search import Case, Limit, check_final
from research.d294_core_spectrum import fixed as d294
from research.d294_core_spectrum.model import Exchange
from research.d294_core_spectrum.search import inverse_engine
from research.d295_residue_layers.model import literal_layers
from research.d296_affine_strips.model import (
    affine, frontier_certificate, frontier_counts, strip, table_profile, transition,
)

rejected=historical.rejected


def template(M,c,terms,edges,hosts):
    return dict(M=M,c=c,terms=terms,edges=edges,hosts=hosts)


def named_terms(terms):
    return {f"v:{j}":list(term) for j,term in enumerate(terms)}


def named_edges(edges):
    return [[f"v:{u}",f"v:{v}"] for u,v in edges]


def operand(key,d,M,c,terms,edges,groups):
    graph=d294.with_pendants(edges,tuple(map(len,groups)))
    row=graph_row(key,graph)
    values=[a*d+b for a,b in terms]+[x for group in groups for x in group]
    spec=template(M,c,named_terms(terms),named_edges(edges),[f"v:{u}" for u in range(len(terms))])
    need(len(values)==row["order"]==M*d+c+1,"exact fixed order")
    return dict(row=row,labels=values,spec=spec,d=d,groups=groups)


def originals(old):
    out={}
    for d in (2,4):
        m=4*d+2
        rare=d+1
        h={0,m,d,3*d+2,2*d+2,rare}
        terms=((0,0),(4,2),(1,0),(3,2),(2,2))
        out[f"affine-path-{d}"]=operand(f"affine-path-{d}",d,4,2,terms,[(j,j+1) for j in range(4)],
                                       [sorted(set(range(m+1))-h),[],[],[],[rare]])
    rvalues=sorted(set(range(35))-{0,18,32,1,9,17,16})
    out["reservoir"]=operand("reservoir",16,2,2,((0,0),(1,2),(2,0)),[(0,1),(0,2)],
                             [rvalues,[1,9,17],[16]])
    out["crossing"]=operand("crossing",12,1,2,((0,0),(1,2)),[(0,1)],[[1,13],list(range(2,13))])
    for k,l in product((0,1),repeat=2):
        d=12+2*(k+l)
        sides=[0,1]+[0]*k+[1]*l+[1]*3
        groups=[[],[]]
        for r,u in enumerate(sides,1):
            groups[u].extend((r,d-r))
        groups[1].append(d//2)
        key=f"pump-{k}-{l}"
        out[key]=operand(key,d,1,0,((0,0),(1,0)),[(0,1)],groups)
    for name in ("retained","mixed","boundary-obstruction"):
        out[f"d295-{name}"]=old[name]
    prior=historical.originals()
    for key in ("n159","n225"):
        out[key]=dict(row=prior[key])
    out["d294-regression"]=dict(row=d294.originals()["zero-unequal"])
    return out


def literal_counts(d,charge):
    values=tuple(range(1,d))
    profile=Counter()
    for row in permutations(values):
        charge(1+len(row))
        options=[tuple(i for i,h in enumerate((0,d)) if abs(x-h)==w) for x,w in zip(values,row)]
        for host_word in product(*options):
            charge()
            profile[(host_word.count(0),host_word.count(1))]+=1
    return profile


def compare_literal(spec,d,meter):
    m,h,weights,valid=affine(spec,d,meter.charge)
    need(valid,"literal affine operand valid")
    R=set(range(m+1))-set(h.values())
    D=set(range(1,m+1))-set(weights)
    left,right,edges,_=strip(spec,d,meter.charge)
    got={(left[a[1:]],right[b[1:]],u) for a,b,u in edges}
    expected=set()
    for x in R:
        for u in spec["hosts"]:
            meter.charge()
            y=abs(x-h[u])
            if y in D:
                expected.add((x,y,u))
    need(set(left.values())==R and set(right.values())==D and len(left)==len(R) and len(right)==len(D)
         and got==expected,"slot, carry and literal palette equality")
    return len(got)


def evaluate(roster,rows,folder,meter):
    receipts={}
    for name,case in roster.items():
        if "labels" not in case:
            continue
        check_final(case["row"],case["labels"],meter)
        if "spec" in case:
            spec=case["spec"]
            d=case["d"]
            choices=[(x,abs(x-case["labels"][j]),f"v:{j}") for j,group in enumerate(case["groups"]) for x in group]
            cert=frontier_certificate(spec,d,choices,meter.charge)
            need(cert["counts"]=={f"v:{j}":len(group) for j,group in enumerate(case["groups"]) if group},"exact actual quotas")
            receipts[name]=dict(edges=choices,trace=cert,d=d,literal_edges=compare_literal(spec,d,meter))
        elif name in ("d295-retained","d295-mixed"):
            receipts[name]=literal_layers(case["row"],case["base"],case["stride"],case["hosts"],case["labels"],meter.charge)
    for k,l in product((0,1),repeat=2):
        p=receipts[f"pump-{k}-{l}"]
        need(p["d"]==12+2*(k+l) and p["trace"]["counts"]=={"v:0":2+2*k,"v:1":9+2*l}
             and all(not x["future"] for x in p["trace"]["columns"]),"two fixed independently insertable one-column walks")
    need(any(x["future"] for x in receipts["crossing"]["trace"]["columns"]),"actual cross-column reservations exercised")

    tiny=roster["pump-0-0"]["spec"]
    profiles={}
    for d in (5,6):
        a=frontier_counts(tiny,d,meter.charge)
        b=literal_counts(d,meter.charge)
        need(a==b and sum(a.values())==2**(d//2),"exact complete fixed frontier/literal counts and colors")
        profiles[str(d)]=[[*q,number] for q,number in sorted(a.items())]
    L,R,legal,K=strip(tiny,6,meter.charge)
    cells={(0,*x) for x in L}|{(1,*y) for y in R}
    rejected(lambda:transition(0,[(0,99,0,1)],[],cells,set(legal),K,meter.charge),"invalid incoming reservation")
    pump=receipts["pump-0-0"]["edges"]
    malformed=pump+[pump[0]]
    rejected(lambda:frontier_certificate(tiny,12,malformed,meter.charge),"invalid edge at departing column")

    terms=named_terms(((0,0),(2,-1),(1,2)))
    path=named_edges([(0,1),(1,2)])
    sign_change=template(2,-1,terms,path,list(terms))
    validity=[affine(sign_change,d,meter.charge)[3] for d in (1,2,3,4,17,18)]
    need(validity==[False,False,False,True,True,True],"exact finite affine sign/collision cases")
    repeat=named_terms(((0,0),(0,1),(1,1)))
    repeated=template(2,-1,repeat,path,list(repeat))
    repeated_weights=template(2,0,named_terms(((0,0),(1,0),(2,0))),path,list(repeat))
    need(not affine(repeated_weights,18,meter.charge)[3],"permanent repeated base differences")
    comparisons=[compare_literal(spec,d,meter) for spec in (sign_change,repeated) for d in (17,18)]
    need(16 in (set(range(35))-{0,18,32}) and 16 in {0,16,32},"shifted rank permits the otherwise occupied even midpoint")

    saved=roster["d295-boundary-obstruction"]
    need(len(saved["row"]["core_edges"])==4 and sum(map(len,saved["row"]["leaf_pools"].values()))==4,
         "D295 exact four-multiple core-only obstruction operand")
    rank_trials=0
    for i,j in product(range(5),repeat=2):
        if i==j or (i-j)%2:
            continue
        for a in range(4):
            meter.charge(5)
            given=[abs(2*x+1-2*(j if x==a else i)) for x in range(4)]
            need(sorted(given)!=[1,3,5,7],"D295 symbolic boundary fixed literal check")
            rank_trials+=1

    case=Case(meter,120_000)
    row=roster["d294-regression"]["row"]
    prior=inverse_engine(Exchange(row),case)
    case.flush()
    need(prior["status"]=="POSITIVE","D294 residual argument fixed path")
    check_final(row,prior["certificate"]["labels"],meter)
    history=historical.historical({k:roster[k]["row"] for k in ("n159","n225")},meter)
    cap=Case(meter,1)
    try:
        strip(tiny,6,cap.charge)
    except Limit:
        cap.flush()
        need(cap.events==0,"strip cap before operand")
    else:
        raise ValueError("missing budget refusal")

    tables={}
    for spec in rows:
        a=table_profile(spec,32,meter.charge)
        need(a==table_profile(spec,34,meter.charge),"exact registered table normalization")
        tables[spec["case"]]=a
    meter.write(folder/"TABLES.json",tables)
    meter.write(folder/"CONTROL_RESULTS.json",dict(operands=receipts,small_profiles=profiles,
                sign_cases=validity,literal_comparisons=comparisons,d295_rank_trials=rank_trials,
                d294_labels=prior["certificate"]["labels"],history=history))
    return dict(fixture_groups=len(roster),literal_strip_operands=8,registered_tables=len(tables),science_starts=0)
