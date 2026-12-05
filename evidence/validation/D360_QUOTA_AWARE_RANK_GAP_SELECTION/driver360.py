"""Attributed serial controller for the exact D360 fixture and science scopes."""

from contextlib import ExitStack
from errno import EACCES
from hashlib import sha256
import json
from math import factorial, perm
import os
import shutil
import sys
import time

import guard360 as guard
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot


GIB = 1 << 30
MIB = 1 << 20
CAMPAIGN = {"read_bytes": 48*GIB, "write_bytes": 12*GIB, "raw_bytes": 1536*MIB,
            "cpu_seconds": 43200, "wall_seconds": 64800, "attempts": 18_000_000_000,
            "events": 24_000_000_000_000}
MAX_CORE_ROW_BYTES = 512
MAX_RESULT_BYTES = MIB
CASE_DIMENSIONS = ((10, 5, 5), (11, 5, 6), (10, 5, 5), (11, 4, 7), (10, 5, 5), (11, 6, 5))
RANK_COUNTS = (120, 120, 120, 24, 120, 720)
NORMALIZED_COUNTS = (15120, 25200, 15120, 2880, 15120, 181440)
DP_BOUNDS = (1024, 3072, 576, 3840, 768, 768)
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
            "D360_NORMALIZED_ORDINAL_RANGE")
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
            raise ValueError("D360_NORMALIZED_UNRANK_EXHAUSTED")
    require(index == 0 and used_zero, "D360_NORMALIZED_UNRANK_RESIDUE")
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
        require(3 <= self.size <= 11 and len(set(self.names)) == self.size,
                "D360_ORIGINAL_NAMES")
        adjacency = {name: set() for name in self.names}
        for u, v in self.original["edges"]:
            require(u in adjacency and v in adjacency and u != v and v not in adjacency[u],
                    "D360_ORIGINAL_INCIDENCE")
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
        self.rank_permutations = factorial(self.width)
        self.dp_keys = 1 << sum(quotas)
        for quota in quotas:
            self.dp_keys *= quota + 1
        require(0 < self.width <= 6 and 0 < sum(quotas) <= 7 and
                inventory["order"] == self.size and inventory["core"] == self.core and
                inventory["hosts"] == hosts and inventory["pools"] == pools and
                inventory["quotas"] == quotas and inventory["placements"] == self.placements and
                inventory["phase_a"] == self.rank_permutations and inventory["dp_keys"] == self.dp_keys and
                sorted(tuple(sorted(e)) for e in inventory["core_edges"]) == self.core_edges,
                "D360_FROZEN_CORE_MISMATCH")
        self.pool_bound = factorial(sum(quotas))
        for quota in quotas:
            self.pool_bound //= factorial(quota)
        self.reverse_map = inventory["reversal_map"]
        require(type(self.reverse_map) is dict and set(self.reverse_map) == set(self.names) and
                len(set(self.reverse_map.values())) == self.size and
                set(self.reverse_map.values()) == set(self.reversal["vertices"]) and
                {tuple(sorted((self.reverse_map[u], self.reverse_map[v]))) for u, v in self.edges} ==
                {tuple(sorted(edge)) for edge in self.reversal["edges"]},
                "D360_FROZEN_REVERSAL_MISMATCH")
        for name, graph in (("original", self.original), ("reversal", self.reversal)):
            result = checker.verify_graph(graph)
            require(result["valid"] and result["graph_digest"] == inventory[name + "_sha256"],
                    "D360_FROZEN_GRAPH_DIGEST")

    def rank_vector(self, ordinal):
        require(type(ordinal) is int and 1 <= ordinal <= self.rank_permutations,
                "D360_RANK_ORDINAL_RANGE")
        ranks = list(range(self.width))
        core = []
        index = ordinal - 1
        for position in range(self.width):
            divisor = factorial(self.width - position - 1)
            choice, index = divmod(index, divisor)
            core.append(ranks.pop(choice))
        return core

    def core_weights(self, core):
        ranks = dict(zip(self.core, core, strict=True))
        return {abs(ranks[u] - ranks[v]) for u, v in self.core_edges}

    def reverse_gap_core(self, ordinal, aligned):
        ranks = self.rank_vector(ordinal)
        by_rank = dict(zip(ranks, self.core, strict=True))
        widths = [len(self.pendant_pools[by_rank[i]]) + 1 for i in reversed(range(self.width))]
        points = [0]
        for width in widths:
            points.append(points[-1] + width)
        stretched = [points[i] for i in ranks]
        if aligned:
            require(self.core_weights(ranks) == set(range(1, self.width)), "D360_G1_NONGRACEFUL_RANK")
            for j, width in enumerate(widths, 1):
                host_rank = self.width - j
                target = j - host_rank if host_rank < j else host_rank - j + 1
                require(width == widths[target - 1], "D360_G1_INCOMPATIBLE_WIDTH")
            coordinate = dict(zip(self.core, ranks, strict=True))
            for u, v in self.core_edges:
                a, b = sorted((coordinate[u], coordinate[v]))
                require(points[b] - points[a] == points[b - a], "D360_G1_INCOMPATIBLE_EDGE")
        return stretched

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
                    for leaves in self.pendant_pools.values()), "D360_WRONG_EXTREMAL_POOLS")

    def check_certificate(self, labels, core):
        require(type(labels) is dict and set(labels) == set(self.names) and
                all(type(label) is int for label in labels.values()) and
                [labels[u] for u in self.core] == core,
                "D360_WRONG_NAMED_CERTIFICATE_CORE")
        reversed_labels = {self.reverse_map[u]: label for u, label in labels.items()}
        require(self.checker.verify_certificate(self.original, labels,
                                                self.inventory["original_sha256"])["valid"] and
                self.checker.verify_certificate(self.reversal, reversed_labels,
                                                self.inventory["reversal_sha256"])["valid"],
                "D360_ACTUAL_OR_REVERSAL_CHECKER_REJECTED")


