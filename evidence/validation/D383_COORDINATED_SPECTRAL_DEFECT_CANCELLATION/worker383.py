"""D383 isolated fixed support, fresh release, and serial scientific books."""
from pathlib import Path
import sys
import time

START=time.perf_counter()
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SUPPORT=HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
    raise SystemExit("Requires python -I -S -B")
sys.path[:0]=[str(HERE),str(ROOT),str(SUPPORT)]

import encodings.cp437
from collections import Counter
import ctypes
from ctypes.wintypes import BOOL,HANDLE
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from lcl.verify import verify_graph,verify_certificate
from support366 import Native,LimitReached
from core383 import LANES,SHAPES,Search,digest,original,pack,prepare
import controls383

MIB=1<<20
GIB=1<<30
GROUP=ROOT/"runs"/"d383-initial"
ROSTER=HERE/"FROZEN_ROSTER.json"
BOUND=("worker383.py","core383.py","controls383.py","FROZEN_ROSTER.json","ISSUED_INPUT.txt",
       "PROOFS.md","CONTROLS.md","REGISTRATION.md")
GATES=("SOURCE_FREEZE.json","CONTROL_RECEIPT.json","STOP_RECEIPT.json","ADMISSION.md",
       "MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md")
LIMITS={"root":{"tests":500000,"ops":500000000,"cpu":60,"wall":90},
        "lane":{"roots":9,"tests":3000000,"ops":2000000000,"cpu":300,"wall":450},
        "job":{"roots":36,"tests":12000000,"ops":8000000000,"cpu":1200,"wall":1800,
               "read":512*MIB,"write":512*MIB,"raw":64*MIB}}
FILES=("EVENTS.jsonl","PULSE.json","OUTCOME.json")
PULSE_BYTES=2048
CONTROLLER_HEADROOM=64*MIB


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read(path,limit=4*MIB):
    if not 0<path.stat().st_size<=limit:
        raise ValueError(f"compact input bounds: {path.name}")
    return json.loads(path.read_bytes())


def write(path,value):
    with path.open("xb") as f:
        f.write(pack(value))


class IO(ctypes.Structure):
    _fields_=[(key,ctypes.c_ulonglong) for key in
              ("reads","writes","other","read_bytes","write_bytes","other_bytes")]


def controller_sample():
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    kernel.GetCurrentProcess.restype=HANDLE
    kernel.GetProcessIoCounters.argtypes=(HANDLE,ctypes.POINTER(IO))
    kernel.GetProcessIoCounters.restype=BOOL
    sample=IO()
    if not kernel.GetProcessIoCounters(kernel.GetCurrentProcess(),ctypes.byref(sample)):
        raise ctypes.WinError(ctypes.get_last_error())
    return {"read":sample.read_bytes,"write":sample.write_bytes}


def exact_boundary(stop,start,caps):
    elapsed={"cpu":stop[0]-start[0],"wall":stop[1]-start[1]}
    return elapsed,all(0<=elapsed[k]<=caps[k] for k in elapsed)


def roster():
    rows={}
    for case,shape in SHAPES.items():
        graph=original(*shape)
        ck=verify_graph(graph)
        if not ck["valid"] or ck["graph_digest"]!=digest(graph):
            raise ValueError("invalid original")
        degree=Counter(u for edge in graph["edges"] for u in edge)
        core=sorted(u for u in graph["vertices"] if degree[u]>1)
        rows[case]={"graph":graph,"digest":digest(graph),"roots":{u:prepare(graph,u) for u in core}}
    return rows


def environment():
    files=[*(HERE/n for n in BOUND),SUPPORT/"support366.py",ROOT/"lcl"/"verify.py",ROOT/"lcl"/"__init__.py"]
    exe=Path(sys.executable).resolve()
    runtime={exe,exe.with_name(f"python{sys.version_info.major}{sys.version_info.minor}.dll")}
    for mod in tuple(sys.modules.values()):
        for attr in ("__file__","__cached__"):
            name=getattr(mod,attr,None)
            if name and Path(name).is_absolute() and Path(name).is_file():
                p=Path(name).resolve()
                if not p.is_relative_to(ROOT):
                    runtime.add(p)
    return {"files":{p.relative_to(ROOT).as_posix():sha(p) for p in files},
            "runtime":{str(p):sha(p) for p in sorted(runtime)},"python":sys.version,"flags":["-I","-S","-B"]}


