"""D323 source-bound Discovery runner using the unchanged D280 worker supervisor."""
from contextlib import ExitStack
from hashlib import sha256
from importlib.machinery import PathFinder
from os import getpid
from math import factorial
from collections import Counter
from pathlib import Path
import re
import sys
from time import perf_counter, process_time, time

ROOT=Path(__file__).resolve().parents[2]
EXE=ROOT/".venv/d269-runtime/python.exe"
E=ROOT/"evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES"
FIXED_ATTEMPT="002"
PREVIOUS_Q=E/"qualification-001"
PREDECESSOR=E/"repair-01/PREDECESSOR/search.py"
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
from research.d323_leaf_augmentation import cohort, fixed, model, search


INTAKE=1796285785
DEADLINE=INTAKE+20*3600
D322_FREEZE=E.parent/"D322_ADAPTIVE_PROMOTION_SUPPORT/qualification-001/FREEZE.json"


def limits(events,inp,out,cpu,wall,named=0):
    return dict(events=events,input_mib=inp,output_mib=out,cpu_seconds=cpu,
                wall_seconds=wall,named_evaluations=named)


METER={
    "prepare":limits(12_000_000,96,12,120,150),
    "qualify":limits(16_000_000,120,14,200,240),
    "fixed":limits(19_950_000,64,4,59,115,600),
    "stale":limits(100_000,4,1,30,50),
    "interrupted":limits(500_000,24,1,30,50),
    "science_controller":limits(60_000_000,96,20,230,6980),
}
WORKER={key:limits(events-3_000_000,112,48,cpu-30,wall-50,1_200_002)
        for key,(events,cpu,wall) in model.RAILS.items()}
PARENT={key:limits(3_000_000,180,4,cpu-5,wall-10)
        for key,(events,cpu,wall) in model.RAILS.items()}
OUTER={"prepare":(150,170),"qualify":(260,270),"science":(4720,7080)}
METHOD=dict(schedule=list(cohort.SCHEDULE),budgets=model.LIMIT,
            software_rails={k:list(v) for k,v in model.RAILS.items()},
            prefix="ascending normalized root then actual-name lexicographic injections",
            signature="ordered names, exact low coordinates, retained edge ownership",
            masks="every necessary fixed-low unit mask per admitted frame",
            record_fields=["signature","source_count","first_h","first_unit_h_target_mask"],
            states="each frame and attempted mask once per state counter",
            actor="one controller and one serial native worker")
FIXED_METHOD={"rows":["path2"],"mode":"affected exact host and root-anchor regressions"}


def sources():
    paths={"repair_record":E/"repair-01/ROOT_CAUSE.md","predecessor_search":PREDECESSOR,
           "original_packet":E/"ORIGINAL_PACKET.md","reconciliation":E/"GOVERNANCE_RECONCILIATION.md",
           "intake":E/"INTAKE.md","selection":E/"DECISION.md","registration":E/"REGISTRATION.md","proof":E/"PROOFS.md","scope":E/"QUALIFICATION_APPLICABILITY.md",
           "source_limits":E/"SOURCE_LIMITS.md","acceptance":E/"D322_ACCEPTANCE.md"}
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
             case=model.LIMIT,worker_commit=supervisor.COMMIT,deadline=DEADLINE)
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


