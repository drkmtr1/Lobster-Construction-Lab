"""Run a single admitted D436 roster through the accepted native supervisor."""
import argparse
from dataclasses import asdict
from importlib import import_module
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import research_execution as native
from tools.qualification_applicability import capture_execution_identity
from tools.d405_run import host_memory

MIB = 1 << 20
GIB = 1 << 30
SCIENTIFIC = {"primitives": 6_000_000_000, "states": 120_000_000, "frames": 3600}
CONTROLLER = {"primitives": 500_000_000, "states": 5_000_000}
RECOVERY = ROOT / "runs/d436-movable-r1-a936"
SOURCES = (
    "tools/d436_run.py", "tools/d436_worker.py", "tools/d436_selector.py",
    "tools/research_execution.py", "tools/workflow_worker_bootstrap.py",
    "tools/d403_run.py", "tools/d403_signed.py", "tools/d405_run.py",
    "tools/v5_native.py", "tools/qualification_applicability.py", "lcl/__init__.py", "lcl/verify.py",
)
EVIDENCE = ROOT / "evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS"
MANDATORY = ("ISSUED_PACKET.txt", "FROZEN.json", "MATH_REVIEW.md",
             "READINESS.md", "NATIVE_CONTROLS.json", "ADMISSION.md")


def checkout():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    native.require(not git("--no-optional-locks", "status", "--porcelain"), "Dirty release checkout")
    native.require(git("worktree", "list", "--porcelain").count("worktree ") == 1,
                   "Multiple worktrees at release")
    return git("rev-parse", "HEAD")


def source_identities():
    # Initialize the exact legacy native import before capturing the controller's
    # import order. The worker still starts independently with -I -B -S.
    import_module("tools.d403_run")
    exe = Path(sys.executable).resolve()
    paths = [*(ROOT / p for p in SOURCES), exe]
    paths.extend(path for path in sorted(exe.parent.iterdir()) if path.is_file() and
                 path.suffix.lower() in {".py", ".pyc", ".pyd", ".dll", ".zip", "._pth"})
    for directory, children, names in os.walk(exe.parent / "Lib", followlinks=False):
        children[:] = sorted(name for name in children if name.casefold() != "site-packages")
        for name in sorted(names):
            path = Path(directory) / name
            if path.suffix.lower() in {".py", ".pyc", ".pyd", ".dll", ".zip"}:
                paths.append(path)
    return capture_execution_identity(files={str(path): path for path in paths},
                                      import_roots={"dll": exe.parent / "DLLs", "adapters": ROOT / "tools",
                                                    "checker": ROOT / "lcl"},
                                      environment={"worker_flags": ["-I", "-B", "-S"]})


def worker_spec(role, path, digest, counters):
    return native.JobSpec(role, (str(Path(sys.executable).resolve()), "-I", "-B",
                           str(ROOT / "tools/d436_worker.py"), str(path), digest),
                          ("RESULT.json",), counters)


def safety_window(workers):
    # Native reserve must fit each worker. The shared operating fence leaves
    # another 32 MiB outside the worker reserve, preserving 64 MiB in total.
    return native.SafetyWindow(
        native.NativeLimit(1, 512 * MIB, 1_200_000, 2_400_000, 512 * MIB, 256 * MIB, 64 * MIB),
        native.NativeLimit(workers + 1, (workers * 512 + 256) * MIB,
                           18_000_000, 5_400_000, 8 * GIB, 4064 * MIB, 992 * MIB),
        workers, 4_000, 16 * MIB, 32 * MIB, 32 * MIB, 16 * GIB, 256 * MIB)


