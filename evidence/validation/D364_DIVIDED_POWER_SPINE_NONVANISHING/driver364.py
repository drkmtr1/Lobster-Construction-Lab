"""D364 attributed controller and independent terminal custody checks."""

from contextlib import ExitStack, closing
from errno import EACCES
from itertools import permutations
from math import factorial, perm
import json
import os
import shutil
import sys
import time

import guard364 as guard
from compare364 import FLAGS
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot

GIB, MIB = 1 << 30, 1 << 20
CAMPAIGN = {"read_bytes": 32*GIB, "write_bytes": 8*GIB, "raw_bytes": GIB,
            "cpu_seconds": 28800, "wall_seconds": 43200, "attempts": 40_000_000_000,
            "events": 48_000_000_000_000}
MAX_ROW = 256
WITNESS_ROW = 64 * 1024
MAX_RESULT_BYTES = 256 * 1024
CUSTODY_BYTES = 2 * MIB
CUSTODY_CPU = .25
CUSTODY_WALL = .5
SCIENCE_TERMINAL_HEADROOM = (30, 45, 128 * MIB)
STOP_OUTCOMES = {"interrupt": "interruption", "wall": "wall"}
IPC_CONTROL_SIGNALS = ("ready-control.json", "go-control.json")
IPC_ROW_BYTES = 1024


def checked_rows(path, limit):
    def pairs(entries):
        values = {}
        for key, value in entries:
            require(key not in values, "D364_DUPLICATE_RECORD_KEY")
            values[key] = value
        return values

    def nonfinite(value):
        raise ValueError("D364_NONFINITE_RECORD " + value)

    with path.open("rb") as stream:
        while line := stream.readline(limit+1):
            require(len(line) <= limit and line.endswith(b"\n"), "D364_UNSEALED_OR_OVERSIZED_LINE")
            yield json.loads(line, object_pairs_hook=pairs, parse_constant=nonfinite), len(line)


def validate_ipc_record(item):
    require(type(item) is dict and set(item) == {"kind", "outcomes"} and
            item["kind"] == "sharing_regression" and type(item["outcomes"]) is list and
            len(item["outcomes"]) == len(IPC_CONTROL_SIGNALS), "D364_WRONG_IPC_TRACE_KIND")
    fields = {"signal", "old_read", "persistent", "valid_after_release", "mismatch_rejected"}
    for outcome, signal_name in zip(item["outcomes"], IPC_CONTROL_SIGNALS, strict=True):
        require(type(outcome) is dict and set(outcome) == fields and outcome["signal"] == signal_name and
                outcome["persistent"] == "BOUNDED_FAILURE" and outcome["valid_after_release"] is True and
                outcome["mismatch_rejected"] is True, "D364_WRONG_IPC_CONTROL_OUTCOME")
        old = outcome["old_read"]
        require(type(old) is dict and set(old) == {"exception", "errno", "winerror"} and
                old["exception"] == "PermissionError" and type(old["errno"]) is int and old["errno"] == EACCES and
                (old["winerror"] is None or type(old["winerror"]) is int and old["winerror"] in (32, 33)),
                "D364_WRONG_IPC_DENIAL")


def validate_ipc_trace(where, expected):
    with closing(checked_rows(where / "trace.jsonl", IPC_ROW_BYTES)) as rows:
        entry = next(rows, None)
        require(entry is not None and next(rows, None) is None, "D364_WRONG_IPC_TRACE_COUNT")
    item, size = entry
    validate_ipc_record(item)
    for name in IPC_CONTROL_SIGNALS:
        path = where / name
        require(path.is_file() and path.stat().st_size <= IPC_ROW_BYTES and read(path) == expected,
                "D364_IPC_CONTROL_CUSTODY")
    return item, size


