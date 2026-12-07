"""Independent retained D398 audit. No producer, solver, or V5 import."""

from collections import Counter
from hashlib import sha1, sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys
from types import ModuleType


ROOT = Path(__file__).resolve().parent.parent
CAPSULE = ROOT / "evidence/validation/D398_SHARED_CUT_SELECTION"
FROZEN_SHA = "058d3bfe7cf84417ae247e40bab27d5a74c1ab918debd6ddd3ff26f96833eb71"
PRIOR_AUDIT_BLOB = "910a21d0f462ab0b17f1e7922faae9b7d2fd1c85"
MAX_FRAME = 128 << 10
MAX_RAW = 128 << 20
SRC_OPS = 32_768
FINAL_OPS = 65_536
LIFT_OPS = 8_192
STARTUP = 1_000_000
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate, verify_graph


def need(ok, message):
    if not ok:
        raise ValueError(message)


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(obj):
    return sha256(wire(obj)).hexdigest()


def read_doc(path, cap=512 << 10):
    need(path.stat().st_size <= cap, f"Oversized retained document: {path}")
    data = path.read_bytes()
    return json.loads(data), sha256(data).hexdigest()


def old_independent_recipe():
    path = ROOT / "tools/d397_audit.py"
    data = path.read_bytes()
    blob = sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    need(blob == PRIOR_AUDIT_BLOB, "Independent literal D384 reference identity drift")
    reference = ModuleType("d397_retained_audit_reference")
    reference.__file__ = str(path)
    exec(compile(data, str(path), "exec"), reference.__dict__)
    return reference.independent_recipe


def graph_for_checker(graph):
    return {"vertices": graph["names"], "edges": graph["edges"], "spine": graph["spine"]}


def graph_identity(graph):
    receipt = verify_graph(graph_for_checker(graph))
    need(receipt["valid"], "Unchanged checker rejects caller-retained topology")
    return receipt["graph_digest"]


def adjacency(graph):
    adj = {v: [] for v in graph["names"]}
    for u, v in graph["edges"]:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def check_deletion(original, log):
    removed = set(log["removed"])
    q = log["source"]
    need(q["names"] == [v for v in original["names"] if v not in removed] and
         q["edges"] == [e for e in original["edges"] if removed.isdisjoint(e)] and
         log["restored_edges"] == [e for e in original["edges"] if not removed.isdisjoint(e)],
         "The final lift did not preserve literal induced and restored incidences")
    return graph_identity(q)


def deletion_kind(log):
    k = len(log["removed"])
    arms = sum(set(log["removed"]).issuperset(edge) for edge in log["restored_edges"])
    actual = {(1, 0): "single", (2, 0): "two-leaf", (2, 1): "terminal-arm"}[k, arms]
    need(log.get("kind", actual) == actual, "Recorded deletion kind disagrees with its named incidence")
    return actual


def decompose(q, path):
    adj = adjacency(q)
    spine = set(path)
    rows = []
    next_size = 0
    for level in range(len(path) - 1, -1, -1):
        root = path[level]
        direct = sorted(v for v in adj[root] if v not in spine and len(adj[v]) == 1)
        centers = sorted(v for v in adj[root] if v not in spine and len(adj[v]) > 1)
        leaf_names = {v: sorted(set(adj[v]) - {root}) for v in centers}
        need(all(len(adj[z]) == 1 for group in leaf_names.values() for z in group),
             "Literal branch is outside the core spine")
        child_root = path[level + 1] if next_size else None
        local_edges = ([(root, leaf) for leaf in direct] + [(root, v) for v in centers] +
                       [(v, leaf) for v in centers for leaf in leaf_names[v]])
        if child_root is not None:
            local_edges.append((root, child_root))
        rows.append({"root": root, "child_root": child_root, "child_size": next_size,
                     "direct": direct, "centers": centers, "leaves": leaf_names,
                     "local_edges": local_edges})
        next_size += 1 + len(local_edges) - bool(child_root)
    all_edges = [tuple(sorted(edge)) for row in rows for edge in row["local_edges"]]
    need(next_size == len(q["names"]) and
         sorted(all_edges) == sorted(tuple(sorted(edge)) for edge in q["edges"]),
         "Core spine recursion does not partition the literal physical edges")
    return rows


