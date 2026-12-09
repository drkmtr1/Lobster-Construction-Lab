"""Read-only independent audit of frozen identities and retained D440 records."""

import argparse
from collections import Counter, defaultdict, deque
from fractions import Fraction
from hashlib import sha256
import json
from math import ceil, prod
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate, verify_graph

PROFILES = {
    "J": [[1, 0], [2], [1, 0], [], [2]],
    "K": [[3, 1], [], [0, 2], [1], [0]],
    "L": [[1], [2, 1], [0], [], [1, 2]],
    "M": [[0], [1, 0], [2], [0, 1], [], [2]],
    "N": [[2, 2], [0], [], [1, 1], [0, 2]],
    "O": [[1, 2], [], [0, 0], [3], [], [1]],
}
LIMIT = {"events": 200_000, "matrix": 2_048, "sources": 4_096, "pairs": 20_000}
D439_FREEZE_SHA = "6c0129da6988e9e0deebf00275dbd2a2eab94f6186def83a4f97270ef219359a"
ANCESTOR = ROOT / "evidence/validation/D439_HIERARCHICAL_OWNERSHIP"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    data = path.read_bytes()

    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), f"{path}: duplicate JSON key")
        return result

    return json.loads(data, object_pairs_hook=unique), sha256(data).hexdigest()


def verify_identity(graph, digest):
    result = verify_graph(graph)
    require(result["valid"] and result["graph_digest"] == digest, "actual named graph identity changed")


def adjacent(graph):
    neighbors = {v: set() for v in graph["vertices"]}
    for a, b in graph["edges"]:
        neighbors[a].add(b)
        neighbors[b].add(a)
    return neighbors


def rooted(graph, root):
    neighbors = adjacent(graph)
    require(root in neighbors, "root is absent")
    growth = deque([root])
    parent = {}
    while growth:
        above = growth.popleft()
        for below in sorted(neighbors[above] - parent.keys() - {root}):
            parent[below] = above
            growth.append(below)
    require(set(parent) | {root} == set(neighbors), "root does not reach entire frozen tree")
    return parent


def parity_data(original, root):
    neighbors = adjacent(original)
    leaves = {v for v in neighbors if len(neighbors[v]) == 1}
    core = set(neighbors) - leaves
    quota = {v: sorted(neighbors[v] & leaves) for v in core}
    retained = core | {q[0] for v, q in quota.items() if v != root and len(q) % 2}
    removed = {v: [x for x in q if x not in retained] for v, q in quota.items()}
    edges = {frozenset(e) for e in original["edges"] if set(e) <= retained}
    return quota, retained, removed, edges


def prior_receipts(raw_dir):
    frozen, digest = read(ANCESTOR / "FROZEN.json")
    require(digest == D439_FREEZE_SHA, "D439 published freeze differs")
    published, _ = read(ANCESTOR / "RESULTS.json")
    require(published["freeze_sha256"] == digest, "D439 registered result/freeze binding differs")
    selected = {}
    count = 0
    for name, row in published["rows"].items():
        if row["status"] != "FIRST_LIFT":
            continue
        count += 1
        path = raw_dir / (name + ".json")
        receipt, source_hash = read(path)
        require(source_hash == row["raw_sha256"] and path.stat().st_size == row["raw_bytes"],
                f"changed D439 raw receipt {name}")
        attempt = frozen["attempts"][name]
        original = frozen["cases"][attempt["case"]]
        require(receipt["id"] == name and receipt["base_digest"] == attempt["base_digest"]
                and receipt["original_digest"] == original["original_digest"] and receipt["lift"],
                f"wrong D439 retained identity {name}")
        key = attempt["case"], attempt["root"]
        order = attempt["cap"], int(attempt["mode"] != "restricted"), name
        if key not in selected or order < selected[key][0]:
            selected[key] = order, receipt, attempt, source_hash
    require(count == 145 and len(selected) == 28, "wrong D439 retained input cardinality")
    return frozen, selected


