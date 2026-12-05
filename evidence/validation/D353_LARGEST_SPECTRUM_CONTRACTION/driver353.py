"""Attributed serial controller for the exact D353 fixture and science scopes."""

from contextlib import ExitStack
import json
from math import isfinite
import os
import shutil
import sys
import time

import guard353 as guard
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot


GIB = 1 << 30
MIB = 1 << 20
SECTION = {"Q": (10_000_000, 500_000_000, 300, 420),
           "R": (320_000_000, 16_000_000_000, 1800, 2400),
           "U": (20_000_000, 1_000_000_000, 240, 360)}
FIXTURE_OUTCOMES = {"node-cap": "INCOMPLETE", "interrupt": "INCOMPLETE", "wall": "INCOMPLETE"}
NATIVE_FIXTURE_STOPS = {"interrupt": "interruption", "wall": "wall"}
FIXTURE_WITNESSES = {"singleton": {"s": 0}, "edge": {"a": 0, "b": 1},
                     "three": {"b": 0, "a": 1, "c": 2}}
COUNTERS = {"attempts", "events"}
CUSTODY_BYTES = 2 * MIB
CUSTODY_CPU = 0.25
CUSTODY_WALL = 0.5


def config(mode, operand, release=None):
    return {"id": ("qual-" if mode == "fixture" else "science-") + operand,
            "mode": mode, "operand": operand, "freeze": sha(guard.HERE / "SOURCE_FREEZE.json"),
            "release": release,
            "limits": guard.fixture_limits(operand) if mode == "fixture" else guard.science_limits()}


def attributed(native, outer, inner, pid, process, before):
    w = native.w
    inside = snapshot(native, inner, {pid: process})
    outside = snapshot(native, outer, {pid: process, os.getpid(): w.CurrentProcess()})
    require({child["pid"] for child in inside["pids"]} == {pid} and
            {child["pid"] for child in outside["pids"]} == {pid, os.getpid()} and
            inside["job"]["started"] == 1 and outside["job"]["started"] == before + 1 and
            inside["job"]["active"] == 1 and outside["job"]["active"] == 2,
            "UNATTRIBUTED_NATIVE_PROCESS")
    return {"inner": inside, "outer": outside}


def canonical_edges(edges):
    return {tuple(sorted(pair)) for pair in edges}


def validate_shell_assignments(assignments, reference, m):
    names = set(reference["names"])
    edges = canonical_edges(reference["edges"])
    degrees = {v: sum(v in edge for edge in edges) for v in names}
    star = max(degrees.values()) == 3
    size = 6 if star else 4
    require(len(assignments) == size and
            len({(kind, tuple(sorted(labels.items()))) for kind, labels in assignments}) == size,
            "INCOMPLETE_NAMED_SHELL_ASSIGNMENTS")
    spectra = {"A": ((0, m), (0, m - 1), (0, m - 2)),
               "B": ((m, 0), (0, m - 1), (m - 1, 1)),
               "C": ((m - 1, 0), (0, m), (m, 2))}
    for kind, labels in assignments:
        require(kind in ({"A"} if star else {"B", "C"}) and set(labels) == names and
                all(type(x) is int for x in labels.values()) and len(set(labels.values())) == 4,
                "ILLEGAL_NAMED_SHELL_ASSIGNMENT")
        labeled_edges = canonical_edges([[labels[u], labels[v]] for u, v in edges])
        require(labeled_edges == canonical_edges(spectra[kind]), "WRONG_NAMED_TOP_EDGES")


