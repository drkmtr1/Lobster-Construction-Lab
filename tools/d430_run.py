"""D430 local controller. Uses verified unchanged Windows Job containment."""
import argparse
from collections import Counter,deque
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
sys.path[:0]=[str(TOOLS),str(TOOLS.parent)]
from d430_engine import encode, require
from d403_run import Controller, runtime_files
from d405_run import host_memory
from d409_run import Lease, total_cpu
from v5_native import Job

ROOT = TOOLS.parent
ALLOC = ROOT / "runs/d430-face-a930"
DOC = ROOT / "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL"
FROZEN = ALLOC / "FROZEN.json"
CARRY = ALLOC / "PRIOR_CARRY.json"
AUTHORITY = "092d5839a343977642392d9725ea16d06b8f9ac9"
LIVE = "b06615f97ccc68e27c51bf8fe4c2d99d93f14776"
PURPOSE = "D430 literal affine renewal and chamber exchange"
FIXTURE = "D430 disposable isolated affine face renewal controls"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def write(path, value):
    data = encode(value)
    with path.open("xb") as stream:
        stream.write(data)
    return sha256(data).hexdigest()

MIB, GIB = 2**20, 2**30
CAPS = dict(ops=211_000_000_000, states=4_210_000_000, cells=350,
            wall=14_400, cpu=100_000, read=32*GIB, write=16*GIB, evidence=4*GIB, commit=20*GIB)
BASE = dict(workers=32, worker_commit=512*MIB, combined_job=18*GIB, cpu_guard=97_000, wall_guard=14_300,
            read_guard=29*GIB, write_guard=14*GIB, storage_headroom=25*GIB, drain=4,
            controller_ops=1_000_000_000, controller_states=10_000_000, final_reserve=128*MIB)
RECORDS = ("ADMISSION.md", "MATH_REVIEW.md", "FREEZE_REVIEW.md", "READINESS.md", "NATIVE_CONTROLS.json",
           "ISSUED_PACKET.txt", "DECISION.md", "PROOFS.md", "FROZEN.json", "FIXED_CONTROLS.json", "OVERLAP.md")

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
    require(out == ALLOC/"I" and not out.exists(), "Only the fresh initially allocated I may enter")
    require(git("status","--porcelain")=="" and git("worktree","list","--porcelain").count("worktree ")==1,
            "Dirty or competing checkout")
    head=git("rev-parse","HEAD")
    require(git("merge-base",head,AUTHORITY)==AUTHORITY and
            git("ls-remote","origin","refs/heads/main").split()==[LIVE,"refs/heads/main"],"Authority drift")
    require(git("rev-parse","lcl-v0.1.0-baseline")=="fddfc1dd9541324b2ed2de2505bc750b3e3f0b9d" and
            git("rev-parse","lcl-v0.1.0-baseline^{}")=="36ea1603602491bf3c1c5b81ed4c23aaa2210e70",
            "Protected annotation or peel drift")
    path=DOC/"RELEASE_GATE.json"
    gate=load(path)
    require(gate["attempt"]=="I" and gate["freeze_sha"]==sha(FROZEN) and gate["carry_sha"]==sha(CARRY),
            "Private freeze or historical carry mismatch")
    require(git("show", "HEAD:evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/RELEASE_GATE.json")
            ==path.read_text(encoding="utf-8").strip(),"Uncommitted executed admission")
    require(sha(ROOT/"runs/d429-nqls-a929/I-retained.zip")==
            "d8bcb310546d25334d855c74d74a5d3e5af69610e82d416e5d67254468d9868c" and
            sha(ROOT/"runs/d429-nqls-a929/KNOWN_SHEETS.json")==
            "d1b693453be426225fbe17fe610dfd62d353d740c383e8d3071e1de8a5b3c690", "D429 retained source drift")
    require(Path(sys.pycache_prefix).resolve()==ALLOC/"NO_CACHE" and not (ALLOC/"NO_CACHE").exists(),
            "Python isolation prefix is wrong or occupied")
    actual=bindings()
    require(actual==gate["exact_hashes"],"Reviewed source/runtime identity changed")
    return dict(main=head,live_main=LIVE,freeze_sha=gate["freeze_sha"],carry_sha=gate["carry_sha"],attempt="I",
                caps=CAPS,guards=BASE,python=sys.version,interpreter=sys.executable,bindings=actual)


def sealed(path,key,digest,lease,budget,science):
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
            require(set(receipt["files"])=={"RESULT.json"} and
                    all(sha(path/name)==value for name,value in receipt["files"].items()),"Altered role output")
            require(all(type(receipt[k]) is int and 0<=receipt[k]<=budget[k] for k in budget),
                    "Invalid role reservation accounting")
            require(native["evidence_before_seal"]<=8*MIB-64*1024,"Role evidence exceeds reservation")
        else:
            require(not science and receipt["status"] in {"MEMORY_DENIED","PAUSED_FIXTURE"},"Unrecognized worker seal")
    except (OSError, ValueError, KeyError, TypeError) as err:
        return dict(native=native,authenticated=False,classifier="ALTERED_SEAL_FULL_RESERVATION",reason=str(err))
    return dict(native=native,authenticated=True,classifier=receipt["status"],receipt=receipt,receipt_sha=sha(terminal))


