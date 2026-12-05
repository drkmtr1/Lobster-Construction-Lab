"""Independent readback of retained D354 records, without source traversal."""

from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
import sys
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = ROOT / "runs" / "d354-20261205T0745Z-r1"
ACCEPTANCE = "f527d0b15eb72a4a749363ee9007787f54723910"
CHECKER_DIGEST = "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"
IDS = ["case-{:02d}".format(i) for i in range(1, 7)]
EXPECTED = [(11, 16), (11, 15), (12, 17), (13, 27), (13, 16), (14, 24)]
LEVELS = {"R_s", "C", "P"}
LIMITS = dict(cpu=5100, wall=7140, read=2 << 30, write=256 << 20,
              raw=64 << 20, memory=2 << 30, attempts=340_000_000, events=129_000_000_000)
CUSTODY_BINDINGS = {
    "SOURCE_FREEZE.json", "REGISTRATION.json", "FIXTURES.json", "ISSUED_PROFILES.json",
    "EXECUTION_ALLOWLIST.md", "QUALIFICATION.json", "MATH_REVIEW.md",
    "IMPLEMENTATION_REVIEW.md", "ADMISSION.md",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_dict(items):
    values = dict(items)
    require(len(values) == len(items), "Duplicate JSON key")
    return values


def reject_constant(value):
    raise ValueError("Nonfinite JSON value: " + value)


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_dict, parse_constant=reject_constant)


def read(path):
    return parse(path.read_bytes())


def sha(path):
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def edge(u, v):
    return tuple(sorted((u, v)))


def edges(graph):
    return {edge(u, v) for u, v in graph["edges"]}


def verify_graph(graph, checker):
    report = checker.verify_graph(graph)
    require(report["valid"] is True, "Unchanged checker rejected graph")
    return report["graph_digest"]


def checked_labels(graph, labels, checker):
    n = len(graph["vertices"])
    require(set(labels) == set(graph["vertices"])
            and all(type(x) is int for x in labels.values())
            and set(labels.values()) == set(range(n)), "Invalid named label inventory")
    distances = [abs(labels[u] - labels[v]) for u, v in graph["edges"]]
    require(sorted(distances) == list(range(1, n)), "Incorrect literal difference inventory")
    verdict = checker.verify_certificate(graph, labels, verify_graph(graph, checker))
    require(verdict["valid"] is True, "Unchanged checker rejected witness")
    return len(distances)


def check_both(case, labels, checker, counts):
    reverse = {case["reversal_map"][name]: value for name, value in labels.items()}
    counts["original_differences"] += checked_labels(case["original"], labels, checker)
    counts["reversal_differences"] += checked_labels(case["reversal"], reverse, checker)
    counts["certificate_pairs"] += 1


def shell_candidates(shell, host_set, m):
    incidence = Counter(v for e in shell for v in e)
    if sorted(incidence.values()) == [1, 1, 1, 3]:
        center = next(v for v in incidence if incidence[v] == 3)
        leaves = sorted(set(incidence) - {center})
        candidates = (("A", dict(zip((center, *leaves), (0, *values), strict=True)))
                      for values in permutations((m, m - 1, m - 2)))
        ports = {0, m - 2}
    else:
        require(sorted(incidence.values()) == [1, 1, 2, 2], "Invalid connected shell")
        paths = []
        for start in sorted(v for v in incidence if incidence[v] == 1):
            path = [start]
            while len(path) < 4:
                path.append(next(v for v in incidence if v not in path
                                 and edge(v, path[-1]) in shell))
            paths.append(path)
        candidates = (("B", dict(zip(path, (m, 0, m - 1, 1), strict=True))) for path in paths)
        ports = {1, m - 1}
    return {(form, tuple(sorted(label_map.items()))) for form, label_map in candidates
            if {label_map[v] for v in host_set} <= ports}


