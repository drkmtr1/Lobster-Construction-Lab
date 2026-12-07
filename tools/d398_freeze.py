"""Independently freeze actual D398 inputs without generating candidates."""

from collections import Counter
from hashlib import sha1, sha256
import json
from math import factorial
from pathlib import Path
import sys


TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
CAPSULE = ROOT / "evidence/validation/D398_SHARED_CUT_SELECTION"
PRIOR = ROOT / "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION"
PRIOR_TERMINAL = "22022926d623bd6fa20d7a5fbdc51a9d981310a3"
ACCEPTANCE = "8fc63581744ba2cc89c94900d77461736ce2c24e"
PRIOR_BLOBS = {
    "FROZEN.json": "b9e844d0ba00e56d05dd1a1e49bd46fc15a8a10d",
    "AUDIT.json": "7285534ae927ea1845b53294c1fdcc86919d5aea",
}
TOPOLOGY_BLOB = "c6d41384605b436ebc5cf5f6d32c7f6daaed2a2d"
JOB_IDS = [f"{i:05d}-single" for i in (12, 14, 20, 22)]
CONTROL_DELETIONS = (
    ("l:0:0:0",),
    ("l:1:0:0",),
    ("l:0:0:0", "l:0:1:0"),
    ("l:1:0:0", "l:2:1:0"),
)
START_LIMIT = 144
PROPOSAL_LIMIT = 600_000
CUT_LIMIT = 300_000
OPS_LIMIT = 23_000_000_000


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def byte_identity(raw):
    return {
        "bytes": len(raw),
        "sha256": sha256(raw).hexdigest(),
        "git_blob": sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest(),
    }


def exact_file(path, expected):
    raw = path.read_bytes()
    identity = byte_identity(raw)
    need(identity["git_blob"] == expected, f"Wrong committed input identity for {path.name}")
    return raw, identity


def verify_topology_helpers():
    source, identity = exact_file(TOOLS / "d397_freeze.py", TOPOLOGY_BLOB)
    from types import ModuleType
    helpers = ModuleType("d397_frozen_topology")
    helpers.__file__ = str(TOOLS / "d397_freeze.py")
    exec(compile(source, helpers.__file__, "exec"), helpers.__dict__)
    return helpers, identity


def control_profile(n_hubs):
    """Build literal V5 profile names from the packet, independently of V5."""
    spine = [f"s:{i}" for i in range(n_hubs)]
    names = spine.copy()
    edges = [[u, v] for u, v in zip(spine, spine[1:])]
    for i, u in enumerate(spine):
        for j in range(2):
            branch = f"b:{i}:{j}"
            names.append(branch)
            edges.append([u, branch])
            for leaf_ix in range(3):
                leaf = f"l:{i}:{j}:{leaf_ix}"
                names.append(leaf)
                edges.append([branch, leaf])
    return {
        "names": names,
        "edges": edges,
        "spine": spine,
        "meta": {
            "profile": [[3, 3] for _ in spine],
            "order": len(names),
            "family": "profile",
            "branch_counts": [2 for _ in spine],
            "direct_leaves": [0 for _ in spine],
            "empty_sections": [],
            "endpoints": [spine[0], spine[-1]],
            "reverse": False,
            "spine_word": [[3, 3] for _ in spine],
            "registry": {
                "member": False,
                "orientations": [],
                "coverage": "outside registry",
                "open_remainder_membership": "undetermined",
            },
        },
    }


def cut_count(n, k):
    need(k in (1, 2), "Restoration outside the one/two-name menu")
    return n if k == 1 else n * (n - 1)


def check_original(h, original):
    graph = original["graph"]
    adjacent = h.tree(graph)
    need(original["id"] == h.named_id(graph), "Original named identity disagrees")
    need(original["shape_id"] == h.shape_id(adjacent), "Original shape identity disagrees")
    return graph, adjacent


