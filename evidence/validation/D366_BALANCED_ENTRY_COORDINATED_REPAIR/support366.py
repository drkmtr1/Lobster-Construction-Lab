"""Single-process Windows containment, observed meter and compact custody codec."""
import ctypes as ct
from ctypes.wintypes import BOOL, DWORD, HANDLE
import json
from pathlib import Path
import shutil
import struct
import time

MIB = 1 << 20
GIB = 1 << 30
CAPS = {
    "arm": {"candidates": 500_000, "edges": 20_000_000, "expansions": 64,
            "cpu": 150, "wall": 225, "raw": 32*MIB},
    "original": {"candidates": 2_000_000, "edges": 80_000_000, "expansions": 256,
                 "cpu": 600, "wall": 900, "raw": 128*MIB, "read": 512*MIB, "write": 512*MIB},
}
# parent, kind, four vertex indices (255 sentinel), S/P/B/kappa, disposition.
RECORD = struct.Struct("<H5B4iB")
READ_HEADROOM = 4*MIB
WRITE_HEADROOM = 4*MIB
OUTPUT_HEADROOM = 1*MIB


class LimitReached(Exception):
    pass


class BasicLimit(ct.Structure):
    _fields_ = [
        ("process_time", ct.c_longlong), ("job_time", ct.c_longlong), ("flags", DWORD),
        ("minimum_set", ct.c_size_t), ("maximum_set", ct.c_size_t), ("active_limit", DWORD),
        ("affinity", ct.c_size_t), ("priority", DWORD), ("scheduling", DWORD),
    ]


class IOCounters(ct.Structure):
    _fields_ = [(name, ct.c_ulonglong) for name in (
        "read_count", "write_count", "other_count", "read_bytes", "write_bytes", "other_bytes")]


class ExtendedLimit(ct.Structure):
    _fields_ = [
        ("basic", BasicLimit), ("io", IOCounters), ("process_limit", ct.c_size_t),
        ("job_limit", ct.c_size_t), ("peak_process_commit", ct.c_size_t), ("peak_job_commit", ct.c_size_t),
    ]


class ProcessFiles(ct.Structure):
    _fields_ = [("low", DWORD), ("high", DWORD)]

    def ticks(self):
        return self.low + (self.high << 32)


class Native:
    def __init__(self):
        self.k = ct.WinDLL("kernel32", use_last_error=True)
        self.k.CreateJobObjectW.argtypes = (ct.c_void_p, ct.c_wchar_p)
        self.k.CreateJobObjectW.restype = HANDLE
        self.k.GetCurrentProcess.argtypes = ()
        self.k.GetCurrentProcess.restype = HANDLE
        self.k.SetInformationJobObject.argtypes = (HANDLE, DWORD, ct.c_void_p, DWORD)
        self.k.SetInformationJobObject.restype = BOOL
        self.k.AssignProcessToJobObject.argtypes = (HANDLE, HANDLE)
        self.k.AssignProcessToJobObject.restype = BOOL
        self.k.QueryInformationJobObject.argtypes = (HANDLE, DWORD, ct.c_void_p, DWORD, ct.c_void_p)
        self.k.QueryInformationJobObject.restype = BOOL
        self.k.GetProcessIoCounters.argtypes = (HANDLE, ct.POINTER(IOCounters))
        self.k.GetProcessIoCounters.restype = BOOL
        self.k.GetProcessTimes.argtypes = (HANDLE,) + (ct.POINTER(ProcessFiles),)*4
        self.k.GetProcessTimes.restype = BOOL
        self.proc = self.k.GetCurrentProcess()
        self.job = self.k.CreateJobObjectW(None, None)
        self.limit = ExtendedLimit()
        self.limit.basic.flags = 0x100 | 0x8  # process memory and active process limit
        self.limit.basic.active_limit = 1
        self.limit.process_limit = GIB
        if not self.job or not self.k.SetInformationJobObject(
                self.job, 9, ct.byref(self.limit), ct.sizeof(self.limit)):
            raise ct.WinError(ct.get_last_error())
        if not self.k.AssignProcessToJobObject(self.job, self.proc):
            raise ct.WinError(ct.get_last_error())
        self.confirm()

    def confirm(self):
        if not self.k.QueryInformationJobObject(self.job, 9, ct.byref(self.limit),
                                                ct.sizeof(self.limit), None):
            raise ct.WinError(ct.get_last_error())
        if (self.limit.basic.flags & 0x108 != 0x108
                or self.limit.process_limit != GIB or self.limit.basic.active_limit != 1):
            raise RuntimeError("Could not prove one-process native containment")

    def sample(self):
        io = IOCounters()
        if not self.k.GetProcessIoCounters(self.proc, ct.byref(io)):
            raise ct.WinError(ct.get_last_error())
        times = tuple(ProcessFiles() for _ in range(4))
        if not self.k.GetProcessTimes(self.proc, *(ct.byref(x) for x in times)):
            raise ct.WinError(ct.get_last_error())
        self.confirm()
        return {"read": io.read_bytes, "write": io.write_bytes,
                "cpu": (times[2].ticks() + times[3].ticks()) / 10_000_000,
                "wall": time.perf_counter(), "peak_commit": self.limit.peak_process_commit,
                "memory_limit": self.limit.process_limit, "active_process_limit": self.limit.basic.active_limit}


