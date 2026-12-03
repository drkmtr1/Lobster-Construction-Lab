"""Owner-bounded serial D325 execution using the unchanged native supervisors."""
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
E=ROOT/"evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT"
PREV=E.parent/"D323_LEAF_AUGMENTATION_SIGNATURES/qualification-002"
ATTEMPT="002"
Q=E/("qualification-"+ATTEMPT)
D=E/"science-001"
DEADLINE=1796381164  # 2026-12-04T10:46:04Z; original intake plus 20 hours.
COMMIT=512*1024**2
BYTES_MIB=1024**2

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
        and not sys.flags.optimize and sys.pycache_prefix is None):
    raise ValueError("isolated exact runtime required")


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
from research.d254_archived_donor.crosswalk import Meter, require
from research.d264_small_right.fixed import binding
from research.d269_transfer_orders.run import runtime, pipe_bytes
from research.d280_signed_rounding import supervisor
from research.d284_dormant_banks.audit import check_binding
from research.d311_global_release import admission
from research.d325_separator_ownership import cohort,fixed,search


def limits(events, reads, writes, cpu, wall):
    return dict(events=events,input_mib=reads,output_mib=writes,cpu_seconds=cpu,wall_seconds=wall)


OUTER={"prepare":(140,180),"qualify":(260,320),"science":(7160,9580)}
METER={
    "prepare":limits(15_000_000,128,12,95,155),
    "qualify":limits(30_000_000,82,22,215,290),
    "fixed":limits(19_950_000,64,4,58,115),
    "stale":limits(120_000,12,1,20,45),
    "interrupted":limits(1_000_000,24,1,35,50),
    "science_controller":limits(220_000_000,128,40,480,9500),
}
WORKER={key:limits(events+35_000_000,74,26,1750,2310)
        for key, (_,events) in search.RAILS.items()}
PARENT=limits(8_000_000,72,12,1785,2360)
FIXED_PARENT=limits(6_000_000,30,3,59,118)
METHOD={"cases":list(cohort.PROFILES),"predicates":list(search.PREDICATES),
        "rails":{k:list(v) for k,v in search.RAILS.items()},"frame_limit":search.FRAME_CAP,
        "physical_order":"lexicographic actual maximum edge, lexicographic connected frontier, ascending unused labels",
        "numeric_symmetry":"complement only; all hosts including both midpoint orientations retained",
        "witnesses":"first positive of each host predicate, first local contrasts while selectors open, strict width improvements",
        "absolute_deadline":DEADLINE}


def sources():
    checked={p.as_posix():p for p in [E/"ORIGINAL_PACKET.md",E/"D324_ACCEPTANCE.md",E/"PROOFS.md",
                                     E/"DECISION.md",E/"REGISTRATION.md",E/"QUALIFICATION_APPLICABILITY.md",
                                     E/"repair-01/ROOT_CAUSE.md"]}
    for module in tuple(sys.modules.values()):
        location=getattr(module,"__file__",None)
        if location:
            p=Path(location).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                no_cache(p)
                checked[p.as_posix()]=p
    return {p.relative_to(ROOT).as_posix():p for p in checked.values()}


