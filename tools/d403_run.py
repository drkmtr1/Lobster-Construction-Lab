"""D403 native Job wrapper. No V5 engine is loaded."""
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d403_signed import ROOT, require, wire
from v5_native import IO, execute, windows_call

MIB, GIB = 1 << 20, 1 << 30
BASE = dict(memory_bytes=GIB, processes=2, cpu_ms=880_000, wall_ms=1_760_000,
            read_stop_bytes=1_920*MIB, write_stop_bytes=224*MIB, log_stop_bytes=MIB,
            controller_commit_stop_bytes=256*MIB)
PACKET = ROOT / "evidence" / "validation" / "D403_RETAINED_SIGNED_RESCUE"
SOURCE = ("tools/d403_signed.py", "tools/d403_worker.py", "tools/d403_run.py", "tools/d403_freeze.py",
          "tools/d403_controls.py", "tools/v5_native.py", "tools/a7_cps_math.py",
          "lcl/__init__.py", "lcl/verify.py", "lcl/model.py")
DOCUMENTS = ("D402_ACCEPTANCE.md", "D403_ISSUED_PACKET.txt", "DECISION.md", "FROZEN_PUBLIC.json",
             "MATH_SCOPE.md", "CONTROLS.json", "READINESS.md", "ADMISSION.md")


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def runtime_files():
    p = Path(sys.executable).resolve()
    dll = p.parent / f"python{sys.version_info.major}{sys.version_info.minor}.dll"
    paths = [p, dll]
    for package in ("encodings/__init__.py", "json/__init__.py", "hashlib.py", "ctypes/__init__.py"):
        paths.append(p.parent / "Lib" / package)
    return paths


def file_identities():
    paths = [ROOT / n for n in SOURCE] + [PACKET / n for n in DOCUMENTS] + runtime_files()
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             "runtime/" + p.relative_to(Path(sys.executable).resolve().parent).as_posix()): sha(p) for p in paths}


def check_release(receipt, live, roster, out):
    local = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    require(live == local == receipt["main"] and receipt["allocation"] == "I", "Stale or unauthorized release")
    require(not subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT), "Dirty release checkout")
    require(receipt["sources"] == file_identities() and receipt["roster_sha256"] == sha(roster) and
            receipt["output"] == str(out), "Frozen roster, output, runtime, or source drift")
    require(not out.exists(), "Allocation has an existing output")


class Memory(ct.Structure):
    _fields_ = [("size", wt.DWORD), ("faults", wt.DWORD)] + [
        (name, ct.c_size_t) for name in ("peak_ws", "ws", "peak_paged", "paged", "peak_nonpaged",
                                       "nonpaged", "pagefile", "peak_pagefile", "private")]


class Controller:
    def __init__(self):
        k = ct.WinDLL("kernel32", use_last_error=True)
        self.handle = windows_call(k, "GetCurrentProcess", wt.HANDLE)()
        self.io = windows_call(k, "GetProcessIoCounters", wt.BOOL, wt.HANDLE, ct.POINTER(IO))
        self.times = windows_call(k, "GetProcessTimes", wt.BOOL, wt.HANDLE, *([ct.POINTER(wt.FILETIME)]*4))
        self.memory = windows_call(ct.WinDLL("psapi", use_last_error=True), "GetProcessMemoryInfo",
                                   wt.BOOL, wt.HANDLE, ct.POINTER(Memory), wt.DWORD)

    def read(self):
        io = IO()
        t = [wt.FILETIME() for _ in range(4)]
        m = Memory()
        m.size = ct.sizeof(m)
        if (not self.io(self.handle, ct.byref(io)) or not self.times(self.handle, *(ct.byref(x) for x in t))
                or not self.memory(self.handle, ct.byref(m), m.size)):
            raise ct.WinError(ct.get_last_error())
        return dict(read=io.read_bytes, write=io.write_bytes,
                    cpu_100ns=sum((x.dwHighDateTime << 32) + x.dwLowDateTime for x in t[2:]),
                    peak_commit=m.peak_pagefile)


