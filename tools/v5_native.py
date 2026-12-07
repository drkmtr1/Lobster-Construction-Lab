"""Windows Job Object containment for the V5 coordinator and its descendants."""

import ctypes as ct
from ctypes import wintypes as wt
import math
import subprocess
import time


class BasicLimit(ct.Structure):
    _fields_ = [
        ("process_time", ct.c_longlong), ("job_time", ct.c_longlong), ("flags", wt.DWORD),
        ("minimum_set", ct.c_size_t), ("maximum_set", ct.c_size_t), ("active_limit", wt.DWORD),
        ("affinity", ct.c_size_t), ("priority", wt.DWORD), ("scheduling", wt.DWORD),
    ]


class IO(ct.Structure):
    _fields_ = [(name, ct.c_ulonglong) for name in (
        "reads", "writes", "other", "read_bytes", "write_bytes", "other_bytes",
    )]


class ExtendedLimit(ct.Structure):
    _fields_ = [
        ("basic", BasicLimit), ("io", IO), ("process_limit", ct.c_size_t),
        ("job_limit", ct.c_size_t), ("process_peak", ct.c_size_t), ("job_peak", ct.c_size_t),
    ]


class BasicAccounting(ct.Structure):
    _fields_ = [
        ("user", ct.c_longlong), ("kernel", ct.c_longlong),
        ("period_user", ct.c_longlong), ("period_kernel", ct.c_longlong),
        ("faults", wt.DWORD), ("total", wt.DWORD), ("active", wt.DWORD), ("terminated", wt.DWORD),
    ]


class Accounting(ct.Structure):
    _fields_ = [("basic", BasicAccounting), ("io", IO)]


def windows_call(dll, name, result, *args):
    fn = getattr(dll, name)
    fn.restype = result
    fn.argtypes = args
    return fn


class Job:
    """All processes inherit the Job. Closing its sole handle kills the tree."""

    FLAGS = 0x2000 | 0x200 | 0x100 | 0x8 | 0x4

    def __init__(self, *, memory, processes, user_cpu_ms):
        kernel = ct.WinDLL("kernel32", use_last_error=True)
        self.create = windows_call(kernel, "CreateJobObjectW", wt.HANDLE, ct.c_void_p, wt.LPCWSTR)
        self.close = windows_call(kernel, "CloseHandle", wt.BOOL, wt.HANDLE)
        self.set = windows_call(kernel, "SetInformationJobObject", wt.BOOL,
                                wt.HANDLE, wt.INT, ct.c_void_p, wt.DWORD)
        self.query = windows_call(kernel, "QueryInformationJobObject", wt.BOOL,
                                  wt.HANDLE, wt.INT, ct.c_void_p, wt.DWORD, ct.c_void_p)
        self.assign = windows_call(kernel, "AssignProcessToJobObject", wt.BOOL, wt.HANDLE, wt.HANDLE)
        self.kill = windows_call(kernel, "TerminateJobObject", wt.BOOL, wt.HANDLE, wt.UINT)
        self.handle = self.create(None, None)
        self.check(self.handle)
        limits = ExtendedLimit()
        limits.basic.job_time = user_cpu_ms * 10_000
        limits.basic.flags = self.FLAGS
        limits.basic.active_limit = processes
        limits.process_limit = limits.job_limit = memory
        try:
            self.check(self.set(self.handle, 9, ct.byref(limits), ct.sizeof(limits)))
            actual = self.info(9, ExtendedLimit)
            if (actual.basic.flags, actual.basic.active_limit, actual.basic.job_time,
                    actual.process_limit, actual.job_limit) != (
                        self.FLAGS, processes, user_cpu_ms * 10_000, memory, memory):
                raise RuntimeError("Windows did not read back the requested Job limits")
        except BaseException:
            self.close(self.handle)
            raise

    @staticmethod
    def check(value):
        if not value:
            raise ct.WinError(ct.get_last_error())

    def info(self, kind, structure):
        data = structure()
        self.check(self.query(self.handle, kind, ct.byref(data), ct.sizeof(data), None))
        return data

    def sample(self):
        a = self.info(8, Accounting)
        m = self.info(9, ExtendedLimit)
        return {
            "user_100ns": a.basic.user, "kernel_100ns": a.basic.kernel,
            "read_bytes": a.io.read_bytes, "write_bytes": a.io.write_bytes,
            "active_processes": a.basic.active, "total_processes": a.basic.total,
            "peak_process_commit": m.process_peak, "peak_tree_commit": m.job_peak,
        }

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close(self.handle)


def execute(command, limits, stdout, stderr, *, cwd, env, stop=None, observe=None, poll_seconds=0.025):
    """The child waits on stdin before importing V5 or dispatching any workers."""
    start = time.monotonic()
    reason = None
    with Job(memory=limits["memory_bytes"], processes=limits["processes"],
             user_cpu_ms=limits["cpu_ms"]) as job:
        with stdout.open("xb") as out, stderr.open("xb") as err:
            child = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.PIPE,
                                     stdout=out, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                job.check(job.assign(job.handle, int(child._handle)))
                child.stdin.write(b"contained\n")
                child.stdin.close()
                while child.poll() is None:
                    a = job.sample()
                    if observe is not None:
                        observe(a)
                    elapsed = time.monotonic() - start
                    if elapsed >= limits["wall_ms"] / 1000:
                        reason = "supervisor wall cutoff"
                    elif a["user_100ns"] + a["kernel_100ns"] >= limits["cpu_ms"] * 10_000:
                        reason = "supervisor combined CPU cutoff"
                    elif a["read_bytes"] >= limits["read_stop_bytes"] or a["write_bytes"] >= limits["write_stop_bytes"]:
                        reason = "sampled native I/O stop threshold"
                    elif stdout.stat().st_size + stderr.stat().st_size >= limits["log_stop_bytes"]:
                        reason = "sampled supervisor log stop threshold"
                    elif stop is not None:
                        reason = stop()
                    if reason:
                        job.check(job.kill(job.handle, 90))
                        break
                    time.sleep(poll_seconds)
                child.wait(timeout=15)
            except BaseException:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=15)
                raise
            finally:
                if not child.stdin.closed:
                    child.stdin.close()
            a = job.sample()
            # A native helper can still be completing teardown when the main
            # handle signals exit. Wait while the same Job limits remain active.
            settle = min(start + limits["wall_ms"] / 1000, time.monotonic() + 0.35)
            while a["active_processes"] and time.monotonic() < settle:
                time.sleep(0.025)
                a = job.sample()
            if a["active_processes"]:
                reason = reason or "descendants remained after parent exit"
                job.check(job.kill(job.handle, 90))
                deadline = time.monotonic() + 15
                while (a := job.sample())["active_processes"] and time.monotonic() < deadline:
                    time.sleep(0.025)
                if a["active_processes"]:
                    raise RuntimeError("Windows Job tree failed to drain")
            elapsed = math.ceil((time.monotonic() - start) * 1000)
            return {"exit_code": child.returncode, "stop": reason, "measured": a, "wall_ms": elapsed}
