"""Exact D420 finite comparison on a frozen named source and target menu.

Gap tuples are lexicographic, then distinct literal host words are lexicographic.
The local comparison uses bit masks for F and the aggregate thresholds for R.
The independent row verifier is exercised only on retained witnesses.
"""

from base64 import b64encode
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations_with_replacement, permutations
from math import comb

from lcl.model import graph_digest
from lcl.verify import verify_certificate

from d420_row_verifier import classify as verify_rows


CATEGORIES = ("NONE", "F-only", "R-not-P", "P")
CODE_NEGATIVE, CODE_F, CODE_R, CODE_P = range(len(CATEGORIES))
CHECK_OPERATIONS = 262_144
GAP_OPERATIONS = 1_024
ASSIGNMENT_OPERATIONS = 512


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _expanded(graph, additions):
    # These are actual named D419 graphs, rather than canonical profile graphs.
    # An incoming profile would constrain the names of newly created leaves.
    _require("profile" not in graph, "D420 targets require an explicitly named graph")
    result = dict(graph)
    result["vertices"] = [*graph["vertices"], *(name for _, name in additions)]
    result["edges"] = [*graph["edges"], *([host, name] for host, name in additions)]
    if "roles" in graph:
        result["roles"] = dict(graph["roles"])
        result["roles"].update(
            (name, {"kind": "leaf", "host": host}) for host, name in additions
        )
    return result


def _check(graph, labels, digest, meter):
    meter("operations", CHECK_OPERATIONS)
    meter("checks", 1)
    return verify_certificate(graph, labels, expected_graph_digest=digest)


def _source_edges(graph, labels):
    """Ranks of physical endpoint pairs, indexed by old weight minus one."""
    edges = [None] * len(graph["edges"])
    for u, v in graph["edges"]:
        a, z = sorted((labels[u], labels[v]))
        edges[z - a - 1] = (a, z)
    return tuple(edges)


def _geometry(gaps, b, old_edges):
    k = len(gaps)
    spans = tuple(bisect_right(gaps, r) for r in range(b + 1))
    moved = tuple(r + n for r, n in enumerate(spans))
    holes = tuple(p + i for i, p in enumerate(gaps))
    aggregate = tuple(spans[z] - spans[a] for a, z in old_edges)
    used = 0
    for old_d, shift in enumerate(aggregate, 1):
        used |= 1 << (old_d + shift)
    if used.bit_count() != b:
        return moved, holes, aggregate, 0, None
    available = ((1 << (b + k + 1)) - 2) ^ used
    required = []
    previous = 0
    for d, count in enumerate(aggregate, 1):
        if count < previous:
            return moved, holes, aggregate, available, None
        required.extend((d,) * (count - previous))
        previous = count
    required.extend((b + 1,) * (k - previous))
    return moved, holes, aggregate, available, tuple(required)


def _slot_rows(gaps, hosts):
    """Parallel dormant thresholds, span indices and visible slot indices."""
    rows = []
    for i, (p, h) in enumerate(zip(gaps, hosts, strict=True)):
        boundary = bisect_right(gaps, h)
        if i < boundary:
            rows.append((h - p + 1, boundary - i - 1, range(i + 1, boundary)))
        else:
            rows.append((p - h, i - boundary, range(boundary, i)))
    return rows


def _is_ray(rows, required):
    if required is None:
        return False
    seen = 0
    for threshold, span, _ in rows:
        bit = 1 << span
        if seen & bit or threshold != required[span]:
            return False
        seen |= bit
    return True


def _is_independent(gaps, host_ranks, old_edges, rows):
    """Every independent physical host coefficient must balance."""
    colors = tuple(sorted(set(host_ranks)))
    by_color = [tuple(i for i, h in enumerate(host_ranks) if h == color) for color in colors]
    for d, (a, z) in enumerate(old_edges, 1):
        for indices in by_color:
            span = sum(a < gaps[i] <= z for i in indices)
            prefix = sum(rows[i][0] <= d for i in indices)
            if span != prefix:
                return False
    for _, span_index, visible in rows:
        for indices in by_color:
            span = sum(i in visible for i in indices)
            prefix = sum(rows[i][1] < span_index for i in indices)
            if span != prefix:
                return False
    return True


class _Tape:
    """Four little-endian two-bit dispositions per byte."""

    def __init__(self):
        self.data = bytearray()
        self.length = 0
        self.counts = [0] * len(CATEGORIES)

    def zeroes(self, n):
        self.length += n
        self.counts[CODE_NEGATIVE] += n
        new_bytes = (self.length + 3) // 4 - len(self.data)
        if new_bytes:
            self.data.extend(bytes(new_bytes))

    def add(self, code):
        index, offset = divmod(self.length, 4)
        if not offset:
            self.data.append(0)
        self.data[index] |= code << (2 * offset)
        self.length += 1
        self.counts[code] += 1

    def record(self):
        return {
            "format": "base64-le-2bit",
            "ordinals": self.length,
            "data": b64encode(self.data).decode("ascii"),
        }


