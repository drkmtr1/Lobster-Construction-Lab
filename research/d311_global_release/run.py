"""D311 source-bound Discovery runner using the unchanged D280 worker supervisor."""
from contextlib import ExitStack
from hashlib import sha256
from importlib.machinery import PathFinder
from os import getpid
from pathlib import Path
import re
import sys
from time import perf_counter, process_time, time

ROOT=Path(__file__).resolve().parents[2]
EXE=ROOT/".venv/d269-runtime/python.exe"
E=ROOT/"evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION"
FIXED_ATTEMPT="003"
Q=E/("qualification-"+FIXED_ATTEMPT)
D=E/"science-002"

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
        and not sys.flags.optimize and sys.pycache_prefix is None):
    raise ValueError("isolated, no cache writes, no optimization")


def no_cache(p):
    if p.with_suffix(".pyc").exists() or list((p.parent/"__pycache__").glob(p.stem+".*.pyc")):
        raise ValueError("compiled repository import candidate: "+p.name)


class SourceFinder:
    @staticmethod
    def find_spec(fullname,path=None,target=None):
        spec=PathFinder.find_spec(fullname,path,target)
        if spec and spec.origin:
            p=Path(spec.origin).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                if p.suffix!=".py":
                    raise ValueError("repository Python source required")
                no_cache(p)
        return spec


sys.meta_path[sys.meta_path.index(PathFinder)]=SourceFinder
sys.path.insert(0,str(ROOT))
from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding
from research.d269_transfer_orders.run import runtime, pipe_bytes
from research.d280_signed_rounding import supervisor
from research.d284_dormant_banks.audit import check_binding, require
from research.d293_compact_spectrum.fixed import rejected
from research.d311_global_release import admission, cohort, discover, fixed

CASE = {"primary":discover.PRIMARY,"audit":discover.AUDIT}
# Continuous Honolulu intake was conservatively anchored at 12:42 on December 2.
DEADLINE = 1796344920


def limits(events, inp, out, cpu, wall, named=0):
    return dict(events=events,input_mib=inp,output_mib=out,cpu_seconds=cpu,
                wall_seconds=wall,named_evaluations=named)


METER = {
    "prepare":limits(4_000_000,96,16,240,360),
    "qualify":limits(5_000_000,96,12,180,420),
    "fixed":limits(2_000_000,32,2,80,120,1000),
    "stale":limits(100_000,4,1,30,50),
    "interrupted":limits(400_000,24,1,30,50),
    "science_controller":limits(100_000_000,2048,32,500,21000),
    "science":limits(146_000_000,48,2,112,225,1000),
    "science_parent":limits(500_000,12,0.5,117,233),
}
OUTER = {"prepare":(300,420),"qualify":(340,480),"science":(8400,20000)}
METHOD = {"inputs":72,"generated_quotients":0,"case":CASE,
          "gap_order":"0,m,then ascending interiors","primary":"label-first bounded retention search",
          "audit":"independent direct geometry, host-subset matching and literal receipt checks"}
FIXED_METHOD = {"fixed":[f"F{i}" for i in range(1,6)],"scope":"disjoint fixed inputs only"}


def sources():
    paths={"registration":E/"REGISTRATION.md","proof":E/"PROOFS.md",
           "acceptance":E/"D310_ACCEPTANCE.md", "fixed_math":E/"FIXED_MATH.md",
           "recovery":E/"repair-02/RECOVERY.json"}
    for mod in tuple(sys.modules.values()):
        name=getattr(mod,"__file__",None)
        if name:
            p=Path(name).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                no_cache(p)
                paths[p.relative_to(ROOT).as_posix()]=p
    return paths