def static_rows(source):
    public = native.strict_json((EVIDENCE / "FROZEN.json").read_bytes())
    expected = public["private"]
    native.require(source == ROOT / expected["path"] and
                   native.file_identity(source) == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
                   "Private roster differs from its independently checked public identity")
    data = native.strict_json(source.read_bytes())
    rows = data["rows"]
    native.require(0 < len(rows) <= 13 and len({r["key"] for r in rows}) == len(rows),
                   "Invalid original roster")
    counts = []
    for row in rows:
        original = native.original_binding(row["original_graph"])
        native.require(original["graph_digest"] == row["original_digest"], "Original identity changed")
        native.require(len(row["original_graph"]["vertices"]) <= 17, "Original order exceeds packet")
        count = sum(len(frames) for frames in row["lanes"].values())
        native.require(0 < count <= 3600, "Invalid per-original frame count")
        counts.append(count)
    native.require(sum(counts) <= 44172, "Frame roster exceeds packet")
    return rows, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "release"))
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--admission", type=Path)
    parser.add_argument("--allocation", choices=("R1",), required=True)
    args = parser.parse_args()
    native.require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                   "D436 controller requires isolated no-site execution")
    head = checkout()
    source = args.freeze.resolve(strict=True)
    parent = args.run.resolve(strict=True)
    native.require(parent == RECOVERY, "R1 is bound to the fresh private recovery root")
    predecessor = source.parent / "attempt-I"
    native.require((predecessor / "ATTEMPT.json").is_file() and
                   not (predecessor / "DISPATCHED.json").exists(), "Initial failure identity changed")
    rows, counts = static_rows(source)
    available = host_memory()
    commit = min(available["available"], available["page_available"])
    workers = min(len(rows), 13, (commit - 256 * MIB) // (512 * MIB),
                  os.process_cpu_count() or 1)
    native.require(workers >= 1 and shutil.disk_usage(parent).free >= 20 * GIB,
                   "Insufficient actual memory or storage")
    window = safety_window(workers)
    native.validate_window(window)
    prepared = parent / "PREPARED.json"
    if args.mode == "prepare":
        row_dir = parent / "requests"
        row_dir.mkdir(exist_ok=False)
        stock_rows = {}
        for index, (row, count) in enumerate(zip(rows, counts, strict=True)):
            path = row_dir / f"{index:02d}.json"
            native.write_new(path, row)
            stock_rows[row["key"]] = {"path": str(path), "identity": native.file_identity(path), "frames": count}
        native.write_new(prepared, {"allocation": args.allocation, "checkpoint": head, "run": str(parent),
                                   "frozen": native.file_identity(source),
                                   "sources": source_identities(), "window": asdict(window),
                                   "rows": stock_rows, "controller": CONTROLLER})
        return

    native.require(args.admission is not None, "Executed task-specific admission required")
    admission = native.strict_json(args.admission.read_bytes())
    manifest = native.strict_json(prepared.read_bytes())
    required = {str(EVIDENCE / name) for name in (*MANDATORY, "RECOVERY.md", "RECOVERY_REVIEW.md",
                                                "RECOVERY_CONTROLS.json")}
    required.add(str(predecessor / "ATTEMPT.json"))
    native.require(admission["release"] == args.allocation and admission["prepared"] == native.file_identity(prepared)
                   and admission["checkout"] == head == manifest["checkpoint"]
                   and admission["run"] == manifest["run"] == str(parent)
                   and required.issubset(admission["bound"])
                   and manifest["allocation"] == args.allocation
                   and manifest["sources"] == source_identities()
                   and manifest["frozen"] == native.file_identity(source)
                   and manifest["window"] == asdict(window), "D436 admission, checkout or resource binding changed")
    for path, expected in admission["bound"].items():
        native.require(native.file_identity(Path(path)) == expected, "Applicable admission source changed")
    jobs = []
    for index, (row, count) in enumerate(zip(rows, counts, strict=True)):
        role = row["key"]
        item = manifest["rows"][role]
        path = Path(item["path"])
        native.require(path == parent / "requests" / f"{index:02d}.json"
                       and item["frames"] == count and item["identity"] == native.file_identity(path)
                       and path.read_bytes() == native.json_bytes(row), "Split original identity changed")
        jobs.append(worker_spec(role, path, item["identity"]["sha256"],
                                SCIENTIFIC | {"frames": count}))

    # Controller reservation is disjoint from workers. Actual dispatch does no candidate traversal.
    binding = native.file_identity(args.admission)["sha256"]
    plan = native.prepare_attempt(parent, attempt=args.allocation, jobs=jobs, binding=binding)
    started = time.perf_counter()
    terminal = native.run_attempt(plan, window, expected_binding=binding,
                                  observe_stop=lambda: (parent / "STOP").exists())
    elapsed = time.perf_counter() - started
    archive = parent / "R1-retained.zip"
    native.seal_archive(plan, archive, parent / "R1-inventory.json",
                        staging_bytes=2 * GIB + 8 * MIB, minimum_free_bytes=16 * GIB)
    continuous = manifest["sources"] == source_identities() and all(
        native.file_identity(Path(path)) == expected for path, expected in admission["bound"].items())
    native.write_new(parent / "CUSTODY.json", {"allocation": args.allocation, "status": terminal["status"],
                     "elapsed_scientific_seconds": elapsed, "archive": native.file_identity(archive),
                     "prepared": native.file_identity(prepared), "admission": native.file_identity(args.admission),
                     "controller_reservation_charged": CONTROLLER, "source_continuity": continuous})
    native.require(continuous, "Source drift across attempted release. Sealed bytes preserved.")
    print(terminal["status"], terminal["peak"], terminal["active_processes"])


if __name__ == "__main__":
    main()
