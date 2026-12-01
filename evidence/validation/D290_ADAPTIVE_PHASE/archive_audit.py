"""Independently rebuild the exact graph spectra and literal log evidence."""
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
ALIASES={
    "registration":EVIDENCE/"REGISTRATION.md",
    "acceptance":EVIDENCE/"D289_ACCEPTANCE.md",
    "previous_originals":V/"D289_RECURSIVE_PAIRING/fixed-release-002/ORIGINALS.json",
    "previous_certificates":V/"D289_RECURSIVE_PAIRING/fixed-release-002/fixed-001/NAMED_CERTIFICATES.json",
    "previous_controls":V/"D289_RECURSIVE_PAIRING/fixed-release-002/fixed-001/DEFECT_CONTROLS.json",
    "failed_fixed":V/"D289_RECURSIVE_PAIRING/fixed-release-001/failed-sources/fixed.py",
    "d287_unclosed":V/"D287_WHOLE_SPINE/fixed-failure-001/failed-sources/fixed.py",
    "d287_guard":V/"D287_WHOLE_SPINE/audit-repair-002/archive_audit.py",
}
TOTAL=Counter()


def read(path, seal=None):
    raw=path.read_bytes()
    TOTAL["reads"]+=1
    TOTAL["bytes"]+=len(raw)
    if isinstance(seal,dict):
        assert len(raw)==seal["bytes"] and sha256(raw).hexdigest()==seal["sha256"],str(path)
    elif seal is not None:
        assert sha256(raw).hexdigest()==seal,str(path)
    return json.loads(raw) if path.suffix==".json" else raw


def neighbors(edges,n):
    adj=[set() for _ in range(n)]
    for a,b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def traverse(adj,root,blocked=None):
    parents={root:None}
    depth={root:0}
    queue=[root]
    for u in queue:
        for v in sorted(adj[u]):
            if v not in parents and v!=blocked:
                parents[v]=u
                depth[v]=depth[u]+1
                queue.append(v)
    return parents,depth,queue


def all_roots(adj, limit):
    out={}
    for r in range(len(adj)):
        parent,_,vertices=traverse(adj,r)
        for t in vertices:
            path=[t]
            while path[-1]!=r:
                path.append(parent[path[-1]])
            seen=set(path)
            for _ in range(limit):
                seen |= {v for u in seen for v in adj[u]}
            if len(seen)==len(adj):
                out[r]=path[::-1]
                break
    return out


def log_check(adj,root,values,log):
    parent,depth,queue=traverse(adj,root)
    active=set(queue)
    assert not values[root]%2
    for mode,*parts in log:
        if mode=="base":
            assert len(parts)==2 and parts[0]==root and set(parts)==active and values[parts[1]]%2
            assert parent[parts[1]]==root
            active.clear()
        else:
            host,u,v=parts
            assert len({host,u,v})==3 and {host,u,v}<=active and parent[u]==host
            assert depth[v]==max(depth[x] for x in active) and (values[u]^values[v])%2
            if mode=="siblings":
                assert parent[v]==host and adj[u]&active==adj[v]&active=={host}
            else:
                assert mode=="path" and parent[v]==u and adj[u]&active=={v,host} and adj[v]&active=={u}
                assert values[host]%2==values[u]%2
            active.difference_update((u,v))
        TOTAL["log_rows"]+=1
    assert active==({root} if len(values)%2 else set())


