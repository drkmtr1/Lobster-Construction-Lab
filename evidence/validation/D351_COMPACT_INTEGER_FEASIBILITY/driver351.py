"""One attributed controller, serial workers and checkpointed job custody."""
from contextlib import ExitStack
from pathlib import Path
import json
import os
import shutil
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import worker351 as worker
from worker351 import SCRATCH, FIXTURES, MAX, MIB, GIB
from inputs351 import read, record, require, sha, verified_vector
from fiber import save, signal
from ipc350 import await_identity
from native import bindings, drain, launch, members, outer_limits, resume, snapshot


def attributed(native, outer, inner, pid, proc, before):
    w=native.w
    inside=snapshot(native,inner,{pid:proc})
    outside=snapshot(native,outer,{pid:proc,os.getpid():w.CurrentProcess()})
    require({child["pid"] for child in inside["pids"]}=={pid} and
            {child["pid"] for child in outside["pids"]}=={pid,os.getpid()} and
            inside["job"]["started"]==1 and outside["job"]["started"]==before+1 and
            inside["job"]["active"]==1 and outside["job"]["active"]==2,"UNATTRIBUTED_NATIVE_PROCESS")
    return {"inner":inside,"outer":outside}


def validate_terminal(cfg,where,receipt):
    require(set(("returned","drain","config_sha256","result_sha256","termination"))<=receipt.keys(),
            "MALFORMED_NATIVE_RECEIPT")
    require(receipt["returned"]==0 and receipt["drain"]["job"]["active"]==0 and
            receipt["drain"]["pids"]==[],"UNSEALED_NATIVE_RESULT")
    result=read(where/"result.json")
    trace=where/"trace.jsonl"
    require(result["id"]==cfg["id"] and result["config_sha256"]==receipt["config_sha256"] and
            receipt["result_sha256"]==sha(where/"result.json") and
            result["trace_sha256"]==sha(trace) and result["trace_bytes"]==trace.stat().st_size,
            "TERMINAL_CUSTODY_MISMATCH")
    require(set(result["counts"])==set(MAX) and
            all(type(n) is int and 0<=n<=cfg["limits"][k] for k,n in result["counts"].items()),
            "INVALID_TERMINAL_COUNTERS")
    allowed={"fixture":{"PASS","INCOMPLETE"},"query":{"PROVISIONAL_UNCOVERED_VECTOR",
                "PROVISIONAL_UNION_COVERS_SECTOR","INCOMPLETE"},
             "allocation":{"PROVISIONAL_COMPLETE_N_NONFINDING","PROVISIONAL_N_WITNESS","INCOMPLETE"}}
    require(result["status"] in allowed[cfg["mode"]],"TERMINAL_MODE_DRIFT")
    if receipt["termination"] is not None:
        require(result["status"]=="INCOMPLETE","STICKY_NATIVE_STOP")
    return result


def config(mode, ident, operand):
    limits=MAX if mode!="fixture" else {"nodes":16_000,"events":50_000_000}
    if mode=="fixture" and operand=="nodes":
        limits=limits|{"nodes":3}
    return {"id":ident,"mode":mode,"operand":operand,"limits":limits,"raw_bytes":32*MIB if mode!="fixture" else 4*MIB,
            "freeze":sha(HERE/"SOURCE_FREEZE.json"),
            "release":None if mode=="fixture" else sha(HERE/"RELEASE.json")}


