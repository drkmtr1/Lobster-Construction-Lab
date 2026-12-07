"""Read only registered retained graph topology and freeze D404 physical logs."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT, digest, graph_id, named, require, wire
from d404_core import adjacency, data, freeze_chain, graph

E = ROOT/"evidence"/"validation"
D401 = E/"D401_A7_EXPLORATORY_RECONNAISSANCE"/"FROZEN_ROSTER.json"
D403 = E/"D403_RETAINED_SIGNED_RESCUE"/"FROZEN_PUBLIC.json"
CPS_ROOT = ROOT/"runs"/"retained-evidence"/"a7-cps"/"7b3121493f04dd2fe048c567c207d61aa65d48f046af0cde2d2cab24ffd44fda"
INDEX_SHA = "423d93ac3581b20f86a21eb6fc097df1c3b8da91bf9cf2a95a322ad63123684c"
CONTROLS = ("A-D401-B04-0-0","A-D401-B11-0-0","A-D401-B04-1-0","B-D399-00013-129940")


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def shape(g):
    a=adjacency(g)
    def rooted(u,p):
        return "("+"".join(sorted(rooted(v,u) for v in a[u] if v!=p))+")"
    return min(rooted(v,None) for v in a)


def candidate(corpus,key,g,expected,family):
    if len(g["vertices"])>64:
        return None
    require(graph_id(g)==expected, "Retained graph identity mismatch")
    m=data(g)[5]
    if m["mu"]<2:
        return None
    return dict(corpus=corpus,key=key,original=g,original_id=expected,family=family,
                shape=shape(g),facts=m)


def originals():
    rows=[]
    d=json.loads(D401.read_bytes())
    for j in d["jobs"]:
        if j["branch"]!="A":
            continue
        g=graph(j["graph"]["names"],j["graph"]["edges"])
        c=candidate("D401",j["id"],g,j["ids"]["named"],j["family"])
        if c:
            rows.append(c)
    index=CPS_ROOT/"index.sqlite"
    cinfo={"status":"BLOCKED","index_rows":0}
    if not index.is_file():
        return rows,cinfo|{"reason":"Accepted SQLite missing"}
    actual=sha(index)
    if actual!=INDEX_SHA:
        return rows,cinfo|{"reason":"Accepted SQLite hash mismatch","measured_sha256":actual}
    # The query has no reference to any labeling, occurrence, witness or chronology table.
    db=sqlite3.connect(index.as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        db.execute("PRAGMA query_only=ON")
        records=list(db.execute(
            "SELECT c.id,c.family,c.graph_id,g.named_graph FROM cases c JOIN graphs g ON c.graph_id=g.id "
            "WHERE g.vertices<=64 ORDER BY c.id LIMIT 10000"))
    finally:
        db.close()
    require(len(records)<10000,"Graph-only index row ceiling reached")
    for case,family,identity,g in records:
        c=candidate("CPS",f"{case:03d}",named(json.loads(g)),identity,family)
        if c:
            rows.append(c)
    return rows,dict(status="BOUND",index_rows=len(records),index_sha256=actual)


def select(rows):
    frozen=[]
    for stripe in range(3):
        group=[r for r in rows if min(r["facts"]["sigma"],2)==stripe]
        used_shapes=set()
        used_odds=set()
        for i in range(4):
            options=[r for r in group if r["shape"] not in used_shapes]
            if not options:
                break
            row=min(options,key=lambda r:(r["facts"]["caterpillar"],r["facts"]["odd"] in used_odds,
                    -r["facts"]["degree_variety"],-r["facts"]["quota_variety"],r["corpus"],r["key"],r["original_id"]))
            used_shapes.add(row["shape"])
            used_odds.add(row["facts"]["odd"])
            name=f"S{stripe}-{i}"
            g=row["original"]
            entries=[]
            for direction in (0,1):
                chain=freeze_chain(g,direction)
                entries.append(dict(id=f"{name}-{direction}",**chain))
            frozen.append(row|dict(id=name,stratum=stripe,chains=entries))
    require(len({r["shape"] for r in frozen})==len(frozen),"Duplicate shape across strata")
    return frozen


def controls():
    records=json.loads(D403.read_bytes())["contexts"]
    leaf=[]
    bound=[]
    for row in records:
        if row["arm"] not in ("A","B"):
            continue
        q,t=row["source"],row["target"]
        a=adjacency(q)
        h,y=row["host"],row["added"]
        if len(a[h])!=1:
            continue
        old_neighbor=next(iter(a[h]))
        delta=data(t)[5]["mu"]-data(q)[5]["mu"]
        leaf.append(dict(id=row["id"],delta=delta))
        if row["id"] not in CONTROLS:
            continue
        require(graph_id(q)==row["source_id"] and graph_id(t)==row["target_id"],"Control id mismatch")
        renamed=graph((y if v==h else v for v in q["vertices"]),
                      ([y if v==h else v for v in e] for e in q["edges"]))
        expected=graph(set(t["vertices"])-{h},[e for e in t["edges"] if h not in e]+[[old_neighbor,y]])
        require(renamed==expected and delta==-1,"Control suppression topology differs")
        f={y if v==h else v:rank for v,rank in row["labels"].items()}
        bound.append(dict(id=row["id"],original=t,original_id=row["target_id"],source=renamed,
                          source_labels=f,old_source_id=row["source_id"],
                          log=dict(kind="comparison",removed=h,neighbors=[old_neighbor,y],merge=[]),
                          old_facts=data(q)[5],facts=data(t)[5],
                          historical_pure={k:row["pure"][k] for k in ("status","positives","cut") if k in row["pure"]}))
    require(len(leaf)==29 and all(row["delta"]==-1 for row in leaf) and len(bound)==4,
            "Registered leaf-host control count differs")
    return sorted(bound,key=lambda r:CONTROLS.index(r["id"])),leaf


def main():
    out=Path(sys.argv[1]).resolve()
    rows,cinfo=originals()
    frozen=select(rows)
    c,leaf=controls()
    nstep=sum(len(chain["steps"]) for r in frozen for chain in r["chains"])
    chains=sum(len(r["chains"]) for r in frozen)
    require(len(frozen)<=12 and chains<=24 and nstep<=1512,"Frozen scope ceiling")
    limits=Counter()
    for r in frozen:
        for ch in r["chains"]:
            for step in ch["steps"]:
                kind=step["log"]["kind"]
                q=data(step["target"])[2]
                n=len(step["target"]["vertices"])
                options=(int(kind in ("terminal","pendant"))+int(kind in ("terminal","internal"))+
                         sum(6 if len(q[h])+len(q[step["log"]["removed"]]) else 2 for h in step["log"]["merge"]))
                limits["candidates"]+=n*options
                limits["edge_differences"]+=n*options*(n-1)
    limits["candidates"]+=sum(len(k["original"]["vertices"]) for k in c)
    limits["edge_differences"]+=sum(len(k["original"]["vertices"])*len(k["original"]["edges"]) for k in c)
    # Base/selected checker calls each do a further full named edge pass.
    limits["certificate_checks"]=chains+nstep+2*len(c)
    limits["edge_differences"]+=63*limits["certificate_checks"]
    result=dict(originals=frozen,controls=c,leaf_host_scope=leaf,index=cinfo,
                preparation=dict(eligible=len(rows),by_stratum=dict(Counter(min(r["facts"]["sigma"],2) for r in rows))),
                bounds=dict(limits,chains=chains,steps=nstep),
                sources=dict(D401=sha(D401),D403=sha(D403)))
    with (out/"FROZEN.json").open("xb") as f:
        f.write(wire(result))
    print(json.dumps(dict(bounds=result["bounds"],originals=[(r["id"],r["corpus"],r["key"],r["facts"]) for r in frozen],
                          index=cinfo),indent=2))


if __name__=="__main__":
    main()

