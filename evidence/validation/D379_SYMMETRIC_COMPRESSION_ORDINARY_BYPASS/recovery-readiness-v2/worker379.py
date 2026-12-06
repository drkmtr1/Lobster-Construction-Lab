"""Isolated D379 support, release gate, one-original worker and serial controller."""
from pathlib import Path
import sys
import time

START = time.perf_counter()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SUPPORT = HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
SWEEP = HERE.with_name("D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS")
if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
    raise SystemExit("Requires python -I -S -B")
sys.path[:0] = [str(HERE),str(ROOT),str(SUPPORT),str(SWEEP)]

import encodings.cp437  # zipfile's default filename codec on the fixed archive path
import hashlib
import json
import shutil
import subprocess
import tempfile
from support366 import Native, LimitReached
from geometry379 import (TOPOLOGY, count_frame, geometry, guard378, inventory, migrations,
                         pack, placement_key, registry, stretch)
from controls379 import fixed_controls

MIB = 1<<20
GIB = 1<<30
CAPS = {"frames":300,"prefixes":5_000_000,"options":40_000_000,"raw":16*MIB}
NATIVE = {"cpu":300,"wall":450,"read":128*MIB,"write":128*MIB}
GROUP = ROOT/"runs"/"d379-initial-v2"
FREEZE = HERE/"SOURCE_FREEZE.json"
RELEASE = HERE/"RELEASE.json"
REQUIRED = ("SOURCE_FREEZE.json","CONTROL_RECEIPT.json","TIMEOUT_RECEIPT.json",
            "MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md","ADMISSION.md")
SOURCES = ("geometry379.py","worker379.py","controls379.py","FROZEN_ROSTER.json",
           "REGISTRATION.md","ISSUED_INPUT.txt","PROOFS.md")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path,data):
    with path.open("xb") as stream:
        stream.write(pack(data))


def source_environment():
    src = [*(HERE/f for f in SOURCES),SUPPORT/"support366.py",SWEEP/"entry368.py",
           ROOT/"lcl"/"verify.py",ROOT/"lcl"/"__init__.py"]
    executable = Path(sys.executable).resolve()
    runtime = {executable,executable.with_name(f"python{sys.version_info.major}{sys.version_info.minor}.dll")}
    for module in tuple(sys.modules.values()):
        for attr in ("__file__","__cached__"):
            item = getattr(module,attr,None)
            if item and Path(item).is_file() and Path(item).is_absolute():
                p = Path(item).resolve()
                if not p.is_relative_to(ROOT):
                    runtime.add(p)
    return {"sources":{p.relative_to(ROOT).as_posix():sha(p) for p in src},
            "runtime":{str(p):sha(p) for p in sorted(runtime)}, "python":sys.version,
            "flags":["-I","-S","-B"]}


def expected_release():
    return {"status":"D1_EXECUTED_INDEPENDENTLY_REVIEWED","envelope":"I","group":GROUP.name,
            "cases":list(TOPOLOGY),"files":{f:sha(HERE/f) for f in REQUIRED}}


def gate(frozen,release):
    if not FREEZE.is_file() or not RELEASE.is_file() or (sha(FREEZE),sha(RELEASE))!=(frozen,release):
        raise SystemExit("No exact reviewed release")
    expect = {**source_environment(),"caps":CAPS,"native":NATIVE,
              "controls":sha(HERE/"CONTROL_RECEIPT.json"),"timeout":sha(HERE/"TIMEOUT_RECEIPT.json"),"cases":TOPOLOGY}
    if read(FREEZE)!=expect or read(RELEASE)!=expected_release():
        raise SystemExit("Source, runtime, authority, or review identity drift")
    if shutil.disk_usage(ROOT).free<24*GIB:
        raise SystemExit("Working storage below 24 GiB")


