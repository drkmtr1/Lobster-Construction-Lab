"""Attributed detached controller, exact receipts, serial coverage campaign."""
from contextlib import ExitStack
from datetime import datetime,timezone
from pathlib import Path
from hashlib import sha256
import json
import os
import shutil
import sys
import time
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/"D337_CORE_FIBER_REPAIR"))
sys.path.insert(0,str(HERE))
from fiber import read,record,require,save,sha,signal
from native import bindings,drain,launch,members,outer_limits,resume,snapshot,GIB
import worker350 as worker
from worker350 import SCRATCH,EXPIRES,COUNTERS,ALLOCATION,PROJECTION,FIX,FIXTURES,MIB
from regions350 import PORTFOLIO,SECTORS,QUOTAS,admitted,initial,uncovered
from threshold350 import from_json
from allocation350 import named_graph
from ipc350 import await_identity

PHASE={"substitutions":8_000_000,"nodes":12_000_000,"allocation_branches":8_000_000,
       "allocation_partial_states":30_000_000,"literal_maps":0,"events":80_000_000_000}
MAX_RAW=512*MIB

def guard():
    worker.runtime_gate()
    require(Path(sys.modules["worker350"].__file__).resolve()==HERE/"worker350.py","WRONG_WORKER_FILE")
    require(datetime.now(timezone.utc)<EXPIRES,"EXPIRED_INTAKE")

def normalized():
    return {
      "ordered_keys":tuple(PORTFOLIO),
      "skeletons":{s:{"edges":PORTFOLIO[s],"quota":QUOTAS[s],"sectors":SECTORS[s],
        "initial":[{"source":p,"formula":f} for p,f in initial(s)]} for s in PORTFOLIO},
      "name_rule":"literal endpoints; edge{j}:{offset} in left-to-right order; leaf:{host}:{index}; reversal rev:{name}",
      "variables":"z_i=ell_i-1, all quantified z_i nonnegative, fixed sector slots substituted as 0",
    }

def configuration(kind, name, bits=None, limits=None, raw=None):
    cap,bytes_limit={"fixture":(FIX,4*MIB),"projection":(PROJECTION,8*MIB),
                    "allocation":(ALLOCATION,32*MIB)}[kind]
    return {"id":name,"kind":kind,"fixture":name[5:] if kind=="fixture" else None,
            "payload":bits,"limits":cap if limits is None else limits,"raw":bytes_limit if raw is None else raw,
            "freeze":sha(HERE/"SOURCE_FREEZE.json"),
            "release":None if kind=="fixture" else sha(HERE/"RELEASE.json")}

def independent_truth(n,z):
    if type(n) is bool: return n
    tag=n[0]
    if tag=="not": return not independent_truth(n[1],z)
    if tag in ("and","or"):
        return (all if tag=="and" else any)(independent_truth(p,z) for p in n[1])
    a,b=n[-2:]
    value=b+sum(x*y for x,y in zip(a,z,strict=True))
    if tag=="ge": return value>=0
    require(tag=="div" and n[1]>0,"BAD_INDEPENDENT_ATOM")
    return value % n[1]==0

def attributed(native,outer,inner,pid,p,before):
    inside=snapshot(native,inner,{pid:p})
    outside=snapshot(native,outer,{pid:p,os.getpid():native.w.CurrentProcess()})
    require({q["pid"] for q in inside["pids"]}=={pid}
            and {q["pid"] for q in outside["pids"]}=={os.getpid(),pid}
            and inside["job"]["started"]==1 and outside["job"]["started"]==before+1
            and inside["job"]["active"]==1 and outside["job"]["active"]==2,"UNATTRIBUTED_NATIVE_PROCESS")
    return {"inner":inside,"outer":outside}

def total_charge(cpu_origin,start,native_cpu,w,native,phase):
    if phase=="fixture": cpu,wall,read_cap,write_cap=2700,3600,3*GIB,GIB
    else: cpu,wall,read_cap,write_cap=28800,36000,10*GIB,4*GIB
    outer=native.measure(w)
    return (native_cpu+time.process_time()-cpu_origin>=cpu-120
            or time.monotonic()-start>=wall-180
            or outer["read_bytes"]>=read_cap-64*MIB
            or outer["write_bytes"]>=write_cap-64*MIB)

