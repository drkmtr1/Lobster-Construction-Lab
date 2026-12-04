"""One attributed native supervisor for fixed controls or the fresh D337 tranche."""
from contextlib import ExitStack
from datetime import datetime,timezone
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fiber import HERE,read,require,save,sha,signal
from native import bindings,drain,launch,members,outer_limits,resume,snapshot,GIB
from search import COUNTERS,DIRECTION,FIXTURE,PHASE,MIB
from worker import SCRATCH,MODES,preflight

EXPIRES=datetime.fromisoformat("2026-12-06T06:01:45+00:00")
FIXED=["oracles","adverse-fiber","signed-projection","cap","neighbors","cache","interrupt","wall","memory"]


def config(mode,case,direction,available):
    return {"mode":mode,"case":case,"direction":direction,"remaining":available,
            "freeze":sha(HERE/"SOURCE_FREEZE.json"),
            "release":sha(HERE/"RELEASE.json") if mode=="science" else None}


def attribution(native,outer,inner,pid,proc,prior_count):
    w=native.w
    inside=snapshot(native,inner,{pid:proc})
    outside=snapshot(native,outer,{pid:proc,os.getpid():w.CurrentProcess()})
    need_inner={row["pid"] for row in inside["pids"]}
    need_outer={row["pid"] for row in outside["pids"]}
    require(need_inner=={pid} and need_outer=={pid,os.getpid()},"UNATTRIBUTED_JOB_PID")
    require(inside["job"]["active"]==inside["basic"]["active"]==1
            and inside["job"]["started"]==inside["basic"]["lifetime"]==1,"UNATTRIBUTED_INNER_COUNT")
    require(outside["job"]["active"]==outside["basic"]["active"]==2
            and outside["job"]["started"]==outside["basic"]["lifetime"]==prior_count+1,"UNATTRIBUTED_OUTER_COUNT")
    return {"worker":inside,"enclosing":outside}


