"""Read-only literal audit of retained D325 certificates, without replaying search."""
from collections import Counter, deque
from hashlib import sha256
from pathlib import Path
import json
import sys


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT"
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_bound(path, digest=None, size=None):
    data = path.read_bytes()
    require(digest is None or sha256(data).hexdigest() == digest, f"digest {path}")
    require(size is None or len(data) == size, f"bytes {path}")
    return json.loads(data)


def witnesses(graph, item, counts, recovery=None):
    maximum = len(graph["original"]["vertices"]) - 1
    mapping = graph["reverse_map"]
    reversal = item["reversal"]
    require(set(mapping) == set(graph["original"]["vertices"]) and
            set(mapping.values()) == set(graph["reverse"]["vertices"]) == set(reversal) and
            len(mapping) == maximum + 1 and
            all(type(x) is int for x in reversal.values()), "exact frozen bijection and reverse alphabet")
    labels = {v: maximum - reversal[rev] for v, rev in mapping.items()}
    if labels != item["labels"]:
        require(recovery is not None, "unexpected label discrepancy outside original record")
        recovery["recovered_labels"] = labels
        recovery["predecessor_labels"] = item["labels"]
        counts["recovered_original_occurrences"] += 1
    for index, (name, placement) in enumerate((("original", labels), ("reverse", reversal))):
        require(verify_certificate(graph[name], placement, graph[name + "_digest"])["valid"],
                "unchanged original-target certificate verdict")
        weights = tuple(abs(placement[u] - placement[v]) for u, v in graph[name]["edges"])
        require(list(weights) == item["differences"][index] and
                sorted(weights) == list(range(1, maximum + 1)), "actual full difference inventory")
        counts["literal_instances"] += 1
        counts["literal_edge_differences"] += len(weights)
    return labels


def audit_flow(row, root, item, labels, counts):
    adjacency = {u: set() for u in labels}
    for u, v in row["original"]["edges"]:
        adjacency[u].add(v)
        adjacency[v].add(u)
    parent = {root: None}
    queue = deque([root])
    while queue:
        u = queue.popleft()
        for v in adjacency[u] - parent.keys():
            parent[v] = u
            queue.append(v)
    require(labels[root] == 0 and len(parent) == len(labels), "actual rooted compact host")
    del parent[root]
    inverse = {value: name for name, value in labels.items()}
    owners = {v: inverse[abs(labels[v] - labels[u])] for v, u in parent.items()}
    require(set(owners.values()) == set(parent), "literal exact owned resources")
    route_edges = Counter()
    for u, path in item["routes"].items():
        require(path[0] == u and path[-1] == owners[u] and
                len(path) == len(set(path)), "actual owner route endpoints")
        for v, w in zip(path, path[1:]):
            require(w in adjacency[v], "literal route adjacency")
            route_edges[v, w] += 1
    flow = {}
    kept = {}
    for v, u in parent.items():
        side = {v}
        stack = [v]
        while stack:
            w = stack.pop()
            for z in adjacency[w] - side - {u}:
                side.add(z)
                stack.append(z)
        exported = {owners[w] for w in side} - side
        imported = side - {owners[w] for w in side}
        flow[v] = len(exported)
        require(len(imported) == flow[v] == route_edges[u, v] == route_edges[v, u],
                "direct descendant, imported and strand counts")
        kept[v] = max(side, key=labels.__getitem__) not in imported
    require(parent == item["parent"] and owners == item["ownership"] and
            flow == item["flows"] and max(flow.values()) == item["max"] and
            kept == item["retained_local_maximum"], "literal recorded owner and cut values")
    counts["flows"] += 1


def signature(row, keep, root, maximum):
    a = keep[root]
    order = sorted(keep, key=keep.__getitem__)
    low = tuple(keep[v] for v in order if keep[v] <= 2 * a)
    high = {x - a: v for v, x in keep.items() if x > 2 * a}
    ownership = []
    for u, v in row["original"]["edges"]:
        if u not in keep or v not in keep:
            continue
        weight = abs(keep[u] - keep[v])
        if weight <= a:
            ownership.append(("L", weight))
        elif weight > maximum - a:
            ownership.append(("U", weight - maximum + a))
        else:
            ownership.append(("M", high[weight]))
    return a, order, low, ownership