def registration(case, expected, checker):
    original, reversal, rev = case["original"], case["reversal"], case["reversal_map"]
    n, count = expected
    actual_edges = edges(original)
    require(n == case["order"] == len(original["vertices"]) == len(reversal["vertices"])
            and set(rev) == set(original["vertices"]) and set(rev.values()) == set(reversal["vertices"])
            and {edge(rev[u], rev[v]) for u, v in actual_edges} == edges(reversal),
            "Wrong original or transported reversal")
    require(verify_graph(original, checker) == case["graph_sha256"]
            and verify_graph(reversal, checker) == case["reversal_sha256"], "Frozen graph digest changed")
    physical = set()
    for group in combinations(sorted(actual_edges), 3):
        # A three-edge subgraph of the already checked tree is connected iff it has four names.
        if len({v for e in group for v in e}) == 4:
            physical.add(frozenset(group))
    require(count == len(physical) == len(case["shells"]), "Physical shell inventory count")
    require({frozenset(edge(*e) for e in row["edges"]) for row in case["shells"]} == physical
            and [row["id"] for row in case["shells"]] == list(range(1, count + 1)),
            "Named physical shell inventory mismatch")
    eligible = {}
    for row in case["shells"]:
        shell = {edge(*e) for e in row["edges"]}
        names = {v for e in shell for v in e}
        root = row["root"]
        require(names == set(row["names"]) and root not in original["vertices"],
                "Shell names or synthetic quotient root changed")
        collapse = {v: root if v in names else v for v in original["vertices"]}
        residual, attachments = {}, set()
        for u, v in actual_edges - shell:
            a, b = collapse[u], collapse[v]
            require(a != b, "Collapsed unexpected chord")
            host = u if a == root else v if b == root else None
            residual[edge(u, v)] = (edge(a, b), host)
            if host is not None:
                attachments.add((host, v if host == u else u))
        quotient = row["quotient"]
        require(len(row["inverse"]) == len(residual)
                and {edge(*x["original"]): (edge(*x["quotient"]), x["host"])
                     for x in row["inverse"]} == residual
                and set(quotient["vertices"]) == set(collapse.values())
                and edges(quotient) == {v[0] for v in residual.values()}, "Wrong physical quotient inverse")
        verify_graph(quotient, checker)
        allowed = shell_candidates(shell, {host for host, _ in attachments}, n - 1)
        if allowed:
            eligible[row["id"]] = {"record": row, "attachments": attachments, "logs": allowed}
    require(len(eligible) > 0, "No independently identified safe A/B log")
    return eligible


def source_check(quotient, root, g, cuts):
    n = len(quotient["vertices"])
    require(set(g) == set(quotient["vertices"]) and all(type(x) is int for x in g.values())
            and set(g.values()) == set(range(n)) and g[root] == 0,
            "Malformed retained root-normalized source")
    result = []
    for cut in range(n):
        rotated = {v: (rank - cut) % n for v, rank in g.items()}
        weights = sorted(abs(rotated[u] - rotated[v]) for u, v in quotient["edges"])
        if weights == list(range(1, n)):
            result.append(cut)
    require(result and cuts == result, "Retained quotient has wrong literal cut inventory")


def rooted_order(quotient, root):
    adjacent = {v: [] for v in quotient["vertices"]}
    for u, v in quotient["edges"]:
        adjacent[u].append(v)
        adjacent[v].append(u)
    queue = deque([root])
    owners = {root: root}
    while queue:
        u = queue.popleft()
        for v in sorted(adjacent[u]):
            if v not in owners:
                owners[v] = v if u == root else owners[u]
                queue.append(v)
    return owners


def log_key(form, labels):
    require(type(labels) is dict and all(type(x) is int for x in labels.values()),
            "Invalid shell labeling in log")
    return form, tuple(sorted(labels.items()))


