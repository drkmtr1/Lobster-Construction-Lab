"""Isolated D385 support and serial reviewed release."""
from pathlib import Path
import sys
import time
START=time.perf_counter()
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
LEGACY=HERE.with_name("D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION")
SUPPORT=HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
    raise SystemExit("Requires python -I -S -B")
sys.path[:0]=[str(HERE),str(ROOT),str(LEGACY),str(SUPPORT)]
import encodings.cp437
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from lcl.verify import verify_certificate,verify_graph
from support366 import Native,LimitReached
from worker383 import controller_sample,exact_boundary,pulse_deadline,wait_worker
from frontier385 import DIRECTIONS,LANES,SHAPES,U,Frontier,assemble,digest,original,pack,views
from baseline385 import corrections,raw_seed
import controls385

MiB=2**20
GiB=2**30
PULSE_BYTES=2048
CONTROLLER_HEADROOM=64*MiB
GROUP=ROOT/"runs"/"d385-initial"
ROSTER=HERE/"FROZEN_ROSTER.json"
FILES=("SEEDS.json","EVENTS.jsonl","PULSE.json","OUTCOME.json")
GATES=("SOURCE_FREEZE.json","CONTROL_RECEIPT.json","STOP_RECEIPT.json","ADMISSION.md",
       "MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md")
SOURCES=("worker385.py","frontier385.py","baseline385.py","controls385.py","FROZEN_ROSTER.json",
         "ISSUED_INPUT.txt","PROOFS.md","SELECTOR.md","REGISTRATION.md")
CAPS={"baseline":{"events":1000000,"ops":1000000000,"cpu":180,"wall":270},
      "attempt":{"events":1500000,"states":1000000,"ops":500000000,"cpu":120,"wall":180},
      "lane":{"attempts":2,"events":3000000,"ops":1000000000,"cpu":240,"wall":360},
      "job":{"attempts":6,"events":10000000,"ops":4000000000,"cpu":900,"wall":1350,
             "read":512*MiB,"write":512*MiB,"raw":64*MiB}}

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read(path,maximum=4*MiB):
    if not 0<path.stat().st_size<=maximum:
        raise ValueError(f"compact input bounds: {path.name}")
    return json.loads(path.read_bytes())


def write(path,value):
    with path.open("xb") as f:
        f.write(pack(value))


def roster():
    ans={}
    for k,args in SHAPES.items():
        g=original(*args)
        chk=verify_graph(g)
        if not chk["valid"] or chk["graph_digest"]!=digest(g):
            raise ValueError("original identity failed")
        ans[k]={"graph":g,"digest":digest(g),"views":views(g)}
    return ans


def environment():
    files={HERE/k for k in SOURCES}
    exe=Path(sys.executable).resolve()
    runtime={exe,exe.with_name(f"python{sys.version_info.major}{sys.version_info.minor}.dll")}
    for module in tuple(sys.modules.values()):
        for kind in ("__file__","__cached__"):
            pathname=getattr(module,kind,None)
            if pathname:
                p=Path(pathname)
                if p.is_absolute() and p.is_file():
                    p=p.resolve()
                    if p.is_relative_to(ROOT):
                        if kind=="__file__":
                            files.add(p)
                    else:
                        runtime.add(p)
    return {"sources":{x.relative_to(ROOT).as_posix():sha(x) for x in sorted(files)},
            "runtime":{str(x):sha(x) for x in sorted(runtime)},"python":sys.version,
            "flags":["-I","-S","-B"]}


def expected_freeze():
    return {"environment":environment(),"limits":CAPS,"group":GROUP.name,
            "controls":{k:sha(HERE/k) for k in ("CONTROL_RECEIPT.json","STOP_RECEIPT.json")}}


def gate(freeze,release):
    f=HERE/"SOURCE_FREEZE.json"
    r=HERE/"RELEASE.json"
    if not f.is_file() or not r.is_file() or sha(f)!=freeze or sha(r)!=release:
        raise ValueError("no fresh independently reviewed release")
    expected={"status":"D1_EXECUTED_INDEPENDENTLY_REVIEWED","envelope":"I","group":GROUP.name,
              "cases":list(SHAPES),"files":{x:sha(HERE/x) for x in GATES}}
    if read(r)!=expected or read(f)!=expected_freeze():
        raise ValueError("release, source or runtime drift")
    if shutil.disk_usage(ROOT).free<24*GiB:
        raise ValueError("storage floor")


