"""Exact stdin controller, freeze, readiness and one D361 Discovery release."""

from pathlib import Path
import shutil
import sys

HERE = (Path.cwd() / "evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION").resolve()
sys.path.insert(0, str(HERE))
import guard361 as gate
from fiber import read, require, save, sha, verifier
import driver361
import worker361
import coef357
import pool357


def require_stdin():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize and getattr(sys.modules["__main__"], "__file__", None) == "<stdin>"
            and HERE == gate.HERE, "WRONG_STDIN_SCOPE")


def freeze():
    require(not gate.SCRATCH.exists() and not (HERE / "SOURCE_FREEZE.json").exists(), "NONEXCLUSIVE_FREEZE")
    require(gate.SCRATCH.resolve() == gate.SCRATCH, "UNBOUND_SCRATCH_PARENT")
    require(shutil.disk_usage(HERE).free >= gate.FLOOR + gate.GIB, "DISK_FLOOR_HEADROOM")
    gate.zip_control()
    gate.native.bindings()
    verifier()
    gate.verify_local_import_paths()
    old_path = gate.PREVIOUS / "SOURCE_FREEZE.json"
    require(sha(old_path) == gate.PREVIOUS_FREEZE_SHA, "PREDECESSOR_FREEZE_CHANGED")
    previous = read(old_path)
    require(previous["python"] == sys.executable and previous["version"] == sys.version,
            "PREDECESSOR_RUNTIME_CHANGED")
    dependencies = {str(path): sha(path) for path in sorted(gate.dependency_paths())}
    require(dependencies == previous["dependencies"], "NATIVE_OR_INHERITED_KERNEL_DEPENDENCY_CHANGED")
    interpreter = Path(sys.executable).parent
    retained = {p: d for p, d in previous["runtime"].items() if Path(p).is_relative_to(interpreter)}
    require(all(Path(p).is_file() and sha(Path(p)) == d for p, d in retained.items()), "RUNTIME_CHANGED")
    extras = {p for p in gate.observed_paths() if Path(p).is_relative_to(interpreter)}
    runtime = retained | {p: sha(Path(p)) for p in sorted(extras)}
    allowed = set(runtime) | set(dependencies) | {str(HERE / n) for n in gate.SOURCES}
    require(gate.observed_paths() <= allowed, "UNBOUND_FREEZE_IMPORTS")
    data = {"acceptance": gate.ACCEPTANCE, "python": sys.executable, "version": sys.version,
            "scratch": str(gate.SCRATCH), "sources": {p: sha(HERE / p) for p in gate.SOURCES},
            "inputs": {p: sha(HERE / p) for p in gate.INPUTS},
            "dependencies": dependencies, "runtime": runtime}
    save(HERE / "SOURCE_FREEZE.json", data)
    gate.SCRATCH.mkdir(exist_ok=False)
    gate.runtime_gate()
    print("frozen", sha(HERE / "SOURCE_FREEZE.json"), flush=True)


def issue():
    gate.runtime_gate()
    receipt = gate.SCRATCH / "QUALIFICATION.json"
    require(receipt.is_file() and sha(HERE / "QUALIFICATION.json") == sha(receipt),
            "NO_MATCHING_EXECUTED_NATIVE_QUALIFICATION")
    report = read(receipt)
    specs = gate.fixture_specs()
    require(report["status"] == "EXECUTED_PASS"
            and list(report["fixtures"]) == list(specs)
            and [job["id"] for job in report["jobs"]] == ["qual-" + name for name in specs],
            "INCOMPLETE_QUALIFICATION_RECEIPT")
    require(all(report["fixtures"][name]["status"] == spec["expected"] ==
                driver361.FIXTURE_OUTCOMES.get(name, "PASS") for name, spec in specs.items())
            and all(job.get("termination") == driver361.NATIVE_FIXTURE_STOPS.get(job["id"].removeprefix("qual-"))
                    for job in report["jobs"]), "UNRESOLVED_QUALIFICATION_TERMINATION")
    require(report["io_regression"]["fixed_parser_control"]["status"] == "PASS",
            "MISSING_EXECUTED_CONTROLLER_PARSER_CONTROL")
    require(specs["prefix-order"]["operation"] == "prefix-order"
            and report["fixtures"]["prefix-order"]["status"] == "PASS",
            "MISSING_EXECUTED_D361_PREFIX_CONTROL")
    phase = next(job for job in report["jobs"] if job["id"] == "qual-phase-gate")
    review = phase["phase_review"]
    require(specs["phase-gate"]["operation"] == "phase-gate"
            and report["fixtures"]["phase-gate"].get("phase_gate_fixture") is True
            and review["rows"] == 6 and review["status"] == "VERIFIED"
            and type(review["events"]) is int and review["events"] > 0
            and phase["phase_b_release"]["ready"]["literal_checks"] == 4
            and phase["trace_audit"]["summary"] == {"phase_gate_fixture": True},
            "MISSING_EXECUTED_D361_HELD_PHASE_CONTROL")
    save(HERE / "RELEASE.json", gate.release_document())
    print("release", sha(HERE / "RELEASE.json"), flush=True)


if __name__ == "__main__":
    require_stdin()
    args = sys.argv[1:]
    if args == ["freeze"]:
        freeze()
    elif args == ["issue"]:
        issue()
    elif args in (["fixtures"], ["discovery"]):
        driver361.main(args[0])
    else:
        raise ValueError("NO_REGISTERED_ENTRY")
