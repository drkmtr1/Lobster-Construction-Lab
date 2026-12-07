"""Native D400 initial allocation driver. Release must bind actual D.1 evidence."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO/"tools")]

from d400_cpu import APP, RUNTIME, GIB, record, guarded_call, host_memory
from d400_science import DEVICE_CAP, WORKERS, cut_original, source_original
from v5_release import inventory, sha

CAPSULE = REPO/"evidence/validation/D400_EVO2_A7_COMPATIBILITY"
INPUTS = {name:CAPSULE/f"RETAINED_{name.upper()}.json" for name in ("roster","sources","history")}
INITIAL = dict(
    originals=12, source_slots=3072, source_units=1572864, fresh_placements=28016640,
    cpu_ms=345600000, wall_ms=21600000, gpu_ms=21600000, reads=256*GIB, writes=512*GIB,
    retained=8*GIB, growth=16*GIB, logs=128<<20,
)
ORIGINAL = dict(cpu_ms=28800000, wall_ms=3600000, gpu_ms=3600000,
                source_slots=256, source_units=131072, fresh_placements=2334720)
SOURCES = (
    "tools/d400_run.py","tools/d400_science.py","tools/d400_sources.py","tools/d400_retained.py",
    "tools/d400_cuts.py","tools/d400_gpu.py","tools/d400_cpu.py","tools/v5_native.py","tools/d397_run.py",
    "tools/v5_release.py","lcl/verify.py",
)


def git(*args):
    return subprocess.check_output(["git","-C",str(REPO),*args],timeout=30).decode().strip()


def input_hashes():
    return {name:sha(path.read_bytes()) for name,path in INPUTS.items()}


def source_hashes():
    return {name: sha((REPO/name).read_bytes()) for name in SOURCES}


def read(path):
    return json.loads(path.read_bytes())


def release_at(path):
    obj=read(path)
    if (obj["task"]!="D400" or obj["allocation"]!="I" or obj["disposition"]!="RELEASED"
            or obj["checkpoint"]!=git("rev-parse","HEAD")
            or obj["state_blob"]!=git("rev-parse","HEAD:STATE.md")
            or not git("show","HEAD:docs/LCL_DIRECTOR_POLICY_BASELINE.md").splitlines()[0].endswith("revision 12")
            or git("status","--porcelain","--","STATE.md","AGENTS.md","docs","chatgpt_project")
            or obj["inputs"]!=input_hashes() or obj["source_hashes"]!=source_hashes()
            or obj["installation"]!=inventory(APP)
            or obj["caps"]!=INITIAL or obj["original_caps"]!=ORIGINAL or obj["workers"]!=WORKERS
            or obj["explicit_device_bytes"]!=DEVICE_CAP):
        raise ValueError("Missing or stale actual D400 source, authority, resource or release binding")
    required={"authority","admission","math","retained_freeze","readiness","memory_and_drain"}
    if set(obj["bindings"]) != required:
        raise ValueError("Release lacks a required separate scope")
    seen=set()
    for evidence in obj["bindings"].values():
        local=(REPO/evidence["path"]).resolve()
        if (not local.is_relative_to(CAPSULE) or local in seen
                or sha(local.read_bytes())!=evidence["sha256"] or not git("ls-files","--",evidence["path"])):
            raise ValueError("The review/admission binding changed")
        seen.add(local)
    return obj


def folder_size(out):
    return sum(p.stat().st_size for p in out.rglob("*") if p.is_file())


def committed_gpu(path):
    receipts=path.glob("log-*/leases/permutations-*.committed.json")
    return sum(read(p)["measurement"]["measured_device_ns"] for p in receipts)


def child(spec_path):
    if sys.stdin.buffer.readline(32)!=b"contained\n":
        raise ValueError("Missing actual Windows Job launch handshake")
    out=spec_path.parent
    spec=read(spec_path)
    release_path=Path(spec["release"]).resolve(strict=True)
    if (not out.is_relative_to(REPO/"runs") or not out.parent.name.startswith("d400-I-")
            or sha(release_path.read_bytes())!=spec["release_sha256"] or Path.cwd()!=APP
            or Path(sys.executable).resolve()!=RUNTIME):
        raise ValueError("Unbound science worker or native environment")
    run=release_at(release_path)
    r=read(INPUTS["roster"])
    job=r["jobs"][spec["original_ordinal"]]
    name=job["job"]
    if name!=spec["job"] or not 1<=len(job["deletion_logs"])<=8 or job["order"]>96:
        raise ValueError("Science job differs from frozen named original")
    if spec["phase"]=="sources":
        result=source_original(job,read(INPUTS["sources"])["jobs"][name],out)
    elif spec["phase"]=="cuts":
        frozen=out.parent/"FROZEN_SOURCE_MENU.json"
        if sha(frozen.read_bytes())!=spec["source_seal_sha256"]:
            raise ValueError("Source selection changed before restoration")
        menu=read(frozen)
        result=cut_original(job,read(INPUTS["history"])["jobs"][name],menu[name],out)
    else:
        raise ValueError("Unknown D400 phase")
    record(spec_path.with_suffix(".result.json"),result)


def available_limit(used, whole, margin_numerator=95):
    return whole*margin_numerator//100-used


def audit_units(raw):
    t=raw["native"]
    m=t["measured"]
    c=raw["controller"]
    return {"cpu_ms":(m["user_100ns"]+m["kernel_100ns"]+c["cpu_100ns"]+9999)//10000,
            "wall_ms":t["wall_ms"],"reads":m["read_bytes"]+c["read_bytes"],
            "writes":m["write_bytes"]+c["write_bytes"]}


def run_all(out, release_file):
    release=release_at(release_file)
    if (not out.is_relative_to(REPO/"runs") or out.parent!=REPO/"runs" or not out.name.startswith("d400-I-")):
        raise ValueError("Specify a fresh initial-only allocation directory")
    live=git("ls-remote","origin","refs/heads/main").split()
    if live!=[release["checkpoint"],"refs/heads/main"]:
        raise ValueError("Live authority differs from the D400 release")
    hardware=host_memory()
    memory=min(96*GIB, hardware["physical"]*85//100, hardware["available"]-8*GIB)
    if not memory>0 or shutil.disk_usage(out.parent).free<40*GIB:
        raise ValueError("Native physical memory or closing storage headroom unavailable")
    out.mkdir(exist_ok=False)
    r=read(INPUTS["roster"])
    if len(r["jobs"])!=INITIAL["originals"] or len({j["job"] for j in r["jobs"]})!=len(r["jobs"]):
        raise ValueError("Coverage or original identity outside this frozen menu")
    by_job=defaultdict(Counter)
    total=Counter()
    menu={}
    outcomes={}
    seal_digest=None
    hold=None
    record(out/"NATIVE_ALLOCATION.json",dict(visible=hardware,memory_bytes=memory,process_limit=WORKERS+4,
                  initial=INITIAL,individual=ORIGINAL,release_hash=sha(release_file.read_bytes())))
    for phase in ("sources","cuts"):
        for ordinal,job in enumerate(r["jobs"]):
            j=job["job"]
            count=by_job[j]
            cpu=min(available_limit(count["cpu_ms"], ORIGINAL["cpu_ms"]),
                    available_limit(total["cpu_ms"], INITIAL["cpu_ms"]))
            wall=min(available_limit(count["wall_ms"], ORIGINAL["wall_ms"]),
                     available_limit(total["wall_ms"], INITIAL["wall_ms"]))
            if phase=="sources":
                # Exactly one Radeon queue and at most one submitted ticket.
                # The entire source-phase active wall is the conservative
                # booked time. Device profiling is reported separately.
                wall=min(wall,available_limit(count["gpu_ms"], ORIGINAL["gpu_ms"]),
                              available_limit(total["gpu_ms"], INITIAL["gpu_ms"]))
            read_stop=available_limit(total["reads"], INITIAL["reads"])
            write_stop=available_limit(total["writes"], INITIAL["writes"])
            log_stop=available_limit(total["logs"], INITIAL["logs"])
            if min(cpu,wall,read_stop,write_stop,log_stop)<=0:
                hold={"job":j,"phase":phase,"reason":"Bound reached before dispatch"}
                break
            limits=dict(processes=WORKERS+4,memory_bytes=memory,cpu_ms=cpu,wall_ms=wall,
                        read_stop_bytes=read_stop,write_stop_bytes=write_stop,
                        log_stop_bytes=min(log_stop,16<<20))
            target=out/f"{phase}-{j}"
            target.mkdir(exist_ok=False)
            control=target/"launch.json"
            spec=dict(phase=phase,job=j,original_ordinal=ordinal,release=str(release_file),
                      release_sha256=sha(release_file.read_bytes()),source_seal_sha256=seal_digest,limits=limits)
            record(control,spec)
            last_walk=0.0

            def stop():
                nonlocal last_walk
                now=time.monotonic()
                if shutil.disk_usage(out).free < 40*GIB:
                    return "Storage floor and closeout allocation guard"
                if now-last_walk>=.2:
                    last_walk=now
                    if folder_size(out)>=min(INITIAL["retained"],INITIAL["growth"])*95//100:
                        return "Retained evidence headroom guard"
                return None

            native=guarded_call(control,spec,stop,child_script=Path(__file__).resolve())
            used=audit_units(native)
            used["logs"]=control.with_suffix(".stdout").stat().st_size+control.with_suffix(".stderr").stat().st_size
            if phase=="sources":
                used["gpu_ms"]=used["wall_ms"]
                used["gpu_profiled_ns"]=committed_gpu(target)
            total.update(used)
            count.update(used)
            for metric in ("cpu_ms","wall_ms","gpu_ms","reads","writes","logs"):
                if total[metric]>INITIAL[metric] or (metric in ORIGINAL and count[metric]>ORIGINAL[metric]):
                    raise RuntimeError(f"D400 measured account exceeded {metric}")
            stop_reason=native["native"]["stop"]
            result=native["scheduler"]
            if native["native"]["measured"]["active_processes"] or stop_reason or native["native"]["exit_code"] or not result:
                hold={"job":j,"phase":phase,"reason":stop_reason or "Worker returned without a valid final receipt",
                      "conservative_uncertain_charge":"Outstanding science reservations remain isolated. No later work released."}
                record(target/"HOLD.json",hold)
                break
            if phase=="sources":
                menu[j]={str(i):read(target/p) for i,p in enumerate(result["inventories"])}
                source_slots=sum(len(x["retained_sources"])+len(x["independent_additional_sources"]) for x in menu[j].values())
                units=result["used"]
                if source_slots>ORIGINAL["source_slots"] or units>ORIGINAL["source_units"]:
                    raise ValueError("Frozen sources exceeded their accounting scope")
                total.update(source_slots=source_slots,source_units=units)
            else:
                fresh=result["visited"]-result["counts"].get("H",0)
                if fresh>ORIGINAL["fresh_placements"]:
                    raise ValueError("Fresh restoration limit exceeded")
                total.update(fresh_placements=fresh)
            outcomes[f"{phase}/{j}"]=result
            record(target/"ACCOUNT.json",{"job":j,"activity":phase,"allocation_use":used,"result":result})
        if hold:
            break
        if phase=="sources":
            p=out/"FROZEN_SOURCE_MENU.json"
            record(p,menu)
            seal_digest=sha(p.read_bytes())
    size=folder_size(out)
    if size>INITIAL["retained"] or size>INITIAL["growth"]:
        raise ValueError("Sealed D400 output exceeds admitted storage")
    record(out/"DISPOSITION.json",dict(task="D400",allocation="I",status="HOLD" if hold else "COMPLETE",
                hold=hold, resources=dict(total,retained_bytes=size),original_accounts=by_job,
                dispositions=outcomes,source_seal_sha256=seal_digest, evidence="PROVISIONAL"))
    if hold:
        raise RuntimeError(hold)
    print(json.dumps(dict(total),sort_keys=True))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="action",required=True)
    p=sub.add_parser("child")
    p.add_argument("spec",type=Path)
    p=sub.add_parser("run")
    p.add_argument("out",type=Path)
    p.add_argument("--release",type=Path,required=True)
    a=ap.parse_args()
    if a.action=="child":
        child(a.spec.resolve(strict=True))
    else:
        run_all(a.out.resolve(),a.release.resolve(strict=True))


if __name__=="__main__":
    sys.dont_write_bytecode=True
    main()
