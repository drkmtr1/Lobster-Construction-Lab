"""Attributed serial controller for the exact D354 fixture and science scopes."""

from contextlib import ExitStack
import json
from itertools import permutations
from math import isfinite
import os
import shutil
import sys
import time

import guard354 as guard
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot


GIB = 1 << 30
MIB = 1 << 20
SECTION = {"Q": (10_000_000, 4_000_000_000, 600, 840),
           "R": (320_000_000, 128_000_000_000, 4800, 6720),
           "U": (20_000_000, 1_000_000_000, 300, 420)}
CAMPAIGN = {"read_bytes": 12*GIB, "write_bytes": 1536*MIB, "raw_bytes": 384*MIB,
            "cpu_seconds": 30_600, "wall_seconds": 42_840, "attempts": 2_040_000_000,
            "events": 774_000_000_000}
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


def allowed_logs(reference, m):
    """Physical A/B possibilities, independently filtered at actual boundary hosts."""
    names = sorted(reference["names"])
    edges = canonical_edges(reference["edges"])
    hosts = {item["host"] for item in reference["inverse"] if item["host"] is not None}
    targets = {"A": ({0, m, m - 1, m - 2}, {0, m - 2},
                      {(0, m), (0, m - 1), (0, m - 2)}),
               "B": ({0, 1, m - 1, m}, {1, m - 1},
                      {(0, m), (0, m - 1), (1, m - 1)})}
    output = {}
    for kind, (palette, permitted, pattern) in targets.items():
        for values in permutations(sorted(palette)):
            labels = dict(zip(names, values, strict=True))
            if (all(labels[v] in permitted for v in hosts) and
                    canonical_edges((labels[u], labels[v]) for u, v in edges) == pattern):
                output[(kind, tuple(sorted(labels.items())))] = labels
    return output


def cut_inventory(q, ranks):
    n = len(q["vertices"])
    require(set(ranks) == set(q["vertices"]) and set(ranks.values()) == set(range(n))
            and all(type(x) is int for x in ranks.values()) and ranks[q["root"]] == 0,
            "BAD_NAMED_SOURCE_RANKS")
    out = []
    for cut in range(n):
        h = {v: (a - cut) % n for v, a in ranks.items()}
        if sorted(abs(h[u] - h[v]) for u, v in q["edges"]) == list(range(1, n)):
            out.append(cut)
    return out


def verify_positive(original, reverse, reversal_map, labels, checker):
    require(type(labels) is dict and set(labels) == set(reversal_map), "POSITIVE_ORIGINAL_NAMES")
    other = {reversal_map[v]: x for v, x in labels.items()}
    for graph, values in ((original, labels), (reverse, other)):
        digest = checker.verify_graph(graph)["graph_digest"]
        require(checker.verify_certificate(graph, values, digest)["valid"], "ACTUAL_CHECKER_REJECTED")


def verify_reflection(row, q, event, level, labels):
    ranks, fixed = event["ranks"], event["shell_labels"]
    off, n = int(event["pattern"] == "B"), len(ranks)
    require({v: labels.get(v) for v in fixed} == fixed, "SHELL_LABEL_DRIFT")
    flip = {}
    for v in q["vertices"]:
        if v != q["root"]:
            r, x = ranks[v], labels[v] - off
            require(x in {r, n-r}, "UNAUTHORIZED_RANK_REFLECTION")
            if 2*r != n:
                flip[v] = x != r
    if level == "R_s":
        require(not any(flip.values()), "RS_USED_A_REFLECTION")
    if level == "C":
        components = {v: set() for v in q["vertices"] if v != q["root"]}
        for u, v in q["edges"]:
            if q["root"] not in (u, v):
                components[u].add(v)
                components[v].add(u)
        open_names = set(components)
        while open_names:
            queue = [open_names.pop()]
            for u in queue:
                fresh = components[u] & open_names
                queue.extend(sorted(fresh))
                open_names.difference_update(fresh)
            require(len({flip[v] for v in queue if v in flip}) <= 1,
                    "C_USED_NONUNIFORM_COMPONENT_REFLECTION")
    verify_positive(row["original"], row["reversal"], row["reversal_map"], labels, verifier())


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