def verify_positive(cfg, level, witness, row, checker):
    require(type(witness) is dict and "labels" in witness, "INVALID_POSITIVE_RECORD")
    labels = witness["labels"]
    if cfg["mode"] == "fixture":
        original = guard.fixture_specs()[cfg["operand"]]["graph"]
        names = {v: "rev:" + v for v in original["vertices"]}
        reverse = {"vertices": list(names.values()),
                   "edges": [[names[u], names[v]] for u, v in original["edges"]]}
        require(level == "U" and labels == FIXTURE_WITNESSES[cfg["operand"]],
                "TINY_FIXTURE_EXPECTED_WITNESS")
    else:
        original, reverse, names = row["original"], row["reversal"], row["reversal_map"]
        if level != "U":
            shell_id = witness["shell_id"]
            require(type(shell_id) is int and 1 <= shell_id <= len(row["shells"]), "WITNESS_SHELL_ID")
            physical = row["shells"][shell_id - 1]
            q, g, t = witness["quotient"], witness["ranks"], witness["cut"]
            count = len(q["vertices"])
            require(canonical_edges(witness["shell"]) == canonical_edges(physical["edges"]) and
                    q["root"] == physical["root"] and q["vertices"] == physical["quotient"]["vertices"] and
                    canonical_edges(q["edges"]) == canonical_edges(physical["quotient"]["edges"]),
                    "POSITIVE_NAMED_QUOTIENT")
            require(set(g) == set(q["vertices"]) and all(type(x) is int for x in g.values()) and
                    set(g.values()) == set(range(count)) and g[q["root"]] == 0 and
                    type(t) is int and 0 <= t < count, "POSITIVE_SOURCE_RANKS")
            cuts = []
            for cut in range(count):
                h = {v: (value - cut) % count for v, value in g.items()}
                if sorted(abs(h[u] - h[v]) for u, v in q["edges"]) == list(range(1, count)):
                    cuts.append(cut)
            require(cuts == witness["valid_cuts"] and cuts and t == cuts[0] and
                    (level != "R0" or t in (0, 1)) and
                    witness["source_labels"] == {v: (x - t) % count for v, x in g.items()},
                    "POSITIVE_CUT_OR_LITERAL_SOURCE")
            m = len(original["edges"])
            kind, fixed = witness["pattern"], witness["shell_labels"]
            require(kind in {"A", "B", "C"} and set(fixed) == set(physical["names"]) and
                    all(type(value) is int for value in fixed.values()), "POSITIVE_SHELL_BINDING")
            weights = sorted(abs(fixed[u] - fixed[v]) for u, v in physical["edges"])
            require(weights == [m - 2, m - 1, m] and 0 in fixed.values() and
                    any({fixed[u], fixed[v]} == {0, m - 1} for u, v in physical["edges"]),
                    "POSITIVE_TOP_SPECTRUM_OR_NORMALIZATION")
            map_labels = {"A": {0, m - 2, m - 1, m}, "B": {0, 1, m - 1, m},
                          "C": {0, 2, m - 1, m}}
            require(set(fixed.values()) == map_labels[kind], "POSITIVE_SHELL_PATTERN")
            reconstructed = fixed | {v: x + int(kind == "B" or (kind == "C" and x > 1))
                                     for v, x in g.items() if v != q["root"]}
            require(labels == reconstructed, "BOUNDARY_RECONSTRUCTION_MISMATCH")
    require(set(labels) == set(names), "POSITIVE_ORIGINAL_NAMES")
    reverse_labels = {names[v]: x for v, x in labels.items()}
    for graph, values in ((original, labels), (reverse, reverse_labels)):
        digest = checker.verify_graph(graph)["graph_digest"]
        require(checker.verify_certificate(graph, values, digest)["valid"], "ACTUAL_CHECKER_REJECTED")


def _nonnegative_number(value):
    return type(value) in (int, float) and isfinite(value) and value >= 0


def _measurement(event, scope, cfg):
    result = event["measurement"]
    require(set(result) == {"attempts", "events", "worker_cpu", "worker_wall"} and
            all(type(result[k]) is int and 0 <= result[k] <= cfg["limits"][k] for k in COUNTERS)
            and all(_nonnegative_number(result[k]) for k in ("worker_cpu", "worker_wall")),
            "MALFORMED_SECTION_MEASUREMENT")
    if cfg["mode"] == "science":
        a, e, _, _ = SECTION[scope]
        require(result["attempts"] <= a and result["events"] <= e, "SECTION_COUNTER_OVERFLOW")
    return result


