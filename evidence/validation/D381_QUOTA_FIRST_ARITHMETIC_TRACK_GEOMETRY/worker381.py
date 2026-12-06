"""D381 isolated support and separately gated serial science."""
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
import hashlib
import json
import shutil
import struct
import subprocess
import tempfile

from support366 import Native, LimitReached
from core381 import (SHAPES, TOPOLOGY, allocate, compressed, flow, inventory, menus, original, originals, pack,
                     placement, recipes, screens, unrestricted, widths)
from controls381 import fixed_controls

MIB=1<<20
GIB=1<<30
CAPS={"geometry":15000,"pairings":1200000,"ops":1500000000,"comparators":12,
      "prefixes":1200000,"options":12000000,"raw":64*MIB}
NATIVE={"cpu":1200,"wall":1800,"read":512*MIB,"write":512*MIB}
PAIR=struct.Struct("<HBBB")
GROUP=ROOT/"runs"/"d381-initial-v2"
FREEZE=HERE/"SOURCE_FREEZE.json"
RELEASE=HERE/"RELEASE.json"
SOURCES=("worker381.py","core381.py","controls381.py","archive381.py","FROZEN_ROSTER.json",
         "ISSUED_INPUT.txt","PROOFS.md","TRACK_CONTROLS.md","REGISTRATION.md")
REQUIRED=("SOURCE_FREEZE.json","CONTROL_RECEIPT.json","TIMEOUT_RECEIPT.json","ARCHIVE_CONTROL.json",
          "ADMISSION.md","MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md")
FILES=("GEOMETRY.jsonl","PAIRINGS.bin","EVENTS.jsonl","OUTCOME.json")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read(path,limit=2*MIB):
    if not 0<path.stat().st_size<=limit:
        raise ValueError("compact file outside permitted size")
    return json.loads(path.read_bytes())


def save(path,value):
    with path.open("xb") as f:
        f.write(pack(value))


def environment():
    src=[*(HERE/name for name in SOURCES),SUPPORT/"support366.py",ROOT/"lcl"/"verify.py",ROOT/"lcl"/"__init__.py"]
    exe=Path(sys.executable).resolve()
    runtime={exe,exe.with_name(f"python{sys.version_info.major}{sys.version_info.minor}.dll")}
    for mod in tuple(sys.modules.values()):
        for attr in ("__file__","__cached__"):
            name=getattr(mod,attr,None)
            if name and Path(name).is_absolute() and Path(name).is_file():
                p=Path(name).resolve()
                if not p.is_relative_to(ROOT):
                    runtime.add(p)
    return {"sources":{p.relative_to(ROOT).as_posix():sha(p) for p in src},
            "runtime":{str(p):sha(p) for p in sorted(runtime)},"python":sys.version,"flags":["-I","-S","-B"]}


def expected_freeze():
    return {**environment(),"caps":CAPS,"native":NATIVE,"topology":TOPOLOGY,
            "frame_dfs":[100000,1000000],"controls":sha(HERE/"CONTROL_RECEIPT.json"),
            "timeout":sha(HERE/"TIMEOUT_RECEIPT.json"),"archive":sha(HERE/"ARCHIVE_CONTROL.json")}


def gate(freeze,release):
    if (not FREEZE.is_file() or not RELEASE.is_file() or
            sha(FREEZE)!=freeze or sha(RELEASE)!=release):
        raise SystemExit("No matching independently reviewed release")
    expected={"status":"D1_EXECUTED_INDEPENDENTLY_REVIEWED","group":GROUP.name,
              "envelope":"I","cases":list(TOPOLOGY),"files":{f:sha(HERE/f) for f in REQUIRED}}
    if read(RELEASE)!=expected or read(FREEZE)!=expected_freeze():
        raise SystemExit("Release, source, runtime, or review drift")
    if shutil.disk_usage(ROOT).free<24*GIB:
        raise SystemExit("storage floor")


