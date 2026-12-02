"""Literal algebra, named bounded expansions and independent fixed controls."""
from hashlib import sha256
import json

from lcl.verify import verify_certificate
from research.d291_lane_gaps import model as gaps, search
from research.d292_width_renewal import model,probe


def row(edges,n,hosts,tick):
    graph,digest=model.trees.sealed(edges,n)
    adj=model.trees.adjacency(edges,n)
    paths=model.trees.root_paths(adj,2,tick)
    return dict(edges=[list(e) for e in edges],n=n,hosts=hosts,paths=paths,graph=graph,digest=digest)


def originals(registry,prior,tick):
    # Entries are exact named graphs, not a list of assignments to find.
    out={
        "edge":row([(0,1)],2,[0,1],tick),
        "singleton":row([],1,[0],tick),
        "star":row([(0,j) for j in range(1,8)],8,[4],tick),
        "nondeepest":prior["nondeepest"],
        "inward":prior["caterpillar"],
    }
    out.update((f'{r["proof"]}-{r["n"]}',r) for r in registry if r["proof"])
    return out


def rejected(call,reason):
    try:
        call()
    except ValueError as err:
        model.require(str(err)==reason,f"unexpected adverse: {err}")
    else:
        raise ValueError("expected rejection")


def check(graph,labels,meter):
    meter.charge(len(graph["vertices"])+len(graph["edges"]))
    body=dict(vertices=sorted(graph["vertices"]),edges=sorted(sorted(e) for e in graph["edges"]))
    seal=sha256(json.dumps(body,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    meter.named+=1
    model.require(meter.named<=meter.limits["named_evaluations"],"protected checker cap")
    verdict=verify_certificate(graph,labels,expected_graph_digest=seal)
    model.require(verdict["valid"],"unchanged exact named checker")
    return dict(digest=seal,graph=graph,labels=labels,weights=verdict["edge_differences"])


def show_program(graph,seed,layout,widths,meter):
    tick=meter.charge
    report=model.certificate(graph,seed,layout,tick)
    same=probe.test(graph,seed,layout,tick)
    model.require(report is not None and report==same,"independent integer coefficient certificate")
    out=[]
    last=None
    prior_widths=None
    for width in widths:
        actual,labels=model.expanded(graph,layout,width,tick)
        old=graph["graph"]
        expected={frozenset(e) for e in old["edges"]}
        names=set(old["vertices"])
        for i,w in enumerate(width):
            host=old["vertices"][graph["hosts"][i]]
            for p in (0,1):
                for j in range(w):
                    tick(1)
                    name=f"d292:{host}:{p}:{j}"
                    names.add(name)
                    expected.add(frozenset((host,name)))
        tick(len(names)+len(expected))
        model.require(set(actual["vertices"])==names and {frozenset(e) for e in actual["edges"]}==expected,
                      "exact frozen target expansion")
        out.append(dict(widths=width)|check(actual,labels,meter))
        if last is not None:
            # Replay the exact one-width D291 shape using names and sorted lanes.
            add=set(labels)-last.keys()
            model.require(len(add)==2 and len({labels[v]%2 for v in add})==2,"one new actual pair")
            delta=[i for i,(a,b) in enumerate(zip(prior_widths,width,strict=True)) if a!=b]
            model.require(len(delta)==1 and width[delta[0]]==prior_widths[delta[0]]+1,
                          "one named width increment")
            host=graph["graph"]["vertices"][graph["hosts"][delta[0]]]
            model.require({frozenset(e) for e in actual["edges"] if set(e)&add}==
                          {frozenset((host,v)) for v in add},"exact newly attached siblings")
            for p in (0,1):
                a=sorted((v for v in last if last[v]%2==p),key=last.__getitem__,reverse=bool(p))
                b=sorted((v for v in labels if labels[v]%2==p and v in last),
                         key=labels.__getitem__,reverse=bool(p))
                tick(len(a)+len(b))
                model.require(a==b,"preserved actual lane order")
        last,prior_widths=labels,width
    return dict(seed=seed,lanes=layout,affine=report,stages=out)


def evaluate(fixtures,folder,meter):
    tick=meter.charge
    proofs={}
    for proof,graph in fixtures.items():
        if proof.split("-")[0] not in {"SUBDIVIDED_STAR","CORONA_STAR"}:
            continue
        chosen=next(path for path in graph["paths"] if path[0]==graph["hub"])
        history=gaps.hub(graph|{"paths":[chosen]},tick)
        model.require(history is not None,"known independent signed hub history")
        search.audit(graph,history,meter,tick)
        proofs[proof]=dict(digest=graph["digest"],history=history)
    inherited=fixtures["nondeepest"]
    search.audit(inherited["row"],inherited["witness"],meter,tick)
    double=[[0,3,2],[2,1,3]]
    conflict=[[0,2,3],[2,1,3]]
    seed=[0,1]
    model.require(model.single(fixtures["edge"],seed,0,(1,0),tick)
                  and model.single(fixtures["edge"],seed,1,(1,1),tick),"valid single-axis projections")
    model.require(model.certificate(fixtures["edge"],seed,conflict,tick) is None
                  and probe.test(fixtures["edge"],seed,conflict,tick) is None,"foreign-fold rejection")
    g,bad=model.expanded(fixtures["edge"],conflict,[1,2],tick)
    weights=[abs(bad[a]-bad[b]) for a,b in g["edges"]]
    model.require(weights.count(1)>=2,"actual duplicate foreign fold")
    programs={
        "double":show_program(fixtures["edge"],seed,double,[[0,0],[1,0],[1,1],[1,2],[2,2]],meter),
        "empty_lane":show_program(fixtures["singleton"],[0],[[0,1],[1]],[[0],[1],[2]],meter),
    }
    oddseed=inherited["witness"]["history"][-1]["labels"]
    odd=inherited["row"]|{"hosts":[0]}
    even,oddlane=model.lanes(oddseed)
    programs["odd_renewal"]=show_program(odd,oddseed,[even+[len(oddseed)],[len(oddseed)]+oddlane],
                                          [[0],[1],[2],[3]],meter)
    inward=fixtures["inward"]
    old=inward["witness"]["history"][-1]["labels"]
    model.require(old==[0,3,1,2] and not model.single(inward["row"],old,0,(2,2),tick),
                  "inward old odd edge rejection")
    fold=[old[2]-old[3]+2*t for t in range(3)]
    model.require(fold==[-1,1,3],"actual signed inward fold")
    star=fixtures["star"]
    star_labels=list(range(star["n"]))
    check(star["graph"],dict(zip(star["graph"]["vertices"],star_labels,strict=True)),meter)
    spokes=[(star_labels[a]//2,star_labels[b]//2) for a,b in star["edges"]
            if not star_labels[a]%2 and not star_labels[b]%2]
    marked=star_labels[star["hosts"][0]]//2
    model.require(marked==2 and spokes==[(0,1),(0,2),(0,3)],"exact actual adverse host")
    audit_star=[]
    for reflect in (False,True):
        z=[3-i if reflect else i for i in range(4)]
        for g in range(5):
            tick(4)
            old=[abs((z[a]+(z[a]>=g))-(z[b]+(z[b]>=g))) for a,b in spokes]
            fresh=abs(z[marked]+(z[marked]>=g)-g)
            model.require(sorted([*old,fresh])!=[1,2,3,4],"fixed actual star port impossible")
            audit_star.append([reflect,g,old,fresh])
    meter.write(folder/"FIXED_PROGRAMS.json",programs)
    meter.write(folder/"SYMBOLIC_OBSTRUCTION_HISTORIES.json",proofs)
    result=dict(programs=len(programs),expanded_checks=sum(len(x["stages"]) for x in programs.values()),
                foreign_conflict_weights=weights,inward_fold=fold,star_checks=audit_star,science_nodes=0)
    meter.write(folder/"CONTROL_RESULTS.json",result)
    return result
