"""Attributed serial controller for the exact D359 fixture and science scopes."""

from contextlib import ExitStack
from errno import EACCES
from hashlib import sha256
import json
from math import factorial, perm
import os
import shutil
import sys
import time

import guard359 as guard
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot


GIB = 1 << 30
MIB = 1 << 20
CAMPAIGN = {"read_bytes": 48*GIB, "write_bytes": 12*GIB, "raw_bytes": 3*GIB,
            "cpu_seconds": 21600, "wall_seconds": 32400, "attempts": 18_000_000_000,
            "events": 24_000_000_000_000}
COMBINED = {"read_bytes": 72*GIB, "write_bytes": 18*GIB, "raw_bytes": 4608*MIB,
            "cpu_seconds": 32400, "wall_seconds": 48600, "attempts": 27_000_000_000,
            "events": 36_000_000_000_000}
MAX_CORE_ROW_BYTES = 256
MAX_RESULT_BYTES = MIB
MAXIMUM_SOURCE_COUNTS = (120960, 15120, 90720, 6048, 1512, 90720)
MAXIMUM_CANDIDATE_PIVOTS = (604800, 90720, 453600, 30240, 9072, 453600)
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


class CoreView:
    """Verify named graph identities once and reconstruct retained ordinals."""

    def __init__(self, inventory, checker):
        self.inventory = inventory
        self.checker = checker
        self.original = inventory["original"]
        self.reversal = inventory["reversal"]
        self.names = sorted(self.original["vertices"])
        self.size = len(self.names)
        require(3 <= self.size <= 10 and len(set(self.names)) == self.size,
                "D359_ORIGINAL_NAMES")
        adjacency = {name: set() for name in self.names}
        for u, v in self.original["edges"]:
            require(u in adjacency and v in adjacency and u != v and v not in adjacency[u],
                    "D359_ORIGINAL_INCIDENCE")
            adjacency[u].add(v)
            adjacency[v].add(u)
        self.edges = {tuple(sorted(edge)) for edge in self.original["edges"]}
        self.core = [name for name in self.names if len(adjacency[name]) > 1]
        core_names = set(self.core)
        self.core_edges = sorted(edge for edge in self.edges if set(edge) <= core_names)
        self.neighbors = {u: sorted(adjacency[u] & core_names) for u in self.core}
        self.pendant_pools = {u: sorted(adjacency[u] - core_names) for u in self.core}
        hosts = [u for u in self.core if self.pendant_pools[u]]
        pools = [self.pendant_pools[u] for u in hosts]
        quotas = list(map(len, pools))
        self.placements = perm(self.size, len(self.core))
        require(0 < len(self.core) <= 6 and 0 < sum(quotas) <= 6 and
                inventory["order"] == self.size and inventory["core"] == self.core and
                inventory["hosts"] == hosts and inventory["pools"] == pools and
                inventory["quotas"] == quotas and inventory["placements"] == self.placements and
                sorted(tuple(sorted(e)) for e in inventory["core_edges"]) == self.core_edges,
                "D359_FROZEN_CORE_MISMATCH")
        self.pool_bound = factorial(sum(quotas))
        for quota in quotas:
            self.pool_bound //= factorial(quota)
        self.reverse_map = inventory["reversal_map"]
        require(type(self.reverse_map) is dict and set(self.reverse_map) == set(self.names) and
                len(set(self.reverse_map.values())) == self.size and
                set(self.reverse_map.values()) == set(self.reversal["vertices"]) and
                {tuple(sorted((self.reverse_map[u], self.reverse_map[v]))) for u, v in self.edges} ==
                {tuple(sorted(edge)) for edge in self.reversal["edges"]},
                "D359_FROZEN_REVERSAL_MISMATCH")
        for name, graph in (("original", self.original), ("reversal", self.reversal)):
            result = checker.verify_graph(graph)
            require(result["valid"] and result["graph_digest"] == inventory[name + "_sha256"],
                    "D359_FROZEN_GRAPH_DIGEST")

    def unrank(self, ordinal):
        require(type(ordinal) is int and 1 <= ordinal <= self.placements,
                "D359_PLACEMENT_ORDINAL_RANGE")
        ranks = list(range(self.size))
        core = []
        index = ordinal - 1
        for position in range(len(self.core)):
            divisor = perm(self.size - position - 1, len(self.core) - position - 1)
            choice, index = divmod(index, divisor)
            core.append(ranks.pop(choice))
        return core

    def palette(self, core):
        ranks = dict(zip(self.core, core, strict=True))
        used = {abs(ranks[u] - ranks[v]) for u, v in self.core_edges}
        return ranks, used

    def check_certificate(self, labels, core):
        require(type(labels) is dict and set(labels) == set(self.names) and
                all(type(label) is int for label in labels.values()) and
                [labels[u] for u in self.core] == core,
                "D359_WRONG_NAMED_CERTIFICATE_CORE")
        reversed_labels = {self.reverse_map[u]: label for u, label in labels.items()}
        require(self.checker.verify_certificate(self.original, labels,
                                                self.inventory["original_sha256"])["valid"] and
                self.checker.verify_certificate(self.reversal, reversed_labels,
                                                self.inventory["reversal_sha256"])["valid"],
                "D359_ACTUAL_OR_REVERSAL_CHECKER_REJECTED")