def check_log(case, info, event, checker, counts):
    row = info["record"]
    q = row["quotient"]
    root = row["root"]
    g = event["ranks"]
    source_check(q, root, g, event["valid_cuts"])
    form, shell_map = event["pattern"], event["shell_labels"]
    require(log_key(form, shell_map) in info["logs"] and event["literal_checked"] is True,
            "Unbound safe-shell log")
    hits = set()
    outcomes = event["outcomes"]
    first = event["phase"] == "first"
    require(set(outcomes) == (LEVELS if first else {"P"}), "Wrong levels for retained log")
    offset = int(form == "B")
    n = len(g)
    original = case["original"]
    direct = shell_map | {v: rank + offset for v, rank in g.items() if v != root}
    if first:
        weights = {abs(direct[u] - direct[v]) for u, v in original["edges"]}
        direct_ok = weights == set(range(1, len(direct)))
        require((outcomes["R_s"]["labels"] is not None) == direct_ok,
                "Fixed-rank verdict disagrees with the literal original")
    components = rooted_order(q, root)
    for level, result in outcomes.items():
        require(type(result["certificate"]) is dict, "Missing retained certificate payload")
        labels = result["labels"]
        if labels is None:
            counts["retained_negative_occurrences"] += 1
            counts["negative_" + level] += 1
            continue
        require(all(labels.get(v) == x for v, x in shell_map.items()), "Witness altered the shell")
        bits = {}
        for v, rank in g.items():
            if v == root:
                continue
            moved = labels[v] - offset
            require(moved in (rank, n - rank), "Label lies outside its complementary pair")
            if 2 * rank != n:
                bits[rank] = moved != rank
        require(all(bit == bits[n - rank] for rank, bit in bits.items()),
                "Complementary owners did not swap together")
        if level == "R_s":
            require(labels == direct, "Identity witness changed outside ranks")
        elif level == "C":
            for component in set(components.values()) - {root}:
                require(len({bits[g[v]] for v in components if components[v] == component
                             and g[v] in bits}) <= 1, "C witness changed part of a component")
        else:
            require(level == "P", "Unexpected reflection level")
        check_both(case, labels, checker, counts)
        counts["positive_" + level] += 1
        hits.add(level)
    require(not first or ("R_s" not in hits or "C" in hits) and ("C" not in hits or "P" in hits),
            "Fixed-source witness inclusion failed")
    require(first or hits == {"P"}, "Adaptive log did not retain its later P positive")
    counts["retained_log_occurrences"] += 1
    return hits


def trace_records(path):
    with path.open("rb") as stream:
        for raw in stream:
            require(raw.endswith(b"\n"), "Unsealed partial trace line")
            yield parse(raw)


def verdict(complete, has_witness):
    return "POSITIVE" if has_witness else "NONFINDING" if complete else "INCOMPLETE"


