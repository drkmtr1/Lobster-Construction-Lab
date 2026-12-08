"""D419 two-wave Windows Job release. Both waves share one reservation per role."""
import argparse
from collections import Counter, deque
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.parse import quote

tools = Path(__file__).resolve().parent
sys.path[:0] = [str(tools),str(tools.parent)]
from d403_run import Controller, runtime_files, sha
from d405_run import host_memory
from d409_run import GIB, MIB, Lease, total_cpu
from v5_native import Job
from d419_inputs import ACCEPTANCE, AGGREGATE, ALLOCATION, DOC, FIXTURE, ROOT, SCIENCE, budgets, freeze, put, require, wire
import d419_growth


SHARED = dict(memory=32*GIB,processes=32,user_cpu_ms=19_000_000)
GUARDS = dict(cpu=18500,wall=1740,read=15*GIB,write=18*GIB,
              job_cpu=570,job_wall=860,job_read=112*MIB,job_write=224*MIB,drain=6)
SOURCES = (
    "tools/d419_inputs.py","tools/d419_growth.py","tools/d419_worker.py","tools/d419_run.py","tools/d419_controls.py",
    "tools/d403_run.py","tools/d403_signed.py","tools/d405_run.py","tools/d409_run.py","tools/v5_native.py",
    "lcl/__init__.py","lcl/model.py","lcl/verify.py",
)
RECORDS = ("ISSUED_SCOPE.md","DECISION.md","PROOFS.md","MATH_REVIEW.md","FROZEN.json",
           "FREEZE_REVIEW.md","CONTROLS.json","READINESS.md","ADMISSION.md")


def phase_key(key,phase):
    """Reversibly encode literal role names as Windows-safe components."""
    return quote(key,safe="")+"-"+phase


def allocation_records(out):
    require(out.parent==ALLOCATION and out.name in ("I","R1") and not out.exists() and
            not any((out.parent/r).exists() for r in ("R2","R3")),"Unbound or already spent allocation")
    if out.name=="R1":
        recovery = json.loads((DOC/"RECOVERY_R1.json").read_bytes())
        initial = out.parent/"I"
        require(initial.is_dir() and recovery["allocation"]=="R1" and recovery["invalidated"]=="I" and
                recovery["freeze"]==sha(DOC/"FROZEN.json") and recovery["independent_review"]=="PASS",
                "Replacement has no reviewed initial invalidation")
        observed = {p.relative_to(initial).as_posix():sha(p) for p in initial.rglob("*") if p.is_file()}
        require(observed==recovery["failed_files"],"Invalidated attempt bytes changed")
        return ("RECOVERY_R1.json","RECOVERY_R1.md","CONTROLS_R1.json")
    require(not (out.parent/"R1").exists(),"Replacement namespace already used")
    return ()


def binding(roster,out):
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()
    head = git("rev-parse","HEAD")
    require(git("ls-remote","origin","refs/heads/main").split()==[head,"refs/heads/main"] and
            git("merge-base",ACCEPTANCE,head)==ACCEPTANCE and not git("status","--porcelain"),
            "Unverified live clean D419 authority")
    require(len([w for w in git("worktree","list","--porcelain").splitlines() if w.startswith("worktree ")])==1,
            "Sole execution checkout required")
    records = RECORDS + allocation_records(out)
    require(roster==DOC/"FROZEN.json","Expected tracked original freeze")
    require(sha(roster)==sha(DOC/"FROZEN.json"),"Freeze does not match tracked admission")
    runtime = Path(sys.executable).resolve().parent
    runtime_paths = list(runtime_files())+[runtime/p for p in (
        "Lib/argparse.py","Lib/collections/__init__.py","Lib/ctypes/wintypes.py","Lib/subprocess.py",
        "Lib/pathlib/__init__.py","Lib/shutil.py","Lib/re/__init__.py","Lib/encodings/utf_8.py","Lib/gzip.py",
        "DLLs/_hashlib.pyd","DLLs/_ctypes.pyd","DLLs/libcrypto-3.dll","DLLs/libffi-8.dll",
        "vcruntime140.dll","vcruntime140_1.dll",
    )]
    inputs = set([ROOT/p for p in SOURCES]+[DOC/p for p in records]+runtime_paths)
    for module in tuple(sys.modules.values()):
        for attribute in ("__file__","__cached__"):
            path = getattr(module,attribute,None)
            if path is not None:
                path = Path(path).resolve()
                if path.is_relative_to(runtime) and path.is_file():
                    inputs.add(path)
    hashes = {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
               "runtime/"+p.relative_to(runtime).as_posix()):sha(p) for p in inputs}
    return dict(main=head,freeze=sha(roster),output=out.relative_to(ROOT).as_posix(),allocation=out.name,
                sources=hashes,shared=SHARED,guards=GUARDS)


def bytes_tree(directory):
    return sum(p.stat().st_size for p in directory.rglob("*") if p.is_file())


