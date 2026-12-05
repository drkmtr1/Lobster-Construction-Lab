"""Freeze only D356 named original/reversal incidences and witnesses. No labels."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from lcl.model import build_graph,graph_digest,validate_graph

def edge_set(edges):
    return {tuple(sorted(e)) for e in edges}

def verify(g,spine):
    assert validate_graph(g)["valid"]
    nodes=set(g["vertices"])
    adj={v:set() for v in nodes}
    for u,v in g["edges"]:
        adj[u].add(v); adj[v].add(u)
    assert len(spine)==len(set(spine)) and set(spine)<=nodes
    assert all(v in adj[u] for u,v in zip(spine,spine[1:]))
    reached=set(spine)
    for _ in range(2):
        reached |= {w for v in reached for w in adj[v]}
    assert reached==nodes
    return sorted(v for v in nodes if len(adj[v])>1)

def main():
    assert len(sys.argv)==1
    fixed=json.loads((HERE/"ISSUED_ROSTER.json").read_bytes())
    rows=[]
    for i,profile in enumerate(fixed["profiles"],1):
        g,r=build_graph(profile),build_graph(profile[::-1])
        shift=len(profile)-1
        names={}
        for v in g["vertices"]:
            role,index,*tail=v.split(":")
            names[v]=":".join((role,str(shift-int(index)),*tail))
        rows.append((i,g,r,names,g["spine"],r["spine"]))
    raw=fixed["explicit"]
    names={str(x):str(8-x) for x in raw["vertices"]}
    g={"vertices":[str(x) for x in raw["vertices"]],
       "edges":[[str(u),str(v)] for u,v in raw["edges"]]}
    r={"vertices":[names[v] for v in g["vertices"]],
       "edges":[[names[u],names[v]] for u,v in g["edges"]]}
    rows.append((6,g,r,names,["0","2","1"],["8","6","7"]))
    data=[]
    assert len(rows)==6
    for i,g,r,names,p,q in rows:
        core,reverse_core=verify(g,p),verify(r,q)
        assert set(names)==set(g["vertices"]) and set(names.values())==set(r["vertices"])
        assert {names[v] for v in core}==set(reverse_core)
        assert edge_set((names[u],names[v]) for u,v in g["edges"])==edge_set(r["edges"])
        assert len(g["vertices"])==len(r["vertices"])==fixed["orders"][i-1]
        if i==6:
            assert edge_set(g["edges"])!=edge_set(r["edges"])
        data.append({"id":f"case-{i:02d}","original":g,"reversal":r,"reversal_map":names,
                     "original_sha256":graph_digest(g),"reversal_sha256":graph_digest(r),
                     "original_spine":p,"reversal_spine":q,"original_nonleaves":core,
                     "reversal_nonleaves":reverse_core,"order":len(g["vertices"]),
                     "discovery_status":"UNVISITED / NOT RELEASED"})
    with (HERE/"REGISTRATION.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump({"schema":1,"task":"D356","originals":data},f,indent=2)
        f.write("\n")
    print([(r["id"],r["order"],len(r["original_nonleaves"])) for r in data])

if __name__=="__main__":
    main()
