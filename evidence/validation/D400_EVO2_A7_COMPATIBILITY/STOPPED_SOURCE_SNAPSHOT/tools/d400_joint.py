"""D400 one-Job CPU/Radeon contention fixture with a simultaneous release."""

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d400_cpu import (APP, CHUNK, GIB, JOBS, JOB_UNITS, REPO, RUNTIME, SEED, audit, canonical,
                      guarded_call, host_memory, identity, record, step as cpu_step, workset)
from v5_release import activate, inventory, sha


def gpu_bindings():
    from d400_gpu_joint import bindings

    return bindings()


def driver_bindings():
    return {**identity(), "d400_joint.py": sha(Path(__file__).read_bytes())}


def step(payload, options, cursor, allowance):
    group = Path(options["joint_group"])
    if options["namespace"] != "qa" or not group.is_absolute() or not group.is_relative_to(REPO / "runs"):
        raise ValueError("Mixed worker outside disposable workspace")
    go = group / "go"
    if not go.exists():
        mark = group / f"cpu-ready-{os.getpid()}.json"
        pending = mark.with_suffix(".pending")
        record(pending, {"pid": os.getpid(), "before_go_ns": time.perf_counter_ns()})
        pending.rename(mark)
        while not go.exists():
            time.sleep(.002)
    before = time.perf_counter_ns()
    charged = time.process_time_ns()
    result = cpu_step(payload, options, cursor, allowance)
    for row in result["records"]:
        row.update(cpu_started_ns=before, cpu_finished_ns=time.perf_counter_ns(),
                   step_cpu_ns=time.process_time_ns()-charged)
    return result


def child(path):
    if sys.stdin.buffer.readline(32) != b"contained\n":
        raise ValueError("Mixed fixture requires native containment")
    group = path.parent
    conf = json.loads(path.read_bytes())
    if (not group.is_relative_to(REPO / "runs") or not group.name.startswith("d400-joint-")
            or conf["bindings"] != driver_bindings() or inventory(APP) != conf["installation"]
            or conf["gpu_bindings"] != gpu_bindings() or conf["order"] != 128
            or Path(sys.executable).resolve() != RUNTIME or Path.cwd() != APP):
        raise ValueError("Mixed fixture identities or disposable scope changed")
    sys.path[:0] = [str(APP), str(REPO / "tools"), str(REPO)]
    activate(APP)
    import coordinator

    roster = workset(conf["order"], conf["jobs"], conf["units"])
    if conf["roster"] != sha(canonical(roster)):
        raise ValueError("Mixed fixture roster identity drift")
    root = group / "fixture"
    root.mkdir(exist_ok=False)
    cid, workers = conf["id"], conf["workers"]
    coordinator.create(root, dict(id=cid, seed=SEED, workers=workers, gpu=False, chunk_units=CHUNK,
                                  storage_mb=256, disk_reserve_mb=24*1024+256, joint_group=str(group),
                                  memory_mb=conf["limits"]["memory_bytes"] >> 20, wall_seconds=80,
                                  fixture_jobs=conf["jobs"], fixture_job_units=conf["units"]), roster, namespace="qa")

    # Device service and coordinator share the same inheritable Windows Job. The
    # service does not publish the CPU SQLite evidence. Only this coordinator does.
    device = subprocess.Popen(
        [str(RUNTIME), "-I", "-B", "-X", f"pycache_prefix={group/'empty-cache'}",
         str(REPO/"tools/d400_gpu_joint.py"), str(path)],
        cwd=str(APP), creationflags=subprocess.CREATE_NO_WINDOW)
    errors = []

    def release():
        deadline = time.perf_counter() + 35
        while time.perf_counter() < deadline:
            marks = sorted(group.glob("cpu-ready-*.json"))
            if len(marks) == workers and (group / "gpu.ready").is_file():
                ready = [json.loads(p.read_bytes()) for p in marks]
                if len({r["pid"] for r in ready}) != workers:
                    break
                record(group / "go", {"cpu_ready": ready, "released_ns":time.perf_counter_ns()})
                return
            if device.poll() is not None:
                break
            time.sleep(.002)
        errors.append("Mixed fixture did not reach synchronized readiness")

    thread = threading.Thread(target=release, name="d400-engineering-gate")
    thread.start()
    result = coordinator.run(root,cid,step="d400_joint:step",namespace="qa")
    thread.join()
    code = device.wait(timeout=20)
    if errors or code or not (group / "gpu.json").is_file() or result["status"] != "complete":
        raise ValueError((errors, code, result))
    record(path.with_suffix(".result.json"), result)


def selected_receipts(path, conf):
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as con:
        con.execute("PRAGMA query_only=ON")
        for (r,) in con.execute("SELECT body FROM records WHERE campaign=?", (conf["id"],)):
            yield json.loads(r)


