"""Governed D357 topology-only registration. No proposed core coordinates."""
from pathlib import Path
from math import perm
import sys
import json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from lcl.model import build_graph,graph_digest,validate_graph

def edges(graph):
    return {tuple(sorted(e)) for e in graph["edges"]}

def details(graph,spine):
    assert validate_graph(graph)["valid"]
    vertices=graph["vertices"]
    adj={v:set() for v in vertices}
    for u,v in graph["edges"]:
        adj[u].add(v);adj[v].add(u)
    assert len(spine)==len(set(spine)) and set(spine)<=set(adj)
    assert all(v in adj[u] for u,v in zip(spine,spine[1:]))
    near=set(spine)
    for _ in range(2): near |= {x for v in near for x in adj[v]}
    assert near==set(adj)
    core=sorted(v for v in adj if len(adj[v])>1)
    e=sorted((u,v) for u,v in edges(graph) if u in core and v in core)
    assert len(e)==len(core)-1
    inner={v for v in core if len(adj[v].intersection(core))>1}
    assert all(len(adj[v].intersection(inner))<=2 for v in inner)
    pools={v:sorted(adj[v]-set(core)) for v in core}
    assert sorted(x for p in pools.values() for x in p)==sorted(set(adj)-set(core))
    return core,e,pools

def main():
    assert len(sys.argv)==1
    s=json.loads((HERE/"ISSUED_ROSTER.json").read_bytes())
    data=[]
    for i in range(1,9):
        ix=f"{i:02d}"
        if i==6:
            g={"vertices":[str(v) for v in s["explicit"]["vertices"]],
               "edges":[[str(u),str(v)] for u,v in s["explicit"]["edges"]]}
            rmap={v:str(8-int(v)) for v in g["vertices"]}
            r={"vertices":[rmap[v] for v in g["vertices"]],
               "edges":[[rmap[u],rmap[v]] for u,v in g["edges"]]}
            p,q=["0","2","1"],["8","6","7"]
            assert edges(g)!=edges(r)
        else:
            profile=s["profiles"][ix]
            g,r=build_graph(profile),build_graph(profile[::-1])
            p,q=g["spine"],r["spine"]
            rmap={}
            for v in g["vertices"]:
                role,section,*rest=v.split(":")
                rmap[v]=":".join((role,str(len(profile)-1-int(section)),*rest))
        assert set(rmap)==set(g["vertices"]) and set(rmap.values())==set(r["vertices"])
        assert {tuple(sorted((rmap[u],rmap[v]))) for u,v in g["edges"]}==edges(r)
        core,core_edges,quota=details(g,p)
        other,other_edges,other_quota=details(r,q)
        assert {rmap[v] for v in core}==set(other)
        assert all(sorted(rmap[l] for l in quota[v])==other_quota[rmap[v]] for v in core)
        n,k,L=len(g["vertices"]),len(core),sum(map(len,quota.values()))
        assert [n,k,L]==s["counts"][i-1] and perm(n,k)==s["placements"][i-1]
        hosts=[v for v in core if quota[v]]
        data.append({"id":"case-"+ix,"original":g,"reversal":r,"reversal_map":rmap,
                     "original_spine":p,"reversal_spine":q,"original_sha256":graph_digest(g),
                     "reversal_sha256":graph_digest(r),"core":core,"core_edges":core_edges,
                     "hosts":hosts,"pools":[quota[v] for v in hosts],"quotas":[len(quota[v]) for v in hosts],
                     "order":n,"core_order":k,"pendants":L,"placements":perm(n,k),
                     "prefixes":sum(perm(n,j) for j in range(1,k+1))})
    with (HERE/"REGISTRATION.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump({"task":"D357","schema":1,"originals":data},f,indent=2)
        f.write("\n")
    print([(r["order"],r["core_order"],r["pendants"],r["placements"],r["prefixes"]) for r in data])

if __name__=="__main__":
    main()
