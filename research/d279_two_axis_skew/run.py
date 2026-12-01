"""One native worker with qualified D279 fixed/crosswalk and discovery modes."""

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
EVIDENCE=ROOT/"evidence/validation/D279_TWO_AXIS_SKEW"
OUT=EVIDENCE/"release-001"
FREEZE=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
PORTABLE=ROOT/".venv/d269-runtime"
FIXED={"events":7_000_000,"input_mib":112,"output_mib":56,
       "cpu_seconds":200,"wall_seconds":210,"named_evaluations":256}
SCIENCE={"events":58_000_000,"input_mib":112,"output_mib":56,
         "cpu_seconds":430,"wall_seconds":445,"named_evaluations":1200}
CONFIG={"fixed":FIXED,"science":SCIENCE,"row_and_frame":[14,15],"nodes":[2_000_000,2_000_000],
        "per_key":[50_000,100_000],"visits":500}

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
from research.d279_two_axis_skew import coverage, targets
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
    return files|{"watchdog":HERE/"launch.ps1","registration":EVIDENCE/"REGISTRATION.md"}|{
        p.as_posix():p.resolve() for p in coverage.ARCHIVE.glob("candidate-*.json")}


def bind(meter):
    current={"sources":binding(sources()),"runtime":runtime(),"config":CONFIG}
    read=sum(v["bytes"] for k in ("sources","runtime") for v in current[k].values())
    meter.input+=read
    require(meter.input<=meter.limits["input_mib"]*1024**2,"bound source and runtime reads")
    meter.charge(1+read//4096)
    return current


def worker(mode,digest,identity,meter):
    require(mode in {"fixed","stale","interrupted","science"} and identity==mode+"-001","exact registered worker identity")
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
            require(roster==targets.freeze(meter.charge),"exact registered original freeze")
            if mode=="science":
                qualified,_,_=meter.read(OUT/"QUALIFIED.json")
                require(qualified==qualification(digest,meter),"exact executed qualification binding")
                walk,_,_=meter.read(OUT/"fixed-001"/"crosswalk.json",qualified["crosswalk_sha256"])
                require(any(item["status"]=="RESIDUAL" for item in walk["labels"].values()),"residual is genuinely unresolved")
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
                if mode=="fixed":
                    control=coverage.fixed(roster,meter,path)
                    walk=coverage.crosswalk(roster,meter,path)
                    _,sha,size=meter.read(path/"crosswalk.json")
                    details={"fixture_traversals":control,"science_nodes":0,"symbolic":sum(item["status"]=="CONSTRUCTIVE" for item in walk["labels"].values()),
                             "records":{"crosswalk":{"sha256":sha,"bytes":size}}}
                else:
                    details=coverage.discover(roster,walk,meter,path)
                    _,sha,size=meter.read(path/"coverage.json")
                    details["records"]={"coverage":{"sha256":sha,"bytes":size}}
                require(bind(meter)==current,"post-execution exact source and runtime")
                peak=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                usage=native.accounting(job.handle)
                commits=[peak.peak_process,peak.peak_job]
                require(usage["active"]==usage["lifetime"]==1 and native.job_pids(job.handle)==member
                        and all(0<b<=512*1024**2 for b in commits),"actual fixed Job and commitment")
                meter.write(path/"receipt.json",meter.measurements()|details|{
                    "status":"PASS","freeze":digest,"commit_bytes":commits})
    except Exception as error:
        meter.write(path/"failure.json",meter.measurements()|{"status":"FAILED","error":str(error)})
        raise


def qualification(digest,meter):
    results={}
    for mode in ("fixed","stale","interrupted"):
        path=OUT/(mode+"-001")
        archive,sha,_=meter.read(path/"archive.json")
        require(archive["status"]=="PASS" and archive["mode"]==mode and archive["freeze"]==digest,
                "actual lifecycle archive bound")
        if mode=="fixed":
            receipt,_,_=meter.read(path/"receipt.json",archive["receipt"])
            item=receipt["records"]["crosswalk"]
            raw,_,size=meter.read(path/"crosswalk.json",item["sha256"])
            require(receipt["science_nodes"]==0 and len(raw["labels"])==raw["cut_checks"]==500 and sum(item["status"]=="CONSTRUCTIVE" for item in raw["labels"].values())==receipt["symbolic"]
                    and size==item["bytes"],"exact qualified deterministic crosswalk")
            results["crosswalk_sha256"]=item["sha256"]
        elif mode=="stale":
            require(not (path/"admission.json").exists(),"no stale admission")
        else:
            raw,_,_=meter.read(path/"unsealed.json",archive["candidate"])
            require(raw=={"state":"raw-only","promoted":False} and not (path/"receipt.json").exists(),
                    "preserved unpromoted interruption")
        results[mode]=sha
    return results


def main():
    require(Path.cwd().resolve()==ROOT,"bound working tree")
    args=sys.argv[1:]
    meter=Meter(SCIENCE if args and args[0]=="science" else FIXED)
    if args==["freeze"]:
        meter.write(ORIGINALS,targets.freeze(meter.charge))
        _,digest,_=meter.read(ORIGINALS)
        meter.write(FREEZE,bind(meter)|{"originals":digest})
        print(sha256(FREEZE.read_bytes()).hexdigest())
    elif len(args)==2 and args[0]=="qualify":
        meter.write(OUT/"QUALIFIED.json",qualification(args[1],meter))
    else:
        require(len(args)==3 and re.fullmatch("[a-f0-9]{64}",args[1]),"exact invocation")
        worker(*args,meter)


if __name__=="__main__":
    main()