def _target_data(graph, target, supported_hosts):
    additions = target["additions"]
    quota = target["quota"]
    owners = {}
    all_names = set(graph["vertices"])
    for host, name in additions:
        _require(host in supported_hosts and isinstance(name, str) and name and name not in all_names,
                 "Bad frozen actual incidence or duplicate new name")
        all_names.add(name)
        owners.setdefault(host, []).append(name)
    expected = sorted((host, len(names)) for host, names in owners.items())
    _require([(h, n) for h, n in quota] == expected and
             all(type(n) is int and n > 0 for _, n in quota) and len(additions) in (2, 3),
             "Frozen physical quota and addition log differ")
    target_graph = _expanded(graph, additions)
    _require(graph_digest(target_graph) == target["digest"], "Wrong frozen unit target identity")
    host_orders = sorted(set(permutations(host for host, _ in additions)))
    return target_graph, owners, host_orders


def _physical_names(host_order, owners):
    used = defaultdict(int)
    ordered = []
    for host in host_order:
        ordered.append(owners[host][used[host]])
        used[host] += 1
    return ordered


def _scaled(graph, labels, gaps, hosts, names, t):
    final = {name: r + t * bisect_right(gaps, r) for name, r in labels.items()}
    additions = []
    for i, (gap, host, unit_name) in enumerate(zip(gaps, hosts, names, strict=True)):
        for j in range(t):
            name = unit_name if j == 0 else f"{unit_name}:d420-scale:{t}:{j}"
            _require(name not in final, "Scaled materialization reuses an actual name")
            final[name] = gap + t * i + j
            additions.append((host, name))
    return _expanded(graph, additions), final, additions


def _subsets(graph, unit_labels, hosts, names, meter):
    k = len(names)
    full = (1 << k) - 1
    records = []
    extendible = {0}
    valid = set()
    for mask in range(1, full):
        kept = [(host, name) for i, (host, name) in enumerate(zip(hosts, names, strict=True))
                if mask & (1 << i)]
        intermediate = _expanded(graph, kept)
        order = sorted(intermediate["vertices"], key=unit_labels.__getitem__)
        compressed = {name: rank for rank, name in enumerate(order)}
        identity = graph_digest(intermediate)
        checked = _check(intermediate, compressed, identity, meter)
        if checked["valid"]:
            valid.add(mask)
            if any((mask ^ (1 << i)) in extendible for i in range(k) if mask & (1 << i)):
                extendible.add(mask)
        records.append({
            "mask": mask,
            "names": [name for _, name in kept],
            "digest": identity,
            "valid": checked["valid"],
            "edge_differences": checked["edge_differences"],
            "errors": checked["errors"],
        })
    if any((full ^ (1 << i)) in extendible for i in range(k)):
        factor = "factorable"
    elif not valid:
        factor = "simultaneous-only-pair" if k == 2 else "no-graceful-proper-intermediate"
    else:
        factor = "proper-intermediate-no-full-factorization"
    return records, factor


def _witness(graph, labels, b, target, target_graph, gaps, hosts, names, code, ordinal, meter):
    meter("operations", 131_072)
    actual, unit_labels, _ = _scaled(graph, labels, gaps, hosts, names, 1)
    _require(graph_digest(actual) == target["digest"], "Unit labels used substituted sibling names")
    baseline = _check(target_graph, unit_labels, target["digest"], meter)
    _require(baseline["valid"], "Unchanged checker rejected retained unit materialization")
    independent = verify_rows(graph, labels, gaps, hosts, target_graph=target_graph, added_names=names)
    _require(independent["category"] == CATEGORIES[code],
             "Independent row verifier and aggregate selector disagree")
    materializations = [{
        "t": 1, "digest": target["digest"], "labels": unit_labels,
        "edge_differences": baseline["edge_differences"],
    }]
    if code >= CODE_R:
        for t in sorted({2, b + 1} - {1}):
            expanded, values, additions = _scaled(graph, labels, gaps, hosts, names, t)
            _require(len(expanded["vertices"]) <= 80 and len(additions) == t * len(gaps),
                     "Scaled materialization exceeds the issued physical envelope")
            identity = graph_digest(expanded)
            checked = _check(expanded, values, identity, meter)
            _require(checked["valid"], "Unchanged checker rejected retained scaled ray")
            materializations.append({
                "t": t, "digest": identity, "labels": values,
                "additions": additions, "edge_differences": checked["edge_differences"],
            })
    subsets, factor = _subsets(graph, unit_labels, hosts, names, meter)
    in_old_order = tuple(
        old + n for old, n in enumerate(independent["aggregate"], 1)
    )
    inversions = [
        [i + 1, j + 1] for i, x in enumerate(in_old_order)
        for j in range(i + 1, b) if x > in_old_order[j]
    ]
    return {
        "ordinal": ordinal,
        "gap_tuple": gaps,
        "host_order": hosts,
        "slot_names": names,
        "category": CATEGORIES[code],
        "aggregate": independent["aggregate"],
        "required_thresholds": independent["required_thresholds"],
        "span_indices": independent["span_indices"],
        "thresholds": independent["thresholds"],
        "literal_block_order": independent["block_order"],
        "independent_failures": independent["independent_failures"],
        "ray_failures": independent["ray_failures"],
        "strict_old_inversions": inversions,
        "proper_subsets": subsets,
        "factorization": factor,
        "materializations": materializations,
    }


