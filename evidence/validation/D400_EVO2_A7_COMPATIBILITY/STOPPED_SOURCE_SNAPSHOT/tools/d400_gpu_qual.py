"""D400 disposable fixed score and V5 repair engineering fixtures.

Use the bundled Windows CPython under the native Job handshake. No database or
research roster is loaded. Each order/batch pair has one predeclared fixture.
"""

import argparse
from collections import Counter
from contextlib import contextmanager
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
APP = Path(r"C:\Users\Will\Projects\Lobster-Evidence-Collector-V5")
ORDERS = (12, 48, 96, 128)
BATCHES = (64, 512, 4096)
SEED = 20261207400
CANDIDATES = 32768


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest_json(data):
    return sha(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


def parent_setup(repo):
    sys.path[:0] = [str(repo), str(repo / "tools")]


def fixture(order):
    names = [f"d400-gpu-fixed-path-{order}-{i}" for i in range(order)]
    edges = [[u, v] for u, v in zip(names[:-1], names[1:], strict=True)]
    graph = {"names": names, "edges": edges, "spine": names}
    path_labels = [i // 2 if i % 2 == 0 else order - 1 - i // 2 for i in range(order)]
    return graph, bytes(path_labels)


def literal_scores(order, edges, rows, count):
    """Independent rank-interval-free difference oracle on packed fixture data."""
    pairs = tuple(zip(edges[::2], edges[1::2], strict=True))
    return bytes(
        order - 1 - len({abs(rows[offset + u] - rows[offset + v]) for u, v in pairs})
        for offset in range(0, order * count, order)
    )


def fixture_rows(order, path_labels, count):
    rng = random.Random(SEED + order)
    # Include exact graceful and concentrated low-difference cases, both signs,
    # and 63/64/127 crossings when those ranks exist on the declared graph.
    rows = [path_labels, bytes(reversed(path_labels)), bytes(range(order)), bytes(reversed(range(order)))]
    for _ in range(count - len(rows)):
        rows.append(bytes(rng.sample(range(order), order)))
    return b"".join(rows)


@contextmanager
def active_scorer(stock, scorer, stats):
    original = stock.score_candidates

    def checked(graph, candidates, gpu=False, **kwargs):
        if gpu is not True:
            raise ValueError("Affected stock repair unexpectedly disabled the device")
        n, edges, rows, count = stock._encode(graph, candidates)
        if (n, edges) != (scorer.order, scorer.edges):
            raise ValueError("Stock repair accessed another physical original")
        stats["score_batches"] += 1
        stats["candidates"] += count
        stats["proposal_order"].update(rows)
        scorer.submit(rows, count)
        exact = literal_scores(n, edges, rows, count)
        values, measured = scorer.receive()
        if values != exact:
            raise ArithmeticError("GPU repair and independent literal difference counts disagree")
        stats["profile"].append(measured)
        return list(values), {"backend": "OpenCL", **measured}

    prev = sys.modules.get("opencl_service")
    sys.modules["opencl_service"] = stock
    stock.score_candidates = checked
    try:
        yield
    finally:
        stock.score_candidates = original
        if prev is None:
            del sys.modules["opencl_service"]
        else:
            sys.modules["opencl_service"] = prev


def repair_control(app, graph, full, order, edges, stock, checked):
    from d400_gpu import Scorer, MIB
    import engine_search

    # Disrupt one known named graceful path. The fixture explores a fixed
    # finite move cursor from this exact independent rank vector.
    names = graph["names"]
    seed = dict(zip(names, full, strict=True))
    a, b = names[0], names[1]
    seed[a], seed[b] = seed[b], seed[a]
    opts = dict(depth=2, beam=2, per_family=32, batch=512)
    measured_cap = 2 * 2 * 32 * 3  # a conservative finite upper bound for these options
    one = engine_search.repair_step(graph, seed, None, measured_cap, opts)
    stats = {"score_batches": 0, "candidates": 0, "proposal_order": hashlib.sha256(), "profile": []}
    with Scorer(app, order, edges, 512, buffer_ceiling=MIB) as scorer:
        with active_scorer(stock, scorer, stats):
            enhanced = engine_search.repair_step(graph, seed, None, measured_cap, {**opts, "gpu": True})
    if enhanced != one or stats["candidates"] != enhanced["spent"] or not stats["candidates"]:
        raise AssertionError("V5 CPU/GPU repair cursor, events or charge disagree")
    hits = 0
    for hit in enhanced["events"]:
        if hit["graceful"]:
            checked(hit["labels"])
            hits += 1
    return {"support_cap": measured_cap, "cpu_and_radeon_exact_states_equal": True,
            "completed": enhanced["done"], "visited": stats["candidates"], "score_batches": stats["score_batches"],
            "proposal_order_sha256": stats["proposal_order"].hexdigest(),
            "terminal_identity": digest_json(enhanced),
            "independently_checked_original_positives": hits, "profiling": stats["profile"]}


class FmtValue(ct.Structure):
    _fields_ = [("status", ct.c_uint32), ("value", ct.c_double)]


class FmtItem(ct.Structure):
    _fields_ = [("name", ct.c_wchar_p), ("value", FmtValue)]


COUNTERS = {
    "gpu_process_utilization_percent": r"\GPU Engine(*)\Utilization Percentage",
    "gpu_process_shared_bytes": r"\GPU Process Memory(*)\Shared Usage",
    "gpu_process_dedicated_bytes": r"\GPU Process Memory(*)\Dedicated Usage",
    "gpu_process_committed_bytes": r"\GPU Process Memory(*)\Total Committed",
    "thermal_zone_temperature_raw": r"\Thermal Zone Information(*)\High Precision Temperature",
    "thermal_zone_throttle_reasons": r"\Thermal Zone Information(*)\Throttle Reasons",
}


class WindowsTelemetry:
    """Read process-local WDDM and system thermal counters where exposed."""

    def __init__(self):
        self.query = ct.c_void_p()
        self.handles, self.unavailable = {}, {}
        self.pid_prefix = f"pid_{os.getpid()}_"
        pdh = ct.WinDLL("pdh")
        for name, args in (
            ("PdhOpenQueryW", [ct.c_wchar_p, ct.c_size_t, ct.POINTER(ct.c_void_p)]),
            ("PdhAddEnglishCounterW", [ct.c_void_p, ct.c_wchar_p, ct.c_size_t, ct.POINTER(ct.c_void_p)]),
            ("PdhCollectQueryData", [ct.c_void_p]),
            ("PdhGetFormattedCounterArrayW", [ct.c_void_p, ct.c_uint32, ct.POINTER(ct.c_uint32),
                                              ct.POINTER(ct.c_uint32), ct.c_void_p]),
            ("PdhCloseQuery", [ct.c_void_p]),
        ):
            fn = getattr(pdh, name)
            fn.restype, fn.argtypes = ct.c_uint32, args
            setattr(self, name, fn)
        status = self.PdhOpenQueryW(None, 0, ct.byref(self.query))
        if status:
            self.unavailable["query"] = f"{status:#010x}"
            return
        for metric, path in COUNTERS.items():
            h = ct.c_void_p()
            status = self.PdhAddEnglishCounterW(self.query, path, 0, ct.byref(h))
            if status:
                self.unavailable[metric] = f"{status:#010x}"
            else:
                self.handles[metric] = h

    def collect(self):
        if not self.query:
            return {"unavailable": dict(self.unavailable)}
        status = self.PdhCollectQueryData(self.query)
        if status:
            return {"unavailable": {"collect": f"{status:#010x}", **self.unavailable}}
        samples = {}
        missing = dict(self.unavailable)
        for name, handle in self.handles.items():
            size, count = ct.c_uint32(), ct.c_uint32()
            status = self.PdhGetFormattedCounterArrayW(handle, 0x200, ct.byref(size), ct.byref(count), None)
            if status != 0x800007D2 or not 0 < size.value <= 4 * 1024**2:
                missing[name] = f"{status:#010x}"
                continue
            buf = ct.create_string_buffer(size.value)
            status = self.PdhGetFormattedCounterArrayW(handle, 0x200, ct.byref(size), ct.byref(count), buf)
            if status:
                missing[name] = f"{status:#010x}"
                continue
            entries = ct.cast(buf, ct.POINTER(FmtItem))
            values = {row.name: row.value.value for row in entries[:count.value]
                      if row.value.status in (0, 1) and row.name is not None
                      and (not name.startswith("gpu_") or row.name.startswith(self.pid_prefix))}
            if values:
                samples[name] = values
            else:
                missing[name] = "no attributable counter instance"
        return {"samples": samples, "unavailable": missing}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if self.query:
            self.PdhCloseQuery(self.query)


def run_order(app, order, count, batch_menu, repair):
    from d400_gpu import Scorer, MIB, stock_module, host_memory
    from lcl.verify import verify_certificate

    stock = stock_module(app)
    graph, path_labels = fixture(order)
    labels = dict(zip(graph["names"], path_labels, strict=True))
    original = {"vertices": graph["names"], "spine": graph["spine"], "edges": graph["edges"]}

    def checked(candidate):
        if not verify_certificate(original, candidate)["valid"]:
            raise AssertionError("Unchanged LCL original-target checker rejected fixed named path")

    checked(labels)
    n, edges, packed, sanity_count = stock._encode(graph, [labels])
    if (n, packed, sanity_count) != (order, path_labels, 1):
        raise AssertionError("Installed score packing changed the fixed mathematical fixture")
    start = time.perf_counter_ns()
    rows = fixture_rows(order, path_labels, count)
    fixture_build_ns = time.perf_counter_ns() - start
    start = time.perf_counter_ns()
    baseline = bytes(stock._cpu(n, edges, rows, count))
    cpu_ns = time.perf_counter_ns() - start
    start = time.perf_counter_ns()
    exact = literal_scores(n, edges, rows, count)
    independent_cpu_ns = time.perf_counter_ns() - start
    if baseline != exact or baseline[0] != 0:
        raise ArithmeticError("CPU reference differs from the independent named-edge oracle")
    timing_keys = ("write_ns", "kernel_ns", "read_ns", "kernel_enqueue_to_start_ns",
                   "device_span_ns", "host_submit_to_receive_ns")
    scored = []
    for chunk in batch_menu:
        init_start = time.perf_counter_ns()
        with Scorer(app, n, edges, chunk, buffer_ceiling=MIB) as gpu, WindowsTelemetry() as monitor:
            start_telemetry = monitor.collect()
            init_ns = time.perf_counter_ns() - init_start
            profile = Counter()
            checked_online_ns = 0
            result = bytearray()
            start = time.perf_counter_ns()
            cursor = 0
            end = min(chunk, count)
            row_batch = rows[:n * end]
            while cursor < count:
                gpu.submit(row_batch, end - cursor)
                # Prepare the next input while this asynchronous ticket runs.
                next_end = min(end + chunk, count)
                next_rows = rows[n * end:n * next_end]
                values, timings = gpu.receive()
                profile.update({k: timings[k] for k in timing_keys})
                tick = time.perf_counter_ns()
                if values != baseline[cursor:end]:
                    raise ArithmeticError(f"CPU/device scored candidates differ at batch offset {cursor}")
                checked_online_ns += time.perf_counter_ns() - tick
                result.extend(values)
                cursor, end, row_batch = end, next_end, next_rows
            elapsed = time.perf_counter_ns() - start
            finish_telemetry = monitor.collect()
            if result != exact or gpu.total_candidates != count:
                raise ArithmeticError("GPU candidates differ from the independent exact reference")
            scored.append({"batch_limit": chunk, "batches": gpu.push_count, "candidates": count,
                           "checked_warm_wall_ns": elapsed, "rolling_comparison_ns": checked_online_ns,
                           "init_ns": init_ns, "timing_totals": dict(profile),
                           "scores_sha256": sha(result), "source": "direct actual Radeon",
                           "device": gpu.info, "explicit_buffer_bytes": sum(gpu.sizes),
                           "explicit_buffer_limit": gpu.bound, "available_host_min_bytes": gpu.memory_low,
                           "windows_at_start": start_telemetry, "windows_at_end": finish_telemetry})
    stock.connect_worker(None, {"reason": "fixed fixture service loss"})
    values, fallback = stock.score_candidates(graph, [labels], gpu=True)
    expected_reason = "fixed fixture service loss" if n <= 64 else "order exceeds 64"
    if values != [0] or fallback["backend"] != "CPU" or fallback["fallback"] != expected_reason:
        raise ArithmeticError("Installed fallback did not retain exact scope and reason")
    invalid = dict(labels)
    invalid[graph["names"][0]] = False
    try:
        stock.score_candidates(graph, [invalid])
    except ValueError:
        pass
    else:
        raise AssertionError("V5 accepted a Boolean score proposal")
    report = {
        "order": order, "seed": SEED + order, "fixture_named_sha256": digest_json(graph),
        "candidate_rows_sha256": sha(rows), "candidates_per_configuration": count,
        "independent_oracle_sha256": sha(exact), "stock_cpu_sha256": sha(baseline),
        "stock_cpu_wall_ns": cpu_ns, "independent_cpu_wall_ns": independent_cpu_ns,
        "prepare_fixed_fixture_wall_ns": fixture_build_ns, "radeon": scored,
        "stock_fallback_control": fallback, "independent_checker_control": "PASS",
        "available_host_after": host_memory(),
        "repair_control": repair_control(app, graph, path_labels, order, edges, stock, checked) if repair else None,
    }
    return report


def child(args):
    if sys.stdin.buffer.readline(32) != b"contained\n":
        raise RuntimeError("D400 Radeon engineering child requires native containment")
    parent_setup(ROOT)
    # The bundled interpreter is isolated. Load only the admitted installed
    # files on an explicit path, with no runtime or production DB writes.
    sys.path.insert(0, str(APP))
    from v5_release import inventory
    release = inventory(APP)
    print(json.dumps({"kind": "bindings", "runtime": sys.version, "process_id": os.getpid(),
                      "cwd": str(Path.cwd()), "source_sha256": sha(Path(__file__).read_bytes()),
                      "adapter_sha256": sha((ROOT / "tools" / "d400_gpu.py").read_bytes()),
                      "v5_release": release["manifest_sha256"],
                      "affected_release_files": {k: release["files"][k] for k in (
                          "opencl_service.py", "engine_search.py", "engine_graph.py", "windows-runtime/python.exe")},
                      "fixed_seed": SEED, "no_production_db": True}), flush=True)
    for order in args.orders:
        print(json.dumps({"kind": "fixture", **run_order(APP, order, args.count, args.batch, not args.score_only)},
                         sort_keys=True), flush=True)


def supervisor(args):
    parent_setup(ROOT)
    from d400_gpu import host_memory, MIB, GIB, MIN_HOST_AVAILABLE, HOST_DRAIN_MARGIN
    from v5_native import execute

    directory = args.out.resolve()
    support_root = (ROOT / "runs").resolve()
    if directory.parent != support_root or not directory.name.startswith("d400-gpu-"):
        raise ValueError("The disposable fixture needs a fresh d400-gpu-* output under runs/")
    directory.mkdir(exist_ok=False)
    nested_cwd = directory / "nested-worker" / "relative-path-control"
    nested_cwd.mkdir(parents=True)
    host = host_memory()

    def stop():
        if host_memory()["available_physical_bytes"] < MIN_HOST_AVAILABLE + HOST_DRAIN_MARGIN:
            return "host available memory reserve"
        return None

    if issue := stop():
        raise MemoryError(issue)
    limits = {
        "memory_bytes": min(GIB, host["available_physical_bytes"] - MIN_HOST_AVAILABLE - HOST_DRAIN_MARGIN),
        "processes": 1, "cpu_ms": 120_000, "wall_ms": 150_000,
        "read_stop_bytes": 256 * MIB, "write_stop_bytes": 256 * MIB, "log_stop_bytes": 4 * MIB,
    }
    executable = APP / "windows-runtime" / "python.exe"
    cache = directory / "vacant-bytecode-prefix"
    command = [str(executable), "-I", "-B", "-X", f"pycache_prefix={cache}", str(Path(__file__).resolve()),
               "--worker", "--count", str(args.count), "--orders", *map(str, args.orders),
               "--batch", *map(str, args.batch)]
    if args.score_only:
        command.append("--score-only")
    begin = time.time_ns()
    record = execute(command, limits, directory / "native-stdout.jsonl", directory / "native-stderr.txt",
                     cwd=nested_cwd, env=os.environ.copy(), stop=stop)
    native = {"disposition": "ENGINEERING-FIXTURE-RETURNED" if record["exit_code"] == 0 and not record["stop"]
              else "ENGINEERING-FIXTURE-HOLD", "plan": limits, "preflight_host": host, "command": command,
              "clock_interval_ns": [begin, time.time_ns()], "native": record, "classification": "support only"}
    with (directory / "native.json").open("x", encoding="utf-8") as f:
        json.dump(native, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"output": str(directory), **native}, sort_keys=True))
    return int(native["disposition"] != "ENGINEERING-FIXTURE-RETURNED")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--orders", type=int, nargs="+", choices=ORDERS, default=list(ORDERS))
    parser.add_argument("--batch", type=int, nargs="+", choices=BATCHES, default=list(BATCHES))
    parser.add_argument("--count", type=int, default=CANDIDATES)
    parser.add_argument("--score-only", action="store_true")
    args = parser.parse_args()
    if not 4 <= args.count <= CANDIDATES or len(set(args.orders)) != len(args.orders) or len(set(args.batch)) != len(args.batch):
        parser.error("Orders, batch sizes and finite count must fit the fixed engineering fixture design")
    if args.worker:
        if args.out:
            parser.error("Fixture child has no output directory option")
        child(args)
        return 0
    if not args.out:
        parser.error("Job supervisor needs an exclusive disposable output")
    return supervisor(args)


if __name__ == "__main__":
    raise SystemExit(main())