def expected_fiber_count(case, n, pin):
    s, r = len(pin), len(case["core"])-len(pin)
    remaining = n-s
    total = perm(remaining, r)
    if 0 not in pin:
        total -= perm(remaining-1, r)
    quotient = 1
    for group in case["groups"]:
        quotient *= factorial(len(group["centers"]))
    require(total % quotient == 0, "D364_FIBER_QUOTIENT_INVARIANT")
    return total // quotient


def grade_mask(counts):
    return sum((x & 1) << i for i, x in enumerate(counts))


def integer_counts(values, length):
    require(type(values) is list and len(values) == length and
            all(type(x) is int and 0 <= x <= (1 << 36) for x in values), "D364_GRADE_COUNTS")


def check_fiber(row, case, pin, pin_i, local_i, n, length):
    require(type(row) is list and len(row) == 5 and row[:2] == [pin_i, local_i]
            and all(type(j) is int for j in row[:2]), "D364_CANONICAL_FIBER_ORDINAL")
    _, _, kind, core_values, counts = row
    require(type(core_values) is list and len(core_values) == len(case["core"])
            and all(type(x) is int and 0 <= x < n for x in core_values)
            and 0 in core_values and len(set(core_values)) == len(core_values), "D364_CORE_ASSIGNMENT")
    h = dict(zip(case["core"], core_values))
    require([h[v] for v in case["path"]] == list(pin), "D364_FIBER_PIN_IDENTITY")
    for group in case["groups"]:
        values = [h[v] for v in group["centers"]]
        require(values == sorted(values), "D364_NONCANONICAL_CORE")
    weights = {abs(h[u]-h[v]) for u, v in case["core_edges"]}
    repeated = len(weights) != len(case["core_edges"])
    if repeated:
        require(kind == "R" and counts is None, "D364_REJECTED_FIBER_SCOPE")
        return None
    require(kind == "F", "D364_ADMISSIBLE_FIBER_SCOPE")
    integer_counts(counts, length)
    require(sum(counts) <= factorial(length-1), "D364_INDIVIDUAL_COUNT_BOUND")
    return counts


def check_witness(row, case, verified):
    require(type(row) is dict and isinstance(row.get("labels"), dict), "D364_WITNESS_SCHEMA")
    labels = row["labels"]
    expected = {case["reversal_map"][v]: x for v, x in labels.items()}
    reverse = row.get("reversal_labels", row.get("reverse_labels"))
    require(type(reverse) is dict and reverse == expected, "D364_WITNESS_REVERSAL_TRANSPORT")
    for key, labels in (("original", labels), ("reversal", reverse)):
        target, digest = case[key], case[key+"_sha256"]
        require(verified.verify_graph(target)["graph_digest"] == digest
                and verified.verify_certificate(target, labels, digest)["valid"], "D364_INVALID_NAMED_WITNESS")


