"""Read-only independent literal D302 verification. No solver or repository imports."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

E=Path(__file__).resolve().parent
ROOT=E.parents[2]
START=perf_counter(),process_time()
METRICS=Counter()


def need(ok,reason):
    if not ok:
        raise ValueError(reason)


def charge(n=1):
    METRICS["events"]+=n
    need(METRICS["events"]<=1_000_000 and perf_counter()-START[0]<=180
         and process_time()-START[1]<=120,"independent audit bounds")


def read(path,seal=None,length=None):
    n=path.stat().st_size
    METRICS["input_bytes"]+=n
    need(METRICS["input_bytes"]<=64*1024**2,"independent audit input")
    charge(1+n//64)
    d=path.read_bytes()
    got=sha256(d).hexdigest()
    need(len(d)==n and (length is None or n==length) and (seal is None or seal==got),
         "identity: "+str(path))
    return json.loads(d),got


def graph_digest(g):
    x=dict(vertices=sorted(g["vertices"]),edges=sorted(sorted(e) for e in g["edges"]))
    return sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def originals():
    cases,orig=read(E/"ORIGINALS.json")
    seeds,seed=read(E/"SEEDS.json")
    names={"A":"v0 v1 v2 v3 a b","B":"v0 v1 v2 a0 a1 b0 c0","C":"v0 v1 v2 v3 v4 a0 a1 b0 b1"}
    edges={"A":"v0-v1 v1-v2 v2-v3 v1-a v2-b",
           "B":"v0-v1 v1-v2 v0-a0 v0-a1 v1-b0 v2-c0",
           "C":"v0-v1 v1-v2 v2-v3 v3-v4 v1-a0 v1-a1 v3-b0 v3-b1"}
    quotas={k:{f"{k}{i}{5-i}":q for i in range(1,5) for q in [
          (2,0,0,1,i,5-i) if k=="A" else (0,1,0,2,i,2,5-i)]} for k in ("A","B")}
    quotas["C"]={f"C{a}{b}":(a,1,b,1,1,1,1,1,1) for a,b in ((1,2),(2,1),(3,0))}
    explicit={
      "A":{"L":[0,5,2,3,1,4,*range(6,14)],"S":[11,2,13,0,12,1,*range(3,11)]},
      "B":{"L":[0,4,2,6,5,1,3,*range(7,17)],"S":[2,15,0,14,13,1,16,*range(12,2,-1)]},
      "C":{"L":[0,8,3,7,6,1,2,4,5,*range(9,19)],"S":[6,17,3,18,0,4,5,1,2,*range(16,6,-1)]},
    }
    need([obj["key"] for obj in cases]==list(seeds)==["A","B","C"],"exact roster")
    for case in cases:
        k=case["key"]
        core=names[k].split()
        skeleton=[e.split("-") for e in edges[k].split()]
        tokens=[f"l{i+1}" for i in range({"A":8,"B":10,"C":10}[k])]
        need(case["core"]==core and case["edges"]==skeleton and case["tokens"]==tokens
             and case["spine"]==[v for v in core if v.startswith("v")],"independent literal skeleton and path")
        need([g["row"]["case"] for g in case["goals"]]==list(quotas[k]),"exact goal menu")
        for goal in case["goals"]:
            row=goal["row"]
            q=quotas[k][row["case"]]
            pools={u:[f"leaf:{u}:{i+1}" for i in range(n)] for u,n in zip(core,q,strict=True)}
            verts=core+[v for u in core for v in pools[u]]
            actual=skeleton+[[u,v] for u in core for v in pools[u]]
            charge(len(verts)+len(actual))
            need(list(q)==goal["quota"] and pools==goal["pools"] and row["graph"]==
                 dict(vertices=verts,edges=actual) and row["digest"]==graph_digest(row["graph"]),
                 "independent named original")
            r=row["reverse_map"]
            need(set(r)==set(verts) and set(r.values())==set(row["reversed"]["vertices"])
                 and len(set(r.values()))==len(verts) and row["reverse_spine"]==[r[v] for v in reversed(case["spine"])]
                 and {frozenset(r[v] for v in e) for e in actual}==set(map(frozenset,row["reversed"]["edges"]))
                 and row["reverse_digest"]==graph_digest(row["reversed"]),"literal reversal")
        for name,coords in explicit[k].items():
            st=seeds[k][name]
            need(st==dict(hosts=[0]*len(tokens),coords=coords),"independent supplied-spine coordinates")
            state_edges(case,st)
            need(len(set(coords))==len(coords),"literal graceful source")
    return cases,seeds,orig,seed


def state_edges(case,state):
    h,p=state["hosts"],state["coords"]
    n=len(case["core"])
    m=n+len(case["tokens"])-1
    charge(m+len(h)+len(p))
    need(len(p)==m+1 and len(h)==len(case["tokens"])
         and all(type(k) is int and 0<=k<n for k in h)
         and all(type(x) is int and 0<=x<=m for x in p) and min(p)==0 and max(p)==m,
         "literal compact state")
    names={u:i for i,u in enumerate(case["core"])}
    E0=[(names[u],names[v]) for u,v in case["edges"]]+[(u,n+i) for i,u in enumerate(h)]
    need(sorted(abs(p[u]-p[v]) for u,v in E0)==list(range(1,m+1)),"edge spectrum multiplicities")
    METRICS["states"]+=1
    METRICS["weights"]+=m
    return E0


def replay(case,prior,new,op,edges):
    a,b=prior["coords"],new["coords"]
    h,g=prior["hosts"],new["hosts"]
    k=len(case["core"])
    charge(2*len(a)+len(edges))
    if op["kind"]=="T":
        i,j,t=op["donor"],op["receiver"],op["tokens"]
        need(a==b and type(i) is type(j) is int and 0<=i<k and 0<=j<k and i!=j
             and len(t) in (1,2) and len(set(t))==len(t) and
             all(type(v) is int and 0<=v<len(h) and h[v]==i for v in t),"actual T occurrence")
        need(g==[j if u in t else x for u,x in enumerate(h)],"literal transferred incidence")
        if len(t)==1:
            x=a[k+t[0]]
            need(2*x==a[i]+a[j] or a[i]==a[j],"literal singleton T identity")
        else:
            need(a[k+t[0]]+a[k+t[1]]==a[i]+a[j],"literal pair T identity")
    else:
        c,eps,signed,offsets,shift=(op[key] for key in ("cuts","eps","signed","offsets","shift"))
        need(op["kind"]=="R" and h==g and len(c) in (1,2) and len(set(c))==len(c)
             and all(type(u) is int and 0<=u<len(edges) for u in c)
             and (len(c)==1 or max(c)<len(case["edges"]))
             and len(signed)==len(c) and all(type(x) is int for x in signed)
             and len(eps)==len(offsets)==len(c)+1
             and eps[0]==1 and all(type(x) is int and x in (-1,1) for x in eps)
             and offsets[0]==0 and all(type(x) is int for x in offsets) and type(shift) is int,
             "literal cut/signed identity and registered generator")
        # Independently use iterative connectivity closure, not solver propagation.
        left=[e for i,e in enumerate(edges) if i not in c]
        assigned={}
        for i in range(len(a)):
            if i in assigned:
                continue
            comp={i}
            while True:
                extension={v for x,y in left if x in comp or y in comp for v in (x,y)}
                charge(len(left)+len(extension))
                if extension<=comp:
                    break
                comp|=extension
            cid=len(set(assigned.values()))
            assigned.update((v,cid) for v in comp)
        raw=[eps[assigned[i]]*x+offsets[assigned[i]] for i,x in enumerate(a)]
        cut_edges=[edges[i] for i in c]
        need(len(set(assigned.values()))==len(c)+1 and min(raw)==shift
             and [v-shift for v in raw]==b and [raw[v]-raw[u] for u,v in cut_edges]==signed
             and sorted(abs(a[v]-a[u]) for u,v in cut_edges)==sorted(map(abs,signed)),
             "independent literal isometry reproduction")


def endpoint(case,target,state,record):
    row=target["row"]
    g=row["graph"]
    assigned=record["name_map"]
    allnames=case["core"]+case["tokens"]
    p=state["coords"]
    need(record["case"]==row["case"] and record["original_digest"]==row["digest"]
         and record["reverse_digest"]==row["reverse_digest"],"exact original endpoint identity")
    need(set(assigned)==set(allnames) and len(set(assigned.values()))==len(allnames)
         and all(assigned[u]==u for u in case["core"]) and set(assigned.values())==set(g["vertices"]),
         "exact retained names and token bijection")
    for i,u in enumerate(state["hosts"]):
        need(assigned[case["tokens"][i]] in target["pools"][case["core"][u]],"exact original actual parent")
    labels={assigned[u]:x for u,x in zip(allnames,p,strict=True)}
    m=len(p)-1
    comp={row["reverse_map"][v]:m-x for v,x in labels.items()}
    need(labels==record["labels"] and comp==record["reversed_complement"],"actual transported labels")
    for graph,f in ((g,labels),(row["reversed"],comp)):
        need(set(f)==set(graph["vertices"]) and len(f)==m+1 and all(type(x) is int for x in f.values())
             and set(f.values())==set(range(m+1)) and
             sorted(abs(f[u]-f[v]) for u,v in graph["edges"])==list(range(1,m+1)),
             "ordinary original/reversal exact palettes")
        charge(2*m+1)
    METRICS["endpoints"]+=1


def inspect_history(case,goal,seed,steps,result):
    need(bool(steps) and steps[0]["state"]==seed and steps[0]["operation"] is None
         and len(steps)<=257,"one literal configured seed and depth")
    previous=None
    renewals=0
    for step in steps:
        state=step["state"]
        edges=state_edges(case,state)
        charge(len(state["coords"]))
        need(step["collisions"]==len(state["coords"])-len(set(state["coords"])),"literal collision count")
        if previous is not None:
            replay(case,previous,state,step["operation"],old_edges)
            renewals+=int(step["operation"]["kind"]=="R")
        previous,old_edges=state,edges
    endpoint(case,goal,previous,result)
    return renewals


def artifact(folder,archive_hash,freeze):
    a,_=read(folder/"archive.json",archive_hash)
    need(a["status"]=="PASS" and a["freeze"]==freeze and a["stats"]["active"]==0
         and a["stats"]["lifetime"]==1 and a["commit_caps"]==[512*1024**2]*2,"native identity")
    if a["receipt"] is None:
        need(not (folder/"receipt.json").exists(),"unsealed adverse lifecycle")
        return None
    path=folder/"receipt.json"
    receipt,_=read(path,a["receipt"])
    need(receipt["status"]=="PASS" and receipt["freeze"]==freeze and
         receipt["accounting_scope"]=="snapshot before this final receipt write","actual receipt boundary")
    for name,r in receipt["bindings"].items():
        read(folder/name,r["sha256"],r["bytes"])
    size=path.stat().st_size
    totals=dict(events=receipt["events"]+1+size//64,input_bytes=receipt["input_bytes"],
                output_bytes=receipt["output_bytes"]+size,receipt_write_events=1+size//64,
                protected_calls=receipt["named_evaluations"])
    return read(folder/"RESULT.json",receipt["bindings"]["RESULT.json"]["sha256"])[0],totals


def fixed():
    q=E/"qualification-001"
    gate,_=read(q/"QUALIFIED.json")
    case,_=read(q/"ORIGINALS.json")
    seeds,_=read(q/"SEEDS.json")
    for name in ("stale","interrupted"):
        need(artifact(q/(name+"-001"),gate["archives"][name],gate["freeze"]) is None,
             "literal adverse readback")
    r,totals=artifact(q/"fixed-001",gate["archives"]["fixed"],gate["freeze"])
    count=inspect_history(case,case["goals"][0],seeds["L"],r["steps"],r["endpoint"])
    need(count==2 and r["steps"][1]["collisions"]>0 and r["steps"][3]["collisions"]>0,
         "fixed colliding control")
    final=r["steps"][-1]["state"]
    wrong=dict(r["endpoint"],name_map=r["endpoint"]["name_map"]|{case["tokens"][0]:case["core"][0]})
    try:
        endpoint(case,case["goals"][0],final,wrong)
    except ValueError as error:
        need(str(error)=="exact retained names and token bijection","wrong-name adverse reason")
    else:
        raise ValueError("wrong token name passed the independent audit")
    star=dict(core=["u","v"],edges=[["u","v"]],tokens=["l1","l2","l3"])
    T=r["pair_midpoint"]
    old=state_edges(star,T["before"])
    for label,items in (("pair",[0,2]),("midpoint",[1])):
        state_edges(star,T[label])
        replay(star,T["before"],T[label],dict(kind="T",donor=0,receiver=1,tokens=items),old)
    return dict(checks="literal independent sources, P4, pair, midpoint, lifecycle and receipt accounting",
                worker=totals,cost_controls=r["cost_controls"])


def results():
    roster,seeds,_,_=originals()
    stage=E/"science-001"
    conf,seal=read(stage/"FREEZE.json")
    rows,_=read(stage/"ORIGINALS.json",conf["originals"])
    src,_=read(stage/"SEEDS.json",conf["seeds"])
    need(conf["phase"]=="science" and rows==roster and src==seeds,"same frozen original and seeds")
    controller=stage/"CONTROLLER.json"
    head=read(controller)[0] if controller.is_file() else None
    if head:
        outer,_=read(E/"OUTER-SCIENCE.json")
        need(head["status"]=="PASS" and head["freeze"]==seal and head["starts"]==3
             and list(head["archives"])==["A","B","C"] and outer["native"]["lifetime"]==4
             and outer["native"]["active"]==0 and outer["commit_caps"]==[512*1024**2,1024**3],
             "exact completed native batch")
    ret={}
    for case in rows:
        key=case["key"]
        path=stage/("science-"+key)
        if not (path/"archive.json").is_file():
            ret[key]=dict(status="INCOMPLETE" if path.exists() else "UNVISITED",goals={})
            continue
        r,t=artifact(path,head["archives"][key] if head else None,seal)
        n=r["counters"]
        need(r["case"]==key and 0<=n["moves"]<=1_000_000 and 0<=n["expanded"]<=3000
             and 0<=n["generated"]<=100_000 and 0<=n["events"]<=70_000_000 and r["maximum_depth"]<=256
             and n["cpu_seconds"]<=1200 and n["wall_seconds"]<=1800 and t["events"]<=80_000_000
             and t["input_bytes"]<=512*1024**2 and t["output_bytes"]<=32*1024**2,"hard recorded limits")
        targets={g["row"]["case"]:g for g in case["goals"]}
        need(set(r["goals"])==set(targets) and set(r["histories"])=={
                name for name,status in r["goals"].items() if status=="PROVISIONAL"},"literal disposition roster")
        summary={}
        for name,result in r["histories"].items():
            c=inspect_history(case,targets[name],src[key][result["source"]],result["steps"],result)
            cl=("USES_R_" if c else "T_ONLY_")+result["source"]
            need(result["depth"]==len(result["steps"])-1 and c==result["renewals"]
                 and cl==result["classification"],"exact history summary")
            summary[name]=dict(depth=result["depth"],classification=cl,renewals=c,
                 max_collision=max(x["collisions"] for x in result["steps"]))
        ret[key]=dict(status=r["status"],reason=r["reason"],goals=r["goals"],counters=n,worker=t,
                      expanded_by_seed=r["expanded_by_seed"],histories=summary)
    return dict(provisional=ret)


def main():
    need(Path.cwd()==ROOT and Path(sys.executable).resolve()==ROOT/".venv/d269-runtime/python.exe",
         "actual audit workspace")
    mode,=sys.argv[1:]
    if mode=="roster":
        cases,_,orig,seed=originals()
        r=dict(originals=orig,seeds=seed,keys=[x["key"] for x in cases],
               max_order=max(g["row"]["order"] for c in cases for g in c["goals"]),
               goals=sum(len(c["goals"]) for c in cases))
    elif mode=="fixed":
        r=fixed()
    else:
        need(mode=="results","registered independent audit")
        r=results()
    r.update(status="PASS",metrics=dict(METRICS),cpu_seconds=process_time()-START[1],
             wall_seconds=perf_counter()-START[0])
    d=(json.dumps(r,indent=2)+"\n").encode()
    need(len(d)<4*1024**2,"audit output budget")
    with (E/f"AUDIT_{mode.upper()}.json").open("xb") as f:
        f.write(d)
    print(mode,r)


if __name__=="__main__":
    main()