def _compare_target(graph, labels, old_edges, target, supported_hosts, meter, stop_type):
    b = len(old_edges)
    k = len(target["additions"])
    meter("operations", 16_384)
    original, names, orders = _target_data(graph, target, supported_hosts)
    rank_orders = tuple(tuple(labels[h] for h in word) for word in orders)
    gaps_total = comb(b + 1 + k, k)
    assignments_total = gaps_total * len(orders)
    tape = _Tape()
    witnesses = {c: [] for c in CATEGORIES[1:]}
    gaps_entered = assignments_entered = collisions = 0
    reason = None
    last_gap = None
    try:
        for gaps in combinations_with_replacement(range(b + 2), k):
            meter("operations", GAP_OPERATIONS)
            meter("gaps", 1)
            gaps_entered += 1
            last_gap = gaps
            moved, holes, _, available, required = _geometry(gaps, b, old_edges)
            if available == 0:
                # The same retained-edge collision excludes each physical word.
                meter("operations", ASSIGNMENT_OPERATIONS * len(orders))
                meter("assignments", len(orders))
                assignments_entered += len(orders)
                collisions += 1
                tape.zeroes(len(orders))
                continue
            for h, word in zip(rank_orders, orders, strict=True):
                meter("operations", ASSIGNMENT_OPERATIONS)
                meter("assignments", 1)
                assignments_entered += 1
                spent = 0
                for hole, rank in zip(holes, h, strict=True):
                    spent |= 1 << abs(hole - moved[rank])
                if spent != available:
                    tape.add(CODE_NEGATIVE)
                    continue
                rows = _slot_rows(gaps, h)
                if _is_ray(rows, required):
                    meter("operations", 512 + 80 * b)
                    code = CODE_P if _is_independent(gaps, h, old_edges, rows) else CODE_R
                else:
                    code = CODE_F
                kept = witnesses[CATEGORIES[code]]
                if len(kept) < 4:
                    kept.append(_witness(
                        graph, labels, b, target, original, gaps, word,
                        _physical_names(word, names), code, tape.length, meter,
                    ))
                tape.add(code)
    except stop_type as error:
        reason = str(error)
    if reason is None:
        _require(tape.length == assignments_total and gaps_entered == gaps_total,
                 "An expected ordered part of the finite menu was skipped")
    return {
        "target_id": target["id"],
        "target_digest": target["digest"],
        "status": "INCOMPLETE" if reason is not None else "COMPLETE",
        "reason": reason,
        "expected_gaps": gaps_total,
        "expected_assignments": assignments_total,
        "entered_gaps": gaps_entered,
        "entered_assignments": assignments_entered,
        "old_collision_gap_batches": collisions,
        "last_entered_gap": last_gap,
        "host_order_menu": orders,
        "counts": dict(zip(CATEGORIES, tape.counts, strict=True)),
        "tape": tape.record(),
        "witnesses": witnesses,
    }


def compare(row, meter, emit, *, stop_type=()):
    """Compare each frozen target once and emit exact completed prefix records."""
    graph, labels = row["graph"], row["labels"]
    b = len(graph["edges"])
    expected = len(row["targets"])
    total = Counter()
    completed = 0
    emitted = 0
    incomplete = None
    try:
        _require(b <= 19 and len(graph["vertices"]) == b + 1, "Source order exceeds D420 envelope")
        _require(graph_digest(graph) == row["graph_digest"], "Wrong frozen source graph identity")
        source = _check(graph, labels, row["graph_digest"], meter)
        _require(source["valid"], "Frozen source fails the unchanged original-target checker")
        old_edges = _source_edges(graph, labels)
        hosts = set(row["hosts"])
        _require(len(hosts) == len(row["hosts"]) and hosts <= labels.keys()
                 and 1 <= expected <= 11, "Malformed frozen map scope")
        for target in row["targets"]:
            receipt = _compare_target(graph, labels, old_edges, target, hosts, meter, stop_type)
            emit(receipt)
            emitted += 1
            total.update(receipt["counts"])
            if receipt["status"] == "INCOMPLETE":
                incomplete = receipt["reason"]
                break
            completed += 1
    except stop_type as error:
        incomplete = str(error)
    return {
        "status": "COMPLETE" if completed == expected else "INCOMPLETE",
        "targets": emitted,
        "completed_targets": completed,
        "expected_targets": expected,
        "unentered_targets": expected - emitted,
        "classes": dict(zip(CATEGORIES, (total[c] for c in CATEGORIES), strict=True)),
        "stop_reason": incomplete,
    }