def actual_views(case):
    checker = verifier()
    target = CoreView(case, checker)
    terminals = [u for u in target.core if len(target.neighbors[u]) == 1]
    require(type(case["reductions"]) is list and [log["v"] for log in case["reductions"]] == terminals,
            "D359_ACTUAL_TERMINAL_MENU_MISMATCH")
    sources = []
    for log in case["reductions"]:
        v, u, moved = (log[field] for field in ("v", "u", "moved"))
        require(target.neighbors[v] == [u] and moved == target.pendant_pools[v] and bool(moved),
                "D359_WRONG_PHYSICAL_REDUCTION_PORT")
        removed = {tuple(sorted((v, w))) for w in moved}
        added = {tuple(sorted((u, w))) for w in moved}
        for key, edges in (("removed", removed), ("added", added)):
            raw = log[key]
            require(type(raw) is list and len(raw) == len(edges) and
                    {tuple(sorted(edge)) for edge in raw} == edges, "D359_WRONG_INVERSE_INCIDENCE")
        source = CoreView(log["source"], checker)
        require(source.names == target.names and source.core == [w for w in target.core if w != v] and
                source.edges == (target.edges - removed | added) and source.reverse_map == target.reverse_map,
                "D359_WRONG_NAMED_FLATTENING")
        sources.append(source)
    return target, sources


def status_counts():
    return {"rows": 0, "R": 0, "X": 0, "O": 0}


