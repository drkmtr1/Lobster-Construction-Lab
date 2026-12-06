"""One serial controller and per-original conservative ledger."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
GROUP="d377-initial-v2"
MIB,GIB=1<<20,1<<30
CAPS={"geometry":30000,"comparisons":600000,"ops":2000000000,"counted":24,
      "prefixes":25000000,"options":225000000,"raw":256*MIB,"read":768*MIB,
      "write":768*MIB,"cpu":1800,"wall":2400}
sys.path.insert(0,str(HERE))
from roster377 import GRAPH_REVIEW
CASES=tuple(GRAPH_REVIEW)
CLOSURE={"read":2*MIB,"write":2*MIB,"cpu":0.75,"wall":0.75}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def retained_charge(directory,case,freeze_sha,release_sha,exitcode,elapsed):
    seal_path=directory/"SEAL.json"
    summary_path=directory/"SUMMARY.json"
    if max(seal_path.stat().st_size,summary_path.stat().st_size)>512*1024:
        raise ValueError("oversized compact receipt")
    seal=json.loads(seal_path.read_bytes())
    summary=json.loads(summary_path.read_bytes())
    if (seal["case"]!=case or summary["case"]!=case or seal["freeze"]!=freeze_sha
            or seal["release"]!=release_sha or seal["excess"]
            or digest(summary_path)!=seal["summary_sha256"]):
        raise ValueError("seal identity/observation defect")
    sizes={p.name:p.stat().st_size for p in directory.iterdir() if p.name!="SEAL.json"}
    if sizes!=seal["files"] or not set(sizes) <= {"START.json","TRACE.jsonl","PANEL.json","SUMMARY.json"}:
        raise ValueError("raw receipt size mismatch")
    verified_read = sum(sizes.values())+seal_path.stat().st_size
    if (not 0<=seal["preseal"]["read"]<=CAPS["read"]
            or seal["preseal"]["read"]+verified_read+CLOSURE["read"]>CAPS["read"]):
        raise ValueError("prospective controller read exceeds case headroom")
    if digest(directory/"TRACE.jsonl")!=seal["trace_sha256"]:
        raise ValueError("sealed trace digest mismatch")
    if exitcode or summary["status"] not in ("PROVISIONAL","INCOMPLETE"):
        raise ValueError("failed or uncertain worker observation")
    if (seal["preseal"]["memory_limit"]!=GIB or seal["preseal"]["active_process_limit"]!=1
            or not 0 < seal["preseal"]["peak_commit"]<=GIB):
        raise ValueError("worker containment observation mismatch")
    actual=summary["counters"].copy()
    if any(type(v) is not int for v in actual.values()):
        raise ValueError("nonintegral scientific counter")
    actual["raw"]=sum(sizes.values())+(directory/"SEAL.json").stat().st_size
    for key in CLOSURE:
        value=seal["preseal"][key]
        if type(value) not in (int,float) or not 0<=value<=CAPS[key]:
            raise ValueError("invalid native sample")
        actual[key]=value+CLOSURE[key]
    # This controller's full digest scan and compact metadata reads are charged conservatively.
    actual["read"] += verified_read
    actual["wall"]=max(actual["wall"],elapsed)
    if set(actual)!=set(CAPS) or any(type(v) not in (int,float) or not 0<=v<=CAPS[k] for k,v in actual.items()):
        raise ValueError("invalid counter or cap exceedance")
    return actual,summary["status"]


def run(freeze_sha,release_sha):
    if (digest(HERE/"SOURCE_FREEZE.json")!=freeze_sha or digest(HERE/"RELEASE.json")!=release_sha
            or shutil.disk_usage(ROOT).free<24*GIB):
        raise ValueError("invalid release or inadequate retention headroom")
    directory=ROOT/"runs"/GROUP
    directory.mkdir()
    used=dict.fromkeys(CAPS,0)
    with (directory/"CONTROLLER.jsonl").open("x",encoding="utf-8",newline="\n") as ledger:

        def emit(row):
            ledger.write(json.dumps(row,sort_keys=True)+"\n")
            ledger.flush()

        for case in CASES:
            if shutil.disk_usage(ROOT).free<24*GIB or any(used[k]+v>10*v for k,v in CAPS.items()):
                raise ValueError("physical or aggregate authority limit")
            emit({"event":"booked","case":case,"freeze":freeze_sha,"release":release_sha})
            started=time.perf_counter()
            child=None
            try:
                child=subprocess.Popen([sys.executable,"-I","-S","-B",str(HERE/"worker377.py"),
                                        "run",case,freeze_sha,release_sha],cwd=ROOT)
                code=child.wait(timeout=CAPS["wall"])
                elapsed=time.perf_counter()-started
                actual,status=retained_charge(directory/case,case,freeze_sha,release_sha,code,elapsed)
            except BaseException as exc:
                for k,v in CAPS.items():
                    used[k]+=v
                emit({"event":"uncertain-or-invalidated","case":case,"charged":CAPS,"used":used,
                      "error":f"{type(exc).__name__}: {exc}"})
                if child is not None and child.poll() is None:
                    child.kill()
                    child.wait(timeout=15)
                    emit({"event":"stopped-and-drained","case":case,"worker_exit":child.returncode})
                raise
            for k,v in actual.items():
                used[k]+=v
            emit({"event":"sealed","case":case,"status":status,"charged":actual,"used":used,
                  "worker_exit":code,"controller_wall_s":elapsed})
    return 0


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("explicit frozen and release digests required")
    raise SystemExit(run(*sys.argv[1:]))
