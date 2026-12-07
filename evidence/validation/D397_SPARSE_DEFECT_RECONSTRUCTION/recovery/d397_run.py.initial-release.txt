"""D397 serial Windows Job controller. Initial allocation only."""
import ctypes as ct
from ctypes import wintypes as wt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from v5_native import IO, execute, windows_call
from d397_worker import CHUNK, JOB_OPS, PROPOSAL_OPS, SEED_OPS, wire

ROOT = Path(__file__).resolve().parent.parent
CAPSULE = ROOT/"evidence"/"validation"/"D397_SPARSE_DEFECT_RECONSTRUCTION"
APP = Path(r"C:\Users\Will\Projects\Lobster-Evidence-Collector-V5")
PYTHON = APP/"windows-runtime"/"python.exe"
GIB = 1 << 30
MIB = 1 << 20
LIMITS = {"memory_bytes": GIB, "processes": 3, "cpu_ms": 220_000, "wall_ms": 285_000,
          "read_stop_bytes": 448*MIB, "write_stop_bytes": 896*MIB, "log_stop_bytes": 2*MIB}
BINDINGS = ("D396_ACCEPTANCE.md", "PROOFS.md", "MATH_REVIEW.md", "FROZEN.json",
            "REGISTRATION.md", "ADMISSION.md", "READINESS.md", "CONTROLS.json")


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exclusive(path, obj):
    with path.open("xb") as stream:
        stream.write(wire(obj))


def frozen_files():
    paths = {name: CAPSULE/name for name in BINDINGS}
    paths.update({name: ROOT/"tools"/name for name in
                  ("d397_run.py", "d397_worker.py", "d397_controls.py", "v5_native.py")})
    paths.update({"engine_graph.py": APP/"engine_graph.py", "python.exe": PYTHON,
                  "python312.dll": PYTHON.parent/"python312.dll",
                  "python312.zip": PYTHON.parent/"python312.zip",
                  "python312._pth": PYTHON.parent/"python312._pth",
                  "lcl.verify": ROOT/"lcl"/"verify.py",
                  "controller_python": Path(sys.executable)})
    return {name: file_sha(path) for name, path in paths.items()}


def checked_release(release, live):
    if release.get("mode") != "D397 initial" or release.get("checkpoint") != live:
        raise ValueError("Wrong mode or stale authority")
    local = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if local != live or release.get("state_sha256") != file_sha(ROOT/"STATE.md"):
        raise ValueError("Checkout or live STATE differs")
    files = frozen_files()
    if release.get("files") != files:
        raise ValueError("Frozen source, runtime, roster, or gate drift")
    return files


class Controller:
    def __init__(self):
        kernel = ct.WinDLL("kernel32", use_last_error=True)
        self.handle = windows_call(kernel, "GetCurrentProcess", wt.HANDLE)()
        self.io = windows_call(kernel, "GetProcessIoCounters", wt.BOOL, wt.HANDLE, ct.POINTER(IO))
        self.times = windows_call(kernel, "GetProcessTimes", wt.BOOL, wt.HANDLE,
                                  *([ct.POINTER(wt.FILETIME)]*4))

    def sample(self):
        io = IO()
        if not self.io(self.handle, ct.byref(io)):
            raise ct.WinError(ct.get_last_error())
        times = [wt.FILETIME() for _ in range(4)]
        if not self.times(self.handle, *(ct.byref(t) for t in times)):
            raise ct.WinError(ct.get_last_error())
        cpu = sum((t.dwHighDateTime << 32)+t.dwLowDateTime for t in times[2:])
        return {"read_bytes": io.read_bytes, "write_bytes": io.write_bytes, "cpu_100ns": cpu}


