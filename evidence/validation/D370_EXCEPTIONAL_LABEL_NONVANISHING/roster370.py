"""Freeze only the six named D370 topologies; no label generation."""
from collections import Counter
from pathlib import Path
import json
import sys

from lcl.verify import verify_graph

CONFIG = {
    "E1": ((2,0,1), ()), "E2": ((1,2,0,0), ()),
    "E3": ((1,0,2,0,2), ()), "E4": ((2,0,2,0,2), ()),
    "M1": ((2,0,1), ("p_1",)), "M2": ((1,0,2,0,2), ("p_1","b:0:0")),
}


def named_record(case, spine, core_edges, quota):
    core = sorted(quota)
    assert all(type(q) is int and q >= 0 for q in quota.values())
    edges = list(map(list,core_edges))
    assert len(edges)==len(core)-1
    roles = {u: {"kind": "core_spine" if u in spine else "core_branch"} for u in core}
    pendants = {}
    for u in core:
        pendants[u] = [f"l:{u}:{i}" for i in range(quota[u])]
        for leaf in pendants[u]:
            roles[leaf] = {"kind": "original_pendant", "host": u}
            edges.append([u,leaf])
    graph = {"schema_version":1,"vertices":sorted(roles),"edges":edges,
             "spine":list(spine),"roles":roles}
    check = verify_graph(graph)
    assert check["valid"], check
    degrees = Counter(v for edge in edges for v in edge)
    assert tuple(v for v in sorted(degrees) if degrees[v]>1) == tuple(core)
    return {"case":case,"graph":graph,"graph_digest":check["graph_digest"],"core":core,
            "core_edges":list(map(list,core_edges)),"pendants":pendants,
            "order":len(roles),"N":sum(quota.values()),"s":len(core)-1}


def registry():
    for case,(branches,extras) in CONFIG.items():
        path = [f"p_{i}" for i in range(len(branches))]
        edges = [list(pair) for pair in zip(path,path[1:])]
        for i,amount in enumerate(branches):
            edges.extend([path[i],f"b:{i}:{j}"] for j in range(amount))
        degree = Counter(v for edge in edges for v in edge)
        q = {u:degree[u]%2+extras.count(u) for u in degree}
        frame = named_record(case,path,edges,q)
        assert frame["order"]<=19 and len(frame["core"])<=11 and frame["N"]<=8
        frame["branch_counts"] = branches
        frame["extras"] = extras
        yield frame


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x",encoding="utf-8",newline="\n") as stream:
        json.dump({"status":"FROZEN_TOPOLOGY_ONLY","entries":list(registry())},
                  stream,sort_keys=True,indent=2)
        stream.write("\n")
