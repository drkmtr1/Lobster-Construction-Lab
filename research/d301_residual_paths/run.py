"""D301 source-bound Discovery runner using the unchanged D280 worker supervisor."""
from contextlib import ExitStack
from importlib.machinery import PathFinder
from os import getpid
from pathlib import Path
import re
import sys
from time import perf_counter, process_time

ROOT=Path(__file__).resolve().parents[2]
EXE=ROOT/".venv/d269-runtime/python.exe"
E=ROOT/"evidence/validation/D301_RESIDUAL_PATHS"
Q=E/"qualification-001"
D=E/"discovery-001"
H=E/"holdout-001"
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
from research.d301_residual_paths import cohort, fixed, model, selectors

PRIOR=ROOT/"evidence/validation/D294_CORE_SPECTRUM/fixed-release-002"
PRIOR_GRAPH="d70f40021557e2ac854a99bf7df9a011049f12bb1bdb1e52d300434bf5c63035"
CASE=dict(events=5_450_000,generated=1_000_000,expanded=1_000_000,placements=100_000,
          cpu_seconds=280,wall_seconds=570)
SEEDS={name:30100+j for j,name in enumerate(
    ("A22","B22","A32","B32","A23","B23","A33","A42","B33","B24","C0","C1"))}


def limits(events,inp,out,cpu,wall,named=0):
    return dict(events=events,input_mib=inp,output_mib=out,cpu_seconds=cpu,
                wall_seconds=wall,named_evaluations=named)


METER={
    "prepare":limits(2_000_000,64,8,120,180),
    "qualify":limits(1_000_000,32,8,120,240),
    "fixed":limits(1_000_000,24,4,55,90,48),
    "stale":limits(50_000,2,1,30,50),
    "interrupted":limits(200_000,12,1,30,50),
    "discovery":limits(1_000_000,32,12,120,3700),
    "holdouts":limits(1_000_000,32,12,240,7400),
    "science":limits(5_999_000,48,3,285,580,12),
    "science_parent":limits(1000,8,1,300,600),
}
OUTER={"prepare":(160,230),"qualify":(340,400),"discovery":(1800,3600),
       "holdouts":(3600,7200)}


