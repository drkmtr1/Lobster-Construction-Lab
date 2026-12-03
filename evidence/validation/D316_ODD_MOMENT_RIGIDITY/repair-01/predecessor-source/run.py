"""D316 source-bound Discovery runner using the unchanged D280 worker supervisor."""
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
E=ROOT/"evidence/validation/D316_ODD_MOMENT_RIGIDITY"
FIXED_ATTEMPT="001"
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
from research.d316_residual import cohort, fixed, model, search



INTAKE=1796267793
PREP_END=INTAKE+4*3600
DEADLINE=INTAKE+20*3600
CASE={"counts":model.CAP,"frame":model.FRAME,"audit":model.AUDIT,
      "region_trials":model.TRIALS,"shares":model.SHARES,"lifecycle_events":20_000_000,
      "regions":{x:list(y) for x,y in model.RAILS.items()},
      "cpu_seconds":480,"wall_seconds":720,"read_mib":96,"write_mib":12}


def limits(events,inp,out,cpu,wall,named=0):
    return dict(events=events,input_mib=inp,output_mib=out,cpu_seconds=cpu,
                wall_seconds=wall,named_evaluations=named)


METER={
    "prepare":limits(5_000_000,96,16,240,360),
    "qualify":limits(12_000_000,128,16,250,420),
    "fixed":limits(7_000_000,48,2,95,130,128),
    "stale":limits(100_000,4,1,30,50),
    "interrupted":limits(500_000,24,1,30,50),
    "science_controller":limits(75_000_000,1024,32,470,10200),
    "science":limits(498_000_000,80,9,454,684,16),
    "science_parent":limits(1_000_000,12,2,472,708),
}
OUTER={"prepare":(300,420),"qualify":(340,480),"science":(3400,10200)}
METHOD={"schedule":[f"H{i}" for i in range(1,7)],"case":CASE,
        "primary":"lex first balanced mask, greedy exact extrema, first oriented D290 and stable folded partition",
        "audit":"separate named matching/count/order, literal lane and allocation audit; optional direct L recheck",
        "transition":"W only after completed L nonfinding on the same frame; local cap leaves later registered frames eligible"}
FIXED_METHOD={"fixed":["Fsingle","Fedge","Fperfect","Fodd","Fstar","Fstrict","Freflect"],
              "scope":"disjoint fixed controls only"}


def sources():
    paths={"registration":E/"REGISTRATION.md","proof":E/"PROOFS.md",
           "acceptance":E/"D315_ACCEPTANCE.md","scope":E/"QUALIFICATION_APPLICABILITY.md"}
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
    originals=cohort.roster(meter)
    meter.write(E/"ORIGINALS.json",originals)
    meter.write(E/"CONFIG.json",METHOD)
    _,orig,_=meter.read(E/"ORIGINALS.json")
    _,method,_=meter.read(E/"CONFIG.json")
    meter.write(E/"ROSTER_AUDIT.json",dict(status="PASS",originals=orig,method=method,scheduled_count=6,
                original_count=len(originals["rows"]),skipped_count=len(originals["skipped"])))
    Q.mkdir()
    fixtures=cohort.fixtures()
    for row in fixtures["rows"]:
        cohort.inspect(row,meter.charge)
    meter.write(Q/"ORIGINALS.json",fixtures)
    meter.write(Q/"CONFIG.json",FIXED_METHOD)
    _,orig,_=meter.read(Q/"ORIGINALS.json")
    _,seed,_=meter.read(Q/"CONFIG.json")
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
        require(mode=="science" and re.fullmatch(r"science-H[1-6]",identity),"exact registered science identity")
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
            native.locked_file(stack,E/"ADMISSION_REVIEWS.md")
            require(sha256(read_raw(E/"ADMISSION_REVIEWS.md",meter)).hexdigest()==conf["reviewed"],
                    "review evidence retained under native admission")
            for path,key in ((Q/"QUALIFIED.json","qualified"),(E/"DISCOVERY_READY.json","readiness")):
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
        if mode == "fixed":
            require(method == FIXED_METHOD and originals == cohort.fixtures(), "literal fixed-only operands")
            result = fixed.exercise(originals, meter, folder)
        else:
            require(mode == conf["phase"] == "science" and method == METHOD, "exact admitted science mode")
            key = identity.removeprefix("science-")
            meter.charge(1500)
            row=next(r for r in originals["rows"] if r["id"]==key)
            cohort.inspect(row,meter.charge)
            result=search.execute(row,meter)
        require(meter.named <= meter.limits["named_evaluations"], "exact bounded certificate count")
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
    require(check["status"] == "PASS" and check["scheduled_count"] == 6 and check["original_count"] + check["skipped_count"] == 6, "independently verified literal freeze")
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
            fixed_result,_,_=meter.read(destination/"RESULT.json",receipt["bindings"]["RESULT.json"]["sha256"])
            require(fixed_result["science_starts"]==0 and fixed_result["controls"]+9<=64,
                    "all fixed and lifecycle controls bounded")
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