class TraceReplay:
    """Check retained literal order; the worker's coefficient values are not replayed."""

    def __init__(self, case):
        self.logs = case["reductions"]
        self.target, self.sources = actual_views(case)
        self.log, self.source_ordinal, self.comparator_ordinal = 0, 1, 1
        self.pivots = ()
        self.pivot_index = 0
        self.source_counts = [status_counts() for _ in self.logs]
        self.comparator_counts = status_counts()
        self.first_sources = []
        self.first_classes = {}
        self.classes = {f"{local}{nonlocal_}": 0 for local in (0, 1) for nonlocal_ in (0, 1)}
        self.joint = None
        self.comparator_odd = None
        self.rows = 0

    def cursor(self):
        if self.joint is not None or self.comparator_odd is not None:
            return None
        if self.pivot_index < len(self.pivots):
            return ["p", self.log, self.source_ordinal - 1, self.pivots[self.pivot_index]]
        if self.log < len(self.logs):
            if self.source_ordinal <= self.sources[self.log].placements:
                return ["s", self.log, self.source_ordinal]
            self.log += 1
            self.source_ordinal = 1
            if self.log < len(self.logs):
                return ["s", self.log, self.source_ordinal]
        if self.comparator_ordinal <= self.target.placements:
            return ["c", self.comparator_ordinal]
        return None

    def check_status(self, status, view, ordinal, counts):
        require(status in ("R", "X", "O"), "D359_WRONG_CORE_STATUS")
        ranks, used = view.palette(view.unrank(ordinal))
        require((status == "R") == (len(used) != len(view.core_edges)),
                "D359_WRONG_REPEATED_CORE_DISPOSITION")
        counts["rows"] += 1
        counts[status] += 1
        return ranks, used

    def consume(self, row):
        cursor = self.cursor()
        require(cursor is not None, "D359_POST_TERMINAL_CONTINUATION")
        require(type(row) is list and row and row[0] == cursor[0], "D359_WRONG_TRACE_PHASE")
        if cursor[0] == "s":
            require(len(row) == 4 and type(row[1]) is int and type(row[2]) is int and
                    row[1:3] == cursor[1:], "D359_SOURCE_ORDER_OR_NUMBER")
            _, log, ordinal, status = row
            counts = self.source_counts[log]
            view = self.sources[log]
            ranks, used = self.check_status(status, view, ordinal, counts)
            self.source_ordinal += 1
            self.pivots, self.pivot_index = (), 0
            if status == "O":
                if counts["O"] == 1:
                    self.first_sources.append((log, ordinal))
                available = set(range(view.size)) - set(ranks.values())
                donor_rank = ranks[self.logs[log]["u"]]
                self.pivots = tuple(b for b in sorted(available) if abs(b - donor_rank) not in used)
        elif cursor[0] == "p":
            require(len(row) == 4 and all(type(item) is int for item in row[1:]) and
                    row[1] == cursor[3] and row[2] in (0, 1) and row[3] in (0, 1),
                    "D359_PIVOT_ORDER_OR_PARITY")
            _, b, local, nonlocal_ = row
            locator = (self.log, self.source_ordinal - 1, b)
            key = f"{local}{nonlocal_}"
            self.classes[key] += 1
            self.first_classes.setdefault(key, (*locator, local, nonlocal_))
            self.pivot_index += 1
            if local ^ nonlocal_:
                self.joint = locator
        else:
            require(len(row) == 3 and type(row[1]) is int and row[1] == cursor[1],
                    "D359_COMPARATOR_ORDER_OR_NUMBER")
            _, ordinal, status = row
            self.check_status(status, self.target, ordinal, self.comparator_counts)
            self.comparator_ordinal += 1
            if status == "O":
                self.comparator_odd = ordinal
        self.rows += 1

    def target_core(self, log, ordinal, b):
        source = self.sources[log]
        ranks = dict(zip(source.core, source.unrank(ordinal), strict=True))
        ranks[self.logs[log]["v"]] = b
        return [ranks[u] for u in self.target.core]

    def check_odd_count(self, count, view):
        require(type(count) is int and 1 <= count <= view.pool_bound and count % 2 == 1,
                "D359_WRONG_RETAINED_ODD_COUNT")

    def check_locator(self, item, expected, fields, keys):
        require(type(item) is dict and set(item) == set(fields) and
                all(type(item[k]) is int for k in keys) and
                tuple(item[k] for k in keys) == expected, "D359_WRONG_RETAINED_FIRST_IDENTITY")

    def check_core(self, item, expected):
        actual = item["core"]
        require(type(actual) is list and all(type(x) is int for x in actual) and actual == expected,
                "D359_RETAINED_CORE_MISMATCH")

    def check_records(self, result):
        first_sources, first_classes = (result[key] for key in ("first_sources", "first_classes"))
        require(type(first_sources) is list and len(first_sources) == len(self.first_sources) and
                type(first_classes) is list and len(first_classes) == len(self.first_classes),
                "D359_OMITTED_OR_EXTRA_FIRST_RECORD")
        for item, locator in zip(first_sources, self.first_sources, strict=True):
            self.check_locator(item, locator, ("log", "ordinal", "core", "integer_count", "labels"),
                               ("log", "ordinal"))
            log, ordinal = locator
            view = self.sources[log]
            core = view.unrank(ordinal)
            self.check_core(item, core)
            self.check_odd_count(item["integer_count"], view)
            view.check_certificate(item["labels"], core)
        joint_labels = None
        for item, locator in zip(first_classes, self.first_classes.values(), strict=True):
            self.check_locator(item, locator,
                               ("log", "ordinal", "b", "local", "nonlocal", "local_count",
                                "nonlocal_count", "core", "local_labels", "nonlocal_labels"),
                               ("log", "ordinal", "b", "local", "nonlocal"))
            log, ordinal, b, local, nonlocal_ = locator
            core = self.target_core(log, ordinal, b)
            counts = [item["local_count"], item["nonlocal_count"]]
            self.check_core(item, core)
            require(all(type(n) is int and n >= 0 for n in counts) and
                    sum(counts) <= self.target.pool_bound and [n % 2 for n in counts] == [local, nonlocal_],
                    "D359_WRONG_RETAINED_CLASS_COUNT")
            for key, count, is_local in (("local_labels", counts[0], True),
                                          ("nonlocal_labels", counts[1], False)):
                labels = item[key]
                require((labels is None) == (count == 0), "D359_CLASS_WITNESS_CUSTODY")
                if count:
                    self.target.check_certificate(labels, core)
                    donor = labels[self.logs[log]["u"]]
                    moved = [labels[w] for w in self.logs[log]["moved"]]
                    before = {abs(x - donor) for x in moved}
                    after = {abs(x - b) for x in moved}
                    require((len(before) == len(moved) and before == after) == is_local,
                            "D359_WRONG_LITERAL_SOURCE_MERGE_CLASS")
                    if is_local:
                        view = self.sources[log]
                        view.check_certificate(labels, view.unrank(ordinal))
            if self.joint == (log, ordinal, b):
                joint_labels = item["local_labels"] if local else item["nonlocal_labels"]
        if self.joint is None:
            require(result["joint"] is None, "D359_ANOMALOUS_JOINT_WITNESS")
        else:
            item = result["joint"]
            self.check_locator(item, self.joint, ("log", "ordinal", "b", "core", "target_labels"),
                               ("log", "ordinal", "b"))
            self.check_core(item, self.target_core(*self.joint))
            require(joint_labels is not None and item["target_labels"] == joint_labels and
                    all(type(value) is int for value in item["target_labels"].values()),
                    "D359_JOINT_WITNESS_DISAGREEMENT")
        if self.comparator_odd is None:
            require(result["comparator"] is None, "D359_ANOMALOUS_COMPARATOR_WITNESS")
        else:
            item = result["comparator"]
            self.check_locator(item, (self.comparator_odd,),
                               ("ordinal", "core", "integer_count", "labels"), ("ordinal",))
            core = self.target.unrank(self.comparator_odd)
            self.check_core(item, core)
            self.check_odd_count(item["integer_count"], self.target)
            self.target.check_certificate(item["labels"], core)

    def outcome(self):
        if self.joint is not None:
            return "JOINT_POSITIVE"
        if self.comparator_odd is not None:
            return "COMPARATOR_ODD"
        if self.comparator_counts["rows"] == self.target.placements:
            return "COMPARATOR_NO_ODD"
        return None

    def verify_boundary(self, result):
        cursor = self.cursor()
        outcome = self.outcome()
        if result["status"] == "PROVISIONAL":
            require(cursor is None and outcome is not None, "D359_PREMATURE_PROVISIONAL")
            require(result["cursor"] is None and result["outcome"] == outcome,
                    "D359_WRONG_PROVISIONAL_OUTCOME")
        else:
            require(result["status"] == "INCOMPLETE" and result["outcome"] == "INCOMPLETE" and
                    (cursor is not None or result.get("native_stop") is True),
                    "D359_WRONG_INCOMPLETE_OUTCOME")
            stated = result["cursor"]
            require(stated == cursor and (stated is None or
                    type(stated) is list and all(type(n) is int for n in stated[1:])),
                    "D359_WRONG_INCOMPLETE_CURSOR")

    def summary(self):
        return {"rows": self.rows, "sources": self.source_counts, "pivots": self.classes,
                "comparator": self.comparator_counts,
                "first_sources": [list(identity) for identity in self.first_sources],
                "first_classes": [list(identity) for identity in self.first_classes.values()],
                "joint": list(self.joint) if self.joint is not None else None,
                "comparator_first_odd": self.comparator_odd,
                "unvisited_source_by_log": [view.placements - counts["rows"] for view, counts
                                            in zip(self.sources, self.source_counts, strict=True)],
                "unvisited_terminal_logs": [i for i, counts in enumerate(self.source_counts)
                                            if counts["rows"] == 0],
                "unvisited_eligible_pivots_of_last_source": len(self.pivots) - self.pivot_index,
                "unvisited_comparator": self.target.placements - self.comparator_counts["rows"],
                "next_row": self.cursor()}


IPC_CONTROL_SIGNALS = ("ready-control.json", "go-control.json")
MAX_IPC_ROW_BYTES = 1024


