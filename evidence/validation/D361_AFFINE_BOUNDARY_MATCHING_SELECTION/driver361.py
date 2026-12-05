"""Attributed serial controller for the exact D361 fixture and science scopes."""

from contextlib import ExitStack
from errno import EACCES
from hashlib import sha256
import json
from math import factorial, perm
import os
import shutil
import sys
import time

import guard361 as guard
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot


GIB = 1 << 30
MIB = 1 << 20
CAMPAIGN = {"read_bytes": 32*GIB, "write_bytes": 8*GIB, "raw_bytes": GIB,
            "cpu_seconds": 28800, "wall_seconds": 43200, "attempts": 32_000_000_000,
            "events": 32_000_000_000_000}
MAX_CORE_ROW_BYTES = 128
MAX_RESULT_BYTES = MIB
MAX_PHASE_SIGNAL_BYTES = 4096
CASE_DIMENSIONS = ((15, 4, 11), (11, 5, 6), (12, 6, 6), (11, 6, 5))
NORMALIZED_COUNTS = (8736, 25200, 332640, 181440)
DP_BOUNDS = (131072, 1536, 2304, 768)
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


def normalized_count(size, width):
    return width * perm(size - 1, width - 1)


def unrank_normalized(size, width, ordinal):
    """Decode the lexicographic injections containing zero by counting completions."""
    require(type(ordinal) is int and 1 <= ordinal <= normalized_count(size, width),
            "D361_NORMALIZED_ORDINAL_RANGE")
    ranks = list(range(size))
    labels = []
    used_zero = False
    index = ordinal - 1
    for position in range(width):
        remaining = width - position - 1
        unrestricted = perm(size - position - 1, remaining)
        requiring_zero = remaining * perm(size - position - 2, remaining - 1) if remaining else 0
        for choice, rank in enumerate(ranks):
            block = unrestricted if used_zero or rank == 0 else requiring_zero
            if index < block:
                labels.append(ranks.pop(choice))
                used_zero |= rank == 0
                break
            index -= block
        else:
            raise ValueError("D361_NORMALIZED_UNRANK_EXHAUSTED")
    require(index == 0 and used_zero, "D361_NORMALIZED_UNRANK_RESIDUE")
    return labels


class CoreView:
    """Verify named graph identities and decode the two independent ordinal alphabets."""

    def __init__(self, inventory, checker):
        self.inventory = inventory
        self.checker = checker
        self.original = inventory["original"]
        self.reversal = inventory["reversal"]
        self.names = sorted(self.original["vertices"])
        self.size = len(self.names)
        require(3 <= self.size <= 15 and len(set(self.names)) == self.size,
                "D361_ORIGINAL_NAMES")
        adjacency = {name: set() for name in self.names}
        for u, v in self.original["edges"]:
            require(u in adjacency and v in adjacency and u != v and v not in adjacency[u],
                    "D361_ORIGINAL_INCIDENCE")
            adjacency[u].add(v)
            adjacency[v].add(u)
        self.edges = {tuple(sorted(edge)) for edge in self.original["edges"]}
        self.core = [name for name in self.names if len(adjacency[name]) > 1]
        core_names = set(self.core)
        self.core_edges = sorted(edge for edge in self.edges if set(edge) <= core_names)
        self.pendant_pools = {u: sorted(adjacency[u] - core_names) for u in self.core}
        hosts = [u for u in self.core if self.pendant_pools[u]]
        pools = [self.pendant_pools[u] for u in hosts]
        quotas = list(map(len, pools))
        self.width = len(self.core)
        self.placements = normalized_count(self.size, self.width)
        self.dp_keys = 1 << sum(quotas)
        for quota in quotas:
            self.dp_keys *= quota + 1
        require(0 < self.width <= 6 and 0 < sum(quotas) <= 11 and
                inventory["order"] == self.size and inventory["core"] == self.core and
                inventory["hosts"] == hosts and inventory["pools"] == pools and
                inventory["quotas"] == quotas and inventory["placements"] == self.placements and
                inventory["dp_keys"] == self.dp_keys and
                sorted(tuple(sorted(e)) for e in inventory["core_edges"]) == self.core_edges,
                "D361_FROZEN_CORE_MISMATCH")
        self.pool_bound = factorial(sum(quotas))
        for quota in quotas:
            self.pool_bound //= factorial(quota)
        self.reverse_map = inventory["reversal_map"]
        require(type(self.reverse_map) is dict and set(self.reverse_map) == set(self.names) and
                len(set(self.reverse_map.values())) == self.size and
                set(self.reverse_map.values()) == set(self.reversal["vertices"]) and
                {tuple(sorted((self.reverse_map[u], self.reverse_map[v]))) for u, v in self.edges} ==
                {tuple(sorted(edge)) for edge in self.reversal["edges"]},
                "D361_FROZEN_REVERSAL_MISMATCH")
        for name, graph in (("original", self.original), ("reversal", self.reversal)):
            result = checker.verify_graph(graph)
            require(result["valid"] and result["graph_digest"] == inventory[name + "_sha256"],
                    "D361_FROZEN_GRAPH_DIGEST")

    def core_weights(self, core):
        ranks = dict(zip(self.core, core, strict=True))
        return {abs(ranks[u] - ranks[v]) for u, v in self.core_edges}

    def prune_reason(self, core):
        if len(self.core_weights(core)) != self.width - 1:
            return "R"
        zero = self.core[core.index(0)]
        h_max = max(core)
        if self.size - 1 - h_max > len(self.pendant_pools[zero]):
            return "E"
        highest = self.core[core.index(h_max)]
        if tuple(sorted((zero, highest))) not in self.edges:
            return "D"
        return None

    def order_labels(self, core, *, reverse):
        labels = dict(zip(self.core, core, strict=True))
        unused = iter(sorted(set(range(self.size)) - set(core)))
        for host in sorted(self.core, key=labels.__getitem__, reverse=reverse):
            labels.update((leaf, next(unused)) for leaf in self.pendant_pools[host])
        return labels

    def valid_order(self, labels):
        return {abs(labels[u] - labels[v]) for u, v in self.edges} == set(range(1, self.size))

    def check_named_pools(self, labels, expected):
        require(all({labels[v] for v in leaves} == {expected[v] for v in leaves}
                    for leaves in self.pendant_pools.values()), "D361_WRONG_EXTREMAL_POOLS")

    def check_certificate(self, labels, core):
        require(type(labels) is dict and set(labels) == set(self.names) and
                all(type(label) is int for label in labels.values()) and
                [labels[u] for u in self.core] == core,
                "D361_WRONG_NAMED_CERTIFICATE_CORE")
        reversed_labels = {self.reverse_map[u]: label for u, label in labels.items()}
        require(self.checker.verify_certificate(self.original, labels,
                                                self.inventory["original_sha256"])["valid"] and
                self.checker.verify_certificate(self.reversal, reversed_labels,
                                                self.inventory["reversal_sha256"])["valid"],
                "D361_ACTUAL_OR_REVERSAL_CHECKER_REJECTED")


