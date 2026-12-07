"""Freeze D397 topology from D396 custody, with no V5 import or candidate labels."""

from collections import Counter, deque
from hashlib import sha1, sha256
from itertools import combinations, zip_longest
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "evidence/validation/D396_GUARDED_RECEIPT_CYCLES"
DESTINATION = ROOT / "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION"
DOCUMENTATION = "c3f991f1d9c2e5f518999cb57383b666efd8fc67"
TERMINAL = "e3f62e60385eaab9979d73c7f34061fe556a88d8"
INPUT_BLOBS = {
    "FROZEN_ROSTER.json": "dfe4eccceebdaae825d3c0e995048797dc361813",
    "ORIGINAL_REVIEW.json": "a0a0b9e6c332cd49d246f50b215b6bcac11d178f",
}
DIAGNOSTIC = (8, 9, 12, 14, 20, 22)
CONTROL = (11, 13, 21)
STARTS = [
    {"reverse": False, "branch_order": 0},
    {"reverse": True, "branch_order": 0},
    {"reverse": False, "branch_order": -1},
    {"reverse": True, "branch_order": -1},
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value):
    return sha256(encode(value)).hexdigest()


def source_file(name):
    raw = (HISTORY / name).read_bytes()
    blob = sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()
    # Git may expand checkout line endings for this explicitly pinned text.
    if blob != INPUT_BLOBS[name]:
        raw = raw.replace(b"\r\n", b"\n")
        blob = sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()
    require(blob == INPUT_BLOBS[name], f"Wrong D396 Git identity for {name}")
    return json.loads(raw), {"bytes": len(raw), "sha256": sha256(raw).hexdigest(), "git_blob": blob}


def distances(graph, source):
    distance = {source: 0}
    parent = {source: None}
    pending = deque([source])
    while pending:
        v = pending.popleft()
        for w in graph[v]:
            if w not in distance:
                distance[w] = distance[v] + 1
                parent[w] = v
                pending.append(w)
    return distance, parent


def check_spine(graph, spine):
    require(spine and len(set(spine)) == len(spine) and set(spine) <= graph.keys(), "Invalid spine names")
    require(all(v in graph[u] for u, v in zip(spine, spine[1:])), "Spine lacks actual edges")
    reached = set(spine)
    for _ in range(2):
        reached.update(w for v in tuple(reached) for w in graph[v])
    require(reached == graph.keys(), "Spine fails literal lobster distance bound")


def tree(graph):
    names = graph["names"]
    require(names and all(type(v) is str and v for v in names) and len(set(names)) == len(names),
            "Malformed actual names")
    adjacent = {v: [] for v in names}
    require(len(graph["edges"]) == len(names) - 1, "Invalid edge count")
    for u, v in graph["edges"]:
        require(u in adjacent and v in adjacent and u != v and v not in adjacent[u], "Invalid actual edge")
        adjacent[u].append(v)
        adjacent[v].append(u)
    require(distances(adjacent, names[0])[0].keys() == adjacent.keys(), "Disconnected induced graph")
    if "spine" in graph:
        check_spine(adjacent, graph["spine"])
    return adjacent


def named_id(graph):
    return digest({"names": graph["names"], "edges": sorted(sorted(e) for e in graph["edges"]),
                   "spine": graph["spine"]})


def shape_id(adjacent):
    radius = {v: max(distances(adjacent, v)[0].values()) for v in adjacent}
    minimum = min(radius.values())

    def rooted(vertex, parent):
        return ["", sorted(rooted(w, vertex) for w in adjacent[vertex] if w != parent)]

    return digest(min(rooted(v, None) for v in adjacent if radius[v] == minimum))


def longest_core_spine(adjacent):
    """Lexicographically least oriented longest dominating path in the actual core."""
    core = {v for v in adjacent if len(adjacent[v]) >= 2}
    domain = core or adjacent.keys()
    subgraph = {v: [w for w in adjacent[v] if w in domain] for v in domain}
    best = ()
    for root in sorted(domain):
        _, parent = distances(subgraph, root)
        for end in parent:
            word = []
            while end is not None:
                word.append(end)
                end = parent[end]
            path = tuple(reversed(word))
            if (-len(path), path) >= (-len(best), best):
                continue
            if set(path) | {w for v in path for w in subgraph[v]} == domain:
                best = path
    check_spine(adjacent, best)
    if core:
        require(all(len(subgraph[v]) == 1 for v in core - set(best)), "Off-spine core name is not a terminal branch")
    return list(best)


def preserve_source(graph, removed):
    gone = set(removed)
    source = {
        "names": [v for v in graph["names"] if v not in gone],
        "edges": [edge for edge in graph["edges"] if gone.isdisjoint(edge)],
    }
    adjacent = tree(source)
    prior_spine = [v for v in graph["spine"] if v not in gone]
    require(prior_spine, "Registered deletion did not retain the witnessed spine")
    check_spine(adjacent, prior_spine)
    prior_named = named_id({**source, "spine": prior_spine})
    source["spine"] = longest_core_spine(adjacent)
    return source, prior_named, shape_id(adjacent)


