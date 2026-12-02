"""Read-only independent reconstruction from archived stages and frozen actual graphs."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter,process_time

EVIDENCE=Path(__file__).resolve().parent
ROOT=EVIDENCE.parents[2]
FIX=EVIDENCE/"fixed-release-001"
SCI=EVIDENCE/"science-release-001"
V=ROOT/"evidence/validation"
D289=V/"D289_RECURSIVE_PAIRING"
D290=V/"D290_ADAPTIVE_PHASE"
ALIASES={
    "registration":EVIDENCE/"REGISTRATION.md",
    "acceptance":EVIDENCE/"D290_ACCEPTANCE.md",
    "previous_originals":D289/"fixed-release-002/ORIGINALS.json",
    "previous_certificates":D289/"fixed-release-002/fixed-001/NAMED_CERTIFICATES.json",
    "previous_controls":D289/"fixed-release-002/fixed-001/DEFECT_CONTROLS.json",
    "failed_fixed":D289/"fixed-release-001/failed-sources/fixed.py",
    "d290_registry":D290/"fixed-release-001/REGISTRY.json",
    "d290_certificates":D290/"science-release-001/science-001/CERTIFICATES.json",
    "d290_controls":D290/"fixed-release-001/fixed-001/REGRESSIONS.json",
    "d287_unclosed":V/"D287_WHOLE_SPINE/fixed-failure-001/failed-sources/fixed.py",
    "d287_guard":V/"D287_WHOLE_SPINE/audit-repair-002/archive_audit.py",
}
COUNTS=Counter()


def read(path,seal=None):
    raw=path.read_bytes()
    COUNTS["files"]+=1
    COUNTS["bytes"]+=len(raw)
    if isinstance(seal,dict):
        assert len(raw)==seal["bytes"] and sha256(raw).hexdigest()==seal["sha256"],str(path)
    elif seal is not None:
        assert sha256(raw).hexdigest()==seal,str(path)
    return json.loads(raw) if path.suffix==".json" else raw


def adjacency(row):
    adj=[set() for _ in range(row["n"])]
    for a,b in row["edges"]:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def tree_order(adj,root,live=None):
    alive=set(range(len(adj))) if live is None else live
    parent={root:-1}
    depth={root:0}
    walk=[root]
    for u in walk:
        for v in sorted((adj[u]&alive)-parent.keys()):
            parent[v]=u
            depth[v]=depth[u]+1
            walk.append(v)
    assert len(walk)==len(alive)
    return parent,depth,walk


def eligible(adj,limit):
    result=set()
    for root in range(len(adj)):
        parent,_,walk=tree_order(adj,root)
        for last in walk:
            v=last
            seen={v}
            while v!=root:
                v=parent[v]
                seen.add(v)
            for _ in range(limit):
                seen|={v for u in seen for v in adj[u]}
            if len(seen)==len(adj):
                result.add(root)
                break
    return result


def real_digest(row):
    graph=row["graph"]
    ids=graph["vertices"]
    assert graph["edges"]==[[ids[a],ids[b]] for a,b in row["edges"]]
    body=dict(vertices=sorted(ids),edges=sorted(sorted(e) for e in graph["edges"]))
    return sha256(json.dumps(body,separators=(",",":"),sort_keys=True).encode()).hexdigest()


def half_lists(labels,live):
    return [
        [v for v in sorted(live,key=lambda v:labels[v]) if labels[v]%2==0],
        [v for v in sorted(live,key=lambda v:-labels[v]) if labels[v]%2==1],
    ]


def history(row,rec):
    assert real_digest(row)==row["digest"]
    n,edges,root=row["n"],row["edges"],rec["root"]
    adj=adjacency(row)
    assert root in eligible(adj,2)
    old=None
    for step in rec["history"]:
        lab=step["labels"]
        assert len(lab)==n and all(type(x) is int and x>=-1 for x in lab)
        live={v for v in range(n) if lab[v]>=0}
        assert root in live and lab[root]%2==0 and sorted(lab[u] for u in live)==list(range(len(live)))
        active={(a,b):abs(lab[a]-lab[b]) for a,b in edges if a in live and b in live}
        assert sorted(active.values())==list(range(1,len(live)))
        p,depth,_=tree_order(adj,root,live)
        if old is None:
            assert len(live)==(1 if n%2 else 2) and lab[root]==0
            if len(live)==2:
                other,=live-{root}
                assert adj[root]&live=={other} and lab[other]==1
        else:
            old_lab,old_live,old_weights=old
            op,h,a,b=step["operation"]
            assert old_live<live and live-old_live=={a,b} and h in old_live and p[a]==h
            assert lab[a]%2!=lab[b]%2
            if op=="siblings":
                assert p[b]==h and adj[a]&live==adj[b]&live=={h}
            else:
                assert op=="path" and p[b]==a and adj[a]&live=={h,b} and adj[b]&live=={a}
                assert lab[a]%2==lab[h]%2
            COUNTS[op]+=1
            if max(depth[a],depth[b])<max(depth.values()):
                COUNTS["shallow_removal"]+=1
            before=half_lists(old_lab,old_live)
            after=half_lists(lab,live)
            gaps=tuple(run.index(next(v for v in run if v in {a,b})) for run in after)
            menu=step["menu"]
            assert list(gaps)==menu[:2] and all(type(x) is bool for x in menu[2:])
            for lane in (0,1):
                assert [u for u in after[lane] if u in old_live]==(
                    before[lane][::-1] if menu[lane+2] else before[lane])
            evens=sorted((w,active[e]) for e,w in old_weights.items() if w%2==0)
            flags=[(nw-w)//2 for w,nw in evens]
            assert flags==sorted(flags) and all(flag in (0,1) for flag in flags)
            if not any(menu[2:]):
                odds={ (w-1)//2:(active[e]-1)//2 for e,w in old_weights.items() if w%2 }
                stop,=set(range(len(odds)+1))-set(odds.values())
                for q,v in odds.items():
                    assert (v==q+1 if q>=stop else v==q or (abs(v-q)==1 and odds[v]==q))
                COUNTS["unreflected_steps"]+=1
            COUNTS["steps"]+=1
        old=lab,live,active
        COUNTS["stages"]+=1
        COUNTS["differences"]+=len(active)
    assert old is not None and len(old[1])==n
    COUNTS["histories"]+=1


def verify():
    start,cpu=perf_counter(),process_time()
    qual=read(FIX/"QUALIFIED.json")
    conf=read(FIX/"FREEZE.json",qual["freeze"])
    for src,seal in conf["source"].items():
        read(ALIASES.get(src,ROOT/src),seal)
    for path,seal in conf["runtime"].items():
        read(ROOT/".venv/d269-runtime"/path,seal)
    orig=read(FIX/"ORIGINALS.json",conf["originals"])
    reg=read(FIX/"REGISTRY.json",qual["registry"])
    for base,mode,seal in [(FIX,m,s) for m,s in qual["archives"].items()]+[(SCI,"science",None)]:
        folder=base/(mode+"-001")
        run=read(folder/"archive.json",seal)
        assert run["status"]=="PASS" and run["mode"]==mode and run["stats"]["lifetime"]==1 and not run["stats"]["active"]
        assert run["commit_caps"]==[512*1024**2]*2
        freeze=read(base/"FREEZE.json",run["freeze"])
        assert all(freeze[k]==conf[k] for k in ("source","runtime","settings","maximum_commit"))
        if mode=="science":
            assert read(FIX/"QUALIFIED.json",freeze["qualification"])==qual
            assert read(base/"ORIGINALS.json",freeze["originals"])==reg
        if run["receipt"] is None:
            assert mode in {"stale","interrupted"} and not (folder/"receipt.json").exists()
            assert (folder/"admission.json").exists()==(mode=="interrupted")
            continue
        receipt=read(folder/"receipt.json",run["receipt"])
        assert receipt["status"]=="PASS" and receipt["freeze"]==run["freeze"]
        for name,ident in receipt["bindings"].items():
            read(folder/name,ident)

    fixtures=read(FIX/"fixed-001/FIXED_HISTORIES.json")
    for key,rec in fixtures.items():
        if key in orig:
            fixture=orig[key]["row"]
        elif key=="hub":
            fixture=orig["nondeepest"]["row"]
        else:
            fixture=orig[key.split("-",1)[1]]["row"]
        history(fixture,rec)
    fixed=COUNTS.copy()
    assert fixed["histories"]==14 and fixed["stages"]==34
    prior=read(ALIASES["d290_registry"])
    old_rows={row["digest"]:row for row in prior["rows"] if row["paths"]}
    classifications={}
    for key,row in old_rows.items():
        assert key==real_digest(row)
        adj=adjacency(row)
        if eligible(adj,1):
            category="CATERPILLAR"
        else:
            category="RESIDUAL"
            for path in row["paths"]:
                parent,_,walk=tree_order(adj,path[0])
                size={}
                clear=True
                for u in walk[::-1]:
                    child=[size[v] for v in adj[u] if parent[v]==u]
                    size[u]=1+sum(child)
                    if sum(x%2 for x in child)>1:
                        clear=False
                if clear:
                    category="GENUINE_ONLY"
                    break
        classifications[key]=category
    assert classifications=={r["digest"]:r["status"] for r in reg["crosswalk"]["rows"]}
    assert Counter(classifications.values())=={"CATERPILLAR":138,"GENUINE_ONLY":21,"RESIDUAL":27}
    dispositions=read(SCI/"science-001/RAW_DISPOSITIONS.json")
    methods=Counter()
    excess=Counter()
    for row in reg["rows"]:
        key=row["digest"]
        assert classifications[key]=="RESIDUAL"
        assert all(row[k]==old_rows[key][k] for k in old_rows[key])
        adj=adjacency(row)
        assert eligible(adj,2)=={p[0] for p in row["paths"]}=={int(r) for r in row["parents"]}
        for root,parents in row["parents"].items():
            check,_,_=tree_order(adj,int(root))
            assert parents==[check[u] for u in range(row["n"])]
        rec=read(SCI/"science-001"/("history-"+key+".json"))
        status=dispositions["rows"][key]
        assert status["status"]=="SUPPORTED" and status["method"]==rec["method"]
        views=COUNTS["stages"]
        siblings=COUNTS["siblings"]
        history(row,rec)
        assert COUNTS["stages"]-views==status["views"]
        root=rec["root"]
        parent,_,walk=tree_order(adj,root)
        sizes={}
        for u in walk[::-1]:
            sizes[u]=1+sum(sizes[v] for v in adj[u] if parent[v]==u)
        h=sum(sizes[u]%2 for u in sizes if u!=root)-row["n"]//2
        assert h==COUNTS["siblings"]-siblings
        excess[h]+=1
        methods[rec["method"]]+=1
    assert dispositions["terminal"]=="COMPLETE" and dispositions["starts"]==26
    assert methods=={"PRIMARY":26,"UNIT_ARM_HUB":1} and COUNTS["histories"]-fixed["histories"]==27
    print(json.dumps(dict(status="PASS",source_bindings=len(conf["source"]),runtime_bindings=len(conf["runtime"]),
          fixed={k:fixed[k] for k in ("histories","stages","differences","steps")},
          science={k:COUNTS[k]-fixed[k] for k in ("histories","stages","differences","steps",
                                                "siblings","path","shallow_removal","unreflected_steps")},
          methods=methods,excess=excess,classified=dict(Counter(classifications.values())),
          reads=COUNTS["files"],input_bytes=COUNTS["bytes"],cpu_seconds=process_time()-cpu,
          wall_seconds=perf_counter()-start),indent=2))


if __name__=="__main__":
    verify()