def validate_terminal(plan,out,receipt):
    require(receipt["config_sha256"]==sha(plan) and receipt["state"] in ("SEALED","COOPERATIVE_STOP")
            and type(receipt["returncode"]) is int and receipt["returncode"]==0
            and receipt["worker_drain"]["pids"]==[] and receipt["worker_drain"]["job"]["active"]==0
            and receipt["result_sha256"]==sha(out/"result.json"),"INVALID_TERMINAL_RECEIPT")
    row, cfg=read(out/"result.json"),read(plan)
    require(row["case"]==cfg["case"],"TERMINAL_CASE_CHANGED")
    if "lanes" in row:
        totals={k:0 for k in COUNTERS}
        for lane in row["lanes"]:
            count=lane["counts"]
            require(set(count)==set(COUNTERS) and all(type(v) is int and v>=0 for v in count.values()),
                    "INVALID_COUNTER_SCHEMA")
            for k,v in count.items():
                totals[k]+=v
                if cfg["mode"]=="science" and lane["lane"]=="M":
                    require(v<=DIRECTION[k]//2,"M_HALF_OVERRUN")
        require(all(totals[k]<=cfg["remaining"][k] for k in COUNTERS),"DIRECTION_OVERRUN")
    return row


def launch_direction(native,outer,name,row):
    require(datetime.now(timezone.utc)<EXPIRES and SCRATCH.resolve()==SCRATCH,"EXPIRED_OR_ALIAS")
    cfg,out=SCRATCH/f"{name}.json",SCRATCH/name
    save(cfg,row)
    digest=sha(cfg)
    preflight(cfg,digest)
    out.mkdir(exist_ok=False)
    w=native.w
    previous=native.measure(outer)["started"]
    require(members(w,outer)=={os.getpid()},"COMPETING_CONTROLLED_PROCESS")
    start, cpu=time.monotonic(),time.process_time()
    non_science=row["mode"]=="fixture"
    control=row["case"] if non_science else None
    limits={"native_user_s":80 if non_science else 1150,"process_slots":1,
            "process_memory":192*MIB if control=="memory" else 2*GIB,"job_memory":4*GIB}
    wall=1.5 if control=="wall" else (112 if non_science else 1750)
    trip_cpu=85 if non_science else 1170
    output_trip=6*MIB if non_science else 30*MIB
    receipt={"name":name,"config_sha256":digest,"termination":None,"state":"UNSTARTED",
             "controlled_memory":{"process":2*GIB,"enclosing":4*GIB,"slots":2},"worker_limits":limits}
    process=None
    with ExitStack() as stack:
        inner=stack.enter_context(w.Owned(w.CreateJob(None,None))).handle
        log=out/"worker.log"
        try:
            native.configure(inner,limits)
            stream=stack.enter_context(log.open("xb",buffering=0))
            pid,process,thread=launch(native,stack,inner,out,
                        ["-I","-S","-B",str(HERE/"worker.py"),str(cfg),digest,str(out)],stream)
            receipt["worker_pid"]=pid
            receipt["suspended"]=attribution(native,outer,inner,pid,process,previous)
            resume(native,thread)
            ready=out/"ready.json"
            until=time.monotonic()+12
            while not ready.is_file() and not w.wait(process,0) and time.monotonic()<until:
                time.sleep(.01)
            require(read(ready)=={"pid":pid,"config_sha256":digest,"python":sys.executable},"HANDSHAKE_MISMATCH")
            receipt["ready"]=attribution(native,outer,inner,pid,process,previous)
            signal(out/"go.json",{"pid":pid,"config_sha256":digest})
            stop_sent=None
            while not w.wait(process,0):
                now=time.monotonic()
                ids=members(w,inner)
                extended=members(w,outer)
                metrics=native.measure(inner)
                require(ids<={pid} and extended<={pid,os.getpid()} and
                        metrics["started"]==1 and native.measure(outer)["started"]==previous+1,
                        "NEW_UNATTRIBUTED_NATIVE_ACTIVITY")
                held=max(metrics["write_bytes"],native.tree_size(out))
                receipt["peak_output_pressure"]=max(receipt.get("peak_output_pressure",0),held)
                if receipt["termination"] is None:
                    tests=((control=="interrupt" or (out/"stop.request").exists(),"interruption"),
                        (now-start>=wall,"wall"),(datetime.now(timezone.utc)>=EXPIRES,"expiry"),
                        ((metrics["user_ticks"]+metrics["kernel_ticks"])/w.TICKS+time.process_time()-cpu
                         >=trip_cpu,"combined_cpu"),
                        (metrics["read_bytes"]>=256*MIB,"native_read"),
                        (metrics["write_bytes"]>=output_trip or held>=output_trip,"output_pressure"))
                    receipt["termination"]=next((kind for yes,kind in tests if yes),None)
                if receipt["termination"] is not None and stop_sent is None:
                    stop_sent=now
                    try:
                        with (out/"stop.request").open("xb") as marker:
                            marker.write(receipt["termination"].encode("ascii"))
                    except FileExistsError:
                        pass
                if stop_sent is not None and now-stop_sent>=2:
                    receipt["forced"]=True
                    break
                time.sleep(.025)
        except (KeyboardInterrupt,Exception) as error:
            receipt["termination"]=receipt["termination"] or "controller_exception"
            receipt["error"]=f"{type(error).__name__}: {error}"
            traceback.print_exc()
        finally:
            try:
                receipt["worker_drain"]=drain(native,inner,process,receipt["termination"] is not None)
                receipt["after"]=snapshot(native,outer,{os.getpid():w.CurrentProcess()})
                require(members(w,outer)=={os.getpid()},"UNEXPECTED_OUTER_REMAINDER")
                if process is not None:
                    receipt["returncode"]=w.exit_code(process)
                    require(receipt["worker_drain"]["job"]["started"]==1 and
                            receipt["after"]["job"]["started"]==previous+1,"UNATTRIBUTED_TERMINAL_LIFETIME")
                settled=receipt["worker_drain"]["job"]
                if receipt["termination"] is None:
                    pressure=sum(x.stat().st_size for x in out.iterdir() if x.is_file())
                    over=(time.monotonic()-start>=(120 if non_science else 1800)
                          or (settled["user_ticks"]+settled["kernel_ticks"])/w.TICKS+time.process_time()-cpu
                          >=(90 if non_science else 1200)
                          or pressure>=(8*MIB if non_science else 32*MIB))
                    if over:
                        receipt["termination"]="terminal_resource_stop"
            except Exception as error:
                receipt["termination"]=receipt["termination"] or "terminal_containment_error"
                receipt["cleanup_error"]=f"{type(error).__name__}: {error}"
            receipt["wall_s"]=round(time.monotonic()-start,3)
            if log.exists():
                receipt["worker_log_sha256"]=sha(log)
    result=out/"result.json"
    if (receipt.get("returncode")==0 and result.is_file() and "error" not in receipt
            and "cleanup_error" not in receipt):
        receipt["result_sha256"]=sha(result)
        receipt["state"]="COOPERATIVE_STOP" if receipt["termination"] is not None else "SEALED"
    else:
        receipt["state"]="STOPPED_UNSEALED" if receipt["termination"] else "FAILED"
    receipt["controller_cpu_s"]=round(time.process_time()-cpu,4)
    save(out/"receipt.json",receipt)
    settled=validate_terminal(cfg,out,receipt) if receipt["state"] in ("SEALED","COOPERATIVE_STOP") else None
    return settled,receipt


def fixtures(native,outer,group,controls):
    rows=[]
    for name in controls:
        token=f"{group}-{name}"
        row,receipt=launch_direction(native,outer,token,config("fixture",name,0,FIXTURE))
        require(row is not None,f"FIXTURE_NOT_DRAINED {name} {receipt}")
        expected_stop={"interrupt":"interruption","wall":"wall"}.get(name)
        require(receipt["termination"]==expected_stop and not receipt.get("forced"),"FIXTURE_STOP_CHANGED")
        if name in ("oracles","adverse-fiber","signed-projection","memory"):
            require(row["status"]=="PASS","FAILED_FIXED_ORACLE")
        else:
            a=read(SCRATCH/token/"M.json")
            require(a["disposition"]=="INCOMPLETE","MISSING_FIXED_CAP")
            expected={"cap":"nodes","neighbors":"neighbors","cache":"neighbors","wall":"interruption",
                      "interrupt":"interruption"}[name]
            require(a["cursor"]["reason"]==expected,"WRONG_FIBER_CAP")
            if name=="cap":
                require(row["cache_size"]==0 and not (SCRATCH/token/"M-cache.jsonl").stat().st_size,
                        "INTERRUPTED_FIBER_CACHED")
            if name=="cache":
                r=read(SCRATCH/token/"H.json")
                require(r["disposition"]=="PROVISIONAL_POSITIVE" and r["cache_hits"]>0,
                        "H_CACHE_CONTROL_FAILED")
        rows.append({"fixture":name,"result":row,"receipt":receipt})
        print(name,"PASS",flush=True)
    save(SCRATCH/f"{group}-results.json",rows)


def discovery(native,outer):
    require(shutil.disk_usage(SCRATCH).free>=5*GIB,"INSUFFICIENT_DISK_HEADROOM")
    save(SCRATCH/"DISCOVERY_START.json",{"release_sha256":sha(HERE/"RELEASE.json"),
                                       "utc":datetime.now(timezone.utc).isoformat()})
    account={k:0 for k in COUNTERS}
    records=[]
    cpu=0.0
    clock=time.monotonic()
    reads=writes=0
    directions=lanes=0
    stop=None
    for key in ("U5","P6","P7","P8"):
        for d in (0,1):
            remaining={k:min(DIRECTION[k],PHASE[k]-account[k]) for k in COUNTERS}
            tests=((min(remaining.values())<=0,"phase_combinatorial_cap"),
                   (cpu+1200>14400,"phase_cpu"),(time.monotonic()-clock+1800>14400,"phase_wall"),
                   (reads+256*MIB>8*GIB,"phase_reads"),(writes+32*MIB>4*GIB,"phase_writes"),
                   (native.tree_size(SCRATCH)+40*MIB>4*GIB,"phase_scratch"))
            stop=stop or next((name for condition,name in tests if condition),None)
            if stop is not None:
                records.append({"case":key,"direction":d,
                                "lanes":[{"lane":i,"disposition":"UNVISITED","reason":stop} for i in ("M","H")]})
                continue
            token=f"science-{key.lower()}-{d}"
            row,receipt=launch_direction(native,outer,token,config("science",key,d,remaining))
            native_row=receipt.get("worker_drain",{}).get("job",{
                "read_bytes":256*MIB,"write_bytes":32*MIB,"user_ticks":1200*native.w.TICKS,"kernel_ticks":0})
            reads+=native_row["read_bytes"]
            writes+=native_row["write_bytes"]
            cpu+=(native_row["user_ticks"]+native_row["kernel_ticks"])/native.w.TICKS+receipt["controller_cpu_s"]
            directions+=1
            if row is None:
                # Unknown partial counts cannot be credited to later directions.
                for k in COUNTERS:
                    account[k]+=remaining[k]
                stop="unsealed_terminal_review"
                records.append({"case":key,"direction":d,"run":token,"state":"INCOMPLETE_UNSEALED"})
                continue
            for item in row["lanes"]:
                for k in COUNTERS:
                    account[k]+=item["counts"][k]
            lanes+=sum(x["disposition"] not in ("UNVISITED","PROVISIONAL_POSITIVE_INHERITED_M") for x in row["lanes"])
            records.append({"case":key,"direction":d,"run":token,"lanes":row["lanes"],
                            "result_sha256":receipt["result_sha256"]})
            if receipt["termination"] is not None:
                stop="supervisor_stop"
            print(key,d,[(x["lane"],x["disposition"]) for x in row["lanes"]],account,flush=True)
    save(SCRATCH/"DISCOVERY_RESULT.json",{"records":records,"counts":account,"direction_starts":directions,
        "lane_starts":lanes,"job_cpu_plus_controller_s":cpu,"controller_wall_s":round(time.monotonic()-clock,3),
        "job_read_bytes":reads,"job_write_bytes":writes,"stop":stop})


def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "SUPERVISOR_PYTHON_QUALIFICATION")
    require(SCRATCH.is_dir(),"BOUND_SCRATCH_MISSING")
    n=bindings()
    with ExitStack() as stack:
        outer=outer_limits(n,stack)
        if sys.argv[1:] == ["discovery"]:
            discovery(n,outer)
        elif sys.argv[1]=="fixtures":
            group=sys.argv[2]
            require(group in ("qualification","repair1","repair2","repair3"),"UNKNOWN_CONTROL_GROUP")
            cases=FIXED if sys.argv[3:]==["all"] else sys.argv[3:]
            require(cases and len(cases)==len(set(cases)) and set(cases)<=MODES,"BIND_FIXED_CONTROL")
            fixtures(n,outer,group,cases)
        else:
            raise ValueError("expected scoped fixtures or Discovery")


if __name__=="__main__":
    main()
