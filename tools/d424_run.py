"""D424 local controller. Uses verified unchanged Windows Job containment."""
import argparse
from collections import Counter,deque
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.parse import quote,unquote

TOOLS=Path(__file__).resolve().parent
sys.path[:0]=[str(TOOLS),str(TOOLS.parent)]
from d424_inputs import (ALLOC,AUTHORITY,DOC,FIXTURE,FROZEN,GROUP_OPS,GROUP_STATES,LIVE,
                         PURPOSE,ROOT,encode,load,require,sha,write)
import d424_engine  # Bind worker-specific Python and native import closure.
from d403_run import Controller,runtime_files
from d405_run import host_memory
from d409_run import Lease,total_cpu
from v5_native import Job

MIB,GIB=2**20,2**30
CAPS=dict(ops=8_000_000_000,groups=694,J_cuts=204_960,I_checks=614_880,queries=420_000,
          wall=7200,cpu=64_000,read=8*GIB,write=2*GIB,evidence=128*MIB,commit=20*GIB)
BASE=dict(workers=32,worker_commit=512*MIB,combined_job=18*GIB,cpu_guard=62_000,wall_guard=7100,
          read_guard=7*GIB,write_guard=1792*MIB,storage_headroom=9*GIB,drain=4,controller_ops=50_000_000)

RECORDS=("ADMISSION.md","MATH_REVIEW.md","FREEZE_REVIEW.md","READINESS.md","NATIVE_CONTROLS.json",
         "ISSUED_PACKET.txt","DECISION.md","PROOFS.md","FROZEN_PUBLIC.json","FIXED_CONTROLS.md","SOURCES.md")

def git(*args):
    return subprocess.check_output(["git","--no-optional-locks",*args],cwd=ROOT).decode().strip()

def bindings():
    runtime=Path(sys.executable).resolve().parent
    paths={p for d in (TOOLS,ROOT/"lcl") for p in d.rglob("*.py")}
    paths|={DOC/p for p in RECORDS}
    paths|={ROOT/p for p in ("AGENTS.md","docs/LCL_DIRECTOR_POLICY_BASELINE.md","docs/RESEARCH_EXECUTION.md",
                             "docs/RESEARCH_SELECTION.md","docs/CONTEXT_PROTOCOL.md","docs/OPERATIONS.md",
                             "docs/REPOSITORY_CONTINUITY.md","docs/KNOWLEDGE_PROTOCOL.md","handoffs/RESEARCH_PACKET_TEMPLATE.md")}
    paths|=set(runtime_files())|{Path(sys.executable),runtime/"python313.dll",runtime/"vcruntime140.dll"}
    paths|={Path(mod.__file__).resolve() for mod in tuple(sys.modules.values())
            if getattr(mod,"__file__",None) and Path(mod.__file__).resolve().is_relative_to(runtime)
            and Path(mod.__file__).is_file()}
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             "runtime/"+p.relative_to(runtime).as_posix()):sha(p) for p in sorted(paths)}

def science_gate(out):
    require(out.parent==ALLOC and out.name=="I","Only I admitted by this gate. Replacements require H04 readmission.")
    require(not out.exists() and git("status","--porcelain")=="" and git("worktree","list","--porcelain").count("worktree ")==1,
            "Existing output or competing checkout")
    head=git("rev-parse","HEAD")
    require(git("merge-base",head,AUTHORITY)==AUTHORITY and
            git("ls-remote","origin","refs/heads/main").split()==[LIVE,"refs/heads/main"],"Authority drift")
    gate=load(DOC/"RELEASE_GATE.json")
    require(gate["attempt"]=="I" and gate["freeze_sha"]==sha(FROZEN),"Private freeze changed")
    require(git("show", "HEAD:evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/RELEASE_GATE.json")
            ==(DOC/"RELEASE_GATE.json").read_text(encoding="utf-8").strip(),"Gate differs from committed source")
    from d424_inputs import ARCHIVE,ARCHIVE_SHA,INVENTORY,INVENTORY_SHA
    require(sha(ARCHIVE)==ARCHIVE_SHA and sha(INVENTORY)==INVENTORY_SHA,"D423 custody drift")
    require(Path(sys.pycache_prefix).resolve()==ALLOC/"NO_CACHE" and not (ALLOC/"NO_CACHE").exists(),
            "Python isolation prefix is wrong or occupied")
    actual=bindings()
    for p,digest in gate["exact_hashes"].items():
        require(actual.get(p)==digest,"Reviewed identity changed: "+p)
    return dict(local_main=head,live_main=LIVE,freeze_sha=sha(FROZEN),attempt="I",caps=CAPS,guards=BASE,
                python=sys.version,interpreter=sys.executable,bindings=actual)

