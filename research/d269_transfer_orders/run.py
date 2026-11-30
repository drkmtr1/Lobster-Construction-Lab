"""Bound D269 controller, one contained worker and exact endpoint audit."""

from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
from os import getpid
from pathlib import Path
import re
import sys
from time import perf_counter, process_time, sleep

# Windows may start a console helper before interpreter entry. Reach this gate
# before opening any repository inputs; then bind just the exact worker PID.
ARGV=sys.argv[1:]
if __name__=="__main__" and ARGV[:1]==["child"]:
    if len(ARGV)!=6:
        raise RuntimeError("exact startup-only child arguments")
    _,_,_,_,first_gate,_=ARGV
    first=ctypes.windll.kernel32.WaitForSingleObject
    first.argtypes=(ctypes.c_void_p,ctypes.c_ulong)
    first.restype=ctypes.c_ulong
    print("ready",flush=True)
    if first(int(first_gate),25000)!=0:
        raise RuntimeError("startup-only gate timeout")

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/"research/d269_transfer_orders"
EVIDENCE=ROOT/"evidence/validation/D269_TRANSFER_ORDERS"
OUT=EVIDENCE/"repair-003"
PORTABLE=ROOT/".venv/d269-runtime"
PRIOR=ROOT/"evidence/validation/D268_PARITY_SKELETON/FREEZE.json"
prior=PRIOR.read_bytes()
if sha256(prior).hexdigest()!="4f337f59a36a3b9a025cd1f34112f88cccef7e4cbd0d335aa0ce87317802c33d":
    raise RuntimeError("accepted source closure seed")
allow={ROOT/key for key in json.loads(prior)["sources"] if key.endswith(".py")} | set(HERE.glob("*.py"))
for source in allow:
    if source.with_suffix(".pyc").exists() or list((source.parent/"__pycache__").glob(source.stem+".*.pyc")):
        raise RuntimeError("repository bytecode candidate before actual imports")
sys.path.insert(0,str(ROOT))

from lcl.verify import verify_certificate
from research.d204_readiness_v4 import native
from research.d242_binary_interior_kernel.originals import original, reverse
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding
from research.d265_adjacent_five.fixed import durable_candidate, reject
from research.d267_even_packets.construct import registry
from research.d269_transfer_orders import allocate, construct as c, targets


FROZEN=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
LIMITS={"events":12_000_000,"input_mib":64,"output_mib":48,"named_evaluations":128,
        "cpu_seconds":560,"wall_seconds":840}
FIXED=LIMITS|{"events":4_000_000,"input_mib":40,"output_mib":20,"named_evaluations":64,
              "cpu_seconds":90,"wall_seconds":130}


def demand(entry):
    return {r:c.quota(entry["profile"],b) for r,b in c.names(entry["profile"],entry["spec"]).items()}


def audit(entry, labels, folded, meter):
    p=entry["profile"]
    result=[]
    for k in (0,1):
        profile=p if k==0 else p[::-1]
        lab=labels if k==0 else {reverse(v):n for v,n in labels.items()}
        intervals=[abs(lab[f"s:{s}"]-lab[f"s:{s+1}"]) for s in range(3)]
        previous=intervals.copy()
        for s,side in enumerate(profile):
            for i,q in enumerate(side):
                branch=f"b:{s}:{i}"
                original_difference=abs(lab[branch]-lab[f"s:{s}"])
                folded_difference=original_difference
                if s in (0,3) and folded:
                    folded_difference=abs(lab[branch]-lab[f"s:{1 if s==0 else 2}"])
                    c.require(folded_difference==original_difference,"literal individual preservation")
                intervals.append(original_difference)
                previous.append(folded_difference)
                for j in range(q):
                    w=abs(lab[branch]-lab[f"l:{s}:{i}:{j}"])
                    intervals.append(w)
                    previous.append(w)
        graph=original(profile)
        c.require(len(lab)<=160 and set(lab)==set(graph["vertices"])
                  and sorted(lab.values())==list(range(len(lab))),"frozen named vertex bijection")
        c.require(sorted(intervals)==list(range(1,len(lab))) and sorted(previous)==sorted(intervals),
                  "independent original edge and folded inventories")
        meter.charge(10*len(lab))
        meter.named+=1
        c.require(meter.named<=meter.limits["named_evaluations"],"bounded checker calls")
        check=verify_certificate(graph,lab,expected_graph_digest=entry["digests"][k])
        c.require(check["valid"] and check["edge_differences"]==intervals,"unchanged protected checker")
        result.append({"graph_digest":entry["digests"][k],"labels":lab,"differences":intervals,
                       "folded":previous if folded else None})
    return result


