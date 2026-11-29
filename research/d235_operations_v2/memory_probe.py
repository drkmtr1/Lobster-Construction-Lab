"""Qualify native private commit and denial in the actual V2 launcher/worker Job."""
import ctypes as ct
from ctypes import wintypes as wt
import importlib.util
import json
from pathlib import Path
import sys
from time import sleep


def load(name, source):
    spec = importlib.util.spec_from_file_location(name, source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    ops = Path(__file__).resolve().parent
    root = ops.parent.parent
    config = json.loads((ops / "identities.json").read_bytes())
    native = load("d235_v2_inert_v9", root / config["referents"]["native"])
    native.verify_layout()
    process_limit, job_limit = map(int, sys.argv[1:3])
    if job_limit != 2 * process_limit:
        raise ValueError("expected the authorized two-member commit contract")
    current = native.CurrentProcess()
    if not native.in_job(current):
        raise RuntimeError("inert worker lacks Job membership")

    kernel = ct.WinDLL("kernel32.dll", use_last_error=True)
    allocate = kernel.VirtualAlloc
    allocate.argtypes = (ct.c_void_p, ct.c_size_t, wt.DWORD, wt.DWORD)
    allocate.restype = ct.c_void_p
    release = kernel.VirtualFree
    release.argtypes = (ct.c_void_p, ct.c_size_t, wt.DWORD)
    release.restype = wt.BOOL

    size = 16 * 1024 * 1024
    address = allocate(None, size, 0x3000, 4)
    if not address:
        raise ct.WinError(ct.get_last_error())
    try:
        ct.memset(address, 0x35, 4096)
    finally:
        if not release(address, 0, 0x8000):
            raise ct.WinError(ct.get_last_error())

    denied = process_limit + size
    ct.set_last_error(0)
    address = allocate(None, denied, 0x3000, 4)
    error = ct.get_last_error()
    if address:
        if not release(address, 0, 0x8000):
            raise ct.WinError(ct.get_last_error())
        raise RuntimeError("over-limit native private commitment unexpectedly succeeded")
    result = {"worker_pid": native.ProcessId(current), "in_a_job": True,
              "below_limit_bytes": size, "below_limit_committed_and_released": True,
              "over_limit_bytes": denied, "over_limit_result": None, "winerror": error}
    print(json.dumps(result), flush=True)
    if not error:
        raise RuntimeError("native denial returned no error")
    sleep(.35)


if __name__ == "__main__":
    main()
