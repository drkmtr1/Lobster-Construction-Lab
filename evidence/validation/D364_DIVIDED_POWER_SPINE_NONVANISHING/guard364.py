"""Identity and finite-scope gates for the D364 attributed campaign."""

from io import BytesIO
import os
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent / "D361_AFFINE_BOUNDARY_MATCHING_SELECTION"
NATIVE = HERE.parent / "D337_CORE_FIBER_REPAIR"
IPC = HERE.parent / "D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE" / "RECOVERY_2"
sys.path[:0] = [str(HERE), str(NATIVE), str(IPC)]

from fiber import read, require, sha
import ipc350
import native

ACCEPTANCE = "fb605c4eeecbd9c5d7c218d28cfc95f7e867c551"
PREVIOUS_FREEZE_SHA = "0683895bcf6a9e9fa55bee508a34658ec61ca823c7977ad92b6b092b167f44c4"
GIB, MIB = 1 << 30, 1 << 20
FLOOR = 16 * GIB
SCRATCH = ROOT / "runs" / "d364-20261205-r1"
SOURCES = ("guard364.py", "worker364.py", "driver364.py", "entry364.py", "archive364.py",
           "kernel364.py", "compare364.py", "controls364.py", "structure364.py")
INPUTS = ("ISSUED_PACKET.md", "ISSUED_ROSTER.json", "STRUCTURE_ALLOWLIST.md", "REGISTRATION.json",
          "FIXTURES.json", "EXECUTION_ALLOWLIST.md")
ADMISSION = ("SOURCE_FREEZE.json", *INPUTS, "QUALIFICATION.json", "QUALIFICATION_R1_RAW_INDEX.json", "MATH_REVIEW.md",
             "IMPLEMENTATION_REVIEW.md", "ADMISSION.md")
CASE_IDS = tuple(f"case-{i:02d}" for i in range(1, 5))
CASE_PINS = (10, 90, 110, 720)
CASE_PLACEMENTS = (2520, 15120, 90720, 45360)
NATIVE_FIXTURES = {
    "node-cap": "INCOMPLETE",
    "state-cap": "INCOMPLETE",
    "interrupt": "INCOMPLETE",
    "wall": "INCOMPLETE",
    "memory": "PASS",
    "ipc": "PASS",
    "scope": "PASS",
    "identity": "PASS",
    "accounting": "PASS",
}


def dependency_paths():
    return {Path(native.__file__).resolve(), Path(ipc350.__file__).resolve(),
            Path(sys.modules["fiber"].__file__).resolve(), native.LEGACY, native.BINDING,
            ROOT / "lcl" / "verify.py"}


def observed_paths():
    observed = set()
    for module in tuple(sys.modules.values()):
        for path in (getattr(module, "__file__", None), getattr(module, "__cached__", None)):
            if path and Path(path).is_file():
                observed.add(str(Path(path).resolve()))
    return observed


def verify_local_import_paths():
    require(not any((folder / "__pycache__").exists() for folder in (HERE, NATIVE, IPC)),
            "UNBOUND_LOCAL_BYTECODE")


def zip_control():
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        archive.writestr("control.txt", b"D364")
    buffer.seek(0)
    with ZipFile(buffer) as archive:
        require(archive.read("control.txt") == b"D364", "ZIP_CODEC_NOT_BOUND")


def check_flags():
    require(os.name == "nt" and sys.flags.isolated and sys.flags.no_site
            and sys.flags.dont_write_bytecode and not sys.flags.optimize, "UNVERIFIED_PYTHON_FLAGS")


def runtime_gate():
    check_flags()
    zip_control()
    freeze = read(HERE / "SOURCE_FREEZE.json")
    require(freeze["acceptance"] == ACCEPTANCE and freeze["python"] == sys.executable
            and freeze["version"] == sys.version and freeze["scratch"] == str(SCRATCH),
            "STALE_RUNTIME_OR_SCRATCH")
    require(set(freeze["sources"]) == set(SOURCES) and set(freeze["inputs"]) == set(INPUTS)
            and set(freeze["dependencies"]) == {str(p) for p in dependency_paths()},
            "STALE_SOURCE_INVENTORY")
    for area in ("sources", "inputs", "dependencies", "runtime"):
        for name, digest in freeze[area].items():
            p = (HERE / name).resolve()
            require(p.is_file() and sha(p) == digest, "STALE_" + area.upper() + " " + name)
    verify_local_import_paths()
    allowed = set(freeze["dependencies"]) | set(freeze["runtime"]) | {str(HERE / p) for p in SOURCES}
    require(observed_paths() <= allowed, "UNBOUND_IMPORT_CLOSURE " + str(sorted(observed_paths()-allowed)))
    require(SCRATCH.is_dir() and SCRATCH.resolve() == SCRATCH, "UNBOUND_SCRATCH")
    return freeze