class TraceReplay:
    def __init__(self, case, *, phase_approved=False):
        self.core = CoreView(case, verifier())
        self.phase_approved = phase_approved
        self.a_rows = self.b_rows = 0
        self.a_reasons = dict.fromkeys(("R", "E", "D", "X", "M", "T", "B"), 0)
        self.b_reasons = dict.fromkeys(("R", "E", "D", "X", "O"), 0)
        self.first_g3 = self.first_odd = self.g3_orientation = None

    def cursor(self):
        if self.first_g3 is not None:
            return None
        if self.a_rows < self.core.placements:
            return ["a", self.a_rows + 1]
        if self.first_odd is None and self.b_rows < self.core.placements:
            return ["b", self.b_rows + 1]
        return None

    def disposition(self):
        if self.cursor() is not None:
            return "INCOMPLETE"
        if self.first_g3 is not None:
            return "G3_POSITIVE"
        return "ODD_WITHOUT_G3" if self.first_odd is not None else "NO_G3_OR_ODD"

    def consume(self, item):
        boundary = self.cursor()
        require(boundary is not None, "D361_POST_TERMINAL_CONTINUATION")
        require(type(item) is list and len(item) == 3 and type(item[1]) is int and item[:2] == boundary,
                "D361_TRACE_PHASE_OR_ORDINAL")
        phase, ordinal, reason = item
        if phase == "b":
            require(self.phase_approved, "D361_PHASE_B_UNAPPROVED")
        reason_counts = self.a_reasons if phase == "a" else self.b_reasons
        require(type(reason) is str and reason in reason_counts, "D361_UNKNOWN_TRACE_REASON")
        core = unrank_normalized(self.core.size, self.core.width, ordinal)
        inferred = self.core.prune_reason(core)
        require((reason if reason in ("R", "E", "D") else None) == inferred, "D361_WRONG_PRUNE_REASON")
        reason_counts[reason] += 1
        if phase == "a":
            self.a_rows += 1
            if reason in ("M", "T", "B"):
                self.first_g3, self.g3_orientation = ordinal, reason
        else:
            self.b_rows += 1
            if reason == "O":
                self.first_odd = ordinal

    def verify_boundary(self, result):
        cursor = result["cursor"]
        expected = self.cursor()
        require(cursor is None or type(cursor) is list and len(cursor) == 2 and type(cursor[1]) is int,
                "D361_MALFORMED_CURSOR")
        require(cursor == expected, "D361_WRONG_TERMINAL_CURSOR")
        stop = result.get("native_stop", False)
        require(type(stop) is bool, "D361_MALFORMED_NATIVE_STOP")
        if result["status"] == "PROVISIONAL":
            require(expected is None and not stop and result["outcome"] == self.disposition(),
                    "D361_WRONG_PROVISIONAL_OUTCOME")
        else:
            require(result["status"] == "INCOMPLETE" and result["outcome"] == "INCOMPLETE"
                    and (expected is not None or stop), "D361_WRONG_INCOMPLETE_OUTCOME")

    def check_records(self, result):
        for field, ordinal in (("first_g3", self.first_g3), ("first_odd", self.first_odd)):
            retained = result[field]
            if ordinal is None:
                require(retained is None, "D361_EXTRA_FIRST_RECORD")
                continue
            require(type(retained) is dict and set(retained) == {"ordinal", "core", "integer_count", "labels"}
                    and type(retained["ordinal"]) is int and retained["ordinal"] == ordinal,
                    "D361_WRONG_FIRST_RECORD")
            core = unrank_normalized(self.core.size, self.core.width, ordinal)
            require(type(retained["core"]) is list and all(type(h) is int for h in retained["core"])
                    and retained["core"] == core, "D361_WRONG_FIRST_CORE")
            count = retained["integer_count"]
            require(type(count) is int and 1 <= count <= self.core.pool_bound and count % 2 == 1
                    and (field == "first_odd" or count == 1), "D361_WRONG_FIRST_INTEGER_COUNT")
            labels = retained["labels"]
            self.core.check_certificate(labels, core)
            monotone = self.core.order_labels(core, reverse=False)
            antitone = self.core.order_labels(core, reverse=True)
            valid_m, valid_t = self.core.valid_order(monotone), self.core.valid_order(antitone)
            if field == "first_g3":
                require((valid_m, valid_t) == (self.g3_orientation in ("M", "B"),
                                               self.g3_orientation in ("T", "B")),
                        "D361_WRONG_FIRST_G3_ORIENTATION")
                self.core.check_named_pools(labels, monotone if valid_m else antitone)
            else:
                require(not valid_m and not valid_t, "D361_WRONG_FIRST_PARITY_SCOPE")

    def summary(self):
        return {"phase_a": {"rows": self.a_rows, "unvisited": self.core.placements - self.a_rows,
                            "reasons": self.a_reasons, "literal_checks": self.a_reasons["X"] +
                            sum(self.a_reasons[reason] for reason in ("M", "T", "B"))},
                "phase_b": {"rows": self.b_rows, "unvisited": self.core.placements - self.b_rows,
                            "reasons": self.b_reasons, "approved": self.phase_approved,
                            "unvisited_due_to_g3": self.first_g3 is not None},
                "first_g3": self.first_g3, "first_odd": self.first_odd,
                "first_g3_orientation": self.g3_orientation, "next_row": self.cursor()}


