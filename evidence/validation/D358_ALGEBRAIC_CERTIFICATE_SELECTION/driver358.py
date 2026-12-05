"""Attributed serial controller for the exact D358 fixture and science scopes."""

from contextlib import ExitStack
import json
from math import factorial, perm
import os
import shutil
import sys
import time

import guard358 as guard
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot


GIB = 1 << 30
MIB = 1 << 20
CAMPAIGN = {"read_bytes": 64*GIB, "write_bytes": 16*GIB, "raw_bytes": 2048*MIB,
            "cpu_seconds": 28800, "wall_seconds": 43200, "attempts": 24_000_000_000,
            "events": 32_000_000_000_000}
MAX_CORE_ROW_BYTES = 512
COMPLETE_CORE_COUNTS = (5040, 151200, 151200, 30240, 151200, 332640, 55440, 3024)
TERMINAL_CHECK_STRIDE = 128
FIXTURE_OUTCOMES = {"node-cap": "INCOMPLETE", "interrupt": "INCOMPLETE", "wall": "INCOMPLETE"}
NATIVE_FIXTURE_STOPS = {"interrupt": "interruption", "wall": "wall"}
COUNTERS = {"attempts", "events"}
CUSTODY_BYTES = 2 * MIB
CUSTODY_CPU = 0.25
CUSTODY_WALL = 0.5
SCIENCE_TERMINAL_HEADROOM = 30, 45, 64*MIB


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


def actual_core(row):
    """Rebuild the core and positive pools from the frozen original incidences."""
    graph = row["original"]
    names = sorted(graph["vertices"])
    require(len(names) == len(set(names)) and 3 <= len(names) <= 11, "D358_ORIGINAL_NAMES")
    adjacency = {v: set() for v in names}
    for a, b in graph["edges"]:
        require(a in adjacency and b in adjacency and a != b and b not in adjacency[a],
                "D358_ORIGINAL_INCIDENCE")
        adjacency[a].add(b)
        adjacency[b].add(a)
    core = [v for v in names if len(adjacency[v]) > 1]
    core_set = set(core)
    edges = sorted((a, b) for a in core for b in adjacency[a] if b in core_set and a < b)
    pools = [(u, sorted(adjacency[u] - core_set)) for u in core if adjacency[u] - core_set]
    hosts = [u for u, _ in pools]
    leaves = [vs for _, vs in pools]
    require(0 < len(core) <= 6 and 0 < sum(map(len, leaves)) <= 6 and
            row["core"] == core and row["hosts"] == hosts and row["pools"] == leaves and
            row["quotas"] == list(map(len, leaves)) and row["order"] == len(names) and
            sorted(tuple(sorted(e)) for e in row["core_edges"]) == edges and
            row["placements"] == perm(len(names), len(core)), "D358_FROZEN_CORE_MISMATCH")
    return names, core, edges, hosts, leaves


def placement_ordinal(labels, size, core_order):
    """Rank a supplied injection without emitting any sibling proposal."""
    require(type(labels) is list and len(labels) == core_order and
            all(type(x) is int and 0 <= x < size for x in labels) and
            len(set(labels)) == core_order, "D358_INVALID_CORE_INJECTION")
    alphabet = list(range(size))
    ordinal = 1
    for index, value in enumerate(labels):
        ordinal += alphabet.index(value) * perm(size-index-1, core_order-index-1)
        alphabet.remove(value)
    return ordinal


def count_bound(pools):
    bound = factorial(sum(map(len, pools)))
    for pool in pools:
        bound //= factorial(len(pool))
    return bound


def bind_reversal(row, names):
    reversal = row["reversal"]
    reverse_map = row["reversal_map"]
    require(type(reverse_map) is dict and set(reverse_map) == set(names) and
            len(set(reverse_map.values())) == len(names) and
            set(reverse_map.values()) == set(reversal["vertices"]) and
            sorted(tuple(sorted((reverse_map[a], reverse_map[b]))) for a, b in row["original"]["edges"]) ==
            sorted(tuple(sorted(e)) for e in reversal["edges"]), "D358_FROZEN_REVERSAL_MISMATCH")
    return reverse_map


def check_positive(row, record_row, labels, hosts, pools, alphabet, missing, checker, digests, reversal_map):
    word = record_row["w"]
    require(type(word) is list and len(word) == len(alphabet) and
            all(type(i) is int and 0 <= i < len(pools) for i in word), "D358_MALFORMED_HOST_WORD")
    assigned = [[] for _ in pools]
    for x, i in zip(alphabet, word, strict=True):
        assigned[i].append(x)
    require([len(pool) for pool in assigned] == list(map(len, pools)), "D358_WRONG_PHYSICAL_QUOTAS")
    weights = sorted(abs(x-labels[hosts[i]]) for x, i in zip(alphabet, word, strict=True))
    require(weights == missing, "D358_WRONG_PHYSICAL_RESIDUAL_INVENTORY")
    for pool, values in zip(pools, assigned, strict=True):
        labels.update(zip(pool, values, strict=True))
    reversed_labels = {reversal_map[v]: x for v, x in labels.items()}
    for graph, values, digest in ((row["original"], labels, digests[0]),
                                  (row["reversal"], reversed_labels, digests[1])):
        require(checker.verify_certificate(graph, values, digest)["valid"],
                "D358_ACTUAL_OR_REVERSAL_CHECKER_REJECTED")


