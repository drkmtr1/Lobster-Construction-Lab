"""D320 source-bound Discovery runner using the unchanged D280 worker supervisor."""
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
E=ROOT/"evidence/validation/D320_DIRECT_CIRCULAR_CLASSES"
FIXED_ATTEMPT="003"
Q=E/("qualification-"+FIXED_ATTEMPT)
D=E/"science-001"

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
from research.d311_global_release import admission
from research.d320_direct_classes import cohort, fixed, model, search


INTAKE=1796277367
DEADLINE=INTAKE+20*3600


def limits(events,inp,out,cpu,wall,named=0):
    return dict(events=events,input_mib=inp,output_mib=out,cpu_seconds=cpu,
                wall_seconds=wall,named_evaluations=named)


METER={
    "prepare":limits(12_000_000,96,6,150,150),
    "qualify":limits(15_000_000,128,6,260,240),
    "fixed":limits(10_000_000,48,3,98,130,100),
    "stale":limits(100_000,4,1,30,50),
    "interrupted":limits(500_000,24,1,30,50),
    "science_controller":limits(50_000_000,256,32,430,6905),
}
WORKER={"A":limits(498_000_000,58,14,169,280,2),
        "B":limits(14_998_000_000,116,28,1168,1750,2)}
PARENT={"A":limits(1_000_000,5,1,176,292),
        "B":limits(1_000_000,10,2,1193,1788)}
OUTER={"prepare":(150,150),"qualify":(260,240),"science":(4700,6950)}
METHOD=dict(schedule=list(cohort.SCHEDULE),conditional_B="completed A primary nonfinding",
            budgets=model.LIMITS,software_rails=model.RAILS,
            base="actual D290 core witness in both directions; exact named D293 banks",
            trade="same named original, complete-map dedup, one distinct-class transposition")
FIXED_METHOD={"rows":["FA","FB","FC","Fsingle","Fedge"],"mode":"disjoint fixed qualification"}


