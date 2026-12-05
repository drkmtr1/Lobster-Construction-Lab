"""Attributed serial controller for the exact D355 fixture and science scopes."""

from contextlib import ExitStack
import json
from itertools import combinations
from math import comb, factorial, isfinite
import os
import shutil
import sys
import time

import guard355 as guard
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot


GIB = 1 << 30
MIB = 1 << 20
SECTION = {"D": (5_000_000, 1_000_000_000, 400, 560),
           "L": (90_000_000, 18_000_000_000, 7200, 10080),
           "U": (10_000_000, 1_000_000_000, 400, 560)}
CAMPAIGN = {"read_bytes": 12*GIB, "write_bytes": 1536*MIB, "raw_bytes": 384*MIB,
            "cpu_seconds": 45_600, "wall_seconds": 63_840, "attempts": 600_000_000,
            "events": 114_000_000_000}
FIXTURE_OUTCOMES = {"node-cap": "INCOMPLETE", "interrupt": "INCOMPLETE", "wall": "INCOMPLETE"}
NATIVE_FIXTURE_STOPS = {"interrupt": "interruption", "wall": "wall"}
FIXTURE_WITNESSES = {"singleton": 1, "edge": 2, "three": 4}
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


def edge_set(edges):
    return {tuple(sorted(e)) for e in edges}


def verify_registry_logs(row):
    """Independently bind the literal one/two-deletion menu and inverse edges."""
    graph = row["original"]
    names = set(graph["vertices"])
    edges = edge_set(graph["edges"])
    adj = {v: set() for v in names}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    leaves = sorted(v for v, nbr in adj.items() if len(nbr) == 1)
    terminals = []
    for v in leaves:
        host = next(iter(adj[v]))
        if len(adj[host]) == 2:
            terminals.append(tuple(sorted((v, host))))
    wanted = ([('leaf', (v,)) for v in leaves] +
              [('two_leaves', pair) for pair in combinations(leaves, 2)] +
              [('terminal_chain', pair) for pair in sorted(terminals)])
    logs = row["logs"]
    require(logs and len(logs) == len(wanted) and len(logs) <= 18 and
            [item["id"] for item in logs] == list(range(1, len(logs)+1)),
            "INCOMPLETE_PHYSICAL_DELETION_MENU")
    for item, (kind, removed_names) in zip(logs, wanted, strict=True):
        require(item["removed"] == list(removed_names) and item["kind"] == kind,
                "WRONG_ACTUAL_DELETION_LOG")
        removed = set(removed_names)
        keep = names-removed
        retained = item["retained"]
        remaining = {edge for edge in edges if set(edge) <= keep}
        require(set(retained["vertices"]) == keep and len(retained["vertices"]) == len(keep) and
                edge_set(retained["edges"]) == remaining and len(retained["edges"]) == len(remaining)
                and edge_set(item["removed_edges"]) == edges-remaining and
                len(item["removed_edges"]) == len(edges)-len(remaining), "WRONG_RETAINED_INCIDENCES")
    return logs


def verify_positive(row, labels, checker):
    original, reversal, reverse_map = (row[k] for k in ("original", "reversal", "reversal_map"))
    require(type(labels) is dict and set(labels) == set(reverse_map), "POSITIVE_ORIGINAL_NAMES")
    reverse_labels = {reverse_map[v]: x for v, x in labels.items()}
    for graph, values in ((original, labels), (reversal, reverse_labels)):
        digest = checker.verify_graph(graph)["graph_digest"]
        require(checker.verify_certificate(graph, values, digest)["valid"], "ACTUAL_CHECKER_REJECTED")


def fixed_hole_count(n, k):
    return comb(n+k, k) * factorial(k)


def hole_labels(cuts, order, removed, source, n):
    require(type(cuts) is list and len(cuts) == len(removed) and sorted(cuts) == cuts and
            all(type(c) is int and 0 <= c <= n for c in cuts) and
            type(order) is list and len(order) == len(removed) and
            all(type(v) is str for v in order) and set(order) == set(removed), "BAD_ACTUAL_HOLE_PLACEMENT")
    values = {v: x+sum(x >= c for c in cuts) for v,x in source.items()}
    values.update({v: c+i for i,(v,c) in enumerate(zip(order,cuts,strict=True))})
    return values