IPC_CONTROL_SIGNALS = ("ready-control.json", "go-control.json")
MAX_IPC_ROW_BYTES = 1024


def validate_ipc_record(item):
    require(type(item) is dict and set(item) == {"kind", "outcomes"} and
            item["kind"] == "sharing_regression" and type(item["outcomes"]) is list and
            len(item["outcomes"]) == len(IPC_CONTROL_SIGNALS), "D361_WRONG_IPC_TRACE_KIND")
    fields = {"signal", "old_read", "persistent", "valid_after_release", "mismatch_rejected"}
    for outcome, signal_name in zip(item["outcomes"], IPC_CONTROL_SIGNALS, strict=True):
        require(type(outcome) is dict and set(outcome) == fields and outcome["signal"] == signal_name and
                outcome["persistent"] == "BOUNDED_FAILURE" and outcome["valid_after_release"] is True and
                outcome["mismatch_rejected"] is True, "D361_WRONG_IPC_CONTROL_OUTCOME")
        old = outcome["old_read"]
        require(type(old) is dict and set(old) == {"exception", "errno", "winerror"} and
                old["exception"] == "PermissionError" and type(old["errno"]) is int and
                old["errno"] == EACCES and
                (old["winerror"] is None or type(old["winerror"]) is int and old["winerror"] in (32, 33)),
                "D361_WRONG_IPC_DENIAL")


def phase_a_case(cfg):
    if cfg["mode"] == "science":
        return next(row for row in guard.registry() if row["id"] == cfg["operand"])
    require(cfg["mode"] == "fixture" and cfg["operand"] == "phase-gate", "D361_WRONG_PHASE_FIXTURE")
    return fixed_inventory(["a", "b", "c", "d"], [["a", "b"], ["b", "c"], ["c", "d"]])


def phase_object(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_PHASE_SIGNAL_BYTES + 1)
    require(len(raw) <= MAX_PHASE_SIGNAL_BYTES, "D361_PHASE_SIGNAL_BYTE_LIMIT")
    item = json.loads(raw)
    require(type(item) is dict and record(item) == raw, "D361_MALFORMED_PHASE_SIGNAL")
    return item, sha256(raw).hexdigest()


def expected_phase_b_go(ready, digest):
    return {"id": ready["id"], "config_sha256": ready["config_sha256"], "ready_sha256": digest}


def verify_phase_a_ready(cfg, ready, plan_digest):
    fields = {"id", "config_sha256", "rows", "trace_bytes", "trace_sha256", "counts", "literal_checks"}
    limits = cfg["limits"]
    require(set(ready) == fields and ready["id"] == cfg["id"] and ready["config_sha256"] == plan_digest
            and type(ready["rows"]) is int and type(ready["literal_checks"]) is int
            and 0 <= ready["literal_checks"] <= ready["rows"]
            and type(ready["trace_bytes"]) is int and 0 < ready["trace_bytes"] <= limits["raw"]
            and type(ready["trace_sha256"]) is str and len(ready["trace_sha256"]) == 64
            and type(ready["counts"]) is dict and set(ready["counts"]) == COUNTERS
            and all(type(value) is int and 0 <= value <= limits[name] for name, value in ready["counts"].items())
            and (cfg["mode"] == "fixture" or ready["counts"]["attempts"] >= ready["rows"]),
            "D361_WRONG_PHASE_A_READY_IDENTITY")