def check_trace(path, case, eligible, result, checker):
    first_ids = list(eligible)
    first_closed, adaptive_closed = {}, {}
    first_hits = set()
    adaptive_is_positive = False
    active_stage, active = None, None
    r_summary, u_summary, u_witness = None, None, None
    inventory = False
    traversal = []
    counts = Counter(certificate_pairs=0, original_differences=0, reversal_differences=0,
                     retained_log_occurrences=0, retained_negative_occurrences=0, trace_lines=0)

    def complete_first():
        return (list(first_closed) == first_ids
                and all(item["status"] != "INCOMPLETE" for item in first_closed.values()))

    def adaptive_ids():
        return [ident for ident, item in first_closed.items() if item["status"] == "FIRST_SOURCE"]

    for event in trace_records(path):
        counts["trace_lines"] += 1
        kind = event["kind"]
        if kind == "stage_begin":
            stage = event["stage"]
            require(active_stage is None and active is None
                    and (stage == "R" and counts["trace_lines"] == 1
                         or stage == "U" and r_summary is not None and u_summary is None
                         and r_summary["P"] == "NONFINDING"), "Wrong phase entry")
            active_stage = stage
            continue
        if kind == "shell_inventory":
            require(active_stage == "R" and not inventory and not traversal
                    and event["shell_count"] == len(case["shells"])
                    and event["eligible_shell_ids"] == first_ids, "Incomplete safe-shell inventory")
            inventory = True
            continue
        if kind == "quotient_begin":
            phase, ident = event["phase"], event["shell_id"]
            require(active_stage == "R" and inventory and active is None, "Unexpected quotient open")
            entry = {"attempts": 0, "balanced": 0, "sources": 0, "cursor": None}
            if phase == "first":
                require(list(first_closed) == first_ids[:len(first_closed)]
                        and len(first_closed) < len(first_ids) and ident == first_ids[len(first_closed)]
                        and not adaptive_closed, "Wrong first-source traversal sequence")
            else:
                todo = adaptive_ids()
                require(phase == "adaptive" and complete_first() and "P" not in first_hits
                        and not adaptive_is_positive and len(adaptive_closed) < len(todo)
                        and ident == todo[len(adaptive_closed)], "Unissued adaptive continuation")
                entry = first_closed[ident]["exit"]
            expected = eligible[ident]
            frozen, q = expected["record"], event["quotient"]
            menu = [log_key(pattern, label_map) for pattern, label_map in event["assignments"]]
            require(set(menu) == expected["logs"] and len(menu) == len(expected["logs"])
                    and {edge(*e) for e in event["shell"]} == {edge(*e) for e in frozen["edges"]}
                    and q["root"] == frozen["root"] and sorted(q["shell"]) == frozen["names"]
                    and q["vertices"] == frozen["quotient"]["vertices"]
                    and len(q["edges"]) == len(frozen["quotient"]["edges"])
                    and edges(q) == edges(frozen["quotient"])
                    and len(q["attachments"]) == len(expected["attachments"])
                    and {tuple(item) for item in q["attachments"]} == expected["attachments"],
                    "Wrong physical quotient, inverse or assignment menu")
            require((event["at_attempt_ordinal"], event["at_source_ordinal"], event["cursor"])
                    == (entry["attempts"], entry["sources"], entry["cursor"]), "Wrong resume cursor")
            active = {"phase": phase, "id": ident, "menu": menu, "logs": [], "ranks": None,
                      "entry": entry, "cuts": None, "positive": False}
            traversal.append(active)
            continue
        if kind in {"log_result", "quotient_end"}:
            require(active_stage == "R" and active is not None
                    and (event["phase"], event["shell_id"]) == (active["phase"], active["id"]),
                    "Unbound quotient row")
            phase, ident = active["phase"], active["id"]
            if kind == "log_result":
                key = log_key(event["pattern"], event["shell_labels"])
                g = event["ranks"]
                if phase == "first":
                    require(len(active["logs"]) < len(active["menu"])
                            and key == active["menu"][len(active["logs"])]
                            and active["ranks"] in (None, g), "First logs changed source or order")
                else:
                    row = eligible[ident]["record"]
                    order = list(rooted_order(row["quotient"], row["root"]))
                    prior = first_closed[ident]["ranks"]
                    require(not active["logs"] and
                            tuple(g[v] for v in order) > tuple(prior[v] for v in order),
                            "Adaptive record failed later-source identity check")
                active["logs"].append(key)
                active["ranks"], active["cuts"] = g, event["valid_cuts"]
                hits = check_log(case, eligible[ident], event, checker, counts)
                if phase == "first":
                    first_hits |= hits
                else:
                    active["positive"] = adaptive_is_positive = True
                continue
            status, cursor, entry = event["status"], event["cursor"], active["entry"]
            require(set(cursor) == {"attempts", "balanced", "sources", "cursor"}
                    and all(type(cursor[k]) is int and cursor[k] >= entry[k]
                            for k in ("attempts", "balanced", "sources"))
                    and cursor["sources"] <= cursor["balanced"] <= cursor["attempts"],
                    "Invalid quotient terminal cursor")
            gap = event["measurement"]["attempts"] - cursor["attempts"] + entry["attempts"]
            require(gap == 0 or status == "INCOMPLETE" and gap == 1, "Attempt/cursor mismatch")
            if phase == "first":
                require(status in {"FIRST_SOURCE", "NO_SOURCE", "INCOMPLETE"}
                        and cursor["sources"] <= 1, "Wrong first-source disposition")
                if status == "FIRST_SOURCE":
                    require(active["logs"] == active["menu"] and cursor["sources"] == 1
                            and cursor["cursor"] == active["ranks"], "Missing attempted first-source logs")
                if status == "NO_SOURCE":
                    require(not active["logs"] and cursor["sources"] == 0, "Missing source contradiction")
                if active["logs"]:
                    require(cursor["sources"] == 1 and cursor["cursor"] == active["ranks"],
                            "First log discrepancy in sealed prefix")
                first_closed[ident] = active
            else:
                require(status in {"POSITIVE", "EXHAUSTED", "INCOMPLETE"}
                        and (status == "POSITIVE") == active["positive"], "Wrong adaptive disposition")
                if status == "POSITIVE":
                    require(cursor["sources"] > entry["sources"]
                            and active["ranks"] == cursor["cursor"], "Adaptive source/cursor mismatch")
                adaptive_closed[ident] = active
            active["status"], active["exit"], active["limit"] = status, cursor, event["limit"]
            active = None
            continue
        if kind == "positive":
            require(active_stage == "U" and u_witness is None
                    and event["level"] == "U" and event["literal_both"] is True, "Unbound U positive")
            u_witness = event["witness"]
            check_both(case, u_witness["labels"], checker, counts)
            continue
        require(kind == "stage_end" and active_stage == event["stage"] and active is None,
                "Unknown record or unmatched stage end")
        if active_stage == "R":
            done = inventory and complete_first()
            if not done or "P" in first_hits:
                adaptive = "UNVISITED"
            elif adaptive_is_positive:
                adaptive = "POSITIVE"
            else:
                exhausted = list(adaptive_closed) == adaptive_ids() and all(
                    group["status"] == "EXHAUSTED" for group in adaptive_closed.values())
                adaptive = "NONFINDING" if exhausted else "INCOMPLETE"
            r_summary = {"first_source": "COMPLETE" if done else "INCOMPLETE",
                         "adaptive": adaptive,
                         "P": verdict(done and adaptive == "NONFINDING",
                                      "P" in first_hits or adaptive_is_positive)}
            r_summary.update({"first_" + level: verdict(done, level in first_hits) for level in LEVELS})
            require(event["outcomes"] == r_summary, "Stage disposition disagrees with retained history")
        else:
            u_summary = event["status"]
            require(u_summary in {"POSITIVE", "NO_POSITIVE_RETAINED", "INCOMPLETE"}
                    and (u_summary == "POSITIVE") == (u_witness is not None)
                    and event.get("witness") == u_witness, "U terminal does not bind the positive record")
        active_stage = None

    if "outcomes" in result:
        require(r_summary is not None and result["outcomes"] == r_summary | {"U": u_summary or "UNVISITED"},
                "Terminal summary disagrees with retained stage outcomes")
    if result["status"] == "PROVISIONAL":
        require(active_stage is None and active is None and r_summary is not None
                and (r_summary["P"] != "NONFINDING" or u_summary is not None)
                and "outcomes" in result and "INCOMPLETE" not in result["outcomes"].values(),
                "Incomplete trace presented as a provisional complete result")
    return {"counts": dict(counts), "quotient_records": traversal, "reconstruction_outcomes": r_summary,
            "U": u_summary, "open_stage": active_stage,
            "open_quotient": None if active is None else [active["phase"], active["id"]]}