def attach_layout(row, child, order, child_high, reverse_centers, reverse_leaves):
    """Rebuild one recorded layout independently by consuming a rank list."""
    centers, leaf_names = row["centers"], row["leaves"]
    sizes = {"W": row["child_size"], "B": len(centers), "L": sum(map(len, leaf_names.values()))}
    need(len(order) == len(set(order)) and set(order) == {k for k, v in sizes.items() if v},
         "A recorded active layout has a duplicated or missing block")
    if child:
        need(len(child) == sizes["W"] and child[row["child_root"]] == 0 and
             set(child.values()) == set(range(sizes["W"])), "Child seed is not a normalized bijection")
    else:
        need(not sizes["W"] and not child_high, "A terminal section has a phantom child endpoint")
    need(len(centers) > 1 or (not reverse_centers and not reverse_leaves),
         "Unused order flags must follow the canonical empty and singleton scope")
    starts = {}
    ranks = list(range(1, 1 + sum(sizes.values()) + len(row["direct"])))
    for block in order:
        size = sizes[block]
        starts[block] = ranks[:size]
        ranks = ranks[size:]
    labels = {row["root"]: 0}
    labels.update(zip(row["direct"], ranks))
    if centers:
        pivots = centers[::-1] if reverse_centers else centers
        pendant_order = centers[::-1] if reverse_leaves else centers
        labels.update(zip(pivots, starts["B"]))
        named_pendants = [leaf for pivot in pendant_order for leaf in leaf_names[pivot]]
        labels.update(zip(named_pendants, starts["L"]))
    if child:
        block = starts["W"][::-1] if child_high else starts["W"]
        labels.update({v: block[rank] for v, rank in child.items()})
        w_bounds = min(block), max(block)
    else:
        w_bounds = None
    return labels, w_bounds


def edge_interval(labels, edge):
    return tuple(sorted((labels[edge[0]], labels[edge[1]])))


def local_separation(labels, row, child_bounds):
    """Recompute actual equal local receipts and their separation intervals."""
    by_weight = {}
    for edge in row["local_edges"]:
        x, y = edge_interval(labels, edge)
        cross = bool(child_bounds and x <= child_bounds[0] < child_bounds[1] <= y)
        by_weight.setdefault(y - x, []).append((tuple(edge), (x, y), cross))
    same, different = [], []
    for d, owners in sorted(by_weight.items()):
        for (e, (a, b), crosses_e), (f, (c, d_), crosses_f) in combinations(owners, 2):
            cuts_e = set(range(a + 1, b + 1))
            cuts_f = set(range(c + 1, d_ + 1))
            receipt = {
                "old_weight": d, "edges": [e, f], "crosses_child": [crosses_e, crosses_f],
                "separation_cuts": sorted(cuts_e ^ cuts_f),
            }
            if crosses_e == crosses_f:
                if child_bounds:
                    need(not (cuts_e ^ cuts_f).intersection(range(child_bounds[0] + 1, child_bounds[1] + 1)),
                         "A same-status separation leaks inside the child")
                same.append(receipt)
            else:
                different.append(receipt)
    return same, different


def literal_target(original, log, labels, ordinal):
    """Decode lift menu by choosing new holes first, not by calling producer cuts."""
    n = len(original["names"])
    removed = log["removed"]
    if len(removed) == 1:
        holes = [ordinal]
        assigned = removed
    else:
        pair, order = divmod(ordinal, 2)
        low = 0
        while pair >= n - low - 1:
            pair -= n - low - 1
            low += 1
            need(low < n - 1, "Recorded lift ordinal exceeds exact hole menu")
        holes = [low, low + pair + 1]
        assigned = removed[::-1] if order else removed
    need(0 <= holes[0] <= holes[-1] < n, "Recorded proposal is outside the rank alphabet")
    surviving = [v for v in range(n) if v not in holes]
    lifted = {name: surviving[value] for name, value in labels.items()}
    lifted.update(zip(assigned, holes))
    weights = [abs(lifted[v] - lifted[u]) for u, v in original["edges"]]
    return {
        "ordinal": ordinal, "holes": holes, "cuts": [w - j for j, w in enumerate(holes)],
        "assignment": assigned, "labels": lifted, "weights": weights,
        "restored_weights": [abs(lifted[v] - lifted[u]) for u, v in log["restored_edges"]],
    }


class PrefixEnd(Exception):
    """No complete subsequent raw frame survived."""


class Trace:
    def __init__(self, path, counts=None):
        self.stream = path.open("rb") if path.is_file() else None
        self.digest = sha256()
        self.bytes = 0
        self.frame = 0
        self.tail = 0
        self.pending = None
        self.counts = dict.fromkeys(("source", "final", "lift"), 0) if counts is None else dict(counts)
        self.expected = None

    def pull(self):
        raw = self.stream.readline(MAX_FRAME + 1) if self.stream else b""
        self.digest.update(raw)
        self.bytes += len(raw)
        need(len(raw) <= MAX_FRAME and self.bytes <= MAX_RAW, "Retained raw byte bound exceeded")
        if not raw.endswith(b"\n"):
            self.tail = len(raw)
            raise PrefixEnd
        self.frame += 1
        return json.loads(raw)

    def take(self, kind, **keys):
        self.expected = {"type": kind, **keys}
        got = self.pull()
        need(all(got.get(k) == v for k, v in self.expected.items()),
             f"Trace frame {self.frame} differs from {self.expected}")
        self.expected = None
        return got

    def charge(self, counter, count, **coords):
        unit_cost = {"source": SRC_OPS, "final": FINAL_OPS, "lift": LIFT_OPS}[counter]
        need(self.pending is None and 1 <= count <= 32, "Missing prior commit or oversized precharge")
        self.pending = self.take("charge", counter=counter, count=count, ops=unit_cost * count, **coords)
        self.counts[counter] += count

    def committed(self):
        need(self.pending is not None, "Uncharged frame committed")
        self.pending = None

    def terminal(self):
        out = {
            "counts": self.counts, "operations": STARTUP + self.counts["source"] * SRC_OPS
            + self.counts["final"] * FINAL_OPS + self.counts["lift"] * LIFT_OPS,
        }
        need(self.pending is None, "Terminal trace has an outstanding charge")
        self.take("terminal", **out)
        try:
            self.pull()
        except PrefixEnd:
            need(not self.tail, "Bytes follow terminal record")
        else:
            raise ValueError("Frame follows terminal record")
        return out

    def report(self):
        return {"raw_sha256": self.digest.hexdigest(), "raw_bytes": self.bytes, "frames": self.frame,
                "partial_frame_bytes": self.tail, "last_charged_pending": self.pending,
                "expected_next_frame": self.expected, "charged_counters": self.counts}