def registered_order(adjacent):
    leaves = [u for u in adjacent if len(adjacent[u]) == 1]
    singles = (([u], "single") for u in leaves)
    leaf_pairs = ((list(p), "two-leaf") for p in combinations(leaves, 2))
    terminal_arms = (
        ([adjacent[u][0], u], "terminal-arm") for u in leaves if len(adjacent[adjacent[u][0]]) == 2
    )
    return [item for triplet in zip_longest(singles, leaf_pairs, terminal_arms) for item in triplet if item]


def freeze_job(job, review):
    row = job["payload"]
    original = row["original"]
    graph = original["graph"]
    adjacent = tree(graph)
    n = len(adjacent)
    metadata = {
        "id": named_id(graph), "shape_id": shape_id(adjacent), "ordinal": row["ordinal"],
        "order": n, "cohort": row["cohort"], "stratum": row["stratum"],
    }
    require(original["id"] == metadata["id"] and original["shape_id"] == metadata["shape_id"],
            "Original graph identities differ")
    require(review["original"] == metadata, "Original review disagrees with graph identity or cohort")
    require(digest(graph) == review["exact_frozen_graph_sha256"], "Frozen original graph differs")
    require(graph["meta"]["profile"] == review["profile"], "Frozen original profile differs")
    ordered = registered_order(adjacent)
    recorded = review["deletion_order"]
    require(len(ordered) == len(recorded) and all(
        rec["ordinal"] == i and (rec["removed"], rec["kind"]) == item
        for i, (item, rec) in enumerate(zip(ordered, recorded))
    ), "D396 actual deletion order differs")
    require(recorded[:8] == review["available_first_eight"], "First-eight review is inconsistent")
    logs = []
    for log in recorded[:8]:
        gone = set(log["removed"])
        source, prior_named, actual_shape = preserve_source(graph, log["removed"])
        require(prior_named == log["actual_source_named_id"] and actual_shape == log["actual_source_shape_id"],
                "D396 induced named graph or shape differs")
        restored = [edge for edge in graph["edges"] if not gone.isdisjoint(edge)]
        boundary = sorted([u, v] for x, y in restored for u, v in [(x, y), (y, x)] if u not in gone and v in gone)
        require(restored == log["restored_edges"] and boundary == log["boundary"], "Actual restoration differs")
        k = len(gone)
        require(len(restored) == k and len(boundary) == (2 if log["kind"] == "two-leaf" else 1),
                "Actual restoration is outside the one/two-name insertion domain")
        cut_assignments = n if k == 1 else n * (n - 1)
        logs.append({**log, "source": source, "source_named_id": named_id(source),
                     "cut_assignments_per_start": cut_assignments})
    return {
        "job": job["id"], "original": original, "metadata": metadata,
        "selection": "structural_control" if metadata["ordinal"] in CONTROL else "no_anchored_context",
        "deletion_logs": logs, "registered_deletion_kinds": dict(Counter(log["kind"] for log in logs)),
        "independent_start_slots": len(STARTS) * len(logs),
        "cut_assignment_slots": len(STARTS) * sum(log["cut_assignments_per_start"] for log in logs),
    }


def main():
    roster, roster_identity = source_file("FROZEN_ROSTER.json")
    review, review_identity = source_file("ORIGINAL_REVIEW.json")
    require(review["status"] == "PASS", "D396 frozen review did not pass")
    reviews = {row["job"]: row for row in review["originals"]}
    originals = {row["id"]: row for row in roster["jobs"]}
    require(len(originals) == len(roster["jobs"]) and len(reviews) == len(review["originals"]),
            "Duplicate D396 original job")
    jobs = [freeze_job(originals[key], reviews[key])
            for i in DIAGNOSTIC + CONTROL for key in [f"{i:05d}-single"]]
    starts = sum(job["independent_start_slots"] for job in jobs)
    cuts = sum(job["cut_assignment_slots"] for job in jobs)
    log_count = sum(len(job["deletion_logs"]) for job in jobs)
    require(len(jobs) == 9 and log_count <= 72 and starts <= 288 and cuts <= 285696, "D397 roster exceeds authority")
    for job in jobs:
        require(job["metadata"]["order"] <= 32 and len(job["deletion_logs"]) <= 8
                and job["independent_start_slots"] <= 32 and job["cut_assignment_slots"] <= 31744,
                "D397 original exceeds authority")
    result = {
        "schema": 1, "investigation": "D397", "D396_terminal": TERMINAL, "V5_documentation": DOCUMENTATION,
        "input_identity": {"FROZEN_ROSTER.json": roster_identity, "ORIGINAL_REVIEW.json": review_identity},
        "selection_scope": "Retrospective diagnostic selection. Retains D396 cohorts without holdout inference.",
        "spine_rule": "Lexicographically first among both orientations of longest actual witnessing core paths. "
                      "If the core is empty, use the corresponding longest path of the entire elementary graph.",
        "start_slots": STARTS, "jobs": jobs,
        "counts": {"originals": len(jobs), "deletion_logs": log_count, "independent_start_slots": starts,
                   "cut_assignment_slots": cuts, "deletion_kinds": dict(Counter(
                       log["kind"] for job in jobs for log in job["deletion_logs"]
                   ))},
    }
    raw = encode(result) + b"\n"
    with (DESTINATION / "FROZEN.json").open("xb") as handle:
        handle.write(raw)
    print(json.dumps({"counts": result["counts"], "bytes": len(raw), "sha256": sha256(raw).hexdigest()}))


if __name__ == "__main__":
    main()