class Meter:
    def __init__(self, native, root, caps=CAPS):
        self.native = native
        self.root = root
        self.caps = caps
        self.start = native.sample()
        self.arm_start = None
        self.totals = {}
        self.arm = None
        self.next_check = 0

    def begin(self, arm):
        if self.arm is not None or arm in self.totals:
            raise RuntimeError("Arm identity already live or spent")
        self.arm = arm
        self.arm_start = self.native.sample()
        self.totals[arm] = {key: 0 for key in ("candidates", "edges", "expansions", "raw")}
        self.next_check = 0
        self.check(safety=True)

    def charge(self, candidates=0, edges=0, expansions=0, raw=0):
        if self.arm is None:
            raise RuntimeError("Meter has no live arm")
        values = self.totals[self.arm]
        for key, increment in (("candidates", candidates), ("edges", edges),
                               ("expansions", expansions), ("raw", raw)):
            proposed = values[key] + increment
            total = proposed + sum(r[key] for k, r in self.totals.items() if k != self.arm)
            limit = self.caps["arm"][key] - (OUTPUT_HEADROOM if key == "raw" else 0)
            if proposed > limit or total > self.caps["original"][key]:
                raise LimitReached(f"{self.arm}:{key}")
        if values["candidates"] + candidates >= self.next_check or expansions:
            self.check(safety=(self.next_check % 4096 == 0 or bool(expansions)))
            self.next_check = values["candidates"] + candidates + 64
        values["candidates"] += candidates
        values["edges"] += edges
        values["expansions"] += expansions
        values["raw"] += raw

    def peek(self):
        return dict(self.totals[self.arm])

    def check(self, safety=False):
        sample = self.native.sample()
        for key in ("cpu", "wall"):
            # Leave time for closing streams, including an interruption receipt.
            if sample[key] - self.arm_start[key] >= self.caps["arm"][key] - 1:
                raise LimitReached(f"{self.arm}:{key}")
            if sample[key] - self.start[key] >= self.caps["original"][key] - 1:
                raise LimitReached(f"original:{key}")
        # Absolute process I/O conservatively includes runtime init and freeze checks.
        for key, reserve in (("read", READ_HEADROOM), ("write", WRITE_HEADROOM)):
            if sample[key] >= self.caps["original"][key] - reserve:
                raise LimitReached(f"original:{key}")
        if safety and shutil.disk_usage(self.root).free < 32*GIB:
            raise LimitReached("disk floor")
        return sample

    def finish(self):
        end = self.native.sample()
        counts = dict(self.totals[self.arm])
        counts.update(cpu=end["cpu"] - self.arm_start["cpu"],
                      wall=end["wall"] - self.arm_start["wall"],
                      native_read=end["read"] - self.arm_start["read"],
                      native_write=end["write"] - self.arm_start["write"],
                      peak_commit=end["peak_commit"])
        arm = self.arm
        self.arm = None
        return arm, counts


class Sink:
    def __init__(self, directory, name, meter):
        self.meter = meter
        self.directory = Path(directory)
        self.name = name
        self.bin = (self.directory / f"{name}.bin").open("xb")
        self.events = (self.directory / f"{name}.jsonl").open("xb")
        self.records = 0

    def candidate(self, parent, move, S, P, B, kappa, disposition):
        k, *indices = move
        data = RECORD.pack(parent, k, *(indices + [255]*(4-len(indices))),
                           S, P, B, kappa, disposition)
        self.meter.charge(raw=len(data))
        self.bin.write(data)
        self.records += 1

    def event(self, document):
        data = (json.dumps(document, separators=(",", ":"), sort_keys=True) + "\n").encode()
        self.meter.charge(raw=len(data))
        self.events.write(data)

    def close(self):
        self.bin.close()
        self.events.close()
