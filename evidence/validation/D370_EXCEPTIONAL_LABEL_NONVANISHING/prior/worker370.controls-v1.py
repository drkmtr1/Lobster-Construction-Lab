"""D370 executed-gate worker, retained streams and bounded native accounting."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE_SUPPORT = HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
BASE_SCAFFOLDS = HERE.with_name("D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS")
if sys.flags.optimize or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
    raise SystemExit("Use the frozen CPython with -I -S -B and no optimization")
sys.path[:0] = [str(HERE), str(ROOT), str(BASE_SUPPORT), str(BASE_SCAFFOLDS)]
import encodings.cp437
import hashlib
import json
import shutil
import traceback

from support366 import Native, LimitReached
from lcl.verify import verify_graph, verify_certificate
from roster370 import CONFIG
import geometry370
import spectral370
import controls370

GIB = 1 << 30
MIB = 1 << 20
RUNROOT = ROOT/"runs"/"d370-initial-v1"
SUPPORT = ROOT/"runs"/"d370-controls-v1"
ROSTER = HERE/"FROZEN_ROSTER.json"
FREEZE = HERE/"SOURCE_FREEZE.json"
RELEASE = HERE/"RELEASE.json"
COUNTS = {"geometry":720,"spectral":36,"screen":2_000_000,"prefixes":4_000_000,
          "options":32_000_000,"raw":64*MIB}
LIMITS = {"read":GIB,"write":GIB,"cpu":1200,"wall":1800}
FRAME_CAPS = {"prefixes":110_000,"options":880_000}
PINNED = ("worker370.py","geometry370.py","spectral370.py","roster370.py","controls370.py",
          "FROZEN_ROSTER.json","ISSUED_PACKET.md","ISSUED_INPUT.txt","SERIAL_LAUNCH.ps1","PROOFS.md")
REVIEWED = ("ADMISSION.md","MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md",
            "SOURCE_FREEZE.json","CONTROL_RECEIPT.json")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def read(path):
    assert path.stat().st_size <= 4*MIB, path
    return json.loads(path.read_bytes())


def save(path, payload):
    with path.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(payload,stream,sort_keys=True,indent=2)
        stream.write("\n")


def sources():
    files = [HERE/p for p in PINNED]
    files.extend((BASE_SUPPORT/"support366.py",BASE_SCAFFOLDS/"entry368.py",
                  ROOT/"lcl"/"verify.py",ROOT/"lcl"/"model.py"))
    return {p.relative_to(ROOT).as_posix():sha(p) for p in files}


def imports():
    exe = Path(sys.executable).resolve()
    paths = {exe,exe.with_name(f"python{sys.version_info.major}{sys.version_info.minor}.dll")}
    for module in tuple(sys.modules.values()):
        for key in ("__file__","__cached__"):
            item = getattr(module,key,None)
            if item and Path(item).is_file():
                paths.add(Path(item).resolve())
    return {str(p):sha(p) for p in sorted(paths) if p.is_file()}


class Meter:
    def __init__(self,native,counts=None):
        self.native = native
        self.start = native.sample()
        self.caps = COUNTS if counts is None else counts
        self.used = dict.fromkeys(self.caps,0)
        self.until_check = 0

    def check(self):
        sample = self.native.sample()
        if shutil.disk_usage(ROOT).free < 32*GIB:
            raise LimitReached("storage floor")
        for key, reserve in (("read",4*MIB),("write",4*MIB),("cpu",2),("wall",2)):
            value = sample[key] if key!="wall" else sample[key]-self.start["wall"]
            if value >= LIMITS[key]-reserve:
                raise LimitReached("original:"+key)
        self.until_check = 1024

    def charge(self,key,n=1):
        assert type(n) is int and n>=0 and key in self.used, (key,n)
        value = self.used[key]+n
        if value > self.caps[key]-(2*MIB if key=="raw" else 0):
            raise LimitReached("original:"+key)
        self.until_check -= min(n,1024) if key!="raw" else min(n//256+1,1024)
        if self.until_check<=0 or key in ("geometry","spectral"):
            self.check()
        self.used[key]=value


def checker(record,labels,meter):
    meter.charge("screen",2*len(record["graph"]["edges"]))
    check=verify_certificate(record["graph"],labels,record["graph_digest"])
    assert check["valid"],check
    return check


def gate(freeze_sha,release_sha):
    assert sha(FREEZE)==freeze_sha and sha(RELEASE)==release_sha,"wrong release hashes"
    expect={n:sha(HERE/n) for n in REVIEWED}
    release=read(RELEASE)
    assert release=={"status":"D1_EXECUTED_INDEPENDENTLY_REVIEWED","envelope":"INITIAL",
                     "cases":list(CONFIG),"files":expect},"incorrect D.1 release scope"
    frozen=read(FREEZE)
    assert frozen["sources"]==sources() and frozen["imports"]==imports(),"frozen runtime or source drift"
    assert frozen["python"]==sys.version and frozen["counts"]==COUNTS and frozen["limits"]==LIMITS
    assert frozen["frame_caps"]==FRAME_CAPS and frozen["control_sha"]==expect["CONTROL_RECEIPT.json"]


def run(native,case,freeze_sha,release_sha):
    gate(freeze_sha,release_sha)
    meter=Meter(native)
    meter.check()
    record,=(e for e in read(ROSTER)["entries"] if e["case"]==case)
    graph=record["graph"]
    verified=verify_graph(graph)
    assert verified["valid"] and verified["graph_digest"]==record["graph_digest"]
    assert record["order"]<=19 and record["s"]<11 and record["N"]<=8
    directory=RUNROOT/case
    directory.mkdir()
    save(directory/"START.json",{"case":case,"graph_digest":record["graph_digest"],
         "freeze":freeze_sha,"release":release_sha,"envelope":"INITIAL","native":meter.start})
    completed=[]
    selected=[]
    error=None
    status="PROVISIONAL"
    stream_digest=hashlib.sha256()
    unfinished_frame=None
    try:
        with (directory/"TRACE.jsonl").open("xb") as trace:
            def emit(event):
                raw=(json.dumps(event,separators=(",",":"),sort_keys=True)+"\n").encode()
                meter.charge("raw",len(raw))
                trace.write(raw)
                stream_digest.update(raw)
            meter.charge("screen",len(graph["edges"]))
            frames=geometry370.geometry(record,meter,emit)
            selected=[f["id"] for f in frames]
            assert len(set(selected))==len(selected)<=36
            emit({"event":"spectral_release","frames":selected})
            for f in frames:
                meter.charge("spectral")
                unfinished_frame=f["id"]
                emit({"event":"spectral_begin","id":unfinished_frame})
                row=spectral370.count(record,f,meter,lambda labels:checker(record,labels,meter))
                emit({"event":"spectral_result","id":unfinished_frame,"lane":f["lane"],
                      "panel":f["panel"],"result":row})
                completed.append({"id":unfinished_frame,"lane":f["lane"],"panel":f["panel"],
                                  "N_h":row["N_h"],"parity":row["parity"]})
                unfinished_frame=None
    except (LimitReached,KeyboardInterrupt) as exc:
        status,error="INCOMPLETE",str(exc) or type(exc).__name__
    except Exception:
        status,error="INVALIDATED",traceback.format_exc()[-8192:]
    preseal=native.sample()
    summary={"case":case,"status":status,"error":error,"counters":meter.used,
             "selected":selected,"complete":completed,"unfinished_frame":unfinished_frame,
             "graph_digest":record["graph_digest"],"preseal":preseal}
    save(directory/"SUMMARY.json",summary)
    summary_sha=sha(directory/"SUMMARY.json")
    measured=native.sample()
    raw=sum(p.stat().st_size for p in directory.iterdir() if p.is_file())
    excess=(any(measured[k]>LIMITS[k] for k in ("cpu","read","write"))
            or measured["wall"]-meter.start["wall"]>LIMITS["wall"] or raw>COUNTS["raw"]-32768)
    save(directory/"SEAL.json",{"case":case,"preseal_sample":measured,"observed_excess":excess,
         "raw_before_seal":raw,"summary_sha256":summary_sha,"trace_sha256":stream_digest.hexdigest(),
         "wall_s":measured["wall"]-meter.start["wall"]})
    print(case,status,meter.used,flush=True)
    return int(excess or status=="INVALIDATED" or error=="KeyboardInterrupt")


def main():
    operation,*args=sys.argv[1:]
    native=Native()
    if operation=="controls" and not args:
        SUPPORT.mkdir()
        try:
            def closed_gate():
                assert not FREEZE.exists() and not RELEASE.exists() and not RUNROOT.exists()
                try:
                    gate("0"*64,"0"*64)
                except FileNotFoundError:
                    return not RUNROOT.exists()
                raise AssertionError("missing release did not deny computation")
            checks=controls370.run(native,Meter,save,checker,closed_gate,SUPPORT)
            save(SUPPORT/"CONTROL_RECEIPT.json",{"status":"PASS","checks":checks,"sources":sources(),
                 "imports":imports(),"python":sys.version,"native":native.sample()})
        except Exception:
            save(SUPPORT/"FAILED.json",{"status":"FAIL","error":traceback.format_exc(),
                                        "native":native.sample()})
            raise
        return 0
    if operation=="freeze" and not args:
        receipt=read(HERE/"CONTROL_RECEIPT.json")
        assert receipt["status"]=="PASS" and receipt["sources"]==sources() and receipt["imports"]==imports()
        save(FREEZE,{"sources":receipt["sources"],"imports":receipt["imports"],"python":sys.version,
             "counts":COUNTS,"limits":LIMITS,"frame_caps":FRAME_CAPS,
             "control_sha":sha(HERE/"CONTROL_RECEIPT.json")})
        return 0
    if operation=="run" and len(args)==3 and args[0] in CONFIG:
        return run(native,*args)
    raise SystemExit("Unknown or unauthorized operation")


if __name__=="__main__":
    sys.exit(main())
