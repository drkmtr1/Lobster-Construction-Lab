"""Initial D398 controller. All source phases seal before any lift phase."""
import ctypes as ct
from ctypes import wintypes as wt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from d397_run import APP, PYTHON, Controller, exclusive, file_sha
from d398_worker import MIB, wire
from v5_native import execute, windows_call

ROOT = Path(__file__).resolve().parent.parent
CAPSULE = ROOT/"evidence"/"validation"/"D398_SHARED_CUT_SELECTION"
GIB = 1 << 30
GUARDS = {"memory_bytes":GIB, "processes":3, "cpu_ms":540000, "wall_ms":840000,
          "read_stop_bytes":448*MIB, "write_stop_bytes":896*MIB, "log_stop_bytes":MIB}
BOOK = {"cpu_100ns":1_000_000, "wall_ms":100, "read_bytes":2*MIB, "write_bytes":2*MIB}
LIMITS = {"cpu_100ns":600*10_000_000,"wall_ms":900_000,
          "read_bytes":512*MIB,"write_bytes":GIB,"logs":2*MIB,"raw":128*MIB,
          "combined_commit":GIB+256*MIB}


class Memory(ct.Structure):
    _fields_ = [("size",wt.DWORD),("faults",wt.DWORD)] + [
        (name,ct.c_size_t) for name in (
            "peak_ws","ws","peak_paged","paged","peak_nonpaged","nonpaged",
            "pagefile","peak_pagefile","private")]


def memory_reader(handle):
    read = windows_call(ct.WinDLL("psapi",use_last_error=True), "GetProcessMemoryInfo", wt.BOOL,
                        wt.HANDLE,ct.POINTER(Memory),wt.DWORD)
    def sample():
        m = Memory()
        m.size = ct.sizeof(m)
        if not read(handle,ct.byref(m),m.size):
            raise ct.WinError(ct.get_last_error())
        return m.private,m.peak_pagefile
    return sample


def bindings():
    paths = {n:CAPSULE/n for n in ("D397_ACCEPTANCE.md","FROZEN.json","PROOFS.md","MATH_REVIEW.md",
             "GRAMMAR.md","REGISTRATION.md","ADMISSION.md","READINESS.md","CONTROLS.json","DECISION.md")}
    paths.update({n:ROOT/"tools"/n for n in ("d398_worker.py","d398_run.py","d398_controls.py",
                                            "d397_worker.py","d397_run.py","v5_native.py")})
    paths.update({n:PYTHON.parent/n for n in ("python.exe","python312.dll","python312.zip","python312._pth")})
    paths.update({"engine_graph.py":APP/"engine_graph.py","lcl.verify":ROOT/"lcl"/"verify.py",
                  "STATE":ROOT/"STATE.md","baseline":ROOT/"docs"/"LCL_DIRECTOR_POLICY_BASELINE.md",
                  "AGENTS":ROOT/"AGENTS.md","selection":ROOT/"docs"/"RESEARCH_SELECTION.md",
                  "execution":ROOT/"docs"/"RESEARCH_EXECUTION.md",
                  "context":ROOT/"docs"/"CONTEXT_PROTOCOL.md","operations":ROOT/"docs"/"OPERATIONS.md",
                  "capabilities":ROOT/"docs"/"V5_CAPABILITIES.md",
                  "packet_template":ROOT/"handoffs"/"RESEARCH_PACKET_TEMPLATE.md",
                  "controller_python":Path(sys.executable),
                  "controller_python_dll":Path(sys.executable).parent/"python313.dll"})
    return {n:file_sha(p) for n,p in paths.items()}


def checked_release(release, live):
    if release.get("mode") != "D398 initial" or release.get("status") != "RELEASED" or release.get("checkpoint") != live:
        raise ValueError("Wrong mode or stale authority")
    local = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    if local != live or release.get("files") != bindings():
        raise ValueError("Checkout or release identity drift")


def safe_headroom(out):
    return shutil.disk_usage(out).free >= 24*GIB+128*MIB


