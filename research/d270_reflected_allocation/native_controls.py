"""Inert current-runtime regression of startup and admission."""

from contextlib import ExitStack
import ctypes
import json
from os import getpid
from pathlib import Path
import sys
from time import perf_counter, process_time, sleep

args = sys.argv[1:]
if args[:1] == ["child"]:
    if len(args) != 4 or args[1] != "fixed":
        raise ValueError("malformed inert child argument tail")
    _, mode, first, second = args
    wait = ctypes.windll.kernel32.WaitForSingleObject
    wait.argtypes = (ctypes.c_void_p, ctypes.c_ulong)
    wait.restype = ctypes.c_ulong
    print("ready", flush=True)
    if wait(int(first), 15_000) != 0:
        raise RuntimeError("held startup timed out")
    print(json.dumps({"mode": mode, "pid": getpid()}), flush=True)
    if wait(int(second), 15_000) != 0:
        raise RuntimeError("held admission timed out")
    print("completed", flush=True)
    sys.exit(0)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.d204_readiness_v4 import native
from research.d269_transfer_orders.run import pipe_bytes, ready


def observe(interrupt):
    wall, cpu = perf_counter(), process_time()
    with ExitStack() as held:
        job = held.enter_context(native.Owned(native.CreateJob(None,None))).handle
        cap = native.ExtendedLimit()
        cap.basic.flags = 0x0008 | 0x0100 | 0x0200 | 0x2000
        cap.basic.active_limit = 1
        cap.process_memory = cap.job_memory = 512*1024**2
        native.check(native.SetJob(job,native.EXTENDED_LIMIT,native.OUT(cap),ctypes.sizeof(cap)))
        launch = {}
        exe = Path(sys.executable).resolve()
        native.configure_startup(held,None,exe,ROOT,Path(__file__).resolve(),["child","fixed"],launch)
        proc, source = launch["process"].handle, launch["source"].handle
        assigned = False
        try:
            assert native.image(proc).casefold() == str(exe).casefold()
            assert native.ResumeThread(launch["thread"].handle) == 1
            ready(source,proc,wall)
            assert pipe_bytes(source,128)==b"" and not native.wait(proc,0)
            api = native.api("AssignProcessToJobObject",native.BOOL,native.HANDLE,native.HANDLE)
            native.check(api(job,proc))
            assigned = True
            members = native.job_pids(job)
            stats = native.job_info(job,native.EXTENDED_LIMIT,native.ExtendedLimit)
            assert members == {"reported_assigned":1,"pids":[launch["pid"]]}
            assert stats.basic.active_limit == 1 and stats.process_memory == stats.job_memory == 512*1024**2
            native.check(native.SetEvent(launch["gates"][0].handle))
            framed = b""
            while b"\n" not in framed:
                assert perf_counter()-wall < 10 and not native.wait(proc,0)
                framed += pipe_bytes(source,128-len(framed))
                if b"\n" not in framed:
                    sleep(.01)
            receipt = json.loads(framed)
            assert receipt == {"mode":"fixed","pid":launch["pid"]} and native.job_pids(job)==members
            if interrupt:
                assert not native.stop_worker(job,proc)
            else:
                native.check(native.SetEvent(launch["gates"][1].handle))
            assert native.wait(proc,4000)
            output = pipe_bytes(source,128,closed=True).strip()
            code = native.exit_code(proc)
            drained = native.job_pids(job)
            account = native.accounting(job)
            assert (code!=0 and not output) if interrupt else (code==0 and output==b"completed")
            assert drained=={"reported_assigned":0,"pids":[]} and account["lifetime"]==1 and account["active"]==0
            return {"supervisor":"interrupted" if interrupt else "fixed","admission":receipt,
                    "no_premature_admission":True,"assigned":members,"drained":drained,"exit":code,
                    "process_times":native.sample(proc),"controller_cpu":process_time()-cpu,"wall":perf_counter()-wall}
        finally:
            if not native.wait(proc,0):
                native.stop_worker(job if assigned else None,proc)
                assert native.wait(proc,4000)


if __name__ == "__main__":
    assert args == ["fixtures"] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    destination = ROOT/"evidence/validation/D270_REFLECTED_ALLOCATION/NATIVE-001.json"
    with destination.open("x",encoding="utf-8",newline="\n") as out:
        json.dump([observe(False),observe(True)],out,separators=(",",":"))
        out.write("\n")