def freeze_scope(freeze, raw_dir):
    earlier, selected = prior_receipts(raw_dir)
    cases, attempts = freeze["cases"], freeze["attempts"]
    require(cases.keys() == earlier["cases"].keys() | PROFILES.keys(), "wrong registered original identities")
    expected = {}
    for name, row in cases.items():
        graph = row["original"]
        verify_identity(graph, row["original_digest"])
        require(len(graph["vertices"]) <= 20, "original order exceeds the issued bound")
        if name in PROFILES:
            require(graph.get("profile") == PROFILES[name], f"{name}: changed holdout profile")
            quota, *_ = parity_data(graph, None)
            positive = sorted((v for v in quota if quota[v]), key=lambda v: (-len(quota[v]), v))
            first = positive[0]
            contrast = next((v for v in positive if len(quota[v]) < len(quota[first])), positive[1])
            for root in (first, contrast):
                for cap in range(2, 7):
                    expected[name, root, cap] = None
        else:
            original = earlier["cases"][name]
            require((graph, row["original_digest"]) == (original["original"], original["original_digest"]),
                    f"{name}: changed retained original")
            for key, control in selected.items():
                if key[0] == name:
                    expected[key + (control[2]["cap"],)] = control
    all_keys = Counter()
    for identity, attempt in attempts.items():
        name, root, cap, mode = (attempt[k] for k in ("case", "root", "cap", "mode"))
        key = name, root, cap
        require(key in expected and mode in {"lex", "adaptive"}, f"{identity}: unfrozen attempt geometry")
        all_keys[key, mode] += 1
        base = attempt["base"]
        verify_identity(base, attempt["base_digest"])
        if expected[key] is None:
            _, retained, removed, edges = parity_data(cases[name]["original"], root)
            require(set(base["vertices"]) == retained and {frozenset(e) for e in base["edges"]} == edges
                    and attempt["removed"] == removed,
                    f"{identity}: changed holdout parity base or removed-name inventory")
            require(all(k not in attempt for k in ("retained_id", "levels", "initial_owner")),
                    f"{identity}: target-derived holdout geometry")
        else:
            (old_cap, _, old_name), receipt, old, digest = expected[key]
            lifted = receipt["lift"]
            initial = receipt.get("nonseparable") or lifted
            require(initial["levels"] == lifted["levels"], f"{old_name}: retained adverse geometry differs")
            require((cap, base, attempt["base_digest"], attempt["removed"]) ==
                    (old_cap, old["base"], old["base_digest"], old["removed"]),
                    f"{identity}: retained named parity operand or root differs")
            require((attempt["retained_id"], attempt["retained_receipt_sha256"], attempt["levels"],
                     attempt["initial_owner"]) == (old_name, digest, lifted["levels"], initial["owner"]),
                    f"{identity}: retained retained selection, geometry or byte identity differs")
    require(all_keys == Counter((key, mode) for key in expected for mode in ("lex", "adaptive"))
            and len(attempts) == 176, "matched roster missing, duplicated or exceeds allocation")
    return expected


def row_basis(vectors):
    """Explicit current-row rational elimination, independent of search arithmetic."""
    pivots = {}
    for vector in vectors:
        row = list(map(Fraction, vector))
        for i in range(len(row)):
            x = row[i]
            if not x:
                continue
            if i not in pivots:
                pivots[i] = [entry / x for entry in row]
                break
            row = [a - x * b for a, b in zip(row, pivots[i], strict=True)]
    return pivots


def rank(vectors):
    return len(row_basis(vectors))