def validate_ipc_record(item):
    require(type(item) is dict and set(item) == {"kind", "outcomes"} and
            item["kind"] == "sharing_regression" and type(item["outcomes"]) is list and
            len(item["outcomes"]) == len(IPC_CONTROL_SIGNALS), "D359_WRONG_IPC_TRACE_KIND")
    fields = {"signal", "old_read", "persistent", "valid_after_release", "mismatch_rejected"}
    for outcome, signal_name in zip(item["outcomes"], IPC_CONTROL_SIGNALS, strict=True):
        require(type(outcome) is dict and set(outcome) == fields and outcome["signal"] == signal_name and
                outcome["persistent"] == "BOUNDED_FAILURE" and outcome["valid_after_release"] is True and
                outcome["mismatch_rejected"] is True, "D359_WRONG_IPC_CONTROL_OUTCOME")
        old = outcome["old_read"]
        require(type(old) is dict and set(old) == {"exception", "errno", "winerror"} and
                old["exception"] == "PermissionError" and type(old["errno"]) is int and
                old["errno"] == EACCES and
                (old["winerror"] is None or type(old["winerror"]) is int and old["winerror"] in (32, 33)),
                "D359_WRONG_IPC_DENIAL")


def validate_trace(cfg, path, result, *, fixed_case=None, checkpoint=None, bind_trace=False):
    audit_events = lines = trace_bytes = 0
    digest = sha256()
    limits = cfg["limits"]

    def charge(number):
        nonlocal audit_events
        require(result["counts"]["events"] + audit_events + number <= limits["events"],
                "D359_RETAINED_TRACE_EVENT_LIMIT")
        audit_events += number

    is_core_trace = cfg["mode"] == "science" or fixed_case is not None
    is_ipc_trace = not is_core_trace and cfg["mode"] == "fixture" and cfg["operand"] == "ipc"
    if is_core_trace:
        if fixed_case is None:
            case = next(row for row in guard.registry() if row["id"] == cfg["operand"])
        else:
            require(cfg["mode"] == "fixture" and cfg["operand"] == "controller-parser-fixed-promotion",
                    "D359_PARSER_CONTROL_WRONG_SCOPE")
            case = fixed_case
        charge(131072)
        replay = TraceReplay(case)
    with path.open("rb") as stream:
        line_cap = MAX_CORE_ROW_BYTES if is_core_trace else MAX_IPC_ROW_BYTES if is_ipc_trace else None
        records = iter(lambda: stream.readline(line_cap + 1), b"") if line_cap is not None else stream
        for raw in records:
            if checkpoint is not None and lines % TERMINAL_CHECK_STRIDE == 0:
                charge(1024)
                checkpoint()
            lines += 1
            charge(48 * len(raw) + (20000 if is_core_trace or is_ipc_trace else 256))
            if is_core_trace:
                require(len(raw) <= MAX_CORE_ROW_BYTES, "D359_CORE_ROW_BYTE_LIMIT")
            if is_ipc_trace:
                require(len(raw) <= MAX_IPC_ROW_BYTES, "D359_IPC_ROW_BYTE_LIMIT")
                require(lines == 1, "D359_WRONG_IPC_TRACE_LENGTH")
            digest.update(raw)
            trace_bytes += len(raw)
            item = json.loads(raw)
            require(record(item) == raw, "D359_MALFORMED_TRACE_LINE")
            if is_core_trace:
                replay.consume(item)
            elif is_ipc_trace:
                validate_ipc_record(item)
            else:
                require(type(item) is dict and item.get("kind") == "fixed-promotion",
                        "D359_CORE_RECORD_ON_FIXTURE")
    if is_ipc_trace and result["status"] == "PASS":
        require(lines == 1, "D359_WRONG_IPC_TRACE_LENGTH")
    if checkpoint is not None:
        charge(1024)
        checkpoint()
    if bind_trace:
        require(result["trace_sha256"] == digest.hexdigest() and result["trace_bytes"] == trace_bytes,
                "D359_TERMINAL_TRACE_IDENTITY")
    peak, summary = None, None
    if is_core_trace:
        charge(262144)
        peak = result["peak_dp_keys"]
        require(type(peak) is int and 0 <= peak <= 4096, "D359_INVALID_COMPLETED_DP_PEAK")
        replay.verify_boundary(result)
        replay.check_records(result)
        require(result["counts"]["attempts"] >= lines, "D359_UNCHARGED_TRACE_PREFIX")
        summary = replay.summary()
    return {"lines": lines, "summary": summary, "peak_dp_keys_completed_returns": peak,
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
    require((where / "result.json").stat().st_size <= MAX_RESULT_BYTES, "D359_RESULT_BYTE_LIMIT")
    result = read(where / "result.json")
    trace = where / "trace.jsonl"
    require(result["id"] == cfg["id"] and result["config_sha256"] == receipt["config_sha256"] and
            receipt["result_sha256"] == sha(where / "result.json") and
            type(result["trace_bytes"]) is int and result["trace_bytes"] == trace.stat().st_size and
            read(where / "ready.json") == read(where / "go.json") == receipt["ready_identity"],
            "TERMINAL_CUSTODY_MISMATCH")
    require(set(result["counts"]) == COUNTERS and
            all(type(n) is int and 0 <= n <= cfg["limits"][k] for k, n in result["counts"].items()),
            "INVALID_TERMINAL_COUNTERS")
    allowed = {"PASS", "INCOMPLETE"} if cfg["mode"] == "fixture" else {"PROVISIONAL", "INCOMPLETE"}
    require(result["status"] in allowed, "TERMINAL_MODE_DRIFT")
    stop_request = (where / "stop.request").is_file()
    if receipt["termination"] is not None or stop_request:
        require(result["status"] == "INCOMPLETE", "STICKY_NATIVE_STOP")
    if cfg["mode"] == "science" and result.get("native_stop") is True:
        require(stop_request, "D359_UNOBSERVED_NATIVE_STOP")
    if cfg["mode"] == "fixture" and cfg["operand"] == "ipc" and result["status"] == "PASS":
        identity = record(receipt["ready_identity"])
        for signal_name in IPC_CONTROL_SIGNALS:
            with (where / signal_name).open("rb") as stream:
                require(stream.read(len(identity) + 1) == identity, "D359_IPC_SIGNAL_CUSTODY_MISMATCH")
    if checkpoint is not None:
        checkpoint()
    return result, validate_trace(cfg, trace, result, checkpoint=checkpoint, bind_trace=True)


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
    require(cpu + CUSTODY_CPU <= limits["cpu"], "D359_TERMINAL_CPU_LIMIT")
    require(wall + CUSTODY_WALL <= limits["wall"], "D359_TERMINAL_WALL_LIMIT")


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
        if fixture is None:
            require(self.mode == "discovery" and len(self.booked) < len(guard.CASE_IDS)
                    and cfg["operand"] == guard.CASE_IDS[len(self.booked)], "D359_R3_RELEASE_ORDER")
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
        if fixture is None:
            report["allocation"] = guard.ALLOCATION_SCHEDULE[cfg["operand"]]
            report["release"] = cfg["release"]
        process = None
        with ExitStack() as stack:
            job = stack.enter_context(w.Owned(w.CreateJob(None, None))).handle
            try:
                native.configure(job, settings)
                log = stack.enter_context((where / "worker.log").open("xb", buffering=0))
                args = ["-I", "-S", "-B", str(guard.HERE / "worker359.py"), str(plan), digest, str(where)]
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
                    "D359_TERMINAL_NATIVE_IO_LIMIT")
            aggregate = self.campaign_stop(pair, len(self.booked), False)
            require(aggregate is None, "D359_TERMINAL_AGGREGATE_LIMIT " + str(aggregate))

        if result_path.is_file() and result_path.stat().st_size <= MAX_RESULT_BYTES:
            report["result_sha256"] = sha(result_path)
        elif result_path.is_file():
            report["terminal_rejection"] = "D359_RESULT_BYTE_LIMIT"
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