def role_budgets(rows):
    budget = dict(ops=600_000_000,states=12_000_000,cells=1)
    require(len(rows)<=350 and all(len(rows)*budget[k]+({"ops":BASE["controller_ops"],"states":BASE["controller_states"]}.get(k,0))<=CAPS[k]
                for k in budget),"Static role reservation")
    require(8*len(rows)*MIB+BASE["final_reserve"]<CAPS["evidence"],"Evidence reservation")
    return {row["key"]:budget for row in rows}


def partition(rows, document, freeze_sha):
    prior = document["inherited"]
    ids = {row["key"]:row["identity"] for row in rows if row["branch"]=="A"}
    require(document["freeze_sha"]==freeze_sha and
            {r["status"] for r in prior.values()} <= {"PRIOR_POSITIVE","PRIOR_LOCAL_EXCLUSION"}
            and all(key in ids and ids[key]==record["identity"] for key,record in prior.items()),
            "Historical fixed-face carry failed exact scope transport")
    return [row for row in rows if row["key"] not in prior],prior


def launch(scope,out,mode,release=None,fixture_cap=None):
    science=mode=="science"
    require(out.is_relative_to(ROOT/"runs") and out.parent.is_dir() and not out.exists(),"Fresh local path required")
    require(scope["purpose"]==(PURPOSE if science else FIXTURE),"Allocation/fixture mismatch")
    rows=scope["cells"]
    prior={}
    require(len(rows)>0 and len(rows)<=350, "Invalid cell roster")
    if science:
        branch=Counter(row["branch"] for row in rows)
        require(branch["A"]<=84 and branch["B"]<=266 and set(branch)<={"A","B"}
                and release is not None and fixture_cap is None,"Wrong admitted science scope")
        carry_bytes=CARRY.read_bytes()
        require(sha256(carry_bytes).hexdigest()==release["carry_sha"],"Historical carry bytes changed at read")
        rows,prior=partition(rows,json.loads(carry_bytes),release["freeze_sha"])
        require(len(rows)+len(prior)==len(scope["cells"]),"Historical transport dropped a roster row")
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
        write(out/"RELEASE.json",release | dict(reservations=role_budgets(rows),inherited=sorted(prior)))
    inbound=out/"rows"
    inbound.mkdir()
    pending=deque()
    seen=set()
    budgets=role_budgets(rows)
    for i,row in enumerate(rows):
        key=row["key"]
        slug=quote(key,safe="")
        require(unquote(slug)==key and slug.casefold() not in seen,"Lossy Windows role encoding")
        seen.add(slug.casefold())
        path=inbound/f"{i:03d}.json"
        digest=write(path,dict(purpose=scope["purpose"],row=row,fixture_cap=fixture_cap))
        pending.append((key,out/slug,path,digest))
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
             user_cpu_ms=98_000_000 if science else 120_000) as shared:
        while active or (pending and stop is None):
            if stop is None:
                stop=guard(shared.sample())
            while pending and len(active)<width and stop is None:
                key,path,row,digest=pending.popleft()
                args=[sys.executable,"-I","-B","-X","pycache_prefix="+str(Path(sys.pycache_prefix).resolve()),
                      str(TOOLS/"d430_worker.py"),str(row),("0"*64 if mode=="tamper" else digest),str(path),mode]
                lease=Lease(shared,path,args,dict(memory=BASE["worker_commit"],processes=1,
                                                  user_cpu_ms=98_000_000 if science else 90_000))
                active[key]=(path,digest,lease)
                peak=max(peak,shared.sample()["active_processes"])
                stop=guard(shared.sample())
            for key,(path,digest,lease) in list(active.items()):
                if lease.proc.poll() is not None:
                    result=sealed(path,key,digest,lease,budgets[key],science)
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
    charges=Counter(ops=BASE["controller_ops"],states=BASE["controller_states"])
    for key,result in results.items():
        if result["authenticated"]:
            rec=result["receipt"]
            for counter in budgets[key]:
                charges[counter]+=rec.get(counter,0)
        else:
            charges.update(budgets[key])
    actual["evidence"]=sum(path.stat().st_size for path in out.rglob("*") if path.is_file())
    reserve=BASE["final_reserve"]
    require(all(value<=CAPS[key] for key,value in charges.items()) and
            all(value+(reserve if key in ("write","evidence") else 0)<=CAPS[key] for key,value in actual.items()),
            "Native or logical scientific allocation exceeded")
    receipt=dict(status="STOPPED" if stop else "SEALED",stop=stop,charges=dict(charges),actual=actual,
                 width=width,peak=peak,final_native=sample,results=results,finalization_reserved_bytes=reserve,
                 inherited=sorted(prior),unentered=[key for key,_,_,_ in pending])
    require(len(encode(receipt))<=reserve,"Final native receipt exceeds reservation")
    write(out/"NATIVE_FINAL.json",receipt)
    return receipt

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--draft-bindings",action="store_true")
    ns=parser.parse_args()
    out=ns.out.resolve()
    if ns.draft_bindings:
        require(out==DOC/"RELEASE_GATE.json" and not out.exists(),"Fresh registered identity record required")
        write(out,dict(attempt="I",freeze_sha=sha(FROZEN),carry_sha=sha(CARRY),exact_hashes=bindings()))
        return
    release=science_gate(out)
    raw=FROZEN.read_bytes()
    require(sha256(raw).hexdigest()==release["freeze_sha"],"The exact decoded freeze differs from admission")
    outcome=launch(json.loads(raw),out,"science",release)
    print({key:outcome[key] for key in ("status","stop","charges","actual","peak","width")})

if __name__=="__main__":
    main()

