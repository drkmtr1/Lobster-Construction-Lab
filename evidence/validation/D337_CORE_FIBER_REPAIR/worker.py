"""Bound D337 worker. Waits for attributed supervisor IPC before performing work."""
from pathlib import Path
import os
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fiber import HERE,ROOT,sha,require,read,signal,make_case,seed_projection,verifier
from search import COUNTERS,DIRECTION,FIXTURE,direction_run

SCRATCH=ROOT/"runs/d337-20261204T060145Z"
MODES={"oracles","adverse-fiber","signed-projection","cap","neighbors","cache","interrupt","wall","memory"}
SOURCE_SET={"fiber.py","freeze.py","search.py","worker.py","native.py","driver.py","controls.py"}


def frozen():
    freeze=read(HERE/"SOURCE_FREEZE.json")
    require(set(freeze["source"])==SOURCE_SET and set(freeze["inputs"])=={"ORIGINALS.json","SEEDS.json"},
            "SOURCE_ROSTER")
    require(freeze["python"]==sys.executable and freeze["version"]==sys.version,"RUNTIME_CHANGED")
    require(freeze["acceptance"]=="804db20af181a875bffb90a2ca9807d9910b475e","ACCEPTANCE_CHANGED")
    for name,digest in freeze["source"].items():
        require(sha(HERE/name)==digest,f"STALE_SOURCE {name}")
    for name,digest in freeze["inputs"].items():
        require(sha(HERE/name)==digest,f"STALE_ORIGINAL_CONFIG {name}")
    for name,digest in freeze["runtime"].items():
        require(sha(Path(name))==digest,f"STALE_RUNTIME {name}")
    return freeze


def preflight(path,digest):
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "PYTHON_NOT_ISOLATED")
    require(path==path.resolve() and path.parent==SCRATCH and sha(path)==digest,"STALE_CONFIG")
    row=read(path)
    require(set(row)=={"mode","case","direction","remaining","freeze","release"} and
            row["freeze"]==sha(HERE/"SOURCE_FREEZE.json"),"UNBOUND_WORK")
    frozen()
    require(type(row["direction"]) is int and row["direction"] in (0,1),"BAD_DIRECTION")
    limits=FIXTURE if row["mode"]=="fixture" else DIRECTION
    require(set(row["remaining"])==set(COUNTERS) and all(type(v) is int and 0<v<=limits[k] for k,v in
                    row["remaining"].items()),"UNBOUND_CAP")
    if row["mode"]=="fixture":
        require(row["case"] in MODES and row["release"] is None
                and row["remaining"]==FIXTURE,"BAD_CONTROL_CASE")
    else:
        require(row["mode"]=="science" and row["case"] in ("U5","P6","P7","P8") and
                row["release"]==sha(HERE/"RELEASE.json"),"BAD_RELEASE_SCOPE")
        release=read(HERE/"RELEASE.json")
        require(set(release)=={"freeze","math","implementation","qualification"} and
                release["freeze"]==row["freeze"],"RELEASE_SCHEMA")
        for key,file in (("math","MATH_REVIEW.md"),("implementation","IMPLEMENTATION_REVIEW.md"),
                        ("qualification","QUALIFICATION.json")):
            require(release[key]==sha(HERE/file),f"STALE_RELEASE_{key}")
    return row


def main():
    path,digest,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    cfg=preflight(path,digest)
    require(out.resolve()==out and out.parent==SCRATCH and out.is_dir(),"NONISOLATED_OUTPUT")
    signal(out/"ready.json",{"pid":os.getpid(),"config_sha256":digest,"python":sys.executable})
    until=time.monotonic()+15
    go=out/"go.json"
    while not go.exists():
        require(time.monotonic()<until,"NO_SUPERVISOR_RELEASE")
        time.sleep(.01)
    require(read(go)=={"pid":os.getpid(),"config_sha256":digest},"IPC_IDENTITY")
    if cfg["mode"]=="fixture":
        from controls import run
        run(cfg["case"],out)
        return
    item=next(x for x in read(HERE/"ORIGINALS.json")["rows"] if x["id"]==cfg["case"])
    case=make_case(item,verifier())
    seed=next(x for x in read(HERE/"SEEDS.json")["rows"] if x["id"]==cfg["case"])
    d=cfg["direction"]
    h=seed_projection(case,d)
    require(seed["graph_digest"]==item["digest"] and tuple(seed["directions"][d]["core"])==h,"SEED_CHANGED")
    require(item["order"]<=11 and item["leaf_count"]==sum(case["quota"])<=5,"ROSTER_LIMIT")
    direction_run(case,h,seed["directions"][d]["psi"],out,cfg["remaining"])


if __name__=="__main__":
    main()