class Meter:
    def __init__(self,d,native,caps=CAPS):
        self.d,self.native,self.caps=d,native,caps
        self.job={"events":0,"ops":0,"attempts":0}
        self.lanes={k:dict.fromkeys(("attempts","events","ops","cpu","wall"),0) for k in LANES}
        self.used=None
        self.raw=0
        self.mode=None
        self.lane=None
        self.relative_start=None
        self.clock=0
        self.frontier=None

    def sample(self):
        a=self.native.sample()
        a["wall"]-=START
        return a

    def clock_pair(self):
        a=self.native.sample()
        return a["cpu"],a["wall"]

    def guard(self,phase=True):
        a=self.sample()
        for k,margin in (("cpu",2),("wall",2),("read",CONTROLLER_HEADROOM+4*MiB+2*self.raw),
                         ("write",CONTROLLER_HEADROOM+4*MiB)):
            if a[k]>=self.caps["job"][k]-margin:
                raise LimitReached("job-"+k)
        if phase and self.mode is not None:
            now=(a["cpu"],a["wall"]+START)
            elapsed,_=exact_boundary(now,self.relative_start,self.caps[self.mode])
            for k in ("cpu","wall"):
                if elapsed[k]>=self.caps[self.mode][k]-1:
                    raise LimitReached(self.mode+"-"+k)
                if self.lane is not None and elapsed[k]+self.lanes[self.lane][k]>=self.caps["lane"][k]-1:
                    raise LimitReached("lane-"+k)
        if shutil.disk_usage(ROOT).free<24*GiB:
            raise LimitReached("storage-floor")

    def pulse(self):
        deadline=START+self.caps["job"]["wall"]
        if self.mode is not None:
            deadline=min(deadline,self.relative_start[1]+self.caps[self.mode]["wall"])
            if self.lane is not None:
                deadline=min(deadline,self.relative_start[1]+self.caps["lane"]["wall"]-self.lanes[self.lane]["wall"])
        raw=pack({"wall_deadline":deadline,"mode":self.mode,"lane":self.lane,"job":self.job,
                  "used":self.used,"pending":self.frontier.pending if self.frontier else None,
                  "prefix_stack":self.frontier.in_progress if self.frontier else [],
                  "candidate_digest":self.hasher.hexdigest() if self.mode else None})
        if len(raw)>PULSE_BYTES:
            raise ValueError("oversized watchdog pulse")
        p=self.d/"PULSE.json"
        fresh=p.with_suffix(".tmp")
        fresh.write_bytes(raw)
        for j in range(6):
            try:
                fresh.replace(p)
                break
            except PermissionError:
                if j==5:
                    raise
                time.sleep(.02)

    def begin(self,mode,lane=None):
        self.guard(False)
        if lane is not None:
            r=self.lanes[lane]
            if self.job["attempts"]>=self.caps["job"]["attempts"]:
                raise LimitReached("job-attempts")
            if any(r[k]>=self.caps["lane"][k] for k in ("attempts","events","ops","cpu","wall")):
                raise LimitReached("lane-limit")
            self.job["attempts"]+=1
            r["attempts"]+=1
        self.mode,self.lane=mode,lane
        self.relative_start=self.clock_pair()
        self.used={"events":0,"ops":0}
        if lane is not None:
            self.used["states"]=0
        self.clock=0
        self.hasher=hashlib.sha256()
        self.pulse()

    def bump(self,key,count):
        pairs=[(self.mode,self.used)]
        if key!="states":
            pairs.append(("job",self.job))
            if self.lane:
                pairs.append(("lane",self.lanes[self.lane]))
        for phase,data in pairs:
            if data[key]+count>self.caps[phase][key]:
                raise LimitReached(phase+"-"+key)
        for _,data in pairs:
            data[key]+=count

    def ops(self,num=1):
        self.clock+=num
        if self.clock>=8192:
            self.guard()
            self.clock=0
        self.bump("ops",num)

    def event(self,tag,units,detail=()):
        if self.used["events"]%4096==0:
            self.guard()
            self.pulse()
        self.ops(units)
        self.bump("events",1)
        self.hasher.update(pack((tag,detail)))

    def state(self,kind,key):
        if self.used["states"]>=self.caps[self.mode]["states"]:
            raise LimitReached(self.mode+"-states")
        self.event(kind,24,key)
        self.used["states"]+=1

    def emit(self,stream,row,terminal=False):
        raw=pack(row)
        reserve=256*1024 if terminal else MiB
        if self.raw+len(raw)>self.caps["job"]["raw"]-reserve:
            raise LimitReached("retained-raw")
        if stream.write(raw)!=len(raw):
            raise OSError("short output")
        self.raw+=len(raw)

    def finish(self):
        elapsed,ok=exact_boundary(self.clock_pair(),self.relative_start,self.caps[self.mode])
        if self.lane is not None:
            for k,v in elapsed.items():
                self.lanes[self.lane][k]+=v
                ok=ok and self.lanes[self.lane][k]<=self.caps["lane"][k]
        result={**self.used,**elapsed,"within_time":ok,"digest":self.hasher.hexdigest(),
                "pending":self.frontier.pending if self.frontier else None,
                "state_stack":self.frontier.in_progress if self.frontier else []}
        if ok:
            self.mode,self.lane,self.used,self.frontier=None,None,None,None
            self.pulse()
        return result