def validate_science(where, case, result, checkpoint):
    n = len(case["original"]["vertices"])
    length = n-len(case["core"])+1
    indices = {v: i for i, v in enumerate(case["core"])}
    groups = sorted(case["groups"], key=lambda row: (row["parent"], row["quota"]))
    coordinate_order = [indices[v] for group in groups for v in group["centers"]]
    seen_categories = dict.fromkeys(FLAGS, 0)
    pin_iter = iter(permutations(range(n), len(case["path"])))
    fibers = checked_rows(where / "fibers.jsonl", MAX_ROW)
    pins = placements = admissible = unjoined = events = 0
    pin_status = []
    for pin_i, (row, size) in enumerate(checked_rows(where / "trace.jsonl", MAX_ROW), 1):
        checkpoint()
        pin = next(pin_iter, None)
        require(pin is not None and type(row) is list and len(row) == 8, "D364_FRAME_SCHEMA")
        index, coords, invalid, pcount, acount, counts, mask, flags = row
        require(type(index) is int and index == pin_i and coords == list(pin)
                and all(type(x) is int for x in coords)
                and type(invalid) is bool and type(pcount) is int and type(acount) is int
                and type(mask) is int and type(flags) is int and 0 <= flags < 128,
                "D364_FRAME_IDENTITY")
        path_weights = {abs(x-y) for x, y in zip(pin, pin[1:])}
        require(invalid == (len(path_weights) != len(pin)-1)
                and pcount == expected_fiber_count(case, n, pin) and 0 <= acount <= pcount,
                "D364_FRAME_STATUS_OR_COUNT")
        integer_counts(counts, length)
        total = [0] * length
        found = 0
        odd = graded = False
        previous = ()
        events += 4200 + 40 * size
        for local_i in range(1, pcount+1):
            item = next(fibers, None)
            require(item is not None, "D364_FIBER_TRUNCATION")
            record_row, fiber_size = item
            fcounts = check_fiber(record_row, case, pin, pin_i, local_i, n, length)
            next_values = tuple(record_row[3][i] for i in coordinate_order)
            require(local_i == 1 or next_values > previous, "D364_DUPLICATE_OR_UNORDERED_FIBER")
            previous = next_values
            events += 5000 + 40 * fiber_size
            if local_i % 128 == 0:
                checkpoint()
            if fcounts is not None:
                found += 1
                odd |= bool(sum(fcounts) & 1)
                graded |= bool(grade_mask(fcounts))
                for j, value in enumerate(fcounts):
                    total[j] += value
        require(found == acount and counts == total and mask == grade_mask(total),
                "D364_AGGREGATE_ACCOUNTING_MISMATCH")
        agg_odd = bool(sum(total) & 1)
        positive = any(total)
        bits = (odd and agg_odd, odd and not agg_odd, bool(mask) and not agg_odd,
                graded and not mask, positive and not graded, not positive and not invalid)
        computed = 64 if invalid else sum(int(flag) << i for i, flag in enumerate(bits))
        require(flags == computed, "D364_OVERLAPPING_FLAGS")
        for i, flag in enumerate(FLAGS):
            seen_categories[flag] += (flags >> i) & 1
        pin_status.append((coords, mask, flags))
        pins += 1
        placements += pcount
        admissible += acount
    leftover = next(fibers, None)
    if leftover is not None:
        pin = next(pin_iter, None)
        require(result["status"] == "INCOMPLETE" and pin is not None, "D364_UNJOINED_FIBERS")
        capacity = expected_fiber_count(case, n, pin)
        previous = ()
        while leftover is not None:
            row, size = leftover
            unjoined += 1
            require(unjoined <= capacity, "D364_UNJOINED_FIBER_OVERFLOW")
            check_fiber(row, case, pin, pins+1, unjoined, n, length)
            next_values = tuple(row[3][i] for i in coordinate_order)
            require(unjoined == 1 or next_values > previous, "D364_DUPLICATE_OR_UNORDERED_FIBER")
            previous = next_values
            events += 5000 + 40 * size
            if unjoined % 128 == 0:
                checkpoint()
            leftover = next(fibers, None)
    verify = verifier()
    witnesses = witness_items = 0
    witnessed_flags = set()
    for witness, size in checked_rows(where / "witnesses.jsonl", WITNESS_ROW):
        checkpoint()
        require(type(witness) is dict and {"pin_ordinal", "pin", "flag", "aggregate_mask", "items"} <= witness.keys(),
                "D364_WITNESS_GROUP_SCHEMA")
        pin_i, flag = witness["pin_ordinal"], witness["flag"]
        require(type(pin_i) is int and 1 <= pin_i <= pins and flag in FLAGS and flag not in witnessed_flags
                and FLAGS.index(flag) < 5, "D364_WITNESS_GROUP_IDENTITY")
        coords, mask, flags = pin_status[pin_i-1]
        require(witness["pin"] == coords and witness["aggregate_mask"] == mask
                and flags & (1 << FLAGS.index(flag)), "D364_WITNESS_GROUP_ASSOCIATION")
        require(type(witness["items"]) is list and 1 <= len(witness["items"]) <= 2, "D364_WITNESS_GROUP_LIMIT")
        for item in witness["items"]:
            check_witness(item, case, verify)
            witness_items += 1
            events += 300_000
        witnessed_flags.add(flag)
        witnesses += 1
        events += 40 * size
    if result["status"] == "PROVISIONAL":
        summary = result["summary"]
        require(pins == case["pins"] == summary["pins_completed"]
                and placements == case["placements"] == summary["placements"]
                and admissible == summary["admissible"]
                and witnesses == summary["witnesses"] and seen_categories == summary["categories"],
                "D364_COMPLETE_PREFIX_REQUIRED")
        require(witnessed_flags == {flag for flag in FLAGS[:5] if seen_categories[flag]},
                "D364_MISSING_FIRST_FLAG_WITNESS")
    return {"lines": pins, "placements": placements, "admissible": admissible,
            "unjoined_fibers": unjoined, "witnesses": witnesses, "witness_items": witness_items,
            "trace_controller_events": events}