def option_menu(row):
    banks = []
    if row["centers"]:
        banks.extend(("L", "B"))
    if row["child_root"] is not None:
        banks.append("W")
    endpoints = range(2 if row["child_size"] > 1 else 1)
    directions = range(2 if len(row["centers"]) > 1 else 1)
    return [[list(blocks), endpoint, pivot, leaves]
            for blocks, endpoint, pivot, leaves in product(permutations(banks), endpoints, directions, directions)]


def lexical_map(labels):
    return tuple(value for _, value in sorted(labels.items()))


def exact_frontier(trace, q, log, path, reverse, arm, audit_metrics):
    rows = decompose(q, path)
    frontier = [{"labels": {}, "delta": 0, "B": 0, "lineage": []}]
    coord = {"log": log["ordinal"], "reverse": reverse, "arm": arm}
    for level, row in enumerate(rows):
        opts = option_menu(row)
        trace.take("level", **coord, level=level, host=row["root"], parents=len(frontier), options=opts)
        scope = len(frontier) * len(opts)
        scores = []
        for offset in range(0, scope, 32):
            count = min(32, scope - offset)
            trace.charge("source", count, **coord, level=level, offset=offset)
            frame = trace.take("scores", **coord, level=level, offset=offset)
            need(len(frame["scores"]) == count, "Truncated retained score frame")
            for i, score in enumerate(frame["scores"], offset):
                need(len(score) == 3 and type(score[0]) is int and type(score[1]) is int and
                     0 <= score[0] < len(q["names"]) and 0 <= score[1] <= level + 1,
                     "Malformed or nonintegral candidate score")
                prior = score[2]
                if prior is not None:
                    need(type(prior) is int and 0 <= prior < i and scores[prior][2] is None and
                         scores[prior][:2] == score[:2], "Invalid early literal duplicate reference")
                scores.append(score)
            trace.committed()

        def priority(i):
            return tuple(scores[i][:2]) if arm == "D" else tuple(scores[i][1::-1])

        canonical = {i for i, score in enumerate(scores) if score[2] is None}
        need(canonical, "A beam level has no canonical label maps")
        cutoff = sorted(priority(i) for i in canonical)[min(3, len(canonical) - 1)]
        tied_or_better = [i for i in range(scope) if priority(i) <= cutoff]
        outsider = next((i for i in range(scope) if priority(i) > cutoff), None)
        selected_scope = set(tied_or_better)
        if outsider is not None:
            selected_scope.add(outsider)
            if scores[outsider][2] is not None:
                selected_scope.add(scores[outsider][2])
            audit_metrics["sampled_worse_priority"] += 1
        reconstructed = {}
        seen_maps = {}
        for i in sorted(selected_scope):
            parent_ix, opt_ix = divmod(i, len(opts))
            parent = frontier[parent_ix]
            option = opts[opt_ix]
            labels, bounds = attach_layout(row, parent["labels"], *option)
            need(set(labels.values()) == set(range(len(labels))), "Candidate violates exact suffix ranks")
            weights = {abs(labels[u] - labels[v]) for u, v in q["edges"] if u in labels and v in labels}
            same, _ = local_separation(labels, row, bounds)
            delta, b_value = len(labels) - 1 - len(weights), parent["B"] + bool(same)
            need([delta, b_value] == scores[i][:2], "Recorded cutoff/sample score fails literal check")
            vector = lexical_map(labels)
            expected_prior = seen_maps.get(vector)
            if expected_prior is None:
                seen_maps[vector] = i
            need(scores[i][2] == expected_prior, "Recorded cutoff/sample deduplication fails literal map check")
            reconstructed[i] = {"ordinal": i, "labels": labels, "delta": delta, "B": b_value,
                                "lineage": parent["lineage"] + [option]}
        ordered = sorted((i for i in tied_or_better if i in canonical),
                         key=lambda i: (priority(i), lexical_map(reconstructed[i]["labels"]), i))
        kept = [reconstructed[i] for i in ordered[:4]]
        trace.take("frontier", **coord, level=level, kept=kept)
        frontier = kept
        audit_metrics["levels"] += 1
        audit_metrics["retained_frontier_maps"] += len(kept)
        audit_metrics["reconstructed_recorded_scores"] += len(selected_scope)
        audit_metrics["all_reported_scores"] += scope
    return rows, frontier