def sources():
    paths={}
    for mod in tuple(sys.modules.values()):
        location=getattr(mod,"__file__",None)
        if location:
            p=Path(location).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                paths[p.relative_to(ROOT).as_posix()]=p
    c.require(set(paths.values())<=allow,"actual module closure checked before imports")
    return paths|{"registration":EVIDENCE/"REGISTRATION.md","wrapper":HERE/"launch.ps1","accepted-freeze":PRIOR}


def runtime():
    exe=Path(sys.executable).resolve()
    c.require(exe==PORTABLE/"python.exe" and sys.version_info[:3]==(3,13,17),"actual one-process project runtime")
    kernel=ctypes.windll.kernel32
    dll=ctypes.create_unicode_buffer(32768)
    kernel.GetModuleFileNameW.argtypes=(ctypes.c_void_p,ctypes.c_wchar_p,ctypes.c_ulong)
    kernel.GetModuleFileNameW.restype=ctypes.c_ulong
    size=kernel.GetModuleFileNameW(ctypes.c_void_p(sys.dllhandle),dll,len(dll))
    c.require(0<size<len(dll) and Path(dll.value).resolve()==PORTABLE/"python313.dll","actual bound loaded DLL")
    files={p.name:p for p in PORTABLE.iterdir() if p.is_file()}
    for mod in tuple(sys.modules.values()):
        for descriptor in ("__file__","__cached__"):
            location=getattr(mod,descriptor,None)
            if location:
                p=Path(location).resolve()
                if not p.is_relative_to(ROOT) and p.is_file():
                    files[str(p)]=p
    return binding(files)


def no_cache(paths):
    for p in paths.values():
        if p.suffix==".py":
            c.require(not p.with_suffix(".pyc").exists() and not list((p.parent/"__pycache__").glob(p.stem+".*.pyc")),
                      "possible repository cached source")


def admit(stack,digest,meter):
    bound=sources()
    no_cache(bound)
    for p in (*bound.values(),FROZEN,ORIGINALS):
        native.locked_file(stack,p)
    conf,_,_=meter.read(FROZEN,digest)
    for name in conf["runtime"]:
        path=Path(name)
        native.locked_file(stack,path if path.is_absolute() else PORTABLE/path)
    c.require(conf["schema"]=="lcl.d269.freeze.v1" and conf["sources"]==binding(bound)
              and conf["runtime"]==runtime() and conf["limits"]==[FIXED,LIMITS],
              "frozen actual source/runtime/configuration")
    roster,_,_=meter.read(ORIGINALS,conf["originals"])
    c.require(roster==targets.roster(),"independently frozen exact originals")
    return conf,roster