def run_case(case,rec,directory,native,caps=CAPS):
    directory.mkdir()
    meter=Meter(directory,native,caps)
    graph=rec["graph"]
    book={direction:{lane:{"status":"UNVISITED"} for lane in LANES} for direction in DIRECTIONS}
    seeds={}
    baseline={}
    with (directory/"EVENTS.jsonl").open("xb",buffering=0) as log:
        def emit(row,terminal=False):
            meter.emit(log,row,terminal)
        meter.begin("baseline")
        baseline_status="COMPLETE"
        seeds_frozen=False
        raw_stopped=False
        try:
            for direction in DIRECTIONS:
                seeds[direction]=raw_seed(rec["views"][direction],graph,meter)
            if meter.raw+len(pack(seeds))>caps["job"]["raw"]-MiB:
                raise LimitReached("retained-raw")
            with (directory/"SEEDS.json").open("xb") as f:
                meter.emit(f,seeds)
            emit({"event":"seeds_frozen","sha256":sha(directory/"SEEDS.json")})
            seeds_frozen=True
            for direction in DIRECTIONS:
                base=corrections(rec["views"][direction],graph,seeds[direction],meter)
                for key in ("composition","reflection"):
                    meter.event("v",250+30*len(graph["edges"])**2,(direction,key))
                    if base[key] is not None and not verify_certificate(graph,base[key],rec["digest"])["valid"]:
                        raise ValueError("baseline original checker rejection")
                baseline[direction]=base
        except LimitReached as exc:
            baseline_status="INCOMPLETE"
            raw_stopped=str(exc)=="retained-raw"
            emit({"event":"baseline_limit","reason":str(exc)},True)
            if not (directory/"SEEDS.json").exists():
                with (directory/"SEEDS.json").open("xb") as f:
                    meter.emit(f,seeds,True)
        phase=meter.finish()
        emit({"event":"baseline_finish","status":baseline_status,"measurement":phase,"corrections":baseline,
              "seeds_frozen":seeds_frozen},True)
        if not phase["within_time"]:
            raise ValueError("late baseline terminal clock")
        if seeds_frozen:
            for direction in DIRECTIONS:
                implied=None
                for lane in LANES:
                    if implied:
                        book[direction][lane]={"status":"IMPLIED","source":implied}
                        emit({"event":"implied","direction":direction,"lane":lane,"source":implied},True)
                        continue
                    if raw_stopped:
                        book[direction][lane]={"status":"UNVISITED","reason":"retained-raw"}
                        continue
                    try:
                        meter.begin("attempt",lane)
                    except LimitReached as e:
                        book[direction][lane]={"status":"UNVISITED","reason":str(e)}
                        continue
                    emit({"event":"attempt_start","direction":direction,"lane":lane},True)
                    f=Frontier(rec["views"][direction],lane,meter,emit)
                    meter.frontier=f
                    witness=None
                    reason=None
                    try:
                        route=f.solve(0,U)
                        status="EXHAUSTED" if route is None else "POSITIVE"
                        if route is not None:
                            meter.event("v",350+30*len(graph["edges"])**2,(direction,lane))
                            witness=assemble(route,rec["views"][direction],graph,lane)
                            if not verify_certificate(graph,witness["labels"],rec["digest"])["valid"]:
                                raise ValueError("frontier original checker rejection")
                            implied=lane
                        f.pending=None
                    except LimitReached as exc:
                        status="INCOMPLETE"
                        reason=str(exc)
                        raw_stopped=reason=="retained-raw"
                    elapsed=meter.finish()
                    row={"status":status,"reason":reason,"counts":f.counts,"measurement":elapsed,
                         "witness":witness}
                    emit({"event":"attempt_finish","direction":direction,"lane":lane,**row},True)
                    book[direction][lane]={k:v for k,v in row.items() if k!="witness"}
                    if not elapsed["within_time"]:
                        raise ValueError("late attempt terminal clock")
    out={"case":case,"graph_digest":rec["digest"],"baseline":baseline_status,
         "directions":book,"counters":meter.job,"lane_counters":meter.lanes}
    write(directory/"OUTCOME.json",out)
    sizes={k:(directory/k).stat().st_size for k in FILES}
    digests={k:{"bytes":n,"sha256":sha(directory/k)} for k,n in sizes.items()}
    observed=meter.sample()
    booked={**observed,"read":observed["read"]+sum(sizes.values())+MiB,"write":observed["write"]+MiB}
    booked["cpu"]+=1
    booked["wall"]+=1
    if any(booked[k]>caps["job"][k] for k in ("cpu","wall","read","write")):
        raise ValueError("scientific book closure headroom")
    final={"case":case,"files":digests,"native":observed,"booked":booked}
    if sum(sizes.values())+len(pack(final))>caps["job"]["raw"]:
        raise ValueError("exact final physical retained bytes exceed allocation")
    write(directory/"SEAL.json",final)
    return out


