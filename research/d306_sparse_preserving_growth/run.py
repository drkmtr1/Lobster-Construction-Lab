"""D306 source-bound Discovery runner using the unchanged D280 worker supervisor."""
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
E=ROOT/"evidence/validation/D306_SPARSE_PRESERVING_GROWTH"
FIXED_ATTEMPT="002"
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
from research.d306_sparse_preserving_growth import cohort, fixed, search

CASE=dict(events=595_000_000,proposals=4_000_000,allocations=80_000,
          generated=8_000_000,expanded=8_000_000,cpu_seconds=1690,wall_seconds=2540)
# Continuous 24-hour clock from the intake minute (Honolulu).
DEADLINE=1796316900


def limits(events,inp,out,cpu,wall,named=0):
    return dict(events=events,input_mib=inp,output_mib=out,cpu_seconds=cpu,
                wall_seconds=wall,named_evaluations=named)


METER={
    "prepare":limits(2_000_000,64,8,120,180),
    "qualify":limits(1_000_000,32,8,120,240),
    "fixed":limits(1_000_000,24,4,55,90,48),
    "stale":limits(50_000,2,1,30,50),
    "interrupted":limits(200_000,12,1,30,50),
    "science_controller":limits(3_000_000,128,16,40,10810),
    "science":limits(599_000_000,128,29,1740,2620,2),
    "science_parent":limits(600_000,32,3,1780,2680),
}
OUTER={"prepare":(160,220),"qualify":(340,420),"science":(7140,10800)}
METHOD = {"roster": ["N1","N2","N3","N4"], "ordering": "root/type round robin by partial attempt; declared names, ascending offsets",
          "local_events": 5_000_000, "local_expanded": 100_000,
          "allocator": "separate exact affine bitsets, physical colors and minimum-option defect"}


def sources():
    paths={"registration":E/"REGISTRATION.md","proof":E/"PROOFS.md",
           "audit_code":E/"archive_audit.py","acceptance":E/"D305_ACCEPTANCE.md"}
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
    originals=cohort.freeze(meter.charge)
    audited,_,_=meter.read(E/"AUDIT_ROSTER.json")
    original_bytes,_,_=meter.read(E/"ORIGINALS.json",audited["originals"])
    method,_,_=meter.read(E/"CONFIG.json",audited["method"])
    require(audited["status"]=="PASS" and original_bytes==originals and method==METHOD,
            "unchanged independently frozen scientific originals and method")
    Q.mkdir()
    fixtures=cohort.fixed_rows(meter.charge)
    meter.write(Q/"ORIGINALS.json",fixtures)
    meter.write(Q/"CONFIG.json",(fixed.RECIPE | {"repair_scope":"F112 splice and lifecycle only"}))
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
        require(mode=="science" and re.fullmatch(r"science-N[1-4]",identity),"exact registered science identity")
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
        meter.write(folder/"admission.json",dict(pid=getpid(),mode=mode,freeze=digest,
                                                 originals=conf["originals"]))
        require(native.wait(int(gate2),27000),"controller admission gate")
        if mode=="fixed":
            require(originals==cohort.fixed_rows(meter.charge) and
                    method==(fixed.RECIPE | {"repair_scope":"F112 splice and lifecycle only"}),
                    "literal fixed-only fixtures and supplied base recipe")
            result=fixed.repair_fixture(originals,meter)
        else:
            require(mode==conf["phase"]=="science","interruption escaped")
            key=identity.split("-")[1]
            spec=next(row for row in originals if row["key"]==key)
            require(method==METHOD,"exact registered affine method")
            result=search.reconstruct(spec,meter,CASE,(method["local_events"],method["local_expanded"]))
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
    check,_,_=meter.read(E/"AUDIT_ROSTER.json")
    _,original_seal,_=meter.read(E/"ORIGINALS.json",check["originals"])
    require(check["status"]=="PASS" and check["max_order"]==354 and check["goals"]==4 and check["branches"]==11 and check["keys"]==["N1","N2","N3","N4"]
            and original_seal==check["originals"],"independent prelabel roster freeze")
    meter.read(E/"CONFIG.json",check["method"])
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


