"""Native D400 initial allocation driver. Release must bind actual D.1 evidence."""

import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO/"tools")]

from d400_cpu import APP, RUNTIME, GIB, record, host_memory
from d397_run import Controller
from v5_native import execute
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
    "tools/v5_release.py","lcl/verify.py","lcl/__init__.py","tools/d399_freeze.py","tools/d397_worker.py",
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
        committed = subprocess.check_output(["git","-C",str(REPO),"show",obj["checkpoint"]+":"+evidence["path"]])
        if sha(committed)!=evidence["sha256"]:
            raise ValueError("Only committed independent review and admission bytes bind science")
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
        result=source_original(job,read(INPUTS["sources"])["jobs"][name],out,(out/"stop_request.json").exists)
    elif spec["phase"]=="cuts":
        frozen=out.parent/"FROZEN_SOURCE_MENU.json"
        if sha(frozen.read_bytes())!=spec["source_seal_sha256"]:
            raise ValueError("Source selection changed before restoration")
        menu=read(frozen)
        result=cut_original(job,read(INPUTS["history"])["jobs"][name],menu[name],out,(out/"stop_request.json").exists)
    else:
        raise ValueError("Unknown D400 phase")
    record(spec_path.with_suffix(".result.json"),result)


def available_limit(used, whole, margin_numerator=95):
    return whole*margin_numerator//100-used


def reserved_scope(out, phase):
    pending = []
    counted = 0
    reused = 0
    shape = "units_reserved" if phase == "sources" else "cut_slots_reserved"
    for reservation in out.rglob("*.reserved.json"):
        value=read(reservation)
        committed=reservation.with_name(reservation.name.replace(".reserved.json",".committed.json"))
        if committed.exists():
            row=read(committed)
            if phase=="cuts":
                reused+=row["codes"].count("H")
                counted+=row["count"]
            else:
                counted+=row["units"]
        else:
            pending.append(dict(path=str(reservation.relative_to(out)), amount=value[shape]))
    return dict(committed=counted,historical_joins=reused,unresolved=pending,
                conservative_debit=counted+sum(item["amount"] for item in pending))