class Meter:
    def __init__(self,native,caps=None):
        self.native = native
        self.caps = CAPS if caps is None else caps
        self.used = dict.fromkeys(CAPS,0)
        self.next = 0

    def observation(self):
        obs = self.native.sample()
        obs["wall"] -= START
        return obs

    def check(self):
        obs = self.observation()
        for key, safety in (("cpu",2),("wall",2),("read",20*MIB),("write",2*MIB)):
            if obs[key] >= NATIVE[key]-safety:
                raise LimitReached("native-"+key)
        if shutil.disk_usage(ROOT).free<24*GIB:
            raise LimitReached("storage-headroom")

    def charge(self,key,amount=1):
        after = self.used[key]+amount
        if after>self.caps[key]-(MIB if key=="raw" else 0):
            raise LimitReached("job-"+key)
        if key in ("prefixes","options"):
            self.next += amount
        if self.next>=2048 or key=="frames":
            self.check()
            self.next = 0
        self.used[key] = after


def emit(f,data,meter):
    raw = pack(data)
    meter.charge("raw",len(raw))
    f.write(raw)
    f.flush()


def menu(record,meter,trace,special=False):
    base,target,U,L = (record[name] for name in ("base","target","receiver","L"))
    frames, sources = {}, []
    choices = list(geometry(base))
    if special:
        labels = dict(zip(("p0","p1","p2","p3","p4","b1","b2","b3"),(5,3,12,1,14,7,2,13),strict=True))
        v0 = base["leaves"]["p4"][0]
        choices.append(({**labels,v0:0},v0,["D378-special"]))
    by_source = {}
    for h,v0,descriptor in choices:
        identity = placement_key(h)
        if identity in by_source:
            by_source[identity]["lineage"].append(descriptor)
            continue
        inv = inventory(base,h,v0)
        meter.charge("frames")
        source = {"id":len(sources),"h":h,"v0":v0,"inventory":inv,"lineage":[descriptor]}
        sources.append(source)
        by_source[identity] = source
    for source in sources:
        emit(trace,{"type":"base",**source},meter)
        if "reject" in source["inventory"]:
            continue
        h,v0 = source["h"],source["v0"]
        for p in range(1,base["m"]+1):
            guard = guard378(base,h,v0,p,U,source["inventory"])
            add_frame(target,stretch(h,p,L),v0,{"lane":"stretch","source":source["id"],"cut":p,"guard":guard},
                      frames,meter)
    for h,v0,descriptor in geometry(target):
        add_frame(target,h,v0,{"lane":"direct","descriptor":descriptor},frames,meter)
    for frame in frames.values():
        emit(trace,{"type":"frame",**frame},meter)
    return list(frames.values()),sources


def add_frame(original,h,v0,lineage,frames,meter):
    key = placement_key(h)
    if key not in frames:
        meter.charge("frames")
        frames[key] = {"id":len(frames),"h":h,"v0":v0,"inventory":inventory(original,h,v0),"lineage":[]}
    frames[key]["lineage"].append(lineage)


