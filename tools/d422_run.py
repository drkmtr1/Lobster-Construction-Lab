"""D422 coordinator. Frozen originals, detached Windows Jobs, private output."""
import argparse
from collections import deque
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.parse import quote,unquote

TOOLS=Path(__file__).resolve().parent
sys.path.insert(0,str(TOOLS))
from d422_inputs import (AUTHORITY,DOC,FIXTURE_PURPOSE,FROZEN_PURPOSE,LIVE,ROOT,
                         encode,require,sha,write)
from d422_engine import Meter,TOP_OPS,topology,B_RANK,B_OPS,U_RANK,U_OPS
from d403_run import Controller,runtime_files
from d405_run import host_memory
from d409_run import Lease,total_cpu
from v5_native import Job

MIB,GIB=2**20,2**30
ALLOC=ROOT/"runs/d422-orientation-b97e"
FROZEN=ALLOC/"FROZEN_PRIVATE.json"
SETTINGS=dict(workers=32,worker_commit=512*MIB,job_commit=18*GIB,
              cpu_guard=46_000,wall_guard=3510,read_guard=7*GIB,write_guard=1792*MIB,
              evidence_guard=420*MIB,drain=4,free_floor=9*GIB)
CAPS=dict(cpu=48_000,wall=3600,commit=20*GIB,read=8*GIB,write=2*GIB,evidence=512*MIB,
          rank=884_000_000,other=2_000_000_000)
DOC_INPUTS=("ISSUED_PACKET.txt","DECISION.md","PROOFS.md","MATH_REVIEW.md","FIXED_CONTROLS.md",
            "FREEZE_REVIEW.md","FROZEN_PUBLIC.json","NATIVE_CONTROLS.json","READINESS.md","ADMISSION.md")

def load(p):
    return json.loads(p.read_bytes())

def git(*args):
    return subprocess.check_output(["git","--no-optional-locks",*args],cwd=ROOT).decode().strip()

def names(scope,meter):
    generated=[]
    for log in scope["logs"]:
        generated.append(dict(role=log["id"],**topology(log,meter)))
    return generated

def rows_for(scope,patterns):
    for log,typed in zip(scope["logs"],patterns):
        common=dict(purpose=scope["purpose"],log=log,original=scope["originals"][str(log["case"])])
        require(typed["role"]==log["id"],"Registered pattern log differs")
        cells=[dict(pattern={k:v for k,v in pattern.items() if k!="cells"},cell=cell)
               for pattern in typed["kept"] for cell in pattern["cells"]]
        for lane in ("U","V"):
            if cells:
                yield dict(key=f"{log['id']}:{lane}",lane=lane,jobs=cells,**common)
        yield dict(key=f"{log['id']}:baseline",lane="baseline",jobs=[dict(pattern=None,cell=None)],**common)

def reservation(row):
    baseline=row["lane"]=="baseline"
    return dict(ranks=len(row["jobs"])*(B_RANK if baseline else U_RANK),
                ops=len(row["jobs"])*(B_OPS if baseline else U_OPS))

def bindings():
    runtime=Path(sys.executable).resolve().parent
    paths={ROOT/p for p in ("AGENTS.md","docs/LCL_DIRECTOR_POLICY_BASELINE.md","docs/RESEARCH_EXECUTION.md",
                            "docs/RESEARCH_SELECTION.md","docs/CONTEXT_PROTOCOL.md","docs/OPERATIONS.md",
                            "docs/REPOSITORY_CONTINUITY.md","docs/KNOWLEDGE_PROTOCOL.md","handoffs/RESEARCH_PACKET_TEMPLATE.md")}
    paths|={p for d in (TOOLS,ROOT/"lcl") for p in d.rglob("*.py")}
    paths|={DOC/p for p in DOC_INPUTS}
    paths|=set(runtime_files())
    paths|={Path(sys.executable),runtime/"python313.dll",runtime/"vcruntime140.dll"}
    paths|={Path(mod.__file__).resolve() for mod in tuple(sys.modules.values())
            if hasattr(mod,"__file__") and mod.__file__ and
            Path(mod.__file__).resolve().is_relative_to(runtime) and Path(mod.__file__).is_file()}
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             "runtime/"+p.relative_to(runtime).as_posix()):sha(p) for p in sorted(paths)}

