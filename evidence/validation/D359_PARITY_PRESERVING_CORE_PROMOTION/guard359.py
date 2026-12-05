"""Identity, frozen scope and admission for the bounded D359 comparison."""

from io import BytesIO
import os
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent / "D358_ALGEBRAIC_CERTIFICATE_SELECTION"
KERNELS = HERE.parent / "D357_ALGEBRAIC_QUOTA_NONVANISHING"
NATIVE = HERE.parent / "D337_CORE_FIBER_REPAIR"
IPC = HERE.parent / "D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE" / "RECOVERY_2"
sys.path[:0] = [str(HERE), str(KERNELS), str(NATIVE), str(IPC)]

from fiber import read, require, sha
import ipc350
import native

ACCEPTANCE = "08e5f5e511e7f2c6ea1dfb153398727cdf30ae11"
PREVIOUS_FREEZE_SHA = "f3e197c553ea4c2a7822e70acb4325f4698a8f70182dae854ec57a58968e327b"
GIB, MIB = 1 << 30, 1 << 20
FLOOR = 16 * GIB
SCRATCH = ROOT / "runs" / "d359-20261205-r3"
PRIOR_SCRATCH = ROOT / "runs" / "d359-20261205-r2"
RECOVERY_APPROVAL = "RECOVERY_R3_APPROVAL.md"
SOURCES = ("guard359.py", "promotion359.py", "worker359.py", "driver359.py", "entry359.py", "archive359.py")
INHERITED_KERNELS = ("coef357.py", "pool357.py")
INPUTS = ("REGISTRATION.json", "ISSUED_ROSTER.json", "ISSUED_PACKET.md",
          "FIXTURES.json", "EXECUTION_ALLOWLIST.md")
ADMISSION = ("SOURCE_FREEZE.json", *INPUTS, "QUALIFICATION.json",
             "MATH_REVIEW.md", "IMPLEMENTATION_REVIEW.md", "ADMISSION.md", RECOVERY_APPROVAL)
CASE_IDS = tuple(f"case-{i:02d}" for i in range(1, 7))
ALLOCATION_SCHEDULE = {case: ("rerun-01" if i == 1 else f"initial-{i:02d}")
                       for i, case in enumerate(CASE_IDS, 1)}
PRIOR_RELEASE_SHA = "78f36c24d0b8664fcbcb0b00857569b4461dacf5b9495b6c756996a5234a127b"
PRIOR_FREEZE_SHA = "586ddedb029c4fccda673073bc590f4198cf3dfa75809bb3e23d70035c976f82"
INVALIDATED_JOB = "science-case-01"
INVALIDATION_ERROR = "ValueError('D359_WRONG_REPEATED_CORE_DISPOSITION')"
PRIOR_RUN_FILES = {
    "DISCOVERY_START.json": "c9f1259e2b3c56dc81e4865a11294ede199e0761afc1ce6d8d50e311acf4ee6d",
    "DISCOVERY_RESULT.json": "99b0b3cdf11a80bcf25708f7ea5c646f37102b99733e2f429e43b79b69fe5de9",
    INVALIDATED_JOB + ".json": "14ee89e12b03b1b86005ab9218b299383d8a5bea4fc986ae4024c8af315a6946",
    INVALIDATED_JOB + "-DISPOSITION.json": "8e0dd0eafbf9c18da22c191f9c0440d4ed8b7777d5aedc0f92dfe1e6bae274c4",
    INVALIDATED_JOB + "/receipt.json": "bb3f7d787acc7dbf4266606d2c9346fbce60c7b1bdd92fd38522fe8174037064",
    INVALIDATED_JOB + "/result.json": "509d30055a22cdeaa6086e9911bc1714aa06edee7694fec552202e37f20be748",
    INVALIDATED_JOB + "/trace.jsonl": "c1232c9e50549d66ae402020780980b02363aaa011e62315d8ce8dec2eff422c",
    INVALIDATED_JOB + "/terminal_rejection.json": "7034a97081f86af462c62d7a1f3678fe04d779893049b71f950f72fa2eb9e463",
}