def check_final_summary(row, q, parts, labels):
    weights = [abs(labels[u] - labels[v]) for u, v in q["edges"]]
    need(row["old_weights"] == weights and row["delta"] == len(weights) - len(set(weights)),
         "Final old spectrum/defect fails physical check")
    owners = {}
    for i, d in enumerate(weights):
        owners.setdefault(d, []).append(i)
    need(row["repeat_owners"] == [[d, ids] for d, ids in sorted(owners.items()) if len(ids) > 1],
         "Recorded repeated receipt ownership changed")
    suffix = set()
    last = None
    witnesses = []
    independent_support = set()
    for part, record in zip(parts, reversed(row["sections"]), strict=True):
        expected_edges = {tuple(edge) for edge in part["local_edges"]}
        need(len(record["edges"]) == len(expected_edges) and
             {tuple(edge[:2]) for edge in record["edges"]} == expected_edges, "False local incidence list")
        need(record["host"] == part["root"] and record["child_block"] == (list(last) if last else None),
             "Local record has a false child interval")
        first_owner = {}
        shell_pairs = []
        for i, (u, v, x, y, d, crosses) in enumerate(record["edges"]):
            a, b = edge_interval(labels, (u, v))
            child_cross = bool(last and a <= last[0] < last[1] <= b)
            need([x, y, d, crosses] == [a, b, b - a, child_cross], "False local receipt geometry")
            key = d, crosses
            if key in first_owner:
                shell_pairs.append([first_owner[key], i])
            else:
                first_owner[key] = i
        need(record["shell_pairs"] == shell_pairs, "Incorrect reported local repeated pairs")
        same, different = local_separation(labels, part, last)
        need(bool(shell_pairs) == bool(same), "Independent bound disagrees on a section")
        if same:
            support = set(same[0]["separation_cuts"])
            need(support and support.isdisjoint(independent_support),
                 "Reported section lower bound has intersecting separation supports")
            independent_support.update(support)
        suffix.update(v for edge in expected_edges for v in edge)
        suffix.add(part["root"])
        values = {labels[v] for v in suffix}
        bounds = min(values), max(values)
        need(len(values) == bounds[1] - bounds[0] + 1 and record["block"] == list(bounds),
             "Retained suffix is not its exact contiguous rank block")
        witnesses.append({"host": part["root"], "same": same, "different": different})
        last = bounds
    need(row["B"] == sum(bool(item["same"]) for item in witnesses), "Final B is not a valid shell count")
    return witnesses


def audit_sources(job, jobdir, source_receipt, old_recipe, source_seal):
    trace = Trace(jobdir / "source/raw.jsonl")
    metrics = Counter()
    finals = []
    final_geometry = {}
    directions = []
    sealed = None
    reached_terminal = False
    try:
        trace.take("job", phase="source", job=job["job"], operation_charge=STARTUP)
        for log in job["deletion_logs"]:
            q = log["source"]
            for reverse in (False, True):
                path = q["spine"][::-1] if reverse else q["spine"]
                for arm in ("D", "S"):
                    before = trace.counts["source"]
                    parts, beam = exact_frontier(trace, q, log, path, reverse, arm, metrics)
                    directions.append({"log": log["ordinal"], "reverse": reverse, "arm": arm,
                                       "levels": len(parts), "source_proposals": trace.counts["source"] - before,
                                       "retained_final_maps": len(beam)})
                    for lane, kept in enumerate(beam):
                        ctx = {"source": len(finals), "log": log["ordinal"], "reverse": reverse, "arm": arm,
                               "lane": lane}
                        trace.charge("final", 1, **ctx)
                        want = {**ctx, **{k: kept[k] for k in ("labels", "lineage", "delta", "B")}}
                        final = trace.take("final", **want)
                        final_geometry[ctx["source"]] = check_final_summary(final, q, parts, final["labels"])
                        finals.append(want)
                        trace.committed()
            if job["baseline"]:
                for lane, (branch, reverse) in enumerate(product((0, -1), (False, True))):
                    coord = {"log": log["ordinal"], "reverse": reverse, "arm": "baseline"}
                    trace.charge("source", 1, **coord, baseline=lane)
                    labels, spine, _, _, _ = old_recipe(q, reverse, branch)
                    parts = decompose(q, spine)
                    old = [abs(labels[u] - labels[v]) for u, v in q["edges"]]
                    delta = len(old) - len(set(old))
                    trace.take("baseline", **coord, baseline=lane, order=branch, defect=delta)
                    trace.committed()
                    ctx = {"source": len(finals), **coord, "lane": lane}
                    trace.charge("final", 1, **ctx)
                    want = {**ctx, "labels": labels, "lineage": {"branch_order": branch}, "delta": delta}
                    final = trace.take("final", **want)
                    final_geometry[ctx["source"]] = check_final_summary(final, q, parts, labels)
                    want["B"] = final["B"]
                    finals.append(want)
                    trace.committed()
        values = trace.terminal()
        reached_terminal = True
        if source_receipt["status"] == "COMPLETE":
            sealed, seal_sha = read_doc(jobdir / "source/sources.json", 1 << 20)
            need(sealed == {"job": job["job"], "slots": finals, **values},
                 "Sealed catalogs do not match the observed source lineage")
            if source_seal is not None:
                need(seal_sha == source_seal["sha256"][job["job"]], "Global source seal differs")
    except PrefixEnd:
        need(source_receipt["status"] != "COMPLETE", "Native source completion has no full raw trace")
    need(trace.bytes == source_receipt["usage"]["raw"], "Source raw native length differs")
    return ({"status": source_receipt["status"], "trace": trace.report(), "metrics": dict(metrics),
             "completed_directional_beams": directions, "seal": reached_terminal}, sealed, finals, final_geometry)