def bindings(meter):
    inputs=sources()
    got=dict(source=binding(inputs),source_paths={key:p.relative_to(ROOT).as_posix() for key,p in inputs.items()},
             runtime=runtime(),limits=METER,case=CASE,worker_commit=supervisor.COMMIT,deadline=DEADLINE)
    byte_count=sum(r["bytes"] for key in ("source","runtime") for r in got[key].values())
    meter.input+=byte_count
    require(meter.input<=meter.limits["input_mib"]*1024**2,"source and runtime read budget")
    meter.charge(1+byte_count//64)
    return got


def prepare(meter):
    originals = cohort.roster(meter)
    require(meter.read(E/"ORIGINALS.json")[0]==originals and
            meter.read(E/"CONFIG.json")[0]==METHOD,"same frozen roster and method on defect-only re-admission")
    _, orig, _ = meter.read(E/"ORIGINALS.json")
    _, method, _ = meter.read(E/"CONFIG.json")
    require(meter.read(E/"ROSTER_AUDIT.json")[0]=={"status":"PASS","originals":orig,"method":method,
            "original_count":len(originals["rows"]),"input_count":72},"same immutable prelabel audit")
    Q.mkdir()
    fixtures = cohort.fixtures()
    meter.charge(8000)
    meter.write(Q/"ORIGINALS.json", fixtures)
    meter.write(Q/"CONFIG.json", FIXED_METHOD)
    _, orig, _ = meter.read(Q/"ORIGINALS.json")
    _, seed, _ = meter.read(Q/"CONFIG.json")
    meter.write(Q/"FREEZE.json",bindings(meter)|{"originals":orig,"method":seed,"phase":"fixed"})
    meter.write(Q/"PREPARATION.json",meter.measurements())


def check_existing(path,meter):
    # Controller-side receipt failure controls apply to bytes, not only parsed metadata.
    _,seal,_=meter.read(path)
    try:
        meter.write(path,{"overwrite":True})
    except FileExistsError:
        meter.read(path,seal)
    else:
        raise ValueError("output replacement succeeded")


def read_raw(path,meter):
    size=path.stat().st_size
    meter.input+=size
    require(meter.input<=meter.limits["input_mib"]*1024**2,"raw byte budget")
    data=path.read_bytes()
    require(len(data)==size,"stable raw bytes")
    meter.charge(1+size//64)
    return data


def worker(mode,digest,identity,gate1,gate2):
    require(all(int(g)>0 for g in (gate1,gate2)) and gate1!=gate2,"distinct native wait handles")
    require(native.wait(int(gate1),23000),"creation membership gate")
    meter=Meter(METER[mode])
    if mode in ("fixed","stale","interrupted"):
        base=Q
        require(identity==mode+"-"+FIXED_ATTEMPT,"fixed-only attempt")
    else:
        require(mode=="science" and re.fullmatch(r"science-C[1-4]-[12]-e[1-6]-(negative|positive)",identity),"exact registered science identity")
        base=D
    folder=base/identity
    with ExitStack() as stack:
        for p in (*sources().values(),base/"FREEZE.json",base/"ORIGINALS.json",base/"CONFIG.json"):
            native.locked_file(stack,p)
        conf,_,_=meter.read(base/"FREEZE.json",digest)
        for p in conf["runtime"]:
            native.locked_file(stack,EXE.parent/p)
        admitted={k:conf[k] for k in ("originals","method","phase")}
        if mode=="science":
            admitted |= {k:conf[k] for k in ("qualified","readiness","reviewed")}
            native.locked_file(stack,E/"ADMISSION_REVIEWS_003.md")
            require(sha256(read_raw(E/"ADMISSION_REVIEWS_003.md",meter)).hexdigest()==conf["reviewed"],
                    "review evidence retained under native admission")
            for path,key in ((Q/"QUALIFIED.json","qualified"),(E/"DISCOVERY_READY_003.json","readiness")):
                native.locked_file(stack,path)
                meter.read(path,conf[key])
        require(conf==bindings(meter)|admitted,"exact admitted closure")
        originals,_,_=meter.read(base/"ORIGINALS.json",conf["originals"])
        method,_,_=meter.read(base/"CONFIG.json",conf["method"])
        require(mode!="stale","stale mode cannot admit")
        if mode=="interrupted":
            meter.write(folder/"unsealed.json",{"promoted":False})
        admission.publish(folder/"admission.json",dict(pid=getpid(),mode=mode,freeze=digest,
                                                 originals=conf["originals"]),meter)
        require(native.wait(int(gate2),27000),"controller admission gate")
        if mode=="fixed":
            require(method==FIXED_METHOD and originals==cohort.fixtures(),"fixed literal inputs only")
            result=fixed.exercise(originals,meter,folder)
        else:
            require(mode==conf["phase"]=="science" and method==METHOD,"exact admitted release")
            key=identity.removeprefix("science-")
            meter.charge(30_000)
            row,stream,item=cohort.get(originals,key)
            meter.named += 1
            result=discover.execute(row,stream,item,meter)
        require(meter.named<=meter.limits["named_evaluations"],"bounded checker use")
        meter.write(folder/"RESULT.json",result)
        if mode=="fixed":
            check_existing(folder/"RESULT.json",meter)
        seals={}
        for p in sorted(folder.glob("*.json")):
            _,sha,size=meter.read(p)
            seals[p.name]=dict(sha256=sha,bytes=size)
        require(conf==bindings(meter)|admitted,"source and runtime unchanged at checkpoint")
        record=meter.measurements()|dict(status="PASS",freeze=digest,bindings=seals,
                                        accounting_scope="snapshot before this final receipt write")
        meter.write(folder/"receipt.json",record)


def qualify(meter):
    check, _, _ = meter.read(E/"ROSTER_AUDIT.json")
    meter.read(E/"ORIGINALS.json", check["originals"])
    meter.read(E/"CONFIG.json", check["method"])
    require(check["status"] == "PASS" and check["original_count"] == 8 and
            check["input_count"] == 72, "independently verified literal freeze")
    _,orig,_=meter.read(Q/"ORIGINALS.json")
    _,freeze,_=meter.read(Q/"FREEZE.json")
    seals={}
    for mode in ("fixed","stale","interrupted"):
        destination=Q/(mode+"-"+FIXED_ATTEMPT)
        supervisor.launch(ROOT,destination,EXE,Path(__file__).resolve(),mode,freeze,orig,meter)
        archive,seal,_=meter.read(destination/"archive.json")
        require(archive["stats"]["lifetime"]==1 and archive["stats"]["active"]==0
                and archive["commit_caps"]==[supervisor.COMMIT]*2,"contained fixture lifetime")
        seals[mode]=seal
        if mode=="fixed":
            receipt,_,_=meter.read(destination/"receipt.json",archive["receipt"])
            require(set(receipt["bindings"])=={"RESULT.json","admission.json","native-admission-observations.json"},
                    "exact fixture receipt roster")
            raw={k:read_raw(destination/k,meter) for k in receipt["bindings"]}
            check_binding(receipt,raw)
            rejected(lambda:check_binding({},raw),"malformed receipt bindings")
            raw["RESULT.json"]=b" "+raw["RESULT.json"][1:]
            rejected(lambda:check_binding(receipt,raw),"receipt SHA-256 mismatch")
        else:
            require(archive["receipt"] is None and not (destination/"receipt.json").exists(),
                    "unreleased adverse lifecycle")
    meter.write(Q/"QUALIFIED.json",dict(status="PASS",freeze=freeze,archives=seals,science_starts=0))
    meter.write(Q/"CONTROLLER.json",meter.measurements())


def recovery_plan(rows, originals, meter):
    """Bind continuation to the immutable first 001 launch and exact new schedule."""
    where = E/"repair-02"/"RECOVERY.json"
    plan, _, _ = meter.read(where)
    old = E/"science-001"
    prior, _, _ = meter.read(E/"OUTER-SCIENCE.json", plan["old_outer"])
    meter.read(E/"DISCOVERY_READY.json", plan["old_ready"])
    meter.read(old/"FREEZE.json", plan["old_freeze"])
    meter.read(old/"ORIGINALS.json", originals)
    original_order = [x["key"] for x in rows["inputs"]]
    done = list(plan["completed"])
    failed = plan["invalidated"]
    unseen = plan["unstarted"]
    require(originals==plan["originals"] and original_order==done+[failed]+unseen
            and len(done)==3 and failed=="C1-1-e2-positive" and len(unseen)==68
            and plan["count_initial_already"]==4 and plan["count_initial_remaining"]==68
            and plan["conditional_rerun"]==1
            and prior["status"]=="FAILED" and prior["native"]["lifetime"]==5
            and prior["native"]["active"]==0,
            "declared exact continuation, not a new initial tranche")
    for key in done:
        folder=old/("science-"+key)
        for name, file in (("case","CASE.json"),("archive","archive.json"),
                           ("result","RESULT.json"),("receipt","receipt.json")):
            meter.read(folder/file,plan["completed"][key][name])
    folder=old/("science-"+failed)
    meter.read(folder/"admission.json",plan["admission"])
    failure,_,_=meter.read(folder/"supervisor-failure.json",plan["failure"])
    require("unstable input" in failure["error"] and all(not (folder/n).exists()
            for n in ("native-admission-observations.json","receipt.json","RESULT.json","CASE.json")),
            "exact failed launch before second gate")
    require(all(not (old/("science-"+key)).exists() for key in unseen), "never replay started inputs")
    return [x for x in rows["inputs"] if x["key"] not in done], failed, plan["initial_phase_end"]


def science(meter):
    ready, readiness, _ = meter.read(E/"DISCOVERY_READY_003.json")
    from_review = ready["reviews"]
    require(sha256(read_raw(E/"ADMISSION_REVIEWS_003.md",meter)).hexdigest()==from_review,"exact independent reviews")
    qualified, qual, _ = meter.read(Q/"QUALIFIED.json",ready["qualified"])
    roster_audit, _, _ = meter.read(E/"ROSTER_AUDIT.json",ready["roster_audit"])
    require(qualified["status"]==roster_audit["status"]=="PASS" and
            ready["scope"]==ready["implementation"]=="PASS","actual D.1 admission")
    bound, _, _ = meter.read(Q/"FREEZE.json",qualified["freeze"])
    active=bindings(meter)
    require(all(bound[k]==v for k,v in active.items()),"exact qualified closure")
    rows, originals, _ = meter.read(E/"ORIGINALS.json",ready["originals"])
    method, config, _ = meter.read(E/"CONFIG.json",ready["method"])
    require(method==METHOD and (originals,config)==(roster_audit["originals"],roster_audit["method"])
            and len(rows["inputs"])==72 and len(rows["rows"])==8,"exact registered frozen inputs")
    todo,bad,phase_end = recovery_plan(rows,originals,meter)
    D.mkdir()
    meter.write(D/"ORIGINALS.json",rows)
    meter.write(D/"CONFIG.json",method)
    _,orig,_=meter.read(D/"ORIGINALS.json",originals)
    _,seed,_=meter.read(D/"CONFIG.json",config)
    meter.write(D/"FREEZE.json",active|dict(phase="science",originals=orig,method=seed,
                 qualified=qual,readiness=readiness,reviewed=from_review))
    _,seal,_=meter.read(D/"FREEZE.json")
    case_checks={}
    for item in todo:
        require(time()+240<phase_end and time()+240+10800<DEADLINE,"absolute boundary and closeout reserve")
        key=item["key"]
        sub=D/("science-"+key)
        attempt=Meter(METER["science_parent"])
        cpu0,wall0=process_time(),perf_counter()
        try:
            supervisor.launch(ROOT,sub,EXE,Path(__file__).resolve(),"science",seal,orig,attempt)
            native_result,archive_sha,_=attempt.read(sub/"archive.json")
            receipt,_,size=attempt.read(sub/"receipt.json",native_result["receipt"])
            result,_,_=attempt.read(sub/"RESULT.json",receipt["bindings"]["RESULT.json"]["sha256"])
            require(result["key"]==key and result["ordinal"]==item["ordinal"] and
                    result["status"] in {"complete","INCOMPLETE"},"exact terminal input receipt")
            if result["status"]=="INCOMPLETE":
                require(bool(result["interrupted"]),"preserved nested cap scope")
            cpu=(native_result["stats"]["user"]+native_result["stats"]["kernel"])/native.TICKS
            case=dict(cpu_seconds=cpu+process_time()-cpu0,wall_seconds=perf_counter()-wall0,
                      events=receipt["events"]+1+size//64+attempt.events,
                      input_bytes=receipt["input_bytes"]+attempt.input,
                      output_bytes=receipt["output_bytes"]+size+attempt.output)
            require(case["cpu_seconds"]<120 and case["wall_seconds"]<240 and
                    case["events"]<150_000_000 and case["input_bytes"]<64*1024**2 and
                    case["output_bytes"]<3*1024**2,"actual combined per-input margins")
            case["charge_class"] = "invalidation" if key==bad else "initial continuation"
            attempt.write(sub/"CASE.json",case|{"archive":archive_sha,"parent":attempt.measurements()})
            case_checks[key]=case
        finally:
            meter.input+=attempt.input
            meter.output+=attempt.output
            require(meter.input<=meter.limits["input_mib"]*1024**2 and
                    meter.output<=meter.limits["output_mib"]*1024**2,"controller aggregate I/O")
            meter.charge(attempt.events)
    meter.write(D/"CONTROLLER.json",meter.measurements()|dict(status="PASS",phase="science",
                freeze=seal,starts=len(case_checks),cases=case_checks))


def controller(phase,gate1,gate2):
    require(phase in OUTER and int(gate1)!=int(gate2),"exact bounded controller mode")
    require(native.wait(int(gate1),20000) and native.wait(int(gate2),20000),"controller native admission")
    meter=Meter(METER['science_controller' if phase=='science' else phase])
    actions={"prepare":prepare,"qualify":qualify}
    if phase in actions:
        actions[phase](meter)
    else:
        science(meter)


def boot(phase):
    """Launch only. Actual controller and worker are in a native Job before execution."""
    cpu,wall=OUTER[phase]
    meter=Meter(limits(500_000,4,2,60,wall+10))
    require(time()+wall<DEADLINE,"absolute campaign launch boundary")
    if phase=="science":
        plan,_,_=meter.read(E/"repair-02/RECOVERY.json")
        wall=min(wall,int(plan["initial_phase_end"]-time())-5)
        require(wall>=240,"continuous initial phase headroom")
    suffix="-CONTINUATION-002" if phase=="science" else "-"+FIXED_ATTEMPT
    target=E/("OUTER-"+phase.upper()+suffix+".json")
    require(not target.exists(),"fresh outer stage lifecycle")
    start=perf_counter()
    with ExitStack() as stack:
        job=stack.enter_context(native.Owned(native.CreateJob(None,None)))
        settings=native.ExtendedLimit()
        settings.basic.flags=supervisor.FLAGS
        settings.basic.active_limit=2
        settings.basic.job_user=int((cpu-4)*native.TICKS)
        settings.process_memory=supervisor.COMMIT
        settings.job_memory=2*supervisor.COMMIT
        native.check(native.SetJob(job.handle,native.EXTENDED_LIMIT,native.OUT(settings),native.ct.sizeof(settings)))
        got=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
        require(got.basic.flags==settings.basic.flags and got.basic.active_limit==2
                and got.basic.job_user==settings.basic.job_user
                and got.process_memory==supervisor.COMMIT and got.job_memory==2*supervisor.COMMIT,
                "actual outer controller and group commitment limits")
        startup={}
        supervisor.detached_startup(stack,job.handle,EXE,ROOT,Path(__file__).resolve(),
                                    ["controller",phase],startup)
        process=startup["process"].handle
        require(native.in_job(process,job.handle) and native.job_pids(job.handle)=={
            "reported_assigned":1,"pids":[startup["pid"]]},"controller creation membership")
        require(native.ResumeThread(startup["thread"].handle)==1,"suspended controller start")
        for gate in startup["gates"]:
            native.check(native.SetEvent(gate.handle))
        timed_out=False
        try:
            while not native.wait(process,80):
                meter.charge()
                sample=native.accounting(job.handle)
                if (perf_counter()-start>=wall-4 or
                        (sample["user"]+sample["kernel"])/native.TICKS>=cpu-4):
                    timed_out=True
                    native.stop_worker(job.handle,process)
                    break
        except Exception:
            native.stop_worker(job.handle,process)
            raise
        require(native.wait(process,4000),"terminal controller wait")
        info=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
        account=native.accounting(job.handle)
        peak=[info.peak_process,info.peak_job]
        require(account["active"]==0 and 0<peak[0]<=supervisor.COMMIT and
                0<peak[1]<=2*supervisor.COMMIT,"controller-group drain and commitment")
        require((account["user"]+account["kernel"])/native.TICKS<cpu,
                "combined native group CPU ceiling")
        code=native.exit_code(process)
        if code==0 and not timed_out:
            expected={"prepare":1,"qualify":4,"science":70}[phase]
            require(account["lifetime"]==expected,"exact controller and nested worker lifetime count")
        output=pipe_bytes(startup["source"].handle,8192,closed=True).decode(errors="replace")
        data=dict(phase=phase,status="PASS" if code==0 and not timed_out else "FAILED",
                  native=account,commit_caps=[supervisor.COMMIT,2*supervisor.COMMIT],
                  peak_commit=peak,wall_seconds=perf_counter()-start,controller_output=output,
                  bootstrap=meter.measurements())
        meter.write(target,data)
        require(code==0 and not timed_out,"outer controller did not finish successfully")
        print(phase,data["status"],peak,account)


def main():
    require(Path.cwd().resolve()==ROOT and Path(sys.executable).resolve()==EXE,"actual checkout/runtime")
    args=sys.argv[1:]
    if len(args)==1 and args[0] in OUTER:
        boot(args[0])
    elif len(args)==4 and args[0]=="controller":
        controller(*args[1:])
    elif len(args)==6 and args[0]=="worker" and re.fullmatch(r"[a-f0-9]{64}",args[2]):
        worker(*args[1:])
    else:
        raise ValueError("unregistered process role")


if __name__=="__main__":
    main()