def dependency_paths():
    return {Path(native.__file__).resolve(), Path(ipc350.__file__).resolve(),
            Path(sys.modules["fiber"].__file__).resolve(), native.LEGACY,
            native.BINDING, ROOT / "lcl" / "verify.py",
            *(KERNELS / name for name in INHERITED_KERNELS)}


def observed_paths():
    return {str(Path(path).resolve()) for module in tuple(sys.modules.values())
            for path in (getattr(module, "__file__", None), getattr(module, "__cached__", None))
            if path and Path(path).is_file()}


def verify_local_import_paths():
    require(not any((p / "__pycache__").exists() for p in (HERE, KERNELS, NATIVE, IPC)),
            "UNBOUND_LOCAL_BYTECODE")
    for file in INHERITED_KERNELS:
        module = sys.modules.get(Path(file).stem)
        if module is not None:
            require(Path(module.__file__).resolve() == KERNELS / file, "WRONG_INHERITED_KERNEL")


def zip_control():
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        archive.writestr("control.txt", b"D359")
    buffer.seek(0)
    with ZipFile(buffer) as archive:
        require(archive.read("control.txt") == b"D359", "ZIP_CODEC_NOT_BOUND")


def runtime_gate():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "UNVERIFIED_PYTHON_FLAGS")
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
    verify_local_import_paths()
    allowed = set(frozen["dependencies"]) | set(frozen["runtime"]) | {str(HERE / p) for p in SOURCES}
    require(observed_paths() <= allowed, "UNBOUND_IMPORT_CLOSURE")
    require(SCRATCH.is_dir() and SCRATCH.resolve() == SCRATCH, "UNBOUND_SCRATCH")
    return frozen


def fixture_specs():
    return read(HERE / "FIXTURES.json")["fixtures"]


def registry():
    document = read(HERE / "REGISTRATION.json")
    rows = document["originals"]
    require(document["task"] == "D359" and tuple(row["id"] for row in rows) == CASE_IDS,
            "WRONG_FROZEN_SCIENCE_ROSTER")
    return rows


def science_limits():
    return dict(cpu=3600, wall=5400, read=8 * GIB, write=2 * GIB, raw=512 * MIB,
                memory=2 * GIB, attempts=3_000_000_000, events=4_000_000_000_000)


def fixture_limits(operand):
    return dict(cpu=60, wall=90, read=GIB, write=128 * MIB, raw=4 * MIB,
                memory=192 * MIB if operand == "memory" else 2 * GIB,
                attempts=1 if operand == "node-cap" else 4000, events=40_000_000)


