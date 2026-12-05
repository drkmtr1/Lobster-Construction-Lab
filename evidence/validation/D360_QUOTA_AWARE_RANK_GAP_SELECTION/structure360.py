"""Freeze D360 graph incidences and exact counts, without proposing labels."""
import json
from math import factorial, perm, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from lcl.model import build_graph, graph_digest, validate_graph


def details(graph):
    assert validate_graph(graph)["valid"]
    vertices = graph["vertices"]
    adj = {v: set() for v in vertices}
    for u, v in graph["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    spine = graph["spine"]
    assert spine and len(spine) == len(set(spine)) and set(spine) <= set(vertices)
    assert all(v in adj[u] for u, v in zip(spine, spine[1:]))
    near = set(spine)
    for _ in range(2):
        near |= {v for u in near for v in adj[u]}
    assert near == set(vertices)
    core = sorted(v for v in vertices if len(adj[v]) > 1)
    core_edges = sorted(sorted((u, v)) for u, v in graph["edges"] if u in core and v in core)
    assert len(core_edges) + 1 == len(core)
    inner = {v for v in core if len(adj[v].intersection(core)) > 1}
    assert all(len(adj[v].intersection(inner)) <= 2 for v in core)
    pools = {v: sorted(adj[v] - set(core)) for v in core}
    assert sorted(x for p in pools.values() for x in p) == sorted(set(vertices) - set(core))
    return core, core_edges, pools


def main():
    assert len(sys.argv) == 1
    issued = json.loads((HERE / "ISSUED_ROSTER.json").read_bytes())
    assert issued["task"] == "D360"
    rows = []
    for i, profile in enumerate(issued["profiles"], 1):
        graph = build_graph(profile)
        reversal = build_graph(profile[::-1])
        rmap = {}
        for name in graph["vertices"]:
            role, index, *rest = name.split(":")
            rmap[name] = ":".join((role, str(len(profile) - 1 - int(index)), *rest))
        assert set(rmap.values()) == set(reversal["vertices"])
        assert {tuple(sorted((rmap[u], rmap[v]))) for u, v in graph["edges"]} == {
            tuple(sorted(e)) for e in reversal["edges"]}
        core, edges, pools = details(graph)
        rev_core, _, rev_pools = details(reversal)
        assert {rmap[v] for v in core} == set(rev_core)
        assert all(sorted(rmap[x] for x in pools[v]) == rev_pools[rmap[v]] for v in core)
        hosts = [v for v in core if pools[v]]
        quotas = [len(pools[v]) for v in hosts]
        n, k = len(graph["vertices"]), len(core)
        L = sum(quotas)
        assert n == k + L
        normalized = k * perm(n - 1, k - 1)
        a_total = factorial(k)
        keys = 2**L * prod(q + 1 for q in quotas)
        assert [n,k,L] == issued["counts"][i-1]
        assert [normalized,a_total,keys] == [issued[key][i-1] for key in ("normalized","phase_a","dp_keys")]
        rows.append({"id": f"case-{i:02d}", "profile": profile, "order": n, "core_order": k, "pendants": L,
                     "placements": normalized, "phase_a": a_total, "dp_keys": keys,
                     "original": graph, "reversal": reversal, "reversal_map": rmap,
                     "original_sha256": graph_digest(graph), "reversal_sha256": graph_digest(reversal),
                     "core": core, "core_edges": edges, "hosts": hosts,
                     "pools": [pools[v] for v in hosts], "quotas": quotas})
    assert sum(row["placements"] for row in rows) == 254880
    with (HERE / "REGISTRATION.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump({"task": "D360", "schema": 1, "originals": rows}, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
