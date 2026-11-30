"""Discriminate assignment time and report actual Job membership."""

from contextlib import ExitStack
import ctypes
import json
from os import getpid
from pathlib import Path
import sys

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
from research.d204_readiness_v4 import native


def observation(job):
    peak = native.job_info(job, native.EXTENDED_LIMIT, native.ExtendedLimit)
    return native.accounting(job) | native.job_pids(job) | {
        "limits": [peak.process_memory, peak.job_memory, peak.basic.active_limit],
        "peak": [peak.peak_process, peak.peak_job],
    }


if len(sys.argv) > 2:
    print("ready", flush=True)
    assert native.wait(int(sys.argv[2]), 10000)
    print("live", flush=True)
    assert native.wait(int(sys.argv[3]), 10000)
else:
    with ExitStack() as stack:
        late = sys.argv[1] == "assign"
        job = stack.enter_context(native.Owned(native.CreateJob(None, None))).handle
        cap = native.ExtendedLimit()
        cap.basic.flags = 0x0008 | 0x0100 | 0x0200 | 0x2000
        cap.basic.active_limit = 1
        cap.process_memory = cap.job_memory = 512 * 1024**2
        native.check(native.SetJob(job, native.EXTENDED_LIMIT, native.OUT(cap), ctypes.sizeof(cap)))
        before = observation(job)
        launch = {}
        native.configure_startup(stack, None if late else job, Path(sys.executable),
                                 ROOT, Path(__file__).resolve(), ["child"], launch)
        proc = launch["process"].handle
        suspended = observation(job)
        assert native.ResumeThread(launch["thread"].handle) == 1
        assert native.read(launch["source"].handle, 7).strip() == b"ready"
        if late:
            assign = native.api("AssignProcessToJobObject", native.BOOL, native.HANDLE, native.HANDLE)
            native.check(assign(job, proc))
        assert native.in_job(proc, job)
        native.check(native.SetEvent(launch["gates"][0].handle))
        assert native.read(launch["source"].handle, 6).strip() == b"live"
        live = observation(job)
        native.check(native.SetEvent(launch["gates"][1].handle))
        assert native.wait(proc, 4000) and native.exit_code(proc) == 0
        print(json.dumps({"mode": sys.argv[1], "parent": getpid(), "child": launch["pid"],
                          "before": before, "suspended": suspended, "live": live,
                          "after": observation(job)}))
