"""D235 operational observer v2. Uses qualified V9 native primitives at creation."""
from contextlib import ExitStack
from datetime import datetime, timezone
from hashlib import sha256
import importlib.util
import json
import msvcrt
import os
from pathlib import Path
import re
import subprocess
import sys
from time import monotonic, process_time, sleep

OPS = Path(__file__).resolve().parent
ROOT = OPS.parent.parent
CONFIG = json.loads((OPS / "identities.json").read_bytes())
VERSION = CONFIG["version"]


def utc():
    return datetime.now(timezone.utc).isoformat()


def write_new(path, record):
    data = (json.dumps(record, indent=2) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def memory_contract(science):
    return {"process_commit_limit_bytes": science["process_commit_limit_bytes"],
            "job_commit_limit_bytes": science["job_commit_limit_bytes"], "active_limit": 2}


def validate_receipt(path, expected):
    raw = path.read_bytes()
    if len(raw) > 65536 or not re.fullmatch("[a-f0-9]{64}", expected) or sha256(raw).hexdigest() != expected:
        raise ValueError("receipt bytes or digest")
    data = json.loads(raw)
    if data.get("operational_version") != VERSION:
        raise ValueError("receipt version")
    science = CONFIG["science"]
    if data.get("decision") == science["decision"]:
        address = ROOT / science["output"]
        if (path != address.with_name(address.name + "-admission.json")
                or data.get("run_id") != CONFIG["run_id"]
                or data.get("verified_checkpoint") != CONFIG["science"]["preparation"]
                or data.get("source_manifest_sha256") != CONFIG["science"]["manifest_sha256"]
                or data.get("registration_sha256") != science["registration_sha256"]
                or data.get("runtime_sha256") != science["runtime_sha256"]
                or data.get("memory_contract") != memory_contract(science)
                or data.get("authority_checkpoint") != CONFIG["science"]["authority_checkpoint"]
                or not re.fullmatch("[0-9a-f]{40}", data.get("execution_checkout", ""))
                or not re.fullmatch("[0-9a-f]{64}", data.get("qualification_manifest_sha256", ""))
                or not all(isinstance(data.get(k), str) and data[k].strip()
                           for k in ("director_review", "owner_authorization", "qualified_supervision"))
                or data.get("qualified_supervision") != data.get("qualification_manifest_sha256")
                or data.get("qualification_manifest_sha256") != digest(ROOT / CONFIG["qualification_manifest"])
                or data.get("inner_wall_seconds") != science["inner_wall_seconds"]
                or any((ROOT / CONFIG["science"][k]).exists() for k in ("output", "archive"))):
            raise ValueError("scientific receipt fields or destination")
        args = ["-B", "-m", science["module"],
                "--admission", str(path.relative_to(ROOT)), "--admission-sha256", expected]
    elif data.get("decision") == "D235_V2_INERT_QUALIFICATION":
        family = ROOT / CONFIG["qualification_root"]
        if (not path.is_relative_to(family) or not re.fullmatch(r"admission\.json", path.name)
                or data.get("test_case") not in ("normal", "inner", "outer", "memory")):
            raise ValueError("inert receipt path or case")
        budget, duration = {"normal": (6, .35), "inner": (1.6, 10), "outer": (10, 12), "memory": (30, 0)}[data["test_case"]]
        if data.get("inner_wall_seconds") != budget or data.get("memory_contract") != memory_contract(science):
            raise ValueError("inert case bounds")
        address = path.parent / "inert"
        args = ["-I", "-S", "-B", "-c",
                "import sys,time; print('D235 inert stdout',flush=True); "
                "print('D235 inert stderr',file=sys.stderr,flush=True); time.sleep(float(sys.argv[1]))",
                str(duration)]
        if data["test_case"] == "memory":
            probe = ROOT / CONFIG["referents"]["memory_probe"]
            if digest(probe) != data.get("memory_probe_sha256"):
                raise ValueError("memory probe identity")
            args = ["-I", "-S", "-B", str(probe), str(science["process_commit_limit_bytes"]),
                    str(science["job_commit_limit_bytes"])]
    else:
        raise ValueError("receipt decision")
    return data, address, args


def supervise(receipt, receipt_hash, outer_stop_tick):
    started, cpu_started = monotonic(), process_time()
    data, prefix, child_args = validate_receipt(receipt, receipt_hash)
    runtime = data["runtime"]
    exe = (ROOT / ".venv/Scripts/python.exe").resolve()
    base = Path(runtime["base_executable"]).resolve()
    if (digest(exe) != runtime["launcher_sha256"] or Path(sys.executable).resolve() != base
            or digest(base) != runtime["base_sha256"] or digest(Path(__file__)) != data["observer_sha256"]):
        raise ValueError("observer or interpreter bytes")
    native_path = ROOT / CONFIG["referents"]["native"]
    if digest(native_path) != data["native_sha256"]:
        raise ValueError("retained native bytes")
    spec = importlib.util.spec_from_file_location("retained_d235_v9", native_path)
    n = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(n)
    n.verify_layout()
    memory_path = ROOT / CONFIG["referents"]["job_memory"]
    if digest(memory_path) != data["job_memory_sha256"]:
        raise ValueError("Job memory helper identity")
    spec = importlib.util.spec_from_file_location("d235_v2_commit_limits", memory_path)
    memory = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(memory)
    contract = memory_contract(CONFIG["science"])

    console_cp = n.api("GetConsoleCP", n.DWORD)()
    if not console_cp:
        raise RuntimeError("hidden observer requires an existing console")
    # The venv redirector creates a console-subsystem child with default flags.
    # Reuse the hidden observer console rather than requesting a detached tree.
    creation_flags = n.WORKER_CREATION_FLAGS & ~n.DETACHED_PROCESS
    args = [str(exe), *child_args]
    paths = {suffix: prefix.with_name(prefix.name + "-" + suffix)
             for suffix in ("stdout.txt", "stderr.txt", "suspended.json", "released.json", "worker.json", "foreground.json")}
    if any(path.exists() for path in paths.values()):
        raise FileExistsError("observation destination occupied")

    report = {"run_id": data["run_id"], "admission_sha256": receipt_hash, "arguments": args,
              "native_sha256": data["native_sha256"], "start_utc": utc(), "scientific": data["decision"] == CONFIG["science"]["decision"],
              "resume_attempted": False, "stop_reason": None, "worker": None}
    proc = worker = None
    drained = False
    report["console_cp"] = console_cp
    report["job_creation_flags"] = creation_flags
    report["job_events"] = []
    report["memory_contract"] = contract
    hard = started + data["inner_wall_seconds"]
    release_by = min(hard, monotonic() + (outer_stop_tick - n.Tick()) / 1000)
    if monotonic() >= release_by:
        raise RuntimeError("observer bootstrap exhausted the absolute foreground deadline")
    native_seconds = CONFIG["science"]["job_user_seconds"] if report["scientific"] else (18 if data["test_case"] == "memory" else 4)
    with ExitStack() as stack:
        job = stack.enter_context(n.Owned(n.CreateJob(None, None))).handle
        report["job_limits"] = memory.configure(
            n, job, contract["process_commit_limit_bytes"], contract["job_commit_limit_bytes"], native_seconds)
        port = n.attach_job_port(stack, job)
        def collect_job_events():
            for _ in range(32-len(report["job_events"])):
                event = n.job_event(port.handle, job)
                if event is None:
                    break
                report["job_events"].append(event)
        try:
            streams = [stack.enter_context(open(os.devnull, "rb")),
                       stack.enter_context(paths["stdout.txt"].open("xb")),
                       stack.enter_context(paths["stderr.txt"].open("xb"))]
            handles = [msvcrt.get_osfhandle(stream.fileno()) for stream in streams]
            for handle in handles:
                os.set_handle_inheritable(handle, True)
            info = n.ProcessInfo()
            command = n.ct.create_unicode_buffer(subprocess.list2cmdline(args))
            with n.attributes(job, handles) as attrs:
                startup = n.StartupEx()
                startup.startup.length, startup.startup.flags = n.ct.sizeof(startup), 0x100
                startup.startup.stdin, startup.startup.stdout, startup.startup.stderr = handles
                startup.attributes = attrs
                n.check(n.CreateProcess(str(exe), command, None, None, True, creation_flags,
                                        None, str(ROOT), n.OUT(startup), n.OUT(info)))
            proc = stack.enter_context(n.Owned(info.process)).handle
            thread = stack.enter_context(n.Owned(info.thread)).handle
            suspended = n.accounting(job)
            image = n.image(proc)
            if (Path(image).resolve() != exe or not n.in_job(proc, job)
                    or suspended["active"] != 1 or suspended["lifetime"] != 1
                    or monotonic() >= release_by):
                raise RuntimeError("suspended launcher identity or lifetime")
            # The complete suspension record is durable before any release.
            admitted, _, _ = validate_receipt(receipt, receipt_hash)
            if admitted != data:
                raise ValueError("receipt changed before release")
            report["suspended"] = {"pid": info.pid, "image": image, "in_job": True,
                                   "times": n.sample(proc), "job": suspended,
                                   "job_memory": memory.readback(n, job)}
            write_new(paths["suspended.json"], report["suspended"])
            if monotonic() >= release_by:
                raise RuntimeError("deadline before release marker")
            report["resume_attempted"] = True
            # Do not replay if interrupted after this durable indication.
            write_new(paths["released.json"], {"resume_attempt_committed": True, "pid": info.pid, "utc": utc()})
            if monotonic() >= release_by:
                raise RuntimeError("deadline after durable marker and before resume")
            report["resume_previous_count"] = n.ResumeThread(thread)
            if report["resume_previous_count"] != 1:
                raise RuntimeError("resume count")
            while True:
                signaled = n.wait(proc, 10)
                collect_job_events()
                stats = n.accounting(job)
                if stats["lifetime"] > 2:
                    raise RuntimeError("unexpected process count")
                if worker is None and stats["active"] == 2:
                    members = n.job_pids(job)["pids"]
                    for pid in members:
                        if pid == info.pid:
                            continue
                        handle = n.OpenProcess(0x00101400, False, pid)
                        if not handle:
                            continue  # transient exit, final lifetime still checked
                        worker = stack.enter_context(n.Owned(handle)).handle
                        if not n.in_job(worker, job) or Path(n.image(worker)).resolve() != base:
                            raise RuntimeError("worker outside admitted image or Job")
                        report["worker"] = {"pid": pid, "image": n.image(worker), "times": n.sample(worker),
                                            "in_job": True, "job_memory": memory.readback(n, job)}
                        write_new(paths["worker.json"], report["worker"])
                if monotonic() >= hard:
                    report["stop_reason"] = "INNER_WALL"
                elif (stats["user"] + stats["kernel"]) / n.TICKS + process_time() - cpu_started >= native_seconds:
                    report["stop_reason"] = "SAMPLED_CPU"
                elif signaled and stats["active"] == 0:
                    drained = True
                    break
                if report["stop_reason"]:
                    break
        except (Exception, KeyboardInterrupt) as error:
            report["stop_reason"] = type(error).__name__ + ": " + str(error)
        finally:
            if not drained:
                report["termination_errors"] = n.stop_worker(job, proc)
                end = min(hard + .65, monotonic() + .65)
                while monotonic() < end:
                    if (not n.accounting(job)["active"] and (proc is None or n.wait(proc, 0))
                            and (worker is None or n.wait(worker, 0))):
                        break
                    sleep(.01)
            collect_job_events()
            report["job_final"] = n.accounting(job)
            report["launcher_signaled"] = bool(proc and n.wait(proc, 0))
            if report["launcher_signaled"]:
                report["launcher_exit_code"] = n.exit_code(proc)
                report["launcher_times"] = n.sample(proc)
            if worker:
                report["worker_signaled"] = n.wait(worker, 0)
                if report["worker_signaled"]:
                    report["worker_times"] = n.sample(worker)
            report["job_memory_final"] = memory.readback(n, job)
    report["foreground_seconds"] = monotonic() - started
    report["observer_python_cpu_seconds"] = process_time() - cpu_started
    report["end_utc"] = utc()
    write_new(paths["foreground.json"], report)
    return int(not (drained and not report["stop_reason"] and report.get("launcher_exit_code") == 0
                    and report["job_final"]["lifetime"] == 2 and report.get("worker_signaled")
                    and report.get("resume_previous_count") == 1))


if __name__ == "__main__":
    if len(sys.argv) != 4 or Path.cwd().resolve() != ROOT:
        raise SystemExit("expected LCL root, receipt path, digest and absolute stop tick")
    sys.exit(supervise(Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3])))
