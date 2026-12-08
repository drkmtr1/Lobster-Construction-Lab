"""Literal D418 freeze, deterministic roles, and conservative job reservations."""
from collections import Counter
from itertools import combinations
import json
import math

from d417_geometry import ROOT, digest, put, require, wire
from lcl.model import graph_digest
from lcl.verify import verify_certificate, verify_graph


DOC = ROOT/"evidence/validation/D418_TAIL_JOINT_PORT"
PRIOR = ROOT/"evidence/validation/D417_WEIGHTED_GEOMETRY"
PRIOR_RUN = ROOT/"runs/d417-geometry-3e76/I"
SCIENCE = "D418 independent tails and joint ports"
FIXTURE = "D418 disposable controls"
TOTAL = dict(permutations=90_000,geometries=512_000,cells=10_100,transitions=5_100_000_000,
             cuts=1_500_000,checks=750_000,operations=40_000_000_000_000)
PER_JOB = dict(permutations=40_320,geometries=8_000,cells=156,transitions=80_000_000,
               cuts=9_000,checks=9_000,operations=1_000_000_000_000)
CHARGE = dict(permutations=2_048,geometries=1_048_576,cells=1_048_576,transitions=4_096,
              cuts=1_048_576,checks=131_072)
CELL_CAP=500_000


def read(path):
    return json.loads(path.read_bytes())


def edge(u,v):
    return tuple(sorted((u,v)))


def induced(g,removed):
    removed=set(removed)
    return dict(vertices=[v for v in g["vertices"] if v not in removed],
                edges=[tuple(e) for e in g["edges"] if not removed.intersection(e)],
                spine=[v for v in g["spine"] if v not in removed])


def h_data(g):
    require(verify_graph(g)["valid"],"Invalid marked core topology")
    index={v:i for i,v in enumerate(g["vertices"])}
    return dict(graph=g,digest=graph_digest(g),edges=[(index[u],index[v]) for u,v in g["edges"]],
                k=len(index))


def neighborhoods(g):
    near={v:[] for v in g["vertices"]}
    for u,v in g["edges"]:
        near[u].append(v); near[v].append(u)
    return near


def role(key,case,kind,original,core,wm,deleted):
    q=induced(original,deleted)
    hosts=neighborhoods(q)
    marked=wm["graph"]["vertices"]
    pools=[sorted(v for v in hosts[u] if v not in marked) for u in marked]
    require({v for row in pools for v in row}==set(q["vertices"])-set(marked)
            and all(len(hosts[v])==1 for row in pools for v in row),"Retained nonleaf is unmarked")
    marked_edges=sorted(edge(u,v) for u,v in q["edges"] if u in marked and v in marked)
    require(marked_edges==sorted(edge(u,v) for u,v in wm["graph"]["edges"]) and verify_graph(q)["valid"],
            "Wrong induced marked or source graph")
    removed_edges=[edge(*e) for e in original["edges"] if set(e).intersection(deleted)]
    require(all(v in marked or v in deleted for e in removed_edges for v in e),"Unmarked physical port")
    return dict(key=key,case=case,kind=kind,core=core,deleted=tuple(deleted),new_edges=removed_edges,
                q=q,q_digest=graph_digest(q),pools=pools)


def canonical_deletions(g):
    hosts=neighborhoods(g)
    pools={u:sorted(v for v in row if len(hosts[v])==1) for u,row in hosts.items() if len(row)>1}
    active=[u for u in sorted(pools) if pools[u]]
    for u in active:
        if len(pools[u])>=2:
            yield "siblings",tuple(pools[u][:2]),math.comb(len(pools[u]),2)
    for a,b in combinations(active,2):
        yield "separate",(pools[a][0],pools[b][0]),len(pools[a])*len(pools[b])
    for u in active:
        if len(hosts[u])==2 and len(pools[u])==1:
            yield "arm",(u,pools[u][0]),1