def fixtures(path,roster,meter):
    c.require(allocate.allocate({"L1":3},meter.charge,4)["status"]=="CANDIDATE"
              and allocate.allocate({"L1":3},meter.charge,1)["status"]=="INCOMPLETE"
              and allocate.allocate({"L2":3},meter.charge,4)["status"]=="ENGINE_EXHAUSTED_UNCORROBORATED",
              "known exact matcher fixtures")
    r=next(e for e in roster["fixed"] if e["id"]=="mixed-split")
    reject("conflicting-marks",lambda:c.slots(10,1,2,[]),"distinct paired marks")
    bad=r["spec"]|{"switch":0}
    reject("odd-split",lambda:c.transfer(r["profile"],bad,meter.charge),"even suffix")
    c.require("BBBB" in registry()[0] and len(registry()[0])==13,"BBBB registry")
    lab,trace=c.transfer(r["profile"],r["spec"],meter.charge)
    h=c.height(r["profile"])
    M=max(lab.values())
    rows=[]
    for t in trace["transfers"]:
        host=t["host"]
        for z in t["kept"]:
            rows.append((host,z-h-2,abs(c.value(host,M)-z)-h-1))
    raw=durable_candidate(path,"known-raw",{"rows":rows,"original":r["digests"][0]},meter)
    decoded=allocate.labels(r["profile"],r["spec"],rows,meter.charge)
    c.require(decoded==lab,"known raw to actual names agrees with frozen transfer")
    named=durable_candidate(path,"known-decoded",{"labelings":audit(r,decoded,True,meter)},meter)
    relative=Path("evidence/validation/D268_PARITY_SKELETON/FREEZE.json")
    try:
        with ExitStack() as st:
            native.locked_file(st,relative)
    except RuntimeError as e:
        c.require("different opened object" in str(e),"expected relative-path rejection")
    else:
        raise ValueError("relative path accepted")
    with ExitStack() as st:
        native.locked_file(st,ROOT/relative)
    durable_candidate(path,"bound-fixture",{"matcher":True,"relative-path":True},meter)
    try:
        durable_candidate(path,"bound-fixture",{"wrong":True},meter)
    except FileExistsError:
        old,_,_=meter.read(path/"bound-fixture.json")
        c.require(old=={"matcher":True,"relative-path":True},"collision keeps original bytes")
    else:
        raise ValueError("publication collision accepted")
    return {"known-raw":raw,"known-decoded":named}


def child(mode,digest,path,g2):
    m=Meter(LIMITS if mode=="science" else FIXED)
    with ExitStack() as stack:
        conf,roster=admit(stack,digest,m)
        m.write(path/"admission.json",{"freeze":digest,"roster":conf["originals"],"mode":mode,"pid":getpid()})
        if not native.wait(g2,45000):
            raise RuntimeError("second worker gate timeout")
        sources_before=sources()
        records={}
        nodes=0
        terminal="PASS"
        if mode=="science":
            b2=next(e for e in roster["hard"] if e["id"]=="B2")
            result=allocate.allocate(demand(b2),m.charge,1_000_000)
            nodes=result["nodes"]
            records["B2-raw"]=durable_candidate(path,"B2-raw",result,m)
            if result["status"]=="CANDIDATE":
                lab=allocate.labels(b2["profile"],b2["spec"],result["rows"],m.charge)
                records["B2"]=durable_candidate(path,"B2",b2|{"labelings":audit(b2,lab,True,m)},m)
            else:
                terminal=result["status"]
        else:
            c.require(mode=="fixed","observed expected worker path")
            records.update(fixtures(path,roster,m))
            for e in roster["hard"]+roster["fixed"]:
                kind=e["spec"]["kind"]
                if kind=="allocation":
                    continue
                lab,trace=(c.transfer(e["profile"],e["spec"],m.charge) if kind=="transfer"
                           else c.ordinary(e["profile"],kind))
                records[e["id"]]=durable_candidate(path,e["id"],e|{"trace":trace,
                                          "labelings":audit(e,lab,kind=="transfer",m)},m)
        c.require(sources()==sources_before and conf["sources"]==binding(sources())
                  and conf["runtime"]==runtime(),"final exact admitted custody")
        m.write(path/"terminal.json",m.measurements()|{"status":terminal,"records":records,"nodes":nodes})


def pipe_bytes(pipe,limit,closed=False):
    peek=native.api("PeekNamedPipe",native.BOOL,native.HANDLE,native.PTR,native.DWORD,
                    native.PTR,native.PTR,native.PTR)
    available=native.DWORD()
    if not peek(pipe,None,0,None,native.OUT(available),None):
        if closed and ctypes.get_last_error()==native.ERROR_BROKEN_PIPE:
            return b""
        native.check(False)
    c.require(available.value<=limit,"bounded worker pipe frame")
    return native.read(pipe,available.value) if available.value else b""


def ready(pipe,proc,start):
    seen=b""
    while b"\n" not in seen:
        c.require(perf_counter()-start<20 and not native.wait(proc,0),"bounded startup without admission")
        seen+=pipe_bytes(pipe,7-len(seen))
        if b"\n" not in seen:
            sleep(.015)
    c.require(seen in {b"ready\n",b"ready\r\n"},"actual startup-only pipe frame")