def determinant(mat):
    """Signed determinant by rational row subtraction."""
    a = [list(map(Fraction, row)) for row in mat]
    result = Fraction(1)
    for i in range(len(a)):
        j = next((j for j in range(i, len(a)) if a[j][i]), None)
        if j is None:
            return 0
        if j != i:
            a[i], a[j] = a[j], a[i]
            result = -result
        result *= a[i][i]
        for j in range(i + 1, len(a)):
            ratio = a[j][i] / a[i][i]
            a[j] = [x - ratio * y for x, y in zip(a[j], a[i], strict=True)]
    require(result.denominator == 1, "integer matrix has nonintegral determinant")
    return result.numerator


def owned_forms(parent, root, levels, owner, cap):
    names = sorted(parent)
    require(levels.keys() == set(names) | {root} and levels[root] == 0
            and all(type(levels[x]) is int and 1 <= levels[x] <= cap for x in names),
            "wrong coarse coordinate and cap")
    require(owner.keys() == parent.keys() and set(owner.values()) == parent.keys(),
            "owner is not a literal bijection")
    forms = {}
    for child, prior in sorted(parent.items()):
        low, high = sorted((child, prior), key=levels.__getitem__)
        require(levels[high] - levels[low] == levels[owner[child]], "coarse owner weight differs")
        require(low != root or owner[child] == child, "root edge not self-owned")
        forms[child] = (high, low, owner[child])
    return names, forms


def direct_rows(names, forms):
    return [[int(v == high) - int(v == low) - int(v == owner) for v in names]
            for high, low, owner in forms.values()]


def reconstruct_expansions(root, levels, forms, definitions, sources):
    higher = {high for high, low, _ in forms.values() if low != root}
    require(definitions.keys() == higher and sources == sorted(set(levels) - higher - {root}),
            "source list/defining edge partition differs")
    coordinates = {}
    for v in sorted(set(levels) - {root}, key=lambda v: (levels[v], v)):
        if v in higher:
            host, low, owner = forms[definitions[v]]
            require(host == v and low != root and low in coordinates and owner in coordinates,
                    "defining equation is not an actual lower-side ownership row")
            coordinates[v] = [x + y for x, y in zip(coordinates[low], coordinates[owner], strict=True)]
        else:
            coordinates[v] = [int(u == v) for u in sources]
        require(sum(coordinates[v]) <= levels[v]
                and sum(x * levels[u] for x, u in zip(coordinates[v], sources, strict=True)) == levels[v],
                "expanded integer row fails coarse coordinate or degree bound")
    rows = {}
    for edge, (host, low, owner) in forms.items():
        if low != root and definitions[host] != edge:
            rows[edge] = [v - a - b for v, a, b in zip(
                coordinates[host], coordinates[low], coordinates[owner], strict=True)]
    return coordinates, rows


def verify_minor_bound(candidate, expected_rows):
    sources = candidate["sources"]
    surplus = candidate["surplus"]
    actual_rows = {row["edge"]: row["coefficients"] for row in surplus}
    require(actual_rows == expected_rows and len(surplus) == len(expected_rows),
            "literal reduced surplus rows differ")
    require(all(sum(abs(x) for x in row) <= 2 * max(candidate["levels"].values())
                for row in actual_rows.values()), "surplus norm exceeds the proved bound")
    rows = [row["coefficients"] for row in surplus]
    indices = candidate["independent"]
    selected = [rows[i] for i in indices]
    pivots = candidate["pivots"]
    signs = candidate["row_signs"]
    require(len(selected) == len(pivots) == len(signs) == rank(rows)
            and len(set(indices)) == len(indices) and len(set(pivots)) == len(pivots)
            and all(type(i) is int and 0 <= i < len(rows) for i in indices)
            and all(type(i) is int and 0 <= i < len(sources) for i in pivots)
            and all(type(s) is int and abs(s) == 1 for s in signs),
            "invalid selected rows, pivot columns or row signs")
    minor = abs(determinant([[row[j] for j in pivots] for row in selected]))
    require(minor != 0 and minor == candidate["pivot_determinant"], "pivot determinant differs")
    exceptions = {}
    for j, name in enumerate(sources):
        column = [s * row[j] for s, row in zip(signs, selected, strict=True) if row[j]]
        good = (len(column) <= 2 and all(abs(v) == 1 for v in column)
                and (len(column) < 2 or sum(column) == 0))
        if not good:
            exceptions[name] = sum(abs(v) for v in column)
    observed = candidate["exceptions"]
    require({row["column"]: row["norm"] for row in observed} == exceptions
            and len(observed) == len(exceptions), "signed column classes or actual exceptional norms differ")
    bound = prod(max(1, v) for v in exceptions.values())
    require(candidate["minor_bound"] == bound and minor <= bound, "bad determinant-bound claim")
    basis = candidate["basis"]
    require(len(basis) == rank(basis) == len(sources) - len(selected)
            and all(len(v) == len(sources) for v in basis)
            and all(type(z) is int and abs(z) <= bound for v in basis for z in v)
            and all(sum(x * y for x, y in zip(v, row, strict=True)) == 0
                    for v in basis for row in rows), "reported integer basis is incomplete or not in the kernel")
    return bound


