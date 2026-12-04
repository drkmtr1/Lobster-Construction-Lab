"""Identity-bound D341 worker and native controller preflight."""
from pathlib import Path
import os
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from frame341 import CAPS,Meter,run
from fiber import ROOT,read,require,sha,signal,verifier

SCRATCH=ROOT/"runs/d341-20261204T091034Z-r1"
ACCEPTANCE="62d9c5f73e3e2844a8df1bc96fd7aff0c5d4adbf"
SOURCES={"freeze341.py","orbit341.py","frame341.py","controls341.py","worker341.py","driver341.py"}
FIXTURES=("independent","codes","transport","adverse","interrupt","wall","event-cap",
          "subset-cap","memory","production","terminal")


def frozen():
    b=read(HERE/"SOURCE_FREEZE.json")
    require(set(b["source"])==SOURCES and set(b["inputs"])=={"GRAPHS.json","FRAMES.json"}
            and b["acceptance"]==ACCEPTANCE and b["python"]==sys.executable and b["version"]==sys.version,
            "UNBOUND_SOURCE_OR_RUNTIME")
    previous=HERE.parent/"D337_CORE_FIBER_REPAIR"
    must={str(Path(sys.executable)),str(ROOT/"lcl/verify.py"),str(previous/"native.py"),str(previous/"fiber.py")}
    require(must<=set(b["runtime"]) and not (HERE/"__pycache__").exists()
            and not (previous/"__pycache__").exists(),"UNBOUND_RUNTIME")
    for key in ("source","inputs","runtime"):
        for path,expected in b[key].items():
            require(sha(HERE/path)==expected,"STALE_"+key.upper()+" "+path)
    return b


def runtime_gate():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "UNBOUND_EXECUTION_FLAGS")
    b=frozen()
    previous=HERE.parent/"D337_CORE_FIBER_REPAIR"
    modules={"frame341":HERE/"frame341.py","orbit341":HERE/"orbit341.py","fiber":previous/"fiber.py"}
    if "worker341" in sys.modules:
        modules|={"worker341":HERE/"worker341.py","native":previous/"native.py"}
    require(all(Path(sys.modules[name].__file__).resolve()==p for name,p in modules.items()),
            "WRONG_PHYSICAL_MODULE")
    observed={str(Path(p).resolve()) for mod in list(sys.modules.values())
              for p in (getattr(mod,"__file__",None),getattr(mod,"__cached__",None))
              if p and Path(p).is_file() and Path(p).resolve()!=Path(__file__).resolve()}
    unbound=sorted(p for p in observed if p not in b["runtime"]
                   and (Path(p).parent!=HERE or Path(p).name not in SOURCES))
    require(not unbound,"UNFROZEN_IMPORT "+str(unbound))


def preflight(path,digest):
    runtime_gate()
    require(path==path.resolve() and path.parent==SCRATCH and sha(path)==digest,"STALE_CONFIG")
    cfg=read(path)
    require(set(cfg)=={"mode","id","key","remaining","freeze","release"}
            and cfg["freeze"]==sha(HERE/"SOURCE_FREEZE.json"),"UNBOUND_CONFIG")
    require(set(cfg["remaining"])==set(CAPS) and all(type(v) is int and 0<v<=CAPS[k]
               for k,v in cfg["remaining"].items()),"BAD_COUNTER_CAP")
    if cfg["mode"]=="fixture":
        require(cfg["id"]==cfg["key"] and cfg["id"] in FIXTURES and cfg["release"] is None
                and cfg["remaining"]==CAPS,"UNREGISTERED_FIXTURE")
    else:
        release=HERE/"RELEASE.json"
        require(cfg["mode"]=="science" and cfg["release"]==sha(release),"SCIENCE_NOT_ADMITTED")
        need={"freeze":"SOURCE_FREEZE.json","math":"MATH_REVIEW.md",
              "implementation":"IMPLEMENTATION_REVIEW.md","qualification":"QUALIFICATION.json"}
        require(read(release)=={k:sha(HERE/f) for k,f in need.items()},"RELEASE_BINDING_CHANGED")
    return cfg


def main():
    path,digest,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    cfg=preflight(path,digest)
    require(out==out.resolve() and out.parent==SCRATCH and out.is_dir() and not (out/"result.json").exists(),
            "NONISOLATED_OUTPUT")
    signal(out/"ready.json",{"pid":os.getpid(),"config_sha256":digest,"python":sys.executable})
    until=time.monotonic()+15
    while not (out/"go.json").exists():
        require(time.monotonic()<until,"NO_GO")
        time.sleep(.01)
    require(read(out/"go.json")=={"pid":os.getpid(),"config_sha256":digest},"INVALID_GO")
    if cfg["mode"]=="fixture":
        from controls341 import control
        require(Path(sys.modules["controls341"].__file__).resolve()==HERE/"controls341.py",
                "WRONG_PHYSICAL_CONTROL")
        control(cfg["key"],out)
        return
    b=read(HERE/"FRAMES.json")
    require(b["graph_freeze_sha256"]==sha(HERE/"GRAPHS.json"),"GRAPH_FRAME_MISMATCH")
    frame=next(x for x in b["frames"] if x["id"]==cfg["id"])
    geom=next(x for x in read(HERE/"GRAPHS.json")["geometries"] if x["key"]==cfg["key"])
    require(frame["key"]==geom["key"] and len(geom["movable"])<=4
            and len(geom["source"]["original"]["vertices"])<=14,"WRONG_CASE_REGISTER")
    run(geom,frame,out,verifier(),Meter(cfg["remaining"],out))


if __name__=="__main__":
    main()