class TraceReplay:
    def __init__(self, case):
        self.core = CoreView(case, verifier())
        self.a_rows = self.b_rows = 0
        self.g1_positive = self.g2_positive = 0
        self.modes = dict.fromkeys(("R", "X", "M", "T", "B"), 0)
        self.parity_trials = self.parity_skipped = 0
        self.first = dict.fromkeys(("first_g1", "first_g2", "first_g3", "first_odd"))
        self.first_g3_mode = None

    def cursor(self):
        if self.a_rows < self.core.rank_permutations:
            return ["a", self.a_rows + 1]
        if not self.g2_positive and self.first["first_g3"] is None and self.b_rows < self.core.placements:
            return ["b", self.b_rows + 1]
        return None

    def disposition(self):
        if self.cursor() is not None:
            return "INCOMPLETE"
        if self.g2_positive:
            return "G2_POSITIVE"
        if self.first["first_g3"] is not None:
            return "G3_POSITIVE"
        return "ODD_WITHOUT_G3" if self.first["first_odd"] is not None else "NO_G2_G3_OR_ODD"

    def consume(self, item):
        boundary = self.cursor()
        require(boundary is not None, "D360_POST_TERMINAL_CONTINUATION")
        require(type(item) is list and len(item) == 4 and type(item[1]) is int and item[:2] == boundary,
                "D360_TRACE_PHASE_OR_ORDINAL")
        phase, ordinal, field, flag = item
        if phase == "a":
            require(type(field) is int and type(flag) is int and 0 <= field <= flag <= 1,
                    "D360_WRONG_RANK_SELECTION_FLAGS")
            self.a_rows += 1
            self.g1_positive += field
            self.g2_positive += flag
            for key, positive in (("first_g1", field), ("first_g2", flag)):
                if positive and self.first[key] is None:
                    self.first[key] = ordinal
            return
        require(type(field) is str and field in self.modes, "D360_UNKNOWN_NORMALIZED_MODE")
        core = unrank_normalized(self.core.size, self.core.width, ordinal)
        admissible = len(self.core.core_weights(core)) == self.core.width - 1
        require((field != "R") == admissible, "D360_WRONG_REPEATED_CORE_DISPOSITION")
        needs_parity = field == "X" and self.first["first_odd"] is None
        require((type(flag) is int and flag in (0, 1)) if needs_parity else flag is None,
                "D360_WRONG_PARITY_BRANCH")
        self.b_rows += 1
        self.modes[field] += 1
        self.parity_trials += needs_parity
        self.parity_skipped += field == "X" and not needs_parity
        if field in ("M", "T", "B"):
            self.first["first_g3"] = ordinal
            self.first_g3_mode = field
        elif needs_parity and flag:
            self.first["first_odd"] = ordinal

    def verify_boundary(self, result):
        cursor = result["cursor"]
        expected = self.cursor()
        require(cursor is None or type(cursor) is list and len(cursor) == 2 and type(cursor[1]) is int,
                "D360_MALFORMED_CURSOR")
        require(cursor == expected, "D360_WRONG_TERMINAL_CURSOR")
        stop = result.get("native_stop", False)
        require(type(stop) is bool, "D360_MALFORMED_NATIVE_STOP")
        if result["status"] == "PROVISIONAL":
            require(expected is None and not stop and result["outcome"] == self.disposition(),
                    "D360_WRONG_PROVISIONAL_OUTCOME")
        else:
            require(result["status"] == "INCOMPLETE" and result["outcome"] == "INCOMPLETE"
                    and (expected is not None or stop), "D360_WRONG_INCOMPLETE_OUTCOME")

    def check_records(self, result):
        for field, ordinal in self.first.items():
            retained = result[field]
            if ordinal is None:
                require(retained is None, "D360_EXTRA_FIRST_RECORD")
                continue
            require(type(retained) is dict and set(retained) == {"ordinal", "core", "integer_count", "labels"}
                    and type(retained["ordinal"]) is int and retained["ordinal"] == ordinal,
                    "D360_WRONG_FIRST_RECORD")
            if field in ("first_g1", "first_g2"):
                core = self.core.reverse_gap_core(ordinal, aligned=field == "first_g1")
            else:
                core = unrank_normalized(self.core.size, self.core.width, ordinal)
            require(type(retained["core"]) is list and all(type(h) is int for h in retained["core"])
                    and retained["core"] == core, "D360_WRONG_FIRST_CORE")
            count = retained["integer_count"]
            require(type(count) is int and 1 <= count <= self.core.pool_bound and count % 2 == 1
                    and (field == "first_odd" or count == 1), "D360_WRONG_FIRST_INTEGER_COUNT")
            labels = retained["labels"]
            self.core.check_certificate(labels, core)
            antitone = self.core.order_labels(core, reverse=True)
            if field in ("first_g1", "first_g2"):
                self.core.check_named_pools(labels, antitone)
            else:
                monotone = self.core.order_labels(core, reverse=False)
                valid_m, valid_t = self.core.valid_order(monotone), self.core.valid_order(antitone)
                if field == "first_g3":
                    require((valid_m, valid_t) == (self.first_g3_mode in ("M", "B"),
                                                   self.first_g3_mode in ("T", "B")),
                            "D360_WRONG_FIRST_G3_ORIENTATION")
                    self.core.check_named_pools(labels, monotone if valid_m else antitone)
                else:
                    require(not valid_m and not valid_t, "D360_WRONG_FIRST_PARITY_SCOPE")

    def summary(self):
        return {"phase_a": {"rows": self.a_rows, "unvisited": self.core.rank_permutations - self.a_rows,
                            "g1_positive": self.g1_positive, "g2_positive": self.g2_positive},
                "phase_b": {"rows": self.b_rows, "unvisited": self.core.placements - self.b_rows,
                            "modes": self.modes, "parity_trials": self.parity_trials,
                            "parity_skipped_after_first_odd": self.parity_skipped,
                            "unvisited_due_to_g2": self.a_rows == self.core.rank_permutations
                            and self.g2_positive > 0},
                "first_ordinals": self.first, "first_g3_mode": self.first_g3_mode,
                "next_row": self.cursor()}