def literal_collisions(names, forms, levels):
    rows = direct_rows(names, forms)
    pivots = row_basis(rows)
    result = set()
    for i, first in enumerate(names):
        for anchor in names[:i]:
            if levels[first] == levels[anchor]:
                residual = [int(v == first) - int(v == anchor) for v in names]
                for j, row in sorted(pivots.items()):
                    if residual[j]:
                        residual = [a - residual[j] * b for a, b in zip(residual, row, strict=True)]
                if not any(residual):
                    result.add(frozenset((first, anchor)))
    return result


def inventory(base, root, h, forms):
    require(h.keys() == set(base["vertices"]) and h[root] == 0
            and all(type(x) is int and x > 0 for v, x in h.items() if v != root),
            "lift does not have the required named positive integer coordinates")
    require(len(set(h.values())) == len(h), "lift repeats a coordinate")
    weights = Counter(abs(h[u] - h[v]) for u, v in base["edges"])
    require(weights == Counter(x for v, x in h.items() if v != root), "lift inventories differ")
    require(all(h[high] - h[low] == h[w] for high, low, w in forms.values()),
            "actual signed owner equations differ")


def capacity(attempt, original, h, certificate):
    height = max(h.values())
    minimum = min(x for x in h.values() if x)
    loads = sum(Fraction(len(ls) // 2, h[v]) for v, ls in attempt["removed"].items()
                if v != attempt["root"])
    threshold = 2 * height * (ceil(loads) + 2) if loads else height
    if certificate is not None:
        m = len(original["original"]["edges"])
        require(height <= m and all(certificate.get(v) == x for v, x in h.items()),
                "claimed unscaled completion changed a retained label or exceeds capacity")
        require(verify_certificate(original["original"], certificate, original["original_digest"])["valid"],
                "unchanged original-target checker rejects claimed completion")
        for v, removed in attempt["removed"].items():
            if v == attempt["root"]:
                continue
            values = {certificate[x] for x in removed}
            require({h[v] - x for x in values} == values, "nonroot removed labels do not form actual host pairs")
    return height, minimum, loads, threshold


def metrics(attempt, original, labels, result, certificate=None):
    h, p, loads, threshold = capacity(attempt, original, labels, certificate)
    E = sum(len(names) for host, names in attempt["removed"].items() if host != attempt["root"])
    require((result["height"], result["minimum"], Fraction(result["ratio"]),
             Fraction(result["weighted_reciprocal_height"]), Fraction(result["reciprocal_load"]),
             result["d300_sufficient_height"], result["reservoir_sufficient_height"],
             Fraction(result["sum_reciprocal_height"])) ==
            (h, p, Fraction(h, p), h * loads, loads, threshold,
             ceil(h + Fraction(h, p) * (2 * (len(labels) - 1) + 2 * E + 1)) if E else h,
             sum(Fraction(h, x) for x in labels.values() if x)), "attained numerical budget metrics differ")


def candidate_audit(candidate, attempt, original, parent, coarse):
    levels, owner = candidate["levels"], candidate["owner"]
    root = attempt["root"]
    names, forms = owned_forms(parent, root, levels, owner, attempt["cap"])
    expansions, surplus = reconstruct_expansions(root, levels, forms, candidate["definitions"],
                                                 candidate["sources"])
    require(candidate["forms"] == expansions, "published additive coordinate forms differ")
    bound = verify_minor_bound(candidate, surplus)
    selected = candidate["pivots"]
    free = candidate["free_indices"]
    require(free == [i for i in range(len(candidate["sources"])) if i not in selected],
            "published Cramer free columns differ")
    for index, vector in zip(free, candidate["basis"], strict=True):
        require(all(vector[j] == candidate["pivot_determinant"] * int(j == index) for j in free),
                "Cramer vector does not use the claimed free-coordinate normalization")
    collisions = [frozenset(pair) for pair in candidate["collisions"]]
    require(set(collisions) == literal_collisions(names, forms, levels)
            and len(set(collisions)) == len(collisions), "exact collision list differs")
    i = candidate["provenance"]["coarse_index"]
    require(type(i) is int and 0 <= i < len(coarse) and coarse[i]["levels"] == levels,
            "candidate did not come from its actual logged coarse vector")
    origin = candidate["provenance"]["origin"]
    swaps = candidate["provenance"]["swaps"]
    require(origin in {"lex_initial", "retained_control", "lex", "adaptive"}, "unknown owner provenance")
    require((origin == "adaptive") == bool(swaps) and len(swaps) <= 2, "wrong exchange depth/origin")
    if origin == "adaptive":
        require(attempt["mode"] == "adaptive", "lex candidate claims exchanges")
        current = coarse[i]["initial_owner"].copy()
        for a, b in swaps:
            require(a != b and parent[a] != root != parent[b] and levels[current[a]] == levels[current[b]],
                    "retained actual swap changes class or root ownership")
            current[a], current[b] = current[b], current[a]
        require(current == owner, "retained exchange trail does not reconstruct published owner")
    elif origin in {"lex_initial", "retained_control"}:
        require(owner == coarse[i]["initial_owner"], "retained control owner differs")
    if collisions:
        require("labels" not in candidate, "nonseparable candidate claims a lift")
        return forms
    labels, theorem = candidate["labels"], candidate["theorem_lift"]
    inventory(attempt["base"], root, labels, forms)
    inventory(attempt["base"], root, theorem["labels"], forms)
    metrics(attempt, original, labels, candidate)
    metrics(attempt, original, theorem["labels"], theorem)
    pairs = (len(names) * (len(names) - 1)) // 2
    coefficients = theorem["coefficients"]
    require(theorem["Q"] == pairs and theorem["scale"] == 2 * pairs * bound + 1
            and len(coefficients) == len(candidate["basis"])
            and all(type(x) is int and x >= 0 for x in coefficients) and sum(coefficients) <= pairs,
            "bounded affine perturbation certificate differs")
    y = [theorem["scale"] * levels[u] + sum(x * v[j] for x, v in zip(
        coefficients, candidate["basis"], strict=True)) for j, u in enumerate(candidate["sources"])]
    require(all(theorem["labels"][v] == sum(a * b for a, b in zip(expansions[v], y, strict=True))
                for v in names), "bounded affine perturbation does not reproduce the actual lift")
    require(theorem["height"] <= (3 * pairs * bound + 1) * max(levels.values())
            and theorem["minimum"] >= pairs * bound + 1 and
            Fraction(theorem["ratio"]) < 3 * max(levels.values()), "proved height/ratio guard failed")
    return forms


def coarse_audit(coarse, attempt, parent, status):
    retained = "levels" in attempt
    require(len(coarse) <= (1 if retained else 32), "too many entered coarse vectors")
    vectors = set()
    for entry in coarse:
        key = tuple(sorted(entry["levels"].items()))
        require(key not in vectors and (not retained or entry["levels"] == attempt["levels"]),
                "repeated or altered frozen coarse vector")
        vectors.add(key)
        cap = 256 if retained else 32
        require(entry["subcap"] == cap and
                0 <= entry["separating"] <= entry["maps"] == sum(entry["depth_counts"]) <= cap
                and len(entry["depth_counts"]) == 3 and all(
                    type(n) is int and n >= 0 for n in entry["depth_counts"]), "owner menu exceeds its bound")
        if attempt["mode"] == "lex":
            require(entry["depth_counts"][1:] == [0, 0], "lex menu entered an adaptive depth")
            require(entry["scope"] in ("lex_exhausted", "lex_subcap", "started"), "unknown lex scope")
        else:
            require(entry["depth_counts"][0] <= 1 and
                    entry["depth_counts"][1] <= (cap - 1) // 2 and
                    entry["scope"] in ("adaptive_subcap", "adaptive_beam_finished", "started"),
                    "adaptive owner menu exceeds first-hop or depth-two scope")
        if entry["scope"].endswith("subcap"):
            require(entry["maps"] == cap, "subcap disposition does not debit the menu")
        if entry["scope"] == "started":
            require(status == "INCOMPLETE", "owner task left started in a completed menu")
        if "initial_owner" in entry:
            owned_forms(parent, attempt["root"], entry["levels"], entry["initial_owner"], attempt["cap"])
            if retained:
                expected = attempt["initial_owner"]
            else:
                expected = {child: child for child in parent if parent[child] == attempt["root"]}
                other = sorted(set(parent) - set(expected))
                for source_class in range(1, attempt["cap"] + 1):
                    edges = [v for v in other
                             if abs(entry["levels"][v] - entry["levels"][parent[v]]) == source_class]
                    stock = [v for v in other if entry["levels"][v] == source_class]
                    expected.update(zip(edges, stock, strict=True))
            require(entry["initial_owner"] == expected, "changed retained or deterministic initial map")


def compact_audit(row, attempt, original, forms_by_index):
    positive = row["compact_certificate"]
    sources = pairs = 0
    allocation = row["promising"]
    compact_status = {"started", "unentered_after_positive", "positive", "source_exhausted",
                      "source_slice", "global_interruption"}
    for i, candidate in enumerate(allocation):
        info = candidate.get("compact")
        if info is None:
            require(row["status"] == "INCOMPLETE", "missing compact phase in complete result")
            continue
        if info["status"] == "unentered_after_positive":
            require(positive is not None and i > positive["candidate_index"]
                    and "source_trials" not in info and "pair_trials" not in info,
                    "phase reported unused without an earlier compact positive")
            continue
        require(info["status"] in compact_status and
                0 <= info["source_trials"] <= info["source_slice"] <= LIMIT["sources"] and
                0 <= info["pair_trials"] <= LIMIT["pairs"], "compact slice, counter or shape differs")
        sources += info["source_trials"]
        pairs += info["pair_trials"]
        if info["status"] in {"source_slice", "global_interruption"}:
            require(row["status"] == "INCOMPLETE", "exhausted or interrupted slice reported as full scope")
        if "first_compact_seed" in info:
            seed = info["first_compact_seed"]
            inventory(attempt["base"], attempt["root"], seed, forms_by_index[i])
            require(max(seed.values()) <= len(original["original"]["edges"]), "compact seed exceeds original size")
    require(sources == row["sources"] and pairs == row["pairs"], "compact subledger does not sum to attempt")
    if positive is None:
        require(all(x.get("compact", {}).get("status") != "positive" for x in allocation),
                "unsubstantiated compact positive")
        return
    index = positive["candidate_index"]
    candidate = allocation[index]
    seed = positive["seed"]
    require(candidate["compact"]["status"] == "positive" and
            sum(x.get("compact", {}).get("status") == "positive" for x in allocation) == 1,
            "first compact success scope differs")
    if positive["source_kind"] == "attained":
        require(seed == candidate["labels"] and "free_values" not in positive,
                "claimed attained seed was changed")
    else:
        values = [seed[candidate["sources"][j]] for j in candidate["free_indices"]]
        require(positive["source_kind"] == "enumerated" and positive["free_values"] == values,
                "enumerated original-scale free values differ")
    inventory(attempt["base"], attempt["root"], seed, forms_by_index[index])
    capacity(attempt, original, seed, positive["original_labels"])
    consumed = set()
    for placement in positive["pair_placement"]:
        v = placement["host"]
        a, b = placement["names"]
        x, y = placement["values"]
        claims = positive["original_labels"]
        require(v != attempt["root"] and a != b and a in attempt["removed"][v] and b in attempt["removed"][v]
                and not ({a, b} & consumed) and x < y and x + y == seed[v]
                and x == claims[a] and y == claims[b], "literal equal-sum pair placement differs")
        consumed.update((a, b))
    require(consumed == {v for host, group in attempt["removed"].items()
                         if host != attempt["root"] for v in group}, "physical pair inventory is incomplete")


def read_receipt(path, attempt, original):
    row, _ = read(path)
    require(row["id"] == path.stem and row["allocation"] == "I"
            and row["base_digest"] == attempt["base_digest"]
            and row["original_digest"] == original["original_digest"], "attempt/admission/graph identity differs")
    require(row["status"] in {"INCOMPLETE", "MENU_COMPLETE"} and 0 <= row["cpu_seconds"] <= 120
            and 0 <= row["elapsed_seconds"] <= 300 and 0 < path.stat().st_size <= 256 * 1024,
            "uncleared failure or time/output limit mismatch")
    require(all(type(row[k]) is int and 0 <= row[k] <= limit for k, limit in LIMIT.items())
            and row["matrix"] + row["sources"] + row["pairs"] <= row["events"],
            "counter limits or overlapping debit differ")
    if row["status"] == "INCOMPLETE":
        reason = row["limit"]
        require(reason in set(LIMIT) | {"elapsed", "cpu", "memory", "output", "compact_source_slice"},
                "unknown incomplete reason")
        if reason in LIMIT:
            require(row[reason] == LIMIT[reason], "reported sole counter stop not reached")
    else:
        require(row["limit"] is None, "whole local menu still reports a stop reason")
    if row.get("charges") == "conservative reservation":
        require(row["status"] == "INCOMPLETE" and row["limit"] == "elapsed"
                and row["cpu_seconds"] == 120 and all(row[k] == v for k, v in LIMIT.items()),
                "interrupted unrecoverable receipt charged nonconservatively")
        return row
    native = row["native"]
    require(native["memory"] == 512 * 1024**2 and native["user_cpu_100ns"] == 120 * 10_000_000
            and native["active_process_limit"] == 1 and native["flags"] & 0x210A == 0x210A,
            "native qualification readback changed")
    if "coarse" not in row:
        require(row["status"] == "INCOMPLETE" and row["limit"] in {"output", "memory"},
                "scientific receipt discarded coarse scope without an explained disruption")
        return row
    parent = rooted(attempt["base"], attempt["root"])
    coarse_audit(row["coarse"], attempt, parent, row["status"])
    require(sum(entry["maps"] for entry in row["coarse"]) <= row["matrix"] and
            row["matrix"] <= sum(entry["maps"] for entry in row["coarse"]) + 1,
            "matrix accounting differs from receipts")
    if row["status"] == "MENU_COMPLETE":
        require(row["coarse_scope"] in {"frozen_retained", "coarse_exhausted", "coarse_cap"},
                "completed result retained mutable coarse scope")
    for key in ("first_nonseparable", "retained_control"):
        if row[key] is not None:
            candidate_audit(row[key], attempt, original, parent, row["coarse"])
    require(len(row["promising"]) <= 4 and all(not x["collisions"] for x in row["promising"]),
            "compact phase not confined to four separable maps")
    scores = [(x["minor_bound"], x["height"], x["d300_sufficient_height"],
               Fraction(x["weighted_reciprocal_height"]), tuple(sorted(x["levels"].items())),
               tuple(sorted(x["owner"].items()))) for x in row["promising"]]
    require(scores == sorted(scores) and len(set(scores)) == len(scores),
            "published compact selection scores are repeated or out of order")
    forms = [candidate_audit(x, attempt, original, parent, row["coarse"]) for x in row["promising"]]
    compact_audit(row, attempt, original, forms)
    return row


def audit(frozen_path, raw_dir, prior_dir):
    frozen, freeze_sha = read(frozen_path)
    freeze_scope(frozen, prior_dir)
    attempts = frozen["attempts"]
    paths = {p.stem: p for p in raw_dir.glob("*.json")}
    require(paths.keys() == attempts.keys(), "science receipt missing or extra")
    table = defaultdict(Counter)
    totals = Counter()
    matches = defaultdict(dict)
    eligible = set()
    limits = Counter()
    for identity, path in sorted(paths.items()):
        attempt = attempts[identity]
        result = read_receipt(path, attempt, frozen["cases"][attempt["case"]])
        paired = attempt["case"], attempt["root"], attempt["cap"]
        matches[paired][attempt["mode"]] = result
        lane = ("retained" if "levels" in attempt else "holdout") + "/" + attempt["mode"]
        table[lane]["attempts"] += 1
        table[lane][result["status"]] += 1
        if result["limit"] is not None:
            limits[result["limit"]] += 1
        if any(x["separating"] for x in result.get("coarse", [])):
            table[lane]["separable"] += 1
        if result.get("compact_certificate"):
            eligible.add(attempt["case"])
            table[lane]["compact_positive"] += 1
        table[lane]["coarse_vectors"] += len(result.get("coarse", []))
        table[lane]["matrix"] += result["matrix"]
        for key in (*LIMIT, "cpu_seconds", "elapsed_seconds"):
            totals[key] += result[key]
        totals["bytes"] += path.stat().st_size
    require(all(totals[k] <= v * len(attempts) for k, v in LIMIT.items())
            and totals["cpu_seconds"] <= 21_120 and totals["elapsed_seconds"] <= 52_800
            and totals["bytes"] <= 64 * 1024**2, "aggregate scientific allocation exceeded")
    equal_prefix, different_length = 0, 0
    for pair in matches.values():
        left = [x["levels"] for x in pair["lex"].get("coarse", [])]
        right = [x["levels"] for x in pair["adaptive"].get("coarse", [])]
        common = min(len(left), len(right))
        require(left[:common] == right[:common], "two matched modes changed parent-first stream")
        equal_prefix += common
        different_length += len(left) != len(right)
    return {"freeze_sha256": freeze_sha, "attempts": len(paths), "totals": dict(totals),
            "rows_by_lane": dict(table), "incomplete_limits": dict(limits),
            "compact_original_cases": sorted(eligible), "matched_coarse_vectors": equal_prefix,
            "matched_pairs_with_unequal_coarse_exposure": different_length}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--frozen", type=Path, required=True)
    cli.add_argument("--receipts", type=Path)
    cli.add_argument("--prior", type=Path, default=ROOT / "runs/d439-initial/receipts")
    settings = cli.parse_args()
    if settings.receipts is None:
        registered, digest = read(settings.frozen)
        freeze_scope(registered, settings.prior)
        print(json.dumps({"checks": "PASS", "freeze_sha256": digest}, sort_keys=True))
    else:
        print(json.dumps(audit(settings.frozen, settings.receipts, settings.prior),
                         indent=2, sort_keys=True))
