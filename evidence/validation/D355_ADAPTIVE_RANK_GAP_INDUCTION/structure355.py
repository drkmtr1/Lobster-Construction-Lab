"""Structural-only registration of the exact D355 original and deletion operands."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from lcl.model import build_graph, graph_digest, validate_graph

def canonical(edges):
    return {tuple(sorted(e)) for e in edges}

def retained(g, removed):
    s=set(removed)
    return {"vertices":sorted(set(g["vertices"])-s),
            "edges":[list(e) for e in sorted(e for e in canonical(g["edges"]) if s.isdisjoint(e))]}

def logs(g):
    edges=canonical(g["edges"])
    n=Counter(v for e in edges for v in e)
    leaves=sorted(v for v in g["vertices"] if n[v]==1)
    adjacent=sorted(tuple(sorted((u,v))) for e in edges for u,v in (e,e[::-1])
                    if n[u]==1 and n[v]==2)
    menu=[("leaf",(v,)) for v in leaves]
    menu += [("two_leaves",z) for z in combinations(leaves,2)]
    menu += [("terminal_chain",z) for z in adjacent]
    independent=set()
    for k in (1,2):
        for removed in combinations(sorted(g["vertices"]),k):
            q=retained(g,removed)
            # A forest is connected exactly when its edge count is one less than order.
            if len(q["edges"])==len(q["vertices"])-1:
                independent.add(removed)
    assert len(menu)==len(independent) and {z for _,z in menu}==independent
    rows=[]
    for i,(kind,z) in enumerate(menu,1):
        q=retained(g,z)
        assert validate_graph(q)["valid"] and len(q["vertices"])<=9
        rows.append({"id":i,"kind":kind,"removed":list(z),"retained":q,
                     "retained_sha256":graph_digest(q),
                     "removed_edges":[list(e) for e in sorted(edges) if not set(z).isdisjoint(e)]})
    return (len(leaves),len(adjacent)), rows

def main():
    assert len(sys.argv)==1
    issue=json.loads((HERE/"ISSUED_PROFILES.json").read_bytes())
    rows=[]
    for i,p in enumerate(issue["profiles"],1):
        g,r=build_graph(p),build_graph(p[::-1])
        assert validate_graph(g)["valid"] and validate_graph(r)["valid"]
        names={}
        for v in g["vertices"]:
            role,section,*trail=v.split(":")
            names[v]=":".join((role,str(len(p)-1-int(section)),*trail))
        assert set(names.values())==set(r["vertices"])
        assert canonical((names[u],names[v]) for u,v in g["edges"])==canonical(r["edges"])
        degree, menu=logs(g)
        reverse_degree, rev=logs(r)
        assert degree==reverse_degree==tuple(issue["leaf_degree_two_pairs"][i-1])
        assert len(g["vertices"])==len(r["vertices"])==issue["orders"][i-1]<=10
        assert len(menu)==len(rev)==issue["log_counts"][i-1]<=18
        by_names={tuple(log["removed"]):log for log in rev}
        for log in menu:
            key=tuple(sorted(names[v] for v in log["removed"]))
            other=by_names[key]
            assert log["kind"]==other["kind"]
            assert canonical((names[u],names[v]) for u,v in log["removed_edges"])==canonical(other["removed_edges"])
            log["reversal_log_id"]=other["id"]
        rows.append({"id":f"case-{i:02d}","order":len(g["vertices"]),"leaf_degree_two":list(degree),
                     "original":g,"reversal":r,"reversal_map":names,"graph_sha256":graph_digest(g),
                     "reversal_sha256":graph_digest(r),"logs":menu,"reversal_logs":rev})
    assert len(rows)==6 and sum(len(r["logs"]) for r in rows)==77
    with (HERE/"REGISTRATION.json").open("x",encoding="utf-8",newline="\n") as file:
        json.dump({"schema":1,"originals":rows},file,indent=2)
        file.write("\n")
    print([(r["order"],r["leaf_degree_two"],len(r["logs"])) for r in rows],flush=True)

if __name__=="__main__":
    main()