def launch(mode,digest,identity):
    c.require(mode in {"fixed","science","interrupted","stale"}
              and re.fullmatch(r"(fixed|science|qualification)-[0-9]{3}",identity),"fresh registered invocation")
    path=OUT/identity
    path.mkdir()
    start, cpu=perf_counter(),process_time()
    with ExitStack() as stack:
        hold=Meter(LIMITS if mode=="science" else FIXED)
        conf,_=admit(stack,digest,hold)
        if mode=="science":
            qual,_,_=hold.read(OUT/"QUALIFIED.json")
            c.require(qual==identity_of_qualification(digest),"same-package positive/adverse native lifecycle")
        native.verify_layout()
        job=stack.enter_context(native.Owned(native.CreateJob(None,None)))
        cap=native.ExtendedLimit()
        cap.basic.flags=0x0008|0x0100|0x0200|0x2000
        cap.basic.active_limit=1
        cap.process_memory=cap.job_memory=512*1024**2
        native.check(native.SetJob(job.handle,native.EXTENDED_LIMIT,native.OUT(cap),ctypes.sizeof(cap)))
        watched=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
        c.require(watched.basic.active_limit==1 and watched.process_memory==watched.job_memory==512*1024**2,
                  "exact native one-worker limits")
        launch_info={}
        exe=Path(sys.executable).resolve()
        native.configure_startup(stack,None,exe,ROOT,Path(__file__).resolve(),
                ["child","science" if mode=="science" else "fixed","0"*64 if mode=="stale" else digest,str(path)],
                launch_info)
        proc=launch_info["process"].handle
        live=[]
        startup={}
        try:
            admission=path/"admission.json"
            c.require(native.image(proc).casefold()==str(exe).casefold(),"exact suspended worker image")
            c.require(native.ResumeThread(launch_info["thread"].handle)==1,"exact initial suspension")
            ready(launch_info["source"].handle,proc,start)
            c.require(not admission.exists(),"no work passed startup gate")
            assign=native.api("AssignProcessToJobObject",native.BOOL,native.HANDLE,native.HANDLE)
            native.check(assign(job.handle,proc))
            startup=native.job_pids(job.handle)
            c.require(native.in_job(proc,job.handle) and startup=={"reported_assigned":1,"pids":[launch_info["pid"]]},
                      "bind actual individual worker before admission")
            native.check(native.SetEvent(launch_info["gates"][0].handle))
            while not admission.exists() and not native.wait(proc,0):
                c.require(perf_counter()-start<=25,"bounded worker admission")
                sleep(.015)
            if mode=="stale":
                c.require(native.wait(proc,3000) and not admission.exists() and native.exit_code(proc)!=0,
                          "stale digest fails before admission")
            else:
                c.require(admission.exists(),"worker admission exists")
                # Worker is held at the second gate once its exclusive receipt closes.
                deadline=perf_counter()+4
                while True:
                    try:
                        a=json.loads(admission.read_bytes())
                        break
                    except (ValueError,PermissionError):
                        c.require(perf_counter()<deadline,"complete worker admission")
                        sleep(.01)
                c.require(a=={"freeze":digest,"pid":launch_info["pid"],"roster":conf["originals"],
                              "mode":"science" if mode=="science" else "fixed"},"same worker/gate identity")
                live_stats=native.accounting(job.handle)
                peak=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                live=[peak.peak_process,peak.peak_job]
                current=native.job_pids(job.handle)
                c.require(live_stats["active"]==live_stats["lifetime"]==1
                          and current==startup and all(0<v<=512*1024**2 for v in live),
                          f"live commitment and PID sample: {live_stats}, {current}, {live}")
                if mode=="interrupted":
                    c.require(not native.wait(proc,0),"actual live worker at interrupt gate")
                    c.require(not native.stop_worker(job.handle,proc) and native.wait(proc,4000),"native interrupted drain")
                    c.require(not (path/"terminal.json").exists(),"no promotion after interruption")
                else:
                    native.check(native.SetEvent(launch_info["gates"][1].handle))
                    while not native.wait(proc,50):
                        wt=native.sample(proc)
                        c.require(perf_counter()-start<hold.limits["wall_seconds"]
                                  and (wt["user"]+wt["kernel"])/10**7+process_time()-cpu<hold.limits["cpu_seconds"],
                                  "actual disjoint CPU and foreground ceilings")
                    c.require(native.exit_code(proc)==0,"completed exact child")
            code=native.exit_code(proc)
            stats=native.accounting(job.handle)
            peaks=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
            after=[peaks.peak_process,peaks.peak_job]
            final_pids=native.job_pids(job.handle)
            c.require(stats["lifetime"]==1 and stats["active"]==0 and final_pids=={"reported_assigned":0,"pids":[]},
                      f"observed single drained native worker: {stats}, {final_pids}")
            c.require(all(0<=v<=512*1024**2 for v in after),"bounded post-drain commitment fields")
            cpu_sample=native.sample(proc)
            c.require((cpu_sample["user"]+cpu_sample["kernel"])/10**7+process_time()-cpu
                      <hold.limits["cpu_seconds"] and perf_counter()-start<hold.limits["wall_seconds"],
                      "actual final disjoint CPU and foreground ceilings")
            output=pipe_bytes(launch_info["source"].handle,4096,closed=True).decode(errors="replace")
            receipts={}
            if mode in {"fixed","science"}:
                term,sha,size=hold.read(path/"terminal.json")
                for key,record in term["records"].items():
                    _,hash_,length=hold.read(path/f"{key}.json",record["sha256"])
                    c.require(length==record["bytes"],"immutable audited archive readback")
                    receipts[key]={"sha256":hash_,"bytes":length}
                receipts["terminal"]={"sha256":sha,"bytes":size}
            elif mode=="stale":
                c.require("source identity" in output,"precise stale digest rejection")
            hold.write(path/"archive.json",{"mode":mode,"status":"PASS","freeze":digest,"native":stats,
                       "exit":code,"live_commit":live,"post_drain_commit":after,"process_times":cpu_sample,
                       "startup_members":startup,"final_members":final_pids,
                       "wall":perf_counter()-start,"controller_cpu":process_time()-cpu,
                       "worker_output":output,"readback":receipts})
        except Exception as exc:
            native.stop_worker(job.handle if native.in_job(proc,job.handle) else None,proc)
            native.wait(proc,4000)
            output=pipe_bytes(launch_info["source"].handle,4096,closed=True).decode(errors="replace") if native.wait(proc,0) else ""
            hold.write(path/"supervisor-failure.json",{"cause":str(exc),"worker_output":output,"mode":mode,
                       "wall":perf_counter()-start,"cpu":process_time()-cpu})
            raise