class Controller:
    def __init__(self, native, outer):
        self.native,self.outer=native,outer
        self.origin_cpu,self.origin_wall=time.process_time(),time.monotonic()
        self.jobs=[]

    def run(self,cfg):
        # No paths or start markers are written before the real import/source gate.
        worker.runtime_gate()
        native,outer=self.native,self.outer
        w=native.w
        require(members(w,outer)=={os.getpid()},"COMPETING_NATIVE_PROCESS")
        require(shutil.disk_usage(SCRATCH).free>=12*GIB,"PRELAUNCH_FREE_SPACE")
        where=SCRATCH/cfg["id"]
        plan=SCRATCH/(cfg["id"]+".json")
        worker.validate(cfg,cfg["id"])
        require(not where.exists() and not plan.exists(),"REUSED_JOB_ID")
        start=time.monotonic()
        cpu_start=time.process_time()
        pre=native.measure(outer)
        free_min=shutil.disk_usage(SCRATCH).free
        fixture=cfg["operand"] if cfg["mode"]=="fixture" else None
        cpu_cap,wall_cap=(60,90) if fixture else (180,240)
        settings={"native_user_s":cpu_cap-6,"process_slots":1,"process_memory":
                  192*MIB if fixture=="memory" else 2*GIB,"job_memory":4*GIB}
        save(plan,cfg)
        digest=sha(plan)
        where.mkdir(exist_ok=False)
        report={"id":cfg["id"],"config_sha256":digest,"termination":None,"limits":settings}
        proc=None
        with ExitStack() as stack:
            job=stack.enter_context(w.Owned(w.CreateJob(None,None))).handle
            try:
                native.configure(job,settings)
                log=stack.enter_context((where/"worker.log").open("xb",buffering=0))
                pid,proc,thread=launch(native,stack,job,where,
                    ["-I","-S","-B",str(HERE/"worker351.py"),str(plan),digest,str(where)],log)
                report["suspended"]=attributed(native,outer,job,pid,proc,pre["started"])
                resume(native,thread)
                identity={"pid":pid,"config_sha256":digest,"python":sys.executable}
                await_identity(where/"ready.json",identity,time.monotonic()+15,ended=lambda:w.wait(proc,0))
                report["ready"]=attributed(native,outer,job,pid,proc,pre["started"])
                require(shutil.disk_usage(SCRATCH).free>=10*GIB,"DISK_FLOOR_BEFORE_GO")
                signal(where/"go.json",identity)
                requested=None
                while not w.wait(proc,0):
                    now=time.monotonic()
                    used=native.measure(job)
                    both=native.measure(outer)
                    free_min=min(free_min,shutil.disk_usage(SCRATCH).free)
                    require(members(w,job)<={pid} and members(w,outer)<={pid,os.getpid()} and
                            used["started"]==1 and both["started"]==pre["started"]+1,"UNATTRIBUTED_PROCESS")
                    cpu=(used["user_ticks"]+used["kernel_ticks"])/w.TICKS+time.process_time()-cpu_start
                    stop=where/"stop.request"
                    if report["termination"] is None:
                        signals=((stop.exists() or (fixture=="interrupt" and (where/"exercising.json").exists()),
                                  "interruption"),(now-start>=(1.35 if fixture=="wall" else wall_cap-5),"wall"),
                                 (cpu>=cpu_cap-3,"combined_cpu"),
                                 (both["read_bytes"]-pre["read_bytes"]>=GIB-16*MIB,"read"),
                                 (both["write_bytes"]-pre["write_bytes"]>=128*MIB-4*MIB,"write"),
                                 (native.tree_size(where)>=cfg["raw_bytes"]-32*1024,"raw"),
                                 (free_min<10*GIB+4*MIB,"free_space"))
                        report["termination"]=next((label for hit,label in signals if hit),None)
                    if report["termination"] is not None and requested is None:
                        requested=now
                        if not stop.exists():
                            with stop.open("xb") as f:
                                f.write(report["termination"].encode())
                    if requested is not None and now-requested>=2:
                        report["forced"]=True
                        break
                    time.sleep(.025)
            except (Exception,KeyboardInterrupt) as error:
                report["controller_error"]=repr(error)
                report["termination"]=report["termination"] or "controller_failure"
            finally:
                try:
                    report["drain"]=drain(native,job,proc,report["termination"] is not None)
                    require(members(w,outer)=={os.getpid()},"UNDRAINED_OUTER_JOB")
                except Exception as error:
                    report["drain_error"]=repr(error)
                    save(where/"receipt.json",report)
                    raise
                if proc is not None:
                    report["returned"]=w.exit_code(proc)
        report["free_bytes"]=min(free_min,shutil.disk_usage(SCRATCH).free)
        inner=report["drain"]["job"]
        report["worker_seconds"]=(inner["user_ticks"]+inner["kernel_ticks"])/w.TICKS
        if (where/"result.json").is_file():
            report["result_sha256"]=sha(where/"result.json")
        post=native.measure(outer)
        report["read_bytes"]=post["read_bytes"]-pre["read_bytes"]
        report["write_bytes"]=post["write_bytes"]-pre["write_bytes"]
        report["raw_bytes"]=native.tree_size(where)
        report["controller_seconds"]=time.process_time()-cpu_start
        report["start_ms"]=round((start-self.origin_wall)*1000)
        report["end_ms"]=max(report["start_ms"]+1,round((time.monotonic()-self.origin_wall)*1000))
        report["wall_seconds"]=time.monotonic()-start
        report["observed_cap_violation"]=(
            report["wall_seconds"]>wall_cap or report["worker_seconds"]+report["controller_seconds"]>cpu_cap or
            report["read_bytes"]>GIB or report["write_bytes"]>128*MIB or report["raw_bytes"]>cfg["raw_bytes"] or
            report["free_bytes"]<10*GIB)
        if report["observed_cap_violation"]:
            report["termination"]=report["termination"] or "terminal_limit"
        save(where/"receipt.json",report)
        self.jobs.append(report)
        if report.get("returned")!=0 or "result_sha256" not in report:
            return {"status":"INCOMPLETE_UNSEALED","reason":report["termination"] or "missing_result"}
        try:
            return validate_terminal(cfg,where,report)
        except (ValueError, OSError, KeyError, TypeError) as error:
            save(where/"terminal_rejection.json",{"error":repr(error)})
            return {"status":"INCOMPLETE_UNSEALED","reason":str(error)}