def review_phase_a(cfg, path, ready, case, progress, *, checkpoint=None, prior_events=0, worker_events=None):
    """Read only the committed Phase A trace while the original worker holds its stream."""
    digest = sha256()
    trace_bytes = 0
    if worker_events is None:
        worker_events = ready["counts"]["events"]

    def charge(events):
        if worker_events + prior_events + progress["events"] + events > cfg["limits"]["events"]:
            raise PhaseReviewBudget("D361_PHASE_A_REVIEW_EVENT_LIMIT")
        progress["events"] += events

    charge(131072)
    replay = TraceReplay(case)
    require(ready["rows"] == replay.core.placements and path.stat().st_size == ready["trace_bytes"],
            "D361_PHASE_A_DECLARED_BOUNDARY")
    fixture_rows = guard.fixture_specs()[cfg["operand"]]["trace_rows"] if cfg["mode"] == "fixture" else None
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.readline(MAX_CORE_ROW_BYTES + 1), b""):
            if checkpoint is not None and progress["rows"] % TERMINAL_CHECK_STRIDE == 0:
                charge(1024)
                checkpoint()
            charge(48*len(raw) + 20_000)
            require(len(raw) <= MAX_CORE_ROW_BYTES, "D361_CORE_ROW_BYTE_LIMIT")
            item = json.loads(raw)
            require(type(item) is list and len(item) == 3 and item[0] == "a" and record(item) == raw,
                    "D361_PHASE_A_LIVE_TRACE_SHAPE")
            if fixture_rows is not None:
                require(progress["rows"] < len(fixture_rows) and item == fixture_rows[progress["rows"]],
                        "D361_WRONG_FROZEN_PHASE_FIXTURE_ROW")
            replay.consume(item)
            progress["rows"] += 1
            digest.update(raw)
            trace_bytes += len(raw)
    if checkpoint is not None:
        charge(1024)
        checkpoint()
    require(replay.cursor() == ["b", 1] and progress["rows"] == ready["rows"]
            and replay.a_reasons["X"] == ready["literal_checks"], "D361_PHASE_A_NONFINDING_REQUIRED")
    require(trace_bytes == ready["trace_bytes"] and digest.hexdigest() == ready["trace_sha256"],
            "D361_PHASE_A_TRACE_IDENTITY")


def verified_phase_release(cfg, where, receipt):
    go = where / "phase-b-go.json"
    release = receipt.get("phase_b_release")
    if not go.is_file():
        require(release is None, "D361_MISSING_COMMITTED_PHASE_B_GO")
        return None
    require(type(release) is dict and set(release) == {"ready", "ready_sha256"}, "D361_UNRECORDED_PHASE_B_GO")
    ready, digest = phase_object(where / "phase-a-ready.json")
    verify_phase_a_ready(cfg, ready, receipt["config_sha256"])
    actual_go, _ = phase_object(go)
    require(release == {"ready": ready, "ready_sha256": digest}
            and actual_go == expected_phase_b_go(ready, digest), "D361_PHASE_B_GO_IDENTITY")
    return ready


def validate_trace(cfg, path, result, *, fixed_case=None, checkpoint=None, bind_trace=False,
                   phase_ready=None, prior_events=0):
    audit_events = lines = trace_bytes = 0
    digest = sha256()
    limits = cfg["limits"]

    def charge(number):
        nonlocal audit_events
        require(result["counts"]["events"] + prior_events + audit_events + number <= limits["events"],
                "D361_RETAINED_TRACE_EVENT_LIMIT")
        audit_events += number

    is_core_trace = cfg["mode"] == "science" or fixed_case is not None
    is_ipc_trace = not is_core_trace and cfg["mode"] == "fixture" and cfg["operand"] == "ipc"
    if is_core_trace:
        if fixed_case is None:
            case = next(row for row in guard.registry() if row["id"] == cfg["operand"])
        else:
            require(cfg["mode"] == "fixture" and cfg["operand"] == "controller-parser-fixed-selection",
                    "D361_PARSER_CONTROL_WRONG_SCOPE")
            case = fixed_case
        charge(131072)
        replay = TraceReplay(case, phase_approved=phase_ready is not None)
    phase_prefix_matched = False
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
                require(len(raw) <= MAX_CORE_ROW_BYTES, "D361_CORE_ROW_BYTE_LIMIT")
            if is_ipc_trace:
                require(len(raw) <= MAX_IPC_ROW_BYTES, "D361_IPC_ROW_BYTE_LIMIT")
                require(lines == 1, "D361_WRONG_IPC_TRACE_LENGTH")
            digest.update(raw)
            trace_bytes += len(raw)
            item = json.loads(raw)
            require(record(item) == raw, "D361_MALFORMED_TRACE_LINE")
            if is_core_trace:
                replay.consume(item)
                if phase_ready is not None and lines == phase_ready["rows"]:
                    require(replay.cursor() == ["b", 1] and replay.a_reasons["X"] == phase_ready["literal_checks"]
                            and trace_bytes == phase_ready["trace_bytes"] and
                            digest.hexdigest() == phase_ready["trace_sha256"], "D361_TERMINAL_PHASE_A_MISMATCH")
                    phase_prefix_matched = True
            elif is_ipc_trace:
                validate_ipc_record(item)
            else:
                require(type(item) is dict and item.get("kind") == "fixed-selection",
                        "D361_CORE_RECORD_ON_FIXTURE")
    if is_ipc_trace and result["status"] == "PASS":
        require(lines == 1, "D361_WRONG_IPC_TRACE_LENGTH")
    if checkpoint is not None:
        charge(1024)
        checkpoint()
    if bind_trace:
        require(result["trace_sha256"] == digest.hexdigest() and result["trace_bytes"] == trace_bytes,
                "D361_TERMINAL_TRACE_IDENTITY")
    peak, summary = None, None
    if is_core_trace:
        charge(262144)
        peak = result["peak_dp_keys"]
        require(type(peak) is int and 0 <= peak <= min(131072, replay.core.dp_keys),
                "D361_INVALID_COMPLETED_DP_PEAK")
        require(phase_ready is None or phase_prefix_matched and
                all(result["counts"][key] >= phase_ready["counts"][key] for key in COUNTERS),
                "D361_TERMINAL_PHASE_A_RECEIPT")
        replay.verify_boundary(result)
        replay.check_records(result)
        require(result["counts"]["attempts"] >= lines, "D361_UNCHARGED_TRACE_PREFIX")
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
    require((where / "result.json").stat().st_size <= MAX_RESULT_BYTES, "D361_RESULT_BYTE_LIMIT")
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
        require(stop_request, "D361_UNOBSERVED_NATIVE_STOP")
    if cfg["mode"] == "fixture" and cfg["operand"] == "ipc" and result["status"] == "PASS":
        identity = record(receipt["ready_identity"])
        for signal_name in IPC_CONTROL_SIGNALS:
            with (where / signal_name).open("rb") as stream:
                require(stream.read(len(identity) + 1) == identity, "D361_IPC_SIGNAL_CUSTODY_MISMATCH")
    if checkpoint is not None:
        checkpoint()
    phase_ready = verified_phase_release(cfg, where, receipt)
    review_events = receipt.get("phase_review", {}).get("events", 0)
    if cfg["mode"] == "fixture" and cfg["operand"] == "phase-gate":
        require(result["status"] == "PASS" and result.get("phase_gate_fixture") is True and phase_ready is not None
                and result["trace_sha256"] == phase_ready["trace_sha256"] and
                result["trace_bytes"] == phase_ready["trace_bytes"], "D361_PHASE_GATE_FIXTURE_NOT_SEALED")
        terminal_review = {"rows": 0, "events": 0}
        review_phase_a(cfg, trace, phase_ready, phase_a_case(cfg), terminal_review, prior_events=review_events,
                       worker_events=result["counts"]["events"])
        return result, {"lines": terminal_review["rows"], "summary": {"phase_gate_fixture": True},
                        "trace_controller_events": terminal_review["events"]}
    return result, validate_trace(cfg, trace, result, checkpoint=checkpoint, bind_trace=True,
                                  phase_ready=phase_ready, prior_events=review_events)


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
    require(cpu + CUSTODY_CPU <= limits["cpu"], "D361_TERMINAL_CPU_LIMIT")
    require(wall + CUSTODY_WALL <= limits["wall"], "D361_TERMINAL_WALL_LIMIT")