IPC_CONTROL_SIGNALS = ("ready-control.json", "go-control.json")
MAX_IPC_ROW_BYTES = 1024


def validate_ipc_record(item):
    require(type(item) is dict and set(item) == {"kind", "outcomes"} and
            item["kind"] == "sharing_regression" and type(item["outcomes"]) is list and
            len(item["outcomes"]) == len(IPC_CONTROL_SIGNALS), "D360_WRONG_IPC_TRACE_KIND")
    fields = {"signal", "old_read", "persistent", "valid_after_release", "mismatch_rejected"}
    for outcome, signal_name in zip(item["outcomes"], IPC_CONTROL_SIGNALS, strict=True):
        require(type(outcome) is dict and set(outcome) == fields and outcome["signal"] == signal_name and
                outcome["persistent"] == "BOUNDED_FAILURE" and outcome["valid_after_release"] is True and
                outcome["mismatch_rejected"] is True, "D360_WRONG_IPC_CONTROL_OUTCOME")
        old = outcome["old_read"]
        require(type(old) is dict and set(old) == {"exception", "errno", "winerror"} and
                old["exception"] == "PermissionError" and type(old["errno"]) is int and
                old["errno"] == EACCES and
                (old["winerror"] is None or type(old["winerror"]) is int and old["winerror"] in (32, 33)),
                "D360_WRONG_IPC_DENIAL")