def residual_guards(prior, override):
    limits = dict(GUARDS if override is None else override)
    if prior:
        limits["cpu_ms"] -= (prior["cpu_100ns"]+BOOK["cpu_100ns"]+9999)//10000
        limits["wall_ms"] -= prior["wall_ms"]+BOOK["wall_ms"]
        limits["read_stop_bytes"] -= prior["read_bytes"]+BOOK["read_bytes"]
        limits["write_stop_bytes"] -= prior["write_bytes"]+BOOK["write_bytes"]
        limits["log_stop_bytes"] -= prior["logs"]
    if min(limits.values()) <= 0:
        return None
    return limits


def contained(job, out, phase, files, *, prior=None, catalog=None, fixture_stop=None, limits=None):
    out = out.resolve()
    limits = residual_guards(prior,limits)
    if limits is None:
        return {"phase":phase,"status":"UNVISITED","reason":"Prior occurrence spent the work guard"}
    out.mkdir()
    controller = Controller()
    own_memory = memory_reader(controller.handle)
    t0 = time.monotonic()
    before = controller.sample()
    parent = out.parent
    job_path = parent/"job.json"
    if phase == "source":
        exclusive(job_path,job)
    job_sha = file_sha(job_path)
    args = {"phase":phase,"output":str(out),"job":str(job_path),"job_sha":job_sha,
            "engine":str(APP/"engine_graph.py"),"engine_sha":files["engine_graph.py"],
            "consumer":str(ROOT/"tools"/"d397_worker.py"),"consumer_sha":files["d397_worker.py"]}
    if phase == "lift":
        if catalog is None:
            raise ValueError("Lift requires a globally sealed source catalog")
        args.update(catalog=str(catalog["path"].resolve()),catalog_sha=catalog["sha256"])
        if job_sha != catalog["job_sha"]:
            raise ValueError("Job identity after source seal differs")
    args_path = out/"args.json"
    exclusive(args_path,args)
    raw = out/"raw.jsonl"
    stdout,stderr = out/"stdout.txt",out/"stderr.txt"
    peak = own_memory()[1]
    active = 0
    sample = {}

    def observe(a):
        nonlocal peak,active
        sample.update(a)
        active = max(active,a["active_processes"])
        peak = max(peak,own_memory()[1]+a["peak_tree_commit"])

    def stop():
        current = controller.sample()
        if peak > LIMITS["combined_commit"]:
            return "controller plus Job commitment guard"
        for f in ("read_bytes","write_bytes"):
            if current[f]-before[f]+sample[f] >= limits[f.replace("_bytes","_stop_bytes")]:
                return "combined sampled native I/O guard"
        if current["cpu_100ns"]-before["cpu_100ns"]+sample["user_100ns"]+sample["kernel_100ns"] >= limits["cpu_ms"]*10000:
            return "combined sampled CPU guard"
        if not safe_headroom(out):
            return "storage floor guard"
        if fixture_stop and fixture_stop(raw):
            return "qualification interruption"
        return None

    if not safe_headroom(out):
        raise RuntimeError("Insufficient free storage")
    result = execute([str(PYTHON),"-I","-B",str(ROOT/"tools"/"d398_worker.py"),
                      str(args_path),file_sha(args_path)],limits,stdout,stderr,cwd=out,
                     env=os.environ.copy(),stop=stop,observe=observe)
    a = result["measured"]
    after = controller.sample()
    peak = max(peak,own_memory()[1]+a["peak_tree_commit"])
    usage = {"cpu_100ns":a["user_100ns"]+a["kernel_100ns"]+after["cpu_100ns"]-before["cpu_100ns"],
             "wall_ms":round((time.monotonic()-t0)*1000),
             "read_bytes":a["read_bytes"]+after["read_bytes"]-before["read_bytes"],
             "write_bytes":a["write_bytes"]+after["write_bytes"]-before["write_bytes"],
             "logs":stdout.stat().st_size+stderr.stat().st_size,
             "raw":raw.stat().st_size if raw.is_file() else 0,"combined_commit":peak}
    charged = {k:(max(usage[k],prior[k]) if k=="combined_commit" else usage[k]+prior[k])
               if prior else usage[k] for k in usage}
    violated = any(charged[k]+BOOK.get(k,0) > LIMITS[k] for k in charged)
    if a["peak_tree_commit"] > GIB or a["active_processes"] or active > limits["processes"]:
        violated = True
    status = ("INVALID" if violated or (result["exit_code"] and result["stop"] is None)
              else "INCOMPLETE" if result["stop"] or result["exit_code"] else "COMPLETE")
    receipt = {"phase":phase,"status":status,"native":result,"usage":usage,"cumulative":charged,
               "closeout_reserve":BOOK,"limits":limits,"peak_sampled_job_active":active,"job_sha":job_sha}
    exclusive(out/"native.json",receipt)
    return receipt


