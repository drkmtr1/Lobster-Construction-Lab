"""Topology-only D368 original freeze, with independent unchanged graph checker."""
from collections import Counter
import json
from pathlib import Path
import sys

from lcl.model import build_graph
from lcl.verify import verify_graph

PROFILES = {
    "S1": [[1, 1, 1], [1], [1, 1]],
    "S2": [[2, 1], [], [1], [2, 1]],
    "S3": [[1], [1, 2], [0], [1, 1], [2]],
    "S4": [[1, 1], [0, 2], [], [1], [1, 2], [1]],
    "S5": [[1, 2, 1]],
    "S6": [[1, 1], [], [], [], [], [1]],
    "U3": [[2, 1, 1], [1, 3], [0], [2]],
}


def payload():
    entries = []
    for case, profile in PROFILES.items():
        graph = build_graph(profile)
        check = verify_graph(graph)
        assert check["valid"], check
        degree = Counter(v for edge in graph["edges"] for v in edge)
        core = sorted(v for v in degree if degree[v] > 1)
        pendants = {v: [] for v in core}
        core_edges = []
        for u, v in graph["edges"]:
            if degree[u] == 1:
                pendants[v].append(u)
            elif degree[v] == 1:
                pendants[u].append(v)
            else:
                core_edges.append([u, v])
        for leaves in pendants.values():
            leaves.sort()
        n = len(graph["vertices"])
        N = sum(map(len, pendants.values()))
        assert n == len(core) + N and len(core_edges) == len(core) - 1
        assert n <= 24 and N <= 12
        entries.append({"case": case, "graph": graph, "graph_digest": check["graph_digest"],
                        "order": n, "N": N, "core": core, "core_edges": core_edges,
                        "pendants": pendants})
    return {"status": "FROZEN_TOPOLOGY_ONLY", "entries": entries}


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload(), stream, indent=2, sort_keys=True)
        stream.write("\n")