def fixed_inventory(names, edges):
    """Bind literal tiny operands for the retained-only controller parser."""

    graph = {"vertices": names, "edges": edges}
    reverse_map = {name: "rev:" + name for name in names}
    reversal = {"vertices": [reverse_map[name] for name in names],
                "edges": [[reverse_map[u], reverse_map[v]] for u, v in edges]}
    adjacency = {name: [] for name in names}
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    core = sorted(u for u in names if len(adjacency[u]) > 1)
    host_pools = {u: sorted(v for v in adjacency[u] if v not in core) for u in core}
    hosts = [u for u in core if host_pools[u]]
    pools = [host_pools[u] for u in hosts]
    checker = verifier()
    return {"original": graph, "reversal": reversal, "reversal_map": reverse_map,
            "original_sha256": checker.verify_graph(graph)["graph_digest"],
            "reversal_sha256": checker.verify_graph(reversal)["graph_digest"],
            "core": core, "core_edges": [edge for edge in edges if set(edge) <= set(core)],
            "hosts": hosts, "pools": pools, "quotas": list(map(len, pools)),
            "order": len(names), "placements": perm(len(names), len(core))}


def fixed_parser_checks():
    scope = "controller-parser-fixed-promotion"
    folder = guard.SCRATCH / scope
    folder.mkdir(exist_ok=False)
    cfg = {"mode": "fixture", "operand": scope, "limits": {"events": 4_000_000}}
    names = ["a", "b", "c", "d"]
    p4 = fixed_inventory(names, [["a", "b"], ["b", "c"], ["c", "d"]])
    p4["reductions"] = [
        {"v": "b", "u": "c", "moved": ["a"], "removed": [["b", "a"]],
         "added": [["c", "a"]],
         "source": fixed_inventory(names, [["a", "c"], ["b", "c"], ["c", "d"]])},
        {"v": "c", "u": "b", "moved": ["d"], "removed": [["c", "d"]],
         "added": [["b", "d"]],
         "source": fixed_inventory(names, [["a", "b"], ["b", "c"], ["b", "d"]])},
    ]
    # At donor c=0 the flat star has a unique pool. Early b=1 fails.
    # The next pivot b=2 is uniquely local via midpoint a=1.
    labels = {"a": 1, "b": 2, "c": 0, "d": 3}
    first_source = {"log": 0, "ordinal": 1, "core": [0], "integer_count": 1, "labels": labels}
    first_class = {"log": 0, "ordinal": 1, "b": 1, "core": [1, 0],
                   "local": 0, "nonlocal": 0, "local_count": 0, "nonlocal_count": 0,
                   "local_labels": None, "nonlocal_labels": None}
    success_class = first_class | {"b": 2, "core": [2, 0], "local": 1, "local_count": 1,
                                   "local_labels": labels}
    joint = {"log": 0, "ordinal": 1, "b": 2, "core": [2, 0], "target_labels": labels}
    source_row, even_row, joint_row = (["s", 0, 1, "O"], ["p", 1, 0, 0], ["p", 2, 1, 0])
    prefix = {"status": "INCOMPLETE", "outcome": "INCOMPLETE", "cursor": ["p", 0, 1, 2],
              "counts": {"attempts": 2, "events": 0}, "peak_dp_keys": 1,
              "first_sources": [first_source], "first_classes": [first_class],
              "joint": None, "comparator": None}
    complete = prefix | {"status": "PROVISIONAL", "outcome": "JOINT_POSITIVE", "cursor": None,
                         "counts": {"attempts": 3, "events": 0}, "joint": joint,
                         "first_classes": [first_class, success_class]}
    late_stop = complete | {"status": "INCOMPLETE", "outcome": "INCOMPLETE", "native_stop": True}
    records = {}

    def write(name, raw):
        path = folder / (name + ".ndjson")
        with path.open("xb") as stream:
            require(stream.write(raw) == len(raw), "D359_PARSER_CONTROL_SHORT_WRITE")
        require(path.read_bytes() == raw, "D359_PARSER_CONTROL_CHANGED_BYTES")
        records[name] = {"bytes": len(raw), "sha256": sha(path)}
        return path

    def inspect(path, result, case=p4, *, checkpoint=None, bind_trace=False):
        return validate_trace(cfg, path, result, fixed_case=case, checkpoint=checkpoint,
                              bind_trace=bind_trace)

    raw_prefix = record(source_row) + record(even_row)
    raw_complete = raw_prefix + record(joint_row)
    prefix_path = write("prefix", raw_prefix)
    joint_path = write("early-joint", raw_complete)
    verified_prefix = inspect(prefix_path, prefix)
    verified_joint = inspect(joint_path, complete |
                             {"trace_bytes": len(raw_complete), "trace_sha256": sha(joint_path)},
                             bind_trace=True)
    verified_stopped = inspect(joint_path, late_stop)
    require(verified_prefix["summary"]["next_row"] == ["p", 0, 1, 2] and
            verified_joint["summary"]["joint"] == [0, 1, 2] and
            verified_joint["summary"] == verified_stopped["summary"],
            "D359_PARSER_CONTROL_TERMINAL_NOT_VERIFIED")

    # Tiny P3 has no terminal-core reduction. Its complete empty promotion menu
    # legitimately hands over to a separately bound first comparator positive.
    p3 = fixed_inventory(["a", "b", "c"], [["a", "b"], ["b", "c"]])
    p3["reductions"] = []
    comparator = {"ordinal": 1, "core": [0], "integer_count": 1, "labels": {"a": 1, "b": 0, "c": 2}}
    comparator_path = write("empty-primary-then-comparator", record(["c", 1, "O"]))
    validated_comparator = inspect(comparator_path, complete |
                                   {"outcome": "COMPARATOR_ODD", "first_sources": [],
                                    "first_classes": [], "joint": None, "comparator": comparator}, p3)
    require(validated_comparator["summary"]["comparator_first_odd"] == 1,
            "D359_PARSER_CONTROL_COMPARATOR_NOT_VERIFIED")

    failed_checks = []
    def refuse(name, call, reason):
        rejected(call, reason)
        failed_checks.append(name)

    # Exact committed-signal record from the preserved r1 rejection.
    ipc = {"kind": "sharing_regression", "outcomes": [
        {"signal": signal_name, "old_read": {"exception": "PermissionError", "errno": 13, "winerror": None},
         "persistent": "BOUNDED_FAILURE", "valid_after_release": True, "mismatch_rejected": True}
        for signal_name in ("ready-control.json", "go-control.json")
    ]}
    raw_ipc = record(ipc)
    ipc_path = write("committed-ipc-reproducer", raw_ipc)
    ipc_cfg = cfg | {"operand": "ipc"}

    def inspect_ipc(path, operand="ipc"):
        return validate_trace(ipc_cfg | {"operand": operand}, path,
                              {"status": "PASS", "counts": {"attempts": 0, "events": 43430},
                               "trace_bytes": path.stat().st_size, "trace_sha256": sha(path)},
                              bind_trace=True)

    require(records["committed-ipc-reproducer"] ==
            {"bytes": 410, "sha256": "44bed78a4414ee90aaa1f015a7b9a36c84136557d5f39fa3951112b3dc2b461c"},
            "D359_IPC_REPRODUCER_IDENTITY")
    verified_ipc = inspect_ipc(ipc_path)
    require(verified_ipc["lines"] == 1, "D359_IPC_REPRODUCER_NOT_VERIFIED")
    refuse("ipc_displaced_operand", lambda: inspect_ipc(ipc_path, "p4-local"),
           "D359_CORE_RECORD_ON_FIXTURE")
    wrong_outcome = ipc | {"outcomes": [ipc["outcomes"][0] | {"mismatch_rejected": 1}, ipc["outcomes"][1]]}
    for name, raw, reason in (
        ("ipc_wrong_kind", record({"kind": "fixed-promotion"}), "D359_WRONG_IPC_TRACE_KIND"),
        ("ipc_missing_record", b"", "D359_WRONG_IPC_TRACE_LENGTH"),
        ("ipc_extra_record", raw_ipc * 2, "D359_WRONG_IPC_TRACE_LENGTH"),
        ("ipc_wrong_outcome", record(wrong_outcome), "D359_WRONG_IPC_CONTROL_OUTCOME"),
    ):
        invalid_path = write(name, raw)
        refuse(name, lambda: inspect_ipc(invalid_path), reason)

    refuse("premature_exhaustion",
           lambda: inspect(prefix_path, prefix | {"status": "PROVISIONAL", "cursor": None,
                                                  "outcome": "COMPARATOR_NO_ODD"}),
           "D359_PREMATURE_PROVISIONAL")
    refuse("wrong_provisional_outcome", lambda: inspect(joint_path, complete | {"outcome": "COMPARATOR_ODD"}),
           "D359_WRONG_PROVISIONAL_OUTCOME")
    refuse("late_stop_flag_required", lambda: inspect(joint_path, late_stop | {"native_stop": False}),
           "D359_WRONG_INCOMPLETE_OUTCOME")
    refuse("exact_pending_pivot_cursor",
           lambda: inspect(prefix_path, prefix | {"cursor": ["p", 0, 1, 3]}),
           "D359_WRONG_INCOMPLETE_CURSOR")
    refuse("late_stop_cursor_is_terminal",
           lambda: inspect(joint_path, late_stop | {"cursor": ["p", 0, 1, 3]}),
           "D359_WRONG_INCOMPLETE_CURSOR")
    refuse("source_identity_required",
           lambda: inspect(joint_path, complete | {"first_sources": []}),
           "D359_OMITTED_OR_EXTRA_FIRST_RECORD")
    refuse("class_identity_required",
           lambda: inspect(joint_path, complete | {"first_classes": [success_class]}),
           "D359_OMITTED_OR_EXTRA_FIRST_RECORD")
    refuse("strict_peak_type", lambda: inspect(joint_path, complete | {"peak_dp_keys": True}),
           "D359_INVALID_COMPLETED_DP_PEAK")
    refuse("peak_cap", lambda: inspect(joint_path, complete | {"peak_dp_keys": 4097}),
           "D359_INVALID_COMPLETED_DP_PEAK")
    refuse("expired_terminal_checkpoint",
           lambda: inspect(joint_path, complete,
                           checkpoint=lambda: require_terminal_time(0, 90, {"cpu": 60, "wall": 90})),
           "D359_TERMINAL_WALL_LIMIT")
    refuse("wrong_trace_digest",
           lambda: inspect(joint_path, complete | {"trace_bytes": len(raw_complete), "trace_sha256": "0"*64},
                           bind_trace=True), "D359_TERMINAL_TRACE_IDENTITY")
    for name, raw, reason in (
        ("wrong_source_ordinal", record(["s", 0, 2, "O"]), "D359_SOURCE_ORDER_OR_NUMBER"),
        ("missing_pivot", record(source_row) + record(joint_row), "D359_PIVOT_ORDER_OR_PARITY"),
        ("premature_comparator", raw_prefix + record(["c", 1, "O"]), "D359_WRONG_TRACE_PHASE"),
        ("post_joint_continuation", raw_complete + record(["p", 3, 0, 0]), "D359_POST_TERMINAL_CONTINUATION"),
    ):
        invalid_path = write(name, raw)
        refuse(name, lambda: inspect(invalid_path, complete), reason)
    base = ["s", 0, 1, ""]
    for size, reason in ((256, "D359_WRONG_CORE_STATUS"), (257, "D359_CORE_ROW_BYTE_LIMIT")):
        raw = record([*base[:-1], "X" * (size - len(record(base)))])
        require(len(raw) == size, "D359_PARSER_CONTROL_BOUNDARY_BYTES")
        name = str(size) + "-byte"
        boundary_path = write(name, raw)
        refuse(name, lambda: inspect(boundary_path, complete), reason)
    receipt = {"scope": scope, "status": "PASS", "records": records, "valid_prefix": verified_prefix,
               "valid_early_joint": verified_joint, "valid_stopped_joint": verified_stopped,
               "valid_empty_primary_comparator": validated_comparator, "valid_ipc": verified_ipc,
               "controls": failed_checks}
    save(folder / "receipt.json", receipt)
    return receipt


