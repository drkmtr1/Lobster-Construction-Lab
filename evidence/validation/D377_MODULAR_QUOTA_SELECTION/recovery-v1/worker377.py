"""Frozen exact stdlib worker. Each science invocation is one booked original."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SUPPORT = HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
ENTRY = HERE.with_name("D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS")
REDUCTION = HERE.with_name("D372_QUOTA_SUPPORTED_GEOMETRY")
if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
    raise SystemExit("This job requires frozen CPython with -I -S -B")
sys.path[:0] = [str(HERE), str(ROOT), str(SUPPORT), str(ENTRY), str(REDUCTION), str(HERE.with_name("D375_CROSS_BAND_CIRCULATION"))]

import encodings.cp437
import hashlib
import json
import shutil
import time
import traceback
import zipfile

from support366 import Native, LimitReached
from lcl.verify import verify_graph, verify_certificate
from roster377 import GRAPH_REVIEW as REVIEWED, encoded
from selection377 import geometry
from counts377 import count_frame
import controls377
import controller377

MIB, GIB = 1 << 20, 1 << 30
COUNTS = {"geometry":30000,"comparisons":600000,"ops":2000000000,"counted":24,
          "prefixes":25000000,"options":225000000,"raw":256*MIB}
LIMITS = {"cpu":1800,"wall":2400,"read":768*MIB,"write":768*MIB}
CLOSURE = {"read":2*MIB,"write":2*MIB,"cpu":0.75,"wall":0.75}
RUNS = ROOT/"runs"
GROUP = "d377-initial-v1"
CONTROL_RUN = "d377-controls-v1"
FROZEN = HERE/"SOURCE_FREEZE.json"
RELEASE = HERE/"RELEASE.json"
REVIEW_FILES = ("ADMISSION.md","MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md",
                "SOURCE_FREEZE.json","CONTROL_RECEIPT.json")
SOURCE_FILES = ("worker377.py","selection377.py","counts377.py","controller377.py","controls377.py",
                "roster377.py","FROZEN_ROSTER.json","ISSUED_INPUT.txt","ISSUED_PACKET.md","PROOFS.md")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def read(path):
    if path.stat().st_size > 4*MIB:
        raise ValueError("oversized control or compact receipt")
    return json.loads(path.read_bytes())


def save(path, payload):
    raw = encoded(payload)+b"\n"
    with path.open("xb") as stream:
        stream.write(raw)
    return len(raw)


def source_files():
    paths = [*(HERE/f for f in SOURCE_FILES),SUPPORT/"support366.py",
             ENTRY/"entry368.py",REDUCTION/"reduction372.py",
             HERE.with_name("D375_CROSS_BAND_CIRCULATION")/"circulation375.py",
             HERE.with_name("D375_CROSS_BAND_CIRCULATION")/"graded375.py",ROOT/"lcl"/"verify.py",ROOT/"lcl"/"model.py"]
    return {p.relative_to(ROOT).as_posix():sha(p) for p in paths}


def runtime_files():
    exe = Path(sys.executable).resolve()
    paths = {exe,exe.with_name(f"python{sys.version_info.major}{sys.version_info.minor}.dll")}
    for module in tuple(sys.modules.values()):
        for key in ("__file__","__cached__"):
            item = getattr(module,key,None)
            if item and Path(item).is_file():
                paths.add(Path(item).resolve())
    return {str(p):sha(p) for p in sorted(paths) if p.is_file()}


class Meter:
    def __init__(self, native, wall_start, caps=None):
        self.native = native
        self.wall_start = wall_start
        self.caps = COUNTS if caps is None else caps
        self.used = dict.fromkeys(COUNTS,0)
        self.due = 0

    def check(self):
        obs = self.native.sample()
        obs["wall"] -= self.wall_start
        if shutil.disk_usage(ROOT).free < 24*GIB:
            raise LimitReached("storage-headroom")
        for key, cap in LIMITS.items():
            reserve = max(2*CLOSURE[key], 2 if key in ("cpu","wall") else 0)
            # The controller must later read the whole emitted raw trace once.
            eventual = obs[key]+self.used["raw"]+2*MIB if key=="read" else obs[key]
            if eventual >= cap-reserve:
                raise LimitReached("native-"+key)
        self.due = 32768

    def charge(self, key, n=1):
        assert type(n) is int and n>=0 and key in self.used
        value = self.used[key]+n
        if value > self.caps[key]-(MIB if key=="raw" else 0):
            raise LimitReached("counter-"+key)
        self.due -= n if key!="raw" else n//128+1
        if self.due<=0 or key=="counted" or (key=="geometry" and value%128==1):
            self.check()
        self.used[key] = value


def freeze(control_path):
    receipt = read(control_path)
    expect = {"sources":source_files(),"runtime":runtime_files(),"python":sys.version}
    assert receipt["status"]=="PASS"
    assert all(receipt[k]==v for k,v in expect.items()), "fixed control environment drift"
    save(FROZEN,{**expect,"counts":COUNTS,"limits":LIMITS,"closure":CLOSURE,
                 "cases":REVIEWED,"control":sha(control_path)})


def gate(frozen_hash, release_hash):
    if sha(FROZEN)!=frozen_hash or sha(RELEASE)!=release_hash:
        raise ValueError("explicit release hashes failed")
    expected = {"status":"D1_EXECUTED_INDEPENDENTLY_REVIEWED","envelope":"I","root":GROUP,
                "cases":REVIEWED,"files":{f:sha(HERE/f) for f in REVIEW_FILES}}
    if read(RELEASE)!=expected:
        raise ValueError("release identity, scope or review drift")
    expect = {"sources":source_files(),"runtime":runtime_files(),"python":sys.version,
              "counts":COUNTS,"limits":LIMITS,"closure":CLOSURE,"cases":REVIEWED,
              "control":sha(HERE/"CONTROL_RECEIPT.json")}
    if read(FROZEN)!=expect:
        raise ValueError("frozen source, environment, or caps drift")


def check_witness(graph,digest,labels):
    result = verify_certificate(graph,labels,digest)
    assert result["valid"], result
    return result


def selected_frames(trace, keys, offsets, meter):
    selected = {}
    with trace.open("rb") as stream:
        for key, offset in zip(keys,offsets,strict=True):
            meter.check()
            stream.seek(offset)
            line = stream.readline(65537)
            if len(line)>65536 or not line.endswith(b"\n"):
                raise ValueError("oversized or malformed selected frame")
            meter.charge("ops",len(line)//32+1)
            row = json.loads(line)
            map_index,gaps = row["key"]
            if row["event"]!="frame" or key!=(map_index,tuple(gaps)):
                raise ValueError("selected frame offset or identity drift")
            selected[key] = row
    return selected


def bind_original(record):
    physical = record["physical"]
    if hashlib.sha256(encoded(physical)).hexdigest() != record["digest"]:
        raise ValueError("physical roster digest differs")
    graph = record["graph"]
    expected = {u:[f"l:{u}:{i}" for i in range(n)] for u,n in physical["quotas"].items()}
    edges = sorted(sorted(e) for e in [*physical["core_edges"],
                   *((u,x) for u,xs in expected.items() for x in xs)])
    if (expected != record["leaves"] or graph["spine"] != physical["spine"]
            or sorted(map(list,graph["edges"])) != edges
            or graph["vertices"] != sorted(set(expected).union(*expected.values()))
            or edges != list(map(list,physical["edges"]))):
        raise ValueError("actual graph, host or leaf inventory differs from independently frozen original")
    checked = verify_graph(graph)
    if not checked["valid"]:
        raise ValueError("original checker rejected the frozen graph")
    return checked["graph_digest"]


def run_one(record, directory, native, wall_start, freeze_sha, release_sha, caps=None):
    meter = Meter(native,wall_start,caps)
    meter.check()
    case = record["physical"]["case"]
    graph = record["graph"]
    verified_digest = bind_original(record)
    if caps is None:
        assert len(graph["vertices"])<=17 and sum(record["physical"]["quotas"].values())<=10
        canonical = encoded({"vertices":graph["vertices"],"edges":graph["edges"]})+b"\n"
        assert hashlib.sha256(canonical).hexdigest()==record["independent_graph_sha256"]==REVIEWED[case]
    directory.mkdir()
    save(directory/"START.json", {"case":case,"digest":record["digest"],"graph_digest":verified_digest,
         "freeze":freeze_sha,"release":release_sha,"native":native.sample(),"wall_start":wall_start})
    trace = directory/"TRACE.jsonl"
    trace_hash = hashlib.sha256()
    panel = None
    completed = []
    stopped_at = None
    statistics = None
    status, error = "PROVISIONAL",None

    def emit(stream, row):
        line = encoded(row)+b"\n"
        meter.charge("ops",len(line)//32+1)
        meter.charge("raw",len(line))
        at = stream.tell()
        stream.write(line)
        trace_hash.update(line)
        return at

    try:
        with trace.open("xb") as stream:
            stopped_at = "geometry-and-transfer"
            layouts,panel,statistics = geometry(record,meter,lambda row:emit(stream,row))
        keys = panel["keys"]
        stopped_at = "panel-freeze"
        meter.check()
        save(directory/"PANEL.json",panel)
        panel_sha = sha(directory/"PANEL.json")
        stopped_at = "panel-rehydration"
        selected = selected_frames(trace,keys,panel["offsets"],meter)
        with trace.open("ab") as stream:
            emit(stream,{"event":"panel-freeze","sha256":panel_sha,"panel":panel})
            for key in keys:
                stopped_at = ["coefficient",key]
                meter.charge("counted")
                emit(stream,{"event":"count-begin","key":key})

                def validate(labels):
                    meter.charge("ops",8*len(labels))
                    return check_witness(graph,verified_digest,labels)

                output = count_frame(record,layouts[key[0]],selected[key],meter,validate)
                emit(stream,{"event":"count-result","key":key,"result":output})
                completed.append({"key":key,"N_h":output["N_h"],"parity":output["parity"],
                                  "crossings":output["crossings"],"W":output["W"],"O":output["O"],"modular":output["modular"],"representatives":len(output["representatives"])})
        stopped_at = None
    except (LimitReached,KeyboardInterrupt) as exc:
        status,error = "INCOMPLETE",str(exc) or type(exc).__name__
    except Exception:
        status,error = "INVALIDATED",traceback.format_exc()
    observed = native.sample()
    summary = {"case":case,"physical_digest":record["digest"],"graph_digest":verified_digest,
               "status":status,"stopped_at":stopped_at,"error":error,"counters":meter.used,
               "panel":panel,"completed":completed,"statistics":statistics,"native":observed}
    save(directory/"SUMMARY.json",summary)
    summary_hash = sha(directory/"SUMMARY.json")
    files = {p.name:p.stat().st_size for p in directory.iterdir()}
    preseal = native.sample()
    preseal["wall"] -= wall_start
    excess = (any(preseal[k]+CLOSURE[k]>LIMITS[k] for k in LIMITS)
              or preseal["read"]+sum(files.values())+CLOSURE["read"]+MIB>LIMITS["read"]
              or sum(files.values())>COUNTS["raw"]-32768)
    save(directory/"SEAL.json",{"case":case,"freeze":freeze_sha,"release":release_sha,"files":files,
         "summary_sha256":summary_hash,"trace_sha256":trace_hash.hexdigest(),"preseal":preseal,
         "excess":excess})
    print(case,status,meter.used,flush=True)
    return int(excess or status=="INVALIDATED" or error=="KeyboardInterrupt")


def main():
    wall_start = time.perf_counter()
    native = Native()
    command,*args = sys.argv[1:]
    if command == "controls" and not args:
        directory = RUNS/CONTROL_RUN
        directory.mkdir()
        try:
            report = controls377.exercise(sys.modules[__name__],directory,native,wall_start)
            save(directory/"CONTROL_RECEIPT.json",{"status":"PASS","report":report,"sources":source_files(),
                 "runtime":runtime_files(),"python":sys.version,"native":native.sample()})
        except BaseException:
            save(directory/"FAILED.json",{"error":traceback.format_exc(),"native":native.sample()})
            raise
        return 0
    if command == "freeze" and not args:
        freeze(HERE/"CONTROL_RECEIPT.json")
        return 0
    if command == "run" and len(args)==3 and args[0] in REVIEWED:
        case, freeze_sha, release_sha = args
        gate(freeze_sha,release_sha)
        root = RUNS/GROUP
        with (root/"CONTROLLER.jsonl").open("rb") as stream:
            booking = json.loads(deque_last(stream))
        if booking != {"event":"booked","case":case,"freeze":freeze_sha,"release":release_sha}:
            raise ValueError("missing exact serial booking")
        [record] = [r for r in read(HERE/"FROZEN_ROSTER.json") if r["physical"]["case"]==case]
        return run_one(record,root/case,native,wall_start,freeze_sha,release_sha)
    raise SystemExit("unknown or unauthorized worker operation")


def deque_last(lines):
    line = None
    for line in lines:
        pass
    if line is None:
        raise ValueError("empty booking ledger")
    return line


if __name__=="__main__":
    sys.exit(main())