def science_gate(out):
    head=git("rev-parse","HEAD")
    require(git("status","--porcelain")=="" and git("worktree","list","--porcelain").count("worktree ")==1,
            "Dirty or competing checkout")
    require(git("merge-base",AUTHORITY,head)==AUTHORITY and git("ls-remote","origin","refs/heads/main").split()==
            [LIVE,"refs/heads/main"],"Local authority or live reference changed")
    require(out.parent==ALLOC and out.name=="I",
            "Only I is admitted here. R1-R3 require separate reviewed recovery and readmission.")
    plan=load(DOC/"RELEASE_GATE.json")
    require(plan["attempt"]==out.name and plan["parent_freeze_sha"]==sha(FROZEN)
            and plan["admission_md_sha"]==sha(DOC/"ADMISSION.md")
            and plan["readiness_sha"]==sha(DOC/"READINESS.md")
            and plan["controls_sha"]==sha(DOC/"NATIVE_CONTROLS.json"),"Changed gate authority")
    actual=bindings()
    for p,h in plan["code_hashes"].items():
        require(actual[p]==h,"Reviewed code changed: "+p)
    require(Path(sys.pycache_prefix).resolve()==ALLOC/"NO_CACHE" and not (ALLOC/"NO_CACHE").exists(),
            "Incorrect isolated interpreter cache identity")
    return dict(local_main=head,live_main=LIVE,attempt=out.name,python=sys.version,python_path=sys.executable,
                gates=SETTINGS,caps=CAPS,freeze=sha(FROZEN),bindings=actual)

def sealed(path,digest,row,lease,meter_limit,mode):
    native=lease.seal(0)
    final=path/"FINAL.json"
    if not final.is_file() or native["exit_code"]!=0:
        return dict(native=native,sealed=False,counts=meter_limit,results=[],classification="UNSEALED_FULL_RESERVATION")
    record=load(final)
    require((record["key"],record["row_sha"])==(row["key"],digest),"Wrong worker seal")
    sums=dict(ranks=0,ops=0)
    for index,item in enumerate(record["results"]):
        require(item["file"]==f"result-{index:02d}.json" and item["bank"]==f"bank-{index:02d}.json",
                "Bad cell receipt order")
        require(sha(path/item["file"])==item["sha256"] and sha(path/item["bank"])==item["bank_sha"],
                "Altered scientific cell receipt")
        content=load(path/item["file"])
        require(content["row_sha"]==digest and content["cell_index"]==index and
                content["bank_sha"]==item["bank_sha"],"Misbound source bank or reconstruction")
        ranks,ops=(B_RANK,B_OPS) if row["lane"]=="baseline" else (U_RANK,U_OPS)
        require(all(type(content["counts"][k]) is int and 0<=content["counts"][k]<=lim
                    for k,lim in (("ranks",ranks),("ops",ops))),"Bad cell counter")
        for k in sums:
            sums[k]+=content["counts"][k]
    unseen=len(row["jobs"])-len(record["results"])
    require(unseen>=0 and (record["status"]!="COMPLETE" or not unseen),"Worker job roster altered")
    return dict(native=native,sealed=True,counts=sums,results=record["results"],unentered=unseen,
                classification=record["status"],final_sha=sha(final))