def validate_trace(cfg, path, result):
    row = (next(x for x in guard.registry() if x["id"] == cfg["operand"])
           if cfg["mode"] == "science" else None)
    active_stage, active_quotient = None, None
    found, stages, portions = {}, {}, []
    seen_ids = []
    inventory = False
    tiny_observed = False
    checker = None
    lines = 0
    with path.open("rb") as stream:
        for raw in stream:
            lines += 1
            event = json.loads(raw)
            require(type(event) is dict and record(event) == raw, "MALFORMED_TRACE_LINE")
            kind = event["kind"]
            if kind == "stage_begin":
                stage = event["stage"]
                require(active_stage is None and stage not in stages and stage in {"R", "U"},
                        "DUPLICATED_OR_OVERLAPPING_STAGE")
                if stage == "U" and row is not None:
                    require("R" in stages and stages["R"]["outcomes"]["R"]["status"] == "NONFINDING",
                            "UNRESTRICTED_FALLBACK_BEFORE_COMPLETE_NONFINDING")
                if stage == "U" and row is None:
                    require(tiny_observed, "TINY_SOURCE_CONTROL_MISSING")
                require(stage != "R" or row is not None, "RESEARCH_STAGE_ON_FIXTURE")
                active_stage = stage
            elif kind == "shell_inventory":
                require(active_stage == "R" and not inventory and not seen_ids and
                        event["shell_count"] == len(row["shells"]), "WRONG_COMPLETE_SHELL_INVENTORY")
                inventory = True
            elif kind == "quotient_begin":
                ident = event["shell_id"]
                require(active_stage == "R" and inventory and active_quotient is None and
                        type(ident) is int and ident == len(seen_ids) + 1 and ident <= len(row["shells"]),
                        "WRONG_QUOTIENT_ORDER")
                reference = row["shells"][ident - 1]
                q = event["quotient"]
                require(canonical_edges(event["shell"]) == canonical_edges(reference["edges"]) and
                        q["root"] == reference["root"] and q["vertices"] == reference["quotient"]["vertices"] and
                        canonical_edges(q["edges"]) == canonical_edges(reference["quotient"]["edges"]),
                        "QUOTIENT_NOT_BOUND_TO_SHELL")
                validate_shell_assignments(event["assignments"], reference, len(row["original"]["edges"]))
                seen_ids.append(ident)
                active_quotient = ident
            elif kind == "quotient_end":
                require(active_stage == "R" and active_quotient == event["shell_id"] and
                        event["status"] in {"COMPLETE", "POSITIVE_STOP", "INCOMPLETE"},
                        "UNMATCHED_QUOTIENT_END")
                totals = [event[key] for key in ("balanced_ranks", "cut_free_ranks", "circular_sources")]
                require(all(type(v) is int and v >= 0 for v in totals) and
                        totals[0] >= totals[1] + totals[2] and
                        (event["status"] == "INCOMPLETE" or totals[0] == totals[1] + totals[2]),
                        "INVALID_QUOTIENT_SOURCE_COUNTS")
                portions.append({"scope": "Q", "shell_id": active_quotient,
                                 "status": event["status"], "measurement": _measurement(event, "Q", cfg)})
                active_quotient = None
            elif kind == "positive":
                level = event["level"]
                require(level not in found and event["literal_both"] is True and
                        (active_stage == "U" and level == "U" or
                         active_stage == "R" and active_quotient is not None and level in {"R", "R0"}),
                        "UNBOUND_POSITIVE_EVENT")
                if level != "U":
                    require(event["witness"]["shell_id"] == active_quotient, "WITNESS_WRONG_ACTIVE_SHELL")
                if checker is None:
                    checker = verifier()
                verify_positive(cfg, level, event["witness"], row, checker)
                found[level] = event["witness"]
            elif kind == "stage_end":
                stage = event["stage"]
                require(active_stage == stage and active_quotient is None, "UNMATCHED_STAGE_END")
                if stage == "R":
                    opts = event["outcomes"]
                    require(set(opts) == {"R", "R0"}, "MALFORMED_R_OUTCOMES")
                    all_complete = (len(seen_ids) == len(row["shells"]) and
                                    all(x["status"] == "COMPLETE" for x in portions if x["scope"] == "Q"))
                    require(type(event["exhausted"]) is bool and
                            (not event["exhausted"] or all_complete), "UNSOUND_EXHAUSTION")
                    for level in ("R", "R0"):
                        actual = opts[level]
                        require(actual["status"] in {"POSITIVE", "NONFINDING", "INCOMPLETE"} and
                                (actual["status"] != "NONFINDING" or event["exhausted"]) and
                                (actual["status"] == "POSITIVE") == (level in found) and
                                actual.get("witness") == found.get(level), "R_DISPOSITION_TRACE_MISMATCH")
                    require("R0" not in found or "R" in found, "R0_WITHOUT_R")
                else:
                    require(event["status"] in {"POSITIVE", "NO_POSITIVE_RETAINED", "INCOMPLETE"} and
                            (event["status"] == "POSITIVE") == ("U" in found) and
                            event.get("witness") == found.get("U"), "U_DISPOSITION_TRACE_MISMATCH")
                stages[stage] = event
                portions.append({"scope": stage, "measurement": _measurement(event, stage, cfg)})
                active_stage = None
            elif kind == "tiny_quotient":
                count = 2 if cfg["operand"] == "three" else 1
                require(row is None and cfg["operand"] in FIXTURE_WITNESSES and
                        not tiny_observed and active_stage is None and not stages and
                        event == {"kind": "tiny_quotient", "balanced_ranks": count,
                                  "cut_free_ranks": 0, "circular_sources": count},
                        "TINY_SOURCE_CONTROL_MISMATCH")
                tiny_observed = True
            else:
                require(row is None and active_stage is None and
                        (kind, cfg["operand"]) in {("hand_check", "shell-maps"),
                                                   ("sharing_regression", "ipc")},
                        "UNREGISTERED_TRACE_OPERATION")
    if result["status"] != "INCOMPLETE":
        require(active_stage is None and active_quotient is None, "TRUNCATED_COMPLETED_TRACE")
    if cfg["mode"] == "science" and "outcomes" in result:
        outcome = result["outcomes"]
        require(set(outcome) == {"R0", "R", "U"} and "R" in stages and
                stages["R"]["outcomes"] == {k: outcome[k] for k in ("R", "R0")},
                "TERMINAL_R_TRACE_MISMATCH")
        if "U" in stages:
            require({k: stages["U"][k] for k in outcome["U"]} == outcome["U"],
                    "TERMINAL_U_TRACE_MISMATCH")
        else:
            require(outcome["U"]["status"] == "UNVISITED", "UNRECORDED_U_RESULT")
        require(result["status"] != "PROVISIONAL" or
                all(x["status"] != "INCOMPLETE" for x in outcome.values()), "BURIED_INCOMPLETE")
    if cfg["mode"] == "science" and result["status"] == "PROVISIONAL":
        require("outcomes" in result, "MISSING_RESEARCH_OUTCOMES")
    if cfg["mode"] == "fixture" and cfg["operand"] in FIXTURE_WITNESSES:
        require(tiny_observed and result["status"] == "PASS" and found.get("U", {}).get("labels") ==
                FIXTURE_WITNESSES[cfg["operand"]], "TINY_FIXTURE_TRACE_MISSING")
    return {"lines": lines, "sections": portions, "positives": sorted(found),
            "open_stage": active_stage, "open_shell_id": active_quotient}


