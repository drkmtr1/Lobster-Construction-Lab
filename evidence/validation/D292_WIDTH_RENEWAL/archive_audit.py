"""Read-only audit of the fixed archive and four symbolic original witnesses."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter,process_time

EVIDENCE=Path(__file__).resolve().parent
ROOT=EVIDENCE.parents[2]
FIX=EVIDENCE/"fixed-release-001"
V=ROOT/"evidence/validation"
D289=V/"D289_RECURSIVE_PAIRING"
D290=V/"D290_ADAPTIVE_PHASE"
D291=V/"D291_LANE_GAPS"
ALIASES={
    "registration":EVIDENCE/"REGISTRATION.md",
    "acceptance":EVIDENCE/"D291_ACCEPTANCE.md",
    "previous_originals":D289/"fixed-release-002/ORIGINALS.json",
    "previous_certificates":D289/"fixed-release-002/fixed-001/NAMED_CERTIFICATES.json",
    "previous_controls":D289/"fixed-release-002/fixed-001/DEFECT_CONTROLS.json",
    "failed_fixed":D289/"fixed-release-001/failed-sources/fixed.py",
    "d290_registry":D290/"fixed-release-001/REGISTRY.json",
    "d290_certificates":D290/"science-release-001/science-001/CERTIFICATES.json",
    "d290_controls":D290/"fixed-release-001/fixed-001/REGRESSIONS.json",
    "prior_lane_fixtures":D291/"fixed-release-001/ORIGINALS.json",
    "prior_lane_controls":D291/"fixed-release-001/fixed-001/CONTROL_RESULTS.json",
    "d287_unclosed":V/"D287_WHOLE_SPINE/fixed-failure-001/failed-sources/fixed.py",
    "d287_guard":V/"D287_WHOLE_SPINE/audit-repair-002/archive_audit.py",
}
TOTAL=Counter()


def read(path,seal=None):
    raw=path.read_bytes()
    TOTAL["reads"]+=1
    TOTAL["bytes"]+=len(raw)
    if isinstance(seal,dict):
        assert len(raw)==seal["bytes"] and sha256(raw).hexdigest()==seal["sha256"],str(path)
    elif seal is not None:
        assert sha256(raw).hexdigest()==seal,str(path)
    return json.loads(raw) if path.suffix==".json" else raw


def digest(graph):
    body=dict(vertices=sorted(graph["vertices"]),edges=sorted(sorted(e) for e in graph["edges"]))
    return sha256(json.dumps(body,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def adjacency(row):
    adj=[set() for _ in range(row["n"])]
    for a,b in row["edges"]:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def paths(adj,limit):
    for root in range(len(adj)):
        parents={root:-1}
        order=[root]
        for u in order:
            for v in adj[u]-parents.keys():
                parents[v]=u
                order.append(v)
        for last in order:
            u=last
            near={u}
            while u!=root:
                u=parents[u]
                near.add(u)
            for _ in range(limit):
                near|={v for u in near for v in adj[u]}
            if len(near)==len(adj):
                yield root,[parents[u] for u in range(len(adj))]
                break


def terminal_history(row,hist):
    n=row["n"]
    adj=adjacency(row)
    assert digest(row["graph"])==row["digest"]
    root=hist["root"]
    assert root in dict(paths(adj,2))
    last=None
    for step in hist["history"]:
        lab=step["labels"]
        live={v for v,f in enumerate(lab) if f>=0}
        assert len(lab)==n and sorted(lab[v] for v in live)==list(range(len(live)))
        assert root in live and lab[root]%2==0
        weights=[abs(lab[a]-lab[b]) for a,b in row["edges"] if {a,b}<=live]
        assert sorted(weights)==list(range(1,len(live)))
        if last is None:
            assert len(live)==(1 if n%2 else 2) and lab[root]==0
            assert len(live)==1 or (live-{root})<=adj[root]
        else:
            q,h,a,b=step["operation"]
            old={v for v,f in enumerate(last) if f>=0}
            assert live-old=={a,b} and old<live and h in old
            assert lab[a]%2!=lab[b]%2
            if q=="path":
                assert adj[a]&live=={h,b} and adj[b]&live=={a} and lab[a]%2==lab[h]%2
            else:
                assert q=="siblings" and adj[a]&live==adj[b]&live=={h}
            for p in (0,1):
                old_lane=sorted((v for v in old if last[v]%2==p),key=last.__getitem__,reverse=bool(p))
                new_lane=sorted((v for v in live if lab[v]%2==p),key=lab.__getitem__,reverse=bool(p))
                inserted,=set(new_lane)-old
                assert new_lane.index(inserted)==step["menu"][p]
                assert [v for v in new_lane if v!=inserted]==(
                    old_lane[::-1] if step["menu"][p+2] else old_lane)
            TOTAL["history_steps"]+=1
        last=lab
        TOTAL["history_stages"]+=1
        TOTAL["history_differences"]+=len(weights)
    assert last is not None and min(last)>=0


def check_program(row,program):
    n,k=row["n"],len(row["hosts"])
    words,seed=program["lanes"],program["seed"]
    names=row["graph"]["vertices"]
    for p in (0,1):
        old=sorted((u for u in range(n) if seed[u]%2==p),key=seed.__getitem__,reverse=bool(p))
        assert [u for u in words[p] if u<n]==old and sorted(u for u in words[p] if u>=n)==list(range(n,n+k))

    def coordinate(p,u,width):
        past=words[p][:words[p].index(u)]
        index=sum(1 if v<n else width[v-n] for v in past)
        return 2*index if p==0 else 2*(n//2+sum(width))-1-2*index

    def signed(key,p,width):
        ix=int(key[1:])
        if key[0]=="E":
            u,v=row["edges"][ix]
            d=coordinate(seed[u]%2,u,width)-coordinate(seed[v]%2,v,width)
            return [d,d]
        host=row["hosts"][ix]
        physical=(seed[host]+p)%2
        a=coordinate(physical,n+ix,width)-coordinate(seed[host]%2,host,width)
        return [a,a+(2-4*physical)*(width[ix]-1)]

    for p,block in enumerate(program["affine"]):
        pos=[1-p]+[0]*k
        for a in block:
            key,var,rank=a["key"],a["variable"],a["minimum"]
            assert rank==pos
            if p:
                zero=[0]*k
                if var is not None:
                    zero[var]=1
                base=signed(key,p,zero)
                for i in range(k):
                    move=zero[:]
                    move[i]+=1
                    assert all(b*(x-b)>=0 for b,x in zip(base,signed(key,p,move),strict=True))
            for i in range(-1,k):
                width=[1+int(i==j) for j in range(k)]
                start=min(map(abs,signed(key,p,width)))//2
                assert start==rank[0]+sum(x*y for x,y in zip(rank[1:],width,strict=True))
                TOTAL["affine_probes"]+=1
            pos[0 if var is None else var+1]+=1
        assert pos==[(n+1-p)//2]+[1]*k
    for a in program["stages"]:
        widths,graph,labels=a["widths"],a["graph"],a["labels"]
        expected_edges={frozenset(e) for e in row["graph"]["edges"]}
        expected={}
        for p in (0,1):
            for u in words[p]:
                first=coordinate(p,u,widths)
                if u<n:
                    expected[names[u]]=first
                else:
                    i=u-n
                    for j in range(widths[i]):
                        h=names[row["hosts"][i]]
                        leaf=f"d292:{h}:{p}:{j}"
                        expected[leaf]=first+(2-4*p)*j
                        expected_edges.add(frozenset((h,leaf)))
        assert set(expected)==set(graph["vertices"]) and labels==expected and digest(graph)==a["digest"]
        assert {frozenset(e) for e in graph["edges"]}==expected_edges
        weights=[abs(labels[u]-labels[v]) for u,v in graph["edges"]]
        assert sorted(labels.values())==list(range(len(labels))) and sorted(weights)==list(range(1,len(labels)))
        assert a["weights"]==weights
        TOTAL["expanded_checks"]+=1
        TOTAL["expanded_differences"]+=len(weights)


def main():
    start,cpu=perf_counter(),process_time()
    gate=read(FIX/"QUALIFIED.json")
    seal=read(FIX/"FREEZE.json",gate["freeze"])
    for key,ident in seal["source"].items():
        read(ALIASES.get(key,ROOT/key),ident)
    for key,ident in seal["runtime"].items():
        read(ROOT/".venv/d269-runtime"/key,ident)
    registry=read(FIX/"REGISTRY.json",seal["registry"])
    controls=read(FIX/"ORIGINALS.json",seal["originals"])
    prior=read(ALIASES["d290_registry"])
    expected={}
    for row in prior["rows"]:
        if not row["paths"]:
            continue
        adj=adjacency(row)
        if next(paths(adj,1),None) is not None:
            continue
        degree=[len(x) for x in adj]
        counts=[sum(degree[u]==1 for u in near) for near in adj]
        marked=[v for v,c in enumerate(counts) if c]
        if max(counts)<=2 and len(marked)>=2:
            expected[row["digest"]]=(row,marked)
    classes=Counter()
    for row in registry:
        old,marked=expected.pop(row["digest"])
        assert all(old[k]==row[k] for k in old) and row["hosts"]==marked and digest(row["graph"])==row["digest"]
        adj=adjacency(row)
        assert row["parents"]=={str(r):parents for r,parents in paths(adj,2)}
        core={v for v,x in enumerate(adj) if len(x)>1}
        stars=[u for u in core if len(adj[u]&core)>2 and adj[u]&core==core-{u}]
        if stars and all(len(adj[u]-core)==1 for u in core-{stars[0]}) and len(adj[stars[0]]-core)<2:
            proof="CORONA_STAR" if adj[stars[0]]-core else "SUBDIVIDED_STAR"
            assert row["proof"]==proof and row["hub"]==stars[0]
            classes[proof]+=1
        else:
            assert row["proof"] is None
    assert not expected and len(registry)==41 and classes=={"SUBDIVIDED_STAR":2,"CORONA_STAR":2}
    assert not list(EVIDENCE.glob("science-release-*"))
    for mode,ident in gate["archives"].items():
        folder=FIX/(mode+"-001")
        run=read(folder/"archive.json",ident)
        assert run["status"]=="PASS" and run["stats"]["active"]==0 and run["stats"]["lifetime"]==1
        assert run["freeze"]==gate["freeze"] and run["commit_caps"]==[512*1024**2]*2
        if mode=="fixed":
            rec=read(folder/"receipt.json",run["receipt"])
            assert rec["science_nodes"]==0 and rec["named_evaluations"]==18
            for name,binding in rec["bindings"].items():
                read(folder/name,binding)
        else:
            assert run["receipt"] is None and not (folder/"receipt.json").exists()
            assert (folder/"admission.json").exists()==(mode=="interrupted")
    base=FIX/"fixed-001"
    histories=read(base/"SYMBOLIC_OBSTRUCTION_HISTORIES.json")
    assert len(histories)==4
    for key,x in histories.items():
        assert controls[key]["digest"]==x["digest"]
        terminal_history(controls[key],x["history"])
    programs=read(base/"FIXED_PROGRAMS.json")
    check_program(controls["edge"],programs["double"])
    check_program(controls["singleton"],programs["empty_lane"])
    check_program(controls["nondeepest"]["row"]|{"hosts":[0]},programs["odd_renewal"])
    print(json.dumps(dict(status="PASS",registered=len(registry),symbolic=dict(classes),
          unvisited=len(registry)-sum(classes.values()),source_bindings=len(seal["source"]),
          runtime_bindings=len(seal["runtime"]),counts=dict(TOTAL),
          cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start),indent=2))


if __name__=="__main__":
    main()