def validate_terminal(cfg, where, receipt, *, checkpoint=None):
    def noop():
        pass
    checkpoint = checkpoint or noop
    checkpoint()
    require(receipt["id"] == cfg["id"] and type(receipt["returned"]) is int and receipt["returned"] == 0
            and receipt["drain"]["job"]["active"] == 0 and receipt["drain"]["job"]["started"] == 1
            and receipt["drain"]["pids"] == [], "D364_UNSEALED_NATIVE_RESULT")
    p = where / "result.json"
    require(p.stat().st_size <= MAX_RESULT_BYTES and sha(p) == receipt["result_sha256"],
            "D364_RESULT_CUSTODY")
    result = read(p)
    require(result["id"] == cfg["id"] and result["config_sha256"] == receipt["config_sha256"]
            and read(where/"ready.json") == read(where/"go.json") == receipt["ready_identity"],
            "D364_TERMINAL_IDENTITY")
    require(set(result["counts"]) == {"attempts", "events"} and
            all(type(x) is int and 0 <= x <= cfg["limits"][k] for k, x in result["counts"].items())
            and type(result["peak_live_states"]) is int
            and 0 <= result["peak_live_states"] <= cfg["limits"]["states"], "D364_TERMINAL_COUNTERS")
    science = cfg["mode"] == "science"
    require(result["status"] in ({"PROVISIONAL", "INCOMPLETE"} if science else {"PASS", "INCOMPLETE"}),
            "D364_TERMINAL_MODE")
    if receipt["termination"] is not None or (where / "stop.request").is_file():
        require(result["status"] == "INCOMPLETE", "D364_STICKY_STOP")
    names = {"trace.jsonl", "fibers.jsonl", "witnesses.jsonl"} if science else {"trace.jsonl"}
    require(set(result["streams"]) <= names and
            set(result["streams"]) == {name for name in names if (where / name).is_file()},
            "D364_TERMINAL_STREAM_INVENTORY")
    for name, identity in result["streams"].items():
        checkpoint()
        q = where / name
        require(set(identity) == {"bytes", "sha256"} and type(identity["bytes"]) is int
                and identity["bytes"] == q.stat().st_size and sha(q) == identity["sha256"],
                "D364_TERMINAL_STREAM_CUSTODY")
    if science and set(result["streams"]) == names:
        case = next(row for row in guard.registry() if row["id"] == cfg["operand"])
        trace = validate_science(where, case, result, checkpoint)
    else:
        require(not science or result["status"] == "INCOMPLETE" and not result["streams"],
                "D364_MATERIAL_MISSING_STREAM")
        trace = {"lines": 0, "trace_controller_events": 5000}
        if cfg["mode"] == "fixture" and cfg["operand"] == "ipc":
            item, size = validate_ipc_trace(where, receipt["ready_identity"])
            trace.update(lines=1, ipc_sharing_regression=item)
            trace["trace_controller_events"] += 5000 + 40 * size
        elif not science:
            for _, size in checked_rows(where/"trace.jsonl", WITNESS_ROW):
                trace["lines"] += 1
                trace["trace_controller_events"] += 5000 + 40 * size
    trace["trace_controller_events"] += 150_000 + 6 * sum(r["bytes"] for r in result["streams"].values())
    return result, trace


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
    require(cpu + CUSTODY_CPU <= limits["cpu"], "D364_TERMINAL_CPU_LIMIT")
    require(wall + CUSTODY_WALL <= limits["wall"], "D364_TERMINAL_WALL_LIMIT")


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
                    and cfg["operand"] == guard.CASE_IDS[len(self.booked)], "D364_INITIAL_RELEASE_ORDER")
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
                args = ["-I", "-S", "-B", str(guard.HERE / "worker364.py"), str(plan), digest, str(where)]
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
                    "D364_TERMINAL_NATIVE_IO_LIMIT")
            aggregate = self.campaign_stop(pair, len(self.booked), False)
            require(aggregate is None, "D364_TERMINAL_AGGREGATE_LIMIT " + str(aggregate))

        if result_path.is_file() and result_path.stat().st_size <= MAX_RESULT_BYTES:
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



