"""D354 project-local freeze, operand identity, and fail-closed search gate."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import json
import os
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NATIVE = HERE.parent / "D337_CORE_FIBER_REPAIR"
IPC = HERE.parent / "D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE" / "RECOVERY_2"
PREVIOUS=HERE.parent/"D353_LARGEST_SPECTRUM_CONTRACTION"
sys.path[:0] = [str(HERE), str(NATIVE), str(IPC), str(PREVIOUS)]
from fiber import read, require, sha
import native
import ipc350

ACCEPTANCE = "f527d0b15eb72a4a749363ee9007787f54723910"
GIB, MIB = 1 << 30, 1 << 20
FLOOR = 16 * GIB
SCRATCH = ROOT / "runs" / "d354-20261205T0745Z-r1"
SOURCES = ("guard354.py", "shell354.py", "pair354.py", "worker354.py", "driver354.py", "entry354.py")
INPUTS = ("REGISTRATION.json", "ISSUED_PROFILES.json", "FIXTURES.json", "EXECUTION_ALLOWLIST.md")
ADMISSION = ("SOURCE_FREEZE.json", "REGISTRATION.json", "FIXTURES.json", "ISSUED_PROFILES.json", "EXECUTION_ALLOWLIST.md",
             "QUALIFICATION.json", "MATH_REVIEW.md", "IMPLEMENTATION_REVIEW.md", "ADMISSION.md")
MODES = {"fixture", "science"}

def dependency_paths():
    return {Path(native.__file__).resolve(), Path(ipc350.__file__).resolve(),
            Path(sys.modules["fiber"].__file__).resolve(), native.LEGACY,
            native.BINDING, ROOT / "lcl" / "verify.py", PREVIOUS / "shell353.py"}

def observed_paths():
    return {str(Path(p).resolve()) for module in tuple(sys.modules.values())
            for p in (getattr(module,"__file__",None),getattr(module,"__cached__",None))
            if p and Path(p).is_file()}

def zip_control():
    body = BytesIO()
    with ZipFile(body, "w") as archive:
        archive.writestr("control.txt", b"D354")
    body.seek(0)
    with ZipFile(body) as archive:
        require(archive.read("control.txt") == b"D354", "ZIP_CODEC")

def runtime_gate():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize, "UNVERIFIED_PYTHON_FLAGS")
    zip_control()
    frozen = read(HERE / "SOURCE_FREEZE.json")
    require(frozen["acceptance"] == ACCEPTANCE and frozen["python"] == sys.executable
            and frozen["version"] == sys.version and frozen["scratch"] == str(SCRATCH),
            "STALE_RUNTIME_OR_SCRATCH")
    require(set(frozen["sources"]) == set(SOURCES) and set(frozen["inputs"]) == set(INPUTS)
            and set(frozen["dependencies"]) == {str(p) for p in dependency_paths()},
            "STALE_SOURCE_INVENTORY")
    for area in ("sources", "inputs", "dependencies", "runtime"):
        for name, digest in frozen[area].items():
            p = (HERE / name).resolve()
            require(p.is_file() and sha(p) == digest, "STALE_" + area.upper() + " " + name)
    require(not any((p / "__pycache__").exists() for p in (HERE,NATIVE,IPC,PREVIOUS)),
            "UNBOUND_LOCAL_BYTECODE")
    allowed = set(frozen["dependencies"]) | set(frozen["runtime"]) | {str(HERE/n) for n in SOURCES}
    require(observed_paths() <= allowed, "UNBOUND_IMPORT_CLOSURE")
    require(SCRATCH.is_dir() and SCRATCH.resolve() == SCRATCH, "UNBOUND_SCRATCH")
    return frozen

def fixture_specs():
    return read(HERE / "FIXTURES.json")["fixtures"]

def registry():
    return read(HERE / "REGISTRATION.json")["originals"]

def science_limits():
    return dict(cpu=5100,wall=7140,read=2*GIB,write=256*MIB,raw=64*MIB,
                memory=2*GIB,attempts=340_000_000,events=129_000_000_000)

def fixture_limits(fixture):
    return dict(cpu=60,wall=90,read=GIB,write=128*MIB,raw=4*MIB,
                memory=192*MIB if fixture=="memory" else 2*GIB,
                attempts=1 if fixture=="node-cap" else 4000,events=40_000_000)

def release_document():
    require(read(HERE / "QUALIFICATION.json")["status"]=="EXECUTED_PASS", "QUALIFICATION_NOT_PASSED")
    notes=(HERE/"ADMISSION.md").read_text(encoding="utf-8")
    require("D354_D1_EXECUTED_PASS" in notes,"NO_EXECUTED_ADMISSION")
    return {"task":"D354","identity":ACCEPTANCE,"initial_jobs":6,
            "bindings":{name:sha(HERE/name) for name in ADMISSION}}

def check_release(digest):
    require(type(digest) is str and (HERE/"RELEASE.json").is_file() and
            sha(HERE/"RELEASE.json")==digest and read(HERE/"RELEASE.json")==release_document(),
            "NO_CURRENT_D354_ADMISSION")

def validate_config(config):
    require(type(config) is dict and set(config)=={"id","mode","operand","freeze","release","limits"},
            "BAD_CONFIG")
    require(type(config["limits"]) is dict and all(type(v) is int for v in config["limits"].values()),
            "NONINTEGER_CONFIGURATION_LIMIT")
    mode,operand=config["mode"],config["operand"]
    require(type(operand) is str and mode in MODES, "BAD_MODE")
    require(config["freeze"]==sha(HERE/"SOURCE_FREEZE.json"),"CONFIG_FREEZE_MISMATCH")
    if mode=="fixture":
        require(operand in fixture_specs() and config["id"]=="qual-"+operand and
                config["release"] is None and config["limits"]==fixture_limits(operand),"FIXTURE_SCOPE")
    else:
        check_release(config["release"])
        require(operand in {row["id"] for row in registry()} and config["id"]=="science-"+operand
                and config["limits"]==science_limits(), "SCIENCE_SCOPE")
    return mode

def admit_search(graph, context):
    """Require the exact sealed local worker binding before entering candidate traversal."""
    require(type(context) is dict and set(context)=={"configuration","out","plan","plan_sha256"},
            "NO_WORKER_ADMISSION_CONTEXT")
    if type(context["out"]) is not str or type(context["plan"]) is not str:
        raise ValueError("BAD_WORKER_PATH")
    config=context["configuration"]
    mode=validate_config(config)
    out,plan=Path(context["out"]),Path(context["plan"])
    require(out == SCRATCH/config["id"] and plan == SCRATCH/(config["id"]+".json") and
            out.resolve()==out and plan.resolve()==plan and sha(plan)==context["plan_sha256"] and
            read(plan)==config,"WORKER_PLAN_CUSTODY")
    state={"pid":os.getpid(),"config_sha256":context["plan_sha256"],"python":sys.executable}
    require(read(out/"ready.json")==state and read(out/"go.json")==state,"ACTUAL_READY_GO_REQUIRED")
    if mode=="fixture":
        row=fixture_specs()[config["operand"]]
        require(row["operation"]=="tiny_search" and graph==row["graph"] and
                1<=len(graph["vertices"])<=3,"FIXTURE_OPERAND_OR_TOPOLOGY")
    else:
        row=next(z for z in registry() if z["id"]==config["operand"])
        require(graph==row["original"],"SCIENCE_NAMED_ORIGINAL_CHANGED")
    return mode
