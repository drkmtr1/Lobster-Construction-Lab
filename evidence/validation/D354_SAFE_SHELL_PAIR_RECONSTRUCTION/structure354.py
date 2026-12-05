"""Freeze only D354 named structures and exact inverse logs, never labels."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from lcl.model import build_graph, graph_digest, validate_graph

def unordered(edges):
    return {tuple(sorted(e)) for e in edges}

def shells(graph):
    edges=sorted(unordered(graph["edges"]))
    degree=Counter(v for e in edges for v in e)
    counts=[sum(comb(x,3) for x in degree.values()),
            sum((degree[u]-1)*(degree[v]-1) for u,v in edges)]
    result=[]
    for group in combinations(edges,3):
        vertex_set={v for pair in group for v in pair}
        if len(vertex_set)!=4:
            continue
        inner=set(group)
        root="contracted:H"
        qverts=[root]+[v for v in graph["vertices"] if v not in vertex_set]
        inverse=[]
        for e in edges:
            if e in inner:
                continue
            qedge=tuple(sorted(root if v in vertex_set else v for v in e))
            assert qedge[0]!=qedge[1]
            inverse.append({"original":list(e),"quotient":list(qedge),
                            "host":next((v for v in e if v in vertex_set),None)})
        q={"vertices":qverts,"edges":[r["quotient"] for r in inverse]}
        assert validate_graph(q)["valid"] and len(qverts)<=11
        result.append({"id":len(result)+1,"root":root,"edges":[list(e) for e in group],
                       "names":sorted(vertex_set),"quotient":q,"inverse":inverse})
    assert len(result)==sum(counts)<=32
    return result,counts

def main():
    assert not sys.argv[1:], "unexpected registered operation"
    issue=json.loads((HERE/"ISSUED_PROFILES.json").read_bytes())
    profiles=issue["profiles"]
    assert len(profiles)==6
    rows=[]
    for number,(prof,n,count) in enumerate(zip(profiles,issue["expected_order"],issue["expected_H"],strict=True),1):
        g,r=build_graph(prof),build_graph(prof[::-1])
        assert validate_graph(g)["valid"] and validate_graph(r)["valid"]
        assert len(g["vertices"])==n<=14 and len(r["vertices"])==n
        names={}
        for v in g["vertices"]:
            role,section,*tail=v.split(":")
            names[v]=":".join((role,str(len(prof)-1-int(section)),*tail))
        assert set(names.values())==set(r["vertices"])
        assert unordered((names[u],names[v]) for u,v in g["edges"])==unordered(r["edges"])
        groups,counts=shells(g)
        assert len(groups)==count
        reversed_edges={frozenset(unordered(row["edges"])) for row in shells(r)[0]}
        assert reversed_edges=={frozenset(unordered((names[u],names[v]) for u,v in row["edges"]))
                                for row in groups}
        rows.append({"id":f"case-{number:02d}","original":g,"reversal":r,"reversal_map":names,
                     "order":n,"H_counts":counts,"attempted_edge_triples":comb(n-1,3),
                     "graph_sha256":graph_digest(g),"reversal_sha256":graph_digest(r),"shells":groups})
    with (HERE/"REGISTRATION.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump({"schema":1,"originals":rows},f,indent=2)
        f.write("\n")
    print([(r["order"],len(r["shells"])) for r in rows],flush=True)

if __name__=="__main__":
    main()