def run_case(case,record,output,native,caps=None,carried=None):
    output.mkdir()
    meter = Meter(native,caps)
    status, reason = "COMPLETE", None
    seen_targets,seen_sources = 0,0
    counts,source_counts = {},{}
    carried = {} if carried is None else carried
    new_sources = {}
    sealed_menu = None
    try:
        with (output/"trace.jsonl").open("xb") as trace:
            frames,sources = menu(record,meter,trace,special=case.startswith("B-"))
            sealed_menu = sha(output/"trace.jsonl")
            emit(trace,{"type":"menu-frozen","geometry_sha256":sealed_menu,
                        "frames":len(frames),"bases":len(sources)},meter)
            for frame in frames:
                if "reject" in frame["inventory"]:
                    continue
                inv,h,v0 = (frame[k] for k in ("inventory","h","v0"))
                result = count_frame(record["target"],h,v0,inv,meter)
                witness = result["witness"]
                counts[frame["id"]] = result
                seen_targets += 1
                if result["status"]=="INCOMPLETE":
                    status = "INCOMPLETE"
                movements = []
                if witness is not None:
                    for lineage in frame["lineage"]:
                        if lineage["lane"]=="stretch":
                            source = sources[lineage["source"]]
                            p = lineage["cut"]
                            movements.append({"source":source["id"],"cut":p,**migrations(
                                source["h"],p,record["L"],record["receiver"],source["inventory"],witness)})
                emit(trace,{"type":"target-count","frame":frame["id"],"result":result,"migrations":movements},meter)
                if result.get("job_stop"):
                    raise LimitReached(result["reason"])
                for j in sorted({event["source"] for event in movements} - source_counts.keys()):
                    source = sources[j]
                    key = hashlib.sha256(pack([record["base"]["digest"],source["h"]])).hexdigest()
                    if key in carried:
                        old = carried[key]["result"]
                        receipt = {"reused_from":carried[key]["case"],"receipt_key":key}
                    else:
                        meter.charge("frames")
                        old = count_frame(record["base"],source["h"],source["v0"],source["inventory"],meter)
                        new_sources[key] = {"case":case,"result":old}
                        seen_sources += 1
                        receipt = {"reused_from":None,"receipt_key":key}
                    source_counts[j] = old
                    if old["status"]=="INCOMPLETE":
                        status = "INCOMPLETE"
                    emit(trace,{"type":"source-count","source":j,"first_positive_frame":frame["id"],
                                "result":old,**receipt},meter)
                    if old.get("job_stop") and receipt["reused_from"] is None:
                        raise LimitReached(old["reason"])
    except (LimitReached,KeyboardInterrupt) as error:
        status,reason = "INCOMPLETE",str(error) or "interrupt"
    trace = output/"trace.jsonl"
    report = {"case":case,"status":status,"reason":reason,"menu":sealed_menu,"target_counts":seen_targets,
              "source_counts":seen_sources,"counters":meter.used,"trace_sha256":sha(trace),
              "m":record["target"]["m"],"digest":record["target"]["digest"]}
    meter.used["raw"] += len(pack(new_sources))
    save(output/"SOURCE_COUNTS.json",new_sources)
    report["counters"] = meter.used
    final_bytes = pack(report)
    native_now = meter.observation()
    retained = meter.used["raw"]+len(final_bytes)+4096
    booked = {"read":native_now["read"]+retained+2*MIB,
              "write":native_now["write"]+2*MIB,
              "cpu":native_now["cpu"]+0.75,"wall":native_now["wall"]+0.75}
    if (retained>CAPS["raw"] or any(booked[k]>NATIVE[k] for k in NATIVE) or
            native_now["peak_commit"]>GIB or native_now["active_process_limit"]!=1):
        raise RuntimeError("terminal safety reserve was exceeded")
    save(output/"OUTCOME.json", report)
    save(output/"SEAL.json",{"outcome":sha(output/"OUTCOME.json"),"trace":report["trace_sha256"],
                              "sources":sha(output/"SOURCE_COUNTS.json"),"native":native_now,
                              "booked":booked,"retained_booked":retained})
    return report


def wait_worker(child, seconds):
    try:
        return child.wait(timeout=seconds)
    except (subprocess.TimeoutExpired,KeyboardInterrupt):
        child.kill()
        child.wait()
        return -1


def controller(frozen,release):
    gate(frozen,release)
    GROUP.mkdir()
    with (GROUP/"JOURNAL.jsonl").open("xb") as journal:
        for case in TOPOLOGY:
            journal.write(pack({"event":"book","case":case,"freeze":frozen,"release":release}))
            journal.flush()
            child = subprocess.Popen([sys.executable,"-I","-S","-B",str(Path(__file__)),
                                      "science",case,frozen,release])
            code = wait_worker(child,NATIVE["wall"])
            directory = GROUP/case
            if code or not (directory/"SEAL.json").is_file():
                journal.write(pack({"event":"unsealed","case":case,"exit":code,"conservative":{**CAPS,**NATIVE}}))
                journal.flush()
                raise SystemExit("Unsealed release preserved; no further cases released")
            seal = read(directory/"SEAL.json")
            summary = read(directory/"OUTCOME.json")
            if (seal["outcome"]!=sha(directory/"OUTCOME.json") or
                    seal["trace"]!=sha(directory/"trace.jsonl") or
                    seal["sources"]!=sha(directory/"SOURCE_COUNTS.json") or summary["case"]!=case):
                raise ValueError("sealed custody mismatch")
            journal.write(pack({"event":"sealed","case":case,"seal":sha(directory/"SEAL.json"),
                                "status":summary["status"]}))
            journal.flush()