def _fixture_checks(controller, results):
    before = set(guard.SCRATCH.iterdir())
    original_read = guard.read

    def stale(path):
        body = original_read(path)
        if path.name == "SOURCE_FREEZE.json":
            body["sources"]["worker359.py"] = "0" * 64
        return body

    initial = config("fixture", "single")
    try:
        guard.read = stale
        rejected(lambda: controller.run(initial), "STALE_SOURCES")
    finally:
        guard.read = original_read
    require(set(guard.SCRATCH.iterdir()) == before, "PREWRITE_STALE_CREATED_PATHS")
    specs = guard.fixture_specs()
    needed = {"single", "edge", "p4-local", "p4-zero", "double-even", "double-odd", "non-fe",
              "nonlocal", "cancellation", "invalid-pivot", "empty-minor", "parallel", "malformed",
              "duplicate", "scope", "identity", "ipc", "node-cap", "interrupt", "wall", "memory",
              "accounting", "prefix-order"}
    require(needed <= specs.keys(), "MISSING_REQUIRED_FIXED_FIXTURE")
    synthetic = io_regression()
    parser_control = fixed_parser_checks()
    forced_gap = None
    for name, spec in specs.items():
        result = controller.run(config("fixture", name))
        report = controller.jobs[-1]
        results[name] = result
        require(result["status"] == spec["expected"] == FIXTURE_OUTCOMES.get(name, "PASS"),
                "FIXTURE_FAIL " + name + " " + str(result))
        require(report["termination"] == NATIVE_FIXTURE_STOPS.get(name), "WRONG_FIXTURE_NATIVE_STOP")
        print("fixture", name, result["status"], flush=True)
        if name == "single":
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
    fixture_dir = guard.SCRATCH / "qual-single"
    prior = read(fixture_dir / "receipt.json")
    rejected(lambda: validate_terminal(initial, fixture_dir, prior | {"termination": "wall"}),
             "STICKY_NATIVE_STOP")
    rejected(lambda: validate_terminal(initial, fixture_dir, prior | {"config_sha256": "0" * 64}),
             "TERMINAL_CUSTODY")
    rejected(lambda: validate_terminal(initial, fixture_dir,
                                      {k: v for k, v in prior.items() if k != "returned"}),
             "MALFORMED_NATIVE_RECEIPT")
    require(forced_gap is not None, "MISSING_NATIVE_BETWEEN_JOB_CONTROL")
    first_i = next(i for i, job in enumerate(controller.jobs) if job["id"] == "qual-single")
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
            "fixed_parser_control": parser_control, "recovery_allocation_control": allocation_regression()}


