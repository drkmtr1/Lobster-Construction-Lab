"""D353 structural roster. Generates no labels and imports no search code."""
from itertools import combinations
from math import comb
from pathlib import Path
from collections import Counter
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from lcl.model import build_graph, graph_digest, validate_graph

PROFILES = [
    [[],[],[],[],[],[],[],[],[],[],[]],
    [[0,0,0,0,0,0]],
    [[1,1,1]],
    [[1,2],[],[2]],
    [[2],[],[1,0],[],[2]],
    [[1],[1],[1],[1]],
    [[0,0],[2,1],[],[1]],
    [[1],[],[],[],[],[],[],[2]],
]
ORDERS = (11,7,7,11,14,12,13,13)
COUNTS = (8,20,7,14,21,16,26,11)

def structures(graph):
    edges = sorted(tuple(sorted(e)) for e in graph["edges"])
    degree = Counter(v for e in edges for v in e)
    stars = sum(comb(x, 3) for x in degree.values())
    paths = sum((degree[u]-1)*(degree[v]-1) for u,v in edges)
    rows = []
    for group in combinations(edges, 3):
        names = sorted(set(v for e in group for v in e))
        if len(names) != 4:
            continue
        root = "contracted:H"
        copied = []
        for e in edges:
            if e in group:
                continue
            u,v = e
            new = sorted(root if x in names else x for x in e)
            assert new[0] != new[1]
            copied.append({"original": list(e), "quotient": new,
                           "host": next((x for x in e if x in names),None)})
        q = {"vertices": [root]+[v for v in graph["vertices"] if v not in names],
             "edges": [x["quotient"] for x in copied]}
        assert validate_graph(q)["valid"], q
        rows.append({"edges": [list(e) for e in group], "names": names, "root": root,
                     "quotient": q, "inverse": copied})
    assert len(rows) == stars+paths <= 32
    return stars,paths,rows

def main():
    assert sys.argv[1:] == [], "OPERAND_SCOPE"
    rows = []
    for i,(prof,n,H) in enumerate(zip(PROFILES,ORDERS,COUNTS,strict=True),1):
        g,rev = build_graph(prof),build_graph(prof[::-1])
        assert validate_graph(g)["valid"] and validate_graph(rev)["valid"]
        assert 7 <= len(g["vertices"]) == n <= 14
        mapping = {}
        for name in g["vertices"]:
            tag, section, *tail = name.split(":")
            mapping[name] = ":".join((tag,str(len(prof)-1-int(section)),*tail))
        assert set(mapping.values()) == set(rev["vertices"])
        original_edges = {tuple(sorted(mapping[v] for v in edge)) for edge in g["edges"]}
        assert original_edges == {tuple(sorted(e)) for e in rev["edges"]}
        stars,paths,rows_h = structures(g)
        assert stars+paths == H
        assert all(len(h["quotient"]["vertices"]) == n-3 <= 11 for h in rows_h)
        rows.append({"id":f"case-{i:02d}", "original":g, "reversal":rev,
                     "graph_sha256":graph_digest(g), "reversal_sha256":graph_digest(rev),
                     "reversal_map":mapping, "order":n, "stars":stars, "paths":paths,
                     "edge_triples_examined":comb(n-1,3), "shells":rows_h})
    with (HERE/"REGISTRATION.json").open("x",encoding="utf-8",newline="\n") as handle:
        json.dump({"schema":1,"originals":rows},handle,indent=2)
        handle.write("\n")
    print("D353 structural freeze:",[(x["order"],x["stars"]+x["paths"]) for x in rows],flush=True)
if __name__=="__main__":
    main()