def fixture_specs():
    specs = read(HERE / "FIXTURES.json")["fixtures"]
    require(type(specs) is dict and set(NATIVE_FIXTURES) <= specs.keys()
            and any(row["operation"] == "math" for row in specs.values()),
            "D364_FIXTURE_MENU")
    for key, row in specs.items():
        require(type(key) is str and 0 < len(key) <= 48 and key.isascii()
                and key.replace("-", "").isalnum(), "D364_FIXTURE_ID")
        if key in NATIVE_FIXTURES:
            require(row["operation"] == key and row["expected"] == NATIVE_FIXTURES[key],
                    "D364_NATIVE_FIXTURE_SCOPE")
        else:
            require(row["operation"] == "math" and row["expected"] == "PASS",
                    "D364_MATH_FIXTURE_SCOPE")
    return specs


def registry():
    document = read(HERE / "REGISTRATION.json")
    rows = document["originals"]
    require(document["task"] == "D364" and tuple(row["id"] for row in rows) == CASE_IDS
            and tuple(row["pins"] for row in rows) == CASE_PINS
            and tuple(row["placements"] for row in rows) == CASE_PLACEMENTS, "WRONG_FROZEN_SCIENCE_ROSTER")
    return rows


def science_limits():
    return dict(cpu=7200, wall=10800, read=8 * GIB, write=2 * GIB, raw=256 * MIB,
                memory=2 * GIB, attempts=10_000_000_000, events=12_000_000_000_000,
                states=1_048_576)


def fixture_limits(operand):
    return dict(cpu=60, wall=90, read=GIB, write=128 * MIB, raw=4 * MIB,
                memory=192 * MIB if operand == "memory" else 2 * GIB,
                attempts=1 if operand == "node-cap" else 1_000_000, events=400_000_000,
                states=1 if operand == "state-cap" else 1_048_576)


def release_document():
    require(read(HERE / "QUALIFICATION.json")["status"] == "EXECUTED_PASS", "QUALIFICATION_NOT_PASSED")
    admission = (HERE / "ADMISSION.md").read_text(encoding="utf-8").splitlines()
    require(admission[-1:] == ["**D364_D1_EXECUTED_PASS.**"], "NO_EXECUTED_ADMISSION")
    return {"task": "D364", "identity": ACCEPTANCE, "initial_jobs": len(CASE_IDS),
            "bindings": {name: sha(HERE / name) for name in ADMISSION}}


def check_release(digest):
    receipt = HERE / "RELEASE.json"
    require(type(digest) is str and receipt.is_file() and sha(receipt) == digest,
            "NO_CURRENT_D364_ADMISSION")
    recorded = read(receipt)
    require(recorded == release_document(), "NO_CURRENT_D364_ADMISSION")
    return recorded


def validate_config(config):
    require(type(config) is dict and set(config) == {"id", "mode", "operand", "freeze", "release", "limits"},
            "BAD_CONFIG")
    require(type(config["limits"]) is dict and all(type(n) is int for n in config["limits"].values()),
            "NONINTEGER_CONFIGURATION_LIMIT")
    mode, operand = config["mode"], config["operand"]
    require(type(operand) is str and mode in {"fixture", "science"}, "BAD_MODE")
    require(config["freeze"] == sha(HERE / "SOURCE_FREEZE.json"), "CONFIG_FREEZE_MISMATCH")
    if mode == "fixture":
        require(operand in fixture_specs() and config["id"] == "qual-" + operand
                and config["release"] is None and config["limits"] == fixture_limits(operand), "FIXTURE_SCOPE")
    else:
        check_release(config["release"])
        require(operand in CASE_IDS and config["id"] == "science-" + operand
                and config["limits"] == science_limits(), "SCIENCE_SCOPE")
    return mode


def admit(ctx, operation, operand):
    require(type(ctx) is dict and set(ctx) == {"configuration", "out", "plan", "plan_sha256"},
            "NO_WORKER_ADMISSION_CONTEXT")
    cfg = ctx["configuration"]
    mode = validate_config(cfg)
    out, plan = Path(ctx["out"]), Path(ctx["plan"])
    require(out == SCRATCH / cfg["id"] and plan == SCRATCH / (cfg["id"] + ".json")
            and out.resolve() == out and plan.resolve() == plan and sha(plan) == ctx["plan_sha256"]
            and read(plan) == cfg, "WORKER_PLAN_CUSTODY")
    state = {"pid": os.getpid(), "config_sha256": ctx["plan_sha256"], "python": sys.executable}
    require(read(out / "ready.json") == state and read(out / "go.json") == state, "ACTUAL_READY_GO_REQUIRED")
    if mode == "science":
        expected = next(row for row in registry() if row["id"] == cfg["operand"])
        require(operation == "spine-projection" and operand == expected, "SCIENCE_NAMED_ORIGINAL_CHANGED")
    else:
        expected = fixture_specs()[cfg["operand"]]
        require(operation == expected["operation"] and operand == expected, "FIXTURE_OPERAND_OR_TOPOLOGY")
