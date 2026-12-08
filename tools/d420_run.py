"""Local-only D420 native release with exclusive per-map leases."""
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

tools=Path(__file__).resolve().parent
sys.path[:0]=[str(tools),str(tools.parent)]
from d403_run import Controller, runtime_files, sha
from d405_run import host_memory
from d409_run import GIB, MIB, Lease, total_cpu
from v5_native import Job
from d420_inputs import ACCEPTANCE, AGGREGATE, ALLOCATION, DOC, FIXTURE, PRIOR, ROOT, SCIENCE, put, read, require, reservations
import d420_engine

SHARED=dict(memory=32*GIB,processes=32,user_cpu_ms=51_000_000)
INDIVIDUAL=dict(memory=GIB,processes=1,user_cpu_ms=112_000)
GUARDS=dict(cpu=51_000,wall=3520,read=14*GIB,write=18*GIB,job_cpu=106,job_wall=165,
            job_read=160*MIB,job_write=180*MIB,drain=6)
SOURCES=("tools/d420_inputs.py","tools/d420_engine.py","tools/d420_row_verifier.py","tools/d420_worker.py",
         "tools/d420_run.py","tools/d420_controls.py","tools/d419_retained_summary.py","tools/d403_run.py",
         "tools/d403_signed.py","tools/d405_run.py","tools/d409_run.py","tools/v5_native.py",
         "lcl/__init__.py","lcl/model.py","lcl/verify.py")
RECORDS=("ISSUED_PACKET.txt","DECISION.md","PROOFS.md","MATH_REVIEW.md","SOURCE_CUSTODY.json",
         "FROZEN.json","FREEZE_REVIEW.md","CONTROLS.json","READINESS.md","ADMISSION.md")

def slug(key):
    return quote(key,safe="")

def tree_bytes(path):
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def allocation_records(out):
    history=("I","R1","R2","R3")
    require(out.parent==ALLOCATION and out.name in history and not out.exists(),"Wrong or spent allocation")
    prior=history[:history.index(out.name)]
    require(all((out.parent/attempt).is_dir() for attempt in prior)
            and not any((out.parent/attempt).exists() for attempt in history[history.index(out.name):]),
            "Allocations must be exclusive and consecutive")
    records=[]
    for failed,replacement in zip(prior,history[1:]):
        source=DOC/f"RECOVERY_{replacement}.json"
        record=read(source)
        failed_dir=out.parent/failed
        actual={p.relative_to(failed_dir).as_posix():sha(p) for p in failed_dir.rglob("*") if p.is_file()}
        require((record["invalidated"],record["replacement"],record["independent_review"])==
                (failed,replacement,"PASS") and record["failed_files"]==actual,
                "Unreviewed invalidation or altered retained failure")
        records.append(source)
    return records


def release(roster,out):
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()
    head=git("rev-parse","HEAD")
    remote=git("ls-remote","origin","refs/heads/main").split()
    require(remote==[ACCEPTANCE,"refs/heads/main"] and git("merge-base",head,ACCEPTANCE)==ACCEPTANCE,
            "Live acceptance changed or local authority is unrelated")
    require(not git("status","--porcelain") and len([r for r in git("worktree","list","--porcelain").splitlines()
                                                   if r.startswith("worktree ")])==1,
            "Dirty or competing local execution checkout")
    require(roster==DOC/"FROZEN.json","Untracked original freeze")
    recovery=allocation_records(out)
    runtime=Path(sys.executable).resolve().parent
    paths={ROOT/p for p in SOURCES}|{DOC/p for p in RECORDS}|set(runtime_files())|set(recovery)
    paths|={PRIOR/p for p in ("D419_ACCEPTANCE.md","CUSTODY_R1.json","FROZEN.json","RESULTS.json")}
    paths|={runtime/p for p in ("vcruntime140.dll","vcruntime140_1.dll","DLLs/libcrypto-3.dll","DLLs/libffi-8.dll")}
    for module in tuple(sys.modules.values()):
        for attr in ("__file__","__cached__"):
            filename=getattr(module,attr,None)
            if filename:
                p=Path(filename).resolve()
                if p.is_relative_to(runtime) and p.is_file():
                    paths.add(p)
    bound={(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
            "runtime/"+p.relative_to(runtime).as_posix()):sha(p) for p in paths}
    return dict(local_main=head,live_acceptance=ACCEPTANCE,allocation=out.name,freeze=sha(roster),
                output=out.relative_to(ROOT).as_posix(),guard=GUARDS,individual=INDIVIDUAL,
                shared=SHARED,sources=bound,runtime=sys.version)