def combined_audit(out, conf, baseline):
    root = out / "fixture"
    checked = audit(conf, root, complete=True)
    rows = sorted(selected_receipts(root/"v5.sqlite3",conf), key=lambda r:(r["slot"],r["start"]))
    ordinary_fields = ("slot","start","end","scores","candidate_sha256")
    h = hashlib.sha256()
    by_pid = {}
    for r in rows:
        h.update(canonical({k:r[k] for k in ordinary_fields}))
        by_pid.setdefault(r["worker"],[]).append((r["cpu_started_ns"],r["cpu_finished_ns"],r["step_cpu_ns"]))
    if h.hexdigest() != baseline["audit"]["ordered_score_and_identity_sha256"]:
        raise ValueError("Concurrent score/identity digest differs from the isolated CPU run")
    for moments in by_pid.values():
        pairs = sorted(moments)
        for i,(start,end,cpu_ns) in enumerate(pairs):
            if end <= start or cpu_ns < 0 or (i and pairs[i-1][1] > start):
                raise ValueError("Invalid consecutive worker timing")
    gpu = json.loads((out/"gpu.json").read_bytes())
    starts = [r["cpu_started_ns"] for r in rows]
    finishes = [r["cpu_finished_ns"] for r in rows]
    windows = [(a["qpc_before_dispatch_ns"],a["qpc_after_wait_ns"]) for a in gpu["intervals"]]
    overlaps = sum(any(s <= a < b <= f for s,f in zip(starts,finishes,strict=True)) for a,b in windows)
    nonzero_cpu_overlaps = sum(any(r["step_cpu_ns"] > 0 and r["cpu_started_ns"] <= a < b <= r["cpu_finished_ns"]
                                     for r in rows) for a,b in windows)
    if overlaps == 0:
        raise ValueError("No measured complete device request interval inside an actual CPU scoring lease")
    return dict(audit=checked, independent_baseline_sha256=h.hexdigest(), cpu_window_ns=[min(starts),max(finishes)],
                cpu_worker_step_ns=sum(r["step_cpu_ns"] for r in rows), cpu_by_pid_windows=len(by_pid),
                gpu=gpu, gpu_requests_fully_inside_cpu_lease=overlaps,
                gpu_requests_inside_nonzero_cpu_lease=nonzero_cpu_overlaps, go=json.loads((out/"go").read_bytes()))


def supervise(out, workers):
    if not out.is_relative_to(REPO/"runs") or not out.name.startswith("d400-joint-") or workers not in (8,16):
        raise ValueError("Select a predeclared mixed fixture")
    out.mkdir(exist_ok=False)
    control = out/"launch.json"
    memory = host_memory()
    if memory["available"] <= 12*GIB or shutil.disk_usage(out).free < 25*GIB:
        raise ValueError("Insufficient memory or storage reserve")
    limits = dict(processes=workers+5, memory_bytes=min(4*GIB, memory["physical"]*85//100,memory["available"]-8*GIB),
                  cpu_ms=95_000, wall_ms=90_000, read_stop_bytes=1536<<20,
                  write_stop_bytes=512<<20, log_stop_bytes=4<<20)
    roster = workset(128,JOBS,JOB_UNITS)
    conf = dict(order=128, workers=workers, jobs=JOBS, units=JOB_UNITS, id=out.name, limits=limits, gpu_bindings=gpu_bindings(),
                bindings=driver_bindings(), installation=inventory(APP), roster=sha(canonical(roster)))
    record(control,conf)
    # Reuse the same native per-job availability and termination monitoring as
    # the standalone CPU fixture, while allowing this explicit child entry.
    result = guarded_call(control,conf,child_script=Path(__file__).resolve())
    if result["native"]["exit_code"] or result["native"]["stop"] or not result["scheduler"]:
        raise RuntimeError(result)
    base = REPO/f"runs/d400-cpu-n128-w{workers}-a/receipt.json"
    census = combined_audit(out,conf,json.loads(base.read_bytes()))
    census.update(native=result["native"], controller=result["controller"], baseline=str(base.relative_to(REPO)),
                  baseline_receipt_sha256=sha(base.read_bytes()), scope="fixed disposable support only")
    record(out/"receipt.json",census)
    print(json.dumps(dict(workers=workers,native=census["native"],overlap=census["gpu_requests_fully_inside_cpu_lease"],
                          cpu_scored=JOBS*JOB_UNITS,gpu_scored=census["gpu"]["gpu_candidates"],
                          gpu_profiled_ns=census["gpu"]["gpu_profiled_ns"],path=str(out.relative_to(REPO)))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("child")
    p.add_argument("config", type=Path)
    p = sub.add_parser("joint")
    p.add_argument("workers", type=int)
    p.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.action == "child":
        child(args.config.resolve(strict=True))
    else:
        supervise(args.output.resolve(),args.workers)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