def check_log(h, graph, adjacent, log):
    removed = set(log["removed"])
    n = len(graph["names"])
    k = len(removed)
    need(k == len(log["removed"]) and k in (1, 2) and removed <= adjacent.keys(),
         "Invalid physical removal set")
    kept_names = [x for x in graph["names"] if x not in removed]
    kept_edges = [edge for edge in graph["edges"] if removed.isdisjoint(edge)]
    restored = [edge for edge in graph["edges"] if not removed.isdisjoint(edge)]
    source = log["source"]
    need(source["names"] == kept_names and source["edges"] == kept_edges,
         "The log changed retained names or actual edges")
    source_adjacent = h.tree(source)
    path = h.longest_core_spine(source_adjacent)
    need(source["spine"] in (path, path[::-1]), "D397 retained spine is outside the packet convention")
    need(h.named_id(source) == log["source_named_id"], "Induced named tree identity mismatch")
    need(h.shape_id(source_adjacent) == log["actual_source_shape_id"], "Induced shape mismatch")
    need(len(restored) == k and restored == log["restored_edges"], "Physical restoration mismatch")
    boundary = sorted([u, v] for u, v in
                      (edge if edge[0] not in removed else edge[::-1] for edge in restored)
                      if u not in removed)
    need(log["boundary"] == boundary, "Physical boundary mismatch")
    degrees = sorted(len(adjacent[v]) for v in removed)
    kind = {(1,): "single", (1, 1): "two-leaf", (1, 2): "terminal-arm"}.get(tuple(degrees))
    need(kind == log["kind"], "Deletion kind does not match actual degrees")
    need(cut_count(n, k) == log["cut_assignments_per_start"], "Cut menu mismatch")
    return source_adjacent, path


def option_bounds(adjacent, path):
    """Topology-only caps, before deduplication and before score/label evaluation."""
    path_names = set(path)
    compact = nominal = 0
    rows = []
    for i, u in enumerate(path):
        branches = [v for v in adjacent[u] if v not in path_names and len(adjacent[v]) >= 2]
        need(all(all(len(adjacent[z]) == 1 for z in adjacent[v] if z != u) for v in branches),
             "Branch violates the independently frozen core spine")
        child = i + 1 < len(path)
        blocks = 2 * bool(branches) + child
        endpoints = 2 if child else 1
        one = factorial(blocks) * endpoints * (4 if len(branches) >= 2 else 1)
        upper = factorial(blocks) * endpoints * 4
        compact += one
        nominal += upper
        rows.append({"host": u, "branches": len(branches), "child": child,
                     "compact": one, "nominal": upper})
    return rows, compact, nominal


