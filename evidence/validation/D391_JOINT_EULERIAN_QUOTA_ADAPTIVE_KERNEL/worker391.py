"""D391 independently admitted one-worker controller."""
from pathlib import Path
import sys
import time
START = time.perf_counter()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEGACY = HERE.with_name("D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION")
SUPPORT = HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
PRIOR = HERE.with_name("D385_FRONTIER_STATE_ONE_HOLE")
if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
    raise SystemExit("Requires python -I -S -B")
KERNEL = HERE.with_name("D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION")
sys.path[:0] = [str(HERE), str(ROOT), str(LEGACY), str(SUPPORT), str(PRIOR), str(KERNEL)]
import encodings.cp437
import hashlib
import json
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
from support366 import Native, LimitReached
from worker383 import controller_sample, exact_boundary, pulse_deadline
from quota391 import CASES, LANES, pack, run_p, run_g
import controls391

MiB=2**20
GiB=2**30
PULSE_BYTES=2048
WATCHDOG_POLL_MS=300
WATCHDOG_READ_BOOK=40*MiB
CONTROLLER_HEADROOM=112*MiB
GROUP=ROOT/"runs"/"d391-initial"
ROSTER=HERE/"FROZEN_ROSTER.json"
FILES=("EVENTS.jsonl","PULSE.json","OUTCOME.json")
GATES=("SOURCE_FREEZE.json","CONTROL_RECEIPT.json","STOP_RECEIPT.json","ADMISSION.md",
       "MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md","ORIGINAL_REVIEW.json")
SOURCES=("worker391.py","quota391.py","controls391.py","FROZEN_ROSTER.json",
         "ISSUED_INPUT.txt","PROOFS.md","SELECTOR.md","REGISTRATION.md",
         "D390_READBACK.json","INTAKE_SOURCES.json","ORIGINAL_REVIEW.json","freeze391.py")
CAPS={
    "P":{"attempts":1,"events":10_000_000,"states":2_000_000,"ops":2_000_000_000,"cpu":180,"wall":270},
    "G":{"attempts":1,"events":500_000_000,"states":125_000_000,"ops":150_000_000_000,"cpu":3600,"wall":5400},
    "job":{"attempts":2,"events":510_000_000,"states":127_000_000,"ops":152_000_000_000,
           "cpu":3780,"wall":5670,"read":512*MiB,"write":512*MiB,"raw":64*MiB}
}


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
              "cases":list(CASES),"files":{x:sha(HERE/x) for x in GATES}}
    if read(r)!=expected or read(f)!=expected_freeze():
        raise ValueError("release, source or runtime drift")
    if shutil.disk_usage(ROOT).free<24*GiB:
        raise ValueError("storage floor")


class Meter:
    def __init__(self,d,native,caps=CAPS):
        self.d,self.native,self.caps=d,native,caps
        self.job={"events":0,"ops":0,"attempts":0,"states":0}
        self.lanes={k:dict.fromkeys(("attempts","events","ops","cpu","wall","states"),0) for k in LANES}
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
                if self.lane is not None and elapsed[k]+self.lanes[self.lane][k]>=self.caps[self.lane][k]-1:
                    raise LimitReached("lane-"+k)
        if shutil.disk_usage(ROOT).free<24*GiB:
            raise LimitReached("storage-floor")

    def pulse(self):
        deadline=START+self.caps["job"]["wall"]
        if self.mode is not None:
            deadline=min(deadline,self.relative_start[1]+self.caps[self.mode]["wall"])
            if self.lane is not None:
                deadline=min(deadline,self.relative_start[1]+self.caps[self.lane]["wall"]-self.lanes[self.lane]["wall"])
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
            if any(r[k]>=self.caps[lane][k] for k in ("attempts","events","ops","cpu","wall")):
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
        pairs=[(self.mode,self.used),("job",self.job),(self.lane,self.lanes[self.lane])]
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

    def events(self,tag,count,units,detail=()):
        previous=self.used["events"]
        if previous==0 or previous//4096!=(previous+count)//4096:
            self.guard()
            self.pulse()
        self.ops(units)
        self.bump("events",count)
        self.hasher.update(pack((tag,count,detail)))

    def event(self,tag,units,detail=()):
        self.events(tag,1,units,detail)

    def state(self,kind,key):
        for phase, counts in ((self.mode,self.used), (self.lane,self.lanes[self.lane]), ("job",self.job)):
            if counts["states"] >= self.caps[phase]["states"]:
                raise LimitReached(phase+"-states")
        self.event(kind,24,key)
        self.bump("states",1)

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
                ok=ok and self.lanes[self.lane][k]<=self.caps[self.lane][k]
        result={**self.used,**elapsed,"within_time":ok,"digest":self.hasher.hexdigest(),
                "pending":self.frontier.pending if self.frontier else None,
                "state_stack":self.frontier.in_progress if self.frontier else []}
        if ok:
            self.mode,self.lane,self.used,self.frontier=None,None,None,None
            self.pulse()
        return result


