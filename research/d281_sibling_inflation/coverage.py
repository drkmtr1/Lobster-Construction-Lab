"""Fixed named supplies, exact negative scope and archived support witnesses."""
from collections import Counter

from . import model as m, search


def literal(profile, spine, centers, terminals):
    labels={f"s:{i}":v for i,v in enumerate(spine)}
    labels.update({f"b:{i}:{j}":v for i,sec in enumerate(centers) for j,v in enumerate(sec)})
    labels.update({f"l:{i}:{j}:{k}":v for i,sec in enumerate(terminals)
                   for j,seq in enumerate(sec) for k,v in enumerate(seq)})
    m.require(set(labels)==set(m.original(profile)["vertices"]),"literal actual profile")
    return labels


def fixed(roster,path,meter):
    data=roster["fixed"]
    results={}
    pair=data["paired-star"]
    lab=literal(pair["profile"],[0],[[4,2,5]],[[[1,3],[],[]]])
    results["paired-star"]=m.witness(pair,2,lab,meter)
    c=results["paired-star"]["columns"]
    m.require(c["l:0:0:0"]==[0,0,0,1,0] and c["l:0:0:1"]==[0,0,0,-1,0],
              "exact opposite columns at advertised edge")

    opposite=data["opposite-siblings"]
    lab=literal(opposite["profile"],[0,6],[[7],[1]],[[[3,5]],[[2,4]]])
    results["opposite-siblings"]=m.witness(opposite,3,lab,meter)
    m.require(sorted(results["opposite-siblings"]["widths"].values())==[1,1,2],
              "genuine opposite and zero columns in the same labeling")
    for change,reason in (({"l:0:0:0":2},"same-seed exact inflation kernel"),
                          ({"l:0:0:0":1,"l:0:0:1":1},"exact sibling sizes and original identities"),
                          ({"s:0":2},"explicit nonnegative integral token widths")):
        mask=3
        try:
            m.inflate(opposite["profile"],m.increased(opposite["profile"],opposite["groups"],mask),
                      opposite["groups"],lab,change,meter.charge)
        except ValueError as exc:
            m.require(str(exc)==reason,"observed subordinate defect identity")
        else:
            raise ValueError("malformed or incompatible group enlargement passed")
    try:
        m.inflate(opposite["profile"],opposite["profile"],
                  [[p,other[1]] for ((p,_),other) in zip(opposite["groups"],opposite["groups"][::-1],strict=True)],
                  lab,{},meter.charge)
    except ValueError as exc:
        m.require(str(exc)=="exact original sibling groups and parents","wrong parent rejected")
    else:
        raise ValueError("wrong actual parent accepted")

    leaf=data["empty-and-direct"]
    results["empty-and-direct"]=m.witness(leaf,3,m.caterpillar(m.original(leaf["profile"])),meter)

    star=data["ordinary-star"]
    lab=literal(star["profile"],[0],[[6,5,3]],[[[4],[1],[2]]])
    results["ordinary-star"]=m.witness(star,0,lab,meter)
    m.require(not m.widths_for(star["groups"],results["ordinary-star"]["columns"]),"ordinary seed distinct from inflation")
    # For the center of label two in its compressed 3-star all five gaps fail.
    m.require(all(abs(2+(p<=2)-p)!=(p if 1<=p<=3 else 4) for p in range(5)),
              "exact no insertion at compressed center rank two")
    unit=data["M11"]
    lab=literal(unit["profile"],[1,4],[[3],[0]],[[[2]],[[5]]])
    results["M11"]=m.witness(unit,3,lab,meter)
    run=data["M-run"]
    lab=literal(run["profile"],[1,10,4,7],[[11],[2],[8],[5]],[[[0]],[[9]],[[3]],[[6]]])
    try:
        m.witness(run,6,lab,meter)
    except ValueError as exc:
        m.require(str(exc)=="same-seed selected support","implicit pure support rejects coupled fixture")
    else:
        raise ValueError("pure support accepted coupled-only growth")
    results["M-run"]=m.witness(run,6,lab,meter,{"l:1:0:0":2,"l:2:0:0":2})
    cols=results["M-run"]["columns"]
    m.require(sum(map(abs,cols["l:1:0:0"]))==sum(map(abs,cols["l:2:0:0"]))==1
              and all(a==-b for a,b in zip(cols["l:1:0:0"],cols["l:2:0:0"],strict=True))
              and not m.widths_for(run["groups"],cols).keys() & {1,2},"only coupled connector can grow")
    # Corrupted endpoint weights are rejected before protected promotion.
    bad=dict(lab)
    bad["l:0:0:0"],bad["l:2:0:0"]=bad["l:2:0:0"],bad["l:0:0:0"]
    try:
        m.exact_label(m.original(run["profile"]),bad,run["targets"][0][0],meter)
    except ValueError as exc:
        m.require(str(exc)=="actual edge spectrum","wrong original weight rejected")
    else:
        raise ValueError("bad edge spectrum accepted")

    engine_receipts=[]
    for method, cap in zip((search.primary,search.independent),search.FIXED,strict=True):
        engine=search.Engine(meter,cap)
        got,status,_=method(unit,engine)
        m.require(status=="FULL_BOUND_WITNESSED" and set(got)=={3},"known full support fixed traversal")
        engine_receipts.append(engine.receipt())
    meter.write(path/"FIXED_CERTIFICATES.json",results)
    return engine_receipts


