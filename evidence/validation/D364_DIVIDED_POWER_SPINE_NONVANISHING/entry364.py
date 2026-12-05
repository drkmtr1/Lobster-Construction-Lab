"""Exact stdin entry for freeze, qualified fixture work and an admitted D364 launch."""

from pathlib import Path
import shutil
import sys

HERE = (Path.cwd() / "evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING").resolve()
sys.path.insert(0, str(HERE))
import guard364 as gate
from fiber import read, require, save, sha, verifier
import driver364
import worker364


def require_stdin():
    gate.check_flags()
    require(getattr(sys.modules["__main__"], "__file__", None) == "<stdin>" and HERE == gate.HERE
            and Path.cwd().resolve() == gate.ROOT, "WRONG_STDIN_SCOPE")


def freeze():
    require(not gate.SCRATCH.exists() and not (HERE/"SOURCE_FREEZE.json").exists(), "NONEXCLUSIVE_FREEZE")
    require(gate.SCRATCH.resolve() == gate.SCRATCH, "UNBOUND_SCRATCH_PARENT")
    require(shutil.disk_usage(HERE).free >= gate.FLOOR + gate.GIB, "DISK_FLOOR_HEADROOM")
    gate.zip_control()
    gate.native.bindings()
    verifier()
    gate.verify_local_import_paths()
    gate.fixture_specs()
    gate.registry()
    p = gate.PREVIOUS/"SOURCE_FREEZE.json"
    require(sha(p) == gate.PREVIOUS_FREEZE_SHA, "PREDECESSOR_FREEZE_CHANGED")
    previous = read(p)
    require(previous["python"] == sys.executable and previous["version"] == sys.version,
            "PREDECESSOR_RUNTIME_CHANGED")
    dependencies = {str(path): sha(path) for path in sorted(gate.dependency_paths())}
    require(all(previous["dependencies"].get(k) == v for k, v in dependencies.items()),
            "NATIVE_DEPENDENCY_CHANGED")
    interpreter = Path(sys.executable).parent
    retained = {p: d for p, d in previous["runtime"].items() if Path(p).is_relative_to(interpreter)}
    require(all(Path(p).is_file() and sha(Path(p)) == d for p, d in retained.items()), "RUNTIME_CHANGED")
    extras = {p for p in gate.observed_paths() if Path(p).is_relative_to(interpreter)}
    runtime = retained | {p: sha(Path(p)) for p in sorted(extras)}
    sources = {name: sha(HERE/name) for name in gate.SOURCES}
    inputs = {name: sha(HERE/name) for name in gate.INPUTS}
    allowed = set(runtime) | set(dependencies) | {str(HERE/name) for name in sources}
    require(gate.observed_paths() <= allowed, "UNBOUND_FREEZE_IMPORTS " + str(sorted(gate.observed_paths()-allowed)))
    save(HERE/"SOURCE_FREEZE.json", {"acceptance": gate.ACCEPTANCE,
          "python": sys.executable, "version": sys.version, "scratch": str(gate.SCRATCH),
          "sources": sources, "inputs": inputs, "dependencies": dependencies, "runtime": runtime})
    gate.SCRATCH.mkdir(exist_ok=False)
    gate.runtime_gate()
    print("frozen", sha(HERE/"SOURCE_FREEZE.json"), flush=True)


def issue():
    gate.runtime_gate()
    receipt = gate.SCRATCH/"QUALIFICATION.json"
    require(receipt.is_file() and sha(receipt) == sha(HERE/"QUALIFICATION.json"), "UNBOUND_EXECUTED_QUALIFICATION")
    actual = read(receipt)
    specs = gate.fixture_specs()
    require(actual["status"] == "EXECUTED_PASS" and list(actual["fixtures"]) == list(specs)
            and [row["id"] for row in actual["jobs"]] == ["qual-"+name for name in specs],
            "D364_INCOMPLETE_FIXTURE_MENU")
    for (name, spec), job in zip(specs.items(), actual["jobs"], strict=True):
        require(actual["fixtures"][name]["status"] == spec["expected"]
                and job["termination"] == driver364.STOP_OUTCOMES.get(name)
                and not job["observed_cap_violation"], "D364_FIXTURE_TERMINAL_MISMATCH " + name)
    require("qualified_native_io_telescope" in actual["observations"]
            and actual["observations"]["parser"]["partial_and_large_rejected"] is True,
            "D364_MISSING_FIXTURE_OBSERVATIONS")
    index = read(HERE/"QUALIFICATION_R1_RAW_INDEX.json")
    require(index["scratch"] == gate.SCRATCH.name and index["archives"], "D364_UNBOUND_FIXTURE_ARCHIVE")
    for item in index["archives"]:
        path = HERE / item["path"]
        require(path.parent == HERE and path.resolve() == path and path.stat().st_size == item["bytes"]
                and sha(path) == item["sha256"], "D364_QUALIFICATION_ARCHIVE_CHANGED")
    save(HERE/"RELEASE.json", gate.release_document())
    print("release", sha(HERE/"RELEASE.json"), flush=True)


if __name__ == "__main__":
    require_stdin()
    args = sys.argv[1:]
    if args == ["freeze"]:
        freeze()
    elif args == ["fixtures"]:
        driver364.main("fixtures")
    elif args == ["issue"]:
        issue()
    elif len(args) == 2 and args[0] == "discovery":
        driver364.main("discovery", args[1])
    else:
        raise ValueError("NO_REGISTERED_ENTRY")
