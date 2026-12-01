"""One fixed-only native worker. No D277 discovery mode."""

from contextlib import ExitStack
from hashlib import sha256
from importlib.machinery import PathFinder
from os import getpid
from pathlib import Path
import re
import sys
from time import sleep

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
EVIDENCE=ROOT/"evidence/validation/D277_PARITY_FLEXIBLE_EXTERIOR"
OUT=EVIDENCE/"qualification-001"
FREEZE=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
PORTABLE=ROOT/".venv/d269-runtime"
LIMIT={"events":1_000_000,"input_mib":32,"output_mib":8,"cpu_seconds":90,"wall_seconds":100,"named_evaluations":64}

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
        and not sys.flags.optimize and sys.pycache_prefix is None):
    raise ValueError("exact isolated fixed interpreter")


def no_cache(path):
    if path.with_suffix(".pyc").exists() or list((path.parent/"__pycache__").glob(path.stem+".*.pyc")):
        raise ValueError(f"repository bytecode candidate: {path.name}")


class GuardedSourceFinder:
    @staticmethod
    def find_spec(fullname,path=None,target=None):
        spec=PathFinder.find_spec(fullname,path,target)
        if spec and spec.origin:
            p=Path(spec.origin).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                if p.suffix!=".py":
                    raise ValueError(f"unexpected repository import {p.name}")
                no_cache(p)
        return spec


sys.meta_path[sys.meta_path.index(PathFinder)]=GuardedSourceFinder
sys.path.insert(0,str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding, native_job
from research.d269_transfer_orders.run import runtime
from research.d277_parity_flexible import fixed, targets
from research.d259_small_return.core import require


def sources():
    files={}
    for mod in tuple(sys.modules.values()):
        name=getattr(mod,"__file__",None)
        if name:
            p=Path(name).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                no_cache(p)
                files[p.relative_to(ROOT).as_posix()]=p
    return files|{"watchdog":HERE/"launch.ps1","registration":EVIDENCE/"REGISTRATION.md",
                  "discovery":EVIDENCE/"DISCOVERY.md"}


def bind(meter):
    current={"sources":binding(sources()),"runtime":runtime(),"limits":LIMIT}
    read=sum(v["bytes"] for k in ("sources","runtime") for v in current[k].values())
    meter.input+=read
    require(meter.input<=LIMIT["input_mib"]*1024**2,"bound source and runtime reads")
    meter.charge(1+read//4096)
    return current


def worker(mode,digest,identity,meter):
    require(mode in {"fixed","stale","interrupted"} and identity==mode+"-001","fixed-only identity")
    path=OUT/identity
    path.mkdir()
    try:
        with ExitStack() as stack:
            for p in (*sources().values(),FREEZE,ORIGINALS):
                native.locked_file(stack,p)
            frozen,_,_=meter.read(FREEZE,digest)
            for k in frozen["runtime"]:
                p=Path(k)
                native.locked_file(stack,p if p.is_absolute() else PORTABLE/p)
            current=bind(meter)
            require(frozen==current|{"originals":frozen["originals"]},"actual source and runtime bindings")
            roster,_,_=meter.read(ORIGINALS,frozen["originals"])
            require(roster==targets.roster() and len(roster)==14,"exact registered original freeze")
            require(mode!="stale","stale mode cannot admit")
            with native.Owned(native.CreateJob(None,None)) as job:
                native_job(native,job.handle)
                member=native.job_pids(job.handle)
                require(member=={"reported_assigned":1,"pids":[getpid()]},"sole assigned fixed worker")
                meter.write(path/"admission.json",{"freeze":digest,"mode":mode,"pid":getpid(),"member":member,
                                                    "originals":frozen["originals"]})
                if mode=="interrupted":
                    meter.write(path/"unsealed.json",{"state":"raw-only","promoted":False})
                    sleep(12)
                    raise ValueError("interruption control deadline")
                evidence={"named":[fixed.certify(entry,meter,path) for entry in roster],
                          "adverse":fixed.adverse(meter.charge)}
                meter.write(path/"fixed.json",evidence)
                _,sha,size=meter.read(path/"fixed.json")
                require(bind(meter)==current,"post-execution exact source and runtime")
                peak=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                usage=native.accounting(job.handle)
                commits=[peak.peak_process,peak.peak_job]
                require(usage["active"]==usage["lifetime"]==1 and native.job_pids(job.handle)==member
                        and all(0<b<=512*1024**2 for b in commits),"actual fixed Job and commitment")
                meter.write(path/"receipt.json",meter.measurements()|{
                    "status":"PASS","freeze":digest,"science_nodes":0,"fixtures":len(roster),
                    "commit_bytes":commits,"records":{"fixed":{"sha256":sha,"bytes":size}}})
    except Exception as error:
        meter.write(path/"failure.json",meter.measurements()|{"status":"FAILED","error":str(error)})
        raise


def qualify(digest,meter):
    results={}
    for mode in ("fixed","stale","interrupted"):
        path=OUT/(mode+"-001")
        archive,sha,_=meter.read(path/"archive.json")
        require(archive["status"]=="PASS" and archive["mode"]==mode and archive["freeze"]==digest,
                "actual lifecycle archive bound")
        if mode=="fixed":
            receipt,_,_=meter.read(path/"receipt.json",archive["receipt"])
            item=receipt["records"]["fixed"]
            raw,_,size=meter.read(path/"fixed.json",item["sha256"])
            require(receipt["science_nodes"]==0 and len(raw["named"])==14 and size==item["bytes"],
                    "exact fixed raw archive")
            for entry in raw["named"]:
                candidate,_,_=meter.read(path/(entry["case"]+"-raw.json"),entry["raw_sha256"])
                require(candidate=={k:v for k,v in entry.items() if k not in {"named","raw_sha256"}},
                        "raw pre-audit candidate matches completed evidence")
        elif mode=="stale":
            require(not (path/"admission.json").exists(),"no stale admission")
        else:
            raw,_,_=meter.read(path/"unsealed.json",archive["candidate"])
            require(raw=={"state":"raw-only","promoted":False} and not (path/"receipt.json").exists(),
                    "preserved unpromoted interruption")
        results[mode]=sha
    meter.write(OUT/"QUALIFIED.json",results)


def main():
    require(Path.cwd().resolve()==ROOT,"bound working tree")
    args=sys.argv[1:]
    meter=Meter(LIMIT)
    if args==["freeze"]:
        meter.write(ORIGINALS,targets.roster())
        _,digest,_=meter.read(ORIGINALS)
        meter.write(FREEZE,bind(meter)|{"originals":digest})
        print(sha256(FREEZE.read_bytes()).hexdigest())
    elif len(args)==2 and args[0]=="qualify":
        qualify(args[1],meter)
    else:
        require(len(args)==3 and re.fullmatch("[a-f0-9]{64}",args[1]),"exact invocation")
        worker(*args,meter)


if __name__=="__main__":
    main()