def profile_limits(original_order, q, labels, k):
    multiplicity = Counter(abs(labels[u] - labels[v]) for u, v in q["edges"])
    lo, hi = 1, len(q["names"])
    cumulative = 0
    for t in range(1, original_order):
        a = multiplicity[t]
        cumulative += a
        surplus = cumulative - t
        if a > k + 1 or surplus < -k or surplus > sum(multiplicity[t-i] for i in range(k)):
            return False, lo, hi
        if k == 1:
            if surplus == -1:
                hi = min(hi, t)
            if surplus == a:
                lo = max(lo, t+1)
    return lo <= hi, lo, hi


def check_lift(original, digest, log, labels, ordinal, code, limits):
    literal = literal_target(original, log, labels, ordinal)
    counts = Counter(literal["weights"])
    first_wrong = next((t for t in range(1, len(original["names"])) if counts[t] != 1), 0)
    allowed, lo, hi = limits
    k = len(log["removed"])
    if code == 0:
        need(not first_wrong and allowed and (k == 2 or lo <= literal["restored_weights"][0] <= hi),
             "Claimed success fails its literal spectrum or necessary screen")
        certificate = verify_certificate(graph_for_checker(original), literal["labels"], digest)
        need(certificate["valid"] and literal["weights"] == certificate["edge_differences"],
             "Unchanged original-target checker rejected a retained positive")
    elif code == 64:
        need(not allowed and first_wrong, "Wrong profile obstruction")
    elif code == 65:
        need(allowed and k == 1 and not lo <= literal["restored_weights"][0] <= hi and first_wrong,
             "Wrong actual payment-interval exclusion")
    else:
        need(allowed and (k == 2 or lo <= literal["restored_weights"][0] <= hi) and code == first_wrong,
             "Wrong declared first failed threshold")
    literal["first_failed_threshold"] = first_wrong
    return literal


def separation_motion(geometry, cuts, f):
    uses = {i: set() for i in range(len(cuts))}
    decisive = {i: set() for i in range(len(cuts))}
    examples = []
    for section in geometry:
        for pair in section["same"] + section["different"]:
            e, g = pair["edges"]
            x, y = edge_interval(f, e)
            a, b = edge_interval(f, g)
            signs = [(x < c <= y) - (a < c <= b) for c in cuts]
            need(sum(signs) != 0, "Successful lift did not distinguish an equal old local pair")
            used = [i for i, s in enumerate(signs) if s]
            for i in used:
                uses[i].add(section["host"])
            if len(used) == 1:
                decisive[used[0]].add(section["host"])
            examples.append({"host": section["host"], "pair": pair, "signed_crossing_difference": signs})
    return {
        "shared": [{"cut": cuts[i], "sections": sorted(v)} for i, v in uses.items() if len(v) >= 2],
        "shared_sole_for_each": [{"cut": cuts[i], "sections": sorted(v)}
                                 for i, v in decisive.items() if len(v) >= 2],
        "local_equal_pair_repairs": examples,
    }


def match_context(slot, literal=None):
    key = [slot["log"], slot["reverse"], sha(slot["labels"])]
    if literal is not None:
        key.extend((tuple(literal["cuts"]), tuple(literal["assignment"])))
    return tuple(key)