def release_check():
    release_file = HERE / "RELEASE.json"
    freeze_file = HERE / "SOURCE_FREEZE.json"
    release, freeze = read(release_file), read(freeze_file)
    require(release["task"] == "D354" and release["identity"] == freeze["acceptance"] == ACCEPTANCE
            and release["initial_jobs"] == len(IDS) and set(release["bindings"]) == CUSTODY_BINDINGS
            and Path(freeze["scratch"]) == RUN, "Incorrect freeze or scientific release")
    for name, digest in release["bindings"].items():
        require(sha(HERE / name) == digest, "Release binding changed: " + name)
    for category in ("inputs", "sources", "dependencies", "runtime"):
        for name, digest in freeze[category].items():
            require(sha(HERE / name) == digest, "Frozen binding changed: " + name)
    require(read(HERE / "QUALIFICATION.json")["status"] == "EXECUTED_PASS"
            and "D354_D1_EXECUTED_PASS" in (HERE / "ADMISSION.md").read_text(encoding="utf-8"),
            "Executed admission record is missing")
    return sha(release_file), sha(freeze_file), freeze


def actual_manifest_receipt(job, case, row, report, release_digest, freeze_digest, frozen_python):
    cfg_path, folder = RUN / (job + ".json"), RUN / job
    cfg = read(cfg_path)
    require(cfg == {"mode": "science", "operand": case["id"], "id": job, "freeze": freeze_digest,
                    "release": release_digest, "limits": LIMITS}, "Physical plan changed: " + job)
    receipt_file = folder / "receipt.json"
    receipt_sha = sha(receipt_file)
    require(read(receipt_file) == report and report["id"] == job, "Mismatched actual receipt: " + job)
    disposition_file = RUN / (job + "-DISPOSITION.json")
    require(read(disposition_file) == row, "Campaign disposition changed: " + job)
    plan_digest = sha(cfg_path)
    require(report["config_sha256"] == plan_digest, "Plan/native receipt hash mismatch: " + job)
    identity = {"plan_sha256": plan_digest, "receipt_sha256": receipt_sha,
                "disposition_sha256": sha(disposition_file)}
    if row["result"]["status"] == "INCOMPLETE_UNSEALED":
        identity["observations"] = "Unsealed job. No scientific result trusted by this audit."
        for artifact in ("ready.json", "go.json", "trace.jsonl", "result.json"):
            if (folder / artifact).is_file():
                identity[artifact] = sha(folder / artifact)
        return identity, None
    result_path = folder / "result.json"
    result, trace = read(result_path), folder / "trace.jsonl"
    ready = read(folder / "ready.json")
    require(result == row["result"] and result["id"] == job and result["config_sha256"] == plan_digest
            and result["status"] in {"PROVISIONAL", "INCOMPLETE"}
            and sha(result_path) == report["result_sha256"] and sha(trace) == result["trace_sha256"]
            and trace.stat().st_size == result["trace_bytes"]
            and ready == read(folder / "go.json") == report["ready_identity"]
            and ready["config_sha256"] == plan_digest and ready["python"] == frozen_python
            and type(ready["pid"]) is int and ready["pid"] > 0,
            "Worker, literal trace or result custody mismatch: " + job)
    drain = report["drain"]
    require(type(report["returned"]) is int and report["returned"] == 0 and drain["job"]["active"] == 0
            and drain["job"]["started"] == 1 and drain["pids"] == []
            and report["observed_cap_violation"] is False and "controller_error" not in report
            and (report["termination"] is None or result["status"] == "INCOMPLETE"),
            "Native terminal, stop or drain mismatch: " + job)
    require(set(result["counts"]) == {"attempts", "events"}
            and all(type(v) is int and 0 <= v <= LIMITS[k] for k, v in result["counts"].items()),
            "Incorrect terminal operation counts: " + job)
    identity.update(result_sha256=report["result_sha256"], trace_sha256=result["trace_sha256"],
                    trace_bytes=result["trace_bytes"], ready_sha256=sha(folder / "ready.json"),
                    go_sha256=sha(folder / "go.json"))
    return identity, result