class Meter:
    def __init__(self,native,caps=None):
        self.native=native
        self.caps=CAPS if caps is None else caps
        self.used=dict.fromkeys(CAPS,0)
        self.clock=0

    def observe(self):
        a=self.native.sample()
        a["wall"]-=START
        return a

    def check(self):
        a=self.observe()
        for key,headroom in (("cpu",2),("wall",2),("write",2*MIB),("read",4*MIB+2*self.used["raw"])):
            if a[key]>=NATIVE[key]-headroom:
                raise LimitReached("native-"+key)
        if shutil.disk_usage(ROOT).free<24*GIB:
            raise LimitReached("free-storage-floor")

    def charge(self,key,n=1):
        v=self.used[key]+n
        if v>self.caps[key]-(MIB if key=="raw" else 0):
            raise LimitReached("job-"+key)
        self.clock+=n if key!="raw" else n//128+1
        if self.clock>=8192:
            self.check()
            self.clock=0
        self.used[key]=v

    def ops(self,n=1):
        self.charge("ops",n)

    def emit(self,stream,row):
        self.write(stream,pack(row))

    def write(self,stream,data):
        self.charge("raw",len(data))
        if stream.write(data)!=len(data):
            raise OSError("short evidence write")

    def start(self,key,stream,data):
        """Preflight both limits before durably booking a proposed evaluation."""
        trial,raw=self.used[key]+1,self.used["raw"]+len(data)
        if trial>self.caps[key]:
            raise LimitReached("job-"+key)
        if raw>self.caps["raw"]-MIB:
            raise LimitReached("job-raw")
        self.clock+=2+len(data)//128
        if self.clock>=8192:
            self.check()
            self.clock=0
        before=stream.tell()
        try:
            if stream.write(data)!=len(data):
                raise OSError("short start receipt")
            self.used.update({key:trial,"raw":raw})
        except KeyboardInterrupt:
            advanced=stream.tell()-before
            if advanced==len(data):
                self.used.update({key:trial,"raw":raw})
            elif advanced:
                raise OSError("interrupted partial start receipt")
            raise


def freeze_geometry(o,geo,meter):
    by_h={}
    rank_rec=list(recipes(o))
    for j,group,rank in rank_rec:
        for kind,w in widths(len(rank),o["Q"],o["q"],rank):
            meter.start("geometry",geo,pack({"type":"probe","recipe":j,"group":group,"kind":kind,"w":w}))
            meter.ops(4*len(rank)+4*len(o["core"])+2*o["m"])
            h=placement(rank,w)
            key=tuple(h)
            lineage=[j,group,kind,w]
            if key in by_h:
                row=by_h[key]
                row["lineage"].append(lineage)
                meter.emit(geo,{"type":"duplicate","id":row["id"],"lineage":lineage})
            else:
                row={"type":"frame","id":len(by_h),"h":h,"lineage":[lineage],"inventory":inventory(o,h)}
                by_h[key]=row
                meter.emit(geo,row)
    return list(by_h.values()),rank_rec


def pair_frame(o,frame,declared,receipt,events,meter):
    h,inv=frame["h"],frame["inventory"]
    results={}
    obstruction=None
    for lane,key in enumerate(("C2","P")):
        attempts=0
        status="EXHAUSTED"
        for position,item in enumerate(declared[key]):
            meter.start("pairings",receipt,PAIR.pack(frame["id"],lane,position,0))
            classes,_=compressed(h,inv,item["tracks"],meter)
            quotas,cut=flow(classes,o["q"],meter)
            attempts+=1
            if quotas is None:
                status_code=1 if classes.get(0) else 2
                meter.write(receipt,PAIR.pack(frame["id"],lane,position,status_code))
                if status_code==2 and obstruction is None:
                    obstruction={"lane":key,"ordinal":position,"host_mask":cut,"classes":classes,
                                 "demand":sum(n for mask,n in classes.items() if mask&~cut==0),
                                 "capacity":sum(q for u,q in enumerate(o["q"]) if cut&(1<<u))}
                continue
            detailed,cells=compressed(h,inv,item["tracks"],meter,True)
            if classes!=detailed:
                raise ValueError("compressed detail mode drift")
            labels=allocate(o,h,inv,item["pi"],quotas,meter)
            meter.emit(events,{"type":"positive","id":frame["id"],"lane":key,"ordinal":position,
                               "pairing":item["pi"],"tracks":item["tracks"],"cells":cells,
                               "classes":classes,"quota_flow":quotas,"labels":labels})
            meter.write(receipt,PAIR.pack(frame["id"],lane,position,3))
            status="POSITIVE"
            break
        results[key]={"status":status,"attempted":attempts,"unvisited":len(declared[key])-attempts}
    screen=screens(o,h,inv,meter) if all(v["status"]=="EXHAUSTED" for v in results.values()) else None
    return {"type":"visited","id":frame["id"],"results":results,"screens":screen,"obstruction":obstruction}