def audit_lifts(job, jobdir, lift_receipt, catalog, finals, geometry, historical):
    original = job["original"]["graph"]
    graph_digest = graph_identity(original)
    n = len(original["names"])
    logs = {log["ordinal"]: log for log in job["deletion_logs"]}
    trace = Trace(jobdir / "lift/raw.jsonl", catalog["counts"])
    progress = {}
    hits = Counter()
    arm_cases = {arm: set() for arm in ("D", "S", "baseline")}
    examples = {}
    selected_adverse = {}
    shared_uses = Counter()
    sole_shared_uses = Counter()
    new_logs = set()
    gains = Counter()
    prior = {} if historical is None else historical["by_log"]
    excluded = 0
    audit_positive = 0
    adverse_checked = 0
    counts = Counter()
    terminal = False
    try:
        trace.take("job", phase="lift", job=job["job"], carried=trace.counts)
        for slot in finals:
            index = slot["source"]
            arm = slot["arm"]
            log = logs[slot["log"]]
            q = log["source"]
            actual = check_deletion(original, log)
            k = len(log["removed"])
            slot_total = n if k == 1 else n * (n - 1)
            if slot["delta"] == 0:
                need(verify_certificate(graph_for_checker(q), slot["labels"], actual)["valid"],
                     "Unchanged checker rejected a graceful retained source")
            if arm == "baseline" and k == 1:
                need(slot["B"] >= 2 and job["job"] == "control-N4", "Wrong symbolic baseline exclusion")
                trace.take("excluded", source=index, unvisited_positions=slot_total)
                excluded += slot_total
                progress[index] = {"tested": 0, "scheduled": slot_total, "symbolically_excluded": slot_total}
                continue

            hist = prior.get(str(slot["log"]))
            eligible = profile_limits(n, q, slot["labels"], k)
            local_obstructions = {}
            observed = Counter()
            tested = 0
            for offset in range(0, slot_total, 32):
                batch = min(32, slot_total - offset)
                trace.charge("lift", batch, source=index, offset=offset)
                record = trace.take("lifts", source=index, offset=offset)
                codes = bytes.fromhex(record["codes"])
                need(len(codes) == batch and all(0 <= code < n or code in (64, 65) for code in codes),
                     "Invalid lift verdict stream")
                for position, code in enumerate(codes, offset):
                    if code and code not in local_obstructions:
                        literal = check_lift(original, graph_digest, log, slot["labels"], position, code, eligible)
                        adverse_checked += 1
                        if code not in selected_adverse:
                            selected_adverse[code] = {"source": index, "log": slot["log"], "arm": arm,
                                                      "slot": slot, "literal": literal}
                        local_obstructions[code] = position
                    if not code:
                        literal = check_lift(original, graph_digest, log, slot["labels"], position, code, eligible)
                        need(slot["B"] <= k, "Positive contradicts local disjoint-separation certificate")
                        motion = separation_motion(geometry[index], literal["cuts"], slot["labels"])
                        audit_positive += 1
                        name = f"{arm}:B{slot['B']}:delta{slot['delta']}:{deletion_kind(log)}"
                        hits[name] += 1
                        arm_cases[arm].add(match_context(slot, literal))
                        if motion["shared"]:
                            shared_uses[arm] += 1
                        if motion["shared_sole_for_each"]:
                            sole_shared_uses[arm] += 1
                        new = hist is not None and hist.get("checked_hits", 0) == 0
                        if new:
                            new_logs.add(slot["log"])
                            gains[arm] += 1
                        expected = {}
                        if motion["shared_sole_for_each"]:
                            expected["first_shared_sole"] = True
                        if motion["shared"]:
                            expected["first_shared_cut"] = True
                        if new:
                            expected["first_previously_adverse_log"] = True
                        expected[name] = True
                        for key in expected:
                            if key not in examples:
                                examples[key] = {"source": slot, "literal": literal, "motion": motion,
                                                 "new_at_prior_adverse_log": new}
                observed.update(codes)
                counts.update(codes)
                tested += batch
                progress[index] = {"tested": tested, "scheduled": slot_total,
                                   "outcomes": dict(observed), "first_adverse_by_code": local_obstructions}
                trace.committed()
        trace.terminal()
        terminal = True
    except PrefixEnd:
        need(lift_receipt["status"] != "COMPLETE", "Native lift completion has no full raw trace")
    need(lift_receipt["usage"]["raw"] == trace.bytes, "Native lift raw length disagrees")
    available = {arm: {match_context(slot) for slot in finals if slot["arm"] == arm}
                 for arm in ("D", "S", "baseline")}
    assessed = {(slot["arm"], match_context(slot)) for slot in finals
                if slot["source"] in progress and
                progress[slot["source"]]["tested"] == progress[slot["source"]]["scheduled"]}
    matched = {ctx for ctx in available["D"] & available["S"] if all((a, ctx) in assessed for a in ("D", "S"))}
    both = arm_cases["D"] & arm_cases["S"]
    need({v[:3] for v in both} <= available["D"] & available["S"], "Comparison key changed")
    good_d = {v for v in arm_cases["D"] if v[:3] in matched}
    good_s = {v for v in arm_cases["S"] if v[:3] in matched}
    need(good_d == good_s, "Matched identical source contexts have differing successful cut assignments")
    matched_comparison = {
        "D_final_unique_contexts": len(available["D"]), "S_final_unique_contexts": len(available["S"]),
        "D_only_final_contexts": len(available["D"] - available["S"]),
        "S_only_final_contexts": len(available["S"] - available["D"]),
        "matched_final_contexts": len(available["D"] & available["S"]),
        "matched_completed_contexts": len(matched), "matched_positive_tuples": len(both),
        "D_only_positive_tuples": len(arm_cases["D"] - arm_cases["S"]),
        "S_only_positive_tuples": len(arm_cases["S"] - arm_cases["D"]),
        "union_positive_tuples_including_baseline": len(set.union(*arm_cases.values())),
    }
    matches_by_direction = []
    for log in logs:
        for reverse in (False, True):
            prefix = log, reverse
            d_final = {v for v in available["D"] if v[:2] == prefix}
            s_final = {v for v in available["S"] if v[:2] == prefix}
            d_hits = {v for v in arm_cases["D"] if v[:2] == prefix}
            s_hits = {v for v in arm_cases["S"] if v[:2] == prefix}
            matches_by_direction.append({
                "log": log, "reverse": reverse, "D_only_final_contexts": len(d_final-s_final),
                "S_only_final_contexts": len(s_final-d_final), "matched_final_contexts": len(d_final&s_final),
                "D_only_positive_tuples": len(d_hits-s_hits), "S_only_positive_tuples": len(s_hits-d_hits),
                "matched_positive_tuples": len(d_hits&s_hits),
            })
    return {
        "status": lift_receipt["status"], "terminal": terminal, "trace": trace.report(),
        "outcome_counts": dict(counts), "checked_named_positives": audit_positive,
        "sampled_adverse": adverse_checked, "symbolic_exclusion_positions": excluded,
        "source_progress": progress, "positive_details": dict(hits), "examples": examples,
        "first_adverse_examples": selected_adverse, "newly_successful_prior_adverse_logs": sorted(new_logs),
        "new_context_witness_occurrences_by_arm": dict(gains), "verified_shared_cut_uses": dict(shared_uses),
        "verified_shared_sole_cut_uses": dict(sole_shared_uses),
        "matched_comparison": matched_comparison, "matches_by_log_and_direction": matches_by_direction,
    }