def tests(controller):
    results = {}
    controls = ["stale_prewrite", "sticky_stop", "wrong_identity", "malformed_receipt",
                "fresh_id", "aggregate_native_io", "fixed_parser_prefix_and_byte_boundary",
                "recovery_allocation_prefix"]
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


def allocation_account(booked, prior):
    expected = ["science-" + case for case in guard.CASE_IDS]
    require(booked == expected[:len(booked)] and prior["full_individual_charge"] == guard.science_limits(),
            "D359_R3_ALLOCATION_PREFIX")
    schedule = {job: guard.ALLOCATION_SCHEDULE[case]
                for job, case in zip(expected, guard.CASE_IDS, strict=True)}
    current = {job: schedule[job] for job in booked}
    initial = 1 + sum(slot.startswith("initial-") for slot in current.values())
    reruns = int("rerun-01" in current.values())
    individual_keys = {"read_bytes": "read", "write_bytes": "write", "raw_bytes": "raw",
                       "cpu_seconds": "cpu", "wall_seconds": "wall", "attempts": "attempts",
                       "events": "events"}
    prior_charge = {field: prior["full_individual_charge"][key] for field, key in individual_keys.items()}
    current_reserved = {field: amount*len(booked) for field, amount in prior_charge.items()}
    total = {field: amount+current_reserved[field] for field, amount in prior_charge.items()}
    require(initial <= 6 and reruns <= 1 and initial+reruns == 1+len(booked)
            and all(current_reserved[field] <= CAMPAIGN[field] and total[field] <= COMBINED[field]
                    for field in prior_charge), "D359_COMBINED_ALLOCATION_CEILING")
    return {"prior_invalidated": {"release": prior["release_sha256"], "job": prior["job"],
                                  "allocation": prior["prior_allocation"], "charged": prior_charge},
            "current_bookings": current, "current_reserved_maxima": current_reserved,
            "packet_initial_slots_booked": initial, "packet_rerun_slots_booked": reruns,
            "packet_charged_plus_reserved_maxima": total, "packet_combined_limits": COMBINED}