def launch(roster,out,*,admitted=None,mode="science",fixture_guards=None):
    science = mode=="science"
    identity = sha(roster)
    scope = json.loads(roster.read_bytes())
    require(out.is_relative_to(ROOT/"runs") and not out.exists(),"Exclusive ignored output required")
    require(scope["purpose"]==(SCIENCE if science else FIXTURE),"Fixture/science mismatch")
    if science:
        allocation_records(out)
        require(admitted==identity and wire(scope)==wire(freeze()) and
                fixture_guards is None,"Unadmitted input or guard")
    bounds, reservations = budgets(scope)
    guards = GUARDS | (fixture_guards or {})
    memory = host_memory()
    width = min(len(bounds),32,os.process_cpu_count() or 1,
                min(memory["available"],memory["page_available"])//GIB-2)
    require(width>0 and shutil.disk_usage(out.parent).free>=49*GIB,"Insufficient free disk or commitment")
    prior = sum(bytes_tree(out.parent/a) for a in ("I","R1","R2","R3") if (out.parent/a).exists())
    require(prior<32*GIB,"Packet storage already spent")
    controller = Controller()
    beginning = controller.read()
    started = time.monotonic()
    out.mkdir()
    active, native, source, final, lost, received = {},{},{},{},{},{}
    unentered, peaks = [],{}
    shared_stop = None

    def combined(worker):
        own = controller.read()
        return dict(cpu=(own["cpu_100ns"]-beginning["cpu_100ns"])/10**7+total_cpu(worker),
                    read=own["read"]-beginning["read"]+worker["read_bytes"],
                    write=own["write"]-beginning["write"]+worker["write_bytes"],
                    peak=own["peak_commit"]+worker["peak_tree_commit"])

    def limit_reason(sample):
        used = combined(sample)
        if used["cpu"]>=guards["cpu"] or time.monotonic()-started>=guards["wall"]:
            return "scientific_time"
        if used["read"]>=guards["read"] or used["write"]>=guards["write"]:
            return "shared_native_io"
        # The retained per-role output cap also gives a static allocation storage bound.
        live_memory = host_memory()
        if (shutil.disk_usage(out).free<46*GIB or used["peak"]>=33*GIB or
                min(live_memory["available"],live_memory["page_available"])<2*GIB):
            return "drain_headroom"
        return None

    def earlier(key):
        done = native.get(phase_key(key,"source"))
        if not done:
            return dict(cpu=0,wall=0,read=0,write=0,evidence=0)
        used = done["measured"]
        return dict(cpu=total_cpu(used),wall=done["elapsed"],read=used["read_bytes"],
                    write=used["write_bytes"],evidence=done["evidence_before_seal"]+65536)

    def with_prior(prior_job, stats, elapsed, evidence=0):
        return dict(cpu=prior_job["cpu"]+total_cpu(stats),wall=prior_job["wall"]+elapsed,
                    read=prior_job["read"]+stats["read_bytes"],write=prior_job["write"]+stats["write_bytes"],
                    evidence=prior_job["evidence"]+evidence)

    def read_receipt(path,key,phase):
        receipt = json.loads(path.read_bytes())
        require((receipt["key"],receipt["phase"],receipt["freeze"])==(key,phase,identity),
                "Stale or altered worker receipt")
        limit = bounds[key]
        require(all(k in limit and type(v) is int and 0<=v<=limit[k] for k,v in receipt["counts"].items()),
                "Worker exceeded frozen reserve")
        return receipt

    with Job(**SHARED) as container:
        def wave(phase,queue):
            nonlocal shared_stop
            pending = deque(queue)
            peak, sampled = 0,0
            while active or (pending and shared_stop is None):
                now = time.monotonic()
                if shared_stop is None:
                    shared_stop = limit_reason(container.sample())
                while pending and len(active)<width and shared_stop is None:
                    key = pending.popleft()
                    previous = earlier(key) if phase=="growth" else dict(cpu=0,wall=0,read=0,write=0,evidence=0)
                    if any(previous[f]>=guards["job_"+f] for f in ("cpu","wall","read","write")):
                        unentered.append([key,phase,"role continuation reservation unavailable"])
                        continue
                    leaf = phase_key(key,phase)
                    bank = out/phase_key(key,"source")/"BANK.json"
                    bank_hash = source[key]["bank"] if phase=="growth" else "-"
                    command = [sys.executable,"-I","-B",str(tools/"d419_worker.py"),str(roster),identity,
                               str(out/leaf),key,phase,str(bank),bank_hash,mode]
                    hard_cpu = max(1,int((585-previous["cpu"])*1000))
                    active[leaf]=(key,previous,Lease(container,out/leaf,command,
                                                    dict(memory=GIB,processes=1,user_cpu_ms=hard_cpu)))
                    peak = max(peak,len(active))
                    sampled = max(sampled,container.sample()["active_processes"])
                for leaf,(key,previous,lease) in list(active.items()):
                    if lease.proc.poll() is not None:
                        measured = lease.seal(beginning["peak_commit"])
                        totals = with_prior(previous,measured["measured"],measured["elapsed"],
                                            measured["evidence_before_seal"]+65536)
                        measured["within_D419"] = (totals["cpu"]<=600 and totals["wall"]<=900 and
                            totals["read"]<=128*MIB and totals["write"]<=256*MIB and
                            totals["evidence"]<=64*MIB and measured["measured"]["peak_tree_commit"]<=GIB)
                        native[leaf]=measured
                        del active[leaf]
                        receipt_path=lease.path/"RECEIPT.json"
                        if receipt_path.is_file() and measured["exit_code"]==0:
                            receipt=read_receipt(receipt_path,key,phase)
                            received[leaf]=sha(receipt_path)
                            if phase=="source":
                                if "bank" in receipt:
                                    require(receipt["bank"]==sha(lease.path/"BANK.json"),"Unsealed source bank")
                                source[key]=receipt
                            else:
                                require(receipt["bank"]==source[key]["bank"] and
                                        receipt["raw"]==sha(lease.path/"GROWTH.jsonl.gz"),"Unsealed growth evidence")
                                final[key]=receipt
                        else:
                            lost[leaf]=measured["reason"] or "worker_failure"
                            if not measured["killed"]:
                                shared_stop = "unexpected_worker_failure"
                        if not measured["within_D419"]:
                            shared_stop = "native_role_envelope"
                        continue
                    if mode=="force" and (lease.path/"ready").exists() and not lease.killed:
                        lease.terminate("disposable_forced_interrupt")
                        continue
                    use = with_prior(previous,lease.job.sample(),now-lease.clock)
                    if shared_stop or any(use[f]>=guards["job_"+f] for f in ("cpu","wall","read","write")):
                        lease.pause(shared_stop or "native_role_guard")
                    if not lease.killed and (lease.paused is not None and now-lease.paused>=guards["drain"]
                            or use["cpu"]>=587 or use["wall"]>=884 or use["read"]>=124*MIB
                            or use["write"]>=248*MIB):
                        lease.terminate(lease.reason or "hard_native_guard")
                if active:
                    time.sleep(.025)
            unentered.extend([key,phase,shared_stop] for key in pending)
            peaks[phase]=dict(leased=peak,active=sampled)

        keys = [r["key"] for r in scope["roles"]]
        wave("source",keys)
        grown = [key for key in keys if source.get(key,{}).get("count",0)>0]
        if mode in ("science","lifecycle"):
            wave("growth",grown)
            unentered.extend([key,"growth","no sealed source bank with a retained map"] for key in keys if key not in grown)
        sample = container.sample()
        require(sample["active_processes"]==0,"Worker Job failed to drain")
    elapsed = time.monotonic()-started
    used = combined(sample)
    retained = bytes_tree(out)
    charges = Counter()
    for key in keys:
        if any(phase_key(key,phase) in lost for phase in ("source","growth")):
            charges.update(bounds[key])
        else:
            charges.update(final.get(key,source.get(key,{})).get("counts",{}))
    hard_ok = (used["cpu"]<=20000 and elapsed<=1800 and used["read"]<=16*GIB and
               used["write"]<=20*GIB-MIB and used["peak"]<=34*GIB and retained<=5*GIB-MIB
               and prior+retained<=32*GIB-MIB and retained<=8*GIB-MIB and
               shutil.disk_usage(out).free>=40*GIB+MIB and all(r["within_D419"] for r in native.values())
               and all(charges[k]<=v for k,v in AGGREGATE.items()))
    result = dict(mode=mode,freeze=identity,elapsed=elapsed,counters=charges,reservations=reservations,
                  within_allocation=hard_ok,native=native,source=source,growth=final,receipt_hashes=received,
                  lost=lost,unentered=unentered,peaks=peaks,safe_width=width,usable_logical=os.process_cpu_count(),
                  physical=used,shared_job=sample,retained_before_seal=retained,
                  packet_prior_bytes=prior,free_at_seal=shutil.disk_usage(out).free,stop=shared_stop)
    put(out/"NATIVE.json",result)
    return result


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("out",type=Path)
    ap.add_argument("--release",type=Path,required=True)
    ap.add_argument("--bind-only",action="store_true")
    args=ap.parse_args()
    roster=DOC/"FROZEN.json"
    out=args.out.resolve()
    grant=binding(roster,out)
    if args.bind_only:
        require(args.release.resolve().is_relative_to(ROOT/"runs"),"Release must be local")
        print(put(args.release,grant))
    else:
        require(grant==json.loads(args.release.read_bytes()),"Changed release or runtime")
        result=launch(roster,out,admitted=grant["freeze"])
        print(json.dumps({k:result[k] for k in ("within_allocation","elapsed","counters","stop","peaks")}))
        require(result["within_allocation"],"Native allocation requires disposition")


if __name__=="__main__":
    main()