def freeze_expected():
    return {"environment":environment(),"limits":LIMITS,"group":GROUP.name,
            "controls":{n:sha(HERE/n) for n in ("CONTROL_RECEIPT.json","STOP_RECEIPT.json")}}


def gate(freeze,release):
    f=HERE/"SOURCE_FREEZE.json"
    r=HERE/"RELEASE.json"
    if not f.is_file() or not r.is_file() or sha(f)!=freeze or sha(r)!=release:
        raise ValueError("no fresh independently reviewed release")
    expected={"status":"D1_EXECUTED_INDEPENDENTLY_REVIEWED","envelope":"I","group":GROUP.name,
              "cases":list(SHAPES),"files":{n:sha(HERE/n) for n in GATES}}
    if read(r)!=expected or read(f)!=freeze_expected():
        raise ValueError("released scope, source, controls, or runtime changed")
    if shutil.disk_usage(ROOT).free<24*GIB:
        raise ValueError("storage floor")


class Meter:
    def __init__(self,directory,native,limits=LIMITS):
        self.d=directory
        self.native=native
        self.limits=limits
        self.job={"tests":0,"ops":0,"roots":0}
        self.lane=None
        self.root=None
        self.lane_start=None
        self.root_start=None
        self.last_check=0
        self.since_check=0
        self.raw=0
        self.lane_name=None
        self.root_name=None

    def emit(self,stream,row):
        block=pack(row)
        self.raw+=len(block)
        if self.raw>self.limits["job"]["raw"]-MIB:
            raise LimitReached("job-retained")
        if stream.write(block)!=len(block):
            raise OSError("short receipt write")

    def pulse(self,report=None):
        lane_end=None if self.lane_start is None else self.lane_start[1]+self.limits["lane"]["wall"]
        root_end=None if self.root_start is None else self.root_start[1]+self.limits["root"]["wall"]
        p=self.d/"PULSE.json"
        temp=p.with_suffix(".tmp")
        row={"lane":self.lane_name,"root":self.root_name,"job":self.job,"lane_used":self.lane,
             "root_used":self.root,"wall_deadline":min(x for x in (START+self.limits["job"]["wall"],lane_end,root_end) if x is not None),
             "report":report}
        block=pack(row)
        with temp.open("wb") as f:
            if len(block)>PULSE_BYTES:
                raise ValueError("oversized watchdog pulse")
            if f.write(block)!=len(block):
                raise OSError("short pulse")
        for attempt in range(6):
            try:
                temp.replace(p)
                break
            except PermissionError:
                if attempt==5:
                    raise
                time.sleep(.02)

    def stamp(self):
        x=self.native.sample()
        return (x["cpu"],x["wall"])

    def sample(self):
        x=self.native.sample()
        x["wall"]-=START
        return x

    def check(self):
        x=self.sample()
        for name,margin in (("cpu",2),("wall",2),("read",CONTROLLER_HEADROOM+4*MIB+2*self.raw),
                            ("write",CONTROLLER_HEADROOM+4*MIB)):
            if x[name]>=self.limits["job"][name]-margin:
                raise LimitReached("job-"+name)
        for group,start in (("lane",self.lane_start),("root",self.root_start)):
            if start is not None:
                if x["cpu"]-start[0]>=self.limits[group]["cpu"]-1:
                    raise LimitReached(group+"-cpu")
                if x["wall"]+START-start[1]>=self.limits[group]["wall"]-1:
                    raise LimitReached(group+"-wall")
        if shutil.disk_usage(ROOT).free<24*GIB:
            raise LimitReached("job-storage")

    def begin_lane(self,lane):
        self.lane={"tests":0,"ops":0,"roots":0}
        self.lane_name=lane
        self.lane_start=self.stamp()
        self.pulse()

    def begin_root(self,root):
        self.check()
        self.bump("roots",1,include_root=False)
        self.root={"tests":0,"ops":0}
        self.root_name=root
        self.root_start=self.stamp()
        self.pulse()

    def bump(self,key,n,include_root=True):
        levels=[("job",self.job),("lane",self.lane)]
        if include_root:
            levels.append(("root",self.root))
        for group,count in levels:
            if count is not None and count[key]+n>self.limits[group][key]:
                raise LimitReached(group+"-"+key)
        for _,count in levels:
            if count is not None:
                count[key]+=n

    def ops(self,n=1):
        self.since_check+=n
        if self.since_check>=8192:
            self.check()
            self.since_check=0
        self.bump("ops",n)

    def test(self,search):
        if self.root["tests"]%4096==0:
            self.check()
            self.pulse(search.report())
        self.bump("tests",1)

    def end_root(self,stream,status,search,why,witness):
        stop=self.stamp()
        elapsed,within=exact_boundary(stop,self.root_start,self.limits["root"])
        self.emit(stream,{"event":"root_finish","lane":self.lane_name,"root":self.root_name,"status":status,
                          "why":why,"used":self.root,**elapsed,"within_time":within,
                          "trace":search.report() if search else None,
                          "witness":witness})
        if not within:
            raise ValueError("late root terminal boundary")
        self.root,self.root_start,self.root_name=None,None,None
        self.pulse()

    def end_lane(self,stream,status):
        stop=self.stamp()
        elapsed,within=exact_boundary(stop,self.lane_start,self.limits["lane"])
        self.emit(stream,{"event":"lane_finish","lane":self.lane_name,"status":status,"used":self.lane,
                          **elapsed,"within_time":within})
        if not within:
            raise ValueError("late lane terminal boundary")
        self.lane,self.lane_start,self.lane_name=None,None,None
        self.pulse()