def validate_terminal(cfg,where,receipt):
    require(receipt["returned"]==0 and receipt["drain"]["job"]["active"]==0
            and not receipt["drain"]["pids"],"UNSEALED_NATIVE_RESULT")
    data=read(where/"result.json")
    trace=where/"trace.jsonl"
    require(data["id"]==cfg["id"] and data["config_sha256"]==receipt["config_sha256"]
            and receipt["result_sha256"]==sha(where/"result.json")
            and data["trace_bytes"]==trace.stat().st_size and data["trace_sha256"]==sha(trace),
            "BAD_TRACE_OR_RESULT")
    require(set(data["counts"])==set(COUNTERS) and all(type(n) is int and 0<=n<=cfg["limits"][k]
            for k,n in data["counts"].items()),"INVALID_RETAINED_COUNTS")
    if receipt["termination"] is not None:
        require(data["status"]=="INCOMPLETE","TERMINATED_RESULT_CANNOT_BE_PROVISIONAL")
    if data["status"]=="PROVISIONAL_REGION":
        with trace.open("rb") as f:
            f.seek(max(0,data["trace_bytes"]-MIB))
            last=f.read().splitlines()[-1]
        row=json.loads(last)
        require(row["kind"]=="verified_region" and row["witness"]["region"]==data["region"],
                "RETURNED_REGION_NOT_AUDITED")
    mode=cfg["kind"]
    allowed={"fixture":{"PASS","INCOMPLETE"},
             "projection":{"PROVISIONAL_SECTOR_EMPTY","PROVISIONAL_UNCOVERED_VECTOR","INCOMPLETE"},
             "allocation":{"PROVISIONAL_COMPLETE_N_NONFINDING","PROVISIONAL_REGION","INCOMPLETE"}}
    require(data["status"] in allowed[mode],"INVALID_TERMINAL_STATUS")
    return data

