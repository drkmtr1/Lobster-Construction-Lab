"""Run the registered finite qualification controls or issue one frozen B1 configuration."""
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from binding import load_json, parse_json, require, sha, unique_file, write_json
from audit_driver import HERE, LEAN_SHA, LIMITS, GIB, MIB, TARGET, ORIGIN, CONTRACT, render

SCRATCH = HERE.parents[2]/"runs/d335-recovery-20261204T043451Z"
EXPIRES = "2026-12-06T16:34:51+00:00"
SOURCES = ["AuditCore.lean", "binding.py", "supervise.py", "audit_driver.py", "interruption.py", "recover_cache.py",
           "inventory.py"]
FIXTURES = {
    "valid": ("COMPLETED", None, "D335_AUDIT_DONE TinyProofs.good"),
    "legacy-layout": ("FAILED", None, "unexpected token"),
    "premise": ("FAILED", None, "D335_BINDER_MISMATCH"),
    "conclusion": ("FAILED", None, "D335_CONTRACT_MISMATCH"),
    "universe": ("FAILED", None, "D335_UNIVERSE_MISMATCH"),
    "origin": ("FAILED", None, "D335_ORIGIN_MISMATCH"),
    "not-theorem": ("FAILED", None, "D335_TARGET_NOT_THEOREM"),
    "forbidden": ("FAILED", None, "depends on TinyProofs.bad"),
    "sorry": ("FAILED", None, "depends on sorryAx"),
    "native": ("FAILED", None, "depends on TinyProofs.viaNative."),
    "reserved": ("FAILED", None, "unexpected token 'matches'"),
    "backslash": ("FAILED", None, "unexpected token '\\'"),
    "missing": ("FAILED", None, "AMBIGUOUS_OR_MISSING_PREFIX TinyDefs"),
    "shadow": ("FAILED", None, "AMBIGUOUS_OR_MISSING_PREFIX TinyProofs"),
    "stale": ("FAILED", None, "STALE_COMPILER_OUTPUT"),
    "incomplete": ("FAILED", None, "INCOMPLETE_OR_DUPLICATE_AUDIT_MARKERS 0"),
    "duplicated": ("FAILED", None, "MALFORMED_AUDIT_MARKER"),
    "malformed": ("FAILED", None, "MALFORMED_AUDIT_MARKER"),
    "wrong-marker": ("FAILED", None, "WRONG_AUDIT_MARKER_IDENTITY"),
    "compile-failure": ("FAILED", None, "undeclaredTerm"),
    "timeout": ("FAILED", None, "LEAN_TIMEOUT TinyDefs"),
    "interrupt": ("STOPPED", "interruption", "CONTROL_CHILD_READY"),
    "job-slots": ("FAILED", None, "WinError"),
    "memory": ("FAILED", None, "MEMORY_ALLOCATION_DENIED"),
    "scratch": ("STOPPED", "scratch", None),
    "read": ("STOPPED", "read", None),
    "write": ("STOPPED", "write", None),
    "exception": ("STOPPED", "controller-exception", None),
    "cache": ("COMPLETED", None, None),
    "wall": ("STOPPED", "wall", "CONTROL_CHILD_READY"),
    "toolchain": ("PRELAUNCH", None, "WRONG_TOOLCHAIN"),
    "source": ("PRELAUNCH", None, "STALE_IDENTITY"),
    "optimized": ("PRELAUNCH", None, "UNQUALIFIED_PYTHON_FLAGS"),
    "invalid-json": ("PRELAUNCH", None, "DUPLICATE_JSON_KEY"),
    "nonreplacement": ("PRELAUNCH", None, "FileExistsError"),
}


def config(case, name, release=None):
    certification = release is not None
    limits = LIMITS | ({"wall_s": 600, "jobs": 20, "cpu_s": 300, "native_user_s": 280,
                        "read_bytes": 20*GIB, "write_bytes": 4*GIB, "scratch_bytes": 2*GIB,
                        "log_bytes": 64*MIB, "module_timeout_s": 480} if certification else
                       {"wall_s": 180, "jobs": 25, "cpu_s": 120, "native_user_s": 110,
                        "read_bytes": 4*GIB, "write_bytes": GIB, "scratch_bytes": GIB,
                        "log_bytes": 8*MIB, "module_timeout_s": 90})
    if case == "job-slots":
        limits["process_slots"] = 1
    if case == "memory":
        limits.update(process_memory=256*MIB, job_memory=320*MIB)
    if case == "scratch":
        limits["scratch_bytes"] = 2*MIB
    if case == "read":
        limits["read_bytes"] = 2*MIB
    if case == "write":
        limits["write_bytes"] = 2*MIB
    if case == "wall":
        limits["wall_s"] = 2
    variant = "exact" if certification else ("interrupt" if case == "wall" else
             "valid" if FIXTURES[case][0] == "PRELAUNCH" else case)
    row = {"scratch": str(SCRATCH), "attempt": name, "mode": "certification" if certification else "fixture",
           "variant": variant, "sources": {name: sha(HERE/name) for name in SOURCES},
           "python_sha256": sha(Path(sys.executable)), "lean_sha256": LEAN_SHA,
           "limits": limits, "release": release, "expires_utc": EXPIRES}
    if case == "toolchain":
        row["lean_sha256"] = "0"*64
    if case == "source":
        row["sources"]["AuditCore.lean"] = "0"*64
    return row


