"""Task-specific D238 observer adapted from the retained D235 V2 observer.

V9/V2 native source is hash-verified and loaded unchanged.
"""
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
CONFIG = json.loads((OPS / "binding.json").read_bytes())
FREEZE = ROOT / "evidence/validation/D238_OPERATIONAL_QUALIFICATION_001/FROZEN_SOURCE.json"


def utc():
    return datetime.now(timezone.utc).isoformat()


def write_new(path, record):
    data = (json.dumps(record, indent=2) + "\n").encode("utf-8")
    if len(data) > CONFIG["science"]["record_bytes"]:
        raise ValueError("oversized observer record")
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def digest(path):
    with path.open("rb") as f:
        return sha256(f.read()).hexdigest()


def read_record(path):
    with path.open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError("oversized admission record")
    return raw


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate receipt field")
        result[key] = value
    return result


def validate_receipt(path, expected):
    if path.resolve() != path or path.is_symlink():
        raise ValueError("noncanonical receipt path")
    raw = read_record(path)
    if not re.fullmatch("[a-f0-9]{64}", expected) or sha256(raw).hexdigest() != expected:
        raise ValueError("receipt digest")
    data = json.loads(raw, object_pairs_hook=strict_object)
    science, qualification = CONFIG["science"], CONFIG["qualification"]
    registry_path = ROOT / science["registration_path"]
    manifest_path = ROOT / science["manifest_path"]
    bound = {"manifest_sha256": science["manifest_sha256"],
             "registration_sha256": science["registration_sha256"],
             "runtime_sha256": science["runtime_sha256"],
             "preparation_checkpoint": science["preparation_checkpoint"],
             "director_acceptance_checkpoint": science["director_acceptance_checkpoint"],
             "d237_acceptance": science["d237_acceptance"],
             "memory_contract": CONFIG["memory_contract"],
             "supervision_manifest_sha256": digest(FREEZE)}
    if any(data.get(k) != v for k, v in bound.items()):
        raise ValueError("receipt binding identity")
    manifest = json.loads(read_record(manifest_path))
    if (digest(manifest_path) != bound["manifest_sha256"] or digest(registry_path) != bound["registration_sha256"]
            or digest(ROOT / science["runtime_path"]) != bound["runtime_sha256"]
            or any(digest(ROOT / p) != h for p, h in manifest["files"].items())):
        raise ValueError("frozen science bytes")
    frozen = json.loads(read_record(FREEZE))
    if any(digest(ROOT / p) != h for p, h in frozen["files"].items()):
        raise ValueError("frozen supervisor bytes")
    reference = CONFIG["references"]
    ready = ROOT / reference["readiness"]
    if digest(ready) != reference["readiness_sha256"]:
        raise ValueError("retained runtime observations")
    runtime = json.loads(read_record(ready))["runtime"]
    if data.get("runtime") != runtime:
        raise ValueError("receipt runtime identity")
    runtime_record = json.loads(read_record(ROOT / science["runtime_path"]))
    binaries = {"launcher": (ROOT / runtime_record["launcher"], runtime["launcher_sha256"]),
                "base": (Path(runtime["base_executable"]), runtime["base_sha256"]),
                "dll": (Path(runtime["base_prefix"]) / "python313.dll", runtime["dll_sha256"]),
                "venv_cfg": (ROOT / ".venv/pyvenv.cfg", runtime["venv_config_sha256"])}
    if any(digest(path) != h or h != runtime_record["sha256"][key] for key, (path, h) in binaries.items()):
        raise ValueError("runtime byte custody")
    data["native_sha256"] = manifest["files"][reference["native"]]
    data["job_memory_sha256"] = manifest["files"][reference["job_memory"]]
    data["observer_sha256"] = frozen["files"][Path(__file__).relative_to(ROOT).as_posix()]
    registry = json.loads(read_record(registry_path))
    for key in ("output", "archive"):
        if (ROOT / registry[key]).exists():
            raise ValueError("scientific destination occupied")
    science_receipt = ROOT / registry["receipt"]
    if data.get("schema") == qualification["receipt_schema"] and data.get("decision") == qualification["decision"]:
        case = data.get("case")
        folder = ROOT / qualification["root"] / str(case)
        if (case not in qualification["cases"] or path != folder / "admission.json"
                or data.get("run_id") != f"d238-inert-{case}" or science_receipt.exists()
                or "owner_authorization_sha256" in data):
            raise ValueError("inert receipt case or destination")
        control = qualification["cases"][case]
        budget = qualification | control
        return data, folder / "inert", ["-I", "-S", "-B", str(OPS / "inert.py"),
                                       str(folder), case, str(control["delay_seconds"])], budget
    if data.get("schema") != science["receipt_schema"] or data.get("decision") != science["decision"]:
        raise ValueError("receipt schema or decision")
    if path != science_receipt or data.get("run_id") != science["run_id"] or "case" in data:
        raise ValueError("scientific receipt identity")
    if (data.get("foreground_cpu_seconds"), data.get("foreground_wall_seconds")) != (
            science["cpu_seconds"], science["wall_seconds"]):
        raise ValueError("scientific foreground limits")
    if not re.fullmatch("[a-f0-9]{40}", data.get("execution_checkout", "")):
        raise ValueError("checkout identity")
    authority_path, qualification_path = (ROOT / science[k] for k in ("owner_authority", "qualification"))
    if not authority_path.is_file() or not qualification_path.is_file():
        raise ValueError("future explicit Owner authority and readiness qualification required")
    authority = json.loads(read_record(authority_path))
    ready = json.loads(read_record(qualification_path))
    if (data.get("owner_authorization_sha256") != digest(authority_path)
            or authority.get("schema") != "lcl.d238.owner-science-authority.v1"
            or authority.get("decision") != science["decision"]
            or authority.get("run_id") != science["run_id"]
            or authority.get("preparation_checkpoint") != bound["preparation_checkpoint"]
            or ready.get("status") != "QUALIFIED_INERT_READINESS"
            or ready.get("supervision_manifest_sha256") != bound["supervision_manifest_sha256"]
            or authority.get("readiness_sha256") != digest(qualification_path)):
        raise ValueError("scientific authority or qualification binding")
    return data, ROOT / registry["output"], ["-B", "-m", science["module"],
        "--admission", str(path.relative_to(ROOT)), "--admission-sha256", expected], science