class Phase:
    def __init__(self,native,outer,kind):
        self.native=native;self.outer=outer;self.kind=kind
        self.cpu=time.process_time();self.wall=time.monotonic()
        self.native_seconds=0
        self.raw=0; self.jobs=0
        self.baseline=native.tree_size(SCRATCH)
        self.admin_events=0
    def recalc_raw(self):
        self.raw=self.native.tree_size(SCRATCH)-self.baseline
        return self.raw
    def save(self,path,obj):
        data=record(obj)
        self.admin_events+=24*len(data)+10_000
        require(self.recalc_raw()+len(data)+65536<(120*MIB if self.kind=="fixture" else MAX_RAW),
                "ADMIN_RAW_ALLOWANCE")
        save(path,obj)
    def run(self,cfg):
        guard()
        require(cfg["kind"]=="fixture" if self.kind=="fixture" else cfg["kind"]!="fixture",
                "FIXTURE_SCIENCE_CONFUSION")
        if cfg["kind"]!="fixture": worker.check_release(cfg["release"])
        native=self.native; outer=self.outer; w=native.w
        if total_charge(self.cpu,self.wall,self.native_seconds,outer,native,self.kind):
            raise RuntimeError("phase_allowance")
        require(self.jobs<(180 if self.kind=="fixture" else 240),"JOB_PHASE_ALLOWANCE")
        require(shutil.disk_usage(SCRATCH).free>=12*GIB and native.tree_size(SCRATCH)<10*GIB-64*MIB,
                "NO_SCRATCH_HEADROOM")
        require(members(w,outer)=={os.getpid()},"COMPETING_JOB")
        name=cfg["id"]
        require(name and len(name)<=90 and all(c.isascii() and (c.isalnum() or c=="-") for c in name),
                "UNSAFE_RUN_ID")
        where=SCRATCH/name
        plan=SCRATCH/(name+".json")
        require(not where.exists() and not plan.exists(),"NONREPLACEMENT")
        encoded=record(cfg)
        require(len(encoded)<=8*MIB,"CONFIG_BYTES")
        require(self.recalc_raw()+cfg["raw"]+len(encoded)+8192<=
                (120*MIB if self.kind=="fixture" else MAX_RAW),"RAW_PHASE_ALLOWANCE")
        worker.validate_record(cfg,name)
        save(plan,cfg)
        self.admin_events+=24*len(encoded)+10_000
        digest=sha(plan)
        worker.validate_config(plan,digest)
        where.mkdir(exist_ok=False)
        self.jobs+=1
        before=native.measure(outer)["started"]
        fixture=cfg["fixture"]
        cpu,wall={"fixture":(60,90),"projection":(180,240),"allocation":(600,900)}[cfg["kind"]]
        settings={"native_user_s":cpu-6,"process_slots":1,
                  "process_memory":192*MIB if fixture=="memory" else 2*GIB,"job_memory":4*GIB}
        report={"id":name,"config_sha256":digest,"termination":None,"limits":settings}
        start,origin=time.monotonic(),time.process_time()
        proc=None
        with ExitStack() as stack:
            job=stack.enter_context(w.Owned(w.CreateJob(None,None))).handle
            try:
                native.configure(job,settings)
                log=stack.enter_context((where/"worker.log").open("xb",buffering=0))
                pid,proc,thread=launch(native,stack,job,where,
                    ["-I","-S","-B",str(HERE/"worker350.py"),str(plan),digest,str(where)],log)
                report["suspended"]=attributed(native,outer,job,pid,proc,before)
                resume(native,thread)
                ready=where/"ready.json"
                ident={"pid":pid,"config_sha256":digest,"python":sys.executable}
                await_identity(ready,ident,time.monotonic()+15,ended=lambda: w.wait(proc,0))
                report["ready"]=attributed(native,outer,job,pid,proc,before)
                signal(where/"go.json",ident)
                stopping=None
                while not w.wait(proc,0):
                    now=time.monotonic()
                    require(members(w,job)<={pid} and members(w,outer)<={pid,os.getpid()},
                            "UNATTRIBUTED_ACTIVE_PROCESS")
                    data=native.measure(job)
                    outer_data=native.measure(outer)
                    used=(data["user_ticks"]+data["kernel_ticks"])/w.TICKS
                    require(data["started"]==1 and outer_data["started"]==before+1,"UNATTRIBUTED_START")
                    if report["termination"] is None:
                        limits=(((fixture=="interrupt" and (where/"exercising.json").is_file())
                                  or (where/"stop.request").exists(),"interruption"),
                                (now-start>=(1.8 if fixture=="wall" else wall-5),"wall"),
                                (used+time.process_time()-origin>=cpu-3,"cpu"),
                                (datetime.now(timezone.utc)>=EXPIRES,"expiry"),
                                (data["read_bytes"]>=128*MIB,"read_tripwire"),
                                (native.tree_size(where)>=cfg["raw"]-32768,"raw_tripwire"),
                                (data["write_bytes"]>=cfg["raw"]+2*MIB,"native_write_tripwire"),
                                (total_charge(self.cpu,self.wall,self.native_seconds+used,outer,native,self.kind),
                                 "phase_allowance"))
                        report["termination"]=next((why for yes,why in limits if yes),None)
                    if report["termination"] and stopping is None:
                        stopping=now
                        stop=where/"stop.request"
                        if not stop.exists():
                            with stop.open("xb") as f: f.write(report["termination"].encode())
                    if stopping is not None and now-stopping>=2:
                        report["forced"]=True
                        break
                    time.sleep(.025)
            except (Exception,KeyboardInterrupt) as error:
                report["termination"]=report["termination"] or "controller_failure"
                report["controller_error"]=repr(error)
            finally:
                try:
                    report["drain"]=drain(native,job,proc,report["termination"] is not None)
                    require(members(w,outer)=={os.getpid()},"UNDRAINED_OUTER_JOB")
                except Exception as error:
                    report["drain_error"]=repr(error)
                    report["termination"]=report["termination"] or "terminal_drain"
                    save(where/"receipt.json",report)
                    raise
                if proc is not None: report["returned"]=w.exit_code(proc)
                report["worker_seconds"]=(report["drain"]["job"]["user_ticks"]+
                    report["drain"]["job"]["kernel_ticks"])/w.TICKS
                report["controller_seconds"]=time.process_time()-origin
                report["wall"]=time.monotonic()-start
                if report["termination"] is None and ((where/"stop.request").exists() or
                    report["wall"]>=wall or report["worker_seconds"]+report["controller_seconds"]>=cpu
                    or native.tree_size(where)>=cfg["raw"] or datetime.now(timezone.utc)>=EXPIRES):
                    report["termination"]="terminal_limit"
                if (where/"result.json").is_file(): report["result_sha256"]=sha(where/"result.json")
        self.native_seconds+=report["worker_seconds"]
        save(where/"receipt.json",report)
        require(self.recalc_raw()<=(120*MIB if self.kind=="fixture" else MAX_RAW),
                "TERMINAL_PHASE_RAW")
        if report.get("returned")!=0 or "result_sha256" not in report:
            return None,report
        return validate_terminal(cfg,where,report),report

    def account(self):
        return {"native_cpu_seconds":self.native_seconds,"controller_cpu_seconds":time.process_time()-self.cpu,
                "active_wall_seconds":time.monotonic()-self.wall,"jobs":self.jobs,
                "actual_phase_raw_bytes":self.recalc_raw(),"controller_event_charge":self.admin_events,
                "outer":self.native.measure(self.outer)}

