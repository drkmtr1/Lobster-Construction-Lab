"""Freeze named originals and admitted retained controls without search."""

from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))
from lcl.model import build_graph, graph_digest
from lcl.verify import verify_graph
from search import binding, LIMITS

HOLDOUTS = {
    "J": [[1, 0], [2], [1, 0], [], [2]],
    "K": [[3, 1], [], [0, 2], [1], [0]],
    "L": [[1], [2, 1], [0], [], [1, 2]],
    "M": [[0], [1, 0], [2], [0, 1], [], [2]],
    "N": [[2, 2], [0], [], [1, 1], [0, 2]],
    "O": [[1, 2], [], [0, 0], [3], [], [1]],
}
OLD = HERE.parent.parent / "D439_HIERARCHICAL_OWNERSHIP"
RAW = ROOT / "runs" / "d439-initial" / "receipts"
OLD_FREEZE_SHA = "6c0129da6988e9e0deebf00275dbd2a2eab94f6186def83a4f97270ef219359a"
OLD_RESULTS_SHA = "fdaa94ea282b94a3ffc3c2eec023a9b1db2966d40ef46c7a64d559bf7520e6d1"


def sha(data):
    return sha256(data).hexdigest()


def load_bound(path, digest):
    raw = path.read_bytes()
    if sha(raw) != digest:
        raise ValueError(f"literal byte identity differs: {path.name}")
    return json.loads(raw)


def with_retained(cases, attempts):
    frozen = load_bound(OLD / "FROZEN.json", OLD_FREEZE_SHA)
    table = load_bound(OLD / "RESULTS.json", OLD_RESULTS_SHA)["rows"]
    cases.update(frozen["cases"])
    groups = {}
    count = 0
    for identity, indexed in sorted(table.items()):
        if indexed["status"] != "FIRST_LIFT":
            continue
        record = load_bound(RAW / f"{identity}.json", indexed["raw_sha256"])
        old = frozen["attempts"][identity]
        case = cases[old["case"]]
        if (record["id"], record["original_digest"], record["base_digest"]) != (
            identity, graph_digest(case["original"]), graph_digest(old["base"])
        ):
            raise ValueError(f"retained actual topology differs: {identity}")
        count += 1
        key = (old["case"], old["root"])
        priority = (old["cap"], old["mode"] != "restricted", identity)
        if key not in groups or priority < groups[key][0]:
            groups[key] = (priority, old, record, indexed["raw_sha256"])
    if (count, len(groups)) != (145, 28):
        raise ValueError("retained corpus counts differ")
    for priority, old, record, digest in groups.values():
        start = record["nonseparable"] or record["lift"]
        if start["levels"] != record["lift"]["levels"]:
            raise ValueError("preceding map has different coarse levels")
        for mode in ("lex", "adaptive"):
            attempts[f"ret-{priority[2]}-{mode}"] = {
                **old, "mode": mode, "levels": start["levels"],
                "initial_owner": start["owner"], "retained_id": priority[2],
                "retained_receipt_sha256": digest,
                "start_kind": "adverse" if record["nonseparable"] else "success",
            }


def with_holdouts(cases, attempts):
    for case, profile in HOLDOUTS.items():
        original = build_graph(profile)
        neighbors = {v: set() for v in original["vertices"]}
        for u, v in original["edges"]:
            neighbors[u].add(v)
            neighbors[v].add(u)
        core = {v for v, ns in neighbors.items() if len(ns) > 1}
        leaves = {v: sorted(neighbors[v] - core) for v in sorted(core)}
        positive = sorted((-len(ls), v) for v, ls in leaves.items() if ls)
        maximum = positive[0]
        contrast = next((p for p in positive if p[0] > maximum[0]), positive[1])
        roots = {"maximum": maximum[1], "contrast": contrast[1]}
        cases[case] = {"original": original, "original_digest": graph_digest(original), "roots": roots}
        for kind, root in roots.items():
            keep = core | {ls[0] for v, ls in leaves.items() if v != root and len(ls) % 2}
            base = {
                "vertices": sorted(keep),
                "edges": [edge for edge in original["edges"] if all(v in keep for v in edge)],
            }
            removed = {v: [u for u in ls if u not in keep] for v, ls in leaves.items()}
            if not verify_graph(original)["valid"] or not verify_graph(base)["valid"]:
                raise ValueError(f"invalid named holdout or parity base: {case}")
            for cap in range(2, 7):
                for mode in ("lex", "adaptive"):
                    attempts[f"{case}-{kind}-c{cap}-{mode}"] = {
                        "case": case, "root": root, "base": base,
                        "base_digest": graph_digest(base), "removed": removed,
                        "cap": cap, "mode": mode,
                    }


def main(path):
    cases, attempts = {}, {}
    with_retained(cases, attempts)
    with_holdouts(cases, attempts)
    if len(cases) != 20 or len(attempts) != 176:
        raise ValueError("incorrect frozen roster size")
    if max(len(c["original"]["vertices"]) for c in cases.values()) > 20:
        raise ValueError("original exceeds the issued order limit")
    result = {"binding": binding(), "limits": LIMITS,
              "freeze_source_sha256": sha(HERE.read_bytes()),
              "retained_source": {"freeze_sha256": OLD_FREEZE_SHA, "results_sha256": OLD_RESULTS_SHA},
              "cases": cases, "attempts": attempts}
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main(sys.argv[1])