def sources():
    paths={"registration":E/"REGISTRATION.md","proof":E/"PROOFS.md","scope":E/"QUALIFICATION_APPLICABILITY.md",
           "source_limits":E/"SOURCE_LIMITS.md","acceptance":E/"D319_ACCEPTANCE.md"}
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
             runtime=runtime(),limits=METER,worker_limits=WORKER,parent_limits=PARENT,
             case=model.LIMITS,worker_commit=supervisor.COMMIT,deadline=DEADLINE)
    byte_count=sum(r["bytes"] for key in ("source","runtime") for r in got[key].values())
    meter.input+=byte_count
    require(meter.input<=meter.limits["input_mib"]*1024**2,"actual source and runtime reads within bound")
    meter.charge(1+byte_count//64)
    return got


def read_set(folder,meter,known=None):
    names={"originals":"ORIGINALS.json","operands":"OPERANDS.json","method":"CONFIG.json"}
    got={}
    seals={}
    for key,name in names.items():
        got[key],seals[key],_=meter.read(folder/name,None if known is None else known[key])
    return got,seals


def prepare(meter):
    # Reproduce the exact stale operand failure on the retained graph-only source.
    old_pin = "502707c6e936ed32e23974f62dec61389e816b4e32b0a7a41607194c4ecf700"
    graph_path = next(p for p in cohort.SOURCES if p.parent.name.startswith("D319"))
    rejected(lambda:meter.read(graph_path,old_pin),"source identity")
    _,corrected_pin,_ = meter.read(graph_path,cohort.SOURCES[graph_path])
    originals = cohort.roster(meter)
    frozen,_,_=meter.read(E/"ROSTER_AUDIT.json")
    original_set,seals=read_set(E,meter,frozen)
    require(original_set["originals"]==originals and frozen["stale_pin_rejected"]==old_pin
            and frozen["corrected_pin"]==corrected_pin,"existing frozen graph identities")
    operands = {"records":[cohort.sources(row,meter.charge) for row in originals["rows"]]}
    require(original_set["operands"]==operands and original_set["method"]==METHOD,
            "Repair 2 retains exact prelabel science operands and method")
    Q.mkdir()
    fixtures = cohort.fixtures()
    tiny = next(row for row in fixtures["rows"] if row["id"]=="FB")
    control=fixed.reverse_sources(tiny,meter.charge)
    meter.write(Q/"REPAIR_CONTROL.json",dict(orientation_maps=control["sources"],
                edges=control["edges"],rejected_equal_maps=True,science_starts=0,original_set=seals))
    meter.write(Q/"ORIGINALS.json",fixtures)
    meter.write(Q/"OPERANDS.json",{"purpose":"disjoint fixture operands constructed by the fixed evaluator"})
    meter.write(Q/"CONFIG.json",FIXED_METHOD)
    _,seals=read_set(Q,meter)
    meter.write(Q/"FREEZE.json",bindings(meter)|seals|{"phase":"fixed"})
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
    if mode in ("fixed","stale","interrupted"):
        base=Q
        require(identity==mode+"-"+FIXED_ATTEMPT,"fixed-only attempt identity")
        meter=Meter(METER[mode])
    else:
        require(mode=="science" and re.fullmatch(r"science-H(?:1|5|6)-[AB]",identity),
                "exact registered predicate identity")
        _,key,predicate=identity.split("-")
        require(key in METHOD["schedule"],"actual authorized original")
        base=D
        meter=Meter(WORKER[predicate])
    folder=base/identity
    with ExitStack() as stack:
        for p in (*sources().values(),base/"FREEZE.json",base/"ORIGINALS.json",base/"OPERANDS.json",base/"CONFIG.json"):
            native.locked_file(stack,p)
        conf,_,_=meter.read(base/"FREEZE.json",digest)
        for p in conf["runtime"]:
            native.locked_file(stack,EXE.parent/p)
        admitted={k:conf[k] for k in ("originals","operands","method","phase")}
        if mode=="science":
            admitted |= {k:conf[k] for k in ("qualified","readiness","reviewed")}
            native.locked_file(stack,E/"ADMISSION_REVIEWS.md")
            require(sha256(read_raw(E/"ADMISSION_REVIEWS.md",meter)).hexdigest()==conf["reviewed"],
                    "independent review evidence admission")
            for path,keyname in ((Q/"QUALIFIED.json","qualified"),(E/"DISCOVERY_READY.json","readiness")):
                native.locked_file(stack,path)
                meter.read(path,conf[keyname])
        require(conf==bindings(meter)|admitted,"exact admitted closure")
        data,seals=read_set(base,meter,conf)
        require(mode!="stale","stale mode cannot admit")
        if mode=="interrupted":
            meter.write(folder/"unsealed.json",{"promoted":False})
        admission.publish(folder/"admission.json",dict(pid=getpid(),mode=mode,freeze=digest,
                                                       originals=seals["originals"]),meter)
        require(native.wait(int(gate2),27000),"controller admission gate")
        if mode=="fixed":
            require(data["method"]==FIXED_METHOD and data["originals"]==cohort.fixtures(),
                    "fixed-only approved inputs")
            meter.fixed_counters=dict(maps=0,trials=0,generated=0,expanded=0)
            result=fixed.exercise(data["originals"],meter,folder)
            result["shared_fixed_counts"]=meter.fixed_counters
        else:
            require(conf["phase"]=="science" and data["method"]==METHOD,"exact admitted science method")
            meter.charge(1700)
            record=next(r for r in data["operands"]["records"] if r["id"]==key)
            row=next(r for r in data["originals"]["rows"] if r["id"]==key)
            require(record["id"]==row["id"],"same independently frozen graph and source")
            cohort.inspect(row,meter.charge)
            result=search.execute(row,record,predicate,meter)
        require(meter.named<=meter.limits["named_evaluations"],"actual bounded verifier count")
        meter.write(folder/"RESULT.json",result)
        if mode=="fixed":
            check_existing(folder/"RESULT.json",meter)
        files={}
        for p in sorted(folder.glob("*.json")):
            _,seal,size=meter.read(p)
            files[p.name]=dict(sha256=seal,bytes=size)
        require(conf==bindings(meter)|admitted,"source and runtime identity at checkpoint")
        meter.write(folder/"receipt.json",meter.measurements()|dict(status="PASS",freeze=digest,
                    bindings=files,accounting_scope="snapshot before terminal receipt write"))


def qualify(meter):
    roster,_,_=meter.read(E/"ROSTER_AUDIT.json")
    read_set(E,meter,roster)
    _,fix=read_set(Q,meter)
    require(roster["status"]=="PASS" and roster["science_starts"]==0,"exact prelabel original roster")
    _,freeze,_=meter.read(Q/"FREEZE.json")
    seals={}
    for mode in ("fixed","stale","interrupted"):
        destination=Q/(mode+"-"+FIXED_ATTEMPT)
        supervisor.launch(ROOT,destination,EXE,Path(__file__).resolve(),mode,freeze,fix["originals"],meter)
        archive,seal,_=meter.read(destination/"archive.json")
        require(archive["stats"]["lifetime"]==1 and archive["stats"]["active"]==0
                and archive["commit_caps"]==[supervisor.COMMIT]*2,"contained fixed lifecycle")
        seals[mode]=seal
        if mode=="fixed":
            receipt,_,_=meter.read(destination/"receipt.json",archive["receipt"])
            require(set(receipt["bindings"])=={"RESULT.json","admission.json","native-admission-observations.json"},
                    "exact fixed receipt roster")
            result,_,_=meter.read(destination/"RESULT.json",receipt["bindings"]["RESULT.json"]["sha256"])
            require(result["science_starts"]==0 and result["fixture_invocations"]+2<=24
                    and all(x<=1_000_000 for x in result["shared_fixed_counts"].values()),
                    "bounded fixed controls and native adverses")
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


def launch_predicate(key,predicate,seal,orig,meter):
    sub=D/(f"science-{key}-{predicate}")
    attempt=Meter(PARENT[predicate])
    cpu0,wall0=process_time(),perf_counter()
    try:
        supervisor.launch(ROOT,sub,EXE,Path(__file__).resolve(),"science",seal,orig,attempt)
        native_result,archive_sha,_=attempt.read(sub/"archive.json")
        receipt,_,rs=attempt.read(sub/"receipt.json",native_result["receipt"])
        raw,_,_=attempt.read(sub/"RESULT.json",receipt["bindings"]["RESULT.json"]["sha256"])
        limit=model.LIMITS[predicate]
        require(raw["id"]==key and raw["predicate"]==predicate and raw["status"] in {
                "PROVISIONAL_PRIMARY_NONFINDING","PROVISIONAL_POSITIVE","INCOMPLETE"},
                "exact terminal predicate")
        require(all(v<=limit[k] for k,v in raw["counts"].items()) and raw["events"]<=limit["events"],
                "actual prospective predicate rails")
        require(native_result["stats"]["active"]==0 and native_result["stats"]["lifetime"]==1,
                "native serial worker drained")
        cpu=(native_result["stats"]["user"]+native_result["stats"]["kernel"])/native.TICKS
        worker_events=receipt["events"]+1+rs//64
        def totals():
            return dict(cpu_seconds=cpu+process_time()-cpu0,wall_seconds=perf_counter()-wall0,
                        events=worker_events+attempt.events,input_bytes=receipt["input_bytes"]+attempt.input,
                        output_bytes=receipt["output_bytes"]+rs+attempt.output)
        attempt.write(sub/"CASE.json",totals()|dict(archive=archive_sha,worker=worker_events,
                      parent=attempt.measurements(),scope="snapshot before final CASE write"))
        case=totals()
        require(all(case[k]<limit[k] for k in ("cpu_seconds","wall_seconds")) and case["events"]<=limit["events"]
                and case["input_bytes"]<=limit["input_mib"]*1024**2 and case["output_bytes"]<=limit["output_mib"]*1024**2,
                "combined A/B predicate limits including final receipt")
        return raw,case
    finally:
        meter.input+=attempt.input
        meter.output+=attempt.output
        require(meter.input<=meter.limits["input_mib"]*1024**2 and meter.output<=meter.limits["output_mib"]*1024**2,
                "shared lifecycle I/O")
        meter.charge(attempt.events)


def science(meter):
    ready,readiness,_=meter.read(E/"DISCOVERY_READY.json")
    from_review=ready["reviews"]
    require(sha256(read_raw(E/"ADMISSION_REVIEWS.md",meter)).hexdigest()==from_review,"exact independent reviews")
    qualified,qual,_=meter.read(Q/"QUALIFIED.json",ready["qualified"])
    roster,_,_=meter.read(E/"ROSTER_AUDIT.json",ready["roster_audit"])
    require(qualified["status"]==roster["status"]=="PASS" and ready["scope"]==ready["implementation"]=="PASS",
            "executed D.1 and both independent dispositions")
    tested,_,_=meter.read(Q/"FREEZE.json",qualified["freeze"])
    active=bindings(meter)
    require(all(tested[k]==v for k,v in active.items()),"same qualified closure")
    data,seals=read_set(E,meter,ready)
    require(all(roster[k]==v for k,v in seals.items()) and data["method"]==METHOD,"exact admitted data")
    require([r["id"] for r in data["originals"]["rows"]]==METHOD["schedule"]
            and [r["id"] for r in data["operands"]["records"]]==METHOD["schedule"],
            "exact authorized original list")
    # Even counting all raw edge pairs and using all signs, these graphs fit the shared
    # map and placement rails. Dedup and stopped prefixes can only reduce them.
    map_bound=placement_bound=0
    for n,s in cohort.SCHEDULE.values():
        maps=2+(n-1)*(n-2)
        map_bound+=maps
        placement_bound+=maps*n*(1<<s)
    require(map_bound<=800 and placement_bound<8_000_000,"prospective whole initial menu envelope")
    D.mkdir()
    for key,name in (("originals","ORIGINALS.json"),("operands","OPERANDS.json"),("method","CONFIG.json")):
        meter.write(D/name,data[key])
    read_set(D,meter,seals)
    meter.write(D/"FREEZE.json",active|seals|dict(phase="science",qualified=qual,readiness=readiness,reviewed=from_review))
    _,seal,_=meter.read(D/"FREEZE.json")
    cases={}
    status={}
    counts=dict(maps=0,trials=0,generated=0,expanded=0)
    unvisited={}
    phase_end=perf_counter()+6770

    def record():
        return dict(freeze=seal,starts=len(status),cases=cases,case_counts=counts,
                    terminal_status=status,unvisited=unvisited,
                    raw_map_bound=map_bound,raw_placement_bound=placement_bound)

    def release(key,predicate):
        allowance=model.LIMITS[predicate]["wall_seconds"]
        name=f"{key}-{predicate}"
        require(time()+allowance+1800<DEADLINE and perf_counter()+allowance<phase_end,
                "phase and absolute closeout reserve")
        meter.write(D/("START-"+name+".json"),record() | dict(next=name))
        raw,case=launch_predicate(key,predicate,seal,seals["originals"],meter)
        cases[name]=case
        status[name]=raw["status"]
        for k in counts:
            counts[k]+=raw["counts"][k]
        return raw

    for key in METHOD["schedule"]:
        a=release(key,"A")
        if a["status"]=="PROVISIONAL_PRIMARY_NONFINDING":
            release(key,"B")
        else:
            unvisited[key+"-B"]="A positive" if a["status"]=="PROVISIONAL_POSITIVE" else "A incomplete"
    require(len(cases)<=6 and counts["maps"]<=800
            and all(counts[k]<=8_100_000 for k in ("trials","generated","expanded")),
            "initial science aggregate counters")
    totals={k:sum(v[k] for v in cases.values()) for k in ("events","input_bytes","output_bytes")}
    require(totals["events"]+meter.events<50_000_000_000 and totals["input_bytes"]+meter.input<1024*1024**2
            and totals["output_bytes"]+meter.output<256*1024**2,"initial science aggregate headroom")
    meter.write(D/"CONTROLLER.json",meter.measurements() | record() | dict(status="PASS",
                 scope="case totals include CASE and worker receipt writes; controller snapshot precedes final write"))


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
    require(time()+wall+(1800 if phase=="science" else 0)<DEADLINE,"absolute campaign launch boundary")
    suffix="" if phase=="science" else "-"+FIXED_ATTEMPT
    target=E/("OUTER-"+phase.upper()+suffix+".json")
    require(not target.exists(),"fresh outer stage lifecycle")
    meter=Meter(limits(500_000,4,2,60,wall+10))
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
            expected=(1+meter.read(D/"CONTROLLER.json")[0]["starts"] if phase=="science"
                      else {"prepare":1,"qualify":4}[phase])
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