def run_case(case,record,directory,native,limits=LIMITS):
    directory.mkdir()
    graph=record["graph"]
    roots=record["roots"]
    meter=Meter(directory,native,limits)
    outcomes={}
    positives={}
    with (directory/"EVENTS.jsonl").open("xb",buffering=0) as events:
        for lane in LANES:
            source="I" if "I" in positives else next((x for x in ("S","B3") if x in positives),None)
            all_roots={root:"UNVISITED" for root in roots}
            if source and ("I" in positives or lane=="O"):
                all_roots[positives[source]]="IMPLIED"
                outcomes[lane]={"status":"IMPLIED","source":source,"roots":all_roots}
                meter.emit(events,{"event":"implied","lane":lane,**outcomes[lane]})
                continue
            meter.begin_lane(lane)
            reason=None
            for root,plan in roots.items():
                search=None
                status="EXHAUSTED"
                witness=None
                why=None
                try:
                    meter.begin_root(root)
                    meter.emit(events,{"event":"root_start","lane":lane,"root":root,
                                      "cut_count":len(plan["cuts"]),"order":plan["order"]})
                    search=Search(plan,lane,meter)
                    if search.run():
                        witness=search.found
                        meter.ops(200+30*len(graph["vertices"])**2)
                        if not verify_certificate(graph,witness["labels"],record["digest"])["valid"]:
                            raise ValueError("original checker rejected retained witness")
                        status="POSITIVE"
                        positives[lane]=root
                except LimitReached as e:
                    why=str(e)
                    status="INCOMPLETE"
                    if meter.root_start is None:
                        reason=why
                        break
                    if not why.startswith("root-"):
                        reason=why
                meter.end_root(events,status,search,why,witness if status=="POSITIVE" else None)
                all_roots[root]=status
                if status=="POSITIVE" or reason:
                    break
            status=("POSITIVE" if lane in positives else
                    "EXHAUSTED" if all(x=="EXHAUSTED" for x in all_roots.values()) else "INCOMPLETE")
            outcomes[lane]={"status":status,"roots":all_roots,"reason":reason}
            meter.end_lane(events,status)
    result={"case":case,"graph_digest":record["digest"],"lanes":outcomes,"counters":meter.job}
    write(directory/"OUTCOME.json",result)
    sizes={name:(directory/name).stat().st_size for name in FILES}
    files={name:{"bytes":size,"sha256":sha(directory/name)} for name,size in sizes.items()}
    visible=meter.sample()
    booked={**visible,"read":visible["read"]+sum(sizes.values())+MIB,"write":visible["write"]+MIB}
    booked["wall"]+=1
    booked["cpu"]+=1
    if any(booked[key]>limits["job"][key] for key in ("read","write","wall","cpu")):
        raise ValueError("scientific book has insufficient closure headroom")
    write(directory/"SEAL.json",{"case":case,"files":files,"native":visible,"booked":booked})
    return result