def sources():
    paths={"registration":E/"REGISTRATION.md","proof":ROOT/"research/D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md",
           "audit_code":E/"archive_audit.py","old_fixture":PRIOR/"ORIGINALS.json"}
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
             runtime=runtime(),limits=METER,case=CASE,seeds=SEEDS,worker_commit=supervisor.COMMIT)
    byte_count=sum(r["bytes"] for key in ("source","runtime") for r in got[key].values())
    meter.input+=byte_count
    require(meter.input<=meter.limits["input_mib"]*1024**2,"source and runtime read budget")
    meter.charge(1+byte_count//64)
    return got


def fixed_inputs(meter):
    old,_,_=meter.read(PRIOR/"ORIGINALS.json",PRIOR_GRAPH)
    row=old["direct-only"]
    fixtures=cohort.fixed(meter.charge)
    fixtures["archived-uniform"]=dict(stage="fixed",row=row,quotas={u:1 for u in row["core"]},
                                     pools=row["leaf_pools"])
    return fixtures


def prepare(meter):
    Q.mkdir()
    meter.write(E/"ORIGINALS.json",cohort.freeze(meter.charge))
    meter.write(Q/"ORIGINALS.json",fixed_inputs(meter))
    _,orig,_=meter.read(Q/"ORIGINALS.json")
    meter.write(Q/"FREEZE.json",bindings(meter)|{"originals":orig,"phase":"fixed"})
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
        require(identity==mode+"-001","fixed-only attempt")
    else:
        require(mode=="science" and re.fullmatch(r"(discovery|holdout)-[A-C][0-9]{1,2}",identity),
                "exact registered science identity")
        base=D if identity.startswith("discovery-") else H
    folder=base/identity
    with ExitStack() as stack:
        for p in (*sources().values(),base/"FREEZE.json",base/"ORIGINALS.json"):
            native.locked_file(stack,p)
        conf,_,_=meter.read(base/"FREEZE.json",digest)
        for p in conf["runtime"]:
            native.locked_file(stack,EXE.parent/p)
        admitted={k:conf[k] for k in ("originals","phase")}
        if mode=="science":
            admitted |= {k:conf[k] for k in ("qualified","readiness","selectors")}
            guards=[(Q/"QUALIFIED.json",conf["qualified"]),(E/"DISCOVERY_READY.json",conf["readiness"])]
            if base==H:
                guards.append((E/"SELECTOR_FREEZE.json",conf["selectors"]))
            for path,seal in guards:
                native.locked_file(stack,path)
                meter.read(path,seal)
        require(conf==bindings(meter)|admitted,"exact admitted closure")
        originals,_,_=meter.read(base/"ORIGINALS.json",conf["originals"])
        require(mode!="stale","stale mode cannot admit")
        if mode=="interrupted":
            meter.write(folder/"unsealed.json",{"promoted":False})
        meter.write(folder/"admission.json",dict(pid=getpid(),mode=mode,freeze=digest,
                                                 originals=conf["originals"]))
        require(native.wait(int(gate2),27000),"controller admission gate")
        if mode=="fixed":
            require(originals==fixed_inputs(meter),"fixed fixture identity")
            result=fixed.exercise(originals,meter)
        else:
            require(mode=="science","interruption escaped")
            stage,key=identity.split("-")
            require(stage==conf["phase"],"exact case stage")
            spec=next(row for row in originals if row["row"]["case"]==key)
            require(spec["stage"]==stage,"target belongs to stage")
            derived=None
            if stage=="holdout":
                plan,_,_=meter.read(E/"SELECTOR_FREEZE.json",conf["selectors"])
                require(plan["family"]=="core-sweep-block-ends" and key in plan["targets"],"frozen selector and menu")
                derived=selectors.placements(spec,plan["family"],meter.charge)
            result=model.evaluate(spec,meter,CASE,SEEDS[key],derived)
            if derived is not None:
                result["derived"]=derived
            result["original_digest"]=spec["row"]["digest"]
        meter.write(folder/"RESULT.json",result)
        if mode=="fixed":
            check_existing(folder/"RESULT.json",meter)
        seals={}
        for p in sorted(folder.glob("*.json")):
            _,sha,size=meter.read(p)
            seals[p.name]=dict(sha256=sha,bytes=size)
        require(conf==bindings(meter)|admitted,"source and runtime unchanged at checkpoint")
        record=meter.measurements()|dict(status="PASS",freeze=digest,bindings=seals)
        meter.write(folder/"receipt.json",record)


def qualify(meter):
    check,_,_=meter.read(E/"AUDIT_ROSTER.json")
    _,original_seal,_=meter.read(E/"ORIGINALS.json",check["originals"])
    require(check["status"]=="PASS" and check["max_order"]==20 and len(check["keys"])==12
            and original_seal==check["originals"],"independent prelabel roster freeze")
    _,orig,_=meter.read(Q/"ORIGINALS.json")
    _,freeze,_=meter.read(Q/"FREEZE.json")
    seals={}
    for mode in ("fixed","stale","interrupted"):
        destination=Q/(mode+"-001")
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


def science(phase,meter):
    folder,scope=(D,"discovery") if phase=="discovery" else (H,"holdout")
    ready,readiness,_=meter.read(E/"DISCOVERY_READY.json")
    q,qual,_=meter.read(Q/"QUALIFIED.json",ready["qualified"])
    audit,_,_=meter.read(E/"AUDIT_FIXED.json",ready["fixed_audit"])
    audit_roster,_,_=meter.read(E/"AUDIT_ROSTER.json",ready["roster_audit"])
    require(audit["status"]==audit_roster["status"]=="PASS"
            and audit_roster["originals"]==ready["originals"],"independent executed archive and original checks")
    require(q["status"]==ready["status"]=="PASS" and ready["scope"]==ready["implementation"]=="PASS",
            "separate completed D.1 gate")
    bound,_,_=meter.read(Q/"FREEZE.json",q["freeze"])
    active=bindings(meter)
    require(all(bound[k]==v for k,v in active.items()),"exact qualified code/runtime")
    frozen,_,_=meter.read(E/"ORIGINALS.json",ready["originals"])
    require(frozen==cohort.freeze(meter.charge),"exact frozen science roster")
    originals=[r for r in frozen if r["stage"]==scope]
    selector=None
    if scope=="holdout":
        plan,selector,_=meter.read(E/"SELECTOR_FREEZE.json")
        prior,_,_=meter.read(D/"CONTROLLER.json",plan["discovery_archive"])
        require(prior["status"]=="PASS" and plan["scope"]==plan["implementation"]=="PASS",
                "pre-holdout approved and separate gate")
        require(plan["targets"]==[r["row"]["case"] for r in originals],
                "frozen entire claimed held-out domain")
    folder.mkdir()
    meter.write(folder/"ORIGINALS.json",originals)
    _,orig,_=meter.read(folder/"ORIGINALS.json")
    meter.write(folder/"FREEZE.json",active|dict(phase=scope,originals=orig,qualified=qual,
                  readiness=readiness,selectors=selector))
    _,seal,_=meter.read(folder/"FREEZE.json")
    hashes={}
    for row in originals:
        key=row["row"]["case"]
        sub=folder/(scope+"-"+key)
        attempt=Meter(METER["science_parent"])
        supervisor.launch(ROOT,sub,EXE,Path(__file__).resolve(),"science",seal,orig,attempt)
        meter.input+=attempt.input
        meter.output+=attempt.output
        require(meter.input<=meter.limits["input_mib"]*1024**2 and meter.output<=meter.limits["output_mib"]*1024**2,
                "controller aggregate I/O")
        meter.charge(attempt.events)
        _,sha,_=meter.read(sub/"archive.json")
        hashes[key]=sha
    meter.write(folder/"CONTROLLER.json",meter.measurements()|dict(status="PASS",phase=scope,
                freeze=seal,archives=hashes,starts=len(hashes)))


def controller(phase,gate1,gate2):
    require(phase in OUTER and int(gate1)!=int(gate2),"exact bounded controller mode")
    require(native.wait(int(gate1),20000) and native.wait(int(gate2),20000),"controller native admission")
    meter=Meter(METER[phase])
    actions={"prepare":prepare,"qualify":qualify}
    if phase in actions:
        actions[phase](meter)
    else:
        science(phase,meter)


def boot(phase):
    """Launch only. Actual controller and worker are in a native Job before execution."""
    cpu,wall=OUTER[phase]
    target=E/("OUTER-"+phase.upper()+".json")
    require(not target.exists(),"fresh outer stage lifecycle")
    meter=Meter(limits(100_000,4,2,60,wall+10))
    start=perf_counter()
    with ExitStack() as stack:
        job=stack.enter_context(native.Owned(native.CreateJob(None,None)))
        settings=native.ExtendedLimit()
        settings.basic.flags=supervisor.FLAGS
        settings.basic.active_limit=2
        settings.basic.job_user=int(cpu*native.TICKS)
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
                if perf_counter()-start>=wall:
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
        code=native.exit_code(process)
        if code==0 and not timed_out:
            expected={"prepare":1,"qualify":4,"discovery":7,"holdouts":7}[phase]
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