def freeze():
    before=read(PRIOR/"FROZEN.json")
    results=read(PRIOR/"RESULTS.json")
    custody=read(PRIOR/"CUSTODY_I.json")
    lookup={r["key"]:r for r in before["roles"]}
    original={k:dict(graph=v["graph"],digest=v["digest"],core=v["core"])
              for k,v in before["originals"].items()}
    marked={key:h_data(v["graph"]) for key,v in before["cores"].items()}
    borrowed,exclusions,aliases=[],[],{}
    identities={}
    ordinal=0
    for r in results["roles"]:
        if not r["source"]:
            continue
        task=lookup[r["key"]]
        T=original[task["original"]]["graph"]
        H=marked[task["core"]]["graph"]["vertices"]
        require(r["frozen_graph"]==task["digest"]==graph_digest(task["graph"]),"D417 role identity drift")
        for lane,rows in sorted(r["retained"].items()):
            for pos,row in enumerate(rows):
                key=f"A{ordinal:03d}"; ordinal+=1
                exact=[r["key"],lane,pos]
                labels=row["labeling"]
                require(set(labels)==set(task["graph"]["vertices"])
                        and row["lift"]["entered"]==len(T["vertices"])
                        and len(row["lift"]["cut_tape"])==len(T["vertices"]),"Prior source or literal menu missing")
                zero=next(u for u in H if labels[u]==0)
                M=max(labels[u] for u in H)
                t=len(labels)-1-M
                if not t:
                    exclusions.append(dict(key=key,occurrence=exact,blocked=not row["lift"]["positive_cuts"]))
                    continue
                y=next(v for v,x in labels.items() if x==len(labels)-1)
                z=task["removed"]
                require(y not in H and neighborhoods(task["graph"])[y]==[zero],"Invalid borrowed high-tail owner")
                data=dict(key=key,case=task["original"],Q1=task["graph"],Q1_digest=task["digest"],
                          original_digest=original[task["original"]]["digest"],labels=labels,
                          z=z,y=y,zero=zero,marked=H,M=M,tail=t,prior_lift=row["lift"],occurrences=[exact])
                signature=wire([data[k] for k in ("case","Q1_digest","labels","z","y")])
                if signature in identities:
                    identities[signature]["occurrences"].append(exact)
                    aliases[key]=identities[signature]["key"]
                else:
                    borrowed.append(data)
                    identities[signature]=data
    require(ordinal==220,"Changed D417 smaller source inventory")
    paired,direct,banks,existing=[],[],{},{}
    for case in ("C8-M","C9-M"):
        T=original[case]["graph"]
        core=original[case]["core"]
        old=marked[core]
        oldrec=read(PRIOR_RUN/f"core-{core}"/"RECEIPT.json")
        raw=(PRIOR_RUN/f"core-{core}"/"CORE_MAPS.json").read_bytes()
        custody_row=custody["payloads"][f"core-{core}/CORE_MAPS.json"]
        require(oldrec["status"]=="COMPLETE" and oldrec["core_digest"]==old["digest"]
                and oldrec["roster_sha256"]==digest(raw)==custody_row["sha256"]
                and len(raw)==custody_row["bytes"],"Prior independent core bank changed")
        existing[core]=dict(sha256=digest(raw),count=oldrec["graceful_count"],
                            path=(PRIOR_RUN/f"core-{core}"/"CORE_MAPS.json").relative_to(ROOT).as_posix())
        logs=list(canonical_deletions(T))
        require(len(logs)=={"C8-M":28,"C9-M":36}[case],"Physical pair scope changed")
        for ordinal,(kind,deleted,represented) in enumerate(logs):
            actual_core=core
            if kind=="arm":
                actual_core=f"{core}-arm-{deleted[0]}"
                wm=h_data(induced(old["graph"],(deleted[0],)))
                marked[actual_core]=wm
                banks[actual_core]=wm
            row=role(f"{case}-P{ordinal:02d}",case,kind,T,actual_core,marked[actual_core],deleted)
            row["represented"]=represented
            paired.append(row)
        raw_geometry=read(PRIOR_RUN/f"{case}-O"/"GEOMETRY.json")
        known=sorted({tuple(x["marks"]) for key in ("reflected","adjacent") for x in raw_geometry[key]})
        direct.append(dict(role(case+"-O",case,"direct",T,core,old,()),prior_marks=known))
    require(len(paired)==64 and len(banks)==3,"Physical role envelope changed")
    return dict(purpose=SCIENCE,originals=original,marked=marked,borrowed=borrowed,tail_free=exclusions,
                dedup_aliases=aliases,paired=paired,direct=direct,banks=banks,existing=existing,
                provenance=dict(prior_results=digest((PRIOR/"RESULTS.json").read_bytes()),prior_terminal=
                                "71d3d7feef7c863a995ea19e8c76e7951a62bfd9"))


def caps(frozen):
    cap={}
    def bound(key,**fields):
        row=dict.fromkeys(TOTAL,0)|fields
        row["operations"]=sum(row[k]*v for k,v in CHARGE.items())
        require(all(row[k]<=v for k,v in PER_JOB.items()),f"Individual envelope {key}")
        cap[key]=row
    for key,r in frozen["banks"].items(): bound(key,permutations=math.factorial(r["k"]))
    for row in frozen["borrowed"]:
        n=len(frozen["originals"][row["case"]]["graph"]["vertices"])
        cuts=n*(n-1)
        bound(row["key"],cuts=cuts,checks=1+3*cuts)
    for row in frozen["paired"]+frozen["direct"]:
        k=frozen["marked"][row["core"]]["k"]
        n=len(frozen["originals"][row["case"]]["graph"]["vertices"])
        direct=row["kind"]=="direct"
        retained=12
        cells=retained*(1 if direct else 13)
        max_bank=frozen["existing"].get(row["core"],{}).get("count",432)
        bound(row["key"],geometries=(k-1 if direct else 2*k-2)*max_bank,cells=cells,
              transitions=cells*CELL_CAP,cuts=0 if direct else retained*(n*(n-1)+12),
              checks=retained if direct else retained*61)
    sums=Counter()
    for r in cap.values(): sums.update(r)
    require(len(cap)<=289 and all(sums[k]<=v for k,v in TOTAL.items()),"Aggregate finite envelope")
    return cap,dict(sums)