def terminal_catalog(jobdir, receipt):
    path = jobdir/"source"/"sources.json"
    if receipt["status"] != "COMPLETE" or path.stat().st_size > MIB:
        raise ValueError("Source catalog is outside its seal envelope")
    body = path.read_bytes()
    catalog = json.loads(body)
    with (jobdir/"source"/"raw.jsonl").open("rb") as stream:
        end = stream.seek(0,2)
        stream.seek(max(0,end-1024))
        tail = stream.read()
    terminal = json.loads(tail.splitlines()[-1])
    if not tail.endswith(b"\n") or terminal != {
        "type":"terminal","counts":catalog["counts"],"operations":catalog["operations"]
    } or catalog["job"] != jobdir.name or len(catalog["slots"]) != catalog["counts"]["final"]:
        raise ValueError("Terminal source trace and catalog disagree")
    return {"path":path,"sha256":hashlib.sha256(body).hexdigest(),"job_sha":receipt["job_sha"]}


def main():
    release_file,output = map(Path,sys.argv[1:])
    release = json.loads(release_file.read_bytes())
    live = subprocess.check_output(["git","ls-remote","origin","refs/heads/main"],
                                  cwd=ROOT,text=True).split()
    if len(live) != 2 or live[1] != "refs/heads/main":
        raise RuntimeError("Unable to reconcile live main")
    checked_release(release,live[0])
    jobs = json.loads((CAPSULE/"FROZEN.json").read_bytes())["jobs"]
    if [j["job"] for j in jobs] != ["00012-single","00014-single","00020-single","00022-single",
                                  "control-N4","control-N5"]:
        raise ValueError("Frozen register differs from exact comparison")
    if output.resolve() != (ROOT/"runs"/"d398-I").resolve():
        raise ValueError("Use the exclusive issued initial allocation directory")
    output.mkdir()
    exclusive(output/"launch.json",{"release_sha256":file_sha(release_file),"checkpoint":live[0],
                                    "job_order":[j["job"] for j in jobs]})
    source = {}
    catalogs = {}
    lift = {}
    for j in jobs:
        name = j["job"]
        directory = output/name
        directory.mkdir()
        receipt = contained(j,directory/"source","source",release["files"])
        source[name] = receipt
        if receipt["status"] == "INVALID":
            break
        if receipt["status"] == "COMPLETE":
            catalogs[name] = terminal_catalog(directory,receipt)
    if len(source)==len(jobs) and all(r["status"]!="INVALID" for r in source.values()):
        exclusive(output/"source_seal.json",{"sha256":{name:z["sha256"] for name,z in catalogs.items()},
                  "status":{name:r["status"] for name,r in source.items()}})
        for j in jobs:
            name = j["job"]
            if name in catalogs:
                receipt = contained(j,output/name/"lift","lift",release["files"],
                                    prior=source[name]["cumulative"],catalog=catalogs[name])
                lift[name] = receipt
                if receipt["status"] == "INVALID":
                    break
    exclusive(output/"allocation.json",{"source":source,"lift":lift,
              "unevaluated":[j["job"] for j in jobs if j["job"] not in lift]})


if __name__ == "__main__":
    main()