def recovery_binding():
    require(PRIOR_SCRATCH.is_dir() and PRIOR_SCRATCH.resolve() == PRIOR_SCRATCH,
            "UNBOUND_D359_PRIOR_SCRATCH")
    for name, digest in PRIOR_RUN_FILES.items():
        path = PRIOR_SCRATCH / name
        require(path.resolve() == path and path.is_file() and sha(path) == digest,
                "D359_PRIOR_CUSTODY_CHANGED " + name)
    prior_release = HERE / "prior" / "r2" / "RELEASE.json"
    prior_freeze = prior_release.with_name("SOURCE_FREEZE.json")
    require(sha(prior_release) == PRIOR_RELEASE_SHA and sha(prior_freeze) == PRIOR_FREEZE_SHA,
            "D359_PRIOR_RELEASE_OR_FREEZE_CHANGED")
    old_freeze = read(prior_freeze)
    require(all(sha(HERE / name) == old_freeze["inputs"][name]
                for name in ("REGISTRATION.json", "ISSUED_ROSTER.json", "ISSUED_PACKET.md")),
            "D359_RECOVERY_QUESTION_CHANGED")
    started = read(PRIOR_SCRATCH / "DISCOVERY_START.json")
    terminal = read(PRIOR_SCRATCH / "DISCOVERY_RESULT.json")
    prior_plan = read(PRIOR_SCRATCH / (INVALIDATED_JOB + ".json"))
    job = read(PRIOR_SCRATCH / INVALIDATED_JOB / "receipt.json")
    disposition = read(PRIOR_SCRATCH / (INVALIDATED_JOB + "-DISPOSITION.json"))
    require(read(prior_release)["initial_jobs"] == len(CASE_IDS)
            and started["originals"] == list(CASE_IDS)
            and started["release"] == terminal["release"] == prior_plan["release"] == PRIOR_RELEASE_SHA
            and prior_plan["operand"] == CASE_IDS[0] and prior_plan["id"] == INVALIDATED_JOB
            and prior_plan["freeze"] == PRIOR_FREEZE_SHA and prior_plan["limits"] == science_limits()
            and terminal["booked"] == [INVALIDATED_JOB] and terminal["unvisited"] == list(CASE_IDS[1:])
            and terminal["qualifying_reruns"] == 0 and terminal["uncertain_booked"] == []
            and terminal["jobs"] == [job] and terminal["rows"] == [disposition]
            and job["id"] == INVALIDATED_JOB and job["config_sha256"] == PRIOR_RUN_FILES[INVALIDATED_JOB + ".json"]
            and job["drain"]["pids"] == [] and job["drain"]["job"]["active"] == 0
            and job["counter_basis"] == "UNSEALED_ALLOCATION" and job["terminal_rejection"] == INVALIDATION_ERROR
            and disposition["original"] == CASE_IDS[0] and disposition["job"] == INVALIDATED_JOB
            and disposition["result"] == {"status": "INCOMPLETE_UNSEALED", "reason": INVALIDATION_ERROR},
            "D359_INVALIDATED_JOB_OR_UNVISITED_PREFIX_CHANGED")
    require(not any(path.name.startswith("science-") and path.name not in {
                    INVALIDATED_JOB, INVALIDATED_JOB + ".json", INVALIDATED_JOB + "-DISPOSITION.json"}
                    for path in PRIOR_SCRATCH.iterdir()), "D359_UNEXPECTED_PRIOR_SCIENCE_RELEASE")
    return {"scratch": str(PRIOR_SCRATCH), "release_sha256": PRIOR_RELEASE_SHA,
            "freeze_sha256": PRIOR_FREEZE_SHA, "retained_sha256": PRIOR_RUN_FILES,
            "original": CASE_IDS[0], "job": INVALIDATED_JOB,
            "prior_allocation": "initial-01", "replacement_allocation": ALLOCATION_SCHEDULE[CASE_IDS[0]],
            "full_individual_charge": science_limits(),
            "separate_native_observation": {"outer": terminal["outer"],
                                            "outer_io": terminal["outer_aggregate_io"],
                                            "job_wall_seconds": job["wall_seconds"],
                                            "job_raw_before_receipt": job["raw_bytes_before_receipt"]}}


def release_document():
    require(read(HERE / "QUALIFICATION.json")["status"] == "EXECUTED_PASS", "QUALIFICATION_NOT_PASSED")
    admission = (HERE / "ADMISSION.md").read_text(encoding="utf-8").splitlines()
    require(admission and admission[-1] == "**D359_D1_EXECUTED_PASS.**", "NO_EXECUTED_ADMISSION")
    approval = HERE / RECOVERY_APPROVAL
    require(approval.is_file() and
            approval.read_text(encoding="utf-8").splitlines()[-1:] == ["**D359_RERUN_01_APPROVED.**"],
            "NO_D359_QUALIFYING_INVALIDATION_APPROVAL")
    return {"task": "D359", "identity": ACCEPTANCE, "initial_jobs": len(CASE_IDS)-1, "rerun_jobs": 1,
            "allocation_schedule": ALLOCATION_SCHEDULE, "recovery": recovery_binding(),
            "bindings": {name: sha(HERE / name) for name in ADMISSION}}


def check_release(digest):
    receipt = HERE / "RELEASE.json"
    require(type(digest) is str and receipt.is_file() and sha(receipt) == digest,
            "NO_CURRENT_D359_ADMISSION")
    recorded = read(receipt)
    require(recorded == release_document(), "NO_CURRENT_D359_ADMISSION")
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
        require(operation == "promotion-traversal" and operand == expected, "SCIENCE_NAMED_ORIGINAL_CHANGED")
    else:
        expected = fixture_specs()[cfg["operand"]]
        require(operation == expected["operation"] and operand == expected, "FIXTURE_OPERAND_OR_TOPOLOGY")