def sealed(path,key,digest,lease,registered,science):
    native=lease.seal(0)
    require(native["measured"]["peak_tree_commit"]<=BASE["worker_commit"] and not native["measured"]["active_processes"],
            "Individual native Job containment exceeded")
    terminal=path/"FINAL.json"
    if not terminal.is_file() or native["exit_code"]!=0:
        return dict(native=native,authenticated=False,classifier="UNSEALED_FULL_RESERVATION")
    try:
        receipt=load(terminal)
        require((key,digest)==(receipt["key"],receipt["row_sha"]),"Wrong graph seal")
        if receipt["status"]=="SEALED":
            for name, field in (("BANKS.jsonl","banks_sha"),("RESULTS.jsonl","results_sha"),("SEALS.jsonl","seals_sha")):
                require(sha(path/name)==receipt[field],"Altered graph output")
            entries=receipt["entered"]
            require(0<=entries<=receipt["registered"]==registered and receipt["ops"]<=entries*GROUP_OPS
                    and receipt["counts"].get("memo_states",0)<=entries*GROUP_STATES,"Invalid group accounting")
        else:
            require(not science and receipt["status"] in {"MEMORY_DENIED","PAUSED_FIXTURE"},"Unrecognized worker seal")
    except (OSError, ValueError, KeyError, TypeError) as err:
        return dict(native=native,authenticated=False,classifier="ALTERED_SEAL_FULL_RESERVATION",reason=str(err))
    return dict(native=native,authenticated=True,classifier=receipt["status"],receipt=receipt,receipt_sha=sha(terminal))