def identity_of_qualification(digest):
    res={}
    for i,kind in enumerate(("fixed","stale","interrupted"),1):
        p=OUT/f"qualification-{i:03}"/"archive.json"
        raw=p.read_bytes()
        row=json.loads(raw)
        c.require(row["freeze"]==digest and row["mode"]==kind and row["status"]=="PASS","same tested branch")
        res[kind]=sha256(raw).hexdigest()
    return res


def main():
    c.require(Path.cwd().resolve()==ROOT and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
              "exact isolated project interpreter")
    args=ARGV
    if args==["freeze"]:
        m=Meter(FIXED)
        no_cache(sources())
        OUT.mkdir()
        m.write(ORIGINALS,targets.roster())
        m.write(FROZEN,{"schema":"lcl.d269.freeze.v1","sources":binding(sources()),"runtime":runtime(),
                "originals":sha256(ORIGINALS.read_bytes()).hexdigest(),"limits":[FIXED,LIMITS]})
        print(sha256(FROZEN.read_bytes()).hexdigest())
    elif len(args)==6 and args[0]=="child":
        child(args[1],args[2],Path(args[3]),int(args[5]))
    elif len(args)==4 and args[0]=="launch":
        launch(*args[1:])
    elif len(args)==2 and args[0]=="qualify":
        Meter(FIXED).write(OUT/"QUALIFIED.json",identity_of_qualification(args[1]))
    else:
        raise ValueError("unregistered command")


if __name__=="__main__":
    main()