def panel(visited,frames):
    seen=[]
    for j in range(6):
        feasible=None
        fallback=None
        for row in visited:
            frame=frames[row["id"]]
            if j not in {tag[0] for tag in frame["lineage"]} or not row["screens"]:
                continue
            if fallback is None:
                fallback=row["id"]
            if all(row["screens"].values()):
                feasible=row["id"]
                break
        chosen=feasible if feasible is not None else fallback
        if chosen is not None and chosen not in [i[0] for i in seen]:
            seen.append([chosen,j,"both-negative-with-screens" if feasible is not None else "both-negative-fallback"])
    for j in range(6):
        for row in visited:
            if j in {tag[0] for tag in frames[row["id"]]["lineage"]}:
                if row["id"] not in [i[0] for i in seen]:
                    seen.append([row["id"],j,"first-evaluated"])
                break
    return seen[:12]


def runs(pi):
    result=[]
    j=0
    while j<len(pi):
        stop=j+1
        step=pi[stop]-pi[j] if stop<len(pi) else 0
        if abs(step)==1:
            while stop<len(pi) and pi[stop]-pi[stop-1]==step:
                stop+=1
        result.append([j,1,pi[j],step if abs(step)==1 else 1,stop-j])
        j=stop
    return result


def run_case(case,o,directory,native,caps=None):
    directory.mkdir()
    meter=Meter(native,caps)
    visited=[]
    groups={"nested":{},"nonnested":{}}
    geometries=None
    admissible=None
    selected=None
    finalized_comparators=0
    menu_sha=None
    status,reason="COMPLETE",None
    try:
        with ((directory/"GEOMETRY.jsonl").open("xb",buffering=0) as geo,
              (directory/"PAIRINGS.bin").open("xb",buffering=0) as pair,
              (directory/"EVENTS.jsonl").open("xb",buffering=0) as events):
            declared=menus(o["Q"],meter)
            meter.emit(events,{"type":"pairing-menu","menus":declared})
            frames,rank_rec=freeze_geometry(o,geo,meter)
            menu_sha=sha(directory/"GEOMETRY.jsonl")
            geometries=len(frames)
            admissible=sum("reject" not in f["inventory"] for f in frames)
            meter.emit(events,{"type":"geometry-frozen","sha256":menu_sha,"unique":geometries,
                               "admissible":admissible,"ranks":rank_rec})
            for frame in frames:
                if "reject" in frame["inventory"]:
                    continue
                affiliates={tag[1] for tag in frame["lineage"]}
                waiting={g for g in affiliates if len(groups[g])<2}
                if not waiting:
                    continue
                result=pair_frame(o,frame,declared,pair,events,meter)
                result["active_groups"]=sorted(waiting)
                for group in waiting:
                    for lane,v in result["results"].items():
                        if v["status"]=="POSITIVE":
                            groups[group].setdefault(lane,frame["id"])
                meter.emit(events,result)
                visited.append(result)
            chosen=panel(visited,frames)
            selected=len(chosen)
            meter.emit(events,{"type":"panel-frozen","panel":chosen})
            membership={key:{tuple(rec["pi"]) for rec in vals} for key,vals in declared.items()}
            for frame_id,_,_ in chosen:
                meter.start("comparators",events,pack({"type":"comparator-start","id":frame_id}))
                frame=frames[frame_id]
                result=unrestricted(o,frame["h"],frame["inventory"],meter)
                if result["status"]=="POSITIVE":
                    pi=tuple(result["pairing"])
                    result["tracks"]=runs(pi)
                    result["in_menus"]=[key for key,values in membership.items() if pi in values]
                    history=next(v for v in visited if v["id"]==frame_id)
                    if any(history["results"][lane]["status"]=="EXHAUSTED" for lane in result["in_menus"]):
                        raise ValueError("unrestricted word contradicts an exhausted track disposition")
                if result["status"]=="INCOMPLETE":
                    status="INCOMPLETE"
                meter.emit(events,{"type":"comparator","id":frame_id,"result":result})
                finalized_comparators+=1
    except (LimitReached,KeyboardInterrupt) as e:
        status,reason="INCOMPLETE",str(e) or "interrupt"
    for name in FILES[:3]:
        if not (directory/name).exists():
            (directory/name).touch(exist_ok=False)
    result={"case":case,"digest":o["digest"],"status":status,"reason":reason,"groups":groups,
            "geometry_sha256":menu_sha,"unique":geometries,"admissible":admissible,
            "visited":len(visited),"selected":selected,"comparator_done":finalized_comparators,
            "counters":meter.used}
    save(directory/"OUTCOME.json",result)
    file_info={name:{"bytes":(directory/name).stat().st_size,"sha256":sha(directory/name)} for name in FILES}
    observed=meter.observe()
    raw=sum(z["bytes"] for z in file_info.values())+8192
    book={"read":observed["read"]+raw+2*MIB,"write":observed["write"]+2*MIB,
          "wall":observed["wall"]+.75,"cpu":observed["cpu"]+.75}
    if raw>CAPS["raw"] or any(book[key]>NATIVE[key] for key in NATIVE) or observed["peak_commit"]>GIB:
        raise ValueError("unsealed closure safety overrun")
    seal={"case":case,"files":file_info,"retained_booked":raw,"native":observed,"booked":book}
    save(directory/"SEAL.json",seal)
    return result