def validate_terminal(cfg, where, receipt):
    fields = {"returned", "drain", "config_sha256", "result_sha256", "termination", "ready_identity"}
    require(fields <= receipt.keys(), "MALFORMED_NATIVE_RECEIPT")
    require(type(receipt["returned"]) is int and receipt["returned"] == 0 and
            receipt["id"] == cfg["id"] and receipt["drain"]["job"]["active"] == 0 and
            receipt["drain"]["job"]["started"] == 1 and receipt["drain"]["pids"] == [],
            "UNSEALED_NATIVE_RESULT")
    result = read(where / "result.json")
    trace = where / "trace.jsonl"
    require(result["id"] == cfg["id"] and result["config_sha256"] == receipt["config_sha256"] and
            receipt["result_sha256"] == sha(where / "result.json") and
            result["trace_sha256"] == sha(trace) and result["trace_bytes"] == trace.stat().st_size and
            read(where / "ready.json") == read(where / "go.json") == receipt["ready_identity"],
            "TERMINAL_CUSTODY_MISMATCH")
    require(set(result["counts"]) == COUNTERS and
            all(type(n) is int and 0 <= n <= cfg["limits"][k] for k, n in result["counts"].items()),
            "INVALID_TERMINAL_COUNTERS")
    allowed = {"PASS", "INCOMPLETE"} if cfg["mode"] == "fixture" else {"PROVISIONAL", "INCOMPLETE"}
    require(result["status"] in allowed, "TERMINAL_MODE_DRIFT")
    if receipt["termination"] is not None:
        require(result["status"] == "INCOMPLETE", "STICKY_NATIVE_STOP")
    return result, validate_trace(cfg, trace, result)


