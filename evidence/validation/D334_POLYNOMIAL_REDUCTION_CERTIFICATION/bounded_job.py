"""D334 isolated native process-tree containment and receipt writer."""

from contextlib import ExitStack
from hashlib import file_digest
import json
import msvcrt
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import ctypes as ct

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research" / "d204_windows_supervisor_qualification"))
import win32 as w

GIB = 1 << 30
BASIC_AND_IO = 8
REJECTED_STATUS = 0xE3340001
LOG_JOB = re.compile(rb"\[(?:[^\d\[\]]{0,12})?(\d+)/(\d+)\]|(?:completed successfully|build failed) \((\d+) jobs\)", re.I)


class BasicAndIo(ct.Structure):
    _fields_ = [("basic", w.JobAccounting), ("io", w.IOCounts)]


def digest(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def contained(candidate, parent):
    path = Path(candidate).resolve()
    if not path.is_relative_to(parent):
        raise ValueError(f"path outside bound scratch: {path}")
    return path


def tree_size(path):
    total = 0
    pending = [path]
    while pending:
        try:
            with os.scandir(pending.pop()) as entries:
                for entry in entries:
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            pending.append(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            total += entry.stat(follow_symlinks=False).st_size
                    except FileNotFoundError:
                        continue
        except FileNotFoundError:
            continue
    return total


def configure(job, limits):
    info = w.ExtendedLimit()
    info.basic.flags = w.FLAGS | 0x100 | 0x200
    info.basic.job_user = int(limits["native_user_s"] * w.TICKS)
    info.basic.active_limit = limits["process_slots"]
    info.process_memory = limits["process_memory"]
    info.job_memory = limits["job_memory"]
    w.check(w.SetJob(job, w.EXTENDED_LIMIT, w.OUT(info), ct.sizeof(info)))
    action = w.DWORD(0)
    w.check(w.SetJob(job, w.END_OF_JOB, w.OUT(action), ct.sizeof(action)))
    actual = w.job_info(job, w.EXTENDED_LIMIT, w.ExtendedLimit)
    if (actual.basic.flags != info.basic.flags or actual.basic.job_user != info.basic.job_user
            or actual.basic.active_limit != info.basic.active_limit
            or actual.process_memory != info.process_memory or actual.job_memory != info.job_memory):
        raise RuntimeError("native limits readback mismatch")


def measure(job):
    totals = w.job_info(job, BASIC_AND_IO, BasicAndIo)
    peak = w.job_info(job, w.EXTENDED_LIMIT, w.ExtendedLimit)
    return {
        "user_ticks": totals.basic.user,
        "kernel_ticks": totals.basic.kernel,
        "started": totals.basic.lifetime,
        "active": totals.basic.active,
        "read_bytes": totals.io.read_bytes,
        "write_bytes": totals.io.write_bytes,
        "peak_process_commit": peak.peak_process,
        "peak_job_commit": peak.peak_job,
    }


def launch(stack, job, exe, args, cwd, overrides, log):
    source = stack.enter_context(open("NUL", "rb"))
    stdin = msvcrt.get_osfhandle(source.fileno())
    stdout = msvcrt.get_osfhandle(log.fileno())
    for handle in (stdin, stdout):
        os.set_handle_inheritable(handle, True)
    env = dict(os.environ)
    for key in tuple(env):
        if (key.startswith(("LEAN_", "LAKE_", "ELAN_", "MATHLIB_", "GIT_", "CURL_"))
                or key.lower() in {"http_proxy","https_proxy","all_proxy","no_proxy"}):
            del env[key]
    env.update(overrides)
    block = ct.create_unicode_buffer("\0".join(f"{k}={env[k]}" for k in sorted(env, key=str.upper)) + "\0\0")
    cmd = ct.create_unicode_buffer(subprocess.list2cmdline([str(exe), *args]))
    process = w.ProcessInfo()
    with w.attributes(job, stdin, stdout) as attrs:
        setup = w.StartupEx()
        setup.startup.length = ct.sizeof(setup)
        setup.startup.flags = 0x100
        setup.startup.stdin = stdin
        setup.startup.stdout = setup.startup.stderr = stdout
        setup.attributes = attrs
        w.check(w.CreateProcess(str(exe), cmd, None, None, True, 0x08080404, block, str(cwd),
                                w.OUT(setup), w.OUT(process)))
    proc = stack.enter_context(w.Owned(process.process))
    thread = stack.enter_context(w.Owned(process.thread))
    if not w.in_job(proc.handle, job) or not Path(w.image(proc.handle)).samefile(exe):
        raise RuntimeError("suspended child image or Job identity mismatch")
    if w.ResumeThread(thread.handle) != 1:
        raise RuntimeError("unexpected resume count")
    return proc.handle


def validate(config, scratch):
    exe = Path(config["exe"]).resolve()
    if not exe.is_file() or digest(exe) != config["exe_sha256"]:
        raise ValueError("STALE_EXECUTABLE")
    cwd = contained(config["cwd"], scratch)
    if not cwd.is_dir():
        raise ValueError("MISSING_CWD")
    for name, expected in config["identity"].items():
        if digest(contained(name, scratch)) != expected:
            raise ValueError(f"STALE_INPUT {name}")
    for name in config["vacant"]:
        if contained(name, scratch).exists():
            raise ValueError(f"STALE_OUTPUT {name}")
    if set(config["env"]) - {"PATH","TEMP","TMP","XDG_CACHE_HOME","MATHLIB_CACHE_DIR","LEAN_PATH",
                            "MATHLIB_NO_CACHE_ON_UPDATE","MATHLIB_CACHE_GET_URL","LEAN_NUM_THREADS",
                            "LEAN_ABORT_ON_PANIC","LAKE_NO_CACHE","GIT_TERMINAL_PROMPT"}:
        raise ValueError("unexpected per-process setting")
    limits = config["limits"]
    if (not 1 <= limits["process_slots"] <= 4 or not 1 <= limits["jobs"] <= 5000
            or not 0 < limits["process_memory"] <= 12*GIB or not 0 < limits["job_memory"] <= 24*GIB
            or not 0 < limits["scratch_bytes"] < 50*GIB or not 0 < limits["log_bytes"] <= GIB
            or not 0 < limits["native_user_s"] <= limits["cpu_s"]
            or not 0 < limits["wall_s"] <= 12*3600 or not 0 < limits["cpu_s"] <= 48*3600
            or not 0 < limits["read_bytes"] <= 120*GIB or not 0 < limits["write_bytes"] <= 45*GIB):
        raise ValueError("unbound native or sampled ceiling")
    return exe, cwd, limits


def monitor(job, proc, limits, logpath, scratch):
    begin = time.monotonic()
    last_disk = -1.0
    occupied = 0
    max_occupied = 0
    max_running = 0
    log_jobs = 0
    offset = 0
    tail = b""
    reason = None
    with logpath.open("rb") as stream:
        while True:
            now = time.monotonic()
            elapsed = now - begin
            metrics = measure(job)
            max_running = max(max_running, metrics["active"])
            if elapsed - last_disk > 2 or metrics["active"] == 0:
                occupied = tree_size(scratch)
                max_occupied = max(max_occupied, occupied)
                last_disk = elapsed
            size = logpath.stat().st_size
            if size > offset:
                raw = stream.read(min(size - offset, 1 << 20))
                offset += len(raw)
                chunk = tail + raw
                for match in LOG_JOB.finditer(chunk):
                    count = match.group(2) or match.group(3)
                    log_jobs = max(log_jobs, int(count))
                tail = chunk[-96:]
            checks = (
                (elapsed >= limits["wall_s"], "wall"),
                (metrics["user_ticks"]+metrics["kernel_ticks"] >= limits["cpu_s"]*w.TICKS, "cpu"),
                (metrics["read_bytes"] >= limits["read_bytes"], "read"),
                (metrics["write_bytes"] >= limits["write_bytes"], "write"),
                (metrics["started"] + log_jobs >= limits["jobs"], "jobs"),
                (occupied >= limits["scratch_bytes"], "scratch"),
                (size >= limits["log_bytes"], "log"),
                ((scratch / "stop.request").exists(), "interruption"),
            )
            reason = next((k for condition,k in checks if condition), None)
            if reason is not None and metrics["active"] > 0:
                w.check(w.TerminateJob(job, REJECTED_STATUS))
                deadline = time.monotonic() + 15
                while measure(job)["active"]:
                    if time.monotonic() >= deadline:
                        raise RuntimeError("native Job did not drain")
                    time.sleep(.1)
                break
            if metrics["active"] == 0 and offset >= size:
                break
            time.sleep(.1)
    final = measure(job)
    if final["active"] != 0 or not w.wait(proc, 1000):
        raise RuntimeError("undrained native Job")
    return {"termination":reason,"natively_drained":True,"returncode":w.exit_code(proc),
            "wall_s":round(time.monotonic()-begin,3),"native":final,
            "observed_peak_processes":max_running,"observed_peak_scratch_bytes":max_occupied,
            "observed_lake_jobs":log_jobs,"log_bytes":logpath.stat().st_size,"log_sha256":digest(logpath)}


def main():
    config_path = Path(sys.argv[1]).resolve()
    config = json.loads(config_path.read_bytes())
    scratch = contained(config["scratch"], ROOT/"runs")
    out = contained(config["output"], scratch)
    out.mkdir(exist_ok=False)
    outcome = {"config_sha256":digest(config_path),"stage":config["stage"],"state":"REJECTED"}
    begin_controller = time.process_time()
    try:
        exe,cwd,limits = validate(config,scratch)
        w.verify_layout()
        with ExitStack() as stack:
            job = stack.enter_context(w.Owned(w.CreateJob(None,None)))
            configure(job.handle,limits)
            logpath = out/"command.log"
            log = stack.enter_context(logpath.open("xb",buffering=0))
            outcome["state"] = "STARTED"
            proc = launch(stack,job.handle,exe,config["args"],cwd,config["env"],log)
            outcome.update(monitor(job.handle,proc,limits,logpath,scratch))
            outcome["state"] = ("COMPLETED" if outcome["returncode"] == 0 and not outcome["termination"]
                                else "STOPPED" if outcome["termination"] else "FAILED")
    except Exception as error:
        outcome["error"] = f"{type(error).__name__}: {error}"
    finally:
        outcome["controller_cpu_s"] = round(time.process_time()-begin_controller,4)
        (out/"receipt.json").write_text(json.dumps(outcome,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(outcome))
    return 0 if outcome["state"]=="COMPLETED" else 1


if __name__ == "__main__":
    sys.exit(main())