def charge_read(meter,count):
    meter.input+=count
    require(meter.input<=meter.limits["input_mib"]*BYTES_MIB,"bound exact source/runtime reads")
    meter.charge(1+count//64)


def bindings(meter):
    s=binding(sources())
    r=runtime()
    charge_read(meter,sum(e["bytes"] for e in (*s.values(),*r.values())))
    return dict(source=s,runtime=r,method=METHOD,worker_limits=WORKER,
                parent_limits=PARENT,controller_limits=METER,outer={key:list(value) for key,value in OUTER.items()})


def raw(path,meter):
    budget=path.stat().st_size
    charge_read(meter,budget)
    contents=path.read_bytes()
    require(len(contents)==budget,"stable raw bytes")
    return contents


def prepare(meter):
    require(not Q.exists(),"fresh preparation")
    Q.mkdir()
    prior,prior_seal,_=meter.read(PREV/"FREEZE.json",
              "9e94feceaa875a92ff509787cdeedd1e2f9cc902936c0d002f52596144968ef4")
    qualified,prior_qualified,_=meter.read(PREV/"QUALIFIED.json",
              "ab9e2aa63a54dff3955bc53d412b0bac80c4614a50f15fc2aa731f973c63bb0f")
    require(qualified["status"]=="PASS" and qualified["freeze"]==prior_seal,
            "actual D323 executed qualification")
    baseline=prior["runtime"]
    for n,expected in baseline.items():
        contents=raw(EXE.parent/n,meter)
        require(len(contents)==expected["bytes"] and sha256(contents).hexdigest()==expected["sha256"],
                "unchanged D323 runtime bytes")
    closure=bindings(meter)
    require(all(closure["source"].get(p)==prior["source"].get(p) and p in closure["source"]
                for p in ("research/d280_signed_rounding/supervisor.py",
                          "research/d204_readiness_v4/native.py","lcl/verify.py",
                          "research/d311_global_release/admission.py")),
            "unchanged admitted native, admission and checker source")
    graphs=cohort.roster()
    exact=cohort.inspect_roster(graphs,meter.charge)
    require(sum(len(r["hosts"]) for r in graphs["rows"])==17
            and sum(len(h["leaves"]) for r in graphs["rows"] for h in r["hosts"].values())==19,
            "17 actual hosts and all 19 leaf choices")
    existing,originals,_=meter.read(E/"ORIGINALS.json",
        "0d20313c10a7128c0aad0850732d0b56492bf95737912e4c05f80dc6c79e3339")
    require(existing==graphs,"unchanged original science graph and reversal freeze")
    meter.write(Q/"ORIGINALS.json",{"rows":[cohort.path_record("B",4)]})
    _,fixtures,_=meter.read(Q/"ORIGINALS.json")
    meter.write(Q/"FREEZE.json",closure|dict(phase="fixed",originals=fixtures))
    meter.write(Q/"PREPARATION.json",meter.measurements()|dict((("roster",originals),("bounds",exact),
                ("previous_runtime_entries",len(baseline)),("current_runtime_entries",len(closure["runtime"])),
                ("prior_freeze",prior_seal),("prior_qualified",prior_qualified))))


def worker(mode,seal,name,born,go):
    require(int(born)>0 and int(go)>0 and born!=go and native.wait(int(born),23_000),
            "exact native worker membership gate")
    if mode=="science":
        require(re.fullmatch(r"science-G[1-4]",name),"exact scientific case name")
        key=name.removeprefix("science-")
        meter=Meter(WORKER[key])
        base=D
    else:
        require(mode in ("fixed","stale","interrupted") and name==mode+"-"+ATTEMPT,
                "exact fixed-only native worker")
        meter=Meter(METER[mode])
        base=Q
    folder=base/name
    with ExitStack() as stack:
        for path in (*sources().values(),base/"FREEZE.json",base/"ORIGINALS.json"):
            native.locked_file(stack,path)
        freeze,_,_=meter.read(base/"FREEZE.json",seal)
        for n in freeze["runtime"]:
            native.locked_file(stack,EXE.parent/n)
        frozen={k:freeze[k] for k in ("phase","originals")}
        require(freeze["phase"]==("science" if mode=="science" else "fixed"),"exact frozen phase")
        if mode=="science":
            frozen|={k:freeze[k] for k in ("qualified","readiness","review")}
            for path,k in ((Q/"QUALIFIED.json","qualified"),(E/"DISCOVERY_READY.json","readiness"),
                           (E/"ADMISSION_REVIEWS.md","review")):
                native.locked_file(stack,path)
                require(sha256(raw(path,meter)).hexdigest()==frozen[k],"exact release gate")
        require(bindings(meter)|frozen==freeze,"exact source/import/runtime/config closure")
        graphs,actual,_=meter.read(base/"ORIGINALS.json",freeze["originals"])
        require(mode!="stale","stale never admitted")
        if mode=="interrupted":
            meter.write(folder/"unsealed.json",{"promoted":False})
        admission.publish(folder/"admission.json",
                          dict(pid=getpid(),mode=mode,freeze=seal,originals=actual),meter)
        require(native.wait(int(go),27_000),"exact reviewed controller release")
        if mode=="fixed":
            answer=fixed.repaired(meter,graphs)
        else:
            row=next(r for r in graphs["rows"] if r["id"]==key)
            answer=search.science(row,meter)
        output=folder/"RESULT.json"
        meter.write(output,answer)
        if mode=="fixed":
            _,original,_=meter.read(output)
            try:
                meter.write(output,{"invalid":"replacement attempt"})
            except FileExistsError:
                meter.read(output,original)
            else:
                raise ValueError("output nonreplacement failed")
        artifacts={}
        for p in sorted(folder.glob("*.json")):
            _,digest,size=meter.read(p)
            artifacts[p.name]={"sha256":digest,"bytes":size}
        require(bindings(meter)|frozen==freeze,"exact final identity readback")
        meter.write(folder/"receipt.json",meter.measurements()|
                    dict(status="PASS",freeze=seal,bindings=artifacts,
                         accounting_scope="snapshot before terminal receipt write"))


def qualify(meter):
    f,seal,_=meter.read(Q/"FREEZE.json")
    _,orig,_=meter.read(Q/"ORIGINALS.json",f["originals"])
    archives={}
    for mode in ("fixed","stale","interrupted"):
        path=Q/(mode+"-"+ATTEMPT)
        fixed_meter=Meter(FIXED_PARENT)
        supervisor.launch(ROOT,path,EXE,Path(__file__).resolve(),mode,seal,orig,fixed_meter)
        data,archive,_=fixed_meter.read(path/"archive.json")
        require(data["stats"]["lifetime"]==1 and data["stats"]["active"]==0,
                "every fixed and adverse native process drained")
        if mode=="fixed":
            receipt,_,_=fixed_meter.read(path/"receipt.json",data["receipt"])
            require(set(receipt["bindings"])=={"RESULT.json","admission.json",
                     "native-admission-observations.json"},"exact fixed terminal archive inputs")
            records={n:raw(path/n,fixed_meter) for n in receipt["bindings"]}
            check_binding(receipt,records)
            rr,_,_=fixed_meter.read(path/"RESULT.json",receipt["bindings"]["RESULT.json"]["sha256"])
            require(rr["science_starts"]==0 and rr["states"]<=100_000 and rr["fixture_groups"]+3<=24,
                    "bounded fixed fixtures")
        else:
            require(data["receipt"] is None,"adverse not promoted")
        charge_read(meter,fixed_meter.input)
        meter.output+=fixed_meter.output
        meter.charge(fixed_meter.events)
        archives[mode]=archive
    meter.write(Q/"QUALIFIED.json",dict(status="PASS",freeze=seal,archives=archives,science_starts=0))
    meter.write(Q/"CONTROLLER.json",meter.measurements())


def science(meter):
    require(not D.exists(),"initial science retained; archive repair permits no science replay")
    reviews,ready_sha,_=meter.read(E/"DISCOVERY_READY.json")
    review_hash=sha256(raw(E/"ADMISSION_REVIEWS.md",meter)).hexdigest()
    require(reviews["separate_math"]==reviews["separate_implementation"]=="PASS"
            and review_hash==reviews["review"],"approved actual separate D.1 reviews")
    q,q_seal,_=meter.read(Q/"QUALIFIED.json",reviews["qualified"])
    require(q["status"]=="PASS" and q["science_starts"]==0,"executed fixed-only qualification")
    old,_,_=meter.read(Q/"FREEZE.json",q["freeze"])
    active=bindings(meter)
    require(all(old[k]==v for k,v in active.items()),"same qualified closure")
    graphs,originals,_=meter.read(E/"ORIGINALS.json",reviews["originals"])
    bound=cohort.inspect_roster(graphs,meter.charge)
    require(sum(e[0] for e in search.RAILS.values())<=240_000_000
            and sum(WORKER[k]["events"]+PARENT["events"] for k in cohort.PROFILES)+meter.limits["events"]<300_000_000_000
            and 4*(PARENT["input_mib"]+74)+meter.limits["input_mib"]<1024
            and 4*(PARENT["output_mib"]+26)+meter.limits["output_mib"]<256,
            "prospective shared phase rails and sealing reserve")
    D.mkdir()
    meter.write(D/"ORIGINALS.json",graphs)
    _,_,_=meter.read(D/"ORIGINALS.json",originals)
    meter.write(D/"FREEZE.json",active|dict(phase="science",originals=originals,qualified=q_seal,
                readiness=ready_sha,review=review_hash))
    _,seal,_=meter.read(D/"FREEZE.json")
    cases={}
    totals=dict(cpu=0,events=0,input=0,output=0,frames=0,generated=0,expanded=0)
    for key in cohort.PROFILES:
        require(time()+2360+1800<DEADLINE,"absolute science and closeout reserve")
        meter.write(D/("START-"+key+".json"),dict(id=key,freeze=seal,prior=totals.copy()))
        scope=Meter(PARENT)
        case=D/("science-"+key)
        start,cpu0=perf_counter(),process_time()
        supervisor.launch(ROOT,case,EXE,Path(__file__).resolve(),"science",seal,originals,scope)
        archive,archive_digest,_=scope.read(case/"archive.json")
        r,_,rs=scope.read(case/"receipt.json",archive["receipt"])
        result,_,_=scope.read(case/"RESULT.json",r["bindings"]["RESULT.json"]["sha256"])
        c=result["counts"]
        cap,events=search.RAILS[key]
        require(result["id"]==key and result["bound"]==bound[key]
                and result["status"] in ("PROVISIONAL_COMPLETED","PROVISIONAL_SATURATED","INCOMPLETE")
                and (result["cursor"] is None)==(result["status"]!="INCOMPLETE")
                and c["generated"]==c["expanded"]<=cap and c["frames"]<=search.FRAME_CAP
                and archive["stats"]["lifetime"]==1 and archive["stats"]["active"]==0,
                "bounded, drained exact predicate")
        worker_cpu=(archive["stats"]["user"]+archive["stats"]["kernel"])/native.TICKS

        def combined():
            return dict(cpu=worker_cpu+process_time()-cpu0,wall=perf_counter()-start,
                        events=r["events"]+1+rs//64+scope.events,input=r["input_bytes"]+scope.input,
                        output=r["output_bytes"]+rs+scope.output,
                        frames=c["frames"],generated=c["generated"],expanded=c["expanded"])
        scope.write(case/"CASE.json",combined()|dict(archive=archive_digest,
                    snapshot="before CASE receipt write"))
        usage=combined()
        require(usage["cpu"]<=1800 and usage["wall"]<=2400 and usage["events"]<=100_000_000_000
                and usage["input"]<=256*BYTES_MIB and usage["output"]<=64*BYTES_MIB,
                "all combined case rails including terminal receipts")
        cases[key]={"status":result["status"],"usage":usage,"union":result["union"]}
        for name in totals:
            totals[name]+=usage[name]
        meter.charge(2+3*len(totals))
    require(totals["generated"]==totals["expanded"]<=240_000_000 and totals["frames"]<=90_000_000
            and totals["events"]+meter.events<300_000_000_000
            and totals["input"]+meter.input<1024*BYTES_MIB
            and totals["output"]+meter.output<256*BYTES_MIB,"shared science totals")
    meter.write(D/"CONTROLLER.json",meter.measurements()|dict(status="PASS",freeze=seal,starts=len(cases),
                 cases=cases,totals=totals,bounds=bound,accounting_scope="before terminal controller receipt"))


def controller(phase,born,go):
    require(phase in OUTER and born!=go and native.wait(int(born),20_000)
            and native.wait(int(go),20_000),"controller native admission")
    key="science_controller" if phase=="science" else phase
    {"prepare":prepare,"qualify":qualify,"science":science}[phase](Meter(METER[key]))


def boot(phase):
    cpu,wall=OUTER[phase]
    require(time()+wall+(1800 if phase=="science" else 0)<DEADLINE,
            "absolute launch bound with reserved closeout")
    target=E/("OUTER-"+phase.upper()+("-"+ATTEMPT if phase!="science" else "")+".json")
    require(not target.exists(),"fresh outer lifecycle")
    meter=Meter(limits(4_000_000,20,4,65,wall+10))
    start=perf_counter()
    with ExitStack() as stack:
        job=stack.enter_context(native.Owned(native.CreateJob(None,None)))
        settings=native.ExtendedLimit()
        settings.basic.flags=supervisor.FLAGS
        settings.basic.active_limit=2
        settings.basic.job_user=int((cpu-4)*native.TICKS)
        settings.process_memory=COMMIT
        settings.job_memory=2*COMMIT
        native.check(native.SetJob(job.handle,native.EXTENDED_LIMIT,native.OUT(settings),native.ct.sizeof(settings)))
        info=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
        require(info.basic.flags==settings.basic.flags and info.basic.active_limit==2
                and info.basic.job_user==settings.basic.job_user and info.process_memory==COMMIT
                and info.job_memory==2*COMMIT,"actual encompassing Windows Job limits")
        startup={}
        supervisor.detached_startup(stack,job.handle,EXE,ROOT,Path(__file__).resolve(),
                                    ["controller",phase],startup)
        proc=startup["process"].handle
        require(native.in_job(proc,job.handle) and native.job_pids(job.handle)=={
            "reported_assigned":1,"pids":[startup["pid"]]},"actual controller creation membership")
        require(native.ResumeThread(startup["thread"].handle)==1,"suspended controller start")
        for gate in startup["gates"]:
            native.check(native.SetEvent(gate.handle))
        killed=False
        try:
            while not native.wait(proc,90):
                meter.charge()
                sample=native.accounting(job.handle)
                if perf_counter()-start>=wall-4 or (sample["user"]+sample["kernel"])/native.TICKS>=cpu-4:
                    killed=True
                    native.stop_worker(job.handle,proc)
                    break
        except Exception:
            native.stop_worker(job.handle,proc)
            raise
        require(native.wait(proc,4000),"native outer terminal wait")
        info=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
        account=native.accounting(job.handle)
        peak=[info.peak_process,info.peak_job]
        require(account["active"]==0 and 0<peak[0]<=COMMIT and 0<peak[1]<=2*COMMIT,
                "encompassing native Job drained and commitment bounded")
        require((account["user"]+account["kernel"])/native.TICKS+process_time()-meter.start_cpu<cpu,
                "combined Job and bootstrap CPU bounded")
        code=native.exit_code(proc)
        if code==0 and not killed:
            expected={"prepare":1,"qualify":4,"science":5}[phase]
            require(account["lifetime"]==expected,"exact process starts")
        output=pipe_bytes(startup["source"].handle,12000,closed=True).decode(errors="replace")
        meter.write(target,dict(phase=phase,status="PASS" if code==0 and not killed else "FAILED",
                   native=account,peak_commit=peak,commit_caps=[COMMIT,2*COMMIT],
                   wall_seconds=perf_counter()-start,bootstrap=meter.measurements(),controller_output=output))
        require(code==0 and not killed,"outer D325 failed, preserve its raw output")
        print(phase,"PASS",account)


def main():
    require(Path.cwd().resolve()==ROOT and Path(sys.executable).resolve()==EXE,"actual named checkout and runtime")
    args=sys.argv[1:]
    if len(args)==1 and args[0] in OUTER:
        boot(args[0])
    elif len(args)==4 and args[0]=="controller":
        controller(*args[1:])
    elif len(args)==6 and args[0]=="worker" and re.fullmatch("[a-f0-9]{64}",args[2]):
        worker(*args[1:])
    else:
        raise ValueError("unregistered D325 process role")


if __name__=="__main__":
    main()

