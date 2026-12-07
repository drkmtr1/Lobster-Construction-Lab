"""Freeze only the eleven issued D393 frames, with no candidate traversal."""
from functools import cache
from hashlib import sha1, sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(__file__).resolve().parent
DOCNAME = "D392_ADAPTIVE_DELETION_CYCLIC_RANK"
DOC = ROOT / "evidence/validation" / DOCNAME
TERMINAL = "7797a3cf957a7c184901d39c7bd4a7a60301f691"
ROSTER = "FROZEN_ROSTER.json"
SELECTION = "SELECTED_RECEIPTS.json"
INPUT_BLOBS = {
    ROSTER: "94706bc5a21f3be2e12b622f95e9c128963013a9",
    SELECTION: "d04658dba315dd216ef959e3740d71d5462d3f3d",
}
CHECKER_BLOB = "d008f35f0843e1a5c770db3e7f42ed7d987360d7"
PREDS = ("E0", "L", "E1", "R", "C")
sys.path[:0] = [
    str(ROOT), str(ROOT / "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR"),
]
from support366 import Native


def encode(value, lf=False):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            + ("\n" if lf else "")).encode("utf-8")


def digest(value, lf=False):
    return sha256(encode(value, lf)).hexdigest()


def git_blob(data):
    return sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def identity(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest(), "git_blob": git_blob(data)}


def read_bound(path, blob):
    assert path.stat().st_size <= 1 << 20, path
    data = path.read_bytes()
    record = identity(data)
    assert record["git_blob"] == blob, (path, record, blob)
    return data, record


def edge(u, v):
    return tuple(sorted((u, v)))


def tree(graph):
    names, edges = graph["vertices"], [tuple(e) for e in graph["edges"]]
    assert names == sorted(set(names)) and names, names
    assert edges == sorted(set(edges)) and len(edges) == len(names) - 1, edges
    adjacency = {v: set() for v in names}
    for u, v in edges:
        assert u < v and u in adjacency and v in adjacency
        adjacency[u].add(v)
        adjacency[v].add(u)
    seen = {names[0]}
    pending = [names[0]]
    for u in pending:
        for v in adjacency[u] - seen:
            pending.append(v)
            seen.add(v)
    assert seen == adjacency.keys(), graph
    return adjacency


def rooted_shapes(adjacency):
    @cache
    def walk(u, previous=None):
        descendants = (walk(v, u) for v in adjacency[u] if v != previous)
        return "(" + "".join(sorted(descendants)) + ")"

    return {u: walk(u) for u in adjacency}


def inspect_original(row):
    assert set(row) == {"target", "digest", "spine", "logs", "classes"}
    target = row["target"]
    adj = tree(target)
    assert row["digest"] == digest(target, lf=True)
    spine = row["spine"]
    assert len(spine) == len(set(spine)) and all(v in adj for v in spine), spine
    assert all(v in adj[u] for u, v in zip(spine, spine[1:]))
    first = set(spine)
    near = first | {v for u in first for v in adj[u]}
    assert near | {v for u in near for v in adj[u]} == adj.keys()
    leaves = sorted(u for u in adj if len(adj[u]) == 1)
    assert [log["removed"] for log in row["logs"]] == leaves
    logs, root_shapes, groups = {}, {}, {}
    for log in row["logs"]:
        deleted = log["removed"]
        (host,) = adj[deleted]
        graph = {
            "vertices": [v for v in target["vertices"] if v != deleted],
            "edges": [e for e in target["edges"] if deleted not in e],
        }
        assert log["host"] == host and log["graph"] == graph
        assert log["digest"] == digest(graph, lf=True)
        roots = rooted_shapes(tree(graph))
        root_shapes[deleted] = roots
        groups.setdefault(min(roots.values()), []).append(deleted)
        logs[deleted] = log
    assert sorted(c["representative"] for c in row["classes"]) == sorted(g[0] for g in groups.values())
    for cls in row["classes"]:
        representative = cls["representative"]
        source = logs[representative]["graph"]
        group = groups[cls["signature"]]
        assert group[0] == representative
        expected = {
            (host, removed)
            for removed in group
            for host, shape in root_shapes[representative].items()
            if shape == root_shapes[removed][logs[removed]["host"]]
        }
        actual = [(r["host"], r["removed"]) for r in cls["mappings"]]
        assert len(actual) == len(expected) and set(actual) == expected
        hosts = sorted({host for host, removed in expected})
        assert cls["hosts"] == hosts
        assert cls["vertex_cover"] is all(u in hosts or v in hosts for u, v in source["edges"])
        for item in cls["mappings"]:
            physical = logs[item["removed"]]
            names = item["map"]
            assert names.keys() == set(source["vertices"])
            assert len(names) == len(set(names.values())) and set(names.values()) == set(physical["graph"]["vertices"])
            assert names[item["host"]] == physical["host"]
            assert sorted(edge(names[u], names[v]) for u, v in source["edges"]) == [
                tuple(e) for e in physical["graph"]["edges"]
            ]
    return logs