def config(mode, operand, release=None):
    limits = guard.fixture_limits(operand) if mode == "fixture" else guard.science_limits()
    return {"id": ("qual-" if mode == "fixture" else "science-")+operand,
            "mode": mode, "operand": operand, "freeze": sha(guard.HERE / "SOURCE_FREEZE.json"),
            "release": release, "limits": limits}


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


def fixed_parser():
    folder = guard.SCRATCH / "controller-parser-fixed"
    folder.mkdir(exist_ok=False)
    good, malformed, too_long = (folder / filename for filename in ("good.jsonl", "partial.jsonl", "large.jsonl"))
    for path, data in ((good, b"[1]\n[2]\n"), (malformed, b"[1]\n[2]"),
                       (too_long, b" "*MAX_ROW+b"\n")):
        with path.open("xb") as stream:
            require(stream.write(data) == len(data), "D364_PARSER_CONTROL_WRITE")
    require(list(checked_rows(good, MAX_ROW)) == [([1], 4), ([2], 4)], "D364_PARSER_CONTROL")
    rejected(lambda: list(checked_rows(malformed, MAX_ROW)), "D364_UNSEALED_OR_OVERSIZED_LINE")
    rejected(lambda: list(checked_rows(too_long, MAX_ROW)), "D364_UNSEALED_OR_OVERSIZED_LINE")
    require(grade_mask([2, 3, 6, 5]) == 10, "D364_GRADE_MASK_CONTROL")
    physical = fixed_terminal_parser(folder)
    return {"positive_rows": 2, "partial_and_large_rejected": True, "grade_mask": 10,
            "physical": physical}