def audit_case(row,cert):
    n=row["n"]
    edges=row["edges"]
    g=row["graph"]
    vertices=g["vertices"]
    assert g["edges"]==[[vertices[a],vertices[b]] for a,b in edges]
    data={k:g[k] for k in ("spine","profile","roles") if k in g}
    data.update(vertices=sorted(vertices),edges=sorted(sorted(e) for e in g["edges"]))
    digest=sha256(json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    values=cert["labels"]
    assert all(type(x) is int for x in values) and sorted(values)==list(range(n))
    weights=[abs(values[a]-values[b]) for a,b in edges]
    assert weights==cert["weights"] and sorted(weights)==list(range(1,n))
    assert digest==row["digest"]==cert["digest"]
    if cert["root"] is not None:
        adj=neighbors(edges,n)
        assert cert["root"] in all_roots(adj,2)
        log_check(adj,cert["root"],values,cert["log"])
    else:
        assert cert["method"]=="ORDINARY" and cert["log"] is None
    TOTAL["spectra"]+=1
    TOTAL["differences"]+=len(weights)


def plain(edges,n, digest):
    names=[f"v:{i}" for i in range(n)]
    return dict(edges=edges,n=n,digest=digest,
                graph=dict(vertices=names,edges=[[names[a],names[b]] for a,b in edges]))


def audit_all():
    start,cpu=perf_counter(),process_time()
    qualified=read(FIX/"QUALIFIED.json")
    f=read(FIX/"FREEZE.json",qualified["freeze"])
    for key,seal in f["source"].items():
        read(ALIASES.get(key,ROOT/key),seal)
    for key,seal in f["runtime"].items():
        read(ROOT/".venv/d269-runtime"/key,seal)
    orig=read(FIX/"ORIGINALS.json",f["originals"])
    expected=read(FIX/"REGISTRY.json",qualified["registry"])
    scientific_receipt=None
    for root,mode,seal in [(FIX,m,s) for m,s in qualified["archives"].items()]+[(SCI,"science",None)]:
        folder=root/(mode+"-001")
        native=read(folder/"archive.json",seal)
        assert native["status"]=="PASS" and native["mode"]==mode and native["stats"]["lifetime"]==1
        assert native["stats"]["active"]==0 and native["commit_caps"]==[512*1024**2]*2
        conf=read(root/"FREEZE.json",native["freeze"])
        assert all(conf[k]==f[k] for k in ("source","runtime","settings","maximum_commit"))
        if native["receipt"] is None:
            assert mode in ("stale","interrupted") and not (folder/"receipt.json").exists()
            assert (folder/"admission.json").exists()==(mode=="interrupted")
            continue
        receipt=read(folder/"receipt.json",native["receipt"])
        assert receipt["status"]=="PASS" and receipt["freeze"]==native["freeze"]
        for name,digest in receipt["bindings"].items():
            read(folder/name,digest)
        if mode=="science":
            scientific_receipt=receipt
            assert read(FIX/"QUALIFIED.json",conf["qualification"])==qualified
            assert read(root/"ORIGINALS.json",conf["originals"])==expected
    fixed=read(FIX/"fixed-001/FIXED_CERTIFICATES.json")
    for entry in orig:
        key,row=entry["id"],entry["row"]
        audit_case(row,fixed[key])
        if key+"-renamed" in fixed:
            cert=fixed[key+"-renamed"]
            n=row["n"]
            graph=plain([[n-1-a,n-1-b] for a,b in row["edges"]],n,cert["digest"])
            assert cert["labels"]==fixed[key]["labels"][::-1]
            assert cert["root"]==n-1-fixed[key]["root"]
            audit_case(graph,cert)
    for key in ("primary","independent","supplied"):
        audit_case(plain([[0,1],[1,2],[2,3]],4,fixed[key]["digest"]),fixed[key])
    fixed_totals=dict(TOTAL)
    folder=SCI/"science-001"
    raw=read(folder/"RAW_DISPOSITIONS.json")
    certs=read(folder/"CERTIFICATES.json")
    assert raw["terminal"]=="COMPLETE" and raw["starts"]==scientific_receipt["report"]["starts"]
    outcomes=Counter()
    unrestricted=Counter()
    lobsters=Counter()
    roots=Counter()
    excess=Counter()
    science_starts=0
    for row in expected["rows"]:
        n,edges,key=row["n"],row["edges"],row["digest"]
        unrestricted[n]+=1
        adj=neighbors(edges,n)
        actual=all_roots(adj,2)
        assert {path[0] for path in row["paths"]}==actual.keys()
        for path in row["paths"]:
            seen=set(path)
            assert len(seen)==len(path) and all(b in adj[a] for a,b in zip(path,path[1:]))
            for _ in range(2):
                seen |= {v for u in seen for v in adj[u]}
            assert len(seen)==n
        # Independent two-round leaf test of the lobster classification.
        live=set(range(n))
        for _ in range(2):
            live={u for u in live if len(adj[u]&live)>1}
        assert bool(actual)==all(len(adj[u]&live)<=2 for u in live)
        if not actual:
            assert raw["rows"][key]["status"]=="NONLOBSTER" and key not in certs
            continue
        lobsters[n]+=1
        cert=certs[key]
        assert raw["rows"][key]["status"]=="SUPPORTED" and raw["rows"][key]["method"]==cert["method"]
        assert read(folder/("candidate-"+key+".json"))==[cert["root"],cert["labels"],cert["method"]]
        outcomes[cert["method"]]+=1
        science_starts+=raw["rows"][key]["starts"]
        roots[cert["labels"][cert["root"]]]+=1
        audit_case(row,cert)
        if n%2==0:
            fcount=sum(len(traverse(adj,a,blocked=b)[2])%2 for a,b in edges)
            excess[fcount-n//2]+=1
    assert len(certs)==sum(lobsters.values())==186 and len(raw["rows"])==len(expected["rows"])==187
    assert science_starts==raw["starts"]==26
    assert tuple(unrestricted.values())==(11,23,47,106) and tuple(lobsters.values())==(11,23,47,105)
    print(json.dumps(dict(status="PASS",methods=dict(outcomes),starts=science_starts,
          unrestricted=dict(unrestricted),lobsters=dict(lobsters),root_labels=dict(sorted(roots.items())),
          even_excess=dict(sorted(excess.items())),fixed_spectra=fixed_totals["spectra"],
          fixed_differences=fixed_totals["differences"],science_spectra=TOTAL["spectra"]-fixed_totals["spectra"],
          science_differences=TOTAL["differences"]-fixed_totals["differences"],
          science_log_rows=TOTAL["log_rows"]-fixed_totals["log_rows"],
          total_read_operations=TOTAL["reads"],input_bytes=TOTAL["bytes"],
          source_bindings=len(f["source"]),runtime_bindings=len(f["runtime"]),
          cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start),indent=2))


if __name__=="__main__":
    audit_all()