class Controller:
    def __init__(self, native, outer):
        self.native = native
        self.outer = outer
        self.origin_wall = time.monotonic()
        self.jobs = []

    def run(self, cfg):
        native, outer = self.native, self.outer
        w = native.w
        start, cpu_start = time.monotonic(), time.process_time()
        pre = native.measure(outer)
        guard.runtime_gate()
        guard.validate_config(cfg)
        require(members(w, outer) == {os.getpid()}, "COMPETING_NATIVE_PROCESS")
        free_min = shutil.disk_usage(guard.SCRATCH).free
        require(free_min >= guard.FLOOR + 128 * MIB, "PRELAUNCH_FREE_SPACE")
        where = guard.SCRATCH / cfg["id"]
        plan = guard.SCRATCH / (cfg["id"] + ".json")
        require(not where.exists() and not plan.exists(), "REUSED_JOB_ID")
        limits = cfg["limits"]
        fixture = cfg["operand"] if cfg["mode"] == "fixture" else None
        settings = {"native_user_s": limits["cpu"] - 6, "process_slots": 1,
                    "process_memory": limits["memory"], "job_memory": 4 * GIB}
        save(plan, cfg)
        digest = sha(plan)
        where.mkdir(exist_ok=False)
        report = {"id": cfg["id"], "config_sha256": digest, "termination": None,
                  "limits": settings, "start_ms": round((start - self.origin_wall) * 1000),
                  "poll_checks": 0}
        process = None
        with ExitStack() as stack:
            job = stack.enter_context(w.Owned(w.CreateJob(None, None))).handle
            try:
                native.configure(job, settings)
                log = stack.enter_context((where / "worker.log").open("xb", buffering=0))
                args = ["-I", "-S", "-B", str(guard.HERE / "worker353.py"), str(plan), digest, str(where)]
                pid, process, thread = launch(native, stack, job, where, args, log)
                report["suspended"] = attributed(native, outer, job, pid, process, pre["started"])
                resume(native, thread)
                identity = {"pid": pid, "config_sha256": digest, "python": sys.executable}
                await_identity(where / "ready.json", identity, time.monotonic() + 15,
                               ended=lambda: w.wait(process, 0))
                report["ready"] = attributed(native, outer, job, pid, process, pre["started"])
                report["ready_identity"] = identity
                free_min = min(free_min, shutil.disk_usage(guard.SCRATCH).free)
                require(free_min >= guard.FLOOR + 128 * MIB, "DISK_FLOOR_BEFORE_GO")
                released = time.monotonic()
                signal(where / "go.json", identity)
                requested = None
                while not w.wait(process, 0):
                    report["poll_checks"] += 1
                    now = time.monotonic()
                    worker = native.measure(job)
                    pair = native.measure(outer)
                    free_min = min(free_min, shutil.disk_usage(guard.SCRATCH).free)
                    require(members(w, job) <= {pid} and members(w, outer) <= {pid, os.getpid()} and
                            worker["started"] == 1 and pair["started"] == pre["started"] + 1,
                            "UNATTRIBUTED_PROCESS")
                    require(worker["peak_process_commit"] <= limits["memory"] and
                            pair["peak_process_commit"] <= 2 * GIB and
                            pair["peak_job_commit"] <= 4 * GIB, "NATIVE_MEMORY_ENFORCEMENT")
                    cpu = (worker["user_ticks"] + worker["kernel_ticks"]) / w.TICKS + time.process_time() - cpu_start
                    stop = where / "stop.request"
                    if report["termination"] is None:
                        exercise = (where / "exercising.json").is_file()
                        signals = ((stop.exists() or fixture == "interrupt" and exercise, "interruption"),
                                   (fixture == "wall" and exercise and now - released >= 1.35 or
                                    now - start >= limits["wall"] - 8, "wall"),
                                   (cpu >= limits["cpu"] - 6, "combined_cpu"),
                                   (pair["read_bytes"] - pre["read_bytes"] >= limits["read"] - 32 * MIB, "read"),
                                   (pair["write_bytes"] - pre["write_bytes"] >= limits["write"] - 8 * MIB, "write"),
                                   (native.tree_size(where) >= limits["raw"] - 128 * 1024, "raw"),
                                   (free_min < guard.FLOOR + 64 * MIB, "free_space"))
                        report["termination"] = next((key for hit, key in signals if hit), None)
                    if report["termination"] is not None and requested is None:
                        requested = now
                        if not stop.exists():
                            with stop.open("xb") as stream:
                                stream.write(report["termination"].encode("ascii"))
                    if requested is not None and now - requested >= 2:
                        report["forced"] = True
                        break
                    time.sleep(.025)
            except (Exception, KeyboardInterrupt) as error:
                report["controller_error"] = repr(error)
                report["termination"] = report["termination"] or "controller_failure"
            finally:
                try:
                    report["drain"] = drain(native, job, process, report["termination"] is not None)
                    require(members(w, outer) == {os.getpid()}, "UNDRAINED_OUTER_JOB")
                except Exception as error:
                    report["drain_error"] = repr(error)
                    save(where / "receipt.json", report)
                    self.jobs.append(report)
                    raise
                if process is not None:
                    report["returned"] = w.exit_code(process)
        inner = report["drain"]["job"]
        report["worker_seconds"] = (inner["user_ticks"] + inner["kernel_ticks"]) / w.TICKS
        report["free_bytes"] = min(free_min, shutil.disk_usage(guard.SCRATCH).free)
        result_path = where / "result.json"
        outcome, trace = None, None
        if result_path.is_file():
            report["result_sha256"] = sha(result_path)
        if report.get("returned") == 0 and "result_sha256" in report:
            try:
                outcome, trace = validate_terminal(cfg, where, report)
            except (ValueError, OSError, KeyError, TypeError) as error:
                report["terminal_rejection"] = repr(error)
                save(where / "terminal_rejection.json", {"error": repr(error)})
        post = native.measure(outer)
        report["outer_after"] = post
        report["outer_before"] = pre
        report["read_bytes"] = post["read_bytes"] - pre["read_bytes"]
        report["write_bytes"] = post["write_bytes"] - pre["write_bytes"]
        report["raw_bytes_before_receipt"] = native.tree_size(where)
        measured_pair_cpu = ((post["user_ticks"] + post["kernel_ticks"] -
                              pre["user_ticks"] - pre["kernel_ticks"]) / w.TICKS)
        report["controller_seconds"] = max(time.process_time() - cpu_start,
                                           measured_pair_cpu - report["worker_seconds"])
        report["wall_seconds"] = time.monotonic() - start
        report["end_ms"] = max(report["start_ms"] + 1, round((time.monotonic() - self.origin_wall) * 1000))
        report["conservative_custody"] = {"read_bytes": CUSTODY_BYTES, "write_bytes": CUSTODY_BYTES,
                                          "cpu_seconds": CUSTODY_CPU, "wall_seconds": CUSTODY_WALL}
        report["trace_audit"] = trace
        if trace is not None:
            for item in trace["sections"]:
                measurement = item["measurement"]
                item["combined_cpu_upper"] = (measurement["worker_cpu"] +
                                              report["controller_seconds"] + CUSTODY_CPU)
                item["section_wall_upper"] = measurement["worker_wall"] + CUSTODY_WALL
        report["observed_cap_violation"] = (
            report["wall_seconds"] + CUSTODY_WALL > limits["wall"] or
            report["worker_seconds"] + report["controller_seconds"] + CUSTODY_CPU > limits["cpu"] or
            not 0 <= report["read_bytes"] <= limits["read"] - CUSTODY_BYTES or
            not 0 <= report["write_bytes"] <= limits["write"] - CUSTODY_BYTES or
            report["raw_bytes_before_receipt"] + 128 * 1024 > limits["raw"] or
            report["free_bytes"] < guard.FLOOR or
            inner["peak_process_commit"] > limits["memory"] or
            post["peak_process_commit"] > 2 * GIB or post["peak_job_commit"] > 4 * GIB or
            post["started"] != pre["started"] + 1)
        if trace is not None and cfg["mode"] == "science":
            report["observed_cap_violation"] |= any(
                x["combined_cpu_upper"] > SECTION[x["scope"]][2] or
                x["section_wall_upper"] > SECTION[x["scope"]][3] for x in trace["sections"])
        require(len(record(report)) <= 128 * 1024, "NATIVE_RECEIPT_HEADROOM")
        save(where / "receipt.json", report)
        self.jobs.append(report)
        if outcome is None or report["observed_cap_violation"] or "controller_error" in report:
            return {"status": "INCOMPLETE_UNSEALED",
                    "reason": report.get("terminal_rejection") or report["termination"] or
                              ("terminal_limit" if report["observed_cap_violation"] else "missing_result")}
        return outcome