def wait_worker(child,seconds):
    try:
        return child.wait(timeout=seconds)
    except (subprocess.TimeoutExpired,KeyboardInterrupt):
        child.kill()
        child.wait()
        return -1


def checked_seal(directory,case):
    sizes={}
    for name in (*FILES,"SEAL.json"):
        p=directory/name
        if not p.is_file() or not p.resolve().is_relative_to(directory.resolve()):
            raise ValueError("missing or unsafe sealed path")
        sizes[name]=p.stat().st_size
        limit=65536 if name.endswith(".json") else CAPS["raw"]
        if sizes[name]>limit or (name.endswith(".json") and sizes[name]==0):
            raise ValueError("oversized or empty compact seal file")
    seal=read(directory/"SEAL.json",65536)
    result=read(directory/"OUTCOME.json",65536)
    if (seal["case"]!=case or result["case"]!=case or result["status"] not in ("COMPLETE","INCOMPLETE") or
            set(seal["files"])!=set(FILES) or
            not sum(sizes.values())<=seal["retained_booked"]<=CAPS["raw"] or
            seal["booked"]["read"]<seal["native"]["read"]+sum(sizes.values()) or
            seal["native"]["active_process_limit"]!=1 or seal["native"]["memory_limit"]!=GIB or
            not 0<seal["native"]["peak_commit"]<=GIB or
            set(result["counters"])!=set(CAPS) or set(seal["booked"])!=set(NATIVE) or
            any(type(result["counters"][k]) is not int or not 0<=result["counters"][k]<=v for k,v in CAPS.items()) or
            any(type(seal["booked"][k]) not in (int,float) or not 0<=seal["booked"][k]<=v for k,v in NATIVE.items())):
        raise ValueError("prospective read or sealed counters unsafe")
    for name in FILES:
        if seal["files"][name]!={"bytes":sizes[name],"sha256":sha(directory/name)}:
            raise ValueError("seal digest or length mismatch")
    return result,sha(directory/"SEAL.json")


def close_booked(journal,directory,case,launch):
    child=None
    try:
        child=launch()
        if wait_worker(child,NATIVE["wall"]):
            raise RuntimeError("worker did not return a usable seal")
        result,seal=checked_seal(directory,case)
    except (Exception,KeyboardInterrupt) as e:
        if child is not None and child.poll() is None:
            child.kill()
            child.wait()
        journal.write(pack({"event":"unsealed","case":case,"cause":str(e),"conservative":{**CAPS,**NATIVE}}))
        journal.flush()
        return False
    journal.write(pack({"event":"sealed","case":case,"status":result["status"],"seal":seal}))
    journal.flush()
    return True