def check_account(start, terminal):
    require(start["custody_reserve_per_started_case_bytes_each_direction"] == 2 << 20,
            "Custody reserve changed")
    calculated = {}
    for field, cap in (("read_bytes", 12 << 30), ("write_bytes", 1536 << 20)):
        current, aggregate = 0, 0
        gaps = []
        for row in terminal["jobs"]:
            if not {"outer_before", "outer_after"} <= row.keys():
                continue
            before, after = row["outer_before"][field], row["outer_after"][field]
            require(type(before) is int and type(after) is int and current <= before <= after
                    and row[field] == after - before, "Native window sequence or delta mismatch")
            aggregate += after - before
            gaps.append({"job": row["id"], "before": before - current})
            current = after
        total = terminal["outer"][field]
        reserved = (2 << 20) * len(terminal["booked"])
        require(type(total) is int and total >= current, "Wrong campaign native total")
        tail = total - current
        require(aggregate + sum(gap["before"] for gap in gaps) + tail == total,
                "Native window and between-job activity failed reconciliation")
        calculated[field] = {"native": total, "job_windows": aggregate, "gaps": gaps,
                             "tail": tail, "reserved": reserved, "charge": total + reserved}
        require(total + reserved <= cap or terminal["outer_cap_failure"] is not None,
                "Unrecorded campaign I/O overage")
    require(calculated == terminal["outer_aggregate_io"], "Campaign I/O summary changed")
    return calculated