def native_receipt(job, jobdir, phase, reported, files, prior=None, catalog_digest=None):
    if reported["status"] == "UNVISITED":
        need(not (jobdir / phase).exists(), "Unvisited native phase has its own executed artifacts")
        return None
    exact_job, job_sha = read_doc(jobdir / "job.json")
    need(exact_job == job and job_sha == reported["job_sha"], "Executed job identity changed")
    paths = jobdir / phase
    received, native_sha = read_doc(paths / "native.json")
    need(received == reported and reported["phase"] == phase, "Scoped native receipt differs from aggregate")
    command, args_sha = read_doc(paths / "args.json")
    need(command["phase"] == phase and command["job_sha"] == job_sha and
         command["engine_sha"] == files["engine_graph.py"] and
         command["consumer_sha"] == files["d397_worker.py"], "Native phase input hashes are wrong")
    for path_key in ("job", "output", "engine", "consumer"):
        need(Path(command[path_key]).is_absolute(), "Relative path in D398 sealed native inputs")
    if phase == "lift":
        need(Path(command["catalog"]).is_absolute() and command["catalog_sha"] == catalog_digest,
             "Lift did not bind its globally sealed source catalog")
    usage = received["usage"]
    cumulative = received["cumulative"]
    for key in usage:
        want = usage[key] if prior is None else (
            max(usage[key], prior[key]) if key == "combined_commit" else usage[key] + prior[key])
        need(cumulative[key] == want, f"Native cumulative resource mismatch: {key}")
    need(sum((paths / n).stat().st_size for n in ("stdout.txt", "stderr.txt")) == usage["logs"],
         "Native output byte charge mismatch")
    caps = {"cpu_100ns": 600 * 10_000_000, "wall_ms": 900_000,
            "read_bytes": 512 << 20, "write_bytes": 1 << 30, "logs": 2 << 20, "raw": MAX_RAW,
            "combined_commit": 5 << 28}
    if received["status"] != "INVALID":
        m = received["native"]["measured"]
        need(not m["active_processes"] and m["peak_tree_commit"] <= 1 << 30 and
             received["peak_sampled_job_active"] <= 3, "Native process cap or drain failure")
        need(all(cumulative[k] + received["closeout_reserve"].get(k, 0) <= v for k,v in caps.items()),
             "Native cumulative charge exceeds original occurrence limit")
        if received["status"] == "COMPLETE":
            need(not received["native"]["stop"] and received["native"]["exit_code"] == 0,
                 "Native completion contradicts exit reason")
    return {"native_receipt_sha256": native_sha, "args_sha256": args_sha, "status": received["status"],
            "usage": usage, "cumulative": cumulative,
            "closeout_reserve": received["closeout_reserve"]}