def fixed_terminal_parser(root):
    """Inspect prespecified P5 pin evidence without calling either candidate method."""
    graph = {"vertices": ["p", "a", "b", "x", "y"],
             "edges": [["p", "a"], ["p", "b"], ["a", "x"], ["b", "y"]]}
    rev = {v: "rev:"+v for v in graph["vertices"]}
    reverse = {"vertices": list(rev.values()), "edges": [[rev[u], rev[v]] for u, v in graph["edges"]]}
    check = verifier()
    case = {"original": graph, "reversal": reverse, "reversal_map": rev,
            "original_sha256": check.verify_graph(graph)["graph_digest"],
            "reversal_sha256": check.verify_graph(reverse)["graph_digest"],
            "core": ["a", "b", "p"], "core_edges": [["p", "a"], ["p", "b"]],
            "path": ["p"], "groups": [{"parent": "p", "quota": 1, "centers": ["a", "b"]}],
            "pins": 5, "placements": 18}
    fibers = [[1, 1, "F", [1, 2, 0], [0, 0, 0]], [1, 2, "F", [1, 3, 0], [0, 0, 0]],
              [1, 3, "F", [1, 4, 0], [0, 0, 0]], [1, 4, "F", [2, 3, 0], [0, 0, 0]],
              [1, 5, "F", [2, 4, 0], [0, 1, 0]], [1, 6, "F", [3, 4, 0], [0, 0, 0]]]
    labels = {"p": 0, "a": 2, "b": 4, "x": 3, "y": 1}
    witness = {"pin_ordinal": 1, "pin": [0], "flag": "odd_and_aggregate_odd", "aggregate_mask": 2,
               "items": [{"labels": labels, "reversal_labels": {rev[u]: x for u, x in labels.items()}}]}
    outcome = {"status": "INCOMPLETE", "summary": {"pins_completed": 1, "placements": 6, "admissible": 6,
                                                   "witnesses": 1, "categories": {}}}
    good, wrong = root / "physical-prefix", root / "incorrect-sum"
    for path, numbers in ((good, [0, 1, 0]), (wrong, [2, 1, 0])):
        path.mkdir(exist_ok=False)
        for name, rows in (("trace.jsonl", [[1, [0], False, 6, 6, numbers, 2, 1]]),
                           ("fibers.jsonl", fibers), ("witnesses.jsonl", [witness])):
            with (path / name).open("xb") as stream:
                for row in rows:
                    data = record(row)
                    require(stream.write(data) == len(data), "D364_PARSER_CONTROL_WRITE")
    actual = validate_science(good, case, outcome, lambda: None)
    require(actual["lines"] == 1 and actual["placements"] == 6 and actual["witnesses"] == 1,
            "D364_PHYSICAL_PREFIX_CONTROL")
    rejected(lambda: validate_science(wrong, case, outcome, lambda: None), "D364_AGGREGATE_ACCOUNTING_MISMATCH")
    rejected(lambda: validate_science(good, case, outcome | {"status": "PROVISIONAL"}, lambda: None),
             "D364_COMPLETE_PREFIX_REQUIRED")
    return {"exact_prefix": actual, "incorrect_sum_rejected": True, "false_complete_rejected": True}


def tests(controller):
    specs = guard.fixture_specs()
    results = {}
    more = {}
    first = next(iter(specs))
    cfg = config("fixture", first)
    try:
        rejected(lambda: controller.run(cfg | {"freeze": "0"*64}), "CONFIG_FREEZE_MISMATCH")
        require(not controller.booked and not (guard.SCRATCH / cfg["id"]).exists(), "D364_STALE_CONFIG_PREWRITE")
        more["parser"] = fixed_parser()
        more["synthetic_native_io"] = io_regression()
        for name, spec in specs.items():
            cfg = config("fixture", name)
            result = controller.run(cfg)
            results[name] = result
            report = controller.jobs[-1]
            require(result["status"] == spec["expected"] and report["termination"] == STOP_OUTCOMES.get(name)
                    and not report["observed_cap_violation"], "D364_UNEXERCISED_FIXTURE " + name)
            if name == "node-cap":
                require(result.get("reason") == "attempts", "D364_NODE_CAP_CONTROL")
            if name == "state-cap":
                require(result.get("reason") == "states", "D364_STATE_CAP_CONTROL")
            if name == "ipc":
                ipc = report["trace_audit"]["ipc_sharing_regression"]
                first, second = ipc["outcomes"]
                rejected(lambda: validate_ipc_record(ipc | {"outcomes": [second, first]}),
                         "D364_WRONG_IPC_CONTROL_OUTCOME")
                rejected(lambda: validate_ipc_record(ipc | {"outcomes": [first | {"valid_after_release": 1}, second]}),
                         "D364_WRONG_IPC_CONTROL_OUTCOME")
                malformed = first | {"old_read": first["old_read"] | {"winerror": 5}}
                rejected(lambda: validate_ipc_record(ipc | {"outcomes": [malformed, second]}),
                         "D364_WRONG_IPC_DENIAL")
                more["ipc_record_adverse"] = ["switched_order", "non_boolean_retry", "unrelated_denial"]
        cfg = config("fixture", "identity")
        rejected(lambda: controller.run(cfg), "REUSED_JOB_ID")
        where = guard.SCRATCH / cfg["id"]
        receipt = next(row for row in controller.jobs if row["id"] == cfg["id"])
        rejected(lambda: validate_terminal(cfg, where, receipt | {"returned": 1}), "D364_UNSEALED_NATIVE_RESULT")
        rejected(lambda: validate_terminal(cfg, where, receipt | {"result_sha256": "0"*64}), "D364_RESULT_CUSTODY")
        rejected(lambda: validate_terminal(cfg, where, receipt | {"termination": "synthetic_stop"}), "D364_STICKY_STOP")
        final = controller.native.measure(controller.outer)
        more["qualified_native_io_telescope"] = aggregate_io(final, controller.jobs, controller.booked)
        status = "EXECUTED_PASS"
    except (Exception, KeyboardInterrupt) as error:
        save(guard.SCRATCH/"QUALIFICATION.json",
             {"status": "EXECUTED_FAILURE_PREFIX", "jobs": controller.jobs, "fixtures": results,
              "unvisited": [name for name in specs if name not in results], "observations": more,
              "controller_error": repr(error), "outer": controller.native.measure(controller.outer)})
        raise
    else:
        save(guard.SCRATCH/"QUALIFICATION.json",
             {"status": status, "jobs": controller.jobs, "fixtures": results,
              "observations": more, "outer": final})


