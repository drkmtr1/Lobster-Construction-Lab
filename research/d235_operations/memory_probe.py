"""Inert working-set pressure check. Runs only inside a qualification Job."""
import ctypes as ct
from ctypes import wintypes as wt
import json
import mmap
import sys
from time import sleep


class Counters(ct.Structure):
    _fields_ = [("size", wt.DWORD), ("faults", wt.DWORD)] + [
        (name, ct.c_size_t) for name in
        ("peak", "working", "peak_paged", "paged", "peak_nonpaged", "nonpaged",
         "pagefile", "peak_pagefile", "private")
    ]


def measure():
    kernel = ct.WinDLL("kernel32.dll", use_last_error=True)
    current = kernel.GetCurrentProcess
    current.restype = wt.HANDLE
    process = current()
    get_limits = kernel.GetProcessWorkingSetSizeEx
    get_limits.argtypes = (wt.HANDLE, ct.c_void_p, ct.c_void_p, ct.c_void_p)
    limit_min, limit_max, flags = ct.c_size_t(), ct.c_size_t(), wt.DWORD()
    if not get_limits(process, ct.byref(limit_min), ct.byref(limit_max), ct.byref(flags)):
        raise ct.WinError(ct.get_last_error())
    get_counts = kernel.K32GetProcessMemoryInfo
    get_counts.argtypes = (wt.HANDLE, ct.c_void_p, wt.DWORD)
    counters = Counters()
    counters.size = ct.sizeof(counters)
    if not get_counts(process, ct.byref(counters), counters.size):
        raise ct.WinError(ct.get_last_error())
    return {"minimum_bytes": limit_min.value, "maximum_bytes": limit_max.value,
            "flags": flags.value, "peak_bytes": counters.peak, "resident_bytes": counters.working,
            "private_commit_bytes": counters.private}


def main():
    limit = int(sys.argv[1])
    if limit != 256 * 1024 * 1024:
        raise ValueError("expected frozen 256 MiB maximum")
    size = limit + 20 * 1024 * 1024
    # Dirty every page. Virtual allocation alone does not pressure the working set.
    with mmap.mmap(-1, size) as block:
        for offset in range(0, size, mmap.PAGESIZE):
            block[offset] = (offset // mmap.PAGESIZE) % 251 + 1
        result = measure()
        result["committed_bytes"] = size
        result["page_size"] = mmap.PAGESIZE
        print(json.dumps(result), flush=True)
        if result["maximum_bytes"] != limit or result["flags"] & 0xC != 0x4 or result["peak_bytes"] > limit:
            raise RuntimeError("inert worker lacks an enforced working-set maximum")
        sleep(.3)


if __name__ == "__main__":
    main()
