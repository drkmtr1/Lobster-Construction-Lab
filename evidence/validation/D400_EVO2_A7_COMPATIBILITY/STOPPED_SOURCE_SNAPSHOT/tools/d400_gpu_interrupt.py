"""One disposable D400 hard-stop control with an uncommitted Radeon ticket."""

import argparse
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from d400_gpu import Scorer, MIB, host_memory, MIN_HOST_AVAILABLE, HOST_DRAIN_MARGIN
from d400_gpu_qual import APP, digest_json, fixture, fixture_rows, sha
from d400_gpu import stock_module
from v5_native import execute


def write_new(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, sort_keys=True, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())


def source_ids():
    names = ("d400_gpu_interrupt.py", "d400_gpu.py", "d400_gpu_qual.py", "v5_native.py")
    files = {name: ROOT / "tools" / name for name in names}
    files["bundled-python"] = APP / "windows-runtime" / "python.exe"
    return {name: sha(path.read_bytes()) for name, path in files.items()}


def worker(root):
    if sys.stdin.buffer.readline(32) != b"contained\n":
        raise RuntimeError("Interruption control requires native startup containment")
    plan = json.loads((root / "plan.json").read_bytes())
    if plan["source_sha256"] != source_ids():
        raise ValueError("Interruption control source or runtime changed")
    graph, positive = fixture(128)
    n, edges, _, _ = stock_module(APP)._encode(graph, [dict(zip(graph["names"], positive, strict=True))])
    rows = fixture_rows(n, positive, plan["units"])
    with Scorer(APP, n, edges, plan["units"], buffer_ceiling=MIB) as gpu:
        write_new(root / "reserved.json", {"slot": "fixed-single-interruption-lease",
                                         "proposals_precharged": plan["units"],
                                         "named_graph_sha256": digest_json(graph),
                                         "literal_rows_sha256": sha(rows)})
        gpu.submit(rows, plan["units"])
        write_new(root / "inflight.json", {"submitted": gpu.total_candidates,
                                           "pending_ticket": gpu.pending is not None,
                                           "explicit_device_allocation": sum(gpu.sizes),
                                           "pid": os.getpid()})
        # Intentionally leave the one asynchronous result uncommitted until
        # the native control terminates this exact group. Never use in science.
        time.sleep(plan["limits"]["wall_ms"] / 1000)
        raise AssertionError("Disposal watchdog failed to terminate the suspended fixture")


def supervise(root):
    root = root.resolve()
    if root.parent != (ROOT / "runs").resolve() or not root.name.startswith("d400-gpu-stop-"):
        raise ValueError("Choose a new disposable interrupt path under runs/d400-gpu-stop-*")
    root.mkdir(exist_ok=False)
    cwd = root / "nested"
    cwd.mkdir()
    limits = {"memory_bytes": 512*MIB, "processes": 1, "cpu_ms": 30_000, "wall_ms": 30_000,
              "read_stop_bytes": 128*MIB, "write_stop_bytes": 128*MIB, "log_stop_bytes": MIB}
    plan = {"units": 4096, "limits": limits, "source_sha256": source_ids(),
            "classification": "fixed hard-stop support only"}
    write_new(root / "plan.json", plan)
    marker = root / "inflight.json"

    def stop():
        if host_memory()["available_physical_bytes"] < MIN_HOST_AVAILABLE + HOST_DRAIN_MARGIN:
            return "host reserve"
        if marker.exists():
            try:
                receipt = json.loads(marker.read_bytes())
            except (json.JSONDecodeError, PermissionError):
                return None
            if receipt["submitted"] == plan["units"] and receipt["pending_ticket"]:
                return "D400 watchdog: precharged asynchronous device ticket not committed"
        return None

    command = [str(APP / "windows-runtime" / "python.exe"), "-I", "-B", "-X",
               f"pycache_prefix={root/'vacant-cache'}", str(Path(__file__).resolve()), "--worker", str(root)]
    native = execute(command, limits, root / "stdout.txt", root / "stderr.txt", cwd=cwd, env=os.environ.copy(),
                     stop=stop, poll_seconds=.005)
    valid = (native["exit_code"] == 90 and not native["measured"]["active_processes"]
             and native["stop"] == "D400 watchdog: precharged asynchronous device ticket not committed"
             and (root / "reserved.json").is_file() and marker.is_file())
    written = {"disposition": "PASS" if valid else "HOLD", "command": command, "native": native,
               "conservative_uncertain_proposal_debit": plan["units"],
               "scientific_units": 0, "covered_scope": "Async submission without committed result; native drain"}
    write_new(root / "native.json", written)
    print(json.dumps(written))
    return int(not valid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--worker", action="store_true")
    args = parser.parse_args()
    if args.worker:
        worker(args.root.resolve(strict=True))
        return 0
    return supervise(args.root)


if __name__ == "__main__":
    raise SystemExit(main())