def _status(complete, positive):
    return "POSITIVE" if positive else "NONFINDING" if complete else "INCOMPLETE"


def validate_trace(cfg, path, result):
    row = (next(x for x in guard.registry() if x["id"] == cfg["operand"])
           if cfg["mode"] == "science" else None)
    levels = ("R_s", "C", "P")
    first = {key: False for key in levels}
    completed_first, complete_adaptive = [], []
    active_stage = active_q = None
    phases = {"first": [], "adaptive": []}
    menus = {}
    stages = {}
    portions = []
    tiny_seen = False
    scope_positive = None
    any_adaptive = False
    inventory = False
    lines = 0
    structural_events = 4096*len(row["shells"]) if row is not None else 0
    require(result["counts"]["events"]+structural_events <= cfg["limits"]["events"],
            "RETAINED_SHELL_INVENTORY_EVENT_LIMIT")
    audit_events = structural_events
    q_events = {}
    stage_events = {}
    known_cases = None
    if row is not None:
        known_cases = {i+1: allowed_logs(row_shell, len(row["original"]["edges"]))
                       for i, row_shell in enumerate(row["shells"])}
        eligible = [i for i in known_cases if known_cases[i]]
    u_labels = None
    with path.open("rb") as stream:
        for raw in stream:
            lines += 1
            charge = 48*len(raw)+256
            require(result["counts"]["events"]+audit_events+charge <= cfg["limits"]["events"],
                    "RETAINED_TRACE_EVENT_LIMIT")
            audit_events += charge
            if active_stage is not None:
                stage_events[active_stage] = stage_events.get(active_stage, 0)+charge
            if active_q is not None:
                h = active_q[1]
                q_events[h] = q_events.get(h, 0)+charge
            event = json.loads(raw)
            require(type(event) is dict and record(event) == raw, "MALFORMED_TRACE_LINE")
            kind = event["kind"]
            if kind == "stage_begin":
                stage = event["stage"]
                require(active_stage is None and stage not in stages and stage in {"R", "U"},
                        "DUPLICATED_OR_OVERLAPPING_STAGE")
                if stage == "U" and row is not None:
                    require(stages.get("R", {}).get("outcomes", {}).get("P") == "NONFINDING",
                            "UNRESTRICTED_FALLBACK_BEFORE_COMPLETE_NONFINDING")
                if stage == "U" and row is None:
                    require(tiny_seen, "TINY_SOURCE_CONTROL_MISSING")
                require(stage != "R" or row is not None, "RESEARCH_STAGE_ON_FIXTURE")
                active_stage = stage
            elif kind == "shell_inventory":
                require(active_stage == "R" and not inventory and not phases["first"] and
                        event["shell_count"] == len(row["shells"]) and event["eligible_shell_ids"] == eligible,
                        "WRONG_COMPLETE_SHELL_INVENTORY")
                inventory = True
            elif kind == "quotient_begin":
                ident, phase = event["shell_id"], event["phase"]
                require(active_stage == "R" and inventory and active_q is None and
                        type(ident) is int and phase in phases and ident in eligible,
                        "WRONG_QUOTIENT_ORDER")
                if phase == "first":
                    require(not phases["adaptive"] and not phases["first"] == eligible and
                            ident == eligible[len(phases["first"])], "WRONG_FIRST_SOURCE_ORDER")
                else:
                    available = [h for h in completed_first if menus[("first", h)]["closed"] == "FIRST_SOURCE"]
                    require(completed_first == eligible and not first["P"] and not any_adaptive and
                            len(phases["adaptive"]) < len(available) and
                            ident == available[len(phases["adaptive"])], "UNISSUED_ADAPTIVE_PHASE")
                shelf = row["shells"][ident-1]
                q = event["quotient"]
                ports = {(item["host"], next(v for v in item["original"] if v != item["host"]))
                         for item in shelf["inverse"] if item["host"] is not None}
                require(canonical_edges(event["shell"]) == canonical_edges(shelf["edges"]) and
                        q["root"] == shelf["root"] and q["vertices"] == shelf["quotient"]["vertices"] and
                        canonical_edges(q["edges"]) == canonical_edges(shelf["quotient"]["edges"]) and
                        len(q["attachments"]) == len(ports) and set(map(tuple, q["attachments"])) == ports,
                        "QUOTIENT_NOT_BOUND_TO_SHELL")
                checked_menu(event["assignments"], known_cases[ident])
                entry = {"attempts": 0, "balanced": 0, "sources": 0, "cursor": None}
                if phase == "adaptive":
                    entry = menus[("first", ident)]["exit"]
                require(event["at_attempt_ordinal"] == entry["attempts"] and
                        event["at_source_ordinal"] == entry["sources"] and
                        event["cursor"] == entry["cursor"], "QUOTIENT_CURSOR_CHANGED_ON_RESUME")
                phases[phase].append(ident)
                active_q = (phase, ident)
                menus[active_q] = {"quotient": q, "logs": set(), "ranks": None, "found": False,
                                   "entry": entry}
            elif kind == "log_result":
                ident, phase = event["shell_id"], event["phase"]
                require(active_stage == "R" and active_q == (phase, ident), "UNBOUND_SAFE_LOG")
                group = menus[active_q]
                q = group["quotient"]
                key = (event["pattern"], tuple(sorted(event["shell_labels"].items())))
                require(key in known_cases[ident], "UNSAFE_SHELL_ASSIGNMENT")
                cuts = cut_inventory(q, event["ranks"])
                require(cuts and cuts == event["valid_cuts"], "UNBOUND_GRACEFUL_CIRCULAR_SOURCE")
                entries = event["outcomes"]
                require(set(entries) == (set(levels) if phase == "first" else {"P"}),
                        "MISSING_RECONSTRUCTION_TEST")
                if phase == "first":
                    require(key not in group["logs"] and group["ranks"] in (None, event["ranks"]),
                            "DUPLICATE_OR_CHANGED_FIRST_SOURCE")
                    group["logs"].add(key)
                    group["ranks"] = event["ranks"]
                else:
                    require(event["ranks"] != menus[("first", ident)]["ranks"], "RESTARTED_FIRST_SOURCE")
                flags = {}
                for level, witness in entries.items():
                    require(type(witness) is dict and set(witness) >= {"labels", "certificate"} and
                            type(witness["certificate"]) is dict,
                            "MALFORMED_RECONSTRUCTION_RESULT")
                    flags[level] = witness["labels"] is not None
                    if flags[level]:
                        require(event["literal_checked"] is True, "UNVERIFIED_POSITIVE_RECORD")
                        nested = 4096*(len(row["original"]["vertices"])+len(row["original"]["edges"]))
                        require(result["counts"]["events"]+audit_events+nested <= cfg["limits"]["events"],
                                "RETAINED_CHECKER_EVENT_LIMIT")
                        audit_events += nested
                        q_events[ident] = q_events.get(ident, 0)+nested
                        stage_events["R"] = stage_events.get("R", 0)+nested
                        verify_reflection(row, q, event, level, witness["labels"])
                if phase == "first":
                    require((not flags["R_s"] or flags["C"]) and (not flags["C"] or flags["P"]),
                            "REFLECTION_HIERARCHY_CONTRADICTION")
                    for level in levels:
                        first[level] |= flags[level]
                else:
                    require(flags["P"] and not group["found"], "ADAPTIVE_RECORD_WITHOUT_FIRST_POSITIVE")
                    any_adaptive = True
                    group["found"] = True
            elif kind == "quotient_end":
                ident, phase, status = event["shell_id"], event["phase"], event["status"]
                require(active_stage == "R" and active_q == (phase, ident), "UNMATCHED_QUOTIENT_END")
                group = menus[active_q]
                exit_state = event["cursor"]
                entry = group["entry"]
                require(set(exit_state) == {"attempts", "balanced", "sources", "cursor"} and
                        all(type(exit_state[k]) is int and exit_state[k] >= entry[k]
                            for k in ("attempts", "balanced", "sources")) and
                        exit_state["balanced"] >= exit_state["sources"],
                        "WRONG_QUOTIENT_PREFIX_COUNTERS")
                measurement = _measurement(event, "Q", cfg)
                gap = measurement["attempts"] - exit_state["attempts"] + entry["attempts"]
                require(gap == 0 or status == "INCOMPLETE" and gap == 1,
                        "QUOTIENT_PREFIX_ATTEMPT_MISMATCH")
                if phase == "first":
                    require(status in {"FIRST_SOURCE", "NO_SOURCE", "INCOMPLETE"}, "WRONG_FIRST_STATUS")
                    if status == "FIRST_SOURCE":
                        require(group["logs"] == set(known_cases[ident]) and
                                exit_state["sources"] == 1 and exit_state["cursor"] == group["ranks"],
                                "OMITTED_FIRST_SOURCE_LOG")
                    if status == "NO_SOURCE":
                        require(not group["logs"] and exit_state["sources"] == 0,
                                "SOURCE_LOG_WITHOUT_SOURCE")
                    if status != "INCOMPLETE":
                        completed_first.append(ident)
                else:
                    require(status in {"POSITIVE", "EXHAUSTED", "INCOMPLETE"} and
                            (status == "POSITIVE") == group["found"], "WRONG_ADAPTIVE_STATUS")
                    if status == "EXHAUSTED":
                        complete_adaptive.append(ident)
                group["closed"] = status
                group["exit"] = exit_state
                portions.append({"scope": "Q", "shell_id": ident, "phase": phase, "status": status,
                                 "measurement": measurement})
                active_q = None
            elif kind == "positive":
                require(active_stage == "U" and active_q is None and scope_positive is None and
                        event["level"] == "U" and event["literal_both"] is True, "UNBOUND_U_POSITIVE")
                scope_positive = event["witness"]
                u_labels = scope_positive["labels"]
                if row is not None:
                    verify_positive(row["original"], row["reversal"], row["reversal_map"], u_labels, verifier())
                else:
                    original = guard.fixture_specs()[cfg["operand"]]["graph"]
                    names = {v: "rev:"+v for v in original["vertices"]}
                    reverse = {"vertices": list(names.values()),
                               "edges": [[names[u], names[v]] for u, v in original["edges"]]}
                    require(u_labels == FIXTURE_WITNESSES[cfg["operand"]], "TINY_WITNESS_CHANGED")
                    verify_positive(original, reverse, names, u_labels, verifier())
            elif kind == "stage_end":
                stage = event["stage"]
                require(active_stage == stage and active_q is None, "UNMATCHED_STAGE_END")
                if stage == "R":
                    done = inventory and completed_first == eligible
                    remaining = [h for h in completed_first if menus[("first", h)]["closed"] == "FIRST_SOURCE"]
                    if first["P"] or not done:
                        adaptive = "UNVISITED"
                    elif any_adaptive:
                        adaptive = "POSITIVE"
                    else:
                        adaptive = "NONFINDING" if complete_adaptive == remaining else "INCOMPLETE"
                    expected = {"first_source": "COMPLETE" if done else "INCOMPLETE",
                                "first_R_s": _status(done, first["R_s"]),
                                "first_C": _status(done, first["C"]),
                                "first_P": _status(done, first["P"]), "adaptive": adaptive,
                                "P": _status(done and adaptive == "NONFINDING", first["P"] or any_adaptive)}
                    require(event["outcomes"] == expected, "SAFE_STAGE_TRACE_DISPOSITION_MISMATCH")
                else:
                    require(event["status"] in {"POSITIVE", "NO_POSITIVE_RETAINED", "INCOMPLETE"} and
                            (event["status"] == "POSITIVE") == (scope_positive is not None) and
                            event.get("witness") == scope_positive, "U_DISPOSITION_TRACE_MISMATCH")
                stages[stage] = event
                portions.append({"scope": stage, "measurement": _measurement(event, stage, cfg)})
                active_stage = None
            elif kind == "tiny_quotient":
                count = 2 if cfg["operand"] == "three" else 1
                require(row is None and cfg["operand"] in FIXTURE_WITNESSES and
                        not tiny_seen and active_stage is None and not stages and
                        event == {"kind": "tiny_quotient", "balanced_ranks": count,
                                  "cut_free_ranks": 0, "circular_sources": count},
                        "TINY_SOURCE_CONTROL_MISMATCH")
                tiny_seen = True
            else:
                require(row is None and active_stage is None and
                        cfg["operand"] in {"hand", "oracle", "scope", "identity", "ipc", "accounting"},
                        "UNREGISTERED_TRACE_OPERATION")
    if result["status"] != "INCOMPLETE":
        require(active_stage is None and active_q is None, "TRUNCATED_COMPLETED_TRACE")
    if row is not None and "outcomes" in result:
        out = dict(stages.get("R", {}).get("outcomes", {}))
        out["U"] = stages.get("U", {}).get("status", "UNVISITED")
        require(len(out) == 7 and result["outcomes"] == out, "TERMINAL_OUTCOMES_TRACE_MISMATCH")
        require(result["status"] != "PROVISIONAL" or "INCOMPLETE" not in out.values(),
                "BURIED_INCOMPLETE")
    if row is not None and result["status"] == "PROVISIONAL":
        require("outcomes" in result, "MISSING_RESEARCH_OUTCOMES")
    if row is None and cfg["operand"] in FIXTURE_WITNESSES:
        require(tiny_seen and result["status"] == "PASS" and u_labels == FIXTURE_WITNESSES[cfg["operand"]],
                "TINY_FIXTURE_TRACE_MISSING")
    return {"lines": lines, "sections": portions, "first": first, "adaptive_positive": any_adaptive,
            "trace_controller_events": audit_events, "quotient_controller_events": q_events,
            "stage_controller_events": stage_events,
            "open_stage": active_stage, "open_quotient": active_q}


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
        key = ("Q", item["shell_id"]) if item["scope"] == "Q" else (item["scope"], None)
        accum = merged.setdefault(key, {k: 0 for k in ("attempts", "events", "worker_cpu", "worker_wall")})
        for k in accum:
            accum[k] += item["measurement"][k]
    totals = []
    for (scope, ident), m in sorted(merged.items()):
        events = (trace["quotient_controller_events"].get(ident, 0) if scope == "Q"
                  else trace["stage_controller_events"].get(scope, 0))
        a, e, c, w = SECTION[scope]
        charged_cpu = m["worker_cpu"] + report["controller_seconds"] + CUSTODY_CPU
        charged_wall = m["worker_wall"] + CUSTODY_WALL
        totals.append({"scope": scope, "shell_id": ident, "measurement": m,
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
                args = ["-I", "-S", "-B", str(guard.HERE / "worker354.py"), str(plan), digest, str(where)]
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
            body["sources"]["worker354.py"] = "0" * 64
        return body

    initial = config("fixture", "singleton")
    try:
        guard.read = stale
        rejected(lambda: controller.run(initial), "STALE_SOURCES")
    finally:
        guard.read = original_read
    require(set(guard.SCRATCH.iterdir()) == before, "PREWRITE_STALE_CREATED_PATHS")
    specs = guard.fixture_specs()
    require(len(specs) == 13, "WRONG_FIXED_FIXTURE_COUNT")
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
    payload = read(guard.HERE/"FIXTURES.json")["accounting"]["bytes"]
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
    fixed_shell = {"edges": [["a", "b"], ["b", "c"], ["c", "d"]],
                   "names": list("abcd"), "inverse": [{"host": "c"}, {"host": "d"}]}
    known = allowed_logs(fixed_shell, 5)
    required = {("B", (("a", 5), ("b", 0), ("c", 4), ("d", 1)))}
    require(set(known) == required, "BAD_SAFE_SHELL_MENU_CONTROL")
    rejected(lambda: checked_menu([], known), "INCOMPLETE_NAMED_SAFE_LOGS")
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
                "omitted_named_pattern", "fresh_id", "aggregate_native_io"]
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


def checked_menu(actual, expected):
    rows = {(k, tuple(sorted(v.items()))) for k, v in actual}
    require(len(rows) == len(actual) and rows == set(expected), "INCOMPLETE_NAMED_SAFE_LOGS")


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
    require(mode in {"fixtures", "discovery"}, "UNREGISTERED_D354_ENTRY")
    guard.runtime_gate()
    native = bindings()
    with ExitStack() as stack:
        outer = outer_limits(native, stack)
        controller = Controller(native, outer, mode)
        if mode == "fixtures":
            tests(controller)
        else:
            discovery(controller)