def audit_selector(row, root, item, category, counts, recovery):
    orig = witnesses(row, item["original"], counts, recovery)
    target = witnesses(row["hosts"][root], item["augmented"], counts)
    leaf = item["pendant"]
    fresh = row["hosts"][root]["fresh"]
    require(leaf in row["hosts"][root]["leaves"], "selected actual pendant")
    before = {u: x for u, x in orig.items() if u != leaf}
    after = {u: x for u, x in target.items() if u not in (leaf, fresh)}
    old = signature(row, before, root, len(orig) - 1)
    new = signature(row, after, root, len(orig))
    require(old == new and 2 * old[0] <= len(orig) - 1, "exact normalized literal shared signature")
    a, order, _, _ = old
    high_order = [u for u in order if before[u] > 2 * a]
    steps = [after[u] - before[u] for u in high_order]
    geometry = item["geometry"]
    require(dict(zip(geometry["names"], geometry["retained"], strict=True)) == before,
            "actual retained coordinates agree with reconstructed certificate")
    tag = {"binary_without_zero_column": "Z", "nonzero_root_signature": "S",
           "signed_only_signature": "S"}.get(category, category)
    move = item["move"]
    require(geometry["pairs"][tag] == move and all(0 <= j <= len(high_order) for j in move),
            "recorded selector move and actual signature")
    require(all(after[u] == 2 * a + i + 1 + sum(j <= i for j in move)
                for i, u in enumerate(high_order)), "literal augmentation matches recorded gap move")
    if category in ("I", "Z", "binary_without_zero_column"):
        require(all(x in (0, 1) for x in steps), "literal binary decrement")
    if category == "I":
        require(steps == sorted(steps), "literal single-cut increment")
    if category == "nonzero_root_signature":
        require(a > 0, "literal nonzero root")
    if category in ("signed_only_signature", "binary_without_zero_column"):
        # Fixed retained names and order. For each binary string compare the actual
        # upper/middle/low edge equations, without calling any gap-column code.
        linear = []
        max_new = len(orig)
        for mask in range(1 << len(high_order)):
            bits = [(mask >> i) & 1 for i in range(len(high_order))]
            candidate = before | {u: before[u] + bit for u, bit in zip(high_order, bits)}
            if max(candidate.values()) > max_new or sorted(candidate, key=candidate.__getitem__) != order:
                continue
            if len(set(candidate.values())) != len(candidate):
                continue
            try:
                same = signature(row, candidate, root, max_new) == old
            except KeyError:
                same = False
            if same:
                linear.append(bits)
        if category == "signed_only_signature":
            require(not linear, "independent exact absence of binary step on retained signed-only witness")
        else:
            require(not any(bits == sorted(bits) for bits in linear),
                    "independent exact absence of a zero-column move on retained binary-only witness")
    counts["selectors"] += 1


def audit(data):
    frozen = read_bound(EVIDENCE / "ORIGINALS.json")
    archive_root = EVIDENCE / "science-001"
    totals = Counter()
    result = {}
    recoveries = []
    for row in frozen["rows"]:
        name = row["id"]
        case = archive_root / ("science-" + name)
        if not (case / "CASE.json").exists():
            continue
        readback = read_bound(case / "CASE.json")
        archive = read_bound(case / "archive.json", readback["archive"])
        receipt = read_bound(case / "receipt.json", archive["receipt"])
        records = {key: read_bound(case / key, bind["sha256"], bind["bytes"])
                   for key, bind in receipt["bindings"].items()}
        outcome = records["RESULT.json"]
        require(outcome["id"] == name and archive["stats"]["active"] == 0 and
                receipt["freeze"] == archive["freeze"] == records["admission.json"]["freeze"],
                "actual case binding and full native drain")
        counts = Counter()
        for root, facts in outcome["hosts"].items():
            groups = (("positives", facts["positives"].items()),
                      ("width_improvements", enumerate(facts["width_improvements"])),
                      ("contrasts", facts["contrasts"].items()))
            for section, entries in groups:
                for category, item in entries:
                    recovery = {"case": name, "host": root, "section": section,
                                "entry": category, "ordinal": item["ordinal"],
                                "raw_result_sha256": receipt["bindings"]["RESULT.json"]["sha256"]}
                    if "flow" in item:
                        labels = witnesses(row, item["original"], counts, recovery)
                        audit_flow(row, root, item["flow"], labels, counts)
                        if category in ("F1", "F2"):
                            require(item["flow"]["max"] <= int(category[1]),
                                    "literal bound of retained width witness")
                    else:
                        audit_selector(row, root, item, category, counts, recovery)
                    if "recovered_labels" in recovery:
                        recoveries.append(recovery)
        totals.update(counts)
        result[name] = {"status": outcome["status"], "counts": dict(counts)}
    data.update({"scope": "retained literal certificates and binding; no traversal replay",
                 "totals": dict(totals), "cases": result, "recovered_originals": recoveries})


if __name__ == "__main__":
    payload = {}
    audit(payload)
    print(json.dumps(payload, indent=2))
