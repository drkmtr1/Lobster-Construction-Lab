"""Serial D345 controller adapted from the qualified D341 launch path."""
from contextlib import ExitStack
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import os
import shutil
import sys
import time
import traceback
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from cycles345 import CASE_CAP,FIX_CAP,PHASE,TRACE
import worker345
from worker345 import FIXTURES,IDS,REVIEW_CAP,preflight
from fiber import read,require,save,sha,signal
from native import bindings,drain,launch,members,outer_limits,resume,snapshot,GIB

SCRATCH=worker345.SCRATCH
EXPIRES=datetime.fromisoformat("2026-12-06T18:21:19+00:00")
MIB=1<<20


def supervisor_guard():
    expected=HERE.parents[2]/"runs/d345-20261204T182119Z-r2"
    require(SCRATCH==worker345.SCRATCH==expected and expected==expected.resolve() and expected.is_dir(),
            "WRONG_CONTROLLER_SCRATCH")
    require(Path(sys.modules["worker345"].__file__).resolve()==HERE/"worker345.py",
            "WRONG_CONTROLLER_WORKER_IMPORT")
    worker345.runtime_gate()


def config(mode,key,remaining):
    return {"mode":mode,"id":key,"key":key,"remaining":remaining,
            "freeze":sha(HERE/"SOURCE_FREEZE.json"),
            "release":sha(HERE/"RELEASE.json") if mode!="fixture" else None}


def validate_terminal(plan,out,receipt):
    require(receipt["config_sha256"]==sha(plan) and receipt["state"] in ("SEALED","COOPERATIVE_STOP")
            and type(receipt["returncode"]) is int and receipt["returncode"]==0
            and not receipt["worker_drain"]["pids"] and receipt["worker_drain"]["job"]["active"]==0
            and receipt["result_sha256"]==sha(out/"result.json"),"INVALID_TERMINAL_RECEIPT")
    row,cfg=read(out/"result.json"),read(plan)
    require(row["id"]==cfg["id"],"WRONG_TERMINAL_ID")
    require(set(row["counts"])==set(cfg["remaining"]) and all(type(v) is int and 0<=v<=cfg["remaining"][k]
            for k,v in row["counts"].items()),"COUNTER_OVERRUN")
    stop=receipt["state"]=="COOPERATIVE_STOP" or receipt.get("termination") is not None
    if stop:
        require(row["status"]=="INCOMPLETE","TERMINATED_RESULT_CANNOT_BE_PROVISIONAL")
    if cfg["mode"]=="review":
        require(row["status"] in ("REVIEW_COMPLETE","INCOMPLETE"),"WRONG_REVIEW_TERMINAL")
        return row
    trace=out/"primary.bin"
    if trace.is_file():
        require(row["trace_sha256"]==receipt["trace_sha256"]==sha(trace) and
                row["trace_bytes"]==trace.stat().st_size and
                row["rank_sha256"]==receipt["rank_sha256"]==sha(out/"ranks.bin") and
                (out/"ranks.bin").stat().st_size==row["counts"]["ranks"],"BAD_TERMINAL_TRACE")
        if row["status"]=="INCOMPLETE":
            require(isinstance(row["cursor"],dict) and row["reason"],"MISSING_CAP_CURSOR")
        elif cfg["mode"]=="science":
            require(row["status"]=="PROVISIONAL_COMPLETE" and row["cursor"] is None and
                    row["complete_frames"]==row["counts"]["frames"] and
                    sum(row["classification"].values())==row["counts"]["maps"],"UNFINISHED_ORIGINAL")
        else:
            expected="FIXTURE_PREFIX" if cfg["key"]=="prefix" else "FIXTURE_COMPLETE"
            require(row["status"]==expected,"WRONG_FIXTURE_STATUS")
    else:
        require(cfg["mode"]=="fixture" and row["status"]=="PASS" and row["trace_bytes"]==0,"MISSING_TRACE")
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
    supervisor_guard()
    require(datetime.now(timezone.utc)<EXPIRES and SCRATCH.resolve()==SCRATCH,"EXPIRED_OR_ALIAS")
    cfg,out=SCRATCH/f"{name}.json",SCRATCH/name
    require(not cfg.exists() and not out.exists(),"DUPLICATE_RUN_ID")
    save(cfg,row)
    digest=sha(cfg)
    preflight(cfg,digest)
    out.mkdir(exist_ok=False)
    w=native.w
    previous=native.measure(outer)["started"]
    require(members(w,outer)=={os.getpid()},"COMPETING_CONTROLLED_PROCESS")
    start, cpu=time.monotonic(),time.process_time()
    non_science=row["mode"]=="fixture"
    review=row["mode"]=="review"
    control=row["key"] if non_science else None
    limits={"native_user_s":50 if non_science else 1720,"process_slots":1,
            "process_memory":192*MIB if control=="memory" else 2*GIB,"job_memory":4*GIB}
    wall=1.5 if control=="wall" else (84 if non_science else 2580)
    trip_cpu=54 if non_science else 1740
    output_trip=(1.75 if non_science else (120 if review else 60))*MIB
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
                        ["-I","-S","-B",str(HERE/"worker345.py"),str(cfg),digest,str(out)],stream)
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
                        (metrics["read_bytes"]>=(1024 if review else 256)*MIB,"native_read"),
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
                    if (out/"stop.request").exists():
                        receipt["termination"]="interruption"
                    elif datetime.now(timezone.utc)>=EXPIRES:
                        receipt["termination"]="expiry"
                    over=(time.monotonic()-start>=(90 if non_science else 2700)
                          or (settled["user_ticks"]+settled["kernel_ticks"])/w.TICKS+time.process_time()-cpu
                          >=(60 if non_science else 1800)
                          or settled['read_bytes']>=(1024 if review else 256)*MIB or settled['write_bytes']>=output_trip
                          or pressure>=((2 if non_science else (128 if review else 64))*MIB))
                    if over and receipt["termination"] is None:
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
        if (out/"primary.bin").is_file():
            receipt["trace_sha256"]=sha(out/"primary.bin")
            receipt["rank_sha256"]=sha(out/"ranks.bin")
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








