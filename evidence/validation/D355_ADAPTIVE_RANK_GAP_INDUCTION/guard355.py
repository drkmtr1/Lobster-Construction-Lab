"""Scope, admission, source and runtime custody for D355."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import os
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
NATIVE=HERE.parent/"D337_CORE_FIBER_REPAIR"
IPC=HERE.parent/"D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE"/"RECOVERY_2"
PREVIOUS=HERE.parent/"D354_SAFE_SHELL_PAIR_RECONSTRUCTION"
sys.path[:0]=[str(HERE),str(NATIVE),str(IPC)]
from fiber import read,require,sha
import native
import ipc350

ACCEPTANCE="76cf7554d685c22c25a5d5ede129e1bd8dcce4f5"
GIB,MIB=1<<30,1<<20
FLOOR=16*GIB
SCRATCH=ROOT/"runs"/"d355-20261205T1308Z-r1"
SOURCES=("guard355.py","gap355.py","worker355.py","driver355.py","entry355.py")
INPUTS=("REGISTRATION.json","ISSUED_PROFILES.json","FIXTURES.json","EXECUTION_ALLOWLIST.md")
ADMISSION=("SOURCE_FREEZE.json",*INPUTS,"QUALIFICATION.json","MATH_REVIEW.md",
           "IMPLEMENTATION_REVIEW.md","ADMISSION.md")
STATUSES={"ALL_NONLIFTABLE","NO_GRACEFUL_SOURCE"}

def dependency_paths():
    return {Path(native.__file__).resolve(),Path(ipc350.__file__).resolve(),
            Path(sys.modules["fiber"].__file__).resolve(),native.LEGACY,
            native.BINDING,ROOT/"lcl"/"verify.py"}

def observed_paths():
    return {str(Path(p).resolve()) for module in tuple(sys.modules.values())
            for p in (getattr(module,"__file__",None),getattr(module,"__cached__",None))
            if p and Path(p).is_file()}

def zip_control():
    body=BytesIO()
    with ZipFile(body,"w") as z:
        z.writestr("control.txt",b"D355")
    body.seek(0)
    with ZipFile(body) as z:
        require(z.read("control.txt")==b"D355","ZIP_CODEC_NOT_BOUND")

def runtime_gate():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize,"UNVERIFIED_PYTHON_FLAGS")
    zip_control()
    f=read(HERE/"SOURCE_FREEZE.json")
    require(f["acceptance"]==ACCEPTANCE and f["python"]==sys.executable and
            f["version"]==sys.version and f["scratch"]==str(SCRATCH),"STALE_RUNTIME_OR_SCRATCH")
    require(set(f["sources"])==set(SOURCES) and set(f["inputs"])==set(INPUTS)
            and set(f["dependencies"])=={str(p) for p in dependency_paths()},"STALE_SOURCE_INVENTORY")
    for area in ("sources","inputs","dependencies","runtime"):
        for name,digest in f[area].items():
            p=(HERE/name).resolve()
            require(p.is_file() and sha(p)==digest,"STALE_"+area.upper()+" "+name)
    require(not any((p/"__pycache__").exists() for p in (HERE,NATIVE,IPC,PREVIOUS)),
            "UNBOUND_LOCAL_BYTECODE")
    allowed=set(f["dependencies"])|set(f["runtime"])|{str(HERE/n) for n in SOURCES}
    require(observed_paths()<=allowed,"UNBOUND_IMPORT_CLOSURE")
    require(SCRATCH.is_dir() and SCRATCH.resolve()==SCRATCH,"UNBOUND_SCRATCH")
    return f

def fixture_specs():
    return read(HERE/"FIXTURES.json")["fixtures"]

def registry():
    return read(HERE/"REGISTRATION.json")["originals"]

def science_limits():
    return dict(cpu=7600,wall=10640,read=2*GIB,write=256*MIB,raw=64*MIB,
                memory=2*GIB,attempts=100_000_000,events=19_000_000_000)

def fixture_limits(operand):
    return dict(cpu=60,wall=90,read=GIB,write=128*MIB,raw=4*MIB,
                memory=192*MIB if operand=="memory" else 2*GIB,
                attempts=1 if operand=="node-cap" else 4000,events=40_000_000)

def release_document():
    require(read(HERE/"QUALIFICATION.json")["status"]=="EXECUTED_PASS","QUALIFICATION_NOT_PASSED")
    require("D355_D1_EXECUTED_PASS" in (HERE/"ADMISSION.md").read_text(encoding="utf-8"),
            "NO_EXECUTED_ADMISSION")
    return {"task":"D355","identity":ACCEPTANCE,"initial_jobs":6,
            "bindings":{name:sha(HERE/name) for name in ADMISSION}}

def check_release(digest):
    require(type(digest) is str and (HERE/"RELEASE.json").is_file()
            and sha(HERE/"RELEASE.json")==digest and read(HERE/"RELEASE.json")==release_document(),
            "NO_CURRENT_D355_ADMISSION")

def validate_config(config):
    require(type(config) is dict and set(config)=={"id","mode","operand","freeze","release","limits"},
            "BAD_CONFIG")
    require(type(config["limits"]) is dict and all(type(x) is int for x in config["limits"].values()),
            "NONINTEGER_CONFIGURATION_LIMIT")
    mode,operand=config["mode"],config["operand"]
    require(type(operand) is str and mode in {"fixture","science"},"BAD_MODE")
    require(config["freeze"]==sha(HERE/"SOURCE_FREEZE.json"),"CONFIG_FREEZE_MISMATCH")
    if mode=="fixture":
        require(operand in fixture_specs() and config["id"]=="qual-"+operand and config["release"] is None
                and config["limits"]==fixture_limits(operand),"FIXTURE_SCOPE")
    else:
        check_release(config["release"])
        require(operand in {r["id"] for r in registry()} and config["id"]=="science-"+operand
                and config["limits"]==science_limits(),"SCIENCE_SCOPE")
    return mode

def allows_u(logs, completed):
    return (len(logs)==len(completed) and all(
        type(r) is dict and r.get("log_id")==l["id"] and r.get("status") in STATUSES
        and r.get("exhausted") is True and r.get("E") is False and r.get("liftable") is None
        and ((r.get("status")=="ALL_NONLIFTABLE" and r.get("B") is True
              and type(r.get("nonliftable")) is dict
              and r["nonliftable"].get("lift") is None
              and r["nonliftable"].get("exhausted_holes") is True)
             or (r.get("status")=="NO_GRACEFUL_SOURCE" and r.get("B") is False
                 and type(r.get("source_count")) is int and r["source_count"]==0
                 and r.get("first") is None and r.get("nonliftable") is None))
        for l,r in zip(logs,completed)))

def admit_kernel(context,operation,graph,log,labels,placement=None):
    require(type(context) is dict and set(context)=={"configuration","out","plan","plan_sha256","completed"},
            "NO_WORKER_ADMISSION_CONTEXT")
    require(type(context["out"]) is str and type(context["plan"]) is str,"BAD_WORKER_PATH")
    cfg=context["configuration"]
    mode=validate_config(cfg)
    out,plan=Path(context["out"]),Path(context["plan"])
    require(out==SCRATCH/cfg["id"] and plan==SCRATCH/(cfg["id"]+".json") and
            out.resolve()==out and plan.resolve()==plan and sha(plan)==context["plan_sha256"]
            and read(plan)==cfg,"WORKER_PLAN_CUSTODY")
    state={"pid":os.getpid(),"config_sha256":context["plan_sha256"],"python":sys.executable}
    require(read(out/"ready.json")==state and read(out/"go.json")==state,"ACTUAL_READY_GO_REQUIRED")
    if mode=="fixture":
        f=fixture_specs()[cfg["operand"]]
        require(graph==f.get("graph"),"FIXTURE_OPERAND_OR_TOPOLOGY")
        if operation=="sources":
            require(f["operation"]=="tiny_sources" and 1<=len(graph["vertices"])<=3 and
                    log is None and labels is None and placement is None,"FIXTURE_OPERATION")
        elif operation=="fixed":
            require(cfg["operand"]=="oracle" and len(f["log"]["retained"]["vertices"])<=3
                    and log==f["log"] and labels==f["labels"] and placement is None,"FIXTURE_OPERATION")
        elif operation=="one_fixed":
            require(f["operation"]=="fixed_map" and log==f["log"] and labels==f["labels"]
                    and placement==named_placement(f),"FIXTURE_OPERATION")
        else:
            raise ValueError("FIXTURE_OPERATION")
        return mode
    row=next(r for r in registry() if r["id"]==cfg["operand"])
    require(graph==row["original"] and labels is None and placement is None,"SCIENCE_NAMED_ORIGINAL_CHANGED")
    if operation=="log":
        require(type(log) is dict and any(log==d for d in row["logs"]),"SCIENCE_NAMED_DELETION_CHANGED")
    elif operation=="ordinary":
        require(log is None and allows_u(row["logs"],context["completed"]),"CONDITIONAL_U_DENIED")
    else:
        raise ValueError("SCIENCE_OPERATION")
    return mode

def named_placement(f):
    labels=f["explicit_order"]
    if labels is None:
        return None
    names=sorted(f["log"]["removed"])
    return (tuple(f["explicit_cuts"]),tuple(names[i] for i in sorted(range(len(names)),key=labels.__getitem__)))
