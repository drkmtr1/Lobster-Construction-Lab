"""Freeze exact named graphs and terminal logs. Topology only."""
from pathlib import Path
from math import perm
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from lcl.model import build_graph, graph_digest, validate_graph


def edge_set(graph):
    return {tuple(sorted(edge)) for edge in graph["edges"]}


def layout(graph):
    assert validate_graph(graph)["valid"]
    adjacency = {v: set() for v in graph["vertices"]}
    for u, v in graph["edges"]:
        adjacency[u].add(v)
        adjacency[v].add(u)
    core = sorted(v for v, neighbors in adjacency.items() if len(neighbors) > 1)
    core_edges = sorted([u, v] for u, v in edge_set(graph) if u in core and v in core)
    assert len(core_edges) == len(core) - 1
    inner = {v for v in core if len(adjacency[v].intersection(core)) > 1}
    assert all(len(adjacency[v].intersection(inner)) <= 2 for v in core)
    pools = {v: sorted(adjacency[v] - set(core)) for v in core}
    assert len(core) + sum(map(len, pools.values())) == len(adjacency)
    return adjacency, core, core_edges, pools


def paired(graph, reverse, mapping):
    adj, core, edges, pools = layout(graph)
    _, rev_core, rev_edges, rev_pools = layout(reverse)
    assert set(mapping) == set(adj) and set(mapping.values()) == set(reverse["vertices"])
    assert {tuple(sorted((mapping[u], mapping[v]))) for u, v in graph["edges"]} == edge_set(reverse)
    assert {mapping[v] for v in core} == set(rev_core)
    assert {tuple(sorted((mapping[u], mapping[v]))) for u, v in edges} == {tuple(e) for e in rev_edges}
    assert all(sorted(mapping[x] for x in pools[v]) == rev_pools[mapping[v]] for v in core)
    n = len(adj)
    k = len(core)
    hosts = [v for v in core if pools[v]]
    return {"original": graph, "reversal": reverse, "reversal_map": mapping,
            "original_sha256": graph_digest(graph), "reversal_sha256": graph_digest(reverse),
            "core": core, "core_edges": edges, "hosts": hosts, "pools": [pools[v] for v in hosts],
            "quotas": [len(pools[v]) for v in hosts], "order": n, "core_order": k,
            "pendants": n - k, "placements": perm(n, k),
            "prefixes": sum(perm(n, i) for i in range(1, k + 1))}


def flatten(graph, u, v, moved):
    removed = {tuple(sorted((v, x))) for x in moved}
    added = {tuple(sorted((u, x))) for x in moved}
    current = edge_set(graph)
    assert removed <= current and not added & current
    return {"vertices": sorted(graph["vertices"]), "edges": [list(e) for e in sorted((current - removed) | added)]}


def case(profile, i):
    graph = build_graph(profile)
    reverse = build_graph(profile[::-1])
    mapping = {}
    for v in graph["vertices"]:
        role, s, *rest = v.split(":")
        mapping[v] = ":".join((role, str(len(profile) - 1 - int(s)), *rest))
    data = paired(graph, reverse, mapping)
    data["id"] = f"case-{i:02d}"
    data["profile"] = profile
    adj, core, _, pools = layout(graph)
    logs = []
    for v in core:
        linked = sorted(adj[v].intersection(core))
        if len(linked) != 1:
            continue
        u = linked[0]
        moved = pools[v]
        assert moved
        fg = flatten(graph, u, v, moved)
        fr = flatten(reverse, mapping[u], mapping[v], [mapping[x] for x in moved])
        source = paired(fg, fr, mapping)
        assert source["core"] == [x for x in core if x != v]
        _, _, _, new_pools = layout(fg)
        assert all(new_pools[x] == (sorted(pools[u] + moved + [v]) if x == u else pools[x])
                   for x in source["core"])
        assert edge_set(flatten(fg, v, u, moved)) == edge_set(graph)
        logs.append({"v": v, "u": u, "moved": moved, "removed": [[v, x] for x in moved],
                     "added": [[u, x] for x in moved], "source": source})
    data["reductions"] = logs
    return data


def main():
    assert len(sys.argv) == 1
    issued = json.loads((HERE / "ISSUED_ROSTER.json").read_bytes())
    assert issued["task"] == "D359"
    rows = [case(p, i) for i, p in enumerate(issued["profiles"], 1)]
    for data, counts, sources, pivots in zip(rows, issued["counts"], issued["source_placements"],
                                            issued["pivots"], strict=True):
        logs = data["reductions"]
        assert [data["order"], data["core_order"], data["pendants"], len(logs)] == counts
        assert sum(r["source"]["placements"] for r in logs) == sources
        assert sum(r["source"]["placements"] * r["source"]["pendants"] for r in logs) == pivots
    with (HERE / "REGISTRATION.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump({"task": "D359", "schema": 1, "originals": rows}, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