def pulse_deadline(path,poll,limit=40*MIB):
    if not path.is_file():
        return None
    if poll["booked_bytes"]+PULSE_BYTES>limit:
        raise LimitReached("bounded watchdog receipt read")
    poll["booked_bytes"]+=PULSE_BYTES
    return read(path,PULSE_BYTES)["wall_deadline"]


def wait_worker(child,path,wall,poll,start=None):
    end=(time.perf_counter() if start is None else start)+wall
    try:
        while child.poll() is None:
            deadline=end
            try:
                active=pulse_deadline(path,poll)
                if active is not None:
                    deadline=min(deadline,active)
            except (OSError,ValueError):
                pass
            if time.perf_counter()>=deadline:
                raise TimeoutError("root, lane, or job watchdog cutoff")
            time.sleep(.1)
        return child.returncode
    except (TimeoutError,LimitReached,KeyboardInterrupt):
        child.kill()
        child.wait()
        return -1


def checked_seal(directory,case,limits=LIMITS,preflight=None):
    seal=read(directory/"SEAL.json",65536)
    outcome=read(directory/"OUTCOME.json",65536)
    if seal["case"]!=case or outcome["case"]!=case or set(seal["files"])!=set(FILES):
        raise ValueError("sealed case identity")
    sizes={name:(directory/name).stat().st_size for name in FILES}
    if (sum(sizes.values())+(directory/"SEAL.json").stat().st_size>limits["job"]["raw"] or
            any(not (directory/name).resolve().is_relative_to(directory.resolve()) for name in FILES) or
            seal["native"]["memory_limit"]!=GIB or seal["native"]["active_process_limit"]!=1 or
            not 0<seal["native"]["peak_commit"]<=GIB or
            not seal["native"]["read"]+sum(sizes.values())<=seal["booked"]["read"] or
            any(not 0<=seal["booked"][x]<=limits["job"][x] for x in ("cpu","wall","read","write")) or
            any(type(outcome["counters"][x]) is not int or not 0<=outcome["counters"][x]<=limits["job"][x]
                for x in ("roots","tests","ops"))):
        raise ValueError("sealed scope bounds")
    if preflight is not None:
        preflight(seal,sum(sizes.values()))
    for name,size in sizes.items():
        if seal["files"][name]!={"bytes":size,"sha256":sha(directory/name)}:
            raise ValueError("sealed byte identity")
    return sha(directory/"SEAL.json")


def close_book(journal,directory,case,launch,wall=LIMITS["job"]["wall"]):
    child=None
    before=controller_sample()
    poll={"booked_bytes":0}
    try:
        started=time.perf_counter()
        child=launch()
        if wait_worker(child,directory/"PULSE.json",wall,poll,started):
            raise RuntimeError("worker stopped without a usable seal")
        def preflight(sealed,bytes_to_hash):
            current=controller_sample()
            remaining=bytes_to_hash+256*1024
            planned={key:current[key]-before[key]+(remaining if key=="read" else 0) for key in before}
            if any(planned[key]>CONTROLLER_HEADROOM or
                   sealed["booked"][key]+planned[key]>LIMITS["job"][key] for key in planned):
                raise ValueError("prospective aggregate native I/O before seal digest")
        status=checked_seal(directory,case,preflight=preflight)
        sealed=read(directory/"SEAL.json",65536)
        after=controller_sample()
        io={key:after[key]-before[key] for key in before}
        if any(io[key]>CONTROLLER_HEADROOM or sealed["booked"][key]+io[key]>LIMITS["job"][key]
               for key in ("read","write")):
            raise ValueError("aggregate native worker and controller I/O book")
    except (Exception,KeyboardInterrupt) as e:
        if child is not None and child.poll() is None:
            child.kill()
            child.wait()
        after=controller_sample()
        io={key:after[key]-before[key] for key in before}
        journal.write(pack({"event":"unsealed","case":case,"cause":str(e),"poll":poll,
                            "controller_io":io,"booked_upper_bound":LIMITS["job"]}))
        return False
    journal.write(pack({"event":"sealed","case":case,"seal":status,"poll":poll,"controller_io":io}))
    return True