def verify_occurrence(row, log, occurrence, checker):
    expected = {"source", "lift", "hole_candidates", "complete", "exhausted_holes"}
    require(type(occurrence) is dict and expected <= occurrence.keys(), "MALFORMED_OCCURRENCE")
    graph = log["retained"]
    values = occurrence["source"]
    n = len(graph["vertices"])
    k = len(log["removed"])
    require(type(values) is dict and set(values) == set(graph["vertices"]) and
            all(type(x) is int for x in values.values()) and set(values.values()) == set(range(n)) and
            sorted(abs(values[u]-values[v]) for u,v in graph["edges"]) == list(range(1,n)),
            "RETAINED_SOURCE_NOT_GRACEFUL")
    count, complete, lift = (occurrence[key] for key in ("hole_candidates", "complete", "lift"))
    total = fixed_hole_count(n, k)
    require(type(count) is int and 1 <= count <= total and complete is True,
            "BAD_HOLE_PREFIX_COUNT")
    if lift is None:
        require(occurrence["exhausted_holes"] is True and count == total, "UNSEALED_FIXED_SOURCE_ADVERSE")
        dispositions = occurrence.get("hole_dispositions")
        require(type(dispositions) is list and len(dispositions) == total,
                "FIXED_SOURCE_DISPOSITION_INCOMPLETE")
        previous = None
        new_edges = sorted(edge_set(log["removed_edges"]))
        for attempt in dispositions:
            cuts, order = attempt["cuts"], attempt["order"]
            labels = hole_labels(cuts, order, log["removed"], values, n)
            key = (tuple(cuts), tuple(order))
            require(previous is None or previous < key, "OUT_OF_ORDER_FIXED_HOLE_PLACEMENT")
            previous = key
            retained = [abs(labels[u]-labels[v]) for u,v in graph["edges"]]
            added = [abs(labels[u]-labels[v]) for u,v in new_edges]
            duplicated = len(set(retained)) != len(retained)
            missing = None if duplicated else sorted(set(range(1,n+k))-set(retained))
            disposition = "DUPLICATE_RETAINED" if duplicated else "MISSING_WEIGHT_MISMATCH"
            require(attempt.get("new_weights") == added and
                    attempt.get("retained_duplicate") is duplicated and
                    attempt.get("missing") == missing and attempt.get("status") == disposition and
                    (duplicated or sorted(added) != missing), "FIXED_SOURCE_ABSENCE_CONTRADICTION")
        return
    require(type(lift) is dict and {"cuts", "order", "labels"} <= lift.keys(), "BAD_LIFT_RECORD")
    labels = hole_labels(lift["cuts"], lift["order"], log["removed"], values, n)
    require(labels == lift["labels"], "EXACT_RANK_EMBEDDING_MISMATCH")
    verify_positive(row, labels, checker)


def validate_log_result(event):
    status, count, done = (event[x] for x in ("status", "source_count", "exhausted"))
    first, yes, no = (event[x] for x in ("first", "liftable", "nonliftable"))
    unresolved_lift = event.get("unvalidated_lift")
    require(type(count) is int and count >= 0 and type(done) is bool, "BAD_SOURCE_COUNTER")
    if count == 0:
        require(all(item is None for item in (first, yes, no, unresolved_lift)), "WITNESS_WITHOUT_SOURCE")
    if unresolved_lift is not None:
        require(status == "INCOMPLETE" and yes is None and type(unresolved_lift) is dict and
                unresolved_lift.get("lift") is not None, "UNVALIDATED_LIFT_ESCAPED_PARTIAL_LOG")
    if status == "INCOMPLETE":
        require(not done and (first is not None or unresolved_lift is not None or
                              yes is None and no is None),
                "WRONG_INCOMPLETE_DELETION_LOG")
    else:
        require((count > 0) == (first is not None), "FIRST_SOURCE_EVIDENCE_MISSING")
    if first is not None:
        require(first == (no if first["lift"] is None else yes), "FIRST_EVIDENCE_UNBOUND")
    require(yes is None or yes["lift"] is not None, "LIFTABLE_WITNESS_MISSING_LIFT")
    require(no is None or no["lift"] is None, "NONLIFTABLE_WITNESS_HAS_LIFT")
    if yes is not None and no is not None:
        require(count >= 2 and yes["source"] != no["source"], "MIXED_SOURCE_CONTRADICTION")
    if status == "MIXED":
        require(yes is not None and no is not None, "MIXED_WITNESSES_INCOMPLETE")
    elif status == "ALL_LIFTABLE":
        require(done and yes is not None and no is None, "UNSEALED_ALL_LIFTABLE")
    elif status == "ALL_NONLIFTABLE":
        require(done and yes is None and no is not None, "UNSEALED_ALL_NONLIFTABLE")
    elif status == "NO_GRACEFUL_SOURCE":
        require(done and count == 0, "UNSEALED_NO_SOURCE")
    else:
        require(status == "INCOMPLETE", "UNREGISTERED_LOG_STATUS")
    for field, occurrence in (("E", yes), ("B", no)):
        claim = event[field]
        witnessed = occurrence is not None
        require(claim is witnessed or status == "INCOMPLETE" and not witnessed and claim is None,
                "LOG_EXISTENCE_BIT_UNBOUND " + field)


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