def rejected(call, marker):
    try:
        call()
    except ValueError as error:
        require(marker in str(error), "WRONG_CONTROLLER_ADVERSE " + str(error))
    else:
        raise ValueError("CONTROLLER_ADVERSE_ACCEPTED " + marker)


def _fixture_checks(controller, results):
    before = set(guard.SCRATCH.iterdir())
    original_read = guard.read

    def stale(path):
        body = original_read(path)
        if path.name == "SOURCE_FREEZE.json":
            body["sources"]["worker353.py"] = "0" * 64
        return body

    initial = config("fixture", "singleton")
    try:
        guard.read = stale
        rejected(lambda: controller.run(initial), "STALE_SOURCES")
    finally:
        guard.read = original_read
    require(set(guard.SCRATCH.iterdir()) == before, "PREWRITE_STALE_CREATED_PATHS")
    specs = guard.fixture_specs()
    require(len(specs) == 12, "WRONG_FIXED_FIXTURE_COUNT")
    for name, spec in specs.items():
        result = controller.run(config("fixture", name))
        report = controller.jobs[-1]
        results[name] = result
        require(result["status"] == FIXTURE_OUTCOMES.get(name, "PASS") and
                (result["status"] == spec["expected"] or name in FIXTURE_WITNESSES),
                "FIXTURE_FAIL " + name + " " + str(result))
        require(report["termination"] == NATIVE_FIXTURE_STOPS.get(name), "WRONG_FIXTURE_NATIVE_STOP")
        print("fixture", name, result["status"], flush=True)
    require(results["node-cap"]["reason"] == "attempts" and
            results["node-cap"]["counts"]["attempts"] == 1 and
            results["memory"]["inner_process_commit_refused"] is True, "FIXTURE_CAP_NOT_OBSERVED")
    for name in ("interrupt", "wall"):
        require(results[name].get("reason") == "native_stop" or results[name].get("native_stop") is True,
                "MISSING_NATIVE_STOP_READBACK")
    fixture_dir = guard.SCRATCH / "qual-singleton"
    prior = read(fixture_dir / "receipt.json")
    rejected(lambda: validate_terminal(initial, fixture_dir, prior | {"termination": "wall"}),
             "STICKY_NATIVE_STOP")
    rejected(lambda: validate_terminal(initial, fixture_dir, prior | {"config_sha256": "0" * 64}),
             "TERMINAL_CUSTODY")
    rejected(lambda: validate_terminal(initial, fixture_dir,
                                      {k: v for k, v in prior.items() if k != "returned"}),
             "MALFORMED_NATIVE_RECEIPT")
    fixed_shell = {"edges": [["a", "b"], ["b", "c"], ["c", "d"]], "names": list("abcd")}
    fixed_assignments = [["B", dict(a=5, b=0, c=4, d=1)], ["C", dict(a=4, b=0, c=5, d=2)],
                         ["B", dict(d=5, c=0, b=4, a=1)], ["C", dict(d=4, c=0, b=5, a=2)]]
    validate_shell_assignments(fixed_assignments, fixed_shell, 5)
    rejected(lambda: validate_shell_assignments(fixed_assignments[:-1], fixed_shell, 5),
             "INCOMPLETE_NAMED_SHELL_ASSIGNMENTS")
    fixed_paths = set(guard.SCRATCH.iterdir())
    rejected(lambda: controller.run(initial), "REUSED_JOB_ID")
    require(set(guard.SCRATCH.iterdir()) == fixed_paths, "FRESH_ID_REJECTION_CREATED_PATHS")


