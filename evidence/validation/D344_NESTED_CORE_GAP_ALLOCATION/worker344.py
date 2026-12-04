"""D344 frozen runtime, original and native worker boundary."""
from pathlib import Path
import os
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from gap344 import CASE_CAP, FIX_CAP, Meter, run_case
from controls344 import FIXTURES, control
from fiber import ROOT,read,require,sha,signal,verifier

SCRATCH=ROOT/"runs/d344-20261204T152737Z"
ACCEPTANCE="9eb09c255bf2b4d714ed5567a145dc9fbeca833d"
SOURCES={"gap344.py","controls344.py","worker344.py","driver344.py","audit344.py","archive344.py"}
IDS=("A","B","C","D","E","F")


def runtime_gate():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize,"UNBOUND_EXECUTION_FLAGS")
    b=read(HERE/"SOURCE_FREEZE.json")
    require(set(b["source"])==SOURCES and set(b["inputs"])=={"ORIGINALS.json"}
            and b["acceptance"]==ACCEPTANCE and b["python"]==sys.executable and b["version"]==sys.version,
            "UNBOUND_SOURCE_OR_RUNTIME")
    previous=HERE.parent/"D337_CORE_FIBER_REPAIR"
    must={str(Path(sys.executable)),str(ROOT/"lcl/verify.py"),str(previous/"native.py"),str(previous/"fiber.py")}
    require(must<=set(b["runtime"]) and not (HERE/"__pycache__").exists()
            and not (previous/"__pycache__").exists(),"UNBOUND_RUNTIME")
    for key in ("source","inputs","runtime"):
        for path,expected in b[key].items():
            require(sha(HERE/path)==expected,"STALE_"+key.upper()+" "+path)
    modules={"gap344":HERE/"gap344.py","controls344":HERE/"controls344.py","fiber":previous/"fiber.py"}
    if "worker344" in sys.modules:
        modules|={"worker344":HERE/"worker344.py","native":previous/"native.py"}
    require(all(Path(sys.modules[k].__file__).resolve()==p for k,p in modules.items()),
            "WRONG_PHYSICAL_MODULE")
    observed={str(Path(p).resolve()) for mod in list(sys.modules.values())
              for p in (getattr(mod,"__file__",None),getattr(mod,"__cached__",None))
              if p and Path(p).is_file()}
    require(not [p for p in observed if p not in b["runtime"]
                 and (Path(p).parent!=HERE or Path(p).name not in SOURCES)],"UNFROZEN_IMPORT")


def preflight(path,digest):
    runtime_gate()
    require(path==path.resolve() and path.parent==SCRATCH and sha(path)==digest,"STALE_CONFIG")
    cfg=read(path)
    require(set(cfg)=={"mode","id","key","remaining","freeze","release"} and cfg["id"]==cfg["key"]
           and cfg["freeze"]==sha(HERE/"SOURCE_FREEZE.json"),"UNBOUND_CONFIG")
    mode=cfg["mode"]
    limits=FIX_CAP if mode=="fixture" else CASE_CAP
    require(set(cfg["remaining"])==set(limits) and
            all(type(v) is int and 0<v<=limits[k] for k,v in cfg["remaining"].items()),"BAD_COUNTER_CAP")
    if mode=="fixture":
        require(cfg["id"] in FIXTURES and cfg["release"] is None and cfg["remaining"]==FIX_CAP,
                "UNREGISTERED_FIXTURE")
    else:
        release=HERE/"RELEASE.json"
        require(mode=="science" and cfg["id"] in IDS and cfg["release"]==sha(release),"SCIENCE_NOT_ADMITTED")
        need={"freeze":"SOURCE_FREEZE.json","math":"MATH_REVIEW.md",
              "implementation":"IMPLEMENTATION_REVIEW.md","qualification":"QUALIFICATION.json"}
        require(read(release)=={k:sha(HERE/f) for k,f in need.items()},"RELEASE_BINDING_CHANGED")
    return cfg


def main():
    p,digest,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    cfg=preflight(p,digest)
    require(out==out.resolve() and out.parent==SCRATCH and out.is_dir() and
            {x.name for x in out.iterdir()}=={"worker.log"},"NONISOLATED_OUTPUT")
    signal(out/"ready.json",{"pid":os.getpid(),"config_sha256":digest,"python":sys.executable})
    until=time.monotonic()+15
    while not (out/"go.json").exists():
        require(time.monotonic()<until,"NO_GO")
        time.sleep(.01)
    require(read(out/"go.json")=={"pid":os.getpid(),"config_sha256":digest},"INVALID_GO")
    if cfg["mode"]=="fixture":
        control(cfg["key"],out,cfg["remaining"])
    else:
        rows=read(HERE/"ORIGINALS.json")["rows"]
        require(tuple(x["id"] for x in rows)==IDS,"ORIGINAL_REGISTER")
        run_case(next(x for x in rows if x["id"]==cfg["id"]),out,verifier(),
                 Meter(cfg["remaining"],out))


if __name__=="__main__":
    main()