class PhaseReviewStopped(Exception):
    """A live native limit stopped the read before the Phase B release."""


class PhaseReviewBudget(ValueError):
    """The same original job lacks enough events to complete the live review."""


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
                    and cfg["operand"] == guard.CASE_IDS[len(self.booked)], "D361_INITIAL_RELEASE_ORDER")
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
            report["allocation"] = "initial-" + cfg["operand"].removeprefix("case-")
            report["release"] = cfg["release"]
        process = None
        with ExitStack() as stack:
            job = stack.enter_context(w.Owned(w.CreateJob(None, None))).handle
            try:
                native.configure(job, settings)
                log = stack.enter_context((where / "worker.log").open("xb", buffering=0))
                args = ["-I", "-S", "-B", str(guard.HERE / "worker361.py"), str(plan), digest, str(where)]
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
                stop = where / "stop.request"

                def monitor_active():
                    nonlocal free_min, requested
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
                    return now

                def phase_checkpoint():
                    monitor_active()
                    if report["termination"] is not None or w.wait(process, 0):
                        raise PhaseReviewStopped()

                while not w.wait(process, 0):
                    now = monitor_active()
                    if requested is not None and now - requested >= 2:
                        report["forced"] = True
                        break
                    phase_signaling = fixture in (None, "phase-gate")
                    ready_path = where / "phase-a-ready.json"
                    if (phase_signaling and report["termination"] is None and "phase_review" not in report
                            and ready_path.is_file()):
                        try:
                            ready, ready_digest = phase_object(ready_path)
                        except PermissionError as error:
                            if error.errno != EACCES or getattr(error, "winerror", None) not in (None, 32, 33):
                                raise
                        else:
                            verify_phase_a_ready(cfg, ready, digest)
                            progress = {"rows": 0, "events": 20000}
                            report["phase_review"] = progress
                            try:
                                phase_checkpoint()
                                review_phase_a(cfg, where / "trace.jsonl", ready, phase_a_case(cfg),
                                               progress, checkpoint=phase_checkpoint)
                                phase_checkpoint()
                            except PhaseReviewStopped:
                                progress["status"] = "INCOMPLETE"
                            except PhaseReviewBudget:
                                progress["status"] = "INCOMPLETE"
                                report["termination"] = "events"
                                monitor_active()
                            else:
                                signal(where / "phase-b-go.json", expected_phase_b_go(ready, ready_digest))
                                report["phase_b_release"] = {"ready": ready, "ready_sha256": ready_digest}
                                progress["status"] = "VERIFIED"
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
                    "D361_TERMINAL_NATIVE_IO_LIMIT")
            aggregate = self.campaign_stop(pair, len(self.booked), False)
            require(aggregate is None, "D361_TERMINAL_AGGREGATE_LIMIT " + str(aggregate))

        if result_path.is_file() and result_path.stat().st_size <= MAX_RESULT_BYTES:
            report["result_sha256"] = sha(result_path)
        elif result_path.is_file():
            report["terminal_rejection"] = "D361_RESULT_BYTE_LIMIT"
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
            report["events"] = (outcome["counts"]["events"] + trace["trace_controller_events"] +
                                report.get("phase_review", {}).get("events", 0)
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
    quotas = list(map(len, pools))
    keys = 1 << sum(quotas)
    for quota in quotas:
        keys *= quota + 1
    checker = verifier()
    return {"original": graph, "reversal": reversal, "reversal_map": reverse_map,
            "original_sha256": checker.verify_graph(graph)["graph_digest"],
            "reversal_sha256": checker.verify_graph(reversal)["graph_digest"],
            "core": core, "core_edges": [edge for edge in edges if set(edge) <= set(core)],
            "hosts": hosts, "pools": pools, "quotas": quotas, "dp_keys": keys,
            "order": len(names), "placements": normalized_count(len(names), len(core))}


def fixed_parser_checks():
    scope = "controller-parser-fixed-selection"
    folder = guard.SCRATCH / scope
    folder.mkdir(exist_ok=False)
    cfg = {"mode": "fixture", "operand": scope, "limits": {"events": 4_000_000}}
    p4 = fixed_inventory(["a", "b", "c", "d"], [["a", "b"], ["b", "c"], ["c", "d"]])
    p5 = fixed_inventory(["a", "b", "c", "d", "e"],
                         [["a", "b"], ["b", "c"], ["c", "d"], ["d", "e"]])
    expected = [[0, 1], [0, 2], [1, 0], [2, 0]]
    require([unrank_normalized(3, 2, i) for i in (1, 2, 3, 4)] == expected
            and normalized_count(3, 2) == 4, "D361_FIXED_NORMALIZED_ORDINALS")
    records, refused = {}, []

    def write(name, raw):
        path = folder / (name + ".ndjson")
        with path.open("xb") as stream:
            require(stream.write(raw) == len(raw), "D361_PARSER_CONTROL_SHORT_WRITE")
        require(path.read_bytes() == raw, "D361_PARSER_CONTROL_CHANGED_BYTES")
        records[name] = {"bytes": len(raw), "sha256": sha(path)}
        return path

    def inspect(path, result, case=p4, *, phase_ready=None, checkpoint=None):
        return validate_trace(cfg, path, result | {"trace_bytes": path.stat().st_size,
                                                  "trace_sha256": sha(path)}, fixed_case=case,
                              phase_ready=phase_ready, checkpoint=checkpoint, bind_trace=True)

    def refuse(name, call, reason):
        rejected(call, reason)
        refused.append(name)

    incomplete = {"first_g3": None, "first_odd": None, "status": "INCOMPLETE", "outcome": "INCOMPLETE",
                  "peak_dp_keys": 0, "counts": {"attempts": 50, "events": 0}}
    p4_first = record(["a", 1, "E"])
    p4_positive = write("first-antitone", p4_first + record(["a", 2, "T"]))
    witness = {"ordinal": 2, "core": [0, 2], "integer_count": 1,
               "labels": {"a": 3, "b": 0, "c": 2, "d": 1}}
    provisional = incomplete | {"status": "PROVISIONAL", "outcome": "G3_POSITIVE", "cursor": None,
                                 "first_g3": witness}
    positive = inspect(p4_positive, provisional)
    stopped = provisional | {"status": "INCOMPLETE", "outcome": "INCOMPLETE", "native_stop": True}
    late = inspect(p4_positive, stopped)
    require(positive["summary"] == late["summary"]
            and positive["summary"]["phase_b"]["unvisited_due_to_g3"], "D361_FIXED_G3_BOUNDARY")
    refuse("late_stop_flag_required", lambda: inspect(p4_positive, stopped | {"native_stop": False}),
           "D361_WRONG_INCOMPLETE_OUTCOME")
    refuse("wrong_witness_orientation",
           lambda: inspect(write("wrong-witness-orientation", p4_first + record(["a", 2, "M"])), provisional),
           "D361_WRONG_FIRST_G3_ORIENTATION")
    refuse("strict_peak_type", lambda: inspect(p4_positive, provisional | {"peak_dp_keys": True}),
           "D361_INVALID_COMPLETED_DP_PEAK")
    refuse("peak_bound", lambda: inspect(p4_positive, provisional | {"peak_dp_keys": 17}),
           "D361_INVALID_COMPLETED_DP_PEAK")
    refuse("expired_terminal_checkpoint",
           lambda: inspect(p4_positive, provisional,
                           checkpoint=lambda: require_terminal_time(0, 90, {"cpu": 60, "wall": 90})),
           "D361_TERMINAL_WALL_LIMIT")

    p5_repeated = record(["a", 1, "R"])
    adverse_geometry = write("repeat-and-nonadjacency", p5_repeated + record(["a", 2, "D"]))
    geometry = inspect(adverse_geometry, incomplete | {"cursor": ["a", 3]}, p5)
    require(geometry["summary"]["phase_a"]["reasons"]["R"] == geometry["summary"]["phase_a"]["reasons"]["D"] == 1,
            "D361_FIXED_GEOMETRIC_REASONS")
    for name, raw, reason in (
        ("wrong-exterior-reason", record(["a", 1, "X"]), "D361_WRONG_PRUNE_REASON"),
        ("premature-b", p4_first + record(["b", 1, "E"]), "D361_TRACE_PHASE_OR_ORDINAL"),
        ("after-g3", p4_first + record(["a", 2, "T"]) + record(["a", 3, "X"]),
         "D361_POST_TERMINAL_CONTINUATION"),
    ):
        adverse = write(name, raw)
        refuse(name, lambda: inspect(adverse, incomplete), reason)

    # Gate-only synthetic A reasons from the exact P4 live fixture. These
    # rows specifically exercise a complete A nonfinding receipt, not G3.
    phases = ("E", "X", "X", "E", "X", "X")
    full_a = b"".join(record(["a", i, why]) for i, why in enumerate(phases, 1))
    a_path = write("awaiting-phase-release", full_a)
    pending = inspect(a_path, incomplete | {"cursor": ["b", 1]})
    ready = {"rows": 6, "trace_bytes": len(full_a), "trace_sha256": sha(a_path),
             "counts": {"attempts": 0, "events": 0}, "literal_checks": 4}
    early_b = write("phase-b-first", full_a + record(["b", 1, "E"]))
    approved = inspect(early_b, incomplete | {"cursor": ["b", 2]}, phase_ready=ready)
    require(not pending["summary"]["phase_b"]["approved"] and approved["summary"]["phase_b"]["approved"],
            "D361_FIXED_PHASE_B_APPROVAL")
    refuse("no_ack", lambda: inspect(early_b, incomplete | {"cursor": ["b", 2]}), "D361_PHASE_B_UNAPPROVED")
    refuse("bad_ready_digest",
           lambda: inspect(early_b, incomplete | {"cursor": ["b", 2]},
                           phase_ready=ready | {"trace_sha256": "0"*64}), "D361_TERMINAL_PHASE_A_MISMATCH")
    both_exhausted = write("both-phases-exhausted-synthetic",
                           full_a + b"".join(record(["b", i, why]) for i, why in enumerate(phases, 1)))
    exhausted = inspect(both_exhausted, incomplete | {"status": "PROVISIONAL", "outcome": "NO_G3_OR_ODD",
                                                      "cursor": None}, phase_ready=ready)
    require(exhausted["summary"]["phase_b"]["unvisited"] == 0, "D361_FIXED_EXHAUSTION")

    # Exact odd fixed-frame certificate on the (2,4) double star. The
    # preceding no-G3 and parity rows only establish the parser boundaries.
    double_star = fixed_inventory(["a", "b", "a1", "a2", "b1", "b2", "b3", "b4"],
                                  [["a", "b"], ["a", "a1"], ["a", "a2"], ["b", "b1"],
                                   ["b", "b2"], ["b", "b3"], ["b", "b4"]])
    ds_reasons = ("E", "E", "E", "E", "X", "X", "X", "E", "E", "X", "X", "X", "X", "X")
    ds_a = b"".join(record(["a", i, why]) for i, why in enumerate(ds_reasons, 1))
    ds_ready = {"rows": 14, "trace_bytes": len(ds_a), "trace_sha256": sha256(ds_a).hexdigest(),
                "counts": {"attempts": 0, "events": 0}, "literal_checks": 8}
    ds_b = b"".join(record(["b", i, why]) for i, why in enumerate(("E", "E", "E", "E", "X", "X", "O"), 1))
    ds_path = write("phase-b-odd-first", ds_a + ds_b)
    odd = {"ordinal": 7, "core": [0, 7], "integer_count": 3,
           "labels": {"a": 0, "b": 7, "a1": 1, "a2": 6, "b1": 2, "b2": 3, "b3": 4, "b4": 5}}
    checked_odd = inspect(ds_path, incomplete | {"status": "PROVISIONAL", "outcome": "ODD_WITHOUT_G3",
                                                 "cursor": None, "first_odd": odd, "peak_dp_keys": 1},
                          double_star, phase_ready=ds_ready)
    require(checked_odd["summary"]["first_odd"] == 7, "D361_FIXED_ODD_BOUNDARY")

    phase_folder = folder / "phase-go-identity-adverse"
    phase_folder.mkdir(exist_ok=False)
    phase_cfg = cfg | {"id": "qual-phase-gate", "operand": "phase-gate", "limits": guard.fixture_limits("phase-gate")}
    plan_digest = "f"*64
    phase_ready = ready | {"id": phase_cfg["id"], "config_sha256": plan_digest}
    save(phase_folder / "phase-a-ready.json", phase_ready)
    phase_digest = sha(phase_folder / "phase-a-ready.json")
    save(phase_folder / "phase-b-go.json", expected_phase_b_go(phase_ready, "0"*64))
    refuse("wrong_committed_ack_digest",
           lambda: verified_phase_release(phase_cfg, phase_folder, {"config_sha256": plan_digest,
                                         "phase_b_release": {"ready": phase_ready, "ready_sha256": phase_digest}}),
           "D361_PHASE_B_GO_IDENTITY")

    for size, reason in ((128, "D361_UNKNOWN_TRACE_REASON"), (129, "D361_CORE_ROW_BYTE_LIMIT")):
        raw = record(["a", 1, "X" * (size - len(record(["a", 1, ""])))])
        require(len(raw) == size, "D361_PARSER_CONTROL_BOUNDARY_BYTES")
        adverse = write(f"{size}-byte", raw)
        refuse(f"{size}-byte", lambda: inspect(adverse, incomplete), reason)

    ipc = {"kind": "sharing_regression", "outcomes": [
        {"signal": name, "old_read": {"exception": "PermissionError", "errno": 13, "winerror": None},
         "persistent": "BOUNDED_FAILURE", "valid_after_release": True, "mismatch_rejected": True}
        for name in IPC_CONTROL_SIGNALS
    ]}
    raw_ipc = record(ipc)
    ipc_path = write("committed-ipc-reproducer", raw_ipc)
    require(records["committed-ipc-reproducer"] ==
            {"bytes": 410, "sha256": "44bed78a4414ee90aaa1f015a7b9a36c84136557d5f39fa3951112b3dc2b461c"},
            "D361_IPC_REPRODUCER_IDENTITY")

    def inspect_ipc(path, operand="ipc"):
        return validate_trace(cfg | {"operand": operand}, path,
                              {"status": "PASS", "counts": {"attempts": 0, "events": 43430},
                               "trace_bytes": path.stat().st_size, "trace_sha256": sha(path)},
                              bind_trace=True)

    checked_ipc = inspect_ipc(ipc_path)
    require(checked_ipc["lines"] == 1, "D361_IPC_REPRODUCER_NOT_VERIFIED")
    refuse("ipc_displaced_operand", lambda: inspect_ipc(ipc_path, "prefix-order"), "D361_CORE_RECORD_ON_FIXTURE")
    wrong = ipc | {"outcomes": [ipc["outcomes"][0] | {"mismatch_rejected": 1}, ipc["outcomes"][1]]}
    for name, raw, reason in (
        ("ipc_wrong_kind", record({"kind": "fixed-selection"}), "D361_WRONG_IPC_TRACE_KIND"),
        ("ipc_missing_record", b"", "D361_WRONG_IPC_TRACE_LENGTH"),
        ("ipc_extra_record", raw_ipc * 2, "D361_WRONG_IPC_TRACE_LENGTH"),
        ("ipc_wrong_outcome", record(wrong), "D361_WRONG_IPC_CONTROL_OUTCOME"),
    ):
        adverse = write(name, raw)
        refuse(name, lambda: inspect_ipc(adverse), reason)
    receipt = {"scope": scope, "status": "PASS", "records": records,
               "first_g3": positive, "late_stop": late, "geometric_reasons": geometry,
               "phase_b_pending": pending, "phase_b_approved": approved,
               "both_exhausted": exhausted, "phase_b_first_odd": checked_odd,
               "normalized_order_on_three_labels": expected, "valid_ipc": checked_ipc, "controls": refused}
    save(folder / "receipt.json", receipt)
    return receipt


def _fixture_checks(controller, results):
    before = set(guard.SCRATCH.iterdir())
    original_read = guard.read

    def stale(path):
        body = original_read(path)
        if path.name == "SOURCE_FREEZE.json":
            body["sources"]["worker361.py"] = "0" * 64
        return body

    initial = config("fixture", "single")
    try:
        guard.read = stale
        rejected(lambda: controller.run(initial), "STALE_SOURCES")
    finally:
        guard.read = original_read
    require(set(guard.SCRATCH.iterdir()) == before, "PREWRITE_STALE_CREATED_PATHS")
    specs = guard.fixture_specs()
    needed = {"single", "prefix-order", "scope", "identity", "accounting", "ipc", "memory",
              "node-cap", "interrupt", "wall", "phase-gate"}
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
    phase_job = next(j for j in controller.jobs if j["id"] == "qual-phase-gate")
    require(results["phase-gate"].get("phase_gate_fixture") is True
            and phase_job["phase_review"]["rows"] == 6 and phase_job["phase_review"]["status"] == "VERIFIED"
            and phase_job["phase_b_release"]["ready"]["literal_checks"] == 4
            and phase_job["trace_audit"]["summary"] == {"phase_gate_fixture": True},
            "D361_FIXED_PHASE_GATE_NOT_EXECUTED")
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
            "fixed_parser_control": parser_control}