def science(meter):
    ready,readiness,_=meter.read(E/"DISCOVERY_READY.json")
    from_review=ready["reviews"]
    require(sha256(read_raw(E/"ADMISSION_REVIEWS.md",meter)).hexdigest()==from_review,"exact independent reviews")
    qualified,qual,_=meter.read(Q/"QUALIFIED.json",ready["qualified"])
    roster,_,_=meter.read(E/"ROSTER_AUDIT.json",ready["roster_audit"])
    require(qualified["status"]==roster["status"]=="PASS" and
            ready["scope"]==ready["implementation"]=="PASS","executed D.1 and both independent reviews")
    tested,_,_=meter.read(Q/"FREEZE.json",qualified["freeze"])
    active=bindings(meter)
    require(all(tested[key]==value for key,value in active.items()),"same qualified closure")
    originals,orig,_=meter.read(E/"ORIGINALS.json",ready["originals"])
    method,config,_=meter.read(E/"CONFIG.json",ready["method"])
    all_ids=[row["id"] for row in originals["scheduled"]]
    skipped={row["id"] for row in originals["skipped"]}
    ids=[row["id"] for row in originals["rows"]]
    require(method==METHOD and (orig,config)==(roster["originals"],roster["method"]) and
            all_ids==METHOD["schedule"] and ids==[i for i in all_ids if i not in skipped],
            "exact registered and deduplicated menu")
    D.mkdir()
    meter.write(D/"ORIGINALS.json",originals)
    meter.write(D/"CONFIG.json",method)
    _,_,_=meter.read(D/"ORIGINALS.json",orig)
    _,_,_=meter.read(D/"CONFIG.json",config)
    meter.write(D/"FREEZE.json",active|dict(phase="science",originals=orig,method=config,
                                           qualified=qual,readiness=readiness,reviewed=from_review))
    _,seal,_=meter.read(D/"FREEZE.json")
    cases={}
    phase_end=perf_counter()+10350
    for key in ids:
        require(time()+720+10800<DEADLINE and perf_counter()+720<phase_end,"phase and absolute closeout reserve")
        sub=D/("science-"+key)
        attempt=Meter(METER["science_parent"])
        cpu0,wall0=process_time(),perf_counter()
        try:
            supervisor.launch(ROOT,sub,EXE,Path(__file__).resolve(),"science",seal,orig,attempt)
            native_result,archive_sha,_=attempt.read(sub/"archive.json")
            receipt,_,rs=attempt.read(sub/"receipt.json",native_result["receipt"])
            raw,_,_=attempt.read(sub/"RESULT.json",receipt["bindings"]["RESULT.json"]["sha256"])
            require(raw["id"]==key and all(f[r]["status"]!="STARTED" for f in raw["frames"]
                    for r in ("L","W")),"terminal registered region states")
            shares=raw["shares"]
            audit=raw["audit_share"]
            require(all(raw["counts"][k]<=n for k,n in model.CAP.items())
                    and len(shares)==raw["counts"]["frames"]<=4 and audit["events"]<=model.SHARES["audit"]
                    and all(audit["counts"][k]<=n for k,n in model.AUDIT.items()),
                    "shared case and independent audit counter rails")
            for share in shares:
                for r, cpu_cap, wall_cap in (("L",20,30),("W",60,90)):
                    region=share[r]
                    require(region["counts"]["trials"]<=model.TRIALS[r]
                            and region["events"]<=model.SHARES[r]
                            and region["cpu"]<=cpu_cap and region["wall"]<=wall_cap,
                            "actual disjoint L/W time and counter rails")
                require(all(sum(v["counts"][k] for v in share.values())<=n for k,n in model.FRAME.items()),
                        "shared frame limits")
            for f in raw["frames"]:
                require(f["W"]["status"]=="UNVISITED" or f["L"]["status"] in {
                    "PROVISIONAL_PRIMARY_NONFINDING","PROVISIONAL_CORROBORATED_NONFINDING"},
                    "no W without completed L on the actual frame")
            require(native_result["stats"]["active"]==0 and native_result["stats"]["lifetime"]==1,
                    "drained serial worker")
            cpu=(native_result["stats"]["user"]+native_result["stats"]["kernel"])/native.TICKS
            pre=dict(cpu_seconds=cpu+process_time()-cpu0,wall_seconds=perf_counter()-wall0,
                     events=receipt["events"]+1+rs//64+attempt.events,
                     input_bytes=receipt["input_bytes"]+attempt.input,
                     output_bytes=receipt["output_bytes"]+rs+attempt.output)
            record=pre|dict(archive=archive_sha,worker=receipt["events"]+1+rs//64,
                           parent=attempt.measurements(),scope="snapshot before final CASE write")
            attempt.write(sub/"CASE.json",record)
            case=dict(cpu_seconds=cpu+process_time()-cpu0,wall_seconds=perf_counter()-wall0,
                      events=receipt["events"]+1+rs//64+attempt.events,
                      input_bytes=receipt["input_bytes"]+attempt.input,
                      output_bytes=receipt["output_bytes"]+rs+attempt.output)
            primary=[r for f in shares for r in f.values()]
            charged=sum(x["events"] for x in primary)+audit["events"]
            require(case["cpu_seconds"]<480 and case["wall_seconds"]<720 and case["events"]<=500_000_000
                    and case["input_bytes"]<=96*1024**2 and case["output_bytes"]<=12*1024**2
                    and 0<=case["events"]-charged<=CASE["lifecycle_events"]
                    and case["cpu_seconds"]-sum(r["cpu"] for r in primary)<=160
                    and case["wall_seconds"]-sum(r["wall"] for r in primary)<=240,
                    "actual combined case and audit/setup/lifecycle reserves")
            cases[key]=case
        finally:
            meter.input+=attempt.input
            meter.output+=attempt.output
            require(meter.input<=meter.limits["input_mib"]*1024**2 and
                    meter.output<=meter.limits["output_mib"]*1024**2,"controller I/O reserve")
            meter.charge(attempt.events)
    totals={field:sum(r[field] for r in cases.values()) for field in
            ("cpu_seconds","wall_seconds","events","input_bytes","output_bytes")}
    require(totals["events"]+meter.events<=3_200_000_000 and totals["input_bytes"]+meter.input<=3*1024**3
            and totals["output_bytes"]+meter.output<=128*1024**2,"science phase accounting headroom")
    meter.write(D/"CONTROLLER.json",meter.measurements()|dict(status="PASS",phase="science",freeze=seal,
                 starts=len(cases),cases=cases,skipped=sorted(skipped),
                 scope="case totals include CASE and receipt writes; controller snapshot precedes its own final write"))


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
    require(time()+wall+(10800 if phase=="science" else 0)<DEADLINE,"absolute campaign launch boundary")
    require(phase=="science" or time()+wall<PREP_END,"preparation absolute phase boundary")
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
            expected=(1+len(meter.read(E/"ORIGINALS.json")[0]["rows"]) if phase=="science"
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