def validate_trace(cfg, path, result, *, fixed_case=None, checkpoint=None, bind_trace=False):
    audit_events = lines = trace_bytes = 0
    digest = sha256()
    limits = cfg["limits"]

    def charge(number):
        nonlocal audit_events
        require(result["counts"]["events"] + audit_events + number <= limits["events"],
                "D360_RETAINED_TRACE_EVENT_LIMIT")
        audit_events += number

    is_core_trace = cfg["mode"] == "science" or fixed_case is not None
    is_ipc_trace = not is_core_trace and cfg["mode"] == "fixture" and cfg["operand"] == "ipc"
    if is_core_trace:
        if fixed_case is None:
            case = next(row for row in guard.registry() if row["id"] == cfg["operand"])
        else:
            require(cfg["mode"] == "fixture" and cfg["operand"] == "controller-parser-fixed-selection",
                    "D360_PARSER_CONTROL_WRONG_SCOPE")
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
                require(len(raw) <= MAX_CORE_ROW_BYTES, "D360_CORE_ROW_BYTE_LIMIT")
            if is_ipc_trace:
                require(len(raw) <= MAX_IPC_ROW_BYTES, "D360_IPC_ROW_BYTE_LIMIT")
                require(lines == 1, "D360_WRONG_IPC_TRACE_LENGTH")
            digest.update(raw)
            trace_bytes += len(raw)
            item = json.loads(raw)
            require(record(item) == raw, "D360_MALFORMED_TRACE_LINE")
            if is_core_trace:
                replay.consume(item)
            elif is_ipc_trace:
                validate_ipc_record(item)
            else:
                require(type(item) is dict and item.get("kind") == "fixed-selection",
                        "D360_CORE_RECORD_ON_FIXTURE")
    if is_ipc_trace and result["status"] == "PASS":
        require(lines == 1, "D360_WRONG_IPC_TRACE_LENGTH")
    if checkpoint is not None:
        charge(1024)
        checkpoint()
    if bind_trace:
        require(result["trace_sha256"] == digest.hexdigest() and result["trace_bytes"] == trace_bytes,
                "D360_TERMINAL_TRACE_IDENTITY")
    peak, summary = None, None
    if is_core_trace:
        charge(262144)
        peak = result["peak_dp_keys"]
        require(type(peak) is int and 0 <= peak <= min(4096, replay.core.dp_keys),
                "D360_INVALID_COMPLETED_DP_PEAK")
        replay.verify_boundary(result)
        replay.check_records(result)
        require(result["counts"]["attempts"] >= lines, "D360_UNCHARGED_TRACE_PREFIX")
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
    require((where / "result.json").stat().st_size <= MAX_RESULT_BYTES, "D360_RESULT_BYTE_LIMIT")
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
        require(stop_request, "D360_UNOBSERVED_NATIVE_STOP")
    if cfg["mode"] == "fixture" and cfg["operand"] == "ipc" and result["status"] == "PASS":
        identity = record(receipt["ready_identity"])
        for signal_name in IPC_CONTROL_SIGNALS:
            with (where / signal_name).open("rb") as stream:
                require(stream.read(len(identity) + 1) == identity, "D360_IPC_SIGNAL_CUSTODY_MISMATCH")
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
    require(cpu + CUSTODY_CPU <= limits["cpu"], "D360_TERMINAL_CPU_LIMIT")
    require(wall + CUSTODY_WALL <= limits["wall"], "D360_TERMINAL_WALL_LIMIT")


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
                    and cfg["operand"] == guard.CASE_IDS[len(self.booked)], "D360_INITIAL_RELEASE_ORDER")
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
                args = ["-I", "-S", "-B", str(guard.HERE / "worker360.py"), str(plan), digest, str(where)]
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
                    "D360_TERMINAL_NATIVE_IO_LIMIT")
            aggregate = self.campaign_stop(pair, len(self.booked), False)
            require(aggregate is None, "D360_TERMINAL_AGGREGATE_LIMIT " + str(aggregate))

        if result_path.is_file() and result_path.stat().st_size <= MAX_RESULT_BYTES:
            report["result_sha256"] = sha(result_path)
        elif result_path.is_file():
            report["terminal_rejection"] = "D360_RESULT_BYTE_LIMIT"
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
            "order": len(names), "phase_a": factorial(len(core)),
            "placements": normalized_count(len(names), len(core))}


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
            and normalized_count(3, 2) == 4, "D360_FIXED_NORMALIZED_ORDINALS")
    ranks = CoreView(p4, verifier())
    require([ranks.rank_vector(i) for i in (1, 2)] == [[0, 1], [1, 0]], "D360_FIXED_RANK_ORDINALS")

    records, refused = {}, []

    def write(name, raw):
        path = folder / (name + ".ndjson")
        with path.open("xb") as stream:
            require(stream.write(raw) == len(raw), "D360_PARSER_CONTROL_SHORT_WRITE")
        require(path.read_bytes() == raw, "D360_PARSER_CONTROL_CHANGED_BYTES")
        records[name] = {"bytes": len(raw), "sha256": sha(path)}
        return path

    def inspect(path, result, case=p4, *, checkpoint=None):
        return validate_trace(cfg, path, result | {"trace_bytes": path.stat().st_size,
                                                  "trace_sha256": sha(path)}, fixed_case=case,
                              checkpoint=checkpoint, bind_trace=True)

    def refuse(name, call, reason):
        rejected(call, reason)
        refused.append(name)

    witness = {"ordinal": 1, "core": [0, 2], "integer_count": 1,
               "labels": {"a": 3, "b": 0, "c": 2, "d": 1}}
    empty = {"first_g1": None, "first_g2": None, "first_g3": None, "first_odd": None}
    incomplete = empty | {"status": "INCOMPLETE", "outcome": "INCOMPLETE", "peak_dp_keys": 0,
                          "counts": {"attempts": 12, "events": 0}}
    a1, a2 = record(["a", 1, 1, 1]), record(["a", 2, 1, 1])
    a_partial = write("rank-partial", a1)
    a_done = write("rank-complete-g2", a1 + a2)
    a_record = incomplete | {"first_g1": witness, "first_g2": witness}
    a_provisional = a_record | {"status": "PROVISIONAL", "outcome": "G2_POSITIVE", "cursor": None}
    checked_a_partial = inspect(a_partial, a_record | {"cursor": ["a", 2]})
    checked_a_done = inspect(a_done, a_provisional)
    require(checked_a_done["summary"]["phase_b"]["unvisited_due_to_g2"]
            and checked_a_done["summary"]["phase_b"]["unvisited"] == 6, "D360_FIXED_G2_SKIP")

    # These zero Phase A flags are synthetic parser inputs. The P4 Phase B
    # rows and its retained antitone certificate below are checked literally.
    a_no = record(["a", 1, 0, 0]) + record(["a", 2, 0, 0])
    first_b = record(["b", 1, "X", 0])
    second_b = record(["b", 2, "T", None])
    b_partial = write("normalized-partial", a_no + first_b)
    b_done = write("normalized-first-g3", a_no + first_b + second_b)
    b_witness = witness | {"ordinal": 2}
    b_provisional = incomplete | {"status": "PROVISIONAL", "outcome": "G3_POSITIVE", "cursor": None,
                                   "first_g3": b_witness, "peak_dp_keys": 1}
    checked_b_partial = inspect(b_partial, incomplete | {"cursor": ["b", 2]})
    checked_b_done = inspect(b_done, b_provisional)
    late_stop = b_provisional | {"status": "INCOMPLETE", "outcome": "INCOMPLETE", "native_stop": True}
    checked_late_stop = inspect(b_done, late_stop)
    require(checked_b_partial["summary"]["phase_b"]["parity_trials"] == 1
            and checked_b_done["summary"] == checked_late_stop["summary"]
            and checked_b_done["summary"]["first_g3_mode"] == "T", "D360_FIXED_G3_BOUNDARY")

    # A fixed odd nonextremal frame of the (2,4) double star. Other rows here
    # are synthetic parser inputs to reach that ordinal and test the skip rule.
    double_star = fixed_inventory(["a", "b", "a1", "a2", "b1", "b2", "b3", "b4"],
                                  [["a", "b"], ["a", "a1"], ["a", "a2"], ["b", "b1"],
                                   ["b", "b2"], ["b", "b3"], ["b", "b4"]])
    odd_witness = {"ordinal": 7, "core": [0, 7], "integer_count": 3,
                   "labels": {"a": 0, "b": 7, "a1": 1, "a2": 6, "b1": 2, "b2": 3, "b3": 4, "b4": 5}}
    before_odd = a_no + b"".join(record(["b", i, "X", 0]) for i in (1, 2, 3, 4, 5, 6))
    through_odd = before_odd + record(["b", 7, "X", 1])
    skipped = write("parity-skipped-after-first", through_odd + record(["b", 8, "X", None]))
    odd_retained = incomplete | {"cursor": ["b", 9], "first_odd": odd_witness, "peak_dp_keys": 1}
    checked_skip = inspect(skipped, odd_retained, double_star)
    require(checked_skip["summary"]["phase_b"]["parity_trials"] == 7
            and checked_skip["summary"]["phase_b"]["parity_skipped_after_first_odd"] == 1,
            "D360_FIXED_P_SKIP_AFTER_ODD")
    tested_again = write("parity-tried-after-first", through_odd + record(["b", 8, "X", 0]))
    refuse("parity_after_first_odd", lambda: inspect(tested_again, odd_retained, double_star),
           "D360_WRONG_PARITY_BRANCH")

    p5_a_no = b"".join(record(["a", i, 0, 0]) for i in (1, 2, 3, 4, 5, 6))
    repeated = write("repeated-core-weight", p5_a_no + record(["b", 1, "R", None]))
    checked_repeated = inspect(repeated, incomplete | {"cursor": ["b", 2]}, p5)
    require(checked_repeated["summary"]["phase_b"]["modes"]["R"] == 1, "D360_FIXED_REPEAT")
    forged = write("repeated-core-mislabeled", p5_a_no + first_b)
    refuse("repeated_core_mislabeled", lambda: inspect(forged, incomplete | {"cursor": ["b", 2]}, p5),
           "D360_WRONG_REPEATED_CORE_DISPOSITION")
    refuse("early_phase_a_success", lambda: inspect(a_partial, a_provisional), "D360_WRONG_TERMINAL_CURSOR")
    refuse("late_stop_flag_required", lambda: inspect(b_done, late_stop | {"native_stop": False}),
           "D360_WRONG_INCOMPLETE_OUTCOME")
    refuse("wrong_stretched_core", lambda: inspect(a_done, a_provisional |
                                                   {"first_g1": witness | {"core": [0, 1]}}),
           "D360_WRONG_FIRST_CORE")
    refuse("strict_peak_type", lambda: inspect(b_done, b_provisional | {"peak_dp_keys": True}),
           "D360_INVALID_COMPLETED_DP_PEAK")
    refuse("peak_bound", lambda: inspect(b_done, b_provisional | {"peak_dp_keys": 17}),
           "D360_INVALID_COMPLETED_DP_PEAK")
    refuse("expired_terminal_checkpoint",
           lambda: inspect(b_done, b_provisional,
                           checkpoint=lambda: require_terminal_time(0, 90, {"cpu": 60, "wall": 90})),
           "D360_TERMINAL_WALL_LIMIT")
    for name, raw, reason in (
        ("g1_without_g2", record(["a", 1, 1, 0]), "D360_WRONG_RANK_SELECTION_FLAGS"),
        ("premature_b", a1 + first_b, "D360_TRACE_PHASE_OR_ORDINAL"),
        ("b_after_g2", a1 + a2 + first_b, "D360_POST_TERMINAL_CONTINUATION"),
        ("omitted_parity", a_no + record(["b", 1, "X", None]), "D360_WRONG_PARITY_BRANCH"),
        ("wrong_b_ordinal", a_no + second_b, "D360_TRACE_PHASE_OR_ORDINAL"),
        ("parity_on_g3", a_no + first_b + record(["b", 2, "T", 1]), "D360_WRONG_PARITY_BRANCH"),
    ):
        adverse = write(name, raw)
        refuse(name, lambda: inspect(adverse, incomplete), reason)
    for size, reason in ((512, "D360_WRONG_RANK_SELECTION_FLAGS"), (513, "D360_CORE_ROW_BYTE_LIMIT")):
        base = ["a", 1, "", 0]
        raw = record(["a", 1, "X" * (size - len(record(base))), 0])
        require(len(raw) == size, "D360_PARSER_CONTROL_BOUNDARY_BYTES")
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
            "D360_IPC_REPRODUCER_IDENTITY")

    def inspect_ipc(path, operand="ipc"):
        return validate_trace(cfg | {"operand": operand}, path,
                              {"status": "PASS", "counts": {"attempts": 0, "events": 43430},
                               "trace_bytes": path.stat().st_size, "trace_sha256": sha(path)},
                              bind_trace=True)

    checked_ipc = inspect_ipc(ipc_path)
    require(checked_ipc["lines"] == 1, "D360_IPC_REPRODUCER_NOT_VERIFIED")
    refuse("ipc_displaced_operand", lambda: inspect_ipc(ipc_path, "prefix-order"),
           "D360_CORE_RECORD_ON_FIXTURE")
    wrong = ipc | {"outcomes": [ipc["outcomes"][0] | {"mismatch_rejected": 1}, ipc["outcomes"][1]]}
    for name, raw, reason in (
        ("ipc_wrong_kind", record({"kind": "fixed-selection"}), "D360_WRONG_IPC_TRACE_KIND"),
        ("ipc_missing_record", b"", "D360_WRONG_IPC_TRACE_LENGTH"),
        ("ipc_extra_record", raw_ipc * 2, "D360_WRONG_IPC_TRACE_LENGTH"),
        ("ipc_wrong_outcome", record(wrong), "D360_WRONG_IPC_CONTROL_OUTCOME"),
    ):
        adverse = write(name, raw)
        refuse(name, lambda: inspect_ipc(adverse), reason)
    receipt = {"scope": scope, "status": "PASS", "records": records,
               "rank_partial": checked_a_partial, "rank_complete": checked_a_done,
               "normalized_partial": checked_b_partial, "normalized_first_g3": checked_b_done,
               "normalized_late_stop": checked_late_stop, "repeated_core": checked_repeated,
               "parity_skip_after_first_odd": checked_skip,
               "normalized_order_on_three_labels": expected, "valid_ipc": checked_ipc, "controls": refused}
    save(folder / "receipt.json", receipt)
    return receipt