def empty_summary():
    return {"rows": 0, "R": 0, "X": 0, "I": 0, "F": 0, "parity_trials": 0,
            "first_fe": None, "first_odd": None}


def validate_trace_boundary(result, summary, expected_count, size, core_order):
    cursor = result["cursor"]
    outcome = result["outcome"]
    if result["status"] == "PROVISIONAL":
        require(cursor is None, "D358_COMPLETE_WITH_CURSOR")
        if summary["first_fe"] is not None:
            require(outcome == "FE_POSITIVE", "D358_WRONG_PROVISIONAL_OUTCOME")
        else:
            require(summary["rows"] == expected_count, "D358_UNSEALED_COMPLETE_ORIGINAL")
            require(outcome == ("ODD_WITHOUT_FE" if summary["first_odd"] is not None
                               else "NO_FE_OR_ODD"), "D358_WRONG_PROVISIONAL_OUTCOME")
    else:
        terminal_prefix = summary["first_fe"] is not None or summary["rows"] == expected_count
        require(result["status"] == "INCOMPLETE" and outcome == "INCOMPLETE" and
                (not terminal_prefix or result.get("native_stop") is True),
                "D358_WRONG_INCOMPLETE_OUTCOME")
        require(type(cursor) is dict and set(cursor) == {"next_i", "h"} and
                type(cursor["next_i"]) is int and cursor["next_i"] == summary["rows"]+1,
                "D358_CORE_CURSOR_MISMATCH")
        if terminal_prefix:
            require(cursor["h"] is None, "D358_LATE_STOP_CURSOR_MISMATCH")
        elif cursor["h"] is not None:
            require(placement_ordinal(cursor["h"], size, core_order) == cursor["next_i"],
                    "D358_CURSOR_INJECTION_MISMATCH")


