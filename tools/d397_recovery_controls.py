"""Independent fixed-fixture checks for the D397 relative-path recovery."""
from hashlib import sha256
import json
from pathlib import Path
import secrets
import subprocess
import sys
import time
from types import ModuleType
from unittest.mock import patch

import d397_run as run
from d397_controls import combined_receipt, native_fixtures, need, read_prefix, verify_worker_prefix


ORIGINAL_RELEASE_HEAD = "da9d77381232596a140f27e99dc5dfc7b47fee8f"


def old_controller():
    path = run.ROOT/"tools"/"d397_run.py"
    source = subprocess.check_output(["git", "show", f"{ORIGINAL_RELEASE_HEAD}:tools/d397_run.py"],
                                     cwd=run.ROOT)
    previous = ModuleType("d397_prior_controller")
    previous.__file__ = str(path)
    exec(compile(source, str(path), "exec"), previous.__dict__)
    return previous, sha256(source).hexdigest()


def relative_fixture(base):
    """Use the dispatch shape from the failed launch, with an unrelated fixed job."""
    job, _ = native_fixtures()
    engine = run.file_sha(run.APP/"engine_graph.py")
    prior, previous_sha = old_controller()

    failed_path = base/"before"
    failed = prior.contained(job, failed_path, engine)
    message = (failed_path/"stderr.txt").read_bytes()
    need(failed["exit_code"] == 1 and failed["stop"] is None and not failed["hard_violation"],
         "Old relative-path launch did not reproduce the drained setup failure")
    need(b"FileNotFoundError" in message and b"job.json" in message and b"body = job_file.read_bytes()" in message
         and not (failed_path/"raw.jsonl").exists(), "Old failure differs or reached scientific initialization")
    combined_receipt(failed)

    fixed_path = base/"after"
    fixed = run.contained(job, fixed_path, engine)
    need(fixed["exit_code"] == 0 and fixed["stop"] is None and not fixed["hard_violation"],
         "Corrected native relative-path launch did not complete")
    combined_receipt(fixed)
    result = verify_worker_prefix(job, read_prefix(fixed_path/"raw.jsonl"), complete=True)
    need(result == {"starts":4, "checked":36, "charged":36, "hits":4, "pending":0},
         "Corrected relative path changed the fixed prescribed mathematical results")
    need(failed["job_sha256"] == fixed["job_sha256"], "Reproduction/correction changed the input")
    return {"original_head":ORIGINAL_RELEASE_HEAD, "prior_controller_repo_sha256":previous_sha,
            "parent_argument_relative":True, "failed":failed, "corrected":fixed, "complete_audit":result}


def denied(action, phrase):
    try:
        action()
    except ValueError as exc:
        need(phrase in str(exc), f"Wrong denial message: {exc}")
    else:
        raise AssertionError("Recovery accepted an unauthorized operand")


def route_fixture(base):
    """Review only sealed predecessor records and frozen topology metadata."""
    jobs = json.loads((run.CAPSULE/"FROZEN.json").read_bytes())["jobs"]
    names = [j["job"] for j in jobs]
    prior = run.CAPSULE/"recovery"/"I-INVALIDATED"
    paths = ("allocation.json", "launch.json", "00008-single/native.json", "00008-single/stderr.txt")
    identities = {name:run.file_sha(prior/name) for name in paths}
    alloc = json.loads((prior/"allocation.json").read_bytes())
    native = json.loads((prior/"00008-single"/"native.json").read_bytes())
    launch = json.loads((prior/"launch.json").read_bytes())
    need(alloc == {"jobs":[{"job":names[0],"native":native}],"unvisited":names[1:]}
         and launch["job_order"] == names and launch["checkpoint"] == ORIGINAL_RELEASE_HEAD,
         "Failed and unvisited scopes disagree with the original launch")
    need(native["exit_code"] == 1 and native["stop"] is None and not native["hard_violation"]
         and native["measured"]["active_processes"] == native["retained_raw_bytes"] == 0,
         "Failure is not a drained pre-candidate path error")
    need(not (prior/"00008-single"/"raw.jsonl").exists()
         and not (run.ROOT/"runs"/"d397-I"/"00008-single"/"raw.jsonl").exists(),
         "Unexpected initial raw slot")
    need(launch["release_sha256"] == run.file_sha(run.CAPSULE/"recovery"/"I_RELEASE.json")
         and native["job_sha256"] == sha256(run.wire(jobs[0])).hexdigest(),
         "Initial release or actual first frozen job identity drift")
    release = {"mode":"D397 R1","allocation":"R1","failed_initial_files":identities}
    continuation = {**release,"mode":"D397 I continuation","allocation":"I"}
    first, r1_dir = run.recovery_scope(release,jobs)
    rest, rest_dir = run.recovery_scope(continuation,jobs)
    need(first == jobs[:1] and rest == jobs[1:] and r1_dir == "d397-R1"
         and rest_dir == "d397-I-continuation", "Recovery changes occurrence scope")
    denied(lambda: run.recovery_scope({**release,"failed_initial_files":{}},jobs), "sealed initial")
    denied(lambda: run.recovery_scope({**release,"allocation":"R2"},jobs), "Unknown recovery")
    denied(lambda: run.recovery_scope(continuation,[jobs[0],*reversed(jobs[1:])]), "scopes differ")

    # Use the real selector in the CLI path with a disposable wrong output.
    # Stub the live repository readback only. No allowed science call is possible.
    release_file = base/"negative-route.json"
    run.exclusive(release_file, release)
    bad_output = base/"incorrect-route-output"
    with patch.object(sys,"argv",["d397_run",str(release_file),str(bad_output)]), \
         patch.object(run.subprocess,"check_output",return_value="fixture refs/heads/main"), \
         patch.object(run,"checked_release",return_value={}), \
         patch.object(run,"contained",side_effect=AssertionError("Candidate worker launched")):
        denied(run.main,"exclusive issued initial")
    need(not bad_output.exists(), "Rejected route created an output")
    return {"failed_initial_file_sha256":identities,"R1":{"jobs":names[:1],"directory":r1_dir},
            "remaining_I":{"jobs":names[1:],"directory":rest_dir},
            "denied":["unbound predecessor","wrong allocation","changed untouched order","wrong output"]}


def main():
    t0, c0 = time.monotonic(), time.process_time()
    need(Path.cwd().resolve() == run.ROOT.resolve(), "Qualification must run from the LCL root")
    base = Path("runs")/("d397-relative-review-"+secrets.token_hex(6))
    base.mkdir()
    phases = relative_fixture(base)
    routes = route_fixture(base)
    binds = {p.name: run.file_sha(p) for p in (
        run.ROOT/"tools"/"d397_recovery_controls.py", run.ROOT/"tools"/"d397_run.py",
        run.ROOT/"tools"/"d397_worker.py", run.ROOT/"tools"/"d397_controls.py",
        run.ROOT/"tools"/"v5_native.py", run.APP/"engine_graph.py")}
    receipt = {"disposition":"PASS", "scope":"Fixed unrelated graph only. No science.",
               "fixture_root":base.name, "relative_path":phases, "routes":routes, "identities":binds,
               "controller_python_sha256":run.file_sha(Path(sys.executable)),
               "support_wall_s":time.monotonic()-t0, "support_cpu_s":time.process_time()-c0}
    run.exclusive(base/"RECOVERY_CONTROLS.json", receipt)
    print(json.dumps({"receipt":str(base/"RECOVERY_CONTROLS.json"), "result":receipt}))


if __name__ == "__main__":
    main()