def checked_source(graph, labels, checker):
    assert labels.keys() == set(graph["vertices"])
    assert all(type(x) is int for x in labels.values())
    assert sorted(labels.values()) == list(range(len(labels)))
    weights = [abs(labels[u] - labels[v]) for u, v in graph["edges"]]
    assert sorted(weights) == list(range(1, len(labels)))
    result = checker(graph, labels, digest(graph))
    assert result["valid"] and result["edge_differences"] == weights, result
    return len(weights)


def source_key(row):
    return tuple(row[x] for x in ("class", "anchor_index", "source_index"))


def predicates(row, eligible):
    flags = row["tests"]
    assert row["host"] in eligible
    assert flags.keys() == set(PREDS) and all(type(x) is bool for x in flags.values())
    return row["host"], flags


def freeze_frame(case, kind, block, original, logs, checker):
    source = block["source"]
    representative, anchor_i, source_i = source_key(source)
    cls = original["classes"][source["class_index"]]
    assert representative == cls["representative"] and source["event"] == "source_start"
    assert type(anchor_i) is int and type(source_i) is int and 0 <= source_i < 2
    assert type(source["offset"]) is int and source["offset"] >= 0
    graph = logs[representative]["graph"]
    labels = source["labels"]
    weights_checked = checked_source(graph, labels, checker)
    assert 0 <= anchor_i < len(graph["edges"]) and source["anchor"] == graph["edges"][anchor_i]
    u, v = source["anchor"]
    assert [labels[u], labels[v]] == [0, len(labels) - 1]
    start = labels[graph["vertices"][0]]
    assert source["cycle"] == [(labels[u] - start) % len(labels) for u in graph["vertices"]]

    mapped = 0
    for receipt in cls["mappings"]:
        q = logs[receipt["removed"]]["graph"]
        transported = {receipt["map"][name]: value for name, value in labels.items()}
        weights_checked += checked_source(q, transported, checker)
        mapped += 1

    eligible = cls["hosts"]
    if kind == "class_no_C":
        assert source_key(block["complete"]) == source_key(source)
        assert block["complete"]["event"] == "source_complete"
        assert block["complete"]["anchor"] == source["anchor"]
        assert block["complete"]["class_index"] == source["class_index"]
        rows = [(r, r["offset"], f"rows/{i}") for i, r in enumerate(block["rows"])]
        assert [r["host"] for r, _, _ in rows] == eligible
        assert all(not r["tests"]["C"] for r, _, _ in rows)
    else:
        positive = block["positive"]
        assert source_key(positive) == source_key(source) and positive["event"] == "host_menu"
        assert positive["tests"]["R"] and not block["negative"]["tests"]["R"]
        rows = [(positive, block["pos_offset"], "positive"), (block["negative"], block["neg_offset"], "negative")]
        assert rows[0][0]["host"] != rows[1][0]["host"]
        if case == "E":
            assert not any(block["negative"]["tests"].values())

    baseline, baseline_rows = {}, {}
    for row, offset, location in rows:
        host, flags = predicates(row, eligible)
        assert host not in baseline and type(offset) is int and offset > source["offset"]
        baseline[host] = flags
        baseline_rows[host] = {"offset": offset, "pointer": f"/{case}/{kind}/{location}"}
    if kind == "class_no_C":
        assert block["complete"]["union"] == {
            p: any(flags[p] for flags in baseline.values()) for p in PREDS
        }
    unknown = [host for host in eligible if host not in baseline]
    frame = {
        "kind": kind, "labels": labels, "representative": representative,
        "eligible_hosts": eligible, "baseline": baseline, "unknown_baseline_hosts": unknown,
        "source_provenance": {
            "terminal": TERMINAL, "compact_git_blob": INPUT_BLOBS[SELECTION],
            "roster_git_blob": INPUT_BLOBS[ROSTER],
            "pointer": f"/{case}/{kind}/source", "offset": source["offset"],
            "class_index": source["class_index"], "anchor": source["anchor"], "anchor_index": anchor_i,
            "source_index": source_i, "graph_digest": logs[representative]["digest"],
            "label_sha256": digest(labels), "baseline_rows": baseline_rows,
        },
    }
    return frame, mapped, weights_checked