def comparator_allowed(outcomes):
    return outcomes.get("logs") == "COMPLETE" and outcomes.get("E") is False


def fixture_target(graph):
    names = {v: "rev:"+v for v in graph["vertices"]}
    return {"original": graph, "reversal_map": names,
            "reversal": {"vertices": list(names.values()),
                         "edges": [[names[u],names[v]] for u,v in graph["edges"]]}}


def validate_trace(cfg, path, result):
    start_wall = time.monotonic()
    row = (next(x for x in guard.registry() if x["id"] == cfg["operand"])
           if cfg["mode"] == "science" else None)
    portions, done = [], []
    active_stage = active_log = None
    ended = {}
    yes = no = tiny_seen = False
    u_witness = None
    lines = audit_events = 0
    log_events, stage_events = {}, {}
    logs = None
    checker = None

    def charge(n):
        nonlocal audit_events
        require(result["counts"]["events"]+audit_events+n <= cfg["limits"]["events"],
                "RETAINED_TRACE_EVENT_LIMIT")
        audit_events += n
        if active_stage is not None:
            stage_events[active_stage] = stage_events.get(active_stage, 0)+n
        if active_log is not None:
            log_events[active_log] = log_events.get(active_log, 0)+n

    if row is not None:
        charge(4096*len(row["logs"]))
        logs = verify_registry_logs(row)
    with path.open("rb") as stream:
        for raw in stream:
            lines += 1
            charge(48*len(raw)+256)
            event = json.loads(raw)
            require(type(event) is dict and record(event) == raw, "MALFORMED_TRACE_LINE")
            kind = event["kind"]
            if kind == "stage_begin":
                stage = event["stage"]
                require(active_stage is None and stage not in ended and stage in {"L","U"},
                        "DUPLICATED_OR_OVERLAPPING_STAGE")
                if stage == "U":
                    if row is not None:
                        require(comparator_allowed(ended.get("L", {})),
                                "UNRESTRICTED_FALLBACK_BEFORE_ALL_LOG_ABSENCE")
                    else:
                        require(tiny_seen, "MISSING_TINY_SOURCE_CONTROL")
                else:
                    require(row is not None, "RESEARCH_STAGE_ON_FIXTURE")
                active_stage = stage
            elif kind == "log_begin":
                ident = event["log_id"]
                require(active_stage == "L" and active_log is None and type(ident) is int and
                        ident == len(done)+1 <= len(logs), "WRONG_PHYSICAL_LOG_ORDER")
                active_log = ident
            elif kind == "log_end":
                ident = event["log_id"]
                require(active_stage == "L" and active_log == ident, "UNMATCHED_DELETION_LOG")
                validate_log_result(event)
                occurrences = []
                for field in ("first", "liftable", "nonliftable"):
                    occurrence = event[field]
                    if occurrence is not None and occurrence not in occurrences:
                        if checker is None:
                            checker = verifier()
                        count = len(occurrence.get("hole_dispositions") or [])
                        charge((4096+256*count)*
                               (len(row["original"]["vertices"])+len(row["original"]["edges"])))
                        verify_occurrence(row, logs[ident-1], occurrence, checker)
                        occurrences.append(occurrence)
                yes |= event["liftable"] is not None
                no |= event["nonliftable"] is not None
                done.append(event["status"])
                portions.append({"scope": "D", "log_id": ident, "status": event["status"],
                                 "measurement": _measurement(event, "D", cfg)})
                active_log = None
            elif kind == "positive":
                require(active_stage == "U" and active_log is None and u_witness is None and
                        event["level"] == "U" and event["literal_both"] is True, "UNBOUND_U_POSITIVE")
                u_witness = event["witness"]
                target = row if row is not None else fixture_target(guard.fixture_specs()[cfg["operand"]]["graph"])
                charge(4096*(len(target["original"]["vertices"])+len(target["original"]["edges"])))
                if checker is None:
                    checker = verifier()
                verify_positive(target, u_witness["labels"], checker)
            elif kind == "stage_end":
                stage = event["stage"]
                require(active_stage == stage and active_log is None, "UNMATCHED_STAGE_END")
                if stage == "L":
                    complete = len(done) == len(logs) and "INCOMPLETE" not in done
                    expected = {"logs": "COMPLETE" if complete else "INCOMPLETE", "E": yes, "B": no}
                    require(event["outcomes"] == expected and
                            all(type(event["outcomes"][key]) is bool for key in ("E","B")),
                            "DELETION_STAGE_DISPOSITION_MISMATCH")
                    ended[stage] = expected
                else:
                    require(event["status"] in {"POSITIVE", "NO_POSITIVE_RETAINED", "INCOMPLETE"} and
                            (event["status"] == "POSITIVE") == (u_witness is not None) and
                            event.get("witness") == u_witness, "U_DISPOSITION_TRACE_MISMATCH")
                    ended[stage] = event["status"]
                portions.append({"scope": stage, "measurement": _measurement(event, stage, cfg)})
                active_stage = None
            elif kind == "tiny_sources":
                require(row is None and not tiny_seen and active_stage is None and not ended and
                        event == {"kind": "tiny_sources", "count": FIXTURE_WITNESSES[cfg["operand"]]},
                        "TINY_SOURCE_CONTROL_MISMATCH")
                tiny_seen = True
            else:
                require(row is None and active_stage is None and cfg["operand"] not in FIXTURE_WITNESSES
                        and kind not in {"log_begin", "log_end", "stage_begin", "stage_end", "positive"},
                        "UNREGISTERED_TRACE_OPERATION")
    if result["status"] != "INCOMPLETE":
        require(active_stage is None and active_log is None, "TRUNCATED_COMPLETED_TRACE")
    unvisited = None
    if row is not None:
        next_log = len(done)
        if active_log is not None:
            require(active_stage == "L" and active_log == next_log+1 <= len(logs),
                    "UNBOUND_OPEN_DELETION_LOG")
            next_log += 1
        unvisited = [log["id"] for log in logs[next_log:]]
        if "outcomes" in result:
            expected = dict(ended.get("L", {}))
            expected["U"] = ended.get("U", "UNVISITED")
            reported_outcomes = result["outcomes"]
            require(active_stage is None and active_log is None and len(expected) == 4 and
                    reported_outcomes == expected and
                    all(type(reported_outcomes[key]) is bool for key in ("E", "B")),
                    "TERMINAL_OUTCOMES_TRACE_MISMATCH")
            require(result["status"] != "PROVISIONAL" or "INCOMPLETE" not in expected.values(),
                    "BURIED_INCOMPLETE")
        else:
            require(result["status"] == "INCOMPLETE", "MISSING_RESEARCH_OUTCOMES")
        if "outcomes" in result or "unvisited_log_ids" in result:
            reported = result.get("unvisited_log_ids")
            require(type(reported) is list and all(type(ident) is int for ident in reported) and
                    reported == unvisited, "TERMINAL_UNVISITED_LOG_IDS_MISMATCH")
    if row is None and cfg["operand"] in FIXTURE_WITNESSES:
        require(tiny_seen and result["status"] == "PASS" and u_witness is not None,
                "TINY_FIXTURE_TRACE_MISSING")
    return {"lines": lines, "sections": portions, "log_statuses": done,
            "trace_controller_wall_seconds": time.monotonic()-start_wall,
            "trace_controller_events": audit_events, "log_controller_events": log_events,
            "stage_controller_events": stage_events, "open_stage": active_stage, "open_log_id": active_log,
            "unvisited_log_ids": unvisited}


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


