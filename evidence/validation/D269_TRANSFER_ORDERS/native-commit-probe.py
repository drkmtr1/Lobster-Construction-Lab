"""Reproduce Job and process commitment telemetry without a scientific worker."""

from contextlib import ExitStack
import ctypes
import json
from pathlib import Path
import sys

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
from research.d204_readiness_v4 import native


class Memory(ctypes.Structure):
    _fields_ = [("size", native.DWORD), ("faults", native.DWORD)] + [
        (name, native.SIZE) for name in (
            "peak_resident", "resident", "peak_paged", "paged",
            "peak_nonpaged", "nonpaged", "commit", "peak_commit", "private")
    ]


def snapshot(job, proc):
    memory = Memory()
    memory.size = ctypes.sizeof(memory)
    api = native.api("K32GetProcessMemoryInfo", native.BOOL, native.HANDLE, native.PTR, native.DWORD)
    native.check(api(proc, native.OUT(memory), ctypes.sizeof(memory)))
    ext = native.job_info(job, native.EXTENDED_LIMIT, native.ExtendedLimit)
    return native.accounting(job) | {
        "flags": ext.basic.flags,
        "limits": [ext.process_memory, ext.job_memory, ext.basic.active_limit],
        "job_fields": [ext.peak_process, ext.peak_job],
        "process_fields": [memory.commit, memory.peak_commit, memory.private],
    }


if len(sys.argv) > 1:
    assert native.wait(int(sys.argv[2]), 10000)
    retain = bytearray(1024**2)
    print("live", flush=True)
    assert native.wait(int(sys.argv[3]), 10000)
else:
    with ExitStack() as stack:
        job = stack.enter_context(native.Owned(native.CreateJob(None, None))).handle
        cap = native.ExtendedLimit()
        cap.basic.flags = 0x0008 | 0x0100 | 0x0200 | 0x2000
        cap.basic.active_limit = 1
        cap.process_memory = cap.job_memory = 512 * 1024**2
        native.check(native.SetJob(job, native.EXTENDED_LIMIT, native.OUT(cap), ctypes.sizeof(cap)))
        launch = {}
        native.configure_startup(stack, job, Path(sys.executable), ROOT, Path(__file__).resolve(), ["child"], launch)
        proc = launch["process"].handle
        assert native.in_job(proc, job)
        assert native.ResumeThread(launch["thread"].handle) == 1
        native.check(native.SetEvent(launch["gates"][0].handle))
        assert native.read(launch["source"].handle, 5) == b"live\n" or not native.wait(proc, 0)
        live = snapshot(job, proc)
        native.check(native.SetEvent(launch["gates"][1].handle))
        assert native.wait(proc, 4000) and native.exit_code(proc) == 0
        after = snapshot(job, proc)
        print(json.dumps({"live": live, "after": after}))