def allocation_regression():
    prior = {"release_sha256": "f"*64, "job": "control-invalidated",
             "prior_allocation": "initial-01", "full_individual_charge": guard.science_limits()}
    planned = [f"science-case-{i:02d}" for i in range(1, 7)]
    before, replacement, complete = (allocation_account(planned[:n], prior) for n in (0, 1, 6))
    charge = before["prior_invalidated"]["charged"]
    require(before["packet_initial_slots_booked"] == replacement["packet_initial_slots_booked"] == 1
            and before["packet_rerun_slots_booked"] == 0 and replacement["packet_rerun_slots_booked"] == 1
            and replacement["current_bookings"] == {"science-case-01": "rerun-01"}
            and complete["packet_initial_slots_booked"] == 6 and complete["packet_rerun_slots_booked"] == 1
            and complete["current_bookings"]["science-case-06"] == "initial-06"
            and all(complete["packet_charged_plus_reserved_maxima"][field] == 7*amount
                    for field, amount in charge.items()), "D359_R3_ACCOUNTING_CONTROL")
    rejected(lambda: allocation_account(planned[1:], prior), "D359_R3_ALLOCATION_PREFIX")
    rejected(lambda: allocation_account(planned + planned[:1], prior), "D359_R3_ALLOCATION_PREFIX")
    rejected(lambda: allocation_account([], prior | {"full_individual_charge": {}}),
             "D359_R3_ALLOCATION_PREFIX")
    return {"status": "PASS", "booked_counts_checked": [0, 1, 6],
            "adverses": ["skipped_replacement", "duplicate_booking", "missing_prior_charge"]}


def discovery(controller):
    guard.runtime_gate()
    digest = sha(guard.HERE / "RELEASE.json")
    release = guard.check_release(digest)
    prior = release["recovery"]
    rows = guard.registry()
    ids = [row["id"] for row in rows]
    source_counts = tuple(sum(log["source"]["placements"] for log in row["reductions"]) for row in rows)
    pivot_counts = tuple(source * (row["order"] - len(row["core"]) + 1)
                         for source, row in zip(source_counts, rows, strict=True))
    require(tuple(ids) == guard.CASE_IDS and source_counts == MAXIMUM_SOURCE_COUNTS and
            pivot_counts == MAXIMUM_CANDIDATE_PIVOTS, "WRONG_SCIENCE_ROSTER")
    save(guard.SCRATCH / "DISCOVERY_START.json",
         {"release": digest, "registry": sha(guard.HERE / "REGISTRATION.json"), "originals": ids,
          "opening_outer_native": controller.first_native_sample, "r3_limits": CAMPAIGN,
          "recovery": prior, "allocation_schedule": release["allocation_schedule"],
          "opening_allocation_account": allocation_account([], prior),
          "max_core_row_bytes": MAX_CORE_ROW_BYTES,
          "maximum_source_rows": list(source_counts), "maximum_pivot_rows": list(pivot_counts),
          "custody_reserve_per_started_case_bytes_each_direction": CUSTODY_BYTES})
    results = []
    gate = None
    try:
        for operand in ids:
            require(len(controller.booked) < len(guard.CASE_IDS), "D359_R3_JOB_CEILING")
            cfg = config("science", operand, digest)
            result = controller.run(cfg)
            disposition = {"original": operand, "job": cfg["id"],
                           "allocation": guard.ALLOCATION_SCHEDULE[operand], "result": result}
            results.append(disposition)
            save(guard.SCRATCH / (cfg["id"] + "-DISPOSITION.json"), disposition)
            print(operand, result.get("outcome", result["status"]), flush=True)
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
        allocations = allocation_account(controller.booked, prior)
        save(guard.SCRATCH / "DISCOVERY_RESULT.json",
             {"release": digest, "jobs": controller.jobs, "rows": results, "stop_gate": gate,
              "unvisited": [x for x in ids if "science-"+x not in controller.booked],
              "uncertain_booked": [x for x in controller.booked if x not in {y["job"] for y in results}],
              "outer": final, "outer_aggregate_io": account,
              "outer_cap_failure": failed, "booked": controller.booked,
              "allocation_account": allocations,
              "qualifying_reruns": allocations["packet_rerun_slots_booked"]})


def main(mode):
    require(mode in {"fixtures", "discovery"}, "UNREGISTERED_D359_ENTRY")
    guard.runtime_gate()
    native = bindings()
    with ExitStack() as stack:
        outer = outer_limits(native, stack)
        controller = Controller(native, outer, mode)
        if mode == "fixtures":
            tests(controller)
        else:
            discovery(controller)