def rejected(action,why):
    try:
        action()
    except (ValueError, FileExistsError) as error:
        require(why in str(error),"WRONG_ADVERSE_DIAGNOSIS "+str(error))
    else:
        raise ValueError("ADVERSE_ACCEPTED "+why)


def prewrite_adverses():
    root_before=set(SCRATCH.iterdir())
    original=worker345.read
    def stale(path):
        value=original(path)
        if path.name=="SOURCE_FREEZE.json":
            value["source"]["cycles345.py"]="0"*64
        return value
    worker345.read=stale
    try:
        rejected(lambda:launch_direction(None,None,"qual-stale-control",
                 config("fixture","oracle",FIX_CAP)),"STALE_SOURCE")
    finally:
        worker345.read=original
    prior=worker345.__file__
    try:
        worker345.__file__=str(HERE/"cycles345.py")
        rejected(supervisor_guard,"WRONG_CONTROLLER_WORKER_IMPORT")
    finally:
        worker345.__file__=prior
    prior=worker345.SCRATCH
    try:
        worker345.SCRATCH=prior.parent
        rejected(supervisor_guard,"WRONG_CONTROLLER_SCRATCH")
    finally:
        worker345.SCRATCH=prior
    require(set(SCRATCH.iterdir())==root_before,"PREWRITE_MUTATION")


def fixtures(n,outer):
    prewrite_adverses()
    prior=SCRATCH/"PREPARATION_FAILED.zip"
    require(sha(prior)=="cf7640aed6c021bfb6ee86228266128f2f24e4214648e30fb8bbde56fd61b284",
            "PREDECESSOR_ARCHIVE")
    results=[]
    reused=("elementary","geometry","affine","packets")
    with ZipFile(prior) as old:
        import json
        for key in reused:
            prefix=f"qual-{key}"
            data=old.read(prefix+"/result.json")
            rc=json.loads(old.read(prefix+"/receipt.json"))
            row=json.loads(data)
            require(rc["returncode"]==0 and rc["state"]=="SEALED" and not rc["termination"] and
                    not rc["worker_drain"]["pids"] and rc["worker_drain"]["job"]["active"]==0 and
                    row["status"]=="PASS" and row["id"]==key and
                    sha256(old.read(prefix+".json")).hexdigest()==rc["config_sha256"] and
                    sha256(data).hexdigest()==rc["result_sha256"],"PREDECESSOR_FIXTURE_BINDING")
            results.append({"key":key,"receipt":rc,"result":row,"binding":"predecessor"})
    for key in (k for k in FIXTURES if k not in reused):
        row,rc=launch_direction(n,outer,"qual-"+key,config("fixture",key,FIX_CAP))
        require(row is not None,"MISSING_FIXTURE "+key)
        terminal={"oracle":"FIXTURE_COMPLETE","prefix":"FIXTURE_PREFIX","cap":"INCOMPLETE",
                  "interrupt":"INCOMPLETE","wall":"INCOMPLETE"}.get(key,"PASS")
        require(row["status"]==terminal and
                rc["termination"]=={"interrupt":"interruption","wall":"wall"}.get(key)
                and not rc.get("forced"),"WRONG_FIXTURE_TERMINAL "+key)
        if key=="cap":
            require(row["reason"]=="maps" and row["counts"]["maps"]==1,"UNEXERCISED_CAP")
        results.append({"key":key,"receipt":rc,"result":row})
        print(key,row["status"],flush=True)
    cfg=SCRATCH/"qual-oracle.json"
    out=SCRATCH/"qual-oracle"
    ok=read(out/"receipt.json")
    rejected(lambda:preflight(cfg,"0"*64),"STALE_CONFIG")
    old=sha(cfg)
    rejected(lambda:save(cfg,{}),"File exists")
    require(old==sha(cfg),"OVERWROTE_CONFIG")
    rejected(lambda:validate_terminal(cfg,out,ok|{"trace_sha256":"0"*64}),"BAD_TERMINAL_TRACE")
    duplicate=SCRATCH/"qual-duplicate-out"
    duplicate.mkdir(exist_ok=False)
    rejected(lambda:launch_direction(None,None,duplicate.name,config("fixture","oracle",FIX_CAP)),
             "DUPLICATE_RUN_ID")
    require(not duplicate.with_suffix(".json").exists(),"CONFIG_WRITTEN_BEFORE_FRESHNESS")
    for change in ({"termination":"wall"},{"state":"COOPERATIVE_STOP"},
                   {"termination":"wall","state":"COOPERATIVE_STOP"}):
        rejected(lambda:validate_terminal(cfg,out,ok|change),"TERMINATED_RESULT_CANNOT_BE_PROVISIONAL")
    rejected(lambda:validate_terminal(cfg,out,ok|{"rank_sha256":"0"*64}),"BAD_TERMINAL_TRACE")
    save(SCRATCH/"QUALIFICATION.json",{"status":"PASS","fixtures":results,"adverses":11})


