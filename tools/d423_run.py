"""D423 local controller. Uses verified unchanged Windows Job containment."""
import argparse
from collections import Counter,deque
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.parse import quote,unquote
import zlib

TOOLS=Path(__file__).resolve().parent
sys.path[:0]=[str(TOOLS),str(TOOLS.parent)]
from d423_inputs import (ALLOC,AUTHORITY,DOC,FIXTURE,FRAME_OPS,FROZEN,LIVE,PURPOSE,ROOT,
                         TOPO_OPS,encode,load,require,sha,write)
import d423_engine  # Bind worker-specific Python and native import closure.
from d403_run import Controller,runtime_files
from d405_run import host_memory
from d409_run import Lease,total_cpu
from v5_native import Job

MIB,GIB=2**20,2**30
CAPS=dict(ops=100_000_000_000,frames=16_384,J_formulas=5_160_960,I_checks=15_482_880,
          sat=5_900_000,wall=3600,cpu=48_000,read=8*GIB,write=2*GIB,evidence=512*MIB,commit=20*GIB)
BASE=dict(workers=32,worker_commit=512*MIB,combined_job=18*GIB,cpu_guard=46_000,wall_guard=3510,
          read_guard=7*GIB,write_guard=1792*MIB,storage_headroom=9*GIB,drain=4,controller_ops=50_000_000)
RECORDS=("ADMISSION.md","MATH_REVIEW.md","FREEZE_REVIEW.md","READINESS.md","NATIVE_CONTROLS.json",
         "ISSUED_PACKET.txt","DECISION.md","PROOFS.md","FROZEN_PUBLIC.json","FIXED_CONTROLS.md")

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
    require(Path(sys.pycache_prefix).resolve()==ALLOC/"NO_CACHE" and not (ALLOC/"NO_CACHE").exists(),
            "Python isolation prefix is wrong or occupied")
    actual=bindings()
    for p,digest in gate["exact_hashes"].items():
        require(actual.get(p)==digest,"Reviewed identity changed: "+p)
    return dict(local_main=head,live_main=LIVE,freeze_sha=sha(FROZEN),attempt="I",caps=CAPS,guards=BASE,
                python=sys.version,interpreter=sys.executable,bindings=actual)

def sealed(path,key,digest,lease,science):
    native=lease.seal(0)
    require(native["measured"]["peak_tree_commit"]<=BASE["worker_commit"] and not native["measured"]["active_processes"],
            "Individual native Job containment exceeded")
    terminal=path/"FINAL.json"
    if not terminal.is_file() or native["exit_code"]!=0:
        return dict(native=native,authenticated=False,classifier="UNSEALED_FULL_RESERVATION")
    receipt=load(terminal)
    require((key,digest)==(receipt["key"],receipt["row_sha"]),"Wrong graph seal")
    if receipt.get("planning")=="COMPLETE":
        for name,field in (("SHELLS.json","shell_sha"),("FRAMES.json","layout_sha"),("BANKS.jsonl","banks_sha"),
                           ("RESULTS.jsonl","results_sha")):
            require(sha(path/name)==receipt[field],"Altered graph output")
        require(0<=receipt["entered"]<=receipt["registered"]<=512 and
                receipt["frame_ops"]<=receipt["entered"]*FRAME_OPS,"Invalid frame accounting")
    if science:
        require(0<=receipt["topology_ops"]<=TOPO_OPS,"Invalid shell planning account")
    return dict(native=native,authenticated=True,classifier=receipt["status"],receipt=receipt,receipt_sha=sha(terminal))

def launch(scope,out,mode,release=None):
    science=mode=="science"
    require(out.is_relative_to(ROOT/"runs") and out.parent.is_dir() and not out.exists(),"Fresh local path required")
    require(scope["purpose"]==(PURPOSE if science else FIXTURE),"Allocation/fixture mismatch")
    rows=scope["rows"]
    if science:
        require(len(rows)==32 and sum(x["route"]=="D" for x in rows)==8 and release is not None,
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
    for i,row in enumerate(rows):
        key=row["key"]
        slug=quote(key,safe="")
        require(unquote(slug)==key and slug.casefold() not in seen,"Lossy Windows role encoding")
        seen.add(slug.casefold())
        path=inbound/f"{i:03d}.json"
        digest=write(path,dict(purpose=scope["purpose"],row=row))
        pending.append((key,out/slug,path,digest))
    require(len(rows)*(512*FRAME_OPS+TOPO_OPS)+BASE["controller_ops"]<=CAPS["ops"],
            "Precharged aggregate primitive reservation exceeds allocation")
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
             user_cpu_ms=46_500_000 if science else 120_000) as shared:
        while active or (pending and stop is None):
            if stop is None:
                stop=guard(shared.sample())
            while pending and len(active)<width and stop is None:
                key,path,row,digest=pending.popleft()
                args=[sys.executable,"-I","-B","-X","pycache_prefix="+str(Path(sys.pycache_prefix).resolve()),
                      str(TOOLS/"d423_worker.py"),str(row),("0"*64 if mode=="tamper" else digest),str(path),mode]
                lease=Lease(shared,path,args,dict(memory=BASE["worker_commit"],processes=1,
                                                  user_cpu_ms=46_500_000 if science else 90_000))
                active[key]=(path,digest,lease)
                peak=max(peak,shared.sample()["active_processes"])
                stop=guard(shared.sample())
            for key,(path,digest,lease) in list(active.items()):
                if lease.proc.poll() is not None:
                    result=sealed(path,key,digest,lease,science)
                    if not result["authenticated"] and not lease.killed and mode!="tamper":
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
    route={row["key"]:row["route"] for row in rows}
    for key,result in results.items():
        if result["authenticated"]:
            rec=result["receipt"]
            charges["ops"]+=rec.get("topology_ops",0)+rec.get("frame_ops",0)
            charges["frames"]+=rec.get("entered",0)
            counts=rec.get("counts",{})
            charges["J_formulas"]+=counts.get("J_formulas",0)
            charges["I_checks"]+=counts.get("I_checks",0)
            charges["sat"]+=counts.get("source_sat",0)+counts.get("J_sat",0)
        else:
            charges["ops"]+=512*FRAME_OPS+TOPO_OPS
            charges["frames"]+=512
            charges["sat"]+=512*45
            if route[key]=="IJ":
                charges["sat"]+=512*420
                charges["J_formulas"]+=512*420
                charges["I_checks"]+=512*1260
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
