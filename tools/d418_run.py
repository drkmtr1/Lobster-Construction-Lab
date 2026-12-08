"""One D418 allocation with isolated Windows Job leases and two dependent waves."""
import argparse
from collections import Counter, deque
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parent)]
from d403_run import Controller, runtime_files, sha
from d405_run import host_memory
from d409_run import GIB, MIB, Lease, total_cpu
from v5_native import Job
from d418_inputs import DOC, FIXTURE, SCIENCE, ROOT, TOTAL, caps, freeze, put, require, wire


SHARED = dict(memory=32*GIB,processes=32,user_cpu_ms=57_000_000)
INDIVIDUAL = dict(memory=GIB,processes=1,user_cpu_ms=1_160_000)
GUARDS = dict(cpu=55_000,wall=6_800,read=30*GIB,write=7*GIB,job_cpu=1140,
              job_wall=1720,job_read=44*MIB,job_write=22*MIB,drain=8)
ACCEPTANCE = "f9701eebdd047d59ae9d18c83688db2c3da7c3de"
ATTEMPT_NAMESPACE = ROOT/"runs/d418-port-6e44"
SOURCES = (
    "tools/d418_inputs.py","tools/d418_port.py","tools/d418_worker.py","tools/d418_run.py",
    "tools/d418_controls.py","tools/d417_geometry.py",
    "tools/d403_run.py","tools/d403_signed.py","tools/d405_run.py","tools/d409_run.py","tools/v5_native.py",
    "lcl/__init__.py","lcl/model.py","lcl/verify.py",
)
RECORDS = ("D417_ACCEPTANCE.md","D418_ISSUED_PACKET.txt","PROOFS.md","MATH_REVIEW.md","FROZEN.json",
           "FREEZE_REVIEW.md","CONTROLS.json","READINESS.md","ADMISSION.md")


def identities():
    runtime = Path(sys.executable).resolve().parent
    paths = [ROOT/p for p in SOURCES]+[DOC/p for p in RECORDS]+runtime_files()
    paths.extend(runtime/p for p in (
        "Lib/argparse.py","Lib/collections/__init__.py","Lib/ctypes/wintypes.py","Lib/subprocess.py",
        "Lib/pathlib/__init__.py","Lib/shutil.py","Lib/re/__init__.py","Lib/encodings/utf_8.py",
        "DLLs/_hashlib.pyd","DLLs/_ctypes.pyd","DLLs/libcrypto-3.dll","DLLs/libffi-8.dll",
        "vcruntime140.dll","vcruntime140_1.dll",
    ))
    return {(path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else
             "runtime/"+path.relative_to(runtime).as_posix()):sha(path) for path in paths}


def binding(frozen, out, allocation):
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()
    head = git("rev-parse","HEAD")
    require(git("ls-remote","origin","refs/heads/main").split()==[head,"refs/heads/main"],
            "Unverified terminal authority")
    require(not git("status","--porcelain") and git("merge-base",ACCEPTANCE,head)==ACCEPTANCE,
            "Dirty or unbound execution checkout")
    require(allocation=="I" and out==ATTEMPT_NAMESPACE/"I","Only the bound I release is available")
    require(sha(frozen)==sha(DOC/"FROZEN.json"),"Freeze does not match tracked admission")
    return dict(main=head,freeze=sha(frozen),output=out.relative_to(ROOT).as_posix(),allocation=allocation,
                shared=SHARED,individual=INDIVIDUAL,guards=GUARDS,sources=identities())


def bytes_tree(directory):
    return sum(path.stat().st_size for path in directory.rglob("*") if path.is_file())