def contained(job, out, engine_sha, *, limits=None, fixture_stop=None):
    limits = LIMITS if limits is None else limits
    out.mkdir()
    start = time.monotonic()
    controller = Controller()
    before = controller.sample()
    job_path, raw = out/"job.json", out/"raw.jsonl"
    exclusive(job_path, job)
    job_sha = file_sha(job_path)
    native_sample = {}
    peak_sampled_active = 0
    stdout, stderr = out/"stdout.txt", out/"stderr.txt"

    def stop():
        current = controller.sample()
        for field in ("read_bytes", "write_bytes"):
            threshold = limits[field.replace("_bytes", "_stop_bytes")]
            if current[field]-before[field]+native_sample[field] >= threshold:
                return "sampled combined I/O stop"
        job_cpu = native_sample["user_100ns"]+native_sample["kernel_100ns"]
        if current["cpu_100ns"]-before["cpu_100ns"]+job_cpu >= limits["cpu_ms"]*10_000:
            return "sampled combined CPU stop"
        if shutil.disk_usage(out).free < 24*GIB+64*MIB:
            return "storage floor reserve"
        if fixture_stop and fixture_stop(raw):
            return "qualification interruption"
        return None

    def observe(sample):
        nonlocal peak_sampled_active
        native_sample.update(sample)
        peak_sampled_active = max(peak_sampled_active, sample["active_processes"])

    if shutil.disk_usage(out).free < 24*GIB+64*MIB:
        raise RuntimeError("Insufficient free storage")
    result = execute([str(PYTHON), "-I", "-B", str(ROOT/"tools"/"d397_worker.py"), str(APP),
                      engine_sha, str(job_path), str(raw), job_sha],
                     limits, stdout, stderr, cwd=out, env=os.environ.copy(),
                     stop=stop, observe=observe)
    final = controller.sample()
    a = result["measured"]
    result.update(
        combined_cpu_100ns=final["cpu_100ns"]-before["cpu_100ns"]+a["user_100ns"]+a["kernel_100ns"],
        combined_read=final["read_bytes"]-before["read_bytes"]+a["read_bytes"],
        combined_write=final["write_bytes"]-before["write_bytes"]+a["write_bytes"],
        controller={key: final[key]-before[key] for key in final},
        retained_raw_bytes=raw.stat().st_size if raw.exists() else 0,
        log_bytes=stdout.stat().st_size+stderr.stat().st_size,
        combined_wall_ms=round((time.monotonic()-start)*1000), job_sha256=job_sha,
        effective_limits=limits, peak_sampled_active=peak_sampled_active
    )
    result["hard_violation"] = any((
        result["combined_cpu_100ns"] > 240_000*10_000, result["combined_wall_ms"] > 320_000,
        result["combined_read"] > 512*MIB, result["combined_write"] > GIB,
        result["log_bytes"] > 4*MIB, result["retained_raw_bytes"] > 64*MIB,
        a["active_processes"] != 0, a["peak_tree_commit"] > GIB,
        peak_sampled_active > limits["processes"]
    ))
    exclusive(out/"native.json", result)
    return result


def main():
    release_file, output = map(Path, sys.argv[1:])
    release = json.loads(release_file.read_bytes())
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"],
                                     cwd=ROOT, text=True).strip().split()
    if len(remote) != 2 or remote[1] != "refs/heads/main":
        raise RuntimeError("Unable to reconcile live main")
    files = checked_release(release, remote[0])
    freeze = json.loads((CAPSULE/"FROZEN.json").read_bytes())
    jobs = freeze["jobs"]
    counts = freeze["counts"]
    if (len(jobs), counts["deletion_logs"], counts["independent_start_slots"], counts["cut_assignment_slots"]) != (9,69,276,92816):
        raise ValueError("D397 roster differs from exact admitted scope")
    max_ops = 9*JOB_OPS+276*SEED_OPS+92816*PROPOSAL_OPS
    if max_ops > 1_200_000_000 or CHUNK > 32:
        raise ValueError("D397 operation envelope differs")
    expected = [{"reverse": r, "branch_order": b} for b in (0,-1) for r in (False,True)]
    if freeze["start_slots"] != expected:
        raise ValueError("D397 directed start ordering differs")
    if output.resolve() != (ROOT/"runs"/"d397-I").resolve():
        raise ValueError("Use the exclusive issued initial allocation directory")
    output.mkdir()
    exclusive(output/"launch.json", {"checkpoint": remote[0], "release_sha256": file_sha(release_file),
                                     "max_operations": max_ops, "job_order": [job["job"] for job in jobs]})
    completed = []
    for job in jobs:
        result = contained(job, output/job["job"], files["engine_graph.py"])
        completed.append({"job": job["job"], "native": result})
        if result["hard_violation"] or (result["exit_code"] != 0 and result["stop"] is None):
            break
    exclusive(output/"allocation.json", {"jobs": completed, "unvisited": [j["job"] for j in jobs[len(completed):]]})


if __name__ == "__main__":
    main()
