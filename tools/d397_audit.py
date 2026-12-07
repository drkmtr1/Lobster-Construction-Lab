"""Independent retained D397 audit. Import no constructor, producer, or search engine."""

from collections import Counter, defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate, verify_graph


CAPSULE = ROOT / "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION"
FROZEN_SHA = "de6765ffff00b35e591040bf5d38e9fe2e0a77c71a7d69c6a85dbadf15f617df"
CHUNK_SIZE = 32
PER_JOB = 1_000_000
PER_START = 65_536
PER_CANDIDATE = 3_200
MAX_FRAME = 32 << 10
MAX_RAW = 16 << 20


def need(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def read_document(path, ceiling):
    need(path.stat().st_size <= ceiling, f"Oversized retained document {path}")
    raw = path.read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def original_graph(graph):
    return {"vertices": graph["names"], "edges": graph["edges"], "spine": graph["spine"]}


def adjacency(graph):
    adjacent = {v: [] for v in graph["names"]}
    for u, v in graph["edges"]:
        adjacent[u].append(v)
        adjacent[v].append(u)
    return adjacent


def parent_tree(adjacent, root):
    parents = {root: None}
    queue = deque([root])
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in adjacent[u]:
            if v not in parents:
                parents[v] = u
                queue.append(v)
    sizes = dict.fromkeys(order, 1)
    for u in reversed(order[1:]):
        sizes[parents[u]] += sizes[u]
    return parents, sizes


def check_incidence(original, log):
    q = log["source"]
    missing = set(log["removed"])
    old_edges = [edge for edge in original["edges"] if missing.isdisjoint(edge)]
    new_edges = [edge for edge in original["edges"] if not missing.isdisjoint(edge)]
    need([v for v in original["names"] if v not in missing] == q["names"] and old_edges == q["edges"],
         "Registered source is not the literal induced tree")
    need(new_edges == log["restored_edges"], "Registered incidence is not exact")
    boundary_count = sum(len(missing.intersection(edge)) == 1 for edge in new_edges)
    arity = len(missing)
    need((arity, boundary_count) == {"single": (1, 1), "two-leaf": (2, 2),
                                   "terminal-arm": (2, 1)}[log["kind"]],
         "Registered deletion type differs from named incidences")
    result = verify_graph(original_graph(q))
    need(result["valid"], "Invalid caller-retained source graph")
    return result["graph_digest"]


def independent_recipe(q, orientation, branch_order):
    """Construct from rooted subtree sizes and the D384 reservoir partitions."""
    adjacent = adjacency(q)
    core = {u for u, incident in adjacent.items() if len(incident) >= 2}
    if len(core) <= 1:
        root = next(iter(core)) if core else q["names"][-1 if orientation else 0]
        ordered = [root] + sorted(adjacent.keys() - {root}, reverse=orientation)
        return dict(zip(ordered, range(len(ordered)))), [root], [], [], ()
    spine = list(reversed(q["spine"])) if orientation else q["spine"]
    need(set(spine) <= core, "D384 spine escaped the core")
    parents, sizes = parent_tree(adjacent, spine[0])
    labels = {spine[0]: 0}
    direction = 1
    formula, atoms, reservoirs = [], [], []
    for i, u in enumerate(spine):
        children = {v for v in adjacent[u] if parents[v] == u}
        next_host = spine[i + 1] if i + 1 < len(spine) else None
        if next_host is not None:
            need(next_host in children, "Incorrect actual spine orientation")
            children.remove(next_host)
        branches = sorted(children & core, reverse=branch_order == -1)
        directs = sorted(children - core)
        branch_leaves = [sorted(v for v in adjacent[w] if v != u) for w in branches]
        need(all(sizes[v] == 1 for group in branch_leaves for v in group), "Off-spine branch is nonterminal")
        quotas = [len(group) for group in branch_leaves]
        total = sum(quotas)
        count = len(branches)
        p = sizes[next_host] - 1 if next_host is not None else 0
        length = sizes[u] - 1
        need(length == total + count + len(directs) + (p + 1 if next_host is not None else 0),
             "Wrong independently rooted descendant capacity")
        h = labels[u]
        formula.append({"host": u, "h": h, "sign": direction, "L": length, "continuation": next_host,
                        "p": p, "branches": branches, "quotas": quotas, "T": total, "directs": directs})
        relative = dict(zip((v for group in branch_leaves for v in group), range(1, total + 1)))
        top = length - len(directs)
        relative.update(zip(branches, range(top, top - count, -1)))
        relative.update(zip(directs, range(top + 1, length + 1)))
        if next_host is not None:
            relative[next_host] = total + 1 if count else p + 1
            next_slots = range(total + 2, total + p + 2) if count else range(1, p + 1)
            reservoirs.append((next_host, {h + direction * slot for slot in next_slots}))
        need(labels.keys().isdisjoint(relative) and len(set(relative.values())) == len(relative),
             "Recipe duplicated a slot or an actual name")
        labels.update((v, h + direction * x) for v, x in relative.items())

        minus, plus = [], []
        if count:
            if next_host is not None:
                minus = [p + 1]
                plus = [total + 1] + list(range(total + p + 2, top))
            else:
                plus = list(range(total + 1, top))
            rank = 0
            for v, amount in zip(branches[:-1], quotas[:-1]):
                rank += amount
                minus.append(relative[v] - rank - 1)
        # Verify the atom net by a second route on the literal local edges.
        literal = Counter(relative[v] for v in [*branches, *directs])
        if next_host is not None:
            literal[relative[next_host]] += 1
            literal.update(range(1, p + 1))
        for v, children in zip(branches, branch_leaves):
            literal.update(abs(relative[v] - relative[w]) for w in children)
        literal.subtract(range(1, length + 1))
        net = Counter(plus)
        net.subtract(minus)
        need(all(literal[d] == net[d] for d in literal.keys() | net.keys()),
             "Literal reservoir replacement does not yield recorded atom form")
        atoms.append({"host": u, "plus": plus, "minus": minus})
        if next_host is not None and not count:
            direction = -direction
    for head, palette in reservoirs:
        descendants = set()
        for v in parents:
            probe = parents[v]
            while probe is not None and probe != head:
                probe = parents[probe]
            if probe == head:
                descendants.add(v)
        need({labels[v] for v in descendants} == palette, "Witnessed continuation leaves its actual reservoir")
    return labels, spine, formula, atoms, tuple(sorted(core))


def profile_screen(a, profile, arity):
    lower, upper = 1, len(a) + 1
    for threshold, surplus in enumerate(profile, 1):
        here = a[threshold - 1] if threshold <= len(a) else 0
        previous = a[threshold - 2] if 2 <= threshold <= len(a) + 1 else 0
        if (here > arity + 1 or surplus < -arity
                or surplus > here + (previous if arity == 2 else 0)):
            return [False, lower, upper]
        if arity == 1:
            if surplus == here:
                lower = max(lower, threshold + 1)
            if surplus == -1:
                upper = min(upper, threshold)
    return [lower <= upper, lower, upper]


def verify_start(q, source_digest, log, intent, row):
    labels, directed, formula, atoms, core_names = independent_recipe(q, intent["reverse"], intent["branch_order"])
    need(row["labels"] == labels and row["spine"] == directed and row["formula"] == formula and row["atoms"] == atoms,
         "Source recipe, physical labels or atoms differ")
    old = [abs(labels[u] - labels[v]) for u, v in q["edges"]]
    b = len(old)
    k = len(log["removed"])
    need(sorted(labels.values()) == list(range(b + 1)), "Source alphabet is wrong")
    multiplicity = [old.count(d) for d in range(1, b + 1)]
    profile = [sum(d <= t for d in old) - t for t in range(1, b + k + 1)]
    defect = b - len(set(old))
    need(row["weights"] == old and row["multiplicity"] == multiplicity and row["prefix"] == profile
         and row["defect"] == defect, "Source differences, multiplicities or profile differ")
    need(row["screen"] == profile_screen(multiplicity, profile, k), "Independent threshold screen differs")
    net = Counter()
    for atom in atoms:
        net.update(atom["plus"])
        net.subtract(atom["minus"])
    need(all(net[d] == (multiplicity[d - 1] - 1 if 1 <= d <= b else 0)
             for d in net.keys() | set(range(1, b + 1))), "Signed atom net is wrong")
    need(defect <= len(set(core_names) - set(directed)), "Defect exceeds directed branch bound")
    if not defect:
        need(verify_certificate(original_graph(q), labels, source_digest)["valid"], "Unchanged checker rejected source")
    return net


def descriptor(order, removed, ordinal):
    if len(removed) == 1:
        return [ordinal], list(removed)
    pair, swap = divmod(ordinal, 2)
    lower = 0
    while pair >= order - lower - 1:
        pair -= order - lower - 1
        lower += 1
        need(lower < order - 1, "Pair ordinal exceeds physical hole menu")
    holes = [lower, lower + pair + 1]
    return holes, list(reversed(removed)) if swap else list(removed)


def inspect_candidate(original, original_digest, log, start, code, ordinal):
    names = original["names"]
    holes, assignments = descriptor(len(names), log["removed"], ordinal)
    cuts = [hole - i for i, hole in enumerate(holes)]
    ranking = sorted(set(range(len(names))) - set(holes))
    labels = start["labels"]
    lifted = {v: ranking[labels[v]] for v in labels}
    lifted.update(zip(assignments, holes))
    restored_weights = [abs(lifted[u] - lifted[v]) for u, v in log["restored_edges"]]
    weights = [abs(lifted[u] - lifted[v]) for u, v in original["edges"]]
    first_mismatch = next((t for t in range(1, len(names)) if sum(w <= t for w in weights) != t), 0)
    allowed, lo, hi = start["screen"]
    if code == 0:
        need(first_mismatch == 0 and allowed and (len(holes) == 2 or lo <= restored_weights[0] <= hi),
             "Reported hit fails literal target or its necessary screen")
        certificate = verify_certificate(original_graph(original), lifted, original_digest)
        need(certificate["valid"] and certificate["edge_differences"] == weights,
             "Unchanged named-target checker rejected a reported positive")
    elif code == 64:
        need(not allowed and first_mismatch, "Source-profile exclusion is false")
    elif code == 65:
        need(allowed and len(holes) == 1 and not lo <= restored_weights[0] <= hi and first_mismatch,
             "Actual attachment interval exclusion is false")
    else:
        need(allowed and (len(holes) == 2 or lo <= restored_weights[0] <= hi) and first_mismatch == code,
             "Recorded first failed threshold differs from literal target")
    retained = []
    missing = {d for d, count in enumerate(start["multiplicity"], 1) if count == 0}
    repeated = {d for d, count in enumerate(start["multiplicity"], 1) if count > 1}
    for u, v in log["source"]["edges"]:
        d = abs(labels[u] - labels[v])
        new = abs(lifted[u] - lifted[v])
        if d in repeated or new in missing:
            retained.append({"edge": [u, v], "old": d, "changed_to": new})
    return {
        "candidate": ordinal, "cuts": cuts, "holes": holes, "assigned_names": assignments,
        "literal_first_failed_threshold": first_mismatch, "old_defect": start["defect"],
        "source_weights": start["weights"], "target_weights": weights,
        "restored_edges": log["restored_edges"], "restored_weights": restored_weights,
        "source_labels": labels, "target_labels": lifted,
        "missing_old_weights": sorted(missing), "repeated_old_weights": sorted(repeated),
        "affected_old_receipts": retained, "atoms": start["atoms"],
    }


def key_for(log, start, detail):
    geometry = "single"
    if len(detail["cuts"]) == 2:
        geometry = "coincident" if detail["cuts"][0] == detail["cuts"][1] else "distinct"
    old = detail["missing_old_weights"]
    restored = set(detail["restored_weights"])
    how = "graceful"
    if old:
        overlap = len(restored.intersection(old))
        how = "all_old_absences_restored" if overlap == len(old) else (
            "some_old_absences_restored" if overlap else "old_absences_filled_by_retained_edges")
    return f"{log['kind']}:{geometry}:defect-{start['defect']}:{how}"


def audit_job(job, slots, directory, native):
    original = job["original"]["graph"]
    result = verify_graph(original_graph(original))
    need(result["valid"], "Caller-retained original graph failed independent named verification")
    original_digest = result["graph_digest"]
    raw_job, job_sha = read_document(directory / "job.json", 512 << 10)
    need(raw_job == job and job_sha == native["job_sha256"], "Launched job differs from freeze")
    copies, _ = read_document(directory / "native.json", 64 << 10)
    need(copies == native, "Native accounting differs from the controller summary")
    measurement = native["measured"]
    controller = native["controller"]
    need(native["combined_cpu_100ns"] == controller["cpu_100ns"] + measurement["user_100ns"]
         + measurement["kernel_100ns"] and native["combined_read"] == controller["read_bytes"]
         + measurement["read_bytes"] and native["combined_write"] == controller["write_bytes"]
         + measurement["write_bytes"], "Native and controller counters do not reconcile")
    need(native["log_bytes"] == sum((directory / log).stat().st_size for log in ("stdout.txt", "stderr.txt")),
         "Native log size differs")
    raw_path = directory / "raw.jsonl"
    need(not raw_path.exists() or raw_path.stat().st_size <= MAX_RAW, "Raw body exceeds read cap")
    raw = raw_path.read_bytes() if raw_path.exists() else b""
    need(len(raw) == native["retained_raw_bytes"] and len(raw) <= MAX_RAW, "Raw body size differs")
    complete_bytes, separator, tail = raw.rpartition(b"\n")
    lines = complete_bytes.split(b"\n") if separator else []
    need(len(tail) < MAX_FRAME, "Oversized interrupted frame")
    source_digests = {log["ordinal"]: check_incidence(original, log) for log in job["deletion_logs"]}
    schedule = [(log, slot) for log in job["deletion_logs"] for slot in slots]
    active = None
    pending_intent = None
    terminal = None
    stage = "job"
    operations = charged = committed = start_intents = verified_starts = hits = adverse_samples = 0
    tally = Counter()
    motifs = {}
    sample_by_code = {}
    distinct_hits = set()
    start_summaries = []
    by_log = defaultdict(Counter)
    by_seed = defaultdict(Counter)
    outcome_counts = Counter()

    for line in lines:
        need(len(line) + 1 <= MAX_FRAME, "Raw frame exceeds bound")
        row = json.loads(line)
        need(encode(row) == line + b"\n", "Noncanonical or malformed immutable frame")
        event = row["type"]
        if event == "job":
            need(stage == "job" and row == {"type": "job", "job": job["job"], "operation_charge": PER_JOB},
                 "Missing or altered initial job charge")
            stage = "seed"
            operations = PER_JOB
        elif event == "start_intent":
            need(stage == "seed" and start_intents < len(schedule), "Unexpected start intent")
            log, slot = schedule[start_intents]
            need(row == {"type": event, "start": start_intents, "log": log["ordinal"],
                         "operation_charge": PER_START, **slot}, "Start intent differs from frozen topology/rule")
            pending_intent = row
            start_intents += 1
            operations += PER_START
            stage = "start"
        elif event == "start":
            need(stage == "start" and row["start"] == start_intents - 1, "Uncharged source seed")
            net = verify_start(log["source"], source_digests[log["ordinal"]], log, pending_intent, row)
            verified_starts += 1
            by_log[log["ordinal"]]["started"] += 1
            by_seed["defective" if row["defect"] else "graceful"]["checked_starts"] += 1
            active = {"start": row, "offset": 0, "seen_codes": Counter(), "motifs": Counter()}
            pending_intent = None
            stage = "charge"
        elif event == "charge":
            need(stage == "charge" and row["start"] == start_intents - 1, "Misplaced candidate charge")
            amount = min(CHUNK_SIZE, log["cut_assignments_per_start"] - active["offset"])
            need(amount > 0 and row == {"type": event, "start": start_intents - 1, "offset": active["offset"],
                                      "count": amount, "operation_charge": amount * PER_CANDIDATE},
                 "Candidate chunk charge differs from frozen scope")
            pending_intent = row
            operations += PER_CANDIDATE * amount
            charged += amount
            stage = "commit"
        elif event == "commit":
            need(stage == "commit" and row["start"] == start_intents - 1 and row["offset"] == active["offset"],
                 "Uncharged or misordered candidate commit")
            codes = bytes.fromhex(row["codes"])
            need(len(codes) == pending_intent["count"] and row["codes"] == codes.hex(), "Chunk commit differs from charge")
            start = active["start"]
            seed = "defective" if start["defect"] else "graceful"
            for index, code in enumerate(codes, active["offset"]):
                need(0 <= code < len(original["names"]) or code in (64, 65), "Invalid candidate outcome byte")
                if code == 0 or code not in active["seen_codes"]:
                    detail = inspect_candidate(original, original_digest, log, start, code, index)
                    if code == 0:
                        hits += 1
                        by_log[log["ordinal"]]["checked_hits"] += 1
                        by_seed[seed]["checked_hits"] += 1
                        motif = key_for(log, start, detail)
                        active["motifs"][motif] += 1
                        tally[motif] += 1
                        distinct_hits.add((log["ordinal"], tuple(sorted(start["labels"].items())),
                                           tuple(detail["holes"]), tuple(detail["assigned_names"])))
                        motifs.setdefault(motif, {"log": log["ordinal"], "start": row["start"], **detail})
                    else:
                        adverse_samples += 1
                        sample_by_code.setdefault(str(code), {
                            "log": log["ordinal"], "start": row["start"], "candidate": index,
                            "cuts": detail["cuts"], "actual_first_failed_threshold": detail["literal_first_failed_threshold"],
                            "restored_weights": detail["restored_weights"], "screen": start["screen"],
                        })
                active["seen_codes"][code] += 1
                outcome_counts[code] += 1
            active["offset"] += len(codes)
            committed += len(codes)
            by_log[log["ordinal"]]["committed"] += len(codes)
            by_seed[seed]["committed"] += len(codes)
            pending_intent = None
            stage = "charge" if active["offset"] != log["cut_assignments_per_start"] else "seed"
            if stage == "seed":
                start_summaries.append({"start": row["start"], "log": log["ordinal"], "defect": start["defect"],
                                        "source_net": {d: n for d, n in sorted(net.items()) if n},
                                        "screen": start["screen"], "outcomes": dict(active["seen_codes"]),
                                        "motifs": dict(active["motifs"])})
                active = None
        elif event == "terminal":
            need(stage == "seed" and start_intents == len(schedule), "Early or duplicate complete termination")
            need(row == {"type": event, "starts": start_intents, "proposals": charged, "hits": hits,
                         "operations": operations, "disposition": "COMPLETE"}, "Terminal totals differ")
            terminal = row
            stage = "done"
        else:
            raise ValueError(f"Unknown retained frame: {event}")

    diagnostic = None
    if not terminal and active:
        diagnostic = {"start": active["start"]["start"], "log": log["ordinal"], "offset": active["offset"],
                      "outcomes": dict(active["seen_codes"]), "motifs": dict(active["motifs"])}
    uncertain_tail = None
    if tail:
        # An undecodable tail cannot grant release or prove a candidate was
        # never started. Conservatively cover the next possible intent once.
        if stage == "job":
            operations = PER_JOB
            uncertain_tail = {"type": "job", "operation_charge": PER_JOB}
        elif stage == "seed" and start_intents < len(schedule):
            unresolved_log, unresolved_slot = schedule[start_intents]
            uncertain_tail = {"type": "start_intent", "start": start_intents, "log": unresolved_log["ordinal"],
                              "operation_charge": PER_START, **unresolved_slot}
            operations += PER_START
            start_intents += 1
        elif stage == "charge":
            amount = min(CHUNK_SIZE, log["cut_assignments_per_start"] - active["offset"])
            uncertain_tail = {"type": "charge", "start": start_intents - 1, "offset": active["offset"],
                              "count": amount, "operation_charge": PER_CANDIDATE * amount}
            operations += PER_CANDIDATE * amount
            charged += amount
    need(native["measured"]["active_processes"] == 0, "Native allocation had an undrained process")
    need(start_intents <= job["independent_start_slots"] and charged <= job["cut_assignment_slots"],
         "Native work exceeded frozen scope")
    if stage == "done":
        need(not tail and native["exit_code"] == 0 and native["stop"] is None and not native["hard_violation"]
             and committed == charged == job["cut_assignment_slots"], "Complete raw claim lacks clean native termination")
    return {
        "job": job["job"], "metadata": job["metadata"], "selection": job["selection"],
        "raw_sha256": sha256(raw).hexdigest(), "raw_bytes": len(raw), "job_sha256": job_sha,
        "original_digest": original_digest, "status": "COMPLETE" if terminal else "INCOMPLETE",
        "terminal_frame": terminal, "interrupted_tail_bytes": len(tail), "interrupted_tail_sha256": sha256(tail).hexdigest(),
        "committed_cut_assignments": committed, "charged_cut_assignments": charged,
        "unvisited_cut_assignments": job["cut_assignment_slots"] - charged, "charged_operations": operations,
        "pending_intent": pending_intent, "committed_start_seeds": verified_starts,
        "conservative_unsealed_intent": uncertain_tail,
        "charged_starts": start_intents, "unvisited_starts": len(schedule) - start_intents,
        "scoped_start_receipts": start_summaries, "active_start": diagnostic,
        "verified_named_positive_occurrences": hits, "distinct_positive_source_cut_assignments": len(distinct_hits),
        "adverse_samples": adverse_samples, "adverse_example_by_code": sample_by_code,
        "all_reported_outcome_codes": dict(outcome_counts), "by_log": dict(by_log), "by_seed": dict(by_seed),
        "positive_mechanism_counts": dict(tally), "first_positive_by_mechanism": motifs,
    }


def audit_attempt(raw_dir, release_path, frozen, checker_sha, expected_jobs, mode, failed_sources=None):
    release, release_sha = read_document(release_path, 512 << 10)
    need(release["mode"] == mode, "Retained release has the wrong allocation mode")
    if failed_sources is not None:
        need(release["failed_initial_files"] == failed_sources, "Recovery release does not bind the failed launch")
    need(release["files"]["FROZEN.json"] == FROZEN_SHA, "Release differs from retained original freeze")
    need(release["files"]["lcl.verify"] == checker_sha, "Original checker differs from release")
    launch, launch_sha = read_document(raw_dir / "launch.json", 64 << 10)
    allocation, allocation_sha = read_document(raw_dir / "allocation.json", 512 << 10)
    need(launch["checkpoint"] == release["checkpoint"] and launch["release_sha256"] == release_sha,
         "Launch differs from retained release")
    need(expected_jobs == launch["job_order"], "Launch differs from exact authorized job slice")
    jobs = {job["job"]: job for job in frozen["jobs"]}
    expected_cost = sum(PER_JOB + PER_START * jobs[j]["independent_start_slots"]
                        + PER_CANDIDATE * jobs[j]["cut_assignment_slots"] for j in expected_jobs)
    need(launch["max_operations"] == expected_cost and launch.get("mode", "D397 initial") == mode,
         "Launch capacity or mode is inconsistent")
    visited = allocation["jobs"]
    need(expected_jobs == [r["job"] for r in visited] + allocation["unvisited"], "Native job order, prefix or suffix differs")
    reports = [audit_job(jobs[item["job"]], frozen["start_slots"], raw_dir / item["job"], item["native"])
               for item in visited]
    identity = {"checkpoint": launch["checkpoint"], "release_sha256": release_sha, "launch_sha256": launch_sha,
                "allocation_sha256": allocation_sha, "launched_order": [r["job"] for r in visited],
                "unvisited_at_release_stop": allocation["unvisited"]}
    return reports, identity, visited


def native_totals(entries):
    return {
        "launched_original_occurrences": len(entries),
        "cpu_100ns": sum(row["native"]["combined_cpu_100ns"] for row in entries),
        "wall_ms": sum(row["native"]["combined_wall_ms"] for row in entries),
        "read_bytes": sum(row["native"]["combined_read"] for row in entries),
        "write_bytes": sum(row["native"]["combined_write"] for row in entries),
        "retained_raw_bytes": sum(row["native"]["retained_raw_bytes"] for row in entries),
        "log_bytes": sum(row["native"]["log_bytes"] for row in entries),
        "peak_tree_commit_bytes": max((row["native"]["measured"]["peak_tree_commit"] for row in entries), default=0),
    }


def check_allocation(totals):
    need(totals["launched_original_occurrences"] <= 9 and totals["cpu_100ns"] <= 2160 * 10_000_000
         and totals["wall_ms"] <= 2880 * 1000 and totals["read_bytes"] <= 5 << 30
         and totals["write_bytes"] <= 10 << 30 and totals["retained_raw_bytes"] <= 576 << 20
         and totals["peak_tree_commit_bytes"] <= 1 << 30 and totals["charged_operations"] <= 1_200_000_000,
         "An allocation's retained charges exceed D397 authority")


def main():
    args = list(map(Path, sys.argv[1:]))
    need(len(args) in (3, 7), "Usage: initial-raw audit-output initial-release [continued-I-raw continued-I-release R1-raw R1-release]")
    raw_dir, output, release_path = args[:3]
    frozen, frozen_sha = read_document(CAPSULE / "FROZEN.json", 512 << 10)
    need(frozen_sha == FROZEN_SHA, "Independent original freeze drift")
    checker_sha = sha256((ROOT / "lcl" / "verify.py").read_bytes()).hexdigest()
    order = [job["job"] for job in frozen["jobs"]]
    first, identities, occurrences = audit_attempt(raw_dir, release_path, frozen, checker_sha, order, "D397 initial")
    attempts = {"I": identities}
    invalidated = []
    if len(args) == 7:
        i_dir, i_release, r1_dir, r1_release = args[3:]
        need(len(first) == 1 and first[0]["job"] == order[0] and first[0]["raw_bytes"] == 0
             and first[0]["charged_starts"] == 0 and first[0]["charged_cut_assignments"] == 0,
             "Original invalidated scope does not match the startup-only failure")
        failed = first[0]
        stderr = (raw_dir / failed["job"] / "stderr.txt").read_bytes()
        need(b"FileNotFoundError" in stderr and b"job.json" in stderr
             and occurrences[0]["native"]["exit_code"] != 0,
             "The original invalidated attempt lacks the released startup-failure receipt")
        failed.update(status="INVALIDATED_BEFORE_START", startup_stderr_sha256=sha256(stderr).hexdigest(),
                      conservative_unrecorded_job_charge=PER_JOB)
        invalidated.append(failed)
        sources = {name: sha256((raw_dir / name).read_bytes()).hexdigest() for name in
                   ("allocation.json", "launch.json", "00008-single/native.json", "00008-single/stderr.txt")}
        remaining, i_identity, i_occurrences = audit_attempt(i_dir, i_release, frozen, checker_sha, order[1:],
                                                              "D397 I continuation", sources)
        replacement, r1_identity, r1_occurrences = audit_attempt(r1_dir, r1_release, frozen, checker_sha, order[:1],
                                                                "D397 R1", sources)
        reports = replacement + remaining
        attempts.update({"I_continuation": i_identity, "R1": r1_identity})
        by_allocation = {
            "I": {**native_totals(occurrences + i_occurrences),
                  "charged_operations": PER_JOB + sum(r["charged_operations"] for r in remaining)},
            "R1": {**native_totals(r1_occurrences), "charged_operations": sum(r["charged_operations"] for r in replacement)},
        }
    else:
        reports = first
        by_allocation = {"I": {**native_totals(occurrences),
                               "charged_operations": sum(r["charged_operations"] for r in reports)}}
    for measured in by_allocation.values():
        check_allocation(measured)
    totals = {
        key: sum(row[key] for row in reports)
        for key in (
            "committed_cut_assignments", "charged_cut_assignments", "unvisited_cut_assignments", "charged_operations",
            "committed_start_seeds", "charged_starts", "unvisited_starts", "verified_named_positive_occurrences",
            "distinct_positive_source_cut_assignments", "adverse_samples",
        )
    }
    entered = {report["job"] for report in reports}
    need(len(entered) == len(reports), "Selected final attempts duplicate a frozen original")
    omitted = [job for job in frozen["jobs"] if job["job"] not in entered]
    totals["unvisited_cut_assignments"] += sum(job["cut_assignment_slots"] for job in omitted)
    totals["unvisited_starts"] += sum(job["independent_start_slots"] for job in omitted)
    need(frozen["counts"]["cut_assignment_slots"] == totals["charged_cut_assignments"] + totals["unvisited_cut_assignments"],
         "Audit candidate accounting does not partition the frozen scope")
    need(frozen["counts"]["independent_start_slots"] == totals["charged_starts"] + totals["unvisited_starts"],
         "Audit source accounting does not partition the frozen scope")
    totals["reported_unresolved_cut_assignments"] = totals["charged_cut_assignments"] - totals["committed_cut_assignments"]
    totals["reported_unresolved_start_seeds"] = totals["charged_starts"] - totals["committed_start_seeds"]
    verdict = {
        "status": "PASS_RETAINED_SCOPE", "frozen_sha256": frozen_sha, "original_checker_sha256": checker_sha,
        "attempt_identities": attempts, "native_consumption_by_allocation": by_allocation,
        "invalidated_occurrences_excluded_from_mathematical_comparison": invalidated,
        "qualification_scope": "Recomputed every retained start and literal positive, sampled first adverse "
                               "receipt per start and byte code, checked all immutable counters and scope. "
                               "No full adverse identity replay or independent exhaustion claim.",
        "totals": totals, "jobs": reports, "wholly_unvisited_jobs": [job["job"] for job in omitted],
    }
    with output.open("xb") as file:
        file.write(encode(verdict))
    print(json.dumps({"status": verdict["status"], **totals}, sort_keys=True))


if __name__ == "__main__":
    main()