def launch(frozen, out, *, admitted=None, mode="science", fixture_guards=None):
    raw = frozen.read_bytes()
    scope = json.loads(raw)
    identity = sha(frozen)
    science = mode=="science"
    require(not out.exists() and out.is_relative_to(ROOT/"runs"),"Fresh ignored output required")
    require(scope["purpose"]==(SCIENCE if science else FIXTURE),"Science and disposable inputs are distinct")
    if science:
        require(admitted==identity and wire(scope)==wire(freeze()) and fixture_guards is None,
                "Unauthorized or altered scientific freeze")
        require(out==ATTEMPT_NAMESPACE/"I" and not any((out.parent/r).exists() for r in ("I","R1","R2","R3")),
                "Allocation namespace already used")
    bounds,_ = caps(scope)
    available = host_memory()
    width = min(32,os.process_cpu_count() or 1,len(bounds),
                min(available["available"],available["page_available"])//GIB-2)
    require(width>0 and shutil.disk_usage(out.parent).free>=29*GIB,"Insufficient native headroom")
    guards = GUARDS | (fixture_guards or {})
    ctr = Controller()
    start = ctr.read()
    tick = time.monotonic()
    out.mkdir()
    active, sealed, receipts, missing = {},{},{},{}
    banks={key:(ROOT/v["path"],v["sha256"]) for key,v in scope["existing"].items()}
    counts = Counter()
    reserved_missing = {}
    peak = 0
    active_peak = 0
    wave_peaks = {}
    pause = reason = None
    unentered = []
    prior = sum(bytes_tree(out.parent/a) for a in ("R1","R2","R3") if (out.parent/a).exists())

    def combined(native):
        own = ctr.read()
        return dict(cpu_100ns=own["cpu_100ns"]-start["cpu_100ns"]+native["user_100ns"]+native["kernel_100ns"],
                    read=own["read"]-start["read"]+native["read_bytes"],
                    write=own["write"]-start["write"]+native["write_bytes"],
                    peak_commit=own["peak_commit"]+native["peak_tree_commit"])

    def shared_guard(native):
        totals = combined(native)
        if totals["cpu_100ns"]>=guards["cpu"]*10**7 or time.monotonic()-tick>=guards["wall"]:
            return "shared_scientific_time"
        if totals["read"]>=guards["read"] or totals["write"]>=guards["write"]:
            return "shared_native_io"
        if (shutil.disk_usage(out).free<27*GIB or prior+totals["write"]>=18*GIB
                or host_memory()["available"]<2*GIB or host_memory()["page_available"]<2*GIB
                or totals["peak_commit"]>=33*GIB):
            return "shared_storage_or_commit_headroom"
        return None

    with Job(**SHARED) as container:
        def wave(name, rows):
            nonlocal pause,reason,peak,active_peak
            tasks = deque(rows)
            leased_peak = 0
            sampled_peak = 0
            while active or (tasks and pause is None):
                now = time.monotonic()
                if pause is None:
                    reason = shared_guard(container.sample())
                    if reason:
                        pause = now
                while tasks and len(active)<width and pause is None:
                    kind,key,bank_path,bank_hash = tasks.popleft()
                    command = [sys.executable,"-I","-B",str(ROOT/"tools/d418_worker.py"),
                               str(frozen),identity,str(out/key),kind,key,str(bank_path),bank_hash,mode]
                    active[key] = (kind,Lease(container,out/key,command,INDIVIDUAL))
                    peak = max(peak,len(active))
                    leased_peak = max(leased_peak,len(active))
                    live = container.sample()["active_processes"]
                    sampled_peak = max(sampled_peak,live)
                    active_peak = max(active_peak,live)
                for key,(kind,lease) in list(active.items()):
                    if lease.proc.poll() is not None:
                        native = lease.seal(start["peak_commit"])
                        measure = native["measured"]
                        native["within_D418"] = (total_cpu(measure)<=1200 and native["elapsed"]<=1800
                                                 and measure["read_bytes"]<=64*MIB and measure["write_bytes"]<=32*MIB
                                                 and measure["peak_tree_commit"]<=GIB
                                                 and native["evidence_before_seal"]<=15*MIB-65536)
                        sealed[key] = native
                        del active[key]
                        path = lease.path/"RECEIPT.json"
                        if path.is_file() and native["exit_code"]==0:
                            data = json.loads(path.read_bytes())
                            require(data["key"]==key and data["freeze"]==identity,"Receipt identity mismatch")
                            require(all(k in bounds[key] and v<=bounds[key][k] for k,v in data["counts"].items()),
                                    "Job exceeded frozen reservation")
                            counts.update(data["counts"])
                            receipts[key] = sha(path)
                            if kind=="bank" and data["status"] in ("COMPLETE","PREFIX_432"):
                                bank = lease.path/"CORE_MAPS.json"
                                require(data["bank_sha256"]==sha(bank),"Core bank changed before sealing")
                                banks[key] = (bank,data["bank_sha256"])
                            if kind in ("paired","direct"):
                                require(data["selection_sha256"]==sha(lease.path/"SELECTION.json"),"Selection tape changed")
                        else:
                            missing[key] = native["reason"] or "worker_failure"
                            if science:
                                counts.update(bounds[key])
                                reserved_missing[key] = bounds[key]
                        if (not native["within_D418"] or (key in missing and not native["killed"])) and pause is None:
                            reason,pause = "unexpected_native_worker_disposition",now
                        continue
                    stats = lease.job.sample()
                    if mode=="force" and (lease.path/"ready").exists():
                        lease.terminate("disposable forced interruption")
                        continue
                    if pause is not None:
                        lease.pause(reason)
                    elif (total_cpu(stats)>=guards["job_cpu"] or now-lease.clock>=guards["job_wall"]
                          or stats["read_bytes"]>=guards["job_read"] or stats["write_bytes"]>=guards["job_write"]):
                        lease.pause("per_job_native_guard")
                    if (lease.paused is not None and now-lease.paused>=guards["drain"]
                        or total_cpu(stats)>=1165 or now-lease.clock>=1770
                        or stats["read_bytes"]>=58*MIB or stats["write_bytes"]>=28*MIB):
                        lease.terminate(lease.reason or "per_job_hard_native_guard")
                if active:
                    time.sleep(.025)
            unentered.extend((kind,key,"shared_stop") for kind,key,_,_ in tasks)
            wave_peaks[name] = dict(eligible=len(rows),leased=leased_peak,sampled_active=sampled_peak)

        first=[("bank",key,"-","-") for key in scope["banks"]]
        if mode in ("science","lifecycle"):
            first.extend(("borrow",r["key"],"-","-") for r in scope["borrowed"])
        wave("bank_and_borrow",first)
        if mode in ("science","lifecycle"):
            second=[]
            for kind in ("paired","direct"):
                for r in scope[kind]:
                    if r["core"] in banks:
                        second.append((kind,r["key"],*banks[r["core"]]))
                    else:
                        unentered.append((kind,r["key"],"independent_bank_not_sealed"))
            wave("paired_and_direct",second)
        final = container.sample()
        require(not final["active_processes"],"Undrained native Job allocation")
    totals = combined(final)
    retained = bytes_tree(out)
    elapsed = time.monotonic()-tick
    within = (totals["cpu_100ns"]<=60_000*10**7 and elapsed<=7200 and totals["read"]<=32*GIB
              and totals["write"]<=8*GIB-MIB and totals["peak_commit"]<=34*GIB and retained<=4*GIB-MIB
              and prior+retained<=20*GIB-MIB and peak<=32 and shutil.disk_usage(out).free>=24*GIB+MIB
              and all(x["within_D418"] for x in sealed.values()) and all(counts[k]<=v for k,v in TOTAL.items()))
    native = dict(freeze=identity,mode=mode,counts=dict(counts),banks={k:[p.relative_to(ROOT).as_posix(),h] for k,(p,h) in banks.items()},
                  receipts=receipts,elapsed=elapsed,
                  combined=totals,worker_account=final,initial_memory=available,width=width,peak=peak,
                  active_peak=active_peak,wave_peaks=wave_peaks,logical_processors=os.process_cpu_count(),
                  retained_before_seal=retained,packet_previous_bytes=prior,shared=SHARED,
                  individual=INDIVIDUAL,guards=guards,reason=reason,missing=missing,
                  reserved_missing=reserved_missing,unentered=unentered,roles=sealed,
                  free_at_seal=shutil.disk_usage(out).free,within_allocation=within)
    put(out/"NATIVE.json",native)
    return native


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("frozen",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--release",type=Path,required=True)
    args = parser.parse_args()
    frozen,out = args.frozen.resolve(),args.out.resolve()
    grant = json.loads(args.release.read_bytes())
    require(grant==binding(frozen,out,grant["allocation"]),"Release/runtime identity drift")
    result = launch(frozen,out,admitted=grant["freeze"])
    print(json.dumps({k:v for k,v in result.items() if k not in ("roles","receipts")}))
    require(result["within_allocation"],"Native limit or unsealed run requires disposition")


if __name__=="__main__":
    main()