def bind_original(case,record):
    actual=original(*SHAPES[case])
    if (record.get("topology")!=TOPOLOGY[case] or pack(record)!=pack(actual) or
            len(actual["graph"]["vertices"])>19 or len(actual["names"])>10 or actual["Q"]>9):
        raise ValueError("released original or physical envelope differs")
    return record


def controller(freeze,release):
    gate(freeze,release)
    GROUP.mkdir()
    with (GROUP/"JOURNAL.jsonl").open("xb",buffering=0) as journal:
        for case in TOPOLOGY:
            journal.write(pack({"event":"book","case":case,"freeze":freeze,"release":release}))
            def launch():
                return subprocess.Popen([sys.executable,"-I","-S","-B",str(Path(__file__)),
                                         "science",case,freeze,release])
            if not close_booked(journal,GROUP/case,case,launch):
                raise SystemExit("Unsealed booking preserved; no next case released")


def main(args):
    mode=args[0] if args else ""
    if mode=="campaign" and len(args)==3:
        controller(*args[1:])
        return
    if mode=="fixed-timeout" and len(args)==2:
        with tempfile.TemporaryDirectory(dir=ROOT/"runs") as temp:
            marker=Path(temp)/"d381-interrupt.json"
            child=subprocess.Popen([sys.executable,"-I","-S","-B",str(Path(__file__)),"fixed-pause",str(marker)])
            try:
                until=time.perf_counter()+10
                while not marker.exists() and child.poll() is None and time.perf_counter()<until:
                    time.sleep(.03)
                if not marker.exists() or wait_worker(child,.2)!=-1 or read(marker)!={"prefix":"retained"}:
                    raise ValueError("actual fixed timeout/retention did not pass")
                save(Path(args[1]),{"status":"PASS","actual_timeout_and_kill":True,"prefix_bytes":marker.stat().st_size})
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait()
        return
    native=Native()
    if mode=="fixed-pause" and len(args)==2:
        path=Path(args[1])
        if path.name!="d381-interrupt.json" or not path.resolve().is_relative_to(ROOT/"runs"):
            raise ValueError("unsafe fixture path")
        save(path,{"prefix":"retained"})
        time.sleep(120)
    elif mode=="freeze-originals" and len(args)==1:
        save(HERE/"FROZEN_ROSTER.json",originals())
        print(json.dumps(native.sample()))
    elif mode=="controls" and len(args)==2:
        checks=fixed_controls(Meter,native,run_case,gate,checked_seal,close_booked,bind_original,ROOT)
        save(Path(args[1]),{"status":"PASS","checks":checks,"sample":native.sample(),**environment()})
    elif mode=="freeze" and len(args)==1:
        checks=read(HERE/"CONTROL_RECEIPT.json")
        if checks["status"]!="PASS" or any(checks[k]!=v for k,v in environment().items()):
            raise ValueError("standalone control environment mismatch")
        if any(read(HERE/f)["status"]!="PASS" for f in ("TIMEOUT_RECEIPT.json","ARCHIVE_CONTROL.json")):
            raise ValueError("timeout/archiver controls missing")
        save(FREEZE,expected_freeze())
    elif mode=="science" and len(args)==4:
        case,freeze,release=args[1:]
        gate(freeze,release)
        journal=GROUP/"JOURNAL.jsonl"
        if not 0<journal.stat().st_size<=65536:
            raise ValueError("invalid process booking receipt")
        last=json.loads(journal.read_bytes().splitlines()[-1])
        if last!={"event":"book","case":case,"freeze":freeze,"release":release}:
            raise SystemExit("no matching serialized original booking")
        record=bind_original(case,read(HERE/"FROZEN_ROSTER.json")[case])
        run_case(case,record,GROUP/case,native)
    else:
        raise SystemExit("Unknown explicit fixed, freeze, or gated science mode")


if __name__=="__main__":
    main(sys.argv[1:])