def run(scope,rows,out,mode,*,science_release=None,topology_result=None):
    require(out.is_relative_to(ROOT/"runs") and out.parent.is_dir() and not out.exists(),
            "Output must be fresh local custody")
    ctl=Controller()
    before=ctl.read()
    started=time.monotonic()
    out.mkdir()
    rows_path=out/"rows"
    rows_path.mkdir()
    if science_release:
        write(out/"RELEASE.json",science_release)
        # This occurs only inside an actually entered, exclusive allocation.
        meter=Meter(0,TOP_OPS)
        patterns=names(scope,meter)
        topology_result=dict(logs=patterns,counts=meter.counts())
        require(sum(p["attempts"] for p in patterns)<=1664,"Topology attempt allocation exceeded")
        rows=list(rows_for(scope,patterns))
    if topology_result is not None:
        write(out/"PATTERNS.json",topology_result)
    pending=deque()
    limits={}
    used_slugs=set()
    for i,row in enumerate(rows):
        token=quote(row["key"],safe="")
        require(unquote(token)==row["key"] and token.casefold() not in used_slugs,"Native path identity collision")
        used_slugs.add(token.casefold())
        row_path=rows_path/f"{i:03d}.json"
        digest=write(row_path,row)
        pending.append((row,path_for(out,token),row_path,digest))
        limits[row["key"]]=reservation(row)
    top_cost=topology_result["counts"]["ops"] if topology_result else 0
    bound={k:sum(l[k] for l in limits.values()) for k in ("ranks","ops")}
    require(bound["ranks"]<=CAPS["rank"] and bound["ops"]+top_cost+5_000_000<=CAPS["other"],
            "Logical aggregate reservations exceed issued limits")
    require(sum(len(row["jobs"]) for row in rows)<=1690 and len(rows)<=78,"Logical role scope exceeded")
    memory=host_memory()
    width=min(SETTINGS["workers"],os.process_cpu_count() or 1,len(rows),
              max(0,(min(memory["available"],memory["page_available"])-3*GIB)//SETTINGS["worker_commit"]))
    require(width>=1 and shutil.disk_usage(out).free>=SETTINGS["free_floor"]+GIB,"Native startup headroom")
    if mode!="science":
        width=1
    active={}
    results={}
    peak=0
    stop=None
    pause_path=out/"pause"
    guard_mode=mode in ("guard","force","io")

    def totals(sample):
        here=ctl.read()
        return dict(cpu=total_cpu(sample)+(here["cpu_100ns"]-before["cpu_100ns"])/1e7,
                    read=sample["read_bytes"]+here["read"]-before["read"],
                    write=sample["write_bytes"]+here["write"]-before["write"],
                    commit=sample["peak_tree_commit"]+here["peak_commit"],
                    wall=time.monotonic()-started)

    def stop_reason(sample):
        total=totals(sample)
        if pause_path.exists():
            return "external local stop request"
        if total["cpu"]>=SETTINGS["cpu_guard"] or total["wall"]>=SETTINGS["wall_guard"]:
            return "combined native scientific time guard"
        if total["read"]>=SETTINGS["read_guard"] or total["write"]>=SETTINGS["write_guard"]:
            return "combined native I/O guard"
        if total["commit"]>=19*GIB or shutil.disk_usage(out).free<SETTINGS["free_floor"]:
            return "storage or commitment drain headroom"
        host=host_memory()
        if min(host["available"],host["page_available"])<2*GIB:
            return "shared native headroom"
        return None

    mem=SETTINGS["job_commit"] if mode=="science" else GIB
    prefix=str(Path(sys.pycache_prefix).resolve())
    with Job(memory=mem,processes=width,user_cpu_ms=46_500_000 if mode=="science" else 120_000) as shared:
        while active or (pending and stop is None):
            if stop is None:
                stop=stop_reason(shared.sample())
            while len(active)<width and pending and stop is None:
                row,path,row_path,digest=pending.popleft()
                cmd=[sys.executable,"-I","-B","-X","pycache_prefix="+prefix,str(TOOLS/"d422_worker.py"),
                     str(row_path),("0"*64 if mode=="tamper" else digest),str(path),mode]
                lease=Lease(shared,path,cmd,dict(memory=SETTINGS["worker_commit"],processes=1,
                                                user_cpu_ms=46_500_000 if mode=="science" else 90_000))
                active[row["key"]]=(row,path,digest,lease)
                peak=max(peak,shared.sample()["active_processes"])
                stop=stop_reason(shared.sample())
            for key,(row,path,digest,lease) in list(active.items()):
                if lease.proc.poll() is not None:
                    result=sealed(path,digest,row,lease,limits[key],mode)
                    native=result["native"]["measured"]
                    hard_ok=native["peak_tree_commit"]<=SETTINGS["worker_commit"] and not native["active_processes"]
                    require(hard_ok,"Native worker limits exceeded")
                    if not result["sealed"] and not lease.killed and mode!="tamper":
                        stop=stop or "unexpected worker failure"
                    result["relative_group"]=path.relative_to(out).as_posix()
                    results[key]=result
                    del active[key]
                    continue
                if guard_mode and (path/"ready").exists():
                    if mode=="force" and not lease.killed:
                        lease.terminate("disposable hard interrupt")
                    elif mode=="guard":
                        lease.pause("disposable cooperative stop")
                    elif mode=="io" and lease.job.sample()["write_bytes"]>=256*1024:
                        lease.pause("disposable sampled I/O guard")
                if stop:
                    lease.pause(stop)
                if lease.paused is not None and time.monotonic()-lease.paused>=SETTINGS["drain"] and not lease.killed:
                    lease.terminate(lease.reason or "native drain elapsed")
            if active:
                time.sleep(.045)
        final_sample=shared.sample()
        observed=totals(final_sample)
    require(final_sample["active_processes"]==0,"Shared native tree did not drain")
    counts={k:sum(d["counts"][k] for d in results.values()) for k in ("ranks","ops")}
    observed["evidence"]=sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    require(all(observed[k]<=CAPS[k] for k in observed if k in CAPS),"Native scientific ceiling exceeded")
    require(counts["ranks"]<=CAPS["rank"] and counts["ops"]+top_cost+5_000_000<=CAPS["other"],
            "Science aggregate exceeded")
    terminal_reserve=2*MIB
    require(observed["evidence"]<=SETTINGS["evidence_guard"] and
            observed["evidence"]+terminal_reserve<=CAPS["evidence"] and
            observed["write"]+terminal_reserve<=CAPS["write"],
            "Final receipt lacks retained-evidence or native-write headroom")
    summary=dict(finalization_reserved_bytes=terminal_reserve,status="CAPPED" if stop else "SEALED",stop=stop,width=width,peak=peak,observed=observed,
                 source_counts=counts,topology_ops=top_cost,controller_other_charge=5_000_000,
                 unentered=[row["key"] for row,_,_,_ in pending],groups=results,
                 final_native=final_sample)
    require(len(encode(summary))<=terminal_reserve,"Native final receipt exceeds reserved bytes")
    write(out/"NATIVE_FINAL.json",summary)
    return summary

def path_for(out,token):
    return out/token

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    out=args.out.resolve()
    release=science_gate(out)
    scope=load(FROZEN)
    require(scope["purpose"]==FROZEN_PURPOSE and len(scope["logs"])==24,"Wrong private freeze")
    result=run(scope,[],out,"science",science_release=release)
    print(json.dumps({k:result[k] for k in ("status","stop","width","peak","observed","source_counts")},sort_keys=True))

if __name__=="__main__":
    main()