def tests(controller):
    before=set(SCRATCH.iterdir())
    original_read=worker.read
    def stale(path):
        value=original_read(path)
        if path.name=="SOURCE_FREEZE.json":
            value["sources"]["worker351.py"]="0"*64
        return value
    try:
        worker.read=stale
        try:
            worker.runtime_gate()
        except ValueError as e:
            require("STALE_SOURCES" in str(e),"WRONG_PREWRITE_ADVERSE")
        else:
            raise ValueError("STALE_SOURCE_ALLOWED")
    finally:
        worker.read=original_read
    require(set(SCRATCH.iterdir())==before,"PREWRITE_STALE_CREATED_PATHS")
    for name in FIXTURES:
        result=controller.run(config("fixture","qual-"+name,name))
        report=controller.jobs[-1]
        require(result["status"]==("INCOMPLETE" if name in ("nodes","interrupt","wall") else "PASS"),
                "FIXTURE_FAIL "+name+" "+str(result))
        require(report["termination"]=={"interrupt":"interruption","wall":"wall"}.get(name),"NATIVE_FIXTURE_TERMINAL")
        print("fixture",name,result["status"],flush=True)
    require(read(SCRATCH/"qual-nodes"/"result.json")["reason"]=="nodes","NODE_CAP_CONTROL")
    place=SCRATCH/"qual-arithmetic"
    report=read(place/"receipt.json")
    expected=read(SCRATCH/"qual-arithmetic.json")
    try:
        validate_terminal(expected,place,report|{"termination":"wall"})
    except ValueError as e:
        require("STICKY_NATIVE_STOP" in str(e),"WRONG_RECEIPT_ADVERSE")
    else:
        raise ValueError("NATIVE_STOP_RECEIPT_ACCEPTED")
    try:
        validate_terminal(expected,place,report|{"config_sha256":"0"*64})
    except ValueError as e:
        require("TERMINAL_CUSTODY" in str(e),"WRONG_RECEIPT_MISMATCH")
    else:
        raise ValueError("MALFORMED_RECEIPT_ACCEPTED")
    try:
        validate_terminal(expected,place,{k:v for k,v in report.items() if k!="returned"})
    except ValueError as e:
        require("MALFORMED_NATIVE_RECEIPT" in str(e),"MISSING_FIELD_ADVERSE")
    else:
        raise ValueError("MISSING_RECEIPT_FIELD_ACCEPTED")
    qualified={"status":"EXECUTED_PASS","jobs":controller.jobs,"outer":controller.native.measure(controller.outer)}
    save(SCRATCH/"QUALIFICATION.json",qualified)


def discovery(controller):
    from worker351 import original
    portfolio=read(HERE/"REGISTRATION.json")
    digest=sha(HERE/"RELEASE.json")
    worker.check_release(digest)
    save(SCRATCH/"DISCOVERY_START.json",{"release":digest,"registry":sha(HERE/"REGISTRATION.json")})
    results={}
    dispositions=[]

    def perform(mode,slug,operand):
        prefix,cap=("query-",42) if mode=="query" else ("alloc-",21)
        require(len(controller.jobs)<63 and sum(j["id"].startswith(prefix) for j in controller.jobs)<cap,
                "INITIAL_PLAN_LIMIT")
        result=controller.run(config(mode,slug,operand))
        save(SCRATCH/(slug+"-DISPOSITION.json"),result)
        if controller.jobs[-1]["observed_cap_violation"] or result["status"]=="INCOMPLETE_UNSEALED":
            raise RuntimeError("AFFECTED_GATE "+slug+" "+str(result))
        return result

    gate=None
    try:
        for row in portfolio["queries"]:
            name=row["id"]
            representative=row["same_as"]
            result=results[representative] if representative!=name else perform("query","query-"+name,row)
            results[name]=result
            report={"query":name,"executed_as":representative,"status":result["status"]}
            dispositions.append(report)
            if result["status"]=="PROVISIONAL_UNCOVERED_VECTOR":
                lengths=verified_vector(row,result["free_witness"])
                require(lengths==result["lengths"],"QUERY_WITNESS_DRIFT")
                report["lengths"]=lengths
                if row["role"]=="final":
                    allocation={"query":row,"lengths":lengths,"free_witness":result["free_witness"],
                                "original":original(row["skeleton"],lengths)}
                    job="alloc-"+name
                    save(SCRATCH/(job+"-ORIGINAL.json"),allocation)
                    outcome=perform("allocation",job,allocation)
                    report["allocation"]=outcome["status"]
                    report["allocation_job"]=job
            print(name,report["status"],report.get("allocation",""),flush=True)
    except (RuntimeError, OSError, ValueError) as error:
        gate=repr(error)
    save(SCRATCH/"DISCOVERY_RESULT.json",{"jobs":controller.jobs,"rows":dispositions,
         "stop_gate":gate,"outer":controller.native.measure(controller.outer)})


def main():
    worker.runtime_gate()
    native=bindings()
    with ExitStack() as stack:
        outer=outer_limits(native,stack)
        campaign=Controller(native,outer)
        if sys.argv[1:]==["fixtures"]:
            tests(campaign)
        elif sys.argv[1:]==["discovery"]:
            discovery(campaign)
        else:
            raise ValueError("UNREGISTERED_NATIVE_ENTRY")
