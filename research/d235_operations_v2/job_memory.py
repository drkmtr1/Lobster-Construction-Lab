"""V2 native Job committed-memory configuration and readback."""
from contextlib import ExitStack
import importlib.util
import json
from pathlib import Path
import sys


PROCESS_COMMIT = 0x100
JOB_COMMIT = 0x200


def readback(native, job):
    limit = native.job_info(job, native.EXTENDED_LIMIT, native.ExtendedLimit)
    return {"flags": limit.basic.flags, "active_limit": limit.basic.active_limit,
            "native_user_ticks": limit.basic.job_user,
            "process_commit_limit_bytes": limit.process_memory,
            "job_commit_limit_bytes": limit.job_memory,
            "peak_process_commit_bytes": limit.peak_process,
            "peak_job_commit_bytes": limit.peak_job}


def configure(native, job, process_limit, job_limit, user_seconds):
    expected_flags = native.FLAGS | PROCESS_COMMIT | JOB_COMMIT
    limits = native.ExtendedLimit()
    limits.basic.flags, limits.basic.active_limit = expected_flags, 2
    limits.basic.job_user = user_seconds * native.TICKS
    limits.process_memory, limits.job_memory = process_limit, job_limit
    native.check(native.SetJob(job, native.EXTENDED_LIMIT, native.OUT(limits), native.ct.sizeof(limits)))
    action = native.DWORD(0)
    native.check(native.SetJob(job, native.END_OF_JOB, native.OUT(action), native.ct.sizeof(action)))
    result = native.limits(job) | readback(native, job)
    if (result["flags"] != expected_flags or result["active_limit"] != 2
            or result["native_user_ticks"] != user_seconds * native.TICKS
            or result["end_action"] != 0 or result["job_handle_inheritable"]
            or result["process_commit_limit_bytes"] != process_limit
            or result["job_commit_limit_bytes"] != job_limit
            or native.accounting(job)["lifetime"]):
        raise RuntimeError("Job containment and committed-memory readback mismatch")
    return result


def probe():
    ops = Path(__file__).resolve().parent
    root = ops.parent.parent
    config = json.loads((ops / "identities.json").read_bytes())
    science = config["science"]
    readiness = json.loads((root / config["referents"]["readiness"]).read_bytes())
    source = root / config["referents"]["native"]
    from hashlib import sha256

    if sha256(source.read_bytes()).hexdigest() != readiness["retained_native_sha256"]:
        raise ValueError("retained native identity")
    spec = importlib.util.spec_from_file_location("d235_v2_probe_v9", source)
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    native.verify_layout()
    result = {"scope": "empty Job before child creation; unchanged token", "passed": False}
    with ExitStack() as stack:
        job = stack.enter_context(native.Owned(native.CreateJob(None, None))).handle
        try:
            result["readback"] = configure(native, job, science["process_commit_limit_bytes"],
                                           science["job_commit_limit_bytes"], science["job_user_seconds"])
            result["accounting"] = native.accounting(job)
            result["passed"] = result["accounting"]["active"] == result["accounting"]["lifetime"] == 0
        except (OSError, RuntimeError) as error:
            result.update(error=str(error), winerror=getattr(error, "winerror", None))
    destination = Path(sys.argv[1])
    with destination.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result))
    return int(not result["passed"])


if __name__ == "__main__":
    sys.exit(probe())