def science(meter):
    ready,readiness,_=meter.read(E/"DISCOVERY_READY.json")
    from_review=ready["reviews"]
    require(sha256(read_raw(E/"ADMISSION_REVIEWS.md",meter)).hexdigest()==from_review,"exact independent review record")
    q,qual,_=meter.read(Q/"QUALIFIED.json",ready["qualified"])
    audit,_,_=meter.read(E/"AUDIT_FIXED.json",ready["fixed_audit"])
    audit_roster,_,_=meter.read(E/"AUDIT_ROSTER.json",ready["roster_audit"])
    require(audit["status"]==audit_roster["status"]=="PASS" and q["status"]=="PASS"
            and ready["scope"]==ready["implementation"]=="PASS"
            and (audit_roster["originals"],audit_roster["method"])==(ready["originals"],ready["method"]),
            "actual independent discovery admission")
    bound,_,_=meter.read(Q/"FREEZE.json",q["freeze"])
    active=bindings(meter)
    require(all(bound[k]==v for k,v in active.items()),"exact qualified code/runtime")
    rows,_,_=meter.read(E/"ORIGINALS.json",ready["originals"])
    frozen_method,_,_=meter.read(E/"CONFIG.json",ready["method"])
    require(rows==cohort.freeze(meter.charge) and frozen_method==METHOD,"exact roster")
    D.mkdir()
    meter.write(D/"ORIGINALS.json",rows)
    meter.write(D/"CONFIG.json",frozen_method)
    _,orig,_=meter.read(D/"ORIGINALS.json")
    _,seed,_=meter.read(D/"CONFIG.json")
    meter.write(D/"FREEZE.json",active|dict(phase="science",originals=orig,method=seed,
                  qualified=qual,readiness=readiness,reviewed=from_review))
    _,seal,_=meter.read(D/"FREEZE.json")
    hashes={}
    case_checks={}
    for item in rows:
        require(time()+2700+3600<DEADLINE,"absolute window and tail reserve")
        key=item["key"]
        sub=D/("science-"+key)
        attempt=Meter(METER["science_parent"])
        cpu0,wall0=process_time(),perf_counter()
        supervisor.launch(ROOT,sub,EXE,Path(__file__).resolve(),"science",seal,orig,attempt)
        native_result,sha,_=attempt.read(sub/"archive.json")
        cpu=(native_result["stats"]["user"]+native_result["stats"]["kernel"])/native.TICKS+process_time()-cpu0
        wall=perf_counter()-wall0
        require(cpu<1790 and wall<2690,"post-archive combined case CPU/wall margin")
        case_checks[key]=dict(cpu_seconds=cpu,wall_seconds=wall,parent=attempt.measurements())
        meter.input+=attempt.input
        meter.output+=attempt.output
        require(meter.input<=meter.limits["input_mib"]*1024**2 and meter.output<=meter.limits["output_mib"]*1024**2,
                "controller aggregate I/O")
        meter.charge(attempt.events)
        hashes[key]=sha
    meter.write(D/"CONTROLLER.json",meter.measurements()|dict(status="PASS",phase="science",
                freeze=seal,archives=hashes,starts=len(hashes),case_checks=case_checks))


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
    require(time()+wall<DEADLINE,"absolute campaign launch boundary")
    suffix="" if phase=="science" else "-"+FIXED_ATTEMPT
    target=E/("OUTER-"+phase.upper()+suffix+".json")
    require(not target.exists(),"fresh outer stage lifecycle")
    meter=Meter(limits(200_000,4,2,60,wall+10))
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
            expected={"prepare":1,"qualify":4,"science":5}[phase]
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