def main():
    attempt, release_path, output = map(Path, sys.argv[1:])
    frozen, frozen_sha = read_doc(CAPSULE / "FROZEN.json")
    need(frozen_sha == FROZEN_SHA, "Independent named freeze drift")
    release, release_sha = read_doc(release_path)
    files = release["files"]
    need(files["FROZEN.json"] == frozen_sha, "Release differs from original freeze")
    checker_sha = sha256((ROOT / "lcl/verify.py").read_bytes()).hexdigest()
    need(files["lcl.verify"] == checker_sha, "Original checker identity changed")
    launch, launch_sha = read_doc(attempt / "launch.json")
    need(launch["release_sha256"] == release_sha and launch["checkpoint"] == release["checkpoint"],
         "Launch is not the authorized release")
    allocation, allocation_sha = read_doc(attempt / "allocation.json")
    names = [j["job"] for j in frozen["jobs"]]
    need(launch["job_order"] == names and allocation["unevaluated"] ==
         [name for name in names if name not in allocation["lift"]], "Source or lift roster differs")
    need(set(allocation["source"]) == set(names[:len(allocation["source"])]),
         "Source occurrence order is not an exact prefix")
    seal_path = attempt / "source_seal.json"
    if seal_path.exists():
        source_seal, source_seal_sha = read_doc(seal_path)
        need(source_seal["status"] == {name: r["status"] for name,r in allocation["source"].items()} and
             set(source_seal["status"]) == set(names) and
             set(source_seal["sha256"]) == {n for n, status in source_seal["status"].items()
                                            if status == "COMPLETE"} and
             "INVALID" not in source_seal["status"].values(), "Malformed global source-only seal")
        sealed_order = [name for name in names if name in source_seal["sha256"]]
        need(set(allocation["lift"]) == set(sealed_order[:len(allocation["lift"])]),
             "Target evaluation appeared outside the sealed source order")
    else:
        need(not allocation["lift"], "Target receipts appeared before source-only seal")
        source_seal = source_seal_sha = None
    old_recipe = old_independent_recipe()
    historical = {j["job"]: j for j in frozen["historical_context"]}
    jobs = []
    totals = Counter()
    native_totals = Counter()
    for job in frozen["jobs"]:
        name = job["job"]
        original = job["original"]["graph"]
        graph_identity(original)
        for log in job["deletion_logs"]:
            check_deletion(original, log)
        if name not in allocation["source"]:
            jobs.append({"job": name, "status": "UNVISITED"})
            continue
        jdir = attempt / name
        sc = allocation["source"][name]
        sr = native_receipt(job, jdir, "source", sc, files)
        sources, catalog, finals, geometry = audit_sources(job, jdir, sc, old_recipe, source_seal)
        lr = None
        lc = allocation["lift"].get(name)
        if lc and lc["status"] != "UNVISITED":
            need(catalog is not None and source_seal is not None, "Lift appears without a sealed source")
            lr = native_receipt(job, jdir, "lift", lc, files, sc["cumulative"], source_seal["sha256"][name])
            lift = audit_lifts(job, jdir, lc, catalog, finals, geometry, historical.get(name))
        else:
            lift = {"status": "UNVISITED"}
        spend = lr or sr
        for k, v in spend["cumulative"].items():
            if k == "combined_commit":
                native_totals[k] = max(native_totals[k], v)
            else:
                native_totals[k] += v
        count = (lift if lr else sources)["trace"]["charged_counters"]
        for key, bound in (("source", job["bounds"]["source_proposals_compact_upper"]),
                           ("final", job["bounds"]["final_source_slots_upper"]),
                           ("lift", job["bounds"]["cut_assignments_upper"])):
            need(0 <= count[key] <= bound, f"Independently frozen per-original {key} bound exceeded")
            totals[f"charged_{key}"] += count[key]
        totals["logical_operations"] += STARTUP + SRC_OPS*count["source"] + FINAL_OPS*count["final"] + LIFT_OPS*count["lift"]
        totals["source_positives_delta_zero"] += sum(s["delta"] == 0 for s in finals)
        totals["final_sources_with_validated_lineage"] += len(finals)
        totals["verified_named_positives"] += lift.get("checked_named_positives", 0)
        totals["sampled_lift_adverse_receipts"] += lift.get("sampled_adverse", 0)
        totals["symbolically_excluded_positions"] += lift.get("symbolic_exclusion_positions", 0)
        totals["matched_completed_contexts"] += lift.get("matched_comparison", {}).get("matched_completed_contexts", 0)
        totals["positive_tuples"] += lift.get("matched_comparison", {}).get("union_positive_tuples_including_baseline", 0)
        totals["checked_recorded_scores"] += sources["metrics"].get("reconstructed_recorded_scores", 0)
        totals["completed_lift_jobs"] += lift["status"] == "COMPLETE"
        jobs.append({"job": name, "status": lift["status"], "sources": sources, "lifts": lift,
                     "native_source": sr, "native_lift": lr,
                     "metadata": job["metadata"], "distinct_final_B_delta_by_arm": {
                         arm: [[b, delta, amount] for (b, delta), amount in sorted(
                             Counter((s["B"], s["delta"]) for s in finals if s["arm"] == arm).items())]
                         for arm in ("D", "S", "baseline")
                     }})
    verdict = {
        "status": "PASS_RETAINED_SCOPE", "evidence_grade": "PROVISIONAL", "frozen_sha256": frozen_sha,
        "checker_sha256": checker_sha, "release_sha256": release_sha, "launch_sha256": launch_sha,
        "source_seal_sha256": source_seal_sha, "allocation_sha256": allocation_sha,
        "qualification_scope": (
            "All retained final lineages and cutoff ties verified independently from recorded source rows. "
            "Every retained positive checked against its actual original and each distinct adverse code sampled "
            "per visited source. All observed intent, counters, source seal and native receipts reconciled. "
            "Unretained score verification is bounded to comparable priority rows and an adverse selection; "
            "neither the untested library nor all rejected lift verdicts were replayed."
        ),
        "totals": dict(totals), "native_allocations": dict(native_totals), "jobs": jobs,
    }
    with output.open("xb") as sink:
        sink.write(wire(verdict)+b"\n")
    print(json.dumps({"status": verdict["status"], **totals}, sort_keys=True))


if __name__ == "__main__":
    main()