def launch(*args):
    return subprocess.Popen([sys.executable,"-I","-S","-B",str(Path(__file__)),*args])


def campaign(freeze,release):
    gate(freeze,release)
    GROUP.mkdir()
    with (GROUP/"JOURNAL.jsonl").open("xb",buffering=0) as journal:
        for case in SHAPES:
            journal.write(pack({"event":"book","case":case,"freeze":freeze,"release":release}))
            if not close_book(journal,GROUP/case,case,lambda:launch("science",case,freeze,release)):
                raise SystemExit("Unsealed booking preserved; no next case released")


def stop_fixture(path):
    with tempfile.TemporaryDirectory(dir=ROOT/"runs") as temp:
        folder=Path(temp)
        marker=folder/"partial.json"
        with (folder/"book.jsonl").open("xb",buffering=0) as book:
            book.write(pack({"event":"book","case":"fixture"}))
            result=close_book(book,folder,"fixture",lambda:launch("fixed-pause",str(marker)),wall=8)
        rows=[json.loads(x) for x in (folder/"book.jsonl").read_bytes().splitlines()]
        trace=read(marker)
        actual_pulse=read(folder/"PULSE.json")
        if result or trace["prefix"]!="retained" or rows[-1]["booked_upper_bound"]!=LIMITS["job"]:
            raise ValueError("failed timeout/partial/conservative fixture")
        stop={"status":"PASS","retained_partial":trace,"root_deadline":actual_pulse,
              "journal":rows,"actual_timeout_and_drain":True}
        write(path,stop)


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
        target=Path(args[1])
        if target.name!="partial.json" or not target.resolve().is_relative_to(ROOT/"runs"):
            raise ValueError("unsafe fixed partial path")
        write(target,{"prefix":"retained","native":native.sample()})
        write(target.parent/"PULSE.json",{"wall_deadline":time.perf_counter()+1,"scope":"fixed root"})
        time.sleep(100)
    elif mode=="freeze-originals" and len(args)==1:
        write(ROSTER,roster())
        print(json.dumps(native.sample()))
    elif mode=="controls" and len(args)==2:
        checks=controls383.run(ROOT,HERE,run_case,checked_seal,gate,exact_boundary,pulse_deadline,
                               limits=LIMITS,native=native)
        write(Path(args[1]),{"status":"PASS","checks":checks,"native":native.sample(),"environment":environment()})
    elif mode=="freeze" and len(args)==1:
        checked=read(HERE/"CONTROL_RECEIPT.json")
        if checked["status"]!="PASS" or checked["environment"]!=environment() or read(HERE/"STOP_RECEIPT.json")["status"]!="PASS":
            raise ValueError("exact standalone qualification drift")
        write(HERE/"SOURCE_FREEZE.json",freeze_expected())
    elif mode=="science" and len(args)==4:
        case,freeze,release=args[1:]
        gate(freeze,release)
        latest=json.loads((GROUP/"JOURNAL.jsonl").read_bytes().splitlines()[-1])
        if latest!={"event":"book","case":case,"freeze":freeze,"release":release} or case not in SHAPES:
            raise ValueError("no matching serialized booking")
        record=read(ROSTER)[case]
        if record["graph"]!=original(*SHAPES[case]) or digest(record["graph"])!=record["digest"]:
            raise ValueError("frozen physical original changed")
        run_case(case,record,GROUP/case,native)
    else:
        raise SystemExit("unknown explicitly gated mode")


if __name__=="__main__":
    main(sys.argv[1:])