def science(roster,path,meter):
    outcomes={}
    archive={}
    primary=search.Engine(meter,search.INITIAL[0])
    independent=search.Engine(meter,search.INITIAL[1])
    archived=0
    for e in roster["cases"]:
        tag=e["key"]
        f=len(e["targets"])-1
        after=None
        permissible=search.limits(e)
        if e["caterpillar"]:
            labels=m.caterpillar(m.original(e["profile"]))
            got={f:labels}
            first="SYMBOLIC_CATERPILLAR"
            complete=True
            n1=n2=0
        else:
            got,first,n1=search.primary(e,primary)
            if first=="FULL_BOUND_WITNESSED":
                complete=True
                n2=0
            else:
                check,after,n2=search.independent(e,independent)
                if first==after=="EXHAUSTED":
                    m.require(set(check)==set(got) and n1==n2,"dual exhaustive mask and labeling counts")
                if first=="EXHAUSTED":
                    m.require(all(any(mask&prior==mask for prior in got) for mask in check),
                              "independent result cannot exceed exact primary exhaustion")
                if after=="EXHAUSTED":
                    m.require(all(any(mask&prior==mask for prior in check) for mask in got),
                              "primary result cannot exceed exact independent exhaustion")
                for mask,labels in check.items():
                    search.maximal_put(got,mask,labels)
                complete=search.done(got,permissible) or first==after=="EXHAUSTED"
        scopes=[]
        for q in range(f+1):
            if any(q&mask==q for mask in got):
                status="SUPPORTED"
            elif e["star_obstruction"] and q==f:
                status="ANALYTICAL_STAR"
            elif complete:
                status="JOINTLY_EXHAUSTED"
            else:
                status="INCOMPLETE"
            scopes.append(status)
        outcomes[tag]={"primary":first,"independent":after,"masks":scopes,"maxima":sorted(got),
                       "graceful_counts_scanned":[n1,n2],"exact":complete}
        archived+=len(got)
        m.require(archived<=1776,"exact witness mask cap")
        archive[tag]=[m.witness(e,q,got[q],meter) for q in sorted(got)]
    meter.write(path/"MASKS.json",outcomes)
    meter.write(path/"WITNESSES.json",archive)
    return {"primary":primary.receipt(),"independent":independent.receipt(),"archived":archived,
            "census":Counter(x for row in outcomes.values() for x in row["masks"])}
