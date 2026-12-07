"""Single-queue half of the independently contained D400 mixed engineering fixture."""

from contextlib import contextmanager
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from d400_gpu import Scorer, MIB, host_memory
from d400_gpu_qual import (
    APP, CANDIDATES, WindowsTelemetry, digest_json, fixture, fixture_rows, literal_scores,
)
from d400_gpu import stock_module


@contextmanager
def prepared(app, order=128):
    """Prepare fixed operands and warm the device before the concurrent stage.

    Bind this bridge, its two sibling modules and the runtime to the shared
    native fixture before opening it. The caller controls the synchronization
    signal and must account for prewarm, active work, and final drain.
    """
    graph, positive = fixture(order)
    names = graph["names"]
    original = {"vertices": names, "spine": graph["spine"], "edges": graph["edges"]}
    labels = dict(zip(names, positive, strict=True))
    from lcl.verify import verify_certificate

    if not verify_certificate(original, labels)["valid"]:
        raise ArithmeticError("Independent unchanged checker rejected mixed fixture original")
    n, edges, _, _ = stock_module(app)._encode(graph, [labels])
    ordered = fixture_rows(n, positive, CANDIDATES)
    expected = literal_scores(n, edges, ordered, CANDIDATES)
    if expected[0] != 0:
        raise ArithmeticError("Mixed fixture oracle failed the exact named path")
    # At most one batch at a time with the already exhibited buffer count.
    batch = 4096
    with Scorer(app, n, edges, batch, buffer_ceiling=MIB) as device, WindowsTelemetry() as telemetry:
        start = telemetry.collect()
        fired = False

        def run():
            nonlocal fired
            if fired:
                raise RuntimeError("Mixed fixture queue already consumed its one frozen stream")
            fired = True
            intervals = []
            returned = bytearray()
            for at in range(0, CANDIDATES, batch):
                to = min(at + batch, CANDIDATES)
                batch_rows = ordered[at*n:to*n]
                before = time.perf_counter_ns()
                device.submit(batch_rows, to - at)
                values, profile = device.receive()
                after = time.perf_counter_ns()
                if values != expected[at:to]:
                    raise ArithmeticError("Mixed fixture GPU and independent literal scores disagree")
                returned.extend(values)
                intervals.append({"cursor": [at, to], "qpc_before_dispatch_ns": before,
                                  "qpc_after_wait_ns": after, **profile})
            if device.total_candidates != CANDIDATES or returned != expected:
                raise ArithmeticError("Mixed fixture order/digest disagreement")
            return {
                "classification": "fixed engineering only", "order": order,
                "named_original_sha256": digest_json(graph),
                "candidate_rows_sha256": hashlib.sha256(ordered).hexdigest(),
                "ordered_score_sha256": hashlib.sha256(returned).hexdigest(),
                "gpu_profiled_ns": device.device_ns, "gpu_candidates": device.total_candidates,
                "explicit_buffer_bytes": sum(device.sizes), "explicit_buffer_limit": device.bound,
                "device": device.info, "minimum_available_host_bytes": device.memory_low,
                "available_host_after": host_memory(), "intervals": intervals,
                "start_wddm": start, "finish_wddm": telemetry.collect(),
                "independent_original_and_exact_score_checks": "PASS",
            }

        yield run


def _save(path, body):
    with path.open("x", encoding="utf-8") as output:
        json.dump(body, output, sort_keys=True)
        output.write("\n")


def bindings():
    paths = {
        "d400_gpu.py": ROOT / "tools" / "d400_gpu.py",
        "d400_gpu_joint.py": Path(__file__).resolve(),
        "d400_gpu_qual.py": ROOT / "tools" / "d400_gpu_qual.py",
        "original_checker": ROOT / "lcl" / "verify.py",
        "bundled_python": APP / "windows-runtime" / "python.exe",
    }
    return {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in paths.items()}


def run(config_file: Path):
    """Prewarm, signal ready, then dispatch only after the shared Job's go."""
    config_file = config_file.resolve(strict=True)
    group = config_file.parent
    if (not group.is_relative_to((ROOT / "runs").resolve()) or not group.name.startswith("d400-")):
        raise ValueError("Mixed device fixture requires a unique D400 runs/ directory")
    config = json.loads(config_file.read_bytes())
    if config["gpu_bindings"] != bindings() or config["order"] != 128:
        raise ValueError("Mixed device source, actual checker, runtime or fixture identity is stale")
    if Path(sys.executable).resolve() != (APP / "windows-runtime" / "python.exe").resolve():
        raise ValueError("Mixed device fixture must use the verified bundled CPython")
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    process = kernel.GetCurrentProcess
    process.argtypes, process.restype = [], ct.c_void_p
    membership = kernel.IsProcessInJob
    membership.argtypes = [ct.c_void_p, ct.c_void_p, ct.POINTER(ct.c_int)]
    membership.restype = ct.c_int
    present = ct.c_int()
    if not membership(process(), None, ct.byref(present)) or not present.value:
        raise RuntimeError("Mixed device fixture requires native Job membership")
    active = (group / "go").resolve()
    if active.exists():
        raise ValueError("Mixed device fixture found a stale go signal")
    with prepared(APP, 128) as score:
        _save(group / "gpu.ready", {"pid": os.getpid(), "order": 128, "queue_batch": 4096,
                                    "qpc_ready_ns": time.perf_counter_ns(), "gpu_bindings": bindings()})
        while not active.exists():
            time.sleep(.002)  # The shared native Job bounds waiting and termination.
        _save(group / "gpu.json", score())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("provide the bound mixed fixture config file")
    run(Path(sys.argv[1]))
