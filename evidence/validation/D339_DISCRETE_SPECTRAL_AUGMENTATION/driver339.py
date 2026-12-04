"""One attributed native controller for D339 fixed controls and admitted science."""
from contextlib import ExitStack
from datetime import datetime,timezone
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from engine import CAPS,FIX,HIST,PHASE,MIB
from worker339 import SCRATCH,MODES,preflight
from fiber import read,require,save,sha,signal
from native import bindings,drain,launch,members,outer_limits,resume,snapshot,GIB

EXPIRES=datetime.fromisoformat("2026-12-06T08:00:25+00:00")


def config(mode,case,direction,name,remaining):
    return {"mode":mode,"case":case,"direction":direction,"name":name,"remaining":remaining,
            "freeze":sha(HERE/"SOURCE_FREEZE.json"),
            "release":sha(HERE/"RELEASE.json") if mode!="fixture" else None}


def validate_terminal(plan,out,receipt):
    require(receipt["config_sha256"]==sha(plan) and receipt["state"] in ("SEALED","COOPERATIVE_STOP")
            and type(receipt["returncode"]) is int and receipt["returncode"]==0
            and receipt["worker_drain"]["pids"]==[] and receipt["worker_drain"]["job"]["active"]==0
            and receipt["result_sha256"]==sha(out/"result.json"),"INVALID_TERMINAL_RECEIPT")
    row,cfg=read(out/"result.json"),read(plan)
    require(all(row[k]==cfg[k] for k in ("name","case","direction")), "WRONG_TERMINAL_ID")
    require(set(row["counts"])==set(CAPS) and all(type(v) is int and 0<=v<=cfg["remaining"][k]
                for k,v in row["counts"].items()),"COUNTER_OVERRUN")
    trace=out/"trace.jsonl"
    if cfg["mode"]!="fixture" or cfg["case"] in ("production","terminal"):
        require(trace.is_file() and receipt["trace_sha256"]==sha(trace)
                and trace.stat().st_size==row["trace_bytes"],"BAD_TERMINAL_TRACE")
        status=row["status"]
        require(status in ("PROVISIONAL_ZERO","PROVISIONAL_NO_SELECTED_EXIT","PROVISIONAL_ROUND_LIMIT","INCOMPLETE"),
                "INVALID_TERMINAL_STATUS")
        if receipt["state"]=="COOPERATIVE_STOP" or receipt.get("termination") is not None:
            require(status=="INCOMPLETE","TERMINATED_RESULT_CANNOT_BE_PROVISIONAL")
        if status=="INCOMPLETE":
            require(isinstance(row["cursor"],dict),"MISSING_CAP_CURSOR")
        else:
            require(row["history"] and row["cursor"] is None,"MISSING_COMPLETE_RESULT")
            last=row["history"][-1]
            require((last["kappa"]==0)==(status=="PROVISIONAL_ZERO")
                    and last["kappa"]==last["actual"]["kappa"],"BAD_TERMINAL_DEFICIENCY")
    else:
        require(row["status"]=="PASS" and not trace.exists() and row["trace_bytes"]==0,"FAILED_CONTROL")
    return row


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
    historic=row["mode"]=="historical"
    limits={"native_user_s":80 if non_science else (565 if historic else 1150),"process_slots":1,
            "process_memory":192*MIB if control=="memory" else 2*GIB,"job_memory":4*GIB}
    wall=1.5 if control=="wall" else (112 if non_science else (870 if historic else 1750))
    trip_cpu=85 if non_science else (575 if historic else 1170)
    output_trip=(6 if non_science else (29 if historic else 58))*MIB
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
                        ["-I","-S","-B",str(HERE/"worker339.py"),str(cfg),digest,str(out)],stream)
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
                    tests=(((control=="interrupt" and (out/"exercising.json").is_file()) or (out/"stop.request").exists(),"interruption"),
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
                    over=(time.monotonic()-start>=(120 if non_science else (900 if historic else 1800))
                          or (settled["user_ticks"]+settled["kernel_ticks"])/w.TICKS+time.process_time()-cpu
                          >=(90 if non_science else (600 if historic else 1200))
                          or settled['read_bytes']>=256*MIB or settled['write_bytes']>=output_trip
                          or pressure>=((8 if non_science else (32 if historic else 64))*MIB))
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
        if (out/"trace.jsonl").is_file():
            receipt["trace_sha256"]=sha(out/"trace.jsonl")
        receipt["state"]="COOPERATIVE_STOP" if receipt["termination"] is not None else "SEALED"
    else:
        receipt["state"]="STOPPED_UNSEALED" if receipt["termination"] else "FAILED"
    receipt["controller_cpu_s"]=round(time.process_time()-cpu,4)
    save(out/"receipt.json",receipt)
    settled = None
    if receipt["state"] in ("SEALED","COOPERATIVE_STOP"):
        try:
            settled = validate_terminal(cfg,out,receipt)
        except (ValueError, KeyError, OSError, TypeError) as error:
            save(out/"invalid-terminal.json", {"error":str(error),"receipt_sha256":sha(out/"receipt.json")})
            receipt["state"] = "INVALID_TERMINAL"
            receipt["termination"] = receipt["termination"] or "invalid_terminal"
    return settled,receipt






def rejected(action,diagnosis):
    try:
        action()
    except (ValueError,FileExistsError) as error:
        require(diagnosis in str(error),"WRONG_ADVERSE_DIAGNOSIS "+str(error))
    else:
        raise ValueError("ADVERSE_ACCEPTED "+diagnosis)


def fixtures(native,outer):
    assessed=[]
    for key in MODES:
        name="qual-"+key
        row,receipt=launch_direction(native,outer,name,config("fixture",key,0,key,FIX))
        require(row is not None,"MISSING_TERMINAL "+name)
        expected={"interrupt":"interruption","wall":"wall"}.get(key)
        require(receipt["termination"]==expected and not receipt.get("forced"),"WRONG_CONTROL_STOP "+name)
        assessed.append({"fixture":key,"result":row,"receipt":receipt})
        print(key,row["status"],flush=True)
    cfg=SCRATCH/"qual-terminal.json"
    out=SCRATCH/"qual-terminal"
    ok=read(out/"receipt.json")
    rejected(lambda:preflight(cfg,"0"*64),"STALE_CONFIG")
    before=sha(cfg)
    rejected(lambda:save(cfg,{}),"File exists")
    require(sha(cfg)==before,"CONFIG_OVERWRITTEN")
    rejected(lambda:validate_terminal(cfg,out,ok|{"trace_sha256":"0"*64}),"BAD_TERMINAL_TRACE")
    rejected(lambda:validate_terminal(cfg,out,ok|{"result_sha256":"0"*64}),"INVALID_TERMINAL_RECEIPT")
    for change in ({"termination":"wall"},{"state":"COOPERATIVE_STOP"},
                   {"termination":"wall","state":"COOPERATIVE_STOP"}):
        rejected(lambda:validate_terminal(cfg,out,ok|change),"TERMINATED_RESULT_CANNOT_BE_PROVISIONAL")
    require(read(out/"result.json")["status"]=="PROVISIONAL_ZERO","WRONG_NOMINAL_STICKY_CONTROL")
    save(SCRATCH/"QUALIFICATION.json",{"status":"PASS","fixtures":assessed,
         "adverse_terminal":["stale configuration","exclusive configuration output","changed trace","changed result",
                             "sticky termination","cooperative state","both stop indicators"],
         "physical_modules":{n:str(Path(sys.modules[n].__file__).resolve())
                             for n in ("engine","worker339","fiber","native")}})


def discovery(native,outer):
    require(shutil.disk_usage(SCRATCH).free>=5*GIB,"INSUFFICIENT_ARCHIVE_HEADROOM")
    save(SCRATCH/"DISCOVERY_START.json",{"release_sha256":sha(HERE/"RELEASE.json"),
                                        "utc":datetime.now(timezone.utc).isoformat()})
    clock=time.monotonic()
    cpu_clock=time.process_time()
    native_cpu=reads=writes=0
    totals=dict.fromkeys(CAPS,0)
    results=[]
    stop=None
    starts=0
    seeds=read(HERE/"SEEDS.json")["starts"]
    for item in seeds:
        name,case,d,mode=(item[k] for k in ("name","case","direction","mode"))
        historic=mode=="historical"
        limits=HIST if historic else CAPS
        remain={k:min(limits[k],PHASE[k]-totals[k]) for k in totals}
        if stop is None:
            tests=((min(remain.values())<=0,"phase_counter"),(datetime.now(timezone.utc)>=EXPIRES,"expiry"),
                   (native_cpu+time.process_time()-cpu_clock+(600 if historic else 1200)>14400,"phase_cpu"),
                   (time.monotonic()-clock+(900 if historic else 1800)>14400,"phase_wall"),
                   (reads+256*MIB>8*GIB,"phase_read"),(writes+64*MIB>4*GIB,"phase_write"),
                   (native.tree_size(SCRATCH)+64*MIB>4*GIB,"scratch"))
            stop=next((reason for condition,reason in tests if condition),None)
        row={k:item[k] for k in ("name","case","mode","direction")}
        if stop:
            results.append(row|{"status":"UNVISITED","reason":stop})
            continue
        run_name="science-"+name
        starts+=1
        result,receipt=launch_direction(native,outer,run_name,config(mode,case,d,name,remain))
        if result is None:
            stop="unsealed_terminal"
            charged=remain
            results.append(row|{"run":run_name,"status":"INCOMPLETE_UNSEALED"})
        else:
            charged=result["counts"]
            results.append(row|{"run":run_name,"status":result["status"],"result_sha256":receipt["result_sha256"]})
        job=receipt.get("worker_drain",{}).get("job")
        if job is None:
            native_cpu+=600 if historic else 1200
            reads+=256*MIB
            writes+=64*MIB
        else:
            native_cpu+=(job["user_ticks"]+job["kernel_ticks"])/native.w.TICKS
            reads+=job["read_bytes"]
            writes+=job["write_bytes"]
        for k,v in charged.items():
            totals[k]+=v
        if receipt["termination"]:
            stop=stop or receipt["termination"]
        print(name,results[-1]["status"],flush=True)
    save(SCRATCH/"DISCOVERY_RESULT.json",{"starts":starts,"counts":totals,"directions":results,"stop":stop,
         "native_cpu_seconds":native_cpu,"controller_cpu_seconds":time.process_time()-cpu_clock,
         "wall_seconds":time.monotonic()-clock,"native_read_bytes":reads,"native_write_bytes":writes})


def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize and SCRATCH.is_dir(),"SUPERVISOR_ENVIRONMENT")
    require(Path(sys.modules["worker339"].__file__).resolve()==HERE/"worker339.py"
            and SCRATCH.name=="d339-20261204T080025Z","WRONG_CONTROLLER_WORKER_IMPORT")
    native=bindings()
    with ExitStack() as stack:
        outer=outer_limits(native,stack)
        if sys.argv[1:]==["fixtures"]:
            fixtures(native,outer)
        elif sys.argv[1:]==["discovery"]:
            discovery(native,outer)
        else:
            raise ValueError("expected fixtures or discovery")


if __name__=="__main__":
    main()
