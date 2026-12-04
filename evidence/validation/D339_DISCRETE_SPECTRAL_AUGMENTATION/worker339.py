"""Bound D339 worker and identity gate shared by the one native controller."""
from pathlib import Path
import os
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from engine import CAPS, FIX, HIST, Meter, run
from fiber import ROOT, make_case, read, require, sha, signal, verifier

SCRATCH=ROOT/"runs/d339-20261204T080025Z"
ACCEPTANCE="b8913491168c7b911b2f320575317077a344543b"
SOURCES={"engine.py","driver339.py","worker339.py","freeze.py","controls339.py"}
MODES=("oracles","transport","adverse","node-cap","row-cap","interrupt","wall","memory","production","terminal")


def frozen():
    row=read(HERE/"SOURCE_FREEZE.json")
    require(set(row["source"])==SOURCES and set(row["inputs"])=={"ORIGINALS.json","SEEDS.json"}
            and row["python"]==sys.executable and row["version"]==sys.version and row["acceptance"]==ACCEPTANCE,
            "WRONG_SOURCE_OR_RUNTIME")
    previous=HERE.parent/"D337_CORE_FIBER_REPAIR"
    must={str(Path(sys.executable)),str(ROOT/"lcl/verify.py"),str(previous/"native.py"),str(previous/"fiber.py")}
    require(must<=set(row["runtime"]) and not (HERE/"__pycache__").exists()
            and not (previous/"__pycache__").exists(),"UNBOUND_RUNTIME")
    for part in ("source","inputs","runtime"):
        for name,expected in row[part].items():
            require(sha(HERE/name)==expected,"STALE_"+part.upper()+" "+name)
    return row


def preflight(path,digest):
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "UNBOUND_EXECUTION_FLAGS")
    require(path==path.resolve() and path.parent==SCRATCH and sha(path)==digest,"STALE_CONFIG")
    cfg=read(path)
    require(set(cfg)=={"mode","case","direction","name","remaining","freeze","release"}
            and cfg["freeze"]==sha(HERE/"SOURCE_FREEZE.json"),"UNBOUND_WORKER_CONFIG")
    row=frozen()
    previous=HERE.parent/"D337_CORE_FIBER_REPAIR"
    modules={"engine":HERE/"engine.py","fiber":previous/"fiber.py"}
    if "worker339" in sys.modules:
        modules|={"worker339":HERE/"worker339.py","native":previous/"native.py"}
    require(all(Path(sys.modules[name].__file__).resolve()==p for name,p in modules.items()),
            "WRONG_PHYSICAL_MODULE")
    observed={str(Path(p).resolve()) for mod in list(sys.modules.values())
              for p in (getattr(mod,"__file__",None),getattr(mod,"__cached__",None))
              if p and Path(p).is_file() and Path(p).resolve()!=Path(__file__).resolve()}
    unknown=sorted(p for p in observed if p not in row["runtime"]
                   and (Path(p).parent!=HERE or Path(p).name not in SOURCES))
    require(not unknown,"UNFROZEN_IMPORT "+str(unknown))
    n,case,mode,d=cfg["name"],cfg["case"],cfg["mode"],cfg["direction"]
    limits={"fixture":FIX,"historical":HIST,"independent":CAPS}.get(mode)
    require(limits is not None and type(d) is int and d in (0,1) and set(cfg["remaining"])==set(limits)
            and all(type(v) is int and 0<v<=limits[k] for k,v in cfg["remaining"].items()),"BAD_ALLOCATION")
    if mode=="fixture":
        require(case==n and n in MODES and cfg["release"] is None
                and cfg["remaining"]==FIX,"UNREGISTERED_CONTROL")
    else:
        release=HERE/"RELEASE.json"
        require(case in "BCD" and len(case)==1 and cfg["release"]==sha(release),"SCIENCE_NOT_ADMITTED")
        need={"freeze":"SOURCE_FREEZE.json","math":"MATH_REVIEW.md",
              "implementation":"IMPLEMENTATION_REVIEW.md","qualification":"QUALIFICATION.json"}
        require(read(release)=={k:sha(HERE/f) for k,f in need.items()},"RELEASE_BINDING_CHANGED")
    return cfg


def main():
    path,digest,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    cfg=preflight(path,digest)
    require(out.resolve()==out and out.parent==SCRATCH and out.is_dir() and not (out/"result.json").exists(),
            "NONISOLATED_OUTPUT")
    signal(out/"ready.json",{"pid":os.getpid(),"config_sha256":digest,"python":sys.executable})
    until=time.monotonic()+15
    while not (out/"go.json").exists():
        require(time.monotonic()<until,"NO_GO")
        time.sleep(.01)
    require(read(out/"go.json")=={"pid":os.getpid(),"config_sha256":digest},"INVALID_GO")
    if cfg["mode"]=="fixture":
        from controls339 import run_control
        require(Path(sys.modules["controls339"].__file__).resolve()==HERE/"controls339.py","WRONG_PHYSICAL_CONTROL")
        run_control(cfg["case"],out)
        return
    row=next(x for x in read(HERE/"ORIGINALS.json")["rows"] if x["id"]==cfg["case"])
    case=make_case(row,verifier())
    seeds=read(HERE/"SEEDS.json")
    seed=next(x for x in seeds["starts"] if x["name"]==cfg["name"])
    require(seeds["originals_sha256"]==sha(HERE/"ORIGINALS.json")
            and all(seed[k]==cfg[k] for k in ("name","case","direction","mode"))
            and seed["graph"]==row["digest"] and sum(case["quota"])==6 and case["m"]+1<=14,"BAD_REGISTERED_INPUT")
    run(case,seed,out,Meter(cfg["remaining"],out,cfg["mode"]),1 if cfg["mode"]=="historical" else 4)


if __name__=="__main__":
    main()