def tests(controller):
    results = {}
    controls = ["stale_prewrite", "sticky_stop", "wrong_identity", "malformed_receipt",
                "omitted_named_pattern", "fresh_id"]
    try:
        _fixture_checks(controller, results)
    except (Exception, KeyboardInterrupt) as error:
        save(guard.SCRATCH / "QUALIFICATION.json",
             {"status": "EXECUTED_FAILURE_PREFIX", "jobs": controller.jobs, "fixtures": results,
              "unvisited": [k for k in guard.fixture_specs() if k not in results],
              "controller_error": repr(error), "outer": controller.native.measure(controller.outer)})
        raise
    else:
        save(guard.SCRATCH / "QUALIFICATION.json",
             {"status": "EXECUTED_PASS", "jobs": controller.jobs, "fixtures": results,
              "controller_controls": controls, "outer": controller.native.measure(controller.outer)})


def discovery(controller):
    guard.runtime_gate()
    digest = sha(guard.HERE / "RELEASE.json")
    guard.check_release(digest)
    rows = guard.registry()
    ids = [row["id"] for row in rows]
    require(ids == ["case-" + str(i).zfill(2) for i in range(1, 9)], "WRONG_SCIENCE_ROSTER")
    save(guard.SCRATCH / "DISCOVERY_START.json",
         {"release": digest, "registry": sha(guard.HERE / "REGISTRATION.json"), "originals": ids})
    results = []
    gate = None
    try:
        for operand in ids:
            require(len(controller.jobs) < 8, "INITIAL_JOB_CEILING")
            cfg = config("science", operand, digest)
            result = controller.run(cfg)
            disposition = {"original": operand, "job": cfg["id"], "result": result}
            results.append(disposition)
            save(guard.SCRATCH / (cfg["id"] + "-DISPOSITION.json"), disposition)
            print(operand, result["status"], flush=True)
            if result["status"] == "INCOMPLETE_UNSEALED":
                gate = "UNSEALED_OR_INVALIDATED " + operand + " " + result["reason"]
                break
    except (Exception, KeyboardInterrupt) as error:
        gate = repr(error)
    finally:
        save(guard.SCRATCH / "DISCOVERY_RESULT.json",
             {"release": digest, "jobs": controller.jobs, "rows": results, "stop_gate": gate,
              "unvisited": ids[len(results):], "outer": controller.native.measure(controller.outer)})


def main(mode):
    require(mode in {"fixtures", "discovery"}, "UNREGISTERED_D353_ENTRY")
    guard.runtime_gate()
    native = bindings()
    with ExitStack() as stack:
        outer = outer_limits(native, stack)
        controller = Controller(native, outer)
        if mode == "fixtures":
            tests(controller)
        else:
            discovery(controller)