def checked_seal(d,case,preflight=None):
    seal=read(d/"SEAL.json",65536)
    out=read(d/"OUTCOME.json",65536)
    if seal["case"]!=case or out["case"]!=case or set(seal["files"])!=set(FILES):
        raise ValueError("seal identity")
    sizes={x:(d/x).stat().st_size for x in FILES}
    if (sum(sizes.values())+(d/"SEAL.json").stat().st_size>CAPS["job"]["raw"] or
        any(not (d/x).resolve().is_relative_to(d.resolve()) for x in FILES) or
        seal["native"]["memory_limit"]!=GiB or seal["native"]["active_process_limit"]!=1 or
        not 0<seal["native"]["peak_commit"]<=GiB or
        not seal["native"]["read"]+sum(sizes.values())<=seal["booked"]["read"] or
        any(not 0<=seal["booked"][x]<=CAPS["job"][x] for x in ("cpu","wall","read","write")) or
        any(type(out["counters"][x]) is not int or not 0<=out["counters"][x]<=CAPS["job"][x]
            for x in ("attempts","events","ops"))):
        raise ValueError("sealed scope bounds")
    if preflight is not None:
        preflight(seal,sum(sizes.values()))
    for x,n in sizes.items():
        if seal["files"][x]!={"bytes":n,"sha256":sha(d/x)}:
            raise ValueError("sealed byte identity")
    return sha(d/"SEAL.json"),seal


def preflight_io(seal,size,before,current):
    projected={x:current[x]-before[x]+(size+256*1024 if x=="read" else 0) for x in before}
    if any(projected[x]>CONTROLLER_HEADROOM or seal["booked"][x]+projected[x]>CAPS["job"][x]
           for x in projected):
        raise ValueError("prospective combined native I/O before seal digest")


def close_book(log,d,case,launch,wall=CAPS["job"]["wall"]):
    process=None
    before=controller_sample()
    poll={"booked_bytes":0}
    try:
        started=time.perf_counter()
        process=launch()
        if wait_worker(process,d/"PULSE.json",wall,poll,started):
            raise RuntimeError("worker stopped without a usable seal")
        identity,seal=checked_seal(d,case,lambda s,n:preflight_io(s,n,before,controller_sample()))
        after=controller_sample()
        delta={x:after[x]-before[x] for x in before}
        if any(delta[x]>CONTROLLER_HEADROOM or seal["booked"][x]+delta[x]>CAPS["job"][x]
               for x in delta):
            raise ValueError("measured combined native I/O")
    except (Exception,KeyboardInterrupt) as exc:
        if process is not None and process.poll() is None:
            process.kill()
            process.wait()
        after=controller_sample()
        log.write(pack({"event":"unsealed","case":case,"cause":str(exc),"poll":poll,
                        "controller_io":{x:after[x]-before[x] for x in before},"booked_upper_bound":CAPS["job"]}))
        return False
    log.write(pack({"event":"sealed","case":case,"seal":identity,"poll":poll,"controller_io":delta}))
    return True