def supervise(receipt, receipt_hash, outer_stop_tick):
    started, cpu_started = monotonic(), process_time()
    data, prefix, child_args, budget = validate_receipt(receipt, receipt_hash)
    runtime = data["runtime"]
    exe = (ROOT / ".venv/Scripts/python.exe").resolve()
    base = Path(runtime["base_executable"]).resolve()
    if (digest(exe) != runtime["launcher_sha256"] or Path(sys.executable).resolve() != base
            or digest(base) != runtime["base_sha256"] or digest(Path(__file__)) != data["observer_sha256"]):
        raise ValueError("observer or interpreter bytes")
    native_path = ROOT / CONFIG["references"]["native"]
    if digest(native_path) != data["native_sha256"]:
        raise ValueError("retained native bytes")
    spec = importlib.util.spec_from_file_location("retained_d238_v9", native_path)
    n = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(n)
    n.verify_layout()
    memory_path = ROOT / CONFIG["references"]["job_memory"]
    if digest(memory_path) != data["job_memory_sha256"]:
        raise ValueError("Job memory helper identity")
    spec = importlib.util.spec_from_file_location("d238_v2_commit_limits", memory_path)
    memory = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(memory)
    contract = CONFIG["memory_contract"]

    console_cp = n.api("GetConsoleCP", n.DWORD)()
    if not console_cp:
        raise RuntimeError("hidden observer requires an existing console")
    # The venv redirector creates a console-subsystem child with default flags.
    # Reuse the hidden observer console rather than requesting a detached tree.
    creation_flags = n.WORKER_CREATION_FLAGS & ~n.DETACHED_PROCESS
    args = [str(exe), *child_args]
    paths = {suffix: prefix.with_name(prefix.name + "-" + suffix)
             for suffix in ("stream.bin", "suspended.json", "released.json", "worker.json", "foreground.json")}
    if any(path.exists() for path in paths.values()):
        raise FileExistsError("observation destination occupied")

    report = {"run_id": data["run_id"], "admission_sha256": receipt_hash, "arguments": args,
              "native_sha256": data["native_sha256"], "start_utc": utc(), "scientific": data["decision"] == CONFIG["science"]["decision"],
              "resume_attempted": False, "stop_reason": None, "worker": None,
              "outer_stop_tick": outer_stop_tick, "stream_overflow": False}
    proc = worker = None
    drained = False
    report["console_cp"] = console_cp
    report["job_creation_flags"] = creation_flags
    report["job_events"] = []
    report["memory_contract"] = contract
    # Budget starts before bootstrap in the outer process. Both use GetTickCount64.
    origin_tick = outer_stop_tick - budget["outer_stop_seconds"] * 1000
    hard = min(monotonic() + (origin_tick + budget["inner_stop_seconds"] * 1000 - n.Tick()) / 1000,
               monotonic() + (outer_stop_tick - n.Tick()) / 1000 - .75)
    release_by = hard
    if monotonic() >= release_by:
        raise RuntimeError("observer bootstrap exhausted the absolute foreground deadline")
    native_seconds = budget["cpu_tripwire"]
    peek = n.api("PeekNamedPipe", n.BOOL, n.HANDLE, n.PTR, n.DWORD, n.PTR, n.PTR, n.PTR)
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
            no_input = stack.enter_context(open(os.devnull, "rb"))
            input_handle = msvcrt.get_osfhandle(no_input.fileno())
            os.set_handle_inheritable(input_handle, True)
            source, sink = n.pipe(stack)
            n.check(n.HandleInfo(source.handle, 1, 0))
            handles = [input_handle, sink.handle]
            sink_handle = sink.handle
            stream = stack.enter_context(paths["stream.bin"].open("xb"))
            stream_bytes = 0

            def collect_stream():
                nonlocal stream_bytes
                available = n.DWORD()
                if not peek(source.handle, None, 0, None, n.OUT(available), None):
                    if n.ct.get_last_error() == n.ERROR_BROKEN_PIPE:
                        return
                    raise n.ct.WinError(n.ct.get_last_error())
                limit = CONFIG["science"]["record_bytes"]
                room = limit - stream_bytes
                if available.value > room:
                    report["stream_overflow"] = True
                take = min(available.value, room)
                if take:
                    chunk = n.read(source.handle, take)
                    stream.write(chunk)
                    stream.flush()
                    os.fsync(stream.fileno())
                    stream_bytes += len(chunk)
            info = n.ProcessInfo()
            command = n.ct.create_unicode_buffer(subprocess.list2cmdline(args))
            with n.attributes(job, handles) as attrs:
                startup = n.StartupEx()
                startup.startup.length, startup.startup.flags = n.ct.sizeof(startup), 0x100
                startup.startup.stdin = input_handle
                startup.startup.stdout = startup.startup.stderr = sink_handle
                startup.attributes = attrs
                n.check(n.CreateProcess(str(exe), command, None, None, True, creation_flags,
                                        None, str(ROOT), n.OUT(startup), n.OUT(info)))
            proc = stack.enter_context(n.Owned(info.process)).handle
            thread = stack.enter_context(n.Owned(info.thread)).handle
            sink.close()
            suspended = n.accounting(job)
            image = n.image(proc)
            if (Path(image).resolve() != exe or not n.in_job(proc, job)
                    or suspended["active"] != 1 or suspended["lifetime"] != 1
                    or monotonic() >= release_by):
                raise RuntimeError("suspended launcher identity or lifetime")
            # The complete suspension record is durable before any release.
            admitted, _, _, _ = validate_receipt(receipt, receipt_hash)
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
                collect_stream()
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
                if report["stream_overflow"]:
                    report["stop_reason"] = "STREAM_CAP"
                elif monotonic() >= hard:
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
            if "stream_bytes" in locals():
                collect_stream()
                report["stream_bytes"] = stream_bytes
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
                    and not report["stream_overflow"]
                    and report["job_final"]["lifetime"] == 2 and report.get("worker_signaled")
                    and report.get("resume_previous_count") == 1))