def main():
    require(sys.argv[1:] in ([], ["--audit-prefix"]), "Expected no arguments or --audit-prefix")
    release, freeze, frozen = release_check()
    checker_path = ROOT / "lcl" / "verify.py"
    require(sha(checker_path) == CHECKER_DIGEST, "Unchanged original-target checker identity failed")
    checker = ModuleType("d354_retained_checker")
    exec(compile(checker_path.read_bytes(), str(checker_path), "exec"), checker.__dict__)
    registry = HERE / "REGISTRATION.json"
    cases = read(registry)["originals"]
    issued = read(HERE / "ISSUED_PROFILES.json")
    require(list(zip(issued["expected_order"], issued["expected_H"], strict=True)) == EXPECTED
            and [case["original"]["profile"] for case in cases] == issued["profiles"]
            and [case["reversal"]["profile"] for case in cases]
            == [profile[::-1] for profile in issued["profiles"]], "Issued profile binding changed")
    start_path, terminal_path = RUN / "DISCOVERY_START.json", RUN / "DISCOVERY_RESULT.json"
    start, terminal = read(start_path), read(terminal_path)
    require([case["id"] for case in cases] == start["originals"] == IDS
            and start["registry"] == sha(registry) and start["release"] == terminal["release"] == release
            and terminal["qualifying_reruns"] == 0, "Campaign start, roster or terminal identity mismatch")
    expected_jobs = ["science-" + ident for ident in IDS]
    booked = terminal["booked"]
    rows = terminal["rows"]
    require(booked == expected_jobs[:len(booked)] and len(booked) <= len(IDS)
            and [r["id"] for r in terminal["jobs"]] == booked[:len(terminal["jobs"])]
            and [r["job"] for r in rows] == booked[:len(rows)]
            and [r["original"] for r in rows] == IDS[:len(rows)]
            and terminal["unvisited"] == IDS[len(booked):]
            and terminal["uncertain_booked"] == booked[len(rows):]
            and all(r["result"]["status"] != "INCOMPLETE_UNSEALED" for r in rows[:-1]),
            "Missing, duplicate or out-of-order scientific disposition")
    campaign_complete = (len(rows) == 6 and terminal["stop_gate"] is None
                         and terminal["outer_cap_failure"] is None
                         and all(r["result"]["status"] != "INCOMPLETE_UNSEALED" for r in rows))
    require(campaign_complete or sys.argv[1:] == ["--audit-prefix"],
            "Campaign custody incomplete. Use explicit prefix audit.")
    accounting = check_account(start, terminal)
    reports = {r["id"]: r for r in terminal["jobs"]}
    audited = []
    for i, case in enumerate(cases):
        eligible = registration(case, EXPECTED[i], checker)
        if i >= len(rows):
            status = "UNCERTAIN_BOOKED" if expected_jobs[i] in booked else "UNVISITED"
            item = {"original": case["id"], "status": status}
            if status == "UNCERTAIN_BOOKED":
                job = expected_jobs[i]
                artifacts = [RUN / (job + ".json"), RUN / job / "receipt.json",
                             RUN / job / "trace.jsonl", RUN / job / "result.json"]
                if job in reports:
                    require(read(RUN / job / "receipt.json") == reports[job],
                            "Uncertain job receipt changed: " + job)
                item["unsealed_artifact_hashes"] = {
                    path.relative_to(RUN).as_posix(): sha(path) for path in artifacts if path.is_file()}
            audited.append(item)
            continue
        row = rows[i]
        job = row["job"]
        evidence, result = actual_manifest_receipt(job, case, row, reports[job],
                                                  release, freeze, frozen["python"])
        if result is not None:
            evidence.update(check_trace(RUN / job / "trace.jsonl", case, eligible, result, checker))
        audited.append({"original": case["id"], "job": job, "status": row["result"]["status"],
                        "eligible_shell_ids": list(eligible), "evidence": evidence})
    document = {
        "schema": 1, "task": "D354", "evidence_level": "PROVISIONAL",
        "status": "PASS_RETAINED_RECORDS" if campaign_complete else "PARTIAL_RETAINED_RECORDS",
        "release_sha256": release, "start_sha256": sha(start_path), "terminal_sha256": sha(terminal_path),
        "checker_sha256": CHECKER_DIGEST, "outer_io": accounting, "stop_gate": terminal["stop_gate"],
        "rows": audited,
        "scope": ["Actual native receipt and trace binding", "Complete structural shell and first-log menus",
                  "Literal global cuts on retained ranks", "Literal named positive and reversal evidence",
                  "Later adaptive source identity where retained"],
        "limitations": ["No independent replay of source traversal or comparative search",
                        "No independent proof of a C or P negative from a recorded negative payload",
                        "Incomplete, uncertain and unvisited results retain those dispositions"],
    }
    with (RUN / "AUDIT.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(document, stream, sort_keys=True, separators=(",", ":"), allow_nan=False)
        stream.write("\n")
    print(document["status"])


if __name__ == "__main__":
    main()