def tests(controller):
    results = {}
    controls = ["stale_prewrite", "sticky_stop", "wrong_identity", "malformed_receipt",
                "fresh_id", "aggregate_native_io", "fixed_parser_phase_ordinals_and_boundaries",
                "live_held_trace_phase_gate"]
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
    checker = verifier()
    views = [CoreView(row, checker) for row in rows]
    require(tuple(ids) == guard.CASE_IDS
            and tuple((view.size, view.width, sum(row["quotas"]))
                      for row, view in zip(rows, views, strict=True)) == CASE_DIMENSIONS
            and tuple(view.placements for view in views) == NORMALIZED_COUNTS
            and tuple(view.dp_keys for view in views) == DP_BOUNDS, "WRONG_SCIENCE_ROSTER")
    save(guard.SCRATCH / "DISCOVERY_START.json",
         {"release": digest, "registry": sha(guard.HERE / "REGISTRATION.json"), "originals": ids,
          "opening_outer_native": controller.first_native_sample, "initial_limits": CAMPAIGN,
          "max_core_row_bytes": MAX_CORE_ROW_BYTES, "normalized_counts_each_phase": list(NORMALIZED_COUNTS),
          "dp_key_bounds": list(DP_BOUNDS),
          "custody_reserve_per_started_case_bytes_each_direction": CUSTODY_BYTES})
    results = []
    gate = None
    try:
        for operand in ids:
            require(len(controller.booked) < len(guard.CASE_IDS), "D361_INITIAL_JOB_CEILING")
            cfg = config("science", operand, digest)
            result = controller.run(cfg)
            disposition = {"original": operand, "job": cfg["id"],
                           "allocation": "initial-" + operand.removeprefix("case-"), "result": result}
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
        save(guard.SCRATCH / "DISCOVERY_RESULT.json",
             {"release": digest, "jobs": controller.jobs, "rows": results, "stop_gate": gate,
              "unvisited": [case for case in ids if "science-"+case not in controller.booked],
              "uncertain_booked": [job for job in controller.booked if job not in {r["job"] for r in results}],
              "outer": final, "outer_aggregate_io": account,
              "outer_cap_failure": failed, "booked": controller.booked, "qualifying_reruns": 0})


def main(mode):
    require(mode in {"fixtures", "discovery"}, "UNREGISTERED_D361_ENTRY")
    guard.runtime_gate()
    native = bindings()
    with ExitStack() as stack:
        outer = outer_limits(native, stack)
        controller = Controller(native, outer, mode)
        if mode == "fixtures":
            tests(controller)
        else:
            discovery(controller)