def roster_operands(data,meter):
    expected_core={"K1":{"r","u","v","x"},"K2":{"r","u","v","w","y"},"K3":{"r","u","v","w"}}
    expected_edges={"K1":("ru","uv","vw","vx","xy"),"K2":("ru","uv","vw","wx","vy","yz"),
                    "K3":("ru","rv","rw","ua","vb","wc")}
    require([r["id"] for r in data["rows"]]==METHOD["schedule"],"independent roster order")
    out=[]
    for row in data["rows"]:
        names=row["names"]
        key=row["id"]
        b=len(names)-1
        expect=expected_edges[key]
        require(tuple("".join(e) for e in row["edges"])==expect and names[row["root"]]=="r"
                and row["levels"]==[1,2,3,4],"independent actual roots and core incidences")
        level_frames=[]
        for q,vr in zip(row["levels"],row["variants"],strict=True):
            m=b+q
            g=vr["original"]
            new_names=[f"leaf:r:{i}" for i in range(1,q+1)]
            expected=set(map(frozenset,expect))|{frozenset(("r",v)) for v in new_names}
            edges={frozenset(x) for x in g["edges"]}
            mp=vr["reverse_map"]
            degree=Counter(x for e in g["edges"] for x in e)
            curr={v for v,d in degree.items() if d>1}
            require(g["vertices"]==names+new_names and len(edges)==len(g["edges"])==m and edges==expected
                    and curr==set(vr["core"])==expected_core[key]
                    and set(mp)==set(g["vertices"]) and len(set(mp.values()))==m+1
                    and set(mp.values())==set(vr["reverse"]["vertices"])
                    and {frozenset(mp[v] for v in e) for e in g["edges"]}==
                        {frozenset(e) for e in vr["reverse"]["edges"]},"literal original/reverse and actual core")
            meter.charge(20*(m+1)**2)
            level_frames.append((min(b,m//2)+1)*factorial(m)//factorial(q))
        frames=sum(level_frames)
        require(frames==cohort.SCHEDULE[key],"exact frame bound")
        masks=frames*(1<<b)
        out.append(dict(id=key,names=names,level_frames=level_frames,frames=frames,
                        masks=masks,states=frames+masks,
                        graph_ids=[v["original_digest"] for v in row["variants"]],
                        reversals=[v["reverse_digest"] for v in row["variants"]]))
    return {"records":out}


def prepare(meter):
    require(not Q.exists(),"fresh qualification identity")
    Q.mkdir()
    originals=cohort.roster()
    meter.charge(8000)
    operands=roster_operands(originals,meter)
    previous_qualified,previous_seal,_=meter.read(PREVIOUS_Q/"QUALIFIED.json",
             "a2d4619661d8e3aecc0efade3608778641d597296fbc24d469157f112272ba0f")
    require(previous_qualified["status"]=="PASS" and previous_qualified["science_starts"]==0,
            "actual predecessor qualification archived")
    roster,_,_=meter.read(E/"ROSTER_AUDIT.json")
    frozen,_=read_set(E,meter,roster)
    require(frozen==dict(originals=originals,operands=operands,method=METHOD),
            "Repair 1 preserves exact prelabel graphs, operands and method")
    meter.write(Q/"ORIGINALS.json",{"rows":[cohort.fixtures()["rows"][0]]})
    meter.write(Q/"OPERANDS.json",{"purpose":"affected exact host and root-anchor controls",
                                   "predecessor_qualification":previous_seal})
    meter.write(Q/"CONFIG.json",FIXED_METHOD)
    _,seals=read_set(Q,meter)
    closure=bindings(meter)
    previous,prior_digest,_=meter.read(D322_FREEZE)
    require(closure["runtime"]==previous["runtime"],"exact D322 runtime continuity")
    meter.write(Q/"REUSE.json",dict(previous=prior_digest,runtime_entries=len(closure["runtime"]),
                                  inherited="exact runtime, native and atomic custody only"))
    meter.write(Q/"FREEZE.json",closure|seals|{"phase":"fixed"})
    meter.write(Q/"PREPARATION.json",meter.measurements())


def worker(mode,digest,identity,gate1,gate2):
    require(all(int(g)>0 for g in (gate1,gate2)) and gate1!=gate2,"distinct native wait handles")
    require(native.wait(int(gate1),23000),"creation membership gate")
    if mode in ("fixed","stale","interrupted"):
        base=Q
        require(identity==mode+"-"+FIXED_ATTEMPT,"fixed-only attempt identity")
        meter=Meter(METER[mode])
    else:
        require(mode=="science" and re.fullmatch(r"science-K[123]",identity),
                "exact registered predicate identity")
        _,key=identity.split("-")
        require(key in METHOD["schedule"],"actual authorized original")
        base=D
        meter=Meter(WORKER[key])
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
            require(data["method"]==FIXED_METHOD and data["originals"]=={"rows":[cohort.fixtures()["rows"][0]]},
                    "approved affected disjoint inputs")
            result=fixed.repair_controls(data["originals"],meter,read_raw(PREDECESSOR,meter))
        else:
            require(conf["phase"]=="science" and data["method"]==METHOD,"exact admitted science method")
            meter.charge(1700)
            record=next(r for r in data["operands"]["records"] if r["id"]==key)
            row=next(r for r in data["originals"]["rows"] if r["id"]==key)
            require(record["id"]==row["id"] and record["names"]==row["names"]
                    and record["graph_ids"]==[a["original_digest"] for a in row["variants"]],
                    "same independently frozen graphs and sources")
            result=search.execute(row,meter)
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
            require(result["science_starts"]==0 and result["fixture_invocations"]+2<=12
                    and all(x<=100_000 for x in result["shared_fixed_counts"].values()),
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


def launch_predicate(key,seal,orig):
    sub=D/("science-"+key)
    meter=Meter(PARENT[key])
    cpu0,wall0=process_time(),perf_counter()
    supervisor.launch(ROOT,sub,EXE,Path(__file__).resolve(),"science",seal,orig,meter)
    native_result,archive_sha,_=meter.read(sub/"archive.json")
    receipt,_,rs=meter.read(sub/"receipt.json",native_result["receipt"])
    raw,_,_=meter.read(sub/"RESULT.json",receipt["bindings"]["RESULT.json"]["sha256"])
    limit=model.LIMIT
    require(raw["id"]==key and raw["status"] in {"PROVISIONAL_COMPLETED","INCOMPLETE"}
            and bool(raw["cursor"])==(raw["status"]=="INCOMPLETE"),"exact terminal predicate")
    require(all(v<=limit[k] for k,v in raw["counts"].items()) and raw["events"]<=limit["events"],
            "actual prospective predicate rails")
    require(native_result["stats"]["active"]==0 and native_result["stats"]["lifetime"]==1,
            "native serial worker drained")
    cpu=(native_result["stats"]["user"]+native_result["stats"]["kernel"])/native.TICKS
    worker_events=receipt["events"]+1+rs//64

    def totals():
        return dict(cpu_seconds=cpu+process_time()-cpu0,wall_seconds=perf_counter()-wall0,
                    events=worker_events+meter.events,input_bytes=receipt["input_bytes"]+meter.input,
                    output_bytes=receipt["output_bytes"]+rs+meter.output)

    meter.write(sub/"CASE.json",totals()|dict(archive=archive_sha,worker_events=worker_events,
                parent=meter.measurements(),scope="snapshot before final CASE write"))
    case=totals()
    events,eff_cpu,eff_wall=model.RAILS[key]
    require(case["cpu_seconds"]<eff_cpu and case["wall_seconds"]<eff_wall and case["events"]<=events
            and case["input_bytes"]<=limit["input_mib"]*1024**2
            and case["output_bytes"]<=limit["output_mib"]*1024**2,
            "combined predicate limits including final receipt")
    return raw,case


def science(meter):
    ready,readiness,_=meter.read(E/"DISCOVERY_READY.json")
    from_review=ready["reviews"]
    require(sha256(read_raw(E/"ADMISSION_REVIEWS.md",meter)).hexdigest()==from_review,
            "exact independent reviews")
    qualified,qual,_=meter.read(Q/"QUALIFIED.json",ready["qualified"])
    roster,_,_=meter.read(E/"ROSTER_AUDIT.json",ready["roster_audit"])
    require(qualified["status"]==roster["status"]=="PASS" and ready["scope"]==ready["implementation"]=="PASS",
            "executed D.1 and both independent dispositions")
    tested,_,_=meter.read(Q/"FREEZE.json",qualified["freeze"])
    active=bindings(meter)
    require(all(tested[k]==v for k,v in active.items()),"same qualified closure")
    data,seals=read_set(E,meter,ready)
    require(all(roster[k]==v for k,v in seals.items()) and data["method"]==METHOD,"exact admitted data")
    require(roster_operands(data["originals"],meter)==data["operands"],"frozen roster and operand readback")
    records=data["operands"]["records"]
    bound={k:sum(r[k] for r in records) for k in ("frames","masks","states")}
    require(bound==dict(frames=2_783_280,masks=174_220_800,states=177_004_080)
            and all(r["frames"]<=model.LIMIT["frames"] and r["masks"]<=model.LIMIT["masks"]
                    and r["states"]<=model.LIMIT["generated"] for r in records),"raw menu bounds")
    require(len(records)==3 and sum(e for e,_,_ in model.RAILS.values())+meter.limits["events"]<75_000_000_000
            and sum(c for _,c,_ in model.RAILS.values())<OUTER["science"][0]
            and sum(w for _,_,w in model.RAILS.values())<OUTER["science"][1]
            and sum(p["input_mib"]+WORKER[k]["input_mib"] for k,p in PARENT.items())+meter.limits["input_mib"]<1024
            and sum(p["output_mib"]+WORKER[k]["output_mib"] for k,p in PARENT.items())+meter.limits["output_mib"]<256,
            "independent static tranche reserves")
    require(model.LIMIT["records"]*192+1024**2<WORKER["K1"]["output_mib"]*1024**2,
            "fixed format known sealed output bound before launch")
    D.mkdir()
    for key,name in (("originals","ORIGINALS.json"),("operands","OPERANDS.json"),("method","CONFIG.json")):
        meter.write(D/name,data[key])
    read_set(D,meter,seals)
    meter.write(D/"FREEZE.json",active|seals|dict(phase="science",qualified=qual,readiness=readiness,reviewed=from_review))
    _,seal,_=meter.read(D/"FREEZE.json")
    cases,status,unvisited={},{},{}
    counts=dict(frames=0,masks=0,generated=0,expanded=0,records=0)
    phase_end=perf_counter()+6950

    def record():
        return dict(freeze=seal,starts=len(status),cases=cases,counts=counts,
                    terminal_status=status,unvisited=unvisited,mathematical_bounds=bound)

    for key in METHOD["schedule"]:
        _,_,wall=model.RAILS[key]
        if time()+wall+1800>=DEADLINE or perf_counter()+wall>=phase_end:
            unvisited[key]="insufficient remaining elapsed and closeout reservation"
            continue
        meter.write(D/("START-"+key+".json"),record() | dict(next=key))
        raw,case=launch_predicate(key,seal,seals["originals"])
        cases[key]=case
        status[key]=raw["status"]
        meter.charge(3+4*len(counts))
        for k in counts:
            counts[k]+=raw["counts"][k]
    require(counts["frames"]<=3_000_000 and counts["masks"]<=180_000_000 and counts["records"]<=600_000
            and all(counts[k]<=190_000_000 for k in ("generated","expanded")),"shared tranche count maxima")
    totals={k:sum(v[k] for v in cases.values()) for k in ("events","input_bytes","output_bytes")}
    require(totals["events"]+meter.events<75_000_000_000 and totals["input_bytes"]+meter.input<1024*1024**2
            and totals["output_bytes"]+meter.output<256*1024**2,"initial science aggregate preseal headroom")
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