def job_limits(h, job):
    graph, adjacent = check_original(h, job["original"])
    n = len(adjacent)
    logs = job["deletion_logs"]
    original_source_limit = original_nominal_limit = final_slots = lift_limit = 0
    per_log = []
    for log in logs:
        source_adjacent, path = check_log(h, graph, adjacent, log)
        directions = [path, path[::-1]]
        direction_compact = direction_nominal = 0
        direction_rows = []
        for direction in directions:
            options, compact, nominal = option_bounds(source_adjacent, direction)
            # The terminal level uses one seed. Each earlier level sees up to four maps.
            direction_compact += 4 * compact - 3 * options[-1]["compact"]
            direction_nominal += 4 * nominal - 3 * options[-1]["nominal"]
            direction_rows.append({"spine": direction, "sections": options})
        grammar = 2 * direction_compact
        nominal_grammar = 2 * direction_nominal
        original_source_limit += grammar
        original_nominal_limit += nominal_grammar
        starts = 16 + 4 * job["baseline"]
        baseline_excluded = job["baseline"] and len(log["removed"]) == 1
        active_slots = starts - 4 * baseline_excluded
        proposals = active_slots * cut_count(n, len(log["removed"]))
        final_slots += starts
        lift_limit += proposals
        per_log.append({
            "ordinal": log["ordinal"],
            "source_proposals_compact_upper": grammar,
            "source_proposals_nominal_upper": nominal_grammar,
            "final_source_slots_upper": starts,
            "cut_assignments_upper": proposals,
            "baseline_lift_slots_symbolically_excluded": 4 if baseline_excluded else 0,
            "directions": direction_rows,
        })
    # Charge the baseline conservatively in the source proposal bounds in case the
    # adapter counts those constructor calls as proposals as well as final slots.
    baseline = 4 * len(logs) if job["baseline"] else 0
    original_source_limit += baseline
    original_nominal_limit += baseline
    ops = 1_000_000 + original_nominal_limit * 32_768 + final_slots * 65_536 + lift_limit * 8_192
    need(len(logs) <= 8 and n <= 45 and all(len(log["source"]["spine"]) <= 45 for log in logs),
         "Original exceeds registered orders/logs/levels")
    need(final_slots <= START_LIMIT and original_nominal_limit <= PROPOSAL_LIMIT
         and lift_limit <= CUT_LIMIT and ops <= OPS_LIMIT, "Original exceeds charged ceilings")
    return {
        "source_proposals_compact_upper": original_source_limit,
        "source_proposals_nominal_upper": original_nominal_limit,
        "final_source_slots_upper": final_slots,
        "cut_assignments_upper": lift_limit,
        "logical_ops_nominal_upper": ops,
        "by_log": per_log,
    }


def new_control(h, n_hubs):
    graph = control_profile(n_hubs)
    adjacent = h.tree(graph)
    n = len(adjacent)
    need(n == 9 * n_hubs, "Control order differs from packet")
    original = {"graph": graph, "id": h.named_id(graph), "shape_id": h.shape_id(adjacent)}
    logs = []
    for ordinal, names in enumerate(CONTROL_DELETIONS):
        removed = set(names)
        need(all(len(adjacent[v]) == 1 for v in removed), "Control removal is not a leaf")
        source, historical_spine_id, shape_id = h.preserve_source(graph, names)
        restored = [edge for edge in graph["edges"] if not removed.isdisjoint(edge)]
        boundary = sorted([u, v] for u, v in
                          (edge if edge[0] not in removed else edge[::-1] for edge in restored))
        logs.append({
            "ordinal": ordinal,
            "kind": "single" if len(names) == 1 else "two-leaf",
            "removed": list(names),
            "restored_edges": restored,
            "boundary": boundary,
            "source": source,
            "actual_source_named_id": historical_spine_id,
            "actual_source_shape_id": shape_id,
            "source_named_id": h.named_id(source),
            "cut_assignments_per_start": cut_count(n, len(names)),
        })
    job = {
        "job": f"control-N{n_hubs}",
        "selection": "constructed_two_branch_hub_control",
        "baseline": n_hubs == 4,
        "original": original,
        "deletion_logs": logs,
        "metadata": {
            "cohort": "new_control",
            "id": original["id"],
            "order": n,
            "shape_id": original["shape_id"],
            "stratum": f"N={n_hubs} two-quota-3 branches per hub, no directs",
        },
        "registered_deletion_kinds": dict(Counter(log["kind"] for log in logs)),
        "bank_preserving_scope": {
            "symbolic_section_lower_bound": n_hubs - 2,
            "baseline_released": n_hubs == 4,
            "excluded_registered_hole_counts": [1] if n_hubs == 4 else [1, 2],
        },
    }
    job["bounds"] = job_limits(h, job)
    return job