def run_all(out, release_file):
    meter = Controller()
    started = meter.sample()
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
    if out.exists():
        raise ValueError("Initial science output already exists")
    # A different output path or release file cannot open another I.
    claim=REPO/"runs/D400-I-CLAIM.json"
    record(claim, {"task":"D400","allocation":"I","output":str(out),
                   "release_sha256":sha(release_file.read_bytes())})
    out.mkdir(exist_ok=False)
    r=read(INPUTS["roster"])
    if len(r["jobs"])!=INITIAL["originals"] or len({j["job"] for j in r["jobs"]})!=len(r["jobs"]):
        raise ValueError("Coverage or original identity outside this frozen menu")
    by_job=defaultdict(Counter)
    total=Counter()
    native_sum=Counter()
    menu={}
    outcomes={}
    seal_digest=None
    hold=None

    def combined(n=None,current=None):
        n=n or {}
        current=current or meter.sample()
        return dict(cpu_ms=(native_sum["cpu_100ns"]+n.get("user_100ns",0)+n.get("kernel_100ns",0)
                              +current["cpu_100ns"]-started["cpu_100ns"]+9999)//10000,
                    reads=native_sum["reads"]+n.get("read_bytes",0)+current["read_bytes"]-started["read_bytes"],
                    writes=native_sum["writes"]+n.get("write_bytes",0)+current["write_bytes"]-started["write_bytes"])

    record(out/"NATIVE_ALLOCATION.json",dict(visible=hardware,memory_bytes=memory,process_limit=WORKERS+4,
                  initial=INITIAL,individual=ORIGINAL,release_hash=sha(release_file.read_bytes()),
                  claim_hash=sha(claim.read_bytes())))
    for phase in ("sources","cuts"):
        for ordinal,job in enumerate(r["jobs"]):
            j=job["job"]
            count=by_job[j]
            prev=combined()
            cpu_hard=min(ORIGINAL["cpu_ms"]-count["cpu_ms"],INITIAL["cpu_ms"]-prev["cpu_ms"])*99//100
            wall_hard=min(ORIGINAL["wall_ms"]-count["wall_ms"],INITIAL["wall_ms"]-total["wall_ms"])*99//100
            if phase=="sources":
                wall_hard=min(wall_hard,(ORIGINAL["gpu_ms"]-count["gpu_ms"])*99//100,
                                          (INITIAL["gpu_ms"]-total["gpu_ms"])*99//100)
            read_hard=(INITIAL["reads"]-prev["reads"])*99//100
            write_hard=(INITIAL["writes"]-prev["writes"])*99//100
            logs_hard=INITIAL["logs"]-total["logs"]
            if (min(cpu_hard,wall_hard,read_hard,write_hard,logs_hard)<=0
                    or any(prev[k]>=INITIAL[k]*95//100 for k in ("cpu_ms","reads","writes"))
                    or any(count[k]>=ORIGINAL[k]*95//100 for k in ("cpu_ms","wall_ms","gpu_ms"))
                    or any(total[k]>=INITIAL[k]*95//100 for k in ("wall_ms","gpu_ms","logs"))):
                hold={"job":j,"phase":phase,"reason":"Bound reached before dispatch"}
                break
            limits=dict(processes=WORKERS+4,memory_bytes=memory,cpu_ms=cpu_hard,wall_ms=wall_hard,
                        read_stop_bytes=read_hard,write_stop_bytes=write_hard,
                        log_stop_bytes=min(logs_hard,16<<20))
            target=out/f"{phase}-{j}"
            target.mkdir(exist_ok=False)
            control=target/"launch.json"
            soft=target/"stop_request.json"
            spec=dict(phase=phase,job=j,original_ordinal=ordinal,release=str(release_file),
                      release_sha256=sha(release_file.read_bytes()),source_seal_sha256=seal_digest,limits=limits)
            record(control,spec)
            before=meter.sample()
            phase_start=time.perf_counter_ns()
            last_walk=0.0
            samples=Counter()
            prev_sample=None
            latest={}
            def observe(n):
                nonlocal last_walk,prev_sample
                latest.update(n)
                current=meter.sample()
                all_use=combined(n,current)
                phase_cpu=(current["cpu_100ns"]-before["cpu_100ns"]+n["user_100ns"]+n["kernel_100ns"]+9999)//10000
                elapsed=(time.perf_counter_ns()-phase_start+999999)//1000000
                if prev_sample is not None:
                    for k,v in all_use.items(): samples[k]=max(samples[k],v-prev_sample[k])
                prev_sample=all_use
                samples["number"]+=1
                samples["peak_active_native_processes"]=max(samples["peak_active_native_processes"],n["active_processes"])
                if soft.exists():
                    return
                reason=None
                if any(all_use[k]>=INITIAL[k]*95//100 for k in ("cpu_ms","reads","writes")):
                    reason="Initial combined host CPU or native/controller I/O soft bound"
                elif count["cpu_ms"]+phase_cpu>=ORIGINAL["cpu_ms"]*95//100:
                    reason="Original combined CPU soft bound"
                elif (count["wall_ms"]+elapsed>=ORIGINAL["wall_ms"]*95//100
                      or total["wall_ms"]+elapsed>=INITIAL["wall_ms"]*95//100
                      or phase=="sources" and (count["gpu_ms"]+elapsed>=ORIGINAL["gpu_ms"]*95//100
                                               or total["gpu_ms"]+elapsed>=INITIAL["gpu_ms"]*95//100)):
                    reason="Original or initial wall/device booking soft bound"
                elif sum(p.stat().st_size for p in target.glob("launch.std*"))+total["logs"]>=INITIAL["logs"]*95//100:
                    reason="Log soft bound"
                now=time.monotonic()
                if not reason and now-last_walk>=.2:
                    last_walk=now
                    if folder_size(out)>=min(INITIAL["retained"],INITIAL["growth"])*95//100:
                        reason="Retained evidence headroom guard"
                    elif shutil.disk_usage(out).free<40*GIB+(512<<20):
                        reason="Early storage floor and closeout reservation"
                    elif host_memory()["available"]<9*GIB:
                        reason="Early available host memory guard"
                if reason:
                    record(soft,{"reason":reason,"combined":all_use,"native":n,"requested_ms":elapsed})

            def emergency():
                if host_memory()["available"]<8*GIB:
                    return "Native available host memory emergency floor"
                if shutil.disk_usage(out).free<40*GIB:
                    return "Native storage and finalization emergency floor"
                return None

            native=execute([str(RUNTIME),"-I","-B",str(Path(__file__).resolve()),"child",str(control)],limits,
                            control.with_suffix(".stdout"),control.with_suffix(".stderr"),cwd=str(APP),env=dict(os.environ),
                            stop=emergency,observe=observe,poll_seconds=.02)
            m=native["measured"]
            native_sum.update(cpu_100ns=m["user_100ns"]+m["kernel_100ns"],reads=m["read_bytes"],writes=m["write_bytes"])
            after=meter.sample()
            used={"cpu_ms":(m["user_100ns"]+m["kernel_100ns"]+after["cpu_100ns"]-before["cpu_100ns"]+9999)//10000,
                  "wall_ms":native["wall_ms"],"logs":sum(p.stat().st_size for p in target.glob("launch.std*"))}
            q=reserved_scope(target,phase)
            if phase=="sources":
                used["gpu_profiled_ns"]=committed_gpu(target)
                used["gpu_ms"]=native["wall_ms"]
                if q["unresolved"] and (native["stop"] or native["exit_code"]):
                    # A process Job drain does not verify hardware completion
                    # of a lost Radeon ticket. Quarantine all follow-on work.
                    used["gpu_ms"]=ORIGINAL["gpu_ms"]-count["gpu_ms"]
            total.update({k:v for k,v in used.items() if k!="cpu_ms"})
            count.update(used)
            total.update(source_units=q["conservative_debit"]) if phase=="sources" else total.update(
                    fresh_placements=q["conservative_debit"]-q["historical_joins"])
            record(target/"NATIVE.json",dict(native=native, live_max_sample_delta=dict(samples),
                   account=used,combined=combined(),raw_lease_scope=q,soft=read(soft) if soft.exists() else None))
            if (any(total[k]>INITIAL[k] for k in ("wall_ms","gpu_ms","logs","source_units","fresh_placements"))
                    or any(combined()[k]>INITIAL[k] for k in ("cpu_ms","reads","writes"))
                    or any(count[k]>ORIGINAL[k] for k in ("cpu_ms","wall_ms","gpu_ms"))):
                hold={"job":j,"phase":phase,"reason":"Measured or conservative account requires limit review"}
                break
            result_path=control.with_suffix(".result.json")
            result=read(result_path) if result_path.exists() else None
            if (m["active_processes"] or native["stop"] or native["exit_code"] or result is None or
                    soft.exists() or result.get("guarded") or q["unresolved"]):
                hold={"job":j,"phase":phase,"reason":native["stop"] or
                      ((read(soft))["reason"] if soft.exists() else "Worker or receipt scope is unresolved"),
                      "raw_lease_scope":q,"drained_job_processes":m["active_processes"]==0}
                record(target/"HOLD.json",hold)
                break
            if phase=="sources":
                menu[j]={str(i):read(target/p) for i,p in enumerate(result["inventories"])}
                source_slots=sum(len(x["retained_sources"])+len(x["independent_additional_sources"]) for x in menu[j].values())
                units=result["used"]
                if source_slots>ORIGINAL["source_slots"] or units>ORIGINAL["source_units"] or units!=q["committed"]:
                    raise ValueError("Frozen sources exceeded or detached from their accounting scope")
                total.update(source_slots=source_slots)
            else:
                fresh=result["visited"]-result["counts"].get("H",0)
                if fresh>ORIGINAL["fresh_placements"] or result["visited"]!=q["committed"]:
                    raise ValueError("Fresh restoration accounting limit or binding mismatch")
            outcomes[f"{phase}/{j}"]=result
            record(target/"ACCOUNT.json",{"job":j,"activity":phase,"allocation_use":used,"result":result})
        if hold:
            break
        if phase=="sources":
            p=out/"FROZEN_SOURCE_MENU.json"
            record(p,menu)
            seal_digest=sha(p.read_bytes())
    size=folder_size(out)
    final_usage={**total,**combined(), "retained_bytes":size}
    if size>INITIAL["retained"] or size>INITIAL["growth"] or total["source_slots"]>INITIAL["source_slots"]:
        hold=hold or {"reason":"Final evidence size or source slot limit needs review"}
    record(out/"DISPOSITION.json",dict(task="D400",allocation="I",status="HOLD" if hold else "COMPLETE",
                hold=hold, resources=final_usage,original_accounts=by_job,
                dispositions=outcomes,source_seal_sha256=seal_digest,evidence="PROVISIONAL"))
    if hold:
        raise RuntimeError(hold)
    print(json.dumps(final_usage,sort_keys=True))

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