if __name__ == "__main__":
    try:
        if Path.cwd().resolve() != ROOT:
            raise ValueError("run from LCL root")
        if len(sys.argv) == 4 and sys.argv[1] == "--validate":
            validate_receipt(Path(sys.argv[2]).absolute(), sys.argv[3])
            sys.exit(0)
        if len(sys.argv) != 4:
            raise ValueError("expected receipt, digest and absolute stop tick")
        sys.exit(supervise(Path(sys.argv[1]).absolute(), sys.argv[2], int(sys.argv[3])))
    except Exception as error:
        # Do not produce an unbounded observer stream.
        if len(sys.argv) == 4 and sys.argv[1] != "--validate":
            receipt_path = Path(sys.argv[1]).absolute()
            qroot = ROOT / CONFIG["qualification"]["root"]
            if receipt_path.parent.parent == qroot and receipt_path.name == "admission.json":
                prefix = receipt_path.parent / "inert"
            elif receipt_path == ROOT / "runs" / (CONFIG["science"]["run_id"] + "-admission.json"):
                prefix = ROOT / "runs" / CONFIG["science"]["run_id"]
            else:
                sys.exit(2)
            write_new(prefix.with_name(prefix.name + "-fault.json"),
                      {"error": f"{type(error).__name__}: {str(error)[:512]}"})
        sys.exit(2)