def prior_context(job, audit):
    need(job["metadata"] == audit["metadata"] and job["selection"] == audit["selection"],
         "Retrospective topology context differs from the prior audit")
    need(audit["status"] == "COMPLETE" and not audit["unvisited_cut_assignments"] and
         audit["committed_cut_assignments"] == job["cut_assignment_slots"],
         "Retrospective exposure differs from prior frozen menus")
    by_log = {}
    for log in job["deletion_logs"]:
        idx = str(log["ordinal"])
        item = audit["by_log"][idx]
        need(item["started"] == 4 and item["committed"] == 4 * log["cut_assignments_per_start"],
             "Prior log summaries are not within their declared matched scope")
        by_log[idx] = item
    # Comparison descriptors contain no target or source labels. A source-map hash
    # can identify a retained positive match after the source-only menu is sealed.
    examples = {
        mechanism: {
            "log": data["log"],
            "start": data["start"],
            "proposal": data["candidate"],
            "cuts": data["cuts"],
            "assigned_names": data["assigned_names"],
            "source_map_sha256": sha256(encoded(data["source_labels"])).hexdigest(),
        }
        for mechanism, data in audit["first_positive_by_mechanism"].items()
    }
    return {"job": job["job"], "status": "PROVISIONAL", "cut_assignments": audit["committed_cut_assignments"],
            "positive_occurrences": audit["verified_named_positive_occurrences"], "by_log": by_log,
            "retained_mechanism_descriptors": examples}


def main():
    topology, helper_identity = verify_topology_helpers()
    originals_raw, freeze_identity = exact_file(PRIOR / "FROZEN.json", PRIOR_BLOBS["FROZEN.json"])
    audit_raw, audit_identity = exact_file(PRIOR / "AUDIT.json", PRIOR_BLOBS["AUDIT.json"])
    originals = json.loads(originals_raw)
    audits = json.loads(audit_raw)
    frozen_by_job = {job["job"]: job for job in originals["jobs"]}
    audit_by_job = {job["job"]: job for job in audits["jobs"]}
    jobs = []
    history = []
    for job_id in JOB_IDS:
        historical = frozen_by_job[job_id]
        job = {**historical, "baseline": False, "exposure_class": "retrospective"}
        job["bounds"] = job_limits(topology, job)
        jobs.append(job)
        history.append(prior_context(historical, audit_by_job[job_id]))
    jobs.extend([new_control(topology, 4), new_control(topology, 5)])
    names = [job["job"] for job in jobs]
    need(len(jobs) == len(set(names)) == 6, "Expected six distinct actual original jobs")
    need(sum(job["baseline"] for job in jobs) == 1, "Unexpected D384 baseline roster")
    base_slots = originals["start_slots"]
    need(base_slots == [{"reverse": reverse, "branch_order": branch}
                        for branch in (0, -1) for reverse in (False, True)],
         "Prior literal D384 four-slot order drift")
    sums = {key: sum(j["bounds"][key] for j in jobs)
            for key in jobs[0]["bounds"] if key != "by_log"}
    result = {
        "schema": 1,
        "investigation": "D398",
        "D397_terminal": PRIOR_TERMINAL,
        "D397_acceptance": ACCEPTANCE,
        "input_identity": {"D397_FROZEN.json": freeze_identity, "D397_AUDIT.json": audit_identity,
                           "topology_helper": helper_identity},
        "selection_scope": "Retrospective D397 topology and source/cut context; prior searches not replayed.",
        "witnessing_core_spine": "Lexical representative of all longest unoriented core witness paths; both directions.",
        "elementary_convention": "Singleton, edge or star handled by named constructors.",
        "baseline_start_slots": base_slots,
        "jobs": jobs,
        "historical_context": history,
        "counts": {"originals": len(jobs), "deletion_logs": sum(len(j["deletion_logs"]) for j in jobs),
                   **sums},
    }
    raw = encoded(result) + b"\n"
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else CAPSULE / "FROZEN.json"
    with output.open("xb") as sink:
        sink.write(raw)
    print(json.dumps({"identity": byte_identity(raw), "counts": result["counts"],
                      "jobs": [{"job": j["job"], **{key: n for key, n in j["bounds"].items() if key != "by_log"}}
                               for j in jobs]}, sort_keys=True))


if __name__ == "__main__":
    main()