def launch(roster,out,*,admitted=None,mode="science",fixture_guards=None):
    science=mode=="science"
    scope=read(roster)
    identity=sha(roster)
    require(out.is_relative_to(ROOT/"runs") and not out.exists(),"Fresh ignored output required")
    require(scope["purpose"]==(SCIENCE if science else FIXTURE),"Fixture/science scope changed")
    if science:
        allocation_records(out)
        require(admitted==identity and fixture_guards is None and roster==DOC/"FROZEN.json","Unbound science")
    limits,reserved,vectors=reservations(scope)
    criteria=GUARDS|(fixture_guards or {})
    memory=host_memory()
    width=min(32,os.process_cpu_count() or 1,len(limits),
              min(memory["available"],memory["page_available"])//GIB-2)
    require(width>0 and shutil.disk_usage(out.parent).free>=56*GIB,"Insufficient drain headroom")
    previous=sum(tree_bytes(out.parent/name) for name in ("I","R1","R2","R3") if (out.parent/name).is_dir())
    require(previous<64*GIB,"Packet storage unavailable")
    ctr=Controller()
    start=ctr.read()
    started=time.monotonic()
    out.mkdir()
    rows=out/"ROWS"
    rows.mkdir()
    tasks=deque()
    for item in scope["roles"]:
        key=item["key"]
        path=rows/(slug(key)+".json")
        bound=put(path,dict(purpose=scope["purpose"],freeze=identity,row=item,limits=limits[key]))
        tasks.append((key,path,bound))
    bindings={key:bound for key,_,bound in tasks}
    require(len(bindings)==len(limits),"Worker row identity drift")
    active,completed,native,hashes,lost={},{},{},{},{}
    leased_peak=actual_peak=0
    stop=None

    def totals(sample):
        own=ctr.read()
        return dict(cpu=(own["cpu_100ns"]-start["cpu_100ns"])/10**7+total_cpu(sample),
                    peak=own["peak_commit"]+sample["peak_tree_commit"],
                    read=own["read"]-start["read"]+sample["read_bytes"],
                    write=own["write"]-start["write"]+sample["write_bytes"])

    def guard(sample):
        use=totals(sample)
        if use["cpu"]>=criteria["cpu"] or time.monotonic()-started>=criteria["wall"]:
            return "shared scientific time"
        if use["read"]>=criteria["read"] or use["write"]>=criteria["write"]:
            return "shared native I/O"
        live=host_memory()
        if (min(live["available"],live["page_available"])<2*GIB or use["peak"]>=33*GIB or
                shutil.disk_usage(out).free<48*GIB or previous+use["write"]>=62*GIB):
            return "storage or memory drain headroom"
        return None


    with Job(**SHARED) as shared:
        while active or (tasks and stop is None):
            now=time.monotonic()
            if stop is None:
                stop=guard(shared.sample())
            while tasks and len(active)<width and stop is None:
                key,path,bound=tasks.popleft()
                destination=out/slug(key)
                command=[sys.executable,"-I","-B",str(tools/"d420_worker.py"),str(path),bound,str(destination),mode]
                active[key]=Lease(shared,destination,command,INDIVIDUAL)
                leased_peak=max(leased_peak,len(active))
                actual_peak=max(actual_peak,shared.sample()["active_processes"])
            for key,lease in list(active.items()):
                stats=lease.job.sample()
                if lease.proc.poll() is not None:
                    measured=lease.seal(start["peak_commit"])
                    measured["within_D420"]=(total_cpu(measured["measured"])<=120 and measured["elapsed"]<=180
                        and measured["measured"]["peak_tree_commit"]<=GIB and measured["evidence_before_seal"]<=13*MIB)
                    native[key]=measured
                    del active[key]
                    record=lease.path/"RECEIPT.json"
                    if record.is_file() and measured["exit_code"]==0:
                        result=read(record)
                        require((result["key"],result["bound_row"])==(key,bindings[key]),"Altered row receipt")
                        require(all(k in limits[key] and type(v) is int and 0<=v<=limits[key][k]
                                    for k,v in result["counts"].items()),"Map reservation exceeded")
                        if "raw_sha256" in result:
                            require(result["raw_sha256"]==sha(lease.path/"TARGETS.jsonl.gz"),"Unsealed raw tape")
                        completed[key]=result
                        hashes[key]=sha(record)
                    else:
                        lost[key]=measured["reason"] or "unexpected worker exit"
                        if not measured["killed"]:
                            stop="unexpected worker failure"
                    if not measured["within_D420"]:
                        stop="native map envelope"
                    continue
                if mode=="force" and (lease.path/"ready").is_file() and not lease.killed:
                    lease.terminate("disposable forced interruption")
                    continue
                elapsed=now-lease.clock
                if (stop or total_cpu(stats)>=criteria["job_cpu"] or elapsed>=criteria["job_wall"]
                        or stats["read_bytes"]>=criteria["job_read"] or stats["write_bytes"]>=criteria["job_write"]):
                    lease.pause(stop or "native map guard")
                if not lease.killed and (lease.paused is not None and now-lease.paused>=criteria["drain"]
                        or total_cpu(stats)>=114 or elapsed>=173):
                    lease.terminate(lease.reason or "native map hard stop")
            if active:
                time.sleep(.025)
        kernel=shared.sample()
        require(kernel["active_processes"]==0,"Native worker tree failed to drain")
    used=totals(kernel)
    elapsed=time.monotonic()-started
    retained=tree_bytes(out)
    charged=Counter()
    for receipt in completed.values():
        charged.update(receipt["counts"])
    for key in lost:
        charged.update(limits[key])
    ok=(used["cpu"]<=52_800 and elapsed<=3600 and used["peak"]<=34*GIB and used["read"]<=16*GIB
        and used["write"]<=20*GIB-MIB and retained<=8*GIB-MIB and previous+retained<=64*GIB-MIB
        and retained<=16*GIB-MIB and shutil.disk_usage(out).free>=40*GIB+MIB
        and all(m["within_D420"] for m in native.values()) and all(charged[k]<=v for k,v in AGGREGATE.items()))
    result=dict(mode=mode,freeze=identity,alloc=out.name,logical=os.process_cpu_count(),safe_width=width,
                leased_peak=leased_peak,active_peak=actual_peak,native_job=kernel,physical=used,
                elapsed=elapsed,counters=charged,reservations=reserved,vectors=vectors,completed=completed,
                bound_rows=bindings,receipts=hashes,native=native,lost=lost,unentered=[key for key,_,_ in tasks],
                retained_bytes_before_seal=retained,prior_storage=previous,stop=stop,within_allocation=ok)
    put(out/"NATIVE.json",result)
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    parser.add_argument("--release",type=Path,required=True)
    parser.add_argument("--bind-only",action="store_true")
    args=parser.parse_args()
    roster=DOC/"FROZEN.json"
    out=args.out.resolve()
    actual=release(roster,out)
    if args.bind_only:
        require(args.release.resolve().is_relative_to(ALLOCATION),"Release record must remain local")
        print(put(args.release,actual))
    else:
        require(actual==read(args.release),"Frozen release or runtime binding drift")
        outcome=launch(roster,out,admitted=actual["freeze"])
        print(json.dumps({k:outcome[k] for k in ("within_allocation","elapsed","counters","stop","leased_peak","active_peak")}))
        require(outcome["within_allocation"],"Native allocation requires disposition")