def launch(scope,out,mode,release=None):
    science=mode=="science"
    require(out.is_relative_to(ROOT/"runs") and out.parent.is_dir() and not out.exists(),"Fresh local path required")
    require(scope["purpose"]==(PURPOSE if science else FIXTURE),"Allocation/fixture mismatch")
    rows=scope["rows"]
    if science:
        require(len(rows)==32 and sum(len(r["groups"]) for r in rows)==406 and release is not None,
                "Wrong admitted graph denominator")
    ctl=Controller()
    initial=ctl.read()
    started=time.monotonic()
    memory=host_memory()
    width=min(32,os.process_cpu_count() or 1,len(rows),
              max(0,(min(memory["available"],memory["page_available"])-3*GIB)//BASE["worker_commit"]))
    if not science:
        width=1
    require(width>0 and shutil.disk_usage(out.parent).free>=BASE["storage_headroom"]+GIB,"Insufficient native admission headroom")
    out.mkdir()
    if release is not None:
        write(out/"RELEASE.json",release)
    inbound=out/"rows"
    inbound.mkdir()
    pending=deque()
    seen=set()
    sizes={}
    for i,row in enumerate(rows):
        key=row["key"]
        sizes[key]=len(row["groups"])
        slug=quote(key,safe="")
        require(unquote(slug)==key and slug.casefold() not in seen,"Lossy Windows role encoding")
        seen.add(slug.casefold())
        path=inbound/f"{i:03d}.json"
        digest=write(path,dict(purpose=scope["purpose"],row=row))
        pending.append((key,out/slug,path,digest))
    require(sum(sizes.values())*GROUP_OPS+BASE["controller_ops"]<=CAPS["ops"],
            "Precharged aggregate primitive reservation exceeds allocation")
    maximum_cuts=sum(len(r["groups"])*((len(r["Q"]["vertices"])+1)*(len(r["Q"]["vertices"])+2))
                     for r in rows if r["route"]=="IJ")
    require(maximum_cuts<=CAPS["J_cuts"] and 3*maximum_cuts<=CAPS["I_checks"]
            and 2*maximum_cuts+4*sum(sizes.values())<=CAPS["queries"],"Static query reservation")
    require(sum(sizes.values())*64*1024+8*MIB<CAPS["evidence"],"Static custody reservation")
    active={}
    results={}
    stop=None
    peak=0

    def combined(a):
        now=ctl.read()
        return dict(cpu=total_cpu(a)+(now["cpu_100ns"]-initial["cpu_100ns"])/1e7,
                    read=a["read_bytes"]+now["read"]-initial["read"],
                    write=a["write_bytes"]+now["write"]-initial["write"],
                    wall=time.monotonic()-started,commit=a["peak_tree_commit"]+now["peak_commit"])

    def guard(a):
        stats=combined(a)
        if (out/"pause").exists():
            return "native stop request"
        if stats["cpu"]>=BASE["cpu_guard"] or stats["wall"]>=BASE["wall_guard"]:
            return "scientific time guard"
        if stats["read"]>=BASE["read_guard"] or stats["write"]>=BASE["write_guard"]:
            return "scientific I/O guard"
        if stats["commit"]>=19*GIB or shutil.disk_usage(out).free<BASE["storage_headroom"]:
            return "scientific commitment or storage guard"
        host=host_memory()
        if min(host["available"],host["page_available"])<2*GIB:
            return "host drain headroom"
        return None

    with Job(memory=BASE["combined_job"] if science else GIB,processes=width,
             user_cpu_ms=62_500_000 if science else 120_000) as shared:
        while active or (pending and stop is None):
            if stop is None:
                stop=guard(shared.sample())
            while pending and len(active)<width and stop is None:
                key,path,row,digest=pending.popleft()
                args=[sys.executable,"-I","-B","-X","pycache_prefix="+str(Path(sys.pycache_prefix).resolve()),
                      str(TOOLS/"d424_worker.py"),str(row),("0"*64 if mode=="tamper" else digest),str(path),mode]
                lease=Lease(shared,path,args,dict(memory=BASE["worker_commit"],processes=1,
                                                  user_cpu_ms=62_500_000 if science else 90_000))
                active[key]=(path,digest,lease)
                peak=max(peak,shared.sample()["active_processes"])
                stop=guard(shared.sample())
            for key,(path,digest,lease) in list(active.items()):
                if lease.proc.poll() is not None:
                    result=sealed(path,key,digest,lease,sizes[key],science)
                    if not result["authenticated"] and not lease.killed and mode not in {"tamper","corrupt"}:
                        stop=stop or "unexpected worker failure"
                    results[key]=result|dict(path=path.relative_to(out).as_posix())
                    del active[key]
                    continue
                if (path/"ready").exists():
                    if mode=="force" and not lease.killed:
                        lease.terminate("disposable hard interrupt")
                    if mode=="guard":
                        lease.pause("disposable cooperative drain")
                    if mode=="io" and lease.job.sample()["write_bytes"]>=256*1024:
                        lease.pause("disposable native I/O guard")
                if stop:
                    lease.pause(stop)
                if lease.paused is not None and time.monotonic()-lease.paused>=BASE["drain"] and not lease.killed:
                    lease.terminate(lease.reason or "native drain expired")
            if active:
                time.sleep(.045)
        sample=shared.sample()
        actual=combined(sample)
    require(not sample["active_processes"],"Shared native Job did not drain")
    charges=Counter(ops=BASE["controller_ops"])
    indexed={row["key"]:row for row in rows}
    for key,result in results.items():
        if result["authenticated"]:
            rec=result["receipt"]
            charges["ops"]+=rec.get("ops",0)
            charges["groups"]+=rec.get("entered",0)
            counts=rec.get("counts",{})
            for name in ("J_cuts","I_checks","queries"):
                charges[name]+=counts.get(name,0)
        else:
            row=indexed[key]
            groups=sizes[key]
            n=len(row["Q"]["vertices"])
            cuts=groups*(n+1)*(n+2) if row["route"]=="IJ" else 0
            charges["ops"]+=groups*GROUP_OPS
            charges["groups"]+=groups
            charges["J_cuts"]+=cuts
            charges["I_checks"]+=3*cuts
            charges["queries"]+=2*cuts+4*groups
    actual["evidence"]=sum(path.stat().st_size for path in out.rglob("*") if path.is_file())
    reserve=2*MIB
    require(all(value<=CAPS[key] for key,value in charges.items()) and
            all(value+(reserve if key in ("write","evidence") else 0)<=CAPS[key] for key,value in actual.items()),
            "Native or logical scientific allocation exceeded")
    receipt=dict(status="STOPPED" if stop else "SEALED",stop=stop,charges=dict(charges),actual=actual,
                 width=width,peak=peak,final_native=sample,results=results,finalization_reserved_bytes=reserve,
                 unentered=[key for key,_,_,_ in pending])
    require(len(encode(receipt))<=reserve,"Final native receipt exceeds reservation")
    write(out/"NATIVE_FINAL.json",receipt)
    return receipt

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    ns=parser.parse_args()
    out=ns.out.resolve()
    release=science_gate(out)
    outcome=launch(load(FROZEN),out,"science",release)
    print({key:outcome[key] for key in ("status","stop","charges","actual","peak","width")})

if __name__=="__main__":
    main()