def audit_sections(report, trace, result, limits):
    """Combine exact worker phase deltas and conservative controller charges."""
    if trace is None:
        return
    report["attempts"] = result["counts"]["attempts"]
    report["events"] = result["counts"]["events"] + trace["trace_controller_events"]
    report["observed_cap_violation"] |= report["events"] > limits["events"]
    merged = {}
    for item in trace["sections"]:
        key = ("D", item["log_id"]) if item["scope"] == "D" else (item["scope"], None)
        accum = merged.setdefault(key, {k: 0 for k in ("attempts", "events", "worker_cpu", "worker_wall")})
        for k in accum:
            accum[k] += item["measurement"][k]
    totals = []
    for (scope, ident), m in sorted(merged.items()):
        events = (trace["log_controller_events"].get(ident, 0) if scope == "D"
                  else trace["stage_controller_events"].get(scope, 0))
        a, e, c, w = SECTION[scope]
        charged_cpu = m["worker_cpu"] + report["controller_seconds"] + CUSTODY_CPU
        charged_wall = m["worker_wall"] + trace["trace_controller_wall_seconds"] + CUSTODY_WALL
        totals.append({"scope": scope, "log_id": ident, "measurement": m,
                       "controller_events": events, "combined_cpu_upper": charged_cpu,
                       "section_wall_upper": charged_wall})
        report["observed_cap_violation"] |= (
            m["attempts"] > a or m["events"]+events > e or charged_cpu > c or charged_wall > w)
    report["cumulative_section_totals"] = totals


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
        if cpu + slots*CUSTODY_CPU+(6 if headroom else 0) > CAMPAIGN["cpu_seconds"]:
            return "campaign_cpu"
        if wall + slots*CUSTODY_WALL+(8 if headroom else 0) > CAMPAIGN["wall_seconds"]:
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
                args = ["-I", "-S", "-B", str(guard.HERE / "worker355.py"), str(plan), digest, str(where)]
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
        if trace is not None and cfg["mode"] == "science":
            audit_sections(report, trace, outcome, limits)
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