def validate_trace(cfg, path, result, *, fixed_parser_control=False, checkpoint=None):
    audit_events = 0
    lines = 0
    limits = cfg["limits"]

    def charge(number):
        nonlocal audit_events
        require(result["counts"]["events"] + audit_events + number <= limits["events"],
                "D358_RETAINED_TRACE_EVENT_LIMIT")
        audit_events += number

    is_core_trace = cfg["mode"] == "science" or fixed_parser_control
    if is_core_trace:
        if fixed_parser_control:
            require(cfg["mode"] == "fixture" and cfg["operand"] == "controller-parser-fixed-p3",
                    "D358_PARSER_CONTROL_WRONG_SCOPE")
            row = fixed_parser_original()
        else:
            row = next(x for x in guard.registry() if x["id"] == cfg["operand"])
        charge(4096)
        names, core, core_edges, hosts, pools = actual_core(row)
        reverse_map = bind_reversal(row, names)
        checker = verifier()
        digests = []
        for key in ("original", "reversal"):
            checked = checker.verify_graph(row[key])
            require(checked["valid"] and checked["graph_digest"] == row[key + "_sha256"],
                    "D358_FROZEN_CHECKER_GRAPH_MISMATCH")
            digests.append(checked["graph_digest"])
        max_pool_count = count_bound(pools)
        expected_count = row["placements"]
    summary = empty_summary()
    fields = {"i", "h", "f", "p", "n", "w"}
    with path.open("rb") as stream:
        records = (iter(lambda: stream.readline(MAX_CORE_ROW_BYTES + 1), b"")
                   if is_core_trace else stream)
        for raw in records:
            if checkpoint is not None and lines % TERMINAL_CHECK_STRIDE == 0:
                charge(1024)
                checkpoint()
            lines += 1
            charge(48*len(raw)+256)
            if is_core_trace:
                require(len(raw) <= MAX_CORE_ROW_BYTES, "D358_CORE_ROW_BYTE_LIMIT")
            item = json.loads(raw)
            require(type(item) is dict and record(item) == raw, "D358_MALFORMED_TRACE_LINE")
            if not is_core_trace:
                require(type(item.get("kind")) is str and bool(item["kind"]) and
                        not fields <= item.keys(), "D358_CORE_RECORD_ON_FIXTURE")
                continue
            require(summary["first_fe"] is None, "D358_POST_FE_CONTINUATION")
            require(set(item) == fields, "D358_CORE_ROW_SHAPE")
            charge(2048)
            ordinal, h, status, parity, count, word = (item[k] for k in ("i", "h", "f", "p", "n", "w"))
            require(type(ordinal) is int and ordinal == lines <= expected_count and
                    placement_ordinal(h, len(names), len(core)) == ordinal, "D358_CORE_ORDINAL_GAP")
            labels = dict(zip(core, h, strict=True))
            used = {abs(labels[u]-labels[v]) for u, v in core_edges}
            if len(used) != len(core_edges):
                require(status == "R" and count is None and parity is None and word is None,
                        "D358_WRONG_REPEATED_CORE_DISPOSITION")
            else:
                require(status in ("X", "I", "F"), "D358_WRONG_FE_DISPOSITION")
                if status == "F" or summary["first_odd"] is not None:
                    require(parity is None, "D358_WRONG_PARITY_SCOPE")
                else:
                    require(type(parity) is int and parity in (0, 1), "D358_WRONG_PARITY_SCOPE")
                    summary["parity_trials"] += 1
                require(not (status == "X" and parity == 1), "D358_ODD_FE_REJECTION")
                if status == "F" or parity == 1:
                    require(type(count) is int and 1 <= count <= max_pool_count and count % 2 == 1 and
                            (status != "F" or count == 1), "D358_WRONG_POSITIVE_COUNT")
                    charge(800*(len(names)+len(row["original"]["edges"])))
                    alphabet = sorted(set(range(len(names)))-set(h))
                    missing = sorted(set(range(1,len(names)))-used)
                    check_positive(row, item, labels, hosts, pools, alphabet, missing,
                                   checker, digests, reverse_map)
                    summary["first_fe" if status == "F" else "first_odd"] = item
                else:
                    require(count is None and word is None, "D358_UNTESTED_COUNT_OR_WITNESS")
            summary["rows"] += 1
            summary[status] += 1

    if checkpoint is not None:
        charge(1024)
        checkpoint()
    peak = None
    if is_core_trace:
        peak = result["peak_dp_keys"]
        require(type(peak) is int and 0 <= peak <= 4096, "D358_INVALID_COMPLETED_DP_PEAK")
        reported = result["summary"]
        require(type(reported) is dict and
                json.dumps(reported, sort_keys=True, allow_nan=False) ==
                json.dumps(summary, sort_keys=True, allow_nan=False),
                "D358_TRACE_SUMMARY_MISMATCH")
        validate_trace_boundary(result, summary, expected_count, len(names), len(core))
        require(result["counts"]["attempts"] >= summary["rows"], "D358_UNCHARGED_CORE_PREFIX")
    return {"lines": lines, "summary": summary if is_core_trace else None,
            "peak_dp_keys_completed_returns": peak,
            "trace_controller_events": audit_events}


def validate_terminal(cfg, where, receipt, *, checkpoint=None):
    if checkpoint is not None:
        checkpoint()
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
    if cfg["mode"] == "science" and result.get("native_stop") is True:
        require((where / "stop.request").is_file(), "D358_UNOBSERVED_NATIVE_STOP")
    if checkpoint is not None:
        checkpoint()
    return result, validate_trace(cfg, trace, result, checkpoint=checkpoint)


def aggregate_io(final, jobs, booked):
    """Telescope exact native sample windows; conservatively retain custody reserves."""
    result = {}
    for field in ("read_bytes", "write_bytes"):
        current = 0
        measured = 0
        gaps = []
        for report in jobs:
            if not {"outer_before", "outer_after"} <= report.keys():
                continue
            pre, post = report["outer_before"][field], report["outer_after"][field]
            require(type(pre) is int and type(post) is int and current <= pre <= post,
                    "NONMONOTONE_NATIVE_IO_SAMPLES")
            require(report[field] == post-pre, "WINDOW_IO_MISMATCH")
            gaps.append({"job": report["id"], "before": pre-current})
            measured += post-pre
            current = post
        sample = final[field]
        require(type(sample) is int and current <= sample, "NONMONOTONE_AGGREGATE_NATIVE_IO")
        tail = sample-current
        require(measured+sum(x["before"] for x in gaps)+tail == sample,
                "OUTER_IO_TELESCOPE_BROKEN")
        reserved = len(booked)*CUSTODY_BYTES
        result[field] = {"native": sample, "job_windows": measured, "gaps": gaps, "tail": tail,
                         "reserved": reserved, "charge": sample+reserved}
    return result