def discovery(controller, digest):
    guard.runtime_gate()
    guard.check_release(digest)
    ids = list(guard.CASE_IDS)
    save(guard.SCRATCH/"DISCOVERY_START.json",
         {"release": digest, "registry": sha(guard.HERE/"REGISTRATION.json"), "originals": ids,
          "opening_outer_native": controller.first_native_sample, "initial_limits": CAMPAIGN,
          "max_frame_and_fiber_bytes": MAX_ROW,
          "custody_reserve_per_started_case_bytes_each_direction": CUSTODY_BYTES})
    results = []
    stop = None
    try:
        for operand in ids:
            cfg = config("science", operand, digest)
            result = controller.run(cfg)
            disposition = {"original": operand, "job": cfg["id"], "result": result}
            results.append(disposition)
            save(guard.SCRATCH / (cfg["id"]+"-DISPOSITION.json"), disposition)
            print(operand, result["status"], flush=True)
            if result["status"] == "INCOMPLETE_UNSEALED":
                stop = "UNSEALED_OR_INVALIDATED " + operand + " " + result["reason"]
                break
    except (Exception, KeyboardInterrupt) as error:
        stop = repr(error)
    finally:
        final = controller.native.measure(controller.outer)
        failed = controller.campaign_stop(final, len(controller.booked), False)
        account = aggregate_io(final, controller.jobs, controller.booked)
        save(guard.SCRATCH/"DISCOVERY_RESULT.json",
             {"release": digest, "jobs": controller.jobs, "rows": results,
              "stop_gate": stop or failed,
              "unvisited": [k for k in ids if "science-"+k not in controller.booked],
              "uncertain_booked": [k for k in controller.booked if k not in {r["job"] for r in results}],
              "outer": final, "outer_aggregate_io": account, "outer_cap_failure": failed,
              "booked": controller.booked, "qualifying_reruns": 0})


def main(mode, digest=None):
    require(mode in {"fixtures", "discovery"}, "UNREGISTERED_D364_ENTRY")
    guard.runtime_gate()
    if mode == "discovery":
        guard.check_release(digest)
    native = bindings()
    with ExitStack() as stack:
        outer = outer_limits(native, stack)
        controller = Controller(native, outer, mode)
        if mode == "fixtures":
            tests(controller)
        else:
            discovery(controller, digest)