def launch(mode, roster, out, *, limits=None, force_stop=False, pause=False):
    roster, out = roster.resolve(), out.resolve()
    require(out.is_relative_to(ROOT / "runs"), "Output must be a fresh local run directory")
    require(shutil.disk_usage(out.parent).free > 24*GIB + 256*MIB, "Storage headroom required")
    limits = BASE if limits is None else limits
    ctr = Controller()
    before = ctr.read()
    out.mkdir()
    (out / "roster.sha256").write_text(sha(roster), encoding="ascii")
    if pause:
        (out / "pause").touch(exist_ok=False)
    native = {}
    progress = out / "progress.jsonl"
    offset = 0
    active = None
    peak_sampled_active = 0

    def observe(sample):
        nonlocal peak_sampled_active
        native.update(sample)
        peak_sampled_active = max(peak_sampled_active, sample["active_processes"])

    def stop():
        nonlocal offset, active
        if progress.exists():
            # Only complete lines enter the native watchdog's cursor.
            with progress.open("rb") as f:
                f.seek(offset)
                data = f.read(16384)
            if (end := data.rfind(b"\n")) >= 0:
                for raw in data[:end+1].splitlines():
                    row = json.loads(raw)
                    if row["event"] == "begin":
                        active = row
                    elif row["event"] in ("end", "incomplete", "allocation"):
                        active = None
                offset += end + 1
        now = ctr.read()
        if now["peak_commit"] >= limits["controller_commit_stop_bytes"]:
            return "controller commit guard"
        cpu = native["user_100ns"] + native["kernel_100ns"]
        if now["cpu_100ns"]-before["cpu_100ns"]+cpu >= limits["cpu_ms"]*10000:
            return "combined CPU guard"
        if (now["read"]-before["read"]+native["read_bytes"] >= limits["read_stop_bytes"] or
                now["write"]-before["write"]+native["write_bytes"] >= limits["write_stop_bytes"]):
            return "combined native I/O guard"
        if shutil.disk_usage(out).free <= 24*GIB + 16*MIB:
            return "storage floor guard"
        if active and (time.monotonic()-active["wall0"] >= 292 or cpu/1e7-active["cpu0"] >= 116):
            return "context watchdog guard"
        if force_stop and (out / "stop-prefix").exists():
            return "disposable forced stop"
        return None

    result = execute([sys.executable, "-I", "-B", str(ROOT/"tools"/"d403_worker.py"), mode,
                      str(roster), str(out), sha(roster)], limits, out/"stdout.txt", out/"stderr.txt",
                     cwd=out, env=os.environ.copy(), stop=stop, observe=observe)
    end = ctr.read()
    child = result["measured"]
    combined = dict(read=end["read"]-before["read"]+child["read_bytes"],
                    write=end["write"]-before["write"]+child["write_bytes"],
                    cpu_100ns=end["cpu_100ns"]-before["cpu_100ns"]+
                    child["user_100ns"]+child["kernel_100ns"])
    evidence = sum(p.stat().st_size for p in out.iterdir() if p.is_file())
    result.update(combined=combined, evidence_bytes=evidence, limits=limits,
                  controller={k: end[k]-before[k] for k in ("read", "write", "cpu_100ns")},
                  controller_peak_commit=end["peak_commit"],
                  combined_commit_upper=child["peak_tree_commit"] + end["peak_commit"],
                  peak_sampled_active=peak_sampled_active,
                  context_cursor=active["context"] if active else None)
    result["within_packet"] = (
        combined["read"] <= 2*GIB and combined["write"] <= 256*MIB and
        combined["cpu_100ns"] <= 900 * 10_000_000 and result["wall_ms"] <= 1_800_000 and
        evidence <= 256*MIB and child["peak_tree_commit"] <= GIB and result["combined_commit_upper"] <= 10*GIB and
        child["total_processes"] >= 1 and peak_sampled_active <= limits["processes"] and
        child["active_processes"] == 0)
    with (out / "native.json").open("xb") as f:
        f.write(wire(result))
    return result


def main():
    receipt_path, roster, out = (Path(a).resolve() for a in sys.argv[1:])
    live = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"],
                                   cwd=ROOT, text=True).strip().split()
    require(len(live) == 2 and live[1] == "refs/heads/main", "Live checkpoint unavailable")
    check_release(json.loads(receipt_path.read_bytes()), live[0], roster, out)
    result = launch("initial", roster, out)
    print(json.dumps(result))
    if not result["within_packet"] or (result["exit_code"] and result["stop"] is None):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