def _fixture_checks(controller, results):
    before = set(guard.SCRATCH.iterdir())
    original_read = guard.read

    def stale(path):
        body = original_read(path)
        if path.name == "SOURCE_FREEZE.json":
            body["sources"]["worker360.py"] = "0" * 64
        return body

    initial = config("fixture", "single")
    try:
        guard.read = stale
        rejected(lambda: controller.run(initial), "STALE_SOURCES")
    finally:
        guard.read = original_read
    require(set(guard.SCRATCH.iterdir()) == before, "PREWRITE_STALE_CREATED_PATHS")
    specs = guard.fixture_specs()
    needed = {"single", "edge", "path-anti", "reverse-gap", "monotone", "uniform-exception",
              "branched-g2", "l7-odd", "odd-non-extremal", "duplicate-weight", "wrong-spectrum",
              "prefix-order", "scope", "identity", "accounting", "ipc", "memory", "node-cap",
              "interrupt", "wall"}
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
            "fixed_parser_control": parser_control}


def tests(controller):
    results = {}
    controls = ["stale_prewrite", "sticky_stop", "wrong_identity", "malformed_receipt",
                "fresh_id", "aggregate_native_io", "fixed_parser_phase_ordinals_and_boundaries"]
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
            and tuple(view.rank_permutations for view in views) == RANK_COUNTS
            and tuple(view.placements for view in views) == NORMALIZED_COUNTS
            and tuple(view.dp_keys for view in views) == DP_BOUNDS, "WRONG_SCIENCE_ROSTER")
    save(guard.SCRATCH / "DISCOVERY_START.json",
         {"release": digest, "registry": sha(guard.HERE / "REGISTRATION.json"), "originals": ids,
          "opening_outer_native": controller.first_native_sample, "initial_limits": CAMPAIGN,
          "max_core_row_bytes": MAX_CORE_ROW_BYTES, "phase_a_counts": list(RANK_COUNTS),
          "normalized_counts": list(NORMALIZED_COUNTS), "dp_key_bounds": list(DP_BOUNDS),
          "custody_reserve_per_started_case_bytes_each_direction": CUSTODY_BYTES})
    results = []
    gate = None
    try:
        for operand in ids:
            require(len(controller.booked) < len(guard.CASE_IDS), "D360_INITIAL_JOB_CEILING")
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
    require(mode in {"fixtures", "discovery"}, "UNREGISTERED_D360_ENTRY")
    guard.runtime_gate()
    native = bindings()
    with ExitStack() as stack:
        outer = outer_limits(native, stack)
        controller = Controller(native, outer, mode)
        if mode == "fixtures":
            tests(controller)
        else:
            discovery(controller)