def io_regression():
    before = [{"id": "example-one", "outer_before": {"read_bytes": 9, "write_bytes": 10},
               "outer_after": {"read_bytes": 12, "write_bytes": 16}, "read_bytes": 3, "write_bytes": 6},
              {"id": "example-two", "outer_before": {"read_bytes": 15, "write_bytes": 20},
               "outer_after": {"read_bytes": 20, "write_bytes": 25}, "read_bytes": 5, "write_bytes": 5}]
    fake = {"read_bytes": 29, "write_bytes": 52}
    output = aggregate_io(fake, before, ["example-one", "example-two"])
    expected = (("read_bytes", 8, [9, 3], 9, 29), ("write_bytes", 11, [10, 4], 27, 52))
    for k, windows, gaps, tail, total in expected:
        r = output[k]
        require((r["job_windows"], [x["before"] for x in r["gaps"]], r["tail"],
                 r["charge"]) == (windows, gaps, tail, total+2*CUSTODY_BYTES),
                "AGGREGATE_IO_SYNTHETIC_REGRESSION")
    rejected(lambda: aggregate_io({"read_bytes": 19, "write_bytes": 52}, before,
                                  ["example-one", "example-two"]), "NONMONOTONE_AGGREGATE_NATIVE_IO")
    require(aggregate_block(fake, 2, {"read_bytes": 29+2*CUSTODY_BYTES-1,
                                     "write_bytes": 52+2*CUSTODY_BYTES}, False) == "campaign_read",
            "AGGREGATE_IO_CAP_REGRESSION")
    require(aggregate_block(fake, 2, {"read_bytes": 29+2*CUSTODY_BYTES,
                                     "write_bytes": 52+2*CUSTODY_BYTES}, False) is None,
            "AGGREGATE_IO_EQUALITY_WRONGLY_BLOCKED")
    return output


def aggregate_block(sample, slots, limits, headroom):
    for field, name, cushion in (("read_bytes", "campaign_read", 96*MIB),
                                  ("write_bytes", "campaign_write", 12*MIB)):
        allocated = slots*CUSTODY_BYTES+(cushion if headroom else 0)
        if sample[field]+allocated > limits[field]:
            return name
    return None


def require_terminal_time(cpu, wall, limits):
    require(cpu + CUSTODY_CPU <= limits["cpu"], "D358_TERMINAL_CPU_LIMIT")
    require(wall + CUSTODY_WALL <= limits["wall"], "D358_TERMINAL_WALL_LIMIT")


