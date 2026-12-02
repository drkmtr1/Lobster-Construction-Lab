"""Prespecified literal actual histories and counter/lane controls."""
from research.d291_lane_gaps import model,search


def row(edges,n,root,tick):
    graph,digest=model.prior.sealed(edges,n)
    adj=model.prior.adjacency(edges,n)
    paths=model.prior.root_paths(adj,2,tick)
    model.require(root in {p[0] for p in paths},"fixed eligible root")
    return dict(edges=[list(e) for e in edges],n=n,paths=paths,graph=graph,digest=digest)


def record(labels,op=None,menu=None):
    return dict(labels=labels) if op is None else dict(labels=labels,operation=op,menu=menu)


def originals(tick):
    def fixture(edges,n,history,root=0):
        return dict(row=row(edges,n,root,tick),witness=dict(root=root,history=history,method="FIXED_LITERAL"))
    cases={
        "singleton":fixture([],1,[record([0])]),
        "edge":fixture([(0,1)],2,[record([0,1])]),
        "caterpillar":fixture([(0,1),(1,2),(2,3)],4,[
            record([0,1,-1,-1]),record([0,3,1,2],["path",1,2,3],[1,1,False,False])]),
        "genuine":fixture([(0,1),(0,2),(2,3),(0,4),(4,5)],6,[
            record([0,1,-1,-1,-1,-1]),record([0,3,2,1,-1,-1],["path",0,2,3],[1,1,False,False]),
            record([0,5,2,3,4,1],["path",0,4,5],[2,2,False,False])]),
        "moving":fixture([(0,1),(0,2),(2,3)],4,[
            record([0,1,-1,-1]),record([2,1,0,3],["path",0,2,3],[0,0,True,True])]),
        "odd-path":fixture([(0,1),(0,2),(0,3),(3,4)],5,[
            record([0,-1,-1,-1,-1]),record([0,1,2,-1,-1],["siblings",0,1,2],[1,0,False,False]),
            record([0,3,4,2,1],["path",0,3,4],[1,1,False,False])]),
        "nondeepest":fixture([(0,1),(1,2),(0,3),(0,4)],5,[
            record([0,-1,-1,-1,-1]),record([0,2,1,-1,-1],["path",0,1,2],[1,0,False,False]),
            record([0,2,1,4,3],["siblings",0,3,4],[2,0,False,False])]),
        "internal":fixture([(0,1),(0,2),(1,3)],4,[
            record([0,1,-1,-1]),record([0,2,3,1],["siblings",0,2,3],[0,0,True,True])]),
        "internal-positive":fixture([(0,1),(0,2),(1,3),(1,4)],5,[
            record([0,-1,-1,-1,-1]),record([0,2,1,-1,-1],["siblings",0,1,2],[1,0,False,False]),
            record([2,4,3,0,1],["siblings",1,3,4],[0,1,False,False])]),
    }
    g=cases["odd-path"]["row"]
    rec=cases["odd-path"]["witness"]
    n=g["n"]
    reversed_log=[]
    for step in rec["history"]:
        entry=record(step["labels"][::-1])
        if "operation" in step:
            k,h,a,b=step["operation"]
            entry.update(operation=[k,n-1-h,n-1-a,n-1-b],menu=step["menu"])
        reversed_log.append(entry)
    cases["renamed"]=fixture([(n-1-a,n-1-b) for a,b in g["edges"]],n,reversed_log,n-1)
    return cases


def rejected(call,reason):
    try:
        call()
    except ValueError as err:
        model.require(str(err)==reason,f"unexpected adverse: {err}")
    else:
        raise ValueError("expected rejection")


def evaluate(fixtures,path,meter):
    result={}
    total=0
    for key,case in fixtures.items():
        g,rec=case["row"],case["witness"]
        if key=="internal":
            rejected(lambda:search.audit(g,rec,meter,meter.charge),"actual restored incidence")
            continue
        total+=search.audit(g,rec,meter,meter.charge)
        result[key]=rec
    g=fixtures["caterpillar"]["row"]
    positive=[0,3,1,2]
    mapped=model.shifted(positive,(0,1,False,False),4,meter.charge)
    old_edges=g["edges"]
    model.require([abs(mapped[u]-mapped[v]) for u,v in old_edges]==[3,4,3]
                  and model.vacant(mapped,old_edges,4,meter.charge) is None,"specified adverse odd duplicate")
    for example in ("caterpillar","nondeepest"):
        g=fixtures[example]["row"]
        for label,engine in (("forward",search.forward),("inverse",search.inverse)):
            tick=search.Charge(meter,50_000)
            witness,_=engine(g,tick)
            model.require(witness is not None,"known fixed traversal")
            total+=search.audit(g,witness,meter,tick)
            tick.finish()
            result[label+"-"+example]=witness
    hub=model.hub(fixtures["nondeepest"]["row"],meter.charge)
    model.require(hub is not None,"unbounded zero-host dispatch")
    total+=search.audit(fixtures["nondeepest"]["row"],hub,meter,meter.charge)
    result["hub"]=hub
    tick=search.Charge(meter,3)
    tick(3)
    try:
        tick(1)
    except search.Limit:
        model.require(tick.count==3,"exact soft limit")
    else:
        raise ValueError("unexpected fourth event")
    tick.finish()
    meter.write(path/"FIXED_HISTORIES.json",result)
    report=dict(fixed_histories=len(result),stages=total,adverse_weights=[3,4,3],science_nodes=0)
    meter.write(path/"CONTROL_RESULTS.json",report)
    return report