def main(args):
    mode = args[0] if args else ""
    if mode=="campaign" and len(args)==3:
        controller(*args[1:])
        return
    if mode=="fixed-controller-timeout" and len(args)==2:
        with tempfile.TemporaryDirectory(dir=ROOT/"runs") as temp:
            sentinel = Path(temp)/"interrupt-fixture.json"
            child = subprocess.Popen([sys.executable,"-I","-S","-B",str(Path(__file__)),
                                      "fixed-interrupt",str(sentinel)])
            deadline = time.perf_counter()+10
            interrupted = False
            try:
                while not sentinel.is_file() and child.poll() is None and time.perf_counter()<deadline:
                    time.sleep(.03)
                if not sentinel.is_file():
                    raise RuntimeError("fixed worker did not retain its prefix")
                expected = {"fixture":"fixed-native-timeout","prefix":"retained-before-interruption"}
                interrupted = wait_worker(child,.2)==-1
                if not interrupted or read(sentinel)!=expected:
                    raise RuntimeError("fixed timeout failed custody check")
                save(Path(args[1]),{"status":"PASS","actual_timeout_and_kill":interrupted,
                                   "actual_prefix":expected,"bytes":sentinel.stat().st_size})
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait()
        return
    native = Native()
    if mode=="freeze-originals" and len(args)==1:
        save(HERE/"FROZEN_ROSTER.json",registry())
        print(json.dumps(native.sample(),sort_keys=True))
    elif mode=="fixed-controls" and len(args)==2:
        result = fixed_controls(Meter,native,run_case,gate,ROOT)
        save(Path(args[1]),{"status":"PASS","checks":result,"sample":native.sample(),
                            **source_environment()})
    elif mode=="fixed-interrupt" and len(args)==2:
        path = Path(args[1])
        if not path.resolve().is_relative_to(ROOT/"runs") or path.name!="interrupt-fixture.json":
            raise SystemExit("Invalid fixed interrupt scratch path")
        save(path,{"fixture":"fixed-native-timeout","prefix":"retained-before-interruption"})
        time.sleep(120)
    elif mode=="freeze" and len(args)==1:
        controls = read(HERE/"CONTROL_RECEIPT.json")
        expect = source_environment()
        if controls["status"]!="PASS" or any(controls[k]!=v for k,v in expect.items()):
            raise ValueError("control environment changed")
        if read(HERE/"TIMEOUT_RECEIPT.json").get("status")!="PASS":
            raise ValueError("fixed controller timeout not qualified")
        save(FREEZE,{**expect,"caps":CAPS,"native":NATIVE,"controls":sha(HERE/"CONTROL_RECEIPT.json"),
                     "timeout":sha(HERE/"TIMEOUT_RECEIPT.json"),"cases":TOPOLOGY})
    elif mode=="science" and len(args)==4:
        case,frozen,release = args[1:]
        gate(frozen,release)
        existing = [read_line for read_line in (GROUP/"JOURNAL.jsonl").read_bytes().splitlines() if read_line]
        last = json.loads(existing[-1])
        if last!={"event":"book","case":case,"freeze":frozen,"release":release}:
            raise SystemExit("No matching exclusive controller booking")
        record = read(HERE/"FROZEN_ROSTER.json")[case]
        if record["target"]["topology_sha256"]!=TOPOLOGY[case]:
            raise ValueError("original identity mismatch")
        carried = {}
        if case.endswith("-L5"):
            old = GROUP/(case[:1]+"-L2")
            seal = read(old/"SEAL.json")
            if sha(old/"SOURCE_COUNTS.json")!=seal["sources"]:
                raise ValueError("earlier sealed source receipts drifted")
            carried = read(old/"SOURCE_COUNTS.json")
        run_case(case,record,GROUP/case,native,carried=carried)
    else:
        raise SystemExit("Expected known isolated preparation or explicitly gated execution entry")


if __name__=="__main__":
    main(sys.argv[1:])