def _fixture_checks(controller, results):
    before = set(guard.SCRATCH.iterdir())
    original_read = guard.read

    def stale(path):
        body = original_read(path)
        if path.name == "SOURCE_FREEZE.json":
            body["sources"]["worker355.py"] = "0" * 64
        return body

    initial = config("fixture", "singleton")
    try:
        guard.read = stale
        rejected(lambda: controller.run(initial), "STALE_SOURCES")
    finally:
        guard.read = original_read
    require(set(guard.SCRATCH.iterdir()) == before, "PREWRITE_STALE_CREATED_PATHS")
    specs = guard.fixture_specs()
    needed = set(FIXTURE_WITNESSES) | {"hand", "oracle", "scope", "identity", "ipc",
                                    "node-cap", "interrupt", "wall", "memory", "accounting"}
    require(needed <= specs.keys(), "MISSING_REQUIRED_FIXED_FIXTURE")
    synthetic = io_regression()
    forced_gap = None
    for name, spec in specs.items():
        result = controller.run(config("fixture", name))
        report = controller.jobs[-1]
        results[name] = result
        require(result["status"] == FIXTURE_OUTCOMES.get(name, "PASS") and
                (result["status"] == spec["expected"] or name in FIXTURE_WITNESSES),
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
    control = {"original": {"vertices": list("abc"), "edges": [["a","b"],["b","c"]]}}
    tiny_logs = []
    for kind, omitted in (("leaf", ["a"]), ("leaf", ["c"]), ("two_leaves", ["a","c"]),
                          ("terminal_chain", ["a","b"]), ("terminal_chain", ["b","c"])):
        vertices = sorted(set("abc")-set(omitted))
        old_edges = [[u,v] for u,v in control["original"]["edges"] if u in vertices and v in vertices]
        new_edges = [e for e in control["original"]["edges"] if e not in old_edges]
        tiny_logs.append({"id": len(tiny_logs)+1, "kind": kind, "removed": omitted,
                          "retained": {"vertices": vertices, "edges": old_edges},
                          "removed_edges": new_edges})
    control["logs"] = tiny_logs
    verify_registry_logs(control)
    rejected(lambda: verify_registry_logs(control | {"logs": tiny_logs[:-1]}),
             "INCOMPLETE_PHYSICAL_DELETION_MENU")
    require(not comparator_allowed({"logs": "INCOMPLETE", "E": False}) and
            not comparator_allowed({"logs": "COMPLETE", "E": True}) and
            comparator_allowed({"logs": "COMPLETE", "E": False}), "CONDITIONAL_U_GATE_REGRESSION")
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
    return {"synthetic": synthetic, "native_between_job_read": forced_gap, "native_partition": actual}


def tests(controller):
    results = {}
    controls = ["stale_prewrite", "sticky_stop", "wrong_identity", "malformed_receipt",
                "omitted_deletion_log", "conditional_U_denial", "fresh_id", "aggregate_native_io"]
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
    require(ids == ["case-" + str(i).zfill(2) for i in range(1, 7)], "WRONG_SCIENCE_ROSTER")
    save(guard.SCRATCH / "DISCOVERY_START.json",
         {"release": digest, "registry": sha(guard.HERE / "REGISTRATION.json"), "originals": ids,
          "opening_outer_native": controller.first_native_sample, "initial_limits": CAMPAIGN,
          "custody_reserve_per_started_case_bytes_each_direction": CUSTODY_BYTES})
    results = []
    gate = None
    try:
        for operand in ids:
            require(len(controller.booked) < 6, "INITIAL_JOB_CEILING")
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
    require(mode in {"fixtures", "discovery"}, "UNREGISTERED_D355_ENTRY")
    guard.runtime_gate()
    native = bindings()
    with ExitStack() as stack:
        outer = outer_limits(native, stack)
        controller = Controller(native, outer, mode)
        if mode == "fixtures":
            tests(controller)
        else:
            discovery(controller)