def discovery(n,outer):
    supervisor_guard()
    require(shutil.disk_usage(SCRATCH).free>=8*GIB,"INSUFFICIENT_ARCHIVE_HEADROOM")
    release=HERE/"RELEASE.json"
    release_digest=sha(release)
    need={"freeze":"SOURCE_FREEZE.json","math":"MATH_REVIEW.md",
          "implementation":"IMPLEMENTATION_REVIEW.md","qualification":"QUALIFICATION.json"}
    require(read(release)=={k:sha(HERE/f) for k,f in need.items()},"SCIENCE_NOT_ADMITTED")
    save(SCRATCH/"DISCOVERY_START.json",{"release_sha256":release_digest,
                                       "utc":datetime.now(timezone.utc).isoformat()})
    start,cpu=time.monotonic(),time.process_time()
    charged=dict.fromkeys(PHASE,0)
    native_cpu=0
    rows=[]
    stop=None
    for key in IDS:
        rem={k:min(CASE_CAP[k],PHASE[k]-charged[k]) for k in CASE_CAP}
        measure=n.measure(outer)
        used=n.tree_size(SCRATCH)
        if stop is None:
            tests=((min(rem.values())<=0,"phase_counter"),
                   (native_cpu+time.process_time()-cpu+1800>7200,"phase_cpu"),
                   (time.monotonic()-start+2700>10800,"phase_wall"),
                   (measure["read_bytes"]+256*MIB>4*GIB,"phase_reads"),
                   (measure["write_bytes"]+64*MIB>2*GIB,"phase_writes"),
                   (used+64*MIB>384*MIB,"phase_raw"),
                   (used+64*MIB>6*GIB,"scratch"))
            stop=next((why for yes,why in tests if yes),None)
        if stop:
            rows.append({"id":key,"status":"UNVISITED","reason":stop})
            continue
        result,rc=launch_direction(n,outer,"science-"+key,config("science",key,rem))
        if result is None:
            stop="unsealed_terminal"
            counts=rem
            rows.append({"id":key,"status":"INCOMPLETE_UNSEALED"})
        else:
            counts=result["counts"]
            rows.append({"id":key,"status":result["status"],"result_sha256":rc["result_sha256"]})
        for k,v in counts.items():
            charged[k]+=v
        job=rc.get("worker_drain",{}).get("job")
        native_cpu+=(job["user_ticks"]+job["kernel_ticks"])/n.w.TICKS if job else 1800
        if rc["termination"] is not None:
            stop=rc["termination"]
        print(key,rows[-1]["status"],flush=True)
    save(SCRATCH/"DISCOVERY_RESULT.json",{"rows":rows,"counts":charged,"stop":stop,
         "native_cpu_seconds":native_cpu,"controller_cpu_seconds":time.process_time()-cpu,
         "wall_seconds":time.monotonic()-start,"enclosing":n.measure(outer)})

 
def release_document():
    """The actual stdin release command and rehearsal share this guard."""
    supervisor_guard()
    need={"freeze":"SOURCE_FREEZE.json","math":"MATH_REVIEW.md",
          "implementation":"IMPLEMENTATION_REVIEW.md","qualification":"QUALIFICATION.json"}
    return {k:sha(HERE/f) for k,f in need.items()}


def issue_release():
    require((SCRATCH/"QUALIFICATION.json").read_bytes()==(HERE/"QUALIFICATION.json").read_bytes(),
            "QUALIFICATION_COPY")
    save(HERE/"RELEASE.json",release_document())


def main():
    supervisor_guard()
    n=bindings()
    with ExitStack() as stack:
        outer=outer_limits(n,stack)
        if sys.argv[1:]==["fixtures"]:
            fixtures(n,outer)
        elif sys.argv[1:]==["discovery"]:
            discovery(n,outer)
        elif sys.argv[1:]==["review"]:
            start=SCRATCH/"DISCOVERY_RESULT.json"
            require(start.is_file(),"MISSING_DISCOVERY_TERMINAL")
            result,receipt=launch_direction(n,outer,"review-comparison",config("review","comparison",REVIEW_CAP))
            require(result is not None,"UNSEALED_COMPARISON")
            print(result["status"],flush=True)
        else:
            raise ValueError("expected fixtures, discovery or review")


if __name__=="__main__":
    main()