def gate_receipt(case, rec, binding, p):
    return {"event": "g_gate", "case": case, "target": rec["digest"], **binding,
            "p_status": p["status"], "p_receipt": sha256_bytes(pack(p)),
            "eligible": p["status"] == "EXHAUSTED" and p["tally"] is not None
            and p["tally"]["witness"] is None and p["measurement"]["within_time"]}


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def check_trigger(case, rec, binding, p, receipt):
    if receipt != gate_receipt(case, rec, binding, p) or not receipt["eligible"]:
        raise ValueError("P-to-G receipt does not authorize G")


def run_case(case, rec, directory, native, caps=CAPS, binding=None):
    if binding is None:
        binding = {"freeze": "FIXED", "release": "FIXED"}
    directory.mkdir()
    meter = Meter(directory, native, caps)
    if rec["digest"] != sha256_bytes(pack(rec["target"])):
        raise ValueError("frozen named original identity changed")
    bindings = {"target": rec["digest"], "logs": sha256_bytes(pack(rec["logs"])), **binding}
    book = {}
    with (directory/"EVENTS.jsonl").open("xb",buffering=0) as log:
        meter.emit(log, {"event": "frozen_original", "case": case, "bindings": bindings}, True)

        def attempt(lane, search):
            try:
                meter.begin(lane, lane)
            except LimitReached as exc:
                return {"status": "UNVISITED", "reason": str(exc), "tally": None, "measurement": None}
            meter.frontier = SimpleNamespace(pending=None,in_progress=[])
            meter.emit(log, {"event": "attempt_start", "lane": lane}, True)
            reason = None
            tally = None
            try:
                tally = search(rec, meter, lambda row:meter.emit(log,row))
                status = "POSITIVE" if tally["witness"] else "EXHAUSTED"
            except LimitReached as exc:
                status, reason = "INCOMPLETE", str(exc)
            measured = meter.finish()
            row = {"status": status, "reason": reason, "tally": tally, "measurement": measured}
            meter.emit(log, {"event": "attempt_finish", "lane": lane, **row}, True)
            if not measured["within_time"]:
                raise ValueError("late exact lane terminal clock")
            return row

        book["P"] = attempt("P", run_p)
        gate = gate_receipt(case, rec, binding, book["P"])
        gate_position = log.tell()
        meter.emit(log, gate, True)
        if gate["eligible"]:
            with (directory/"EVENTS.jsonl").open("rb") as receipt_stream:
                receipt_stream.seek(gate_position)
                raw_receipt = receipt_stream.readline(4096)
            if raw_receipt != pack(gate):
                raise ValueError("P-to-G committed receipt identity")
            check_trigger(case, rec, binding, book["P"], json.loads(raw_receipt))
            book["G"] = attempt("G", run_g)
        else:
            book["G"] = {"status":"UNVISITED","reason":"P-"+book["P"]["status"],
                         "tally":None,"measurement":None}
    out = {"case":case,"bindings":bindings,"lanes":book,"g_gate":gate,
           "counters":meter.job,"lane_counters":meter.lanes}
    write(directory/"OUTCOME.json",out)
    sizes = {key:(directory/key).stat().st_size for key in FILES}
    digests = {key:{"bytes":size,"sha256":sha(directory/key)} for key,size in sizes.items()}
    observed = meter.sample()
    booked = {**observed,"read":observed["read"]+sum(sizes.values())+MiB,
              "write":observed["write"]+MiB,"cpu":observed["cpu"]+1,"wall":observed["wall"]+1}
    if any(booked[key]>caps["job"][key] for key in ("cpu","wall","read","write")):
        raise ValueError("scientific book closure headroom")
    final = {"case":case,"files":digests,"native":observed,"booked":booked}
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
            for x in ("attempts","events","ops","states"))):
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


def planned_pulse_bytes(wall_seconds):
    milliseconds=wall_seconds*1000
    return (((milliseconds+WATCHDOG_POLL_MS-1)//WATCHDOG_POLL_MS)+1)*PULSE_BYTES


def wait_worker(child,path,wall,poll,started):
    if planned_pulse_bytes(wall)>WATCHDOG_READ_BOOK:
        raise ValueError("watchdog plan exceeds dedicated bounded pulse budget")
    end=started+wall
    try:
        while child.poll() is None:
            deadline=end
            try:
                active=pulse_deadline(path,poll,WATCHDOG_READ_BOOK)
                if active is not None:
                    deadline=min(deadline,active)
            except (OSError,ValueError):
                pass
            if time.perf_counter()>=deadline:
                raise TimeoutError("lane or job watchdog cutoff")
            time.sleep(WATCHDOG_POLL_MS/1000)
        return child.returncode
    except (TimeoutError,LimitReached,KeyboardInterrupt):
        if child.poll() is None:
            child.kill()
        child.wait()
        return -1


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
        for case in CASES:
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
    elif mode=="controls" and len(args)==2:
        checks=controls391.run(ROOT,native,run_case,checked_seal,gate,preflight_io,
                               exact_boundary,planned_pulse_bytes,WATCHDOG_READ_BOOK,CAPS,gate_receipt,check_trigger)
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
        if last!={"event":"book","case":case,"freeze":freeze,"release":release} or case not in CASES:
            raise ValueError("unbooked authority")
        rec=read(ROSTER)[case]
        run_case(case,rec,GROUP/case,native,binding={"freeze":freeze,"release":release})
    else:
        raise SystemExit("unknown explicitly scoped mode")


if __name__=="__main__":
    main(sys.argv[1:])
