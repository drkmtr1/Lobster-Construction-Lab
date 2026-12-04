"""Native containment and sticky terminal evidence for one D335 attempt."""
from contextlib import ExitStack
from datetime import datetime, timezone
import importlib.util
import os
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
from binding import child, fields, load_json, require, sha, write_json
from audit_driver import HERE, NATIVE, ENV_PREFIXES, TARGET, ORIGIN, audit_markers, preflight, release


def retained_native():
    spec = importlib.util.spec_from_file_location("d334_native", NATIVE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def drain(native, job, process, abort):
    w = native.w
    if abort and native.measure(job)["active"]:
        w.check(w.TerminateJob(job, native.REJECTED_STATUS))
    end = time.monotonic() + 15
    while native.measure(job)["active"]:
        require(time.monotonic() < end, "JOB_DRAIN_TIMEOUT")
        time.sleep(.05)
    require(process is None or w.wait(process, 1000), "WORKER_DRAIN_TIMEOUT")
    return native.measure(job)


def worker_evidence(out, cfg, digest):
    done = load_json(out/"worker.json")
    if cfg["variant"] == "cache":
        require(done == {"state": "CACHE_PASS", "config_sha256": digest}, "INCORRECT_CACHE_RECEIPT")
        return done
    fields(done, {"state", "config_sha256", "target", "origin", "source_sha256", "raw_sha256", "axioms"})
    target = TARGET if cfg["mode"] == "certification" else "TinyProofs.good"
    origin = ORIGIN if cfg["mode"] == "certification" else "TinyProofs"
    require(done["state"] == "AUDIT_PASS" and done["config_sha256"] == digest
            and done["target"] == target and done["origin"] == origin, "WRONG_WORKER_RECEIPT")
    raw = out/"D335Audit.log"
    source = out/"src"/"D335Audit.lean"
    module = load_json(out/"D335Audit.receipt.json")
    fields(module, {"module", "argv", "returncode", "log", "log_sha256", "outputs"})
    require(module["module"] == "D335Audit" and module["returncode"] == 0 and module["log"] == raw.name
            and module["log_sha256"] == done["raw_sha256"] == sha(raw) and sha(source) == done["source_sha256"]
            and module["outputs"] == {}, "WRONG_COMPILER_RECEIPT")
    require(done["axioms"] == audit_markers(raw, target, origin), "WRONG_AUDIT_RECEIPT")
    return done


def run(native, cfg, scratch, config_path, digest, out, result):
    limit = cfg["limits"]
    expires = datetime.fromisoformat(cfg["expires_utc"])
    require(expires.utcoffset() is not None and datetime.now(timezone.utc) < expires, "EXPIRED_ACCOUNT")
    require(not (out/"stop.request").exists(), "STALE_STOP_REQUEST")
    native.w.verify_layout()
    began = time.monotonic()
    with ExitStack() as stack:
        job = stack.enter_context(native.w.Owned(native.w.CreateJob(None, None))).handle
        process = None
        log = out / "native.log"
        try:
            native.configure(job, limit)
            handle = stack.enter_context(log.open("xb", buffering=0))
            # Scrub environment case-insensitively before the retained Win32 launch wrapper inherits it.
            for name in tuple(os.environ):
                if name.upper().startswith(ENV_PREFIXES):
                    del os.environ[name]
            env = {"TEMP": str(out), "TMP": str(out)}
            process = native.launch(stack, job, Path(sys.executable),
                                    ["-I", "-S", "-B", str(HERE/"audit_driver.py"),
                                     str(config_path), digest, str(out)], out, env, handle)
            result["started"] = True
            result["stage"] = "native"
            while True:
                elapsed = time.monotonic() - began
                metrics = native.measure(job)
                occupancy = native.tree_size(out)
                scratch_pressure = max(occupancy, metrics["write_bytes"])
                result["peak_sampled_scratch_bytes"] = max(result.get("peak_sampled_scratch_bytes", 0), occupancy)
                result["peak_sampled_scratch_charge_bytes"] = max(
                    result.get("peak_sampled_scratch_charge_bytes", 0), scratch_pressure)
                result["peak_sampled_active"] = max(result.get("peak_sampled_active", 0), metrics["active"])
                checks = (
                    ((out/"stop.request").is_file(), "interruption"),
                    (datetime.now(timezone.utc) >= expires, "expiry"),
                    (elapsed >= limit["wall_s"], "wall"),
                    (metrics["user_ticks"] + metrics["kernel_ticks"] >= limit["cpu_s"]*native.w.TICKS, "cpu"),
                    (metrics["read_bytes"] >= limit["read_bytes"], "read"),
                    (metrics["write_bytes"] >= limit["write_bytes"], "write"),
                    (metrics["started"] > limit["jobs"], "jobs"),
                    (scratch_pressure >= limit["scratch_bytes"], "scratch"),
                    (sum(p.stat().st_size for p in out.glob("*.log")) >= limit["log_bytes"], "log"),
                )
                result["termination"] = next((label for hit, label in checks if hit), None)
                if result["termination"] is not None or metrics["active"] == 0:
                    break
                if cfg["variant"] == "exception" and (out/"ready").exists():
                    raise RuntimeError("INJECTED_CONTROLLER_EXCEPTION")
                time.sleep(.05)
        except KeyboardInterrupt:
            result["termination"] = result["termination"] or "interruption"
        except Exception as exc:
            result["termination"] = result["termination"] or "controller-exception"
            result["error"] = f"{type(exc).__name__}: {exc}"
            traceback.print_exc()
        finally:
            result["native"] = drain(native, job, process, result["termination"] is not None)
            result["natively_drained"] = True
            result["wall_s"] = round(time.monotonic() - began, 3)
            if process is not None:
                result["returncode"] = native.w.exit_code(process)
            if log.is_file():
                result["log_sha256"] = sha(log)
                result["log_bytes"] = log.stat().st_size
    if result["termination"] is not None:
        result["state"] = "STOPPED"
    elif result["returncode"] == 0:
        result["worker"] = worker_evidence(out, cfg, digest)
        result["state"] = "COMPLETED"
    else:
        result["state"] = "FAILED"


def main():
    start = time.process_time()
    config_path, digest = Path(sys.argv[1]), sys.argv[2]
    cfg, scratch = preflight(config_path, digest)
    if cfg["mode"] == "certification":
        release(cfg, check_snapshot=True)
    out = child(scratch, cfg["attempt"])
    out.mkdir(exist_ok=False)
    if cfg["mode"] == "certification":
        write_json(scratch/"certification-start.json", {"config_sha256": digest, "output": str(out)})
    result = {"state": "REJECTED", "stage": "preflight", "config_sha256": digest, "mode": cfg["mode"],
              "variant": cfg["variant"], "started": False, "natively_drained": False, "termination": None}
    try:
        run(retained_native(), cfg, scratch, config_path, digest, out, result)
    except (Exception, KeyboardInterrupt) as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["state"] = "FAILED"
        traceback.print_exc()
    finally:
        result["controller_cpu_s"] = round(time.process_time() - start, 4)
        write_json(out/"receipt.json", result)
    print(result, flush=True)
    return int(result["state"] != "COMPLETED")


if __name__ == "__main__":
    sys.exit(main())

