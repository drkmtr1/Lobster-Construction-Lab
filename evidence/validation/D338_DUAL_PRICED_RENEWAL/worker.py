"""Identity-bound worker with native supervisor go/ready interlock."""
from pathlib import Path
import os
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from priced import CAPS, FIXTURE, Meter, run
from fiber import ROOT, make_case, read, require, sha, signal, verifier

SCRATCH = ROOT / "runs/d338-20261204T064842Z-r2"
ACCEPTANCE = "695c02d83266c9fe4e202688ac1cdd6bacee63ea"
MODES = ("oracles","adverse","dp-cap","oracle-cap","interrupt","wall","memory","production")
SOURCES = {"freeze.py","priced.py","worker.py","driver.py","controls.py","audit.py"}


def frozen():
    freeze = read(HERE/"SOURCE_FREEZE.json")
    require(set(freeze["source"]) == SOURCES and set(freeze["inputs"]) == {"ORIGINALS.json","SEEDS.json"},
            "STALE_FREEZE_ROSTER")
    require(freeze["python"] == sys.executable and freeze["version"] == sys.version
            and freeze["acceptance"] == ACCEPTANCE, "STALE_RUNTIME_OR_ACCEPTANCE")
    require(not (HERE/"__pycache__").exists()
            and not (HERE.parent/"D337_CORE_FIBER_REPAIR"/"__pycache__").exists(), "LOCAL_CACHE_NOT_FROZEN")
    for key in ("source","inputs","runtime"):
        for name, expected in freeze[key].items():
            path = HERE/name
            require(sha(path) == expected,f"STALE_{key.upper()} {name}")
    return freeze


def preflight(path, digest):
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "WORKER_RUNTIME_FLAGS")
    require(path == path.resolve() and path.parent == SCRATCH and sha(path)==digest,"STALE_CONFIG")
    cfg = read(path)
    require(set(cfg)=={"mode","case","direction","remaining","freeze","release"} and
            cfg["freeze"]==sha(HERE/"SOURCE_FREEZE.json"),"UNBOUND_WORKER_CONFIG")
    freeze = frozen()
    previous = HERE.parent/"D337_CORE_FIBER_REPAIR"
    expected = {"priced":HERE/"priced.py","fiber":previous/"fiber.py"}
    if "worker" in sys.modules:
        expected |= {"worker":HERE/"worker.py","native":previous/"native.py"}
    require(all(Path(sys.modules[mod].__file__).resolve()==file for mod,file in expected.items()),
            "WRONG_PHYSICAL_MODULE")
    mandatory = {str(Path(sys.executable)), str(ROOT/"lcl/verify.py"), str(previous/"fiber.py"),
                 str(previous/"native.py")}
    require(mandatory <= set(freeze["runtime"]), "INCOMPLETE_REQUIRED_RUNTIME_BINDING")
    observed = {str(Path(p).resolve()) for mod in list(sys.modules.values())
                for p in (getattr(mod, "__file__", None), getattr(mod, "__cached__", None))
                if p and Path(p).is_file() and Path(p).resolve() != Path(__file__).resolve()}
    require(all(p in freeze["runtime"] or Path(p).parent==HERE and Path(p).name in SOURCES
                for p in observed), f"UNFROZEN_IMPORT {sorted(p for p in observed if p not in freeze['runtime'] and Path(p).parent!=HERE)}")
    require(type(cfg["direction"]) is int and cfg["direction"] in (0,1), "BAD_DIRECTION")
    limits = FIXTURE if cfg["mode"]=="fixture" else CAPS
    require(set(cfg["remaining"])==set(limits) and all(type(n) is int and 0<n<=limits[k]
               for k,n in cfg["remaining"].items()),"BAD_COUNTER_ALLOCATIONS")
    if cfg["mode"]=="fixture":
        require(cfg["case"] in MODES and cfg["release"] is None and cfg["remaining"]==FIXTURE,
                "UNREGISTERED_FIXTURE")
    else:
        release_path = HERE/"RELEASE.json"
        require(cfg["mode"]=="science" and cfg["case"] in {"A","B","C","D"} and
                cfg["release"]==sha(release_path),"SCIENCE_NOT_ADMITTED")
        release = read(release_path)
        require(set(release)=={"freeze","math","implementation","qualification"} and
                release["freeze"]==cfg["freeze"],"RELEASE_IDENTITY")
        for key, name in (("math","MATH_REVIEW.md"),("implementation","IMPLEMENTATION_REVIEW.md"),
                          ("qualification","QUALIFICATION.json")):
            require(release[key]==sha(HERE/name), f"STALE_RELEASE_{key}")
    return cfg


def main():
    path, digest, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    cfg = preflight(path,digest)
    require(out==out.resolve() and out.parent==SCRATCH and out.is_dir() and not (out/"result.json").exists(),
            "NONISOLATED_OUTPUT")
    signal(out/"ready.json", {"pid":os.getpid(),"config_sha256":digest,"python":sys.executable})
    expiry = time.monotonic()+15
    while not (out/"go.json").exists():
        require(time.monotonic()<expiry,"NO_SUPERVISOR_GO")
        time.sleep(.01)
    require(read(out/"go.json")=={"pid":os.getpid(),"config_sha256":digest},"BAD_SUPERVISOR_GO")
    if cfg["mode"]=="fixture":
        from controls import run_control
        require(Path(sys.modules["controls"].__file__).resolve()==HERE/"controls.py","WRONG_PHYSICAL_CONTROL")
        run_control(cfg["case"],out)
        return
    row = next(x for x in read(HERE/"ORIGINALS.json")["rows"] if x["id"]==cfg["case"])
    case = make_case(row, verifier())
    seedfile = read(HERE/"SEEDS.json")
    seed = next(x for x in seedfile["rows"] if x["id"]==cfg["case"])
    require(seedfile["originals_sha256"]==sha(HERE/"ORIGINALS.json") and seed["graph_digest"]==row["digest"]
            and case["m"]+1==row["order"]<=14 and sum(case["quota"])==6, "CANDIDATE_ROW_MISMATCH")
    direction = cfg["direction"]
    run(case, direction, seed["directions"][direction], out, Meter(cfg["remaining"],out))


if __name__=="__main__":
    main()