def launch(*args):
    return subprocess.Popen([sys.executable,"-I","-S","-B",str(Path(__file__)),*args])


def campaign(freeze,release):
    gate(freeze,release)
    GROUP.mkdir()
    with (GROUP/"JOURNAL.jsonl").open("xb",buffering=0) as log:
        for case in SHAPES:
            log.write(pack({"event":"book","case":case,"freeze":freeze,"release":release}))
            if not close_book(log,GROUP/case,case,lambda:launch("science",case,freeze,release)):
                raise SystemExit("Unsealed booking preserved; next original unvisited")


def stop_fixture(out):
    with tempfile.TemporaryDirectory(dir=ROOT/"runs") as temp:
        folder=Path(temp)
        marker=folder/"partial.json"
        with (folder/"book.jsonl").open("xb",buffering=0) as log:
            log.write(pack({"event":"book","case":"fixture"}))
            good=close_book(log,folder,"fixture",lambda:launch("fixed-pause",str(marker)),wall=8)
        rows=[json.loads(x) for x in (folder/"book.jsonl").read_bytes().splitlines()]
        if good or read(marker)["prefix"]!="retained" or rows[-1]["booked_upper_bound"]!=CAPS["job"]:
            raise ValueError("actual fixed timeout and conservative drain failed")
        write(out,{"status":"PASS","actual_timeout_and_drain":True,"prefix":read(marker),
                   "pulse":read(folder/"PULSE.json"),"journal":rows})


def main(args):
    mode=args[0] if args else ""
    if mode=="campaign" and len(args)==3:
        campaign(*args[1:])
        return
    if mode=="stop-fixture" and len(args)==2:
        stop_fixture(Path(args[1]))
        return
    native=Native()
    if mode=="fixed-pause" and len(args)==2:
        marker=Path(args[1])
        if marker.name!="partial.json" or not marker.resolve().is_relative_to(ROOT/"runs"):
            raise ValueError("unsafe fixed marker")
        write(marker,{"prefix":"retained","native":native.sample()})
        write(marker.parent/"PULSE.json",{"wall_deadline":time.perf_counter()+1,"scope":"fixed direction-lane"})
        time.sleep(100)
    elif mode=="freeze-originals" and len(args)==1:
        write(ROSTER,roster())
        print(json.dumps(native.sample()))
    elif mode=="controls" and len(args)==2:
        checks=controls385.run(ROOT,native,run_case,checked_seal,gate,preflight_io,
                               exact_boundary,pulse_deadline,CAPS)
        write(Path(args[1]),{"status":"PASS","checks":checks,"native":native.sample(),
                              "environment":environment()})
    elif mode=="freeze" and len(args)==1:
        ctrl=read(HERE/"CONTROL_RECEIPT.json")
        if ctrl["status"]!="PASS" or ctrl["environment"]!=environment() or read(HERE/"STOP_RECEIPT.json")["status"]!="PASS":
            raise ValueError("isolated qualification mismatch")
        write(HERE/"SOURCE_FREEZE.json",expected_freeze())
    elif mode=="science" and len(args)==4:
        case,freeze,release=args[1:]
        gate(freeze,release)
        last=json.loads((GROUP/"JOURNAL.jsonl").read_bytes().splitlines()[-1])
        if last!={"event":"book","case":case,"freeze":freeze,"release":release} or case not in SHAPES:
            raise ValueError("unbooked authority")
        rec=read(ROSTER)[case]
        if rec["graph"]!=original(*SHAPES[case]) or rec["digest"]!=digest(rec["graph"]):
            raise ValueError("frozen named original changed")
        run_case(case,rec,GROUP/case,native)
    else:
        raise SystemExit("unknown explicitly scoped mode")


if __name__=="__main__":
    main(sys.argv[1:])