def reject(f,why):
    try: f()
    except (OSError,ValueError) as exc:
        require(why in str(exc),"WRONG_ADVERSE "+str(exc))
    else: raise ValueError("ACCEPTED_ADVERSE "+why)

def recovery_qualification(phase):
    previous=read(HERE.parent/"RELEASE.json")
    require(sha(HERE.parent/"RELEASE.json")==
            "ef45554add1d46769ad177e24a6292a437e887eac8834a8934a9ea54e32d832b",
            "PREDECESSOR_ADMISSION_CHANGED")
    require(all(sha(HERE.parent/name)==h for name,h in previous.items()),
            "PREDECESSOR_ADMISSION_ARTIFACT_CHANGED")
    require(read(HERE/"PORTFOLIO.json")==read(HERE.parent/"PORTFOLIO.json"),"PORTFOLIO_CHANGED")
    operand=worker.failed_operand()
    before=set(SCRATCH.iterdir())
    old=worker.SCRATCH
    try:
        worker.SCRATCH=old.parent
        reject(guard,"WRONG_SCRATCH")
    finally:
        worker.SCRATCH=old
    original=worker.read
    def stale(path):
        data=original(path)
        if path.name=="SOURCE_FREEZE.json":
            data["sources"]["ipc350.py"]="0"*64
        return data
    try:
        worker.read=stale
        reject(guard,"STALE_SOURCES")
    finally:
        worker.read=original
    wrong=configuration("fixture","qual-ipc-lock",bits=operand)
    reject(lambda:worker.validate_record(wrong,"qual-ipc-lock"),"FIXTURE_SCIENCE_CONFUSION")
    require(before==set(SCRATCH.iterdir()),"PREWRITE_CREATED_OUTPUT")
    records=[]
    for key in FIXTURES:
        limits=FIX|({"substitutions":1} if key=="prefix" else {})
        cfg=configuration("fixture","qual-"+key,limits=limits)
        data,receipt=phase.run(cfg)
        expected="INCOMPLETE" if key in ("prefix","interrupt","wall") else "PASS"
        require(data is not None and data["status"]==expected,"FIXTURE_FAILED "+key)
        require(receipt["termination"]=={"interrupt":"interruption","wall":"wall"}.get(key),
                "WRONG_FIXTURE_STOP "+key)
        if key=="prefix":
            require(data["reason"]=="substitutions" and data["projection_cursor"],"MISSING_PREFIX_CURSOR")
        records.append({"key":key,"status":expected,"result_sha256":receipt["result_sha256"],
                        "receipt_sha256":sha(SCRATCH/cfg["id"]/"receipt.json")})
        print(key,expected,flush=True)
    basename=SCRATCH/"qual-reference"
    cfg=read(SCRATCH/"qual-reference.json")
    receipt=read(basename/"receipt.json")
    reject(lambda:validate_terminal(cfg,basename,receipt|{"termination":"wall"}),
           "TERMINATED_RESULT_CANNOT_BE_PROVISIONAL")
    reject(lambda:phase.run(cfg),"NONREPLACEMENT")
    reject(lambda:worker.validate_config(SCRATCH/"qual-reference.json","0"*64),"STALE_CONFIG")
    phase.save(SCRATCH/"QUALIFICATION.json",{"status":"EXECUTED_PASS","fixtures":records,
               "initial_release":sha(HERE.parent/"RELEASE.json"),"account":phase.account()})


def rerun(phase):
    worker.check_release(sha(HERE/"RELEASE.json"))
    failed=worker.failed_operand()
    slug="S2-r3-allocation-r4"
    cfg=configuration("allocation",slug,failed,
                      limits=ALLOCATION|{"events":ALLOCATION["events"]-10_000_000})
    phase.save(SCRATCH/"RERUN_START.json",{"scope":slug,"release":sha(HERE/"RELEASE.json"),
               "time":datetime.now(timezone.utc).isoformat()})
    result,receipt=phase.run(cfg)
    phase.save(SCRATCH/"RERUN_RESULT.json",{"scope":slug,"result":result,"receipt":receipt,
               "charged":result["counts"] if result is not None else cfg["limits"],
               "account":phase.account()})
    print(slug,result["status"] if result else "INCOMPLETE_UNSEALED",flush=True)


def main():
    guard()
    need=sys.argv[1:]
    native=bindings()
    with ExitStack() as stack:
        outer=outer_limits(native,stack)
        if need==["repair2"]:
            recovery_qualification(Phase(native,outer,"fixture"))
        elif need==["rerun"]:
            rerun(Phase(native,outer,"rerun"))
        else:
            raise ValueError("Expected the scoped repair or single rerun")


if __name__=="__main__":
    main()

