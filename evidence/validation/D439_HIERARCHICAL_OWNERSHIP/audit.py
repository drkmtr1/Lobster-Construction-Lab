"""Independently check frozen D439 originals and retained attempt receipts.

This performs no candidate search and imports neither the explorer nor its
graph builder. It checks literal witnesses and exact rows in retained files.
"""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lcl.verify import verify_certificate, verify_graph


PROFILES = {
    "A": [[1], [], [2]],
    "B": [[2, 1], [0], [3]],
    "C": [[1], [1, 0], [2], []],
    "D": [[1, 0], [], [1, 2], [0], [1]],
    "E": [[2, 2], [1, 0], [2, 1]],
    "F": [[0, 0], [2], [], [1, 0], [0]],
    "G": [[1], [1], [1], [1]],
    "H": [[2, 0], [], [], [1, 1]],
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    def unique(pairs):
        result = dict(pairs)
        check(len(result) == len(pairs), f"{path}: duplicate JSON key")
        return result

    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def graph_hash(graph):
    verified = verify_graph(graph)
    check(verified["valid"], f"invalid named graph: {verified['errors']}")
    return verified["graph_digest"]


def neighborhoods(graph):
    adjacent = {v: set() for v in graph["vertices"]}
    for a, b in graph["edges"]:
        adjacent[a].add(b)
        adjacent[b].add(a)
    return adjacent


def rooted_graph(graph, root):
    near = neighborhoods(graph)
    parents, depth = {}, {root: 0}
    queue = [root]
    for above in queue:
        for child in sorted(near[above] - depth.keys()):
            parents[child] = above
            depth[child] = depth[above] + 1
            queue.append(child)
    return parents, depth


def freeze_scope(freeze):
    cases, attempts = freeze["cases"], freeze["attempts"]
    paths = {f"P{m:02}": m for m in range(4, 10)}
    check(cases.keys() == PROFILES.keys() | paths.keys(), "wrong frozen cases")
    expected = set()
    for case, row in cases.items():
        graph = row["original"]
        check(graph_hash(graph) == row["original_digest"], f"{case}: original digest mismatch")
        check(len(graph["vertices"]) <= 18, f"{case}: original exceeds order cap")
        near = neighborhoods(graph)
        leaves = {v for v, adj in near.items() if len(adj) == 1}
        core = near.keys() - leaves
        quotas = {v: sorted(near[v] & leaves) for v in core}
        if case in paths:
            m = paths[case]
            names = [f"v{i:02}" for i in range(m + 1)]
            check(graph == {"vertices": names, "edges": [list(e) for e in zip(names, names[1:])]},
                  f"{case}: path topology changed")
            roots = {"endpoint": names[0], "central": names[m // 2]}
        else:
            check(graph.get("profile") == PROFILES[case], f"{case}: wrong profile")
            positive = sorted((v for v in core if quotas[v]), key=lambda v: (-len(quotas[v]), v))
            maximum = positive[0]
            roots = {"maximum": maximum}
            if len(positive) > 1:
                roots["contrast"] = next((v for v in positive if len(quotas[v]) < len(quotas[maximum])),
                                         positive[1])
        check(roots == row["roots"], f"{case}: wrong root menu")
        for role, root in roots.items():
            keep = (set(graph["vertices"]) if case in paths else core | {
                names[0] for v, names in quotas.items() if v != root and len(names) % 2
            })
            removed = {} if case in paths else {
                v: [leaf for leaf in names if leaf not in keep] for v, names in quotas.items()
            }
            edges = {frozenset(e) for e in graph["edges"] if set(e) <= keep}
            for cap in range(2, 7):
                for mode in ("restricted", "unrestricted"):
                    key = f"{case}-{role}-c{cap}-{mode}"
                    expected.add(key)
                    attempt = attempts[key]
                    base = attempt["base"]
                    check((case, root, cap, mode) == tuple(attempt[k] for k in ("case", "root", "cap", "mode")),
                          f"{key}: bound attempt attributes differ")
                    check(set(base["vertices"]) == keep and {frozenset(e) for e in base["edges"]} == edges,
                          f"{key}: base is not the actual induced graph")
                    check(graph_hash(base) == attempt["base_digest"] and removed == attempt["removed"],
                          f"{key}: incorrect parity/identity log")
    check(attempts.keys() == expected and len(expected) <= 280, "wrong attempt identities or cardinality")


def inventory(base, labels, root, bound=None):
    check(labels.keys() == set(base["vertices"]), "wrong label names")
    check(labels[root] == 0 and all(type(v) is int and v > 0 for u, v in labels.items() if u != root),
          "wrong root or nonpositive coordinate")
    if bound is None:
        check(len(set(labels.values())) == len(labels), "lift repeated a label")
    else:
        check(max(labels.values()) <= bound, "coarse cap exceeded")
    edges = Counter(abs(labels[a] - labels[b]) for a, b in base["edges"])
    vertices = Counter(v for u, v in labels.items() if u != root)
    check(edges == vertices, "edge and vertex inventories differ")


def check_coarse(attempt, levels, depth):
    inventory(attempt["base"], levels, attempt["root"], attempt["cap"])
    if attempt["mode"] == "restricted":
        check(all(levels[v] >= 2 if d % 2 else levels[v] == 1 for v, d in depth.items() if d),
              "restricted bipartition violation")


def verify_owner(owner, levels, parent):
    check(owner.keys() == parent.keys() and set(owner.values()) == parent.keys(), "owner map is not bijective")
    for v, u in parent.items():
        check(levels[owner[v]] == abs(levels[v] - levels[u]), "coarse owner resource disagreement")


def row_rank(vectors):
    pivots = {}
    for coefficients in vectors:
        row = list(map(Fraction, coefficients))
        for i in range(len(row)):
            value = row[i]
            if not value:
                continue
            if i in pivots:
                row = [a - value * b for a, b in zip(row, pivots[i])]
            else:
                pivots[i] = [x / value for x in row]
                break
    return len(pivots)


def matrix(owner, levels, parent):
    names = sorted(parent)
    root = (levels.keys() - parent.keys()).pop()
    signed_rows = []
    for v in names:
        below = parent[v]
        sign = 1 if levels[v] > levels[below] else -1
        signed_rows.append([int(w == v) - int(w == below and w != root) - sign * int(owner[v] == w)
                            for w in names])
    return names, signed_rows


def assess_receipt(receipt, attempt, original):
    root = attempt["root"]
    check(receipt["original_digest"] == original["original_digest"] and
          receipt["base_digest"] == attempt["base_digest"], "receipt graph identity mismatch")
    check(receipt["native"]["memory"] == 512 * 1024**2 and receipt["native"]["active_process_limit"] == 1
          and receipt["native"]["user_cpu_100ns"] == 120 * 10_000_000
          and receipt["native"]["flags"] & 0x210A == 0x210A, "receipt native limits differ")
    parent, depth = rooted_graph(attempt["base"], root)
    coarse, adverse, positive = (receipt.get(field) for field in ("coarse", "nonseparable", "lift"))
    check((receipt["status"] == "FIRST_LIFT") == bool(positive), "lift status and record differ")
    if coarse:
        check_coarse(attempt, coarse, depth)
    if adverse:
        lv, own = adverse["levels"], adverse["owner"]
        check_coarse(attempt, lv, depth)
        verify_owner(own, lv, parent)
        a, b = adverse["equal_names"]
        check(a != b and lv[a] == lv[b], "nonseparation test was not an equal-level pair")
        names, signed_rows = matrix(own, lv, parent)
        ranks = row_rank(signed_rows)
        collision = [int(v == a) - int(v == b) for v in names]
        check(row_rank(signed_rows + [collision]) == ranks, "allegedly forced equality is outside row span")
        check(len(names) - ranks == adverse["dimension"], "nonseparable kernel dimension differs")
    if positive:
        lv, own, h = positive["levels"], positive["owner"], positive["labels"]
        check_coarse(attempt, lv, depth)
        verify_owner(own, lv, parent)
        inventory(attempt["base"], h, root)
        names, signed_rows = matrix(own, lv, parent)
        check(len(names) - row_rank(signed_rows) == positive["dimension"], "lifted kernel dimension differs")
        check(all(h[u] < h[v] for u in h for v in h if lv[u] < lv[v]), "unequal-level order was reversed")
        for name, prior in parent.items():
            sign = 1 if lv[name] > lv[prior] else -1
            check(h[name] - h[prior] == sign * h[own[name]], "signed lifted ownership differs")
        hi, lo = max(h.values()), min(x for x in h.values() if x > 0)
        check((hi, lo, Fraction(hi, lo)) ==
              (positive["height"], positive["minimum"], Fraction(positive["ratio"])), "ratio or height differs")
        weighted = sum(Fraction((len(vs) // 2) * hi, h[v])
                       for v, vs in attempt["removed"].items() if v != root)
        check(Fraction(positive["weighted_reciprocal_height"]) == weighted and
              Fraction(positive["sum_reciprocal_height"]) == sum(Fraction(hi, h[v]) for v in parent),
              "reciprocal-height metrics differ")
        d300_height = (2 * hi * (ceil(weighted / hi) + 2) if weighted else hi)
        check(positive["d300_sufficient_height"] == d300_height, "D300 capacity differs")
        labels = positive["original_labels"]
        original_edges = len(original["original"]["edges"])
        extra = sum(len(vs) for v, vs in attempt["removed"].items() if v != root)
        expected = (hi <= original_edges and
                    (not extra or hi + Fraction(hi, lo) * (2 * len(parent) + 2 * extra + 1) <= original_edges))
        check(expected == (labels is not None), "declared completion screen differs")
        if labels is not None:
            scale = original_edges // hi if extra else 1
            check(all(labels[v] == h[v] * scale for v in h), "original changed a retained scaled coordinate")
            check(verify_certificate(original["original"], labels, original["original_digest"])["valid"],
                  "unchanged checker rejects original")
    return bool(coarse), bool(adverse), bool(positive), bool(positive and positive["original_labels"])


def audit(frozen_path, results):
    freeze = load(frozen_path)
    freeze_scope(freeze)
    files = {path.stem: path for path in Path(results).glob("*.json")}
    check(files.keys() <= freeze["attempts"].keys(), "unknown attempt receipt")
    totals = Counter()
    stats = Counter()
    for key, path in sorted(files.items()):
        try:
            row = load(path)
            check(row["id"] == key, "attempt ID mismatch")
            for field, maximum in (("events", 50_000), ("kernels", 256), ("cpu_seconds", 120),
                                   ("elapsed_seconds", 300)):
                check(0 <= row[field] <= maximum, f"{field}: limit exceeded")
                totals[field] += row[field]
            totals["raw_bytes"] += path.stat().st_size
            status = row["status"]
            check(status in {"FIRST_LIFT", "EXHAUSTED", "INCOMPLETE"}, "worker failure was not cleared")
            stats[status] += 1
            if status == "INCOMPLETE":
                reason = row["limit"]
                check(reason in {"elapsed", "cpu", "events", "kernels", "memory"}, "unrecognized stop")
                if reason in {"events", "kernels"}:
                    check(row[reason] == {"events": 50_000, "kernels": 256}[reason], "incorrect cap stop")
            if status == "INCOMPLETE" and row.get("charges") == "conservative reservation":
                check(row["limit"] == "elapsed" and row["events"] == 50_000 and
                      row["kernels"] == 256 and row["cpu_seconds"] == 120, "bad timeout charge")
                continue
            attempt = freeze["attempts"][key]
            validated = assess_receipt(row, attempt, freeze["cases"][attempt["case"]])
            for field, hit in zip(("coarse", "nonseparable", "lift", "original"), validated):
                stats[field] += hit
        except (ValueError, KeyError, ArithmeticError) as exc:
            raise ValueError(f"{key}: {exc}") from exc
    for field, maximum in (("events", 14_000_000), ("kernels", 71_680), ("cpu_seconds", 33_600),
                           ("elapsed_seconds", 84_000), ("raw_bytes", 256 * 1024**2)):
        check(totals[field] <= maximum, f"aggregate {field}: limit exceeded")
    return {"frozen_sha256": sha256(Path(frozen_path).read_bytes()).hexdigest(),
            "registered_attempts": len(freeze["attempts"]), "receipts": len(files),
            "no_receipt": sorted(freeze["attempts"].keys() - files.keys()),
            "literal_witness_totals": dict(stats), "observed_totals": dict(totals),
            "evidence": "PROVISIONAL; retained operand checks and scope tally without research replay"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frozen", required=True)
    parser.add_argument("--results", required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.frozen, args.results), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