class Controller:
    def __init__(self, native, outer, mode):
        self.native = native
        self.outer = outer
        self.origin_wall = time.monotonic()
        self.jobs = []
        self.mode = mode
        self.booked = []
        self.first_native_sample = native.measure(outer)

    def campaign_stop(self, sample, slots, headroom=True):
        if self.mode != "discovery":
            return None
        reason = aggregate_block(sample, slots, CAMPAIGN, headroom)
        if reason:
            return reason
        cpu = (sample["user_ticks"]+sample["kernel_ticks"])/self.native.w.TICKS
        wall = time.monotonic()-self.origin_wall
        if cpu + slots*CUSTODY_CPU+(SCIENCE_TERMINAL_HEADROOM[0] if headroom else 0) > CAMPAIGN["cpu_seconds"]:
            return "campaign_cpu"
        if wall + slots*CUSTODY_WALL+(SCIENCE_TERMINAL_HEADROOM[1] if headroom else 0) > CAMPAIGN["wall_seconds"]:
            return "campaign_wall"
        return None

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
        block = self.campaign_stop(pre, len(self.booked)+1)
        require(block is None, "CAMPAIGN_RESOURCE_PREFLIGHT " + str(block))
        require(cfg["id"] not in self.booked, "REUSED_BOOKED_SLOT")
        self.booked.append(cfg["id"])
        cpu_headroom, wall_headroom, read_headroom = (SCIENCE_TERMINAL_HEADROOM if fixture is None
                                                      else (6, 8, 32*MIB))
        settings = {"native_user_s": limits["cpu"] - cpu_headroom, "process_slots": 1,
                    "process_memory": limits["memory"], "job_memory": 4 * GIB}
        save(plan, cfg)
        digest = sha(plan)
        where.mkdir(exist_ok=False)
        report = {"id": cfg["id"], "config_sha256": digest, "termination": None,
                  "limits": settings, "start_ms": round((start - self.origin_wall) * 1000),
                  "terminal_headroom": {"cpu_seconds": cpu_headroom, "wall_seconds": wall_headroom,
                                        "read_bytes": read_headroom},
                  "poll_checks": 0}
        process = None
        with ExitStack() as stack:
            job = stack.enter_context(w.Owned(w.CreateJob(None, None))).handle
            try:
                native.configure(job, settings)
                log = stack.enter_context((where / "worker.log").open("xb", buffering=0))
                args = ["-I", "-S", "-B", str(guard.HERE / "worker358.py"), str(plan), digest, str(where)]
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
                checkpoint = native.measure(outer)
                block = self.campaign_stop(checkpoint, len(self.booked))
                require(block is None, "CAMPAIGN_RESOURCE_BEFORE_GO " + str(block))
                report["outer_before_go"] = checkpoint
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
                        campaign_signal = self.campaign_stop(pair, len(self.booked))
                        signals = ((campaign_signal is not None, campaign_signal),
                                   (stop.exists() or fixture == "interrupt" and exercise, "interruption"),
                                   (fixture == "wall" and exercise and now - released >= 1.35 or
                                    now - start >= limits["wall"] - wall_headroom, "wall"),
                                   (cpu >= limits["cpu"] - cpu_headroom, "combined_cpu"),
                                   (pair["read_bytes"] - pre["read_bytes"] >= limits["read"] - read_headroom,
                                    "read"),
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

        def terminal_checkpoint():
            report["terminal_poll_checks"] = report.get("terminal_poll_checks", 0) + 1
            pair = native.measure(outer)
            native_cpu = ((pair["user_ticks"] + pair["kernel_ticks"] -
                           pre["user_ticks"] - pre["kernel_ticks"]) / w.TICKS)
            cpu = max(native_cpu, report["worker_seconds"] + time.process_time() - cpu_start)
            require_terminal_time(cpu, time.monotonic() - start, limits)
            require(pair["read_bytes"] - pre["read_bytes"] + CUSTODY_BYTES <= limits["read"] and
                    pair["write_bytes"] - pre["write_bytes"] + CUSTODY_BYTES <= limits["write"],
                    "D358_TERMINAL_NATIVE_IO_LIMIT")
            aggregate = self.campaign_stop(pair, len(self.booked), False)
            require(aggregate is None, "D358_TERMINAL_AGGREGATE_LIMIT " + str(aggregate))

        if result_path.is_file():
            report["result_sha256"] = sha(result_path)
        if report.get("returned") == 0 and "result_sha256" in report:
            try:
                outcome, trace = validate_terminal(cfg, where, report,
                                                   checkpoint=terminal_checkpoint if fixture is None else None)
            except (ValueError, OSError, KeyError, TypeError) as error:
                report["terminal_rejection"] = repr(error)
                save(where / "terminal_rejection.json", {"error": repr(error)})
        post = native.measure(outer)
        report["outer_after"] = post
        report["outer_before"] = pre
        report["read_bytes"] = post["read_bytes"] - pre["read_bytes"]
        report["write_bytes"] = post["write_bytes"] - pre["write_bytes"]
        report["raw_bytes_before_receipt"] = native.tree_size(where)
        report["campaign_cap_failure"] = self.campaign_stop(post, len(self.booked), False)
        measured_pair_cpu = ((post["user_ticks"] + post["kernel_ticks"] -
                              pre["user_ticks"] - pre["kernel_ticks"]) / w.TICKS)
        report["controller_seconds"] = max(time.process_time() - cpu_start,
                                           measured_pair_cpu - report["worker_seconds"])
        report["wall_seconds"] = time.monotonic() - start
        report["end_ms"] = max(report["start_ms"] + 1, round((time.monotonic() - self.origin_wall) * 1000))
        report["conservative_custody"] = {"read_bytes": CUSTODY_BYTES, "write_bytes": CUSTODY_BYTES,
                                          "cpu_seconds": CUSTODY_CPU, "wall_seconds": CUSTODY_WALL}
        report["trace_audit"] = trace
        report["observed_cap_violation"] = (
            report["wall_seconds"] + CUSTODY_WALL > limits["wall"] or
            report["worker_seconds"] + report["controller_seconds"] + CUSTODY_CPU > limits["cpu"] or
            not 0 <= report["read_bytes"] <= limits["read"] - CUSTODY_BYTES or
            not 0 <= report["write_bytes"] <= limits["write"] - CUSTODY_BYTES or
            report["raw_bytes_before_receipt"] + 128 * 1024 > limits["raw"] or
            report["free_bytes"] < guard.FLOOR or
            inner["peak_process_commit"] > limits["memory"] or
            post["peak_process_commit"] > 2 * GIB or post["peak_job_commit"] > 4 * GIB or
            post["started"] != pre["started"] + 1 or report["campaign_cap_failure"] is not None)
        if cfg["mode"] == "science":
            report["counter_basis"] = "WORKER_AND_CONTROLLER" if trace is not None else "UNSEALED_ALLOCATION"
            report["attempts"] = outcome["counts"]["attempts"] if trace is not None else limits["attempts"]
            report["events"] = (outcome["counts"]["events"] + trace["trace_controller_events"]
                                if trace is not None else limits["events"])
            report["observed_cap_violation"] |= report["events"] > limits["events"]
            cumulative_attempts = sum(j.get("attempts", 0) for j in self.jobs) + report["attempts"]
            cumulative_events = sum(j.get("events", 0) for j in self.jobs) + report["events"]
            cumulative_raw = sum(j.get("raw_bytes_before_receipt", 0)+128*1024 for j in self.jobs)
            cumulative_raw += report["raw_bytes_before_receipt"]+128*1024
            report["aggregate_section_accounting"] = {"attempts": cumulative_attempts,
                                                      "events": cumulative_events,
                                                      "reserved_raw_bytes": cumulative_raw}
            report["observed_cap_violation"] |= (
                cumulative_attempts > CAMPAIGN["attempts"] or cumulative_events > CAMPAIGN["events"] or
                cumulative_raw > CAMPAIGN["raw_bytes"])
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


def fixed_parser_original():
    # Fixed P3 inventory, independent of the registered original generator.
    graph = {"vertices": ["a", "b", "c"], "edges": [["a", "b"], ["b", "c"]]}
    reversal_map = {"a": "rev:a", "b": "rev:b", "c": "rev:c"}
    reversal = {"vertices": ["rev:a", "rev:b", "rev:c"],
                "edges": [["rev:a", "rev:b"], ["rev:b", "rev:c"]]}
    checker = verifier()
    return {"original": graph, "reversal": reversal, "reversal_map": reversal_map,
            "original_sha256": checker.verify_graph(graph)["graph_digest"],
            "reversal_sha256": checker.verify_graph(reversal)["graph_digest"],
            "core": ["b"], "core_edges": [], "hosts": ["b"], "pools": [["a", "c"]],
            "quotas": [2], "order": 3, "placements": 3}


def fixed_parser_checks():
    name = "controller-parser-fixed-p3"
    folder = guard.SCRATCH / name
    folder.mkdir(exist_ok=False)
    cfg = {"mode": "fixture", "operand": name, "limits": {"events": 1_000_000}}
    positive = {"i": 1, "h": [0], "f": "F", "p": None, "n": 1, "w": [0, 0]}
    summary = empty_summary() | {"rows": 1, "F": 1, "first_fe": positive}
    prefix = {"status": "INCOMPLETE", "outcome": "INCOMPLETE", "summary": empty_summary(),
              "cursor": {"next_i": 1, "h": [0]}, "counts": {"attempts": 0, "events": 0},
              "peak_dp_keys": 0}
    complete = prefix | {"status": "PROVISIONAL", "outcome": "FE_POSITIVE", "summary": summary,
                         "cursor": None, "counts": {"attempts": 1, "events": 0}}
    late_stop = complete | {"status": "INCOMPLETE", "outcome": "INCOMPLETE", "native_stop": True,
                            "cursor": {"next_i": 2, "h": None}}
    records = {}

    def write(name, raw):
        path = folder / (name + ".ndjson")
        with path.open("xb") as stream:
            require(stream.write(raw) == len(raw), "D358_PARSER_CONTROL_SHORT_WRITE")
        require(path.read_bytes() == raw, "D358_PARSER_CONTROL_CHANGED_BYTES")
        records[name] = {"bytes": len(raw), "sha256": sha(path)}
        return path

    def inspect(path, result, checkpoint=None):
        return validate_trace(cfg, path, result, fixed_parser_control=True, checkpoint=checkpoint)

    empty = write("prefix", b"")
    path = write("early-fe", record(positive))
    verified = inspect(empty, prefix)
    early_fe = inspect(path, complete)
    stopped_fe = inspect(path, late_stop)
    require(verified["lines"] == 0 and verified["summary"] == empty_summary() and
            early_fe["lines"] == stopped_fe["lines"] == 1 and
            early_fe["summary"] == stopped_fe["summary"] == summary,
            "D358_PARSER_CONTROL_BOUNDARY_NOT_VERIFIED")
    rejected(lambda: inspect(empty, prefix | {"status": "PROVISIONAL", "outcome": "NO_FE_OR_ODD",
                                              "cursor": None}), "D358_UNSEALED_COMPLETE_ORIGINAL")
    rejected(lambda: inspect(path, complete | {"outcome": "ODD_WITHOUT_FE"}),
             "D358_WRONG_PROVISIONAL_OUTCOME")
    rejected(lambda: inspect(path, late_stop | {"native_stop": False}),
             "D358_WRONG_INCOMPLETE_OUTCOME")
    rejected(lambda: inspect(path, late_stop | {"cursor": {"next_i": 2, "h": [1]}}),
             "D358_LATE_STOP_CURSOR_MISMATCH")
    rejected(lambda: inspect(empty, prefix | {"cursor": {"next_i": 1, "h": [2]}}),
             "D358_CURSOR_INJECTION_MISMATCH")
    rejected(lambda: inspect(path, complete | {"summary": empty_summary()}),
             "D358_TRACE_SUMMARY_MISMATCH")
    for bad_peak in (True, 4097):
        rejected(lambda: inspect(path, complete | {"peak_dp_keys": bad_peak}),
                 "D358_INVALID_COMPLETED_DP_PEAK")
    rejected(lambda: inspect(path, complete, lambda: require_terminal_time(0, 90, {"cpu": 60, "wall": 90})),
             "D358_TERMINAL_WALL_LIMIT")
    bad_ordinal = write("bad-ordinal", record(positive | {"i": 2}))
    bad_gap = write("bad-gap", record(positive | {"h": [1]}))
    rejected(lambda: inspect(bad_ordinal, complete), "D358_CORE_ORDINAL_GAP")
    rejected(lambda: inspect(bad_gap, complete), "D358_CORE_ORDINAL_GAP")
    bad_count = write("bad-count", record(positive | {"n": 3}))
    missing_p = write("missing-parity", record(positive | {"f": "I", "n": None, "w": None}))
    extra = write("post-fe", record(positive) + record({"i": 2, "h": [1], "f": "X",
                                                       "p": 0, "n": None, "w": None}))
    rejected(lambda: inspect(bad_count, complete), "D358_WRONG_POSITIVE_COUNT")
    rejected(lambda: inspect(missing_p, complete), "D358_WRONG_PARITY_SCOPE")
    rejected(lambda: inspect(extra, complete), "D358_POST_FE_CONTINUATION")
    base = positive | {"f": ""}
    for size, marker in ((512, "D358_WRONG_FE_DISPOSITION"),
                         (513, "D358_CORE_ROW_BYTE_LIMIT")):
        raw = record(base | {"f": "X" * (size - len(record(base)))})
        require(len(raw) == size, "D358_PARSER_CONTROL_BOUNDARY_BYTES")
        boundary = write(str(size) + "-byte", raw)
        rejected(lambda: inspect(boundary, complete), marker)
    receipt = {"scope": name, "status": "PASS", "records": records, "valid_prefix": verified,
               "valid_early_fe": early_fe, "valid_stopped_fe": stopped_fe,
               "controls": ["premature_exhaustion", "wrong_terminal_outcome", "wrong_summary",
                            "incorrect_cursor_rank", "malformed_ordinal",
                            "missing_late_native_stop_flag", "incorrect_late_stop_cursor",
                            "wrong_fe_count", "missing_parity", "post_fe_continuation",
                            "discontinuous_injection", "512_byte_semantic_reject", "513_byte_cap",
                            "invalid_completed_dp_peak", "expired_terminal_checkpoint"]}
    save(folder / "receipt.json", receipt)
    return receipt


def _fixture_checks(controller, results):
    before = set(guard.SCRATCH.iterdir())
    original_read = guard.read

    def stale(path):
        body = original_read(path)
        if path.name == "SOURCE_FREEZE.json":
            body["sources"]["worker358.py"] = "0" * 64
        return body

    initial = config("fixture", "singleton")
    try:
        guard.read = stale
        rejected(lambda: controller.run(initial), "STALE_SOURCES")
    finally:
        guard.read = original_read
    require(set(guard.SCRATCH.iterdir()) == before, "PREWRITE_STALE_CREATED_PATHS")
    specs = guard.fixture_specs()
    needed = {"singleton", "edge", "three", "four", "hand", "oracle", "scope", "identity", "ipc",
                                    "node-cap", "interrupt", "wall", "memory", "accounting"}
    require(needed <= specs.keys(), "MISSING_REQUIRED_FIXED_FIXTURE")
    synthetic = io_regression()
    parser_control = fixed_parser_checks()
    forced_gap = None
    for name, spec in specs.items():
        result = controller.run(config("fixture", name))
        report = controller.jobs[-1]
        results[name] = result
        require(result["status"] == FIXTURE_OUTCOMES.get(name, "PASS") and
                result["status"] == spec["expected"],
                "FIXTURE_FAIL " + name + " " + str(result))
        require(report["termination"] == NATIVE_FIXTURE_STOPS.get(name), "WRONG_FIXTURE_NATIVE_STOP")
        print("fixture", name, result["status"], flush=True)
        if name == "singleton":
            pre = controller.native.measure(controller.outer)
            frozen = guard.HERE/"FIXTURES.json"
            size = frozen.stat().st_size
            digest = sha(frozen)
            after = controller.native.measure(controller.outer)
            require(after["read_bytes"]-pre["read_bytes"] >= size > 0,
                    "NATIVE_BETWEEN_JOB_READ_NOT_OBSERVED")
            forced_gap = {"file": frozen.name, "sha256": digest, "file_size": size,
                          "outer_before": pre, "outer_after": after}
    require(results["node-cap"]["reason"] == "attempts" and
            results["node-cap"]["counts"]["attempts"] == 1 and
            results["memory"]["inner_process_commit_refused"] is True, "FIXTURE_CAP_NOT_OBSERVED")
    payload = read(guard.HERE / "FIXTURES.json")["accounting"]["bytes"]
    io_job = next(j for j in controller.jobs if j["id"] == "qual-accounting")
    require(results["accounting"]["payload_bytes"] == payload and
            min(io_job["read_bytes"], io_job["write_bytes"]) >= payload > 0,
            "NATIVE_IN_JOB_PAYLOAD_IO_NOT_OBSERVED")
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
    require(forced_gap is not None, "MISSING_NATIVE_BETWEEN_JOB_CONTROL")
    first_i = next(i for i, job in enumerate(controller.jobs) if job["id"] == "qual-singleton")
    require(first_i+1 < len(controller.jobs), "MISSING_NATIVE_BETWEEN_JOB_SUCCESSOR")
    lhs, rhs = controller.jobs[first_i:first_i+2]
    require(lhs["outer_after"]["read_bytes"] <= forced_gap["outer_before"]["read_bytes"] <
            forced_gap["outer_after"]["read_bytes"] <= rhs["outer_before"]["read_bytes"],
            "BETWEEN_JOB_NATIVE_SAMPLE_OUTSIDE_GAP")
    fixed_paths = set(guard.SCRATCH.iterdir())
    rejected(lambda: controller.run(initial), "REUSED_JOB_ID")
    require(set(guard.SCRATCH.iterdir()) == fixed_paths, "FRESH_ID_REJECTION_CREATED_PATHS")
    final = controller.native.measure(controller.outer)
    actual = aggregate_io(final, controller.jobs, controller.booked)
    return {"synthetic": synthetic, "native_between_job_read": forced_gap, "native_partition": actual,
            "fixed_parser_control": parser_control}


def tests(controller):
    results = {}
    controls = ["stale_prewrite", "sticky_stop", "wrong_identity", "malformed_receipt",
                "fresh_id", "aggregate_native_io", "fixed_parser_prefix_and_byte_boundary"]
    try:
        regressions = _fixture_checks(controller, results)
    except (Exception, KeyboardInterrupt) as error:
        save(guard.SCRATCH / "QUALIFICATION.json",
             {"status": "EXECUTED_FAILURE_PREFIX", "jobs": controller.jobs, "fixtures": results,
              "unvisited": [k for k in guard.fixture_specs() if k not in results],
              "controller_error": repr(error), "outer": controller.native.measure(controller.outer)})
        raise
    else:
        save(guard.SCRATCH / "QUALIFICATION.json",
             {"status": "EXECUTED_PASS", "jobs": controller.jobs, "fixtures": results,
              "controller_controls": controls, "io_regression": regressions,
              "outer": controller.native.measure(controller.outer)})


def discovery(controller):
    guard.runtime_gate()
    digest = sha(guard.HERE / "RELEASE.json")
    guard.check_release(digest)
    rows = guard.registry()
    ids = [row["id"] for row in rows]
    require(ids == ["case-" + str(i).zfill(2) for i in range(1, 9)] and
            tuple(row["placements"] for row in rows) == COMPLETE_CORE_COUNTS, "WRONG_SCIENCE_ROSTER")
    save(guard.SCRATCH / "DISCOVERY_START.json",
         {"release": digest, "registry": sha(guard.HERE / "REGISTRATION.json"), "originals": ids,
          "opening_outer_native": controller.first_native_sample, "initial_limits": CAMPAIGN,
          "max_core_row_bytes": MAX_CORE_ROW_BYTES,
          "custody_reserve_per_started_case_bytes_each_direction": CUSTODY_BYTES})
    results = []
    gate = None
    try:
        for operand in ids:
            require(len(controller.booked) < 8, "INITIAL_JOB_CEILING")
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
        final = controller.native.measure(controller.outer)
        failed = controller.campaign_stop(final, len(controller.booked), False)
        if failed and gate is None:
            gate = "OUTER_AGGREGATE_LIMIT " + failed
        account = aggregate_io(final, controller.jobs, controller.booked)
        save(guard.SCRATCH / "DISCOVERY_RESULT.json",
             {"release": digest, "jobs": controller.jobs, "rows": results, "stop_gate": gate,
              "unvisited": [x for x in ids if "science-"+x not in controller.booked],
              "uncertain_booked": [x for x in controller.booked if x not in {y["job"] for y in results}],
              "outer": final, "outer_aggregate_io": account,
              "outer_cap_failure": failed, "booked": controller.booked,
              "qualifying_reruns": 0})


def main(mode):
    require(mode in {"fixtures", "discovery"}, "UNREGISTERED_D358_ENTRY")
    guard.runtime_gate()
    native = bindings()
    with ExitStack() as stack:
        outer = outer_limits(native, stack)
        controller = Controller(native, outer, mode)
        if mode == "fixtures":
            tests(controller)
        else:
            discovery(controller)