def write_new(path, data):
    assert path.parent == SCRATCH and len(data) <= 1 << 20
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert not any((SCRATCH / name).exists() for name in (ROSTER, "FREEZE_RECEIPT.json"))
    native = Native()
    before = native.sample()
    from lcl.verify import verify_certificate

    _, checker_id = read_bound(ROOT / "lcl/verify.py", CHECKER_BLOB)
    raw_roster, roster_id = read_bound(DOC / ROSTER, INPUT_BLOBS[ROSTER])
    raw_selected, selected_id = read_bound(DOC / SELECTION, INPUT_BLOBS[SELECTION])
    roster, selected = json.loads(raw_roster), json.loads(raw_selected)
    assert set(roster) == set(selected) == set("ABCDEF")
    report = {}
    for case, original in roster.items():
        logs = inspect_original(original)
        kinds = ("host_switch_R",) if case == "E" else ("class_no_C", "host_switch_R")
        frames, summaries = [], []
        for kind in kinds:
            frame, mapped, weights = freeze_frame(case, kind, selected[case][kind], original, logs, verify_certificate)
            frames.append(frame)
            summaries.append({
                "kind": kind, "representative": frame["representative"],
                "source_offset": frame["source_provenance"]["offset"],
                "known_hosts": frame["baseline"], "unreported_hosts": frame["unknown_baseline_hosts"],
                "eligible_hosts": frame["eligible_hosts"], "mapped_sources_checked": mapped,
                "differences_checked": weights,
            })
        assert len({(f["representative"], f["source_provenance"]["label_sha256"]) for f in frames}) == len(frames)
        original["frames"] = frames
        report[case] = {"target_digest": original["digest"], "logs": len(logs), "class_count": len(original["classes"]),
                        "rooted_maps": sum(len(c["mappings"]) for c in original["classes"]), "frames": summaries}
    assert sum(len(r["frames"]) for r in report.values()) == 11
    frozen = encode(roster, lf=True)
    write_new(SCRATCH / ROSTER, frozen)
    scope = list(report.values())
    frames = [f for r in scope for f in r["frames"]]
    receipt = {
        "status": "PASS", "scope": "Committed D392 compact operands only. Baseline Booleans are recorded observations, "
        "not independently replayed; no information is inferred for unreported host rows.",
        "terminal": TERMINAL, "inputs": {ROSTER: roster_id, SELECTION: selected_id},
        "checker": checker_id, "source": identity(Path(__file__).read_bytes()), "frozen": identity(frozen),
        "totals": {
            "originals": len(scope), "deletions": sum(r["logs"] for r in scope),
            "classes": sum(r["class_count"] for r in scope), "rooted_maps": sum(r["rooted_maps"] for r in scope),
            "frames": len(frames), "mapped_sources_checked": sum(f["mapped_sources_checked"] for f in frames),
            "differences_checked": sum(f["differences_checked"] for f in frames),
            "known_host_rows": sum(len(f["known_hosts"]) for f in frames),
            "unknown_host_rows": sum(len(f["unreported_hosts"]) for f in frames),
        },
        "cases": report, "native_before": before, "native_after_roster": native.sample(),
    }
    data = encode(receipt, lf=True)
    write_new(SCRATCH / "FREEZE_RECEIPT.json", data)
    print(json.dumps({
        "receipt": identity(data), "frozen": receipt["frozen"], "totals": receipt["totals"],
        "source": receipt["source"], "native_before": before, "native_after": native.sample(),
        "cases": report,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