def run_fixture(case, prefix):
    name = f"{prefix}-{case}"
    cfg = config(case, name)
    path = SCRATCH/f"{name}.json"
    if case == "invalid-json":
        unique_file(path, b'{"mode":"fixture","mode":"certification"}\n')
    else:
        write_json(path, cfg)
    if case == "nonreplacement":
        dest = SCRATCH/name
        dest.mkdir()
        unique_file(dest/"retained.txt", b"retained immutable content")
    argv = [sys.executable, "-I", "-S", "-B"]
    if case == "optimized":
        argv.append("-O")
    argv += [str(HERE/"supervise.py"), str(path), sha(path)]
    capture = SCRATCH/f"{name}-controller.log"
    began = time.monotonic()
    with capture.open("xb", buffering=0) as log:
        proc = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT)
        try:
            if case == "interrupt":
                until = time.monotonic() + 12
                ready = SCRATCH/name/"ready"
                while not ready.exists() and proc.poll() is None and time.monotonic() < until:
                    time.sleep(.05)
                require(ready.is_file(), "INTERRUPTION_HANDSHAKE_MISSING")
                unique_file(SCRATCH/name/"stop.request", b"bounded interruption control\n")
            returncode = proc.wait(timeout=215)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=15)
    expect_state, expect_stop, text = FIXTURES[case]
    outcome = {"case": case, "name": name, "controller_returncode": returncode,
               "harness_wall_s": round(time.monotonic()-began, 3)}
    stdout = capture.read_bytes()
    if expect_state != "PRELAUNCH":
        receipt = load_json(SCRATCH/name/"receipt.json")
        outcome["receipt"] = receipt
        require(receipt["state"] == expect_state and receipt["termination"] == expect_stop
                and receipt["natively_drained"] and receipt["native"]["active"] == 0
                and receipt["config_sha256"] == sha(path), f"WRONG_TERMINAL {case} {receipt}")
        require(bool(returncode) == (expect_state != "COMPLETED"), f"WRONG_CONTROLLER_RETURN {case}")
        if case == "scratch":
            charge = receipt["peak_sampled_scratch_charge_bytes"]
            require(2*MIB <= charge <= 3*MIB and receipt["native"]["write_bytes"] <= 3*MIB,
                    "SCRATCH_TRIPWIRE_OVERRUN")
        if case == "valid":
            require(receipt["worker"]["axioms"] == ["propext"], "POSITIVE_AXIOM_NOT_EXERCISED")
            literal = SCRATCH/name/"src/D335Audit.lean"
            from audit_driver import fixture_sources
            _, target, prop = fixture_sources(case)
            require(literal.read_bytes() == render("TinyProofs", target, "universe u", prop, "valid"),
                    "WRONG_FIXTURE_TEMPLATE_BYTES")
            sample = render(ORIGIN, TARGET, "universe u\nopen FixedCore FixedCore.TreeEncoding", CONTRACT, "exact")
            def command(blob):
                return blob[blob.index(b"run_cmd do"):].splitlines()
            pattern = command(literal.read_bytes())[1].replace(target.encode(), TARGET.encode()).replace(
                b" " + bytes([96]) + b"TinyProofs", b" " + bytes([96]) + ORIGIN.encode())
            require(command(sample) == [b"run_cmd do", pattern], "COMMAND_FORMAT_DRIFT")
        for file in (SCRATCH/name).glob("*.log"):
            raw = file.read_bytes()
            stdout += raw
            for line in raw.splitlines():
                if line.startswith(b'{'):
                    message = parse_json(line)
                    if type(message.get("data")) is str:
                        stdout += message["data"].encode("utf-8")
    else:
        require(returncode != 0 and not (SCRATCH/name/"receipt.json").exists(), f"PRELAUNCH_FALSE_PASS {case}")
    if case == "nonreplacement":
        require((SCRATCH/name/"retained.txt").read_bytes() == b"retained immutable content",
                "PREEXISTING_FILE_REPLACED")
    if text:
        require(text.encode("utf-8") in stdout, f"WRONG_DIAGNOSTIC {case}: {text}")
    outcome["pass"] = True
    return outcome


def main():
    SCRATCH.mkdir(exist_ok=True)
    if sys.argv[1] == "configure-certification":
        path = HERE/"RELEASE.json"
        release = {"path": str(path), "sha256": sha(path)}
        config_path = SCRATCH/"certification-b1.json"
        write_json(config_path, config("exact", "certification-b1", release))
        print(config_path, sha(config_path))
        return 0
    prefix = sys.argv[1]
    cases = list(FIXTURES) if sys.argv[2:] == ["all"] else sys.argv[2:]
    rows = []
    for case in cases:
        try:
            row = run_fixture(case, prefix)
        except (Exception, KeyboardInterrupt) as exc:
            row = {"case": case, "name": f"{prefix}-{case}", "pass": False, "error": f"{type(exc).__name__}: {exc}"}
        rows.append(row)
        print(row, flush=True)
    write_json(SCRATCH/f"{prefix}-controls.json", rows)
    return int(not rows or not all(row["pass"] for row in rows))


if __name__ == "__main__":
    sys.exit(main())

