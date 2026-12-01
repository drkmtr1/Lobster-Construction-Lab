"""D280 creation-attribute native worker supervisor with no late-join fallback."""
from contextlib import ExitStack
import ctypes
import json
from pathlib import Path
from time import perf_counter, process_time, sleep

from research.d204_readiness_v4 import native
from research.d269_transfer_orders.run import pipe_bytes
from research.d279_two_axis_skew.model import require


COMMIT=512*1024**2
FLAGS=0x0004|0x0008|0x0100|0x0200|0x2000


def launch(root, path, exe, script, mode, digest, original_seal, meter):
    start,cpu=perf_counter(),process_time()
    native.verify_layout()
    path.mkdir()
    with ExitStack() as stack:
        job=stack.enter_context(native.Owned(native.CreateJob(None,None)))
        settings=native.ExtendedLimit()
        settings.basic.flags=FLAGS
        settings.basic.active_limit=1
        settings.basic.job_user=int((meter.limits["cpu_seconds"]-4)*native.TICKS)
        settings.process_memory=settings.job_memory=COMMIT
        native.check(native.SetJob(job.handle,native.EXTENDED_LIMIT,native.OUT(settings),ctypes.sizeof(settings)))
        limits=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
        require(limits.basic.flags==FLAGS and limits.basic.active_limit==1
                and limits.process_memory==limits.job_memory==COMMIT
                and limits.basic.job_user==settings.basic.job_user,"exact precreation native limits")
        boot={}
        try:
            args=["worker",mode,"0"*64 if mode=="stale" else digest,path.name]
            native.configure_startup(stack,job.handle,exe,root,script,args,boot)
            proc=boot["process"].handle
            member={"reported_assigned":1,"pids":[boot["pid"]]}
            require(native.in_job(proc,job.handle) and native.job_pids(job.handle)==member,
                    "creation-time Job membership before first user instruction")
            require(native.image(proc).casefold()==str(exe).casefold(),"exact suspended executable")
            require(native.ResumeThread(boot["thread"].handle)==1,"exact suspension")
            deadline=start+29
            admission=path/"admission.json"
            native.check(native.SetEvent(boot["gates"][0].handle))
            accepted=None
            while perf_counter()<deadline and not native.wait(proc,0):
                if admission.is_file():
                    try:
                        accepted,_,_=meter.read(admission)
                        break
                    except (ValueError,PermissionError):
                        pass
                sleep(0.015)
            if mode=="stale":
                require(native.wait(proc,2000) and native.exit_code(proc)!=0 and not admission.exists(),
                        "stale binding rejected before admission")
            else:
                require(accepted=={"freeze":digest,"pid":boot["pid"],"mode":mode,"originals":original_seal},
                        "exact worker admission and creation identity")
                observations=[]
                while True:
                    pid_list=native.job_pids(job.handle)
                    count=native.accounting(job.handle)
                    in_job=native.in_job(proc,job.handle)
                    exited=native.wait(proc,0)
                    observations.append({"list":pid_list,"counts":count,"in_job":in_job,"exited":exited,
                                         "ticks":native.sample(proc)})
                    if pid_list==member and count["active"]==1 and count["lifetime"]==1 and in_job and not exited:
                        break
                    if exited or len(observations)==10:
                        meter.write(path/"native-admission-observations.json",observations)
                        raise ValueError(f"exact same native worker at admission: {observations[-1]}")
                    sleep(0.01)
                meter.write(path/"native-admission-observations.json",observations)
                if mode=="interrupted":
                    require(not native.stop_worker(job.handle,proc) and native.wait(proc,4000),
                            "controlled native termination and drain")
                    candidate,_,_=meter.read(path/"unsealed.json")
                    require(candidate=={"promoted":False} and not (path/"receipt.json").exists(),
                            "unpromoted raw interruption")
                else:
                    native.check(native.SetEvent(boot["gates"][1].handle))
                    while not native.wait(proc,30):
                        times=native.sample(proc)
                        require(perf_counter()-start<meter.limits["wall_seconds"]
                                and (times["user"]+times["kernel"])/native.TICKS+process_time()-cpu
                                <meter.limits["cpu_seconds"],"full lifetime CPU and wall limits")
                    require(native.exit_code(proc)==0,"successful exact worker exit")
            times=native.sample(proc)
            info=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
            stats=native.accounting(job.handle)
            require(stats["lifetime"]==1 and stats["active"]==0 and
                    native.job_pids(job.handle)=={"reported_assigned":0,"pids":[]},"complete native drain")
            peak=[info.peak_process,info.peak_job]
            require(all(0<v<=COMMIT for v in peak),"full lifetime native commitment metrics")
            require((times["user"]+times["kernel"])/native.TICKS+process_time()-cpu<meter.limits["cpu_seconds"]
                    and perf_counter()-start<meter.limits["wall_seconds"],"post-drain lifetime ceilings")
            receipt=None
            if mode in {"fixed","science"}:
                got,receipt,_=meter.read(path/"receipt.json")
                require(got["status"]=="PASS" and got["freeze"]==digest,"exact terminal receipt")
                for name,d in got["bindings"].items():
                    _,_,size=meter.read(path/name,d["sha256"])
                    require(size==d["bytes"],"actual immutable archive readback")
            output=pipe_bytes(boot["source"].handle,4096,closed=True).decode(errors="replace")
            if mode=="stale":
                require("source identity" in output,"exact stale diagnostic")
            meter.write(path/"archive.json",{"status":"PASS","mode":mode,"freeze":digest,"receipt":receipt,
                      "startup_members":member,"creation_flags":FLAGS,"commit_caps":[COMMIT,COMMIT],
                      "peak_commit":peak,"process_times":times,"stats":stats,"worker_output":output,
                      "supervisor_cpu":process_time()-cpu,"wall_seconds":perf_counter()-start})
        except Exception as exc:
            tail=""
            if "process" in boot:
                proc=boot["process"].handle
                if not native.wait(proc,0):
                    native.stop_worker(job.handle if native.in_job(proc,job.handle) else None,proc)
                if native.wait(proc,4000):
                    tail=pipe_bytes(boot["source"].handle,4096,closed=True).decode(errors="replace")
            meter.write(path/"supervisor-failure.json",{"status":"FAILED","mode":mode,"freeze":digest,
                         "error":str(exc),"worker_output":tail,"wall_seconds":perf_counter()-start,
                         "supervisor_cpu":process_time()-cpu})
            raise
