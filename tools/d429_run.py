"""D429 local controller. Uses verified unchanged Windows Job containment."""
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
from d429_inputs import (ALLOC, AUTHORITY, DOC, FIXTURE, FROZEN, LIVE, PURPOSE, ROOT, digest as object_digest, encode, load, require, sha, write)
from d403_run import Controller, runtime_files
from d405_run import host_memory
from d409_run import Lease, total_cpu
from v5_native import Job

MIB, GIB = 2**20, 2**30
CAPS = dict(ops=35_000_000_000, states=700_000_000, maps=144,
            compared=144, known=36,
            wall=14_400, cpu=100_000, read=16*GIB, write=8*GIB, evidence=2*GIB, commit=20*GIB)
BASE = dict(workers=32, worker_commit=512*MIB, combined_job=18*GIB, cpu_guard=97_000, wall_guard=14_300,
            read_guard=14*GIB, write_guard=7*GIB, storage_headroom=17*GIB, drain=4, controller_ops=500_000_000)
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
    require(gate["attempt"]=="I" and gate["freeze_sha"]==sha(FROZEN) and
            gate["history_sha"]==load(FROZEN)["history_sha"], "Private freeze/history mismatch")
    require(git("show", "HEAD:evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/RELEASE_GATE.json")
            ==path.read_text(encoding="utf-8").strip(),"Uncommitted executed admission")
    for run, archive, expected in (
        ("d420-quota-a632","I-retained.zip","493b1a62b9d026711175939f3df16d509ec7b4352ce292774033304e3964820a"),
        ("d419-circulation-4e63","R1-retained.zip","70d4ec117e6933b3dcf413df6b5073518e9cc3b5334acc3e4ad3b526447916c9"),
        ("d428-nqls-a928","I-retained.zip","2e4484b6edd399f231a4c51ad3a21eacd4e5662950a260977186a97df4be8e36")):
        require(sha(ROOT/"runs"/run/archive)==expected,"Accepted retained archive drift")
    require(Path(sys.pycache_prefix).resolve()==ALLOC/"NO_CACHE" and not (ALLOC/"NO_CACHE").exists(),
            "Python isolation prefix is wrong or occupied")
    actual=bindings()
    require(actual==gate["exact_hashes"],"Reviewed source/runtime identity changed")
    return dict(main=head,live_main=LIVE,freeze_sha=gate["freeze_sha"],history_sha=gate["history_sha"],attempt="I",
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
            require(set(receipt["files"])=={"SOURCES.json","CELLS.jsonl","RESULT.json"} and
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
    budget = dict(ops=950_000_000,states=19_000_000,maps=4,compared=4,known=1)
    require(len(rows)<=36 and all(len(rows)*budget[k]+(BASE["controller_ops"] if k=="ops" else 0)<=CAPS[k]
                for k in budget),"Static role reservation")
    require((8*len(rows)+64)*MIB<CAPS["evidence"],"Evidence reservation")
    return {row["key"]:budget for row in rows}


def launch(scope,out,mode,release=None,fixture_cap=None):
    science=mode=="science"
    require(out.is_relative_to(ROOT/"runs") and out.parent.is_dir() and not out.exists(),"Fresh local path required")
    require(scope["purpose"]==(PURPOSE if science else FIXTURE),"Allocation/fixture mismatch")
    rows=scope["rows"]
    known={}
    if science:
        require(object_digest(scope["history"])==release["history_sha"]==scope["history_sha"]
                and all(r["history_sha"]==scope["history_sha"] for r in rows), "Unbound consumed history")
        require(len(rows)==36 and release is not None and fixture_cap is None,
                "Wrong admitted graph denominator")
        known_ref=scope["known_sheets"]
        path=ROOT/known_ref["path"]
        raw=path.read_bytes()
        require(path==ALLOC/"KNOWN_SHEETS.json" and sha256(raw).hexdigest()==known_ref["sha256"],
                "Exact directly supplied sheet bytes differ from the freeze")
        known_input=json.loads(raw)
        known=known_input["suppliers"]
        require(len(known)==12 and known_input["history"]==scope["history_sha"] and
                set(known)=={r["key"] for r in rows if r["suppliers"]},
                "Known sheets must match exactly the frozen support-only supplier keys")
        for r in rows:
            if r["key"] in known:
                cert=known[r["key"]]["certificate"]
                require(cert["graph"]==r["original"] and cert["baseline"]==r["constant"]
                        and cert["directions"]==r["directions"],
                        "Known sheet changed marked topology or parameter payroll")
        rows=[r for r in rows if r["key"] not in known]
        require(len(rows)==24,"Wrong fresh scientific role denominator")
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
        write(out/"RELEASE.json",release | dict(reservations=role_budgets(rows),known_sheets=scope["known_sheets"]))
        write(out/"KNOWN_REUSE.json",dict(source=scope["known_sheets"],history=scope["history_sha"],
                 inherited={key:dict(origin=rec["origin"],certificate_sha=object_digest(rec["certificate"])) for key,rec in known.items()}))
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
        digest=write(path,dict(purpose=scope["purpose"],row=row,fixture_cap=fixture_cap,history_sha=scope.get("history_sha")))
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
                      str(TOOLS/"d429_worker.py"),str(row),("0"*64 if mode=="tamper" else digest),str(path),mode]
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
    charges=Counter(ops=BASE["controller_ops"])
    for key,result in results.items():
        if result["authenticated"]:
            rec=result["receipt"]
            for counter in budgets[key]:
                charges[counter]+=rec.get(counter,0)
        else:
            charges.update(budgets[key])
    actual["evidence"]=sum(path.stat().st_size for path in out.rglob("*") if path.is_file())
    reserve=2*MIB
    require(all(value<=CAPS[key] for key,value in charges.items()) and
            all(value+(reserve if key in ("write","evidence") else 0)<=CAPS[key] for key,value in actual.items()),
            "Native or logical scientific allocation exceeded")
    receipt=dict(status="STOPPED" if stop else "SEALED",stop=stop,charges=dict(charges),actual=actual,
                 width=width,peak=peak,final_native=sample,results=results,finalization_reserved_bytes=reserve,
                 known_reused=sorted(known),
                 unentered=[key for key,_,_,_ in pending])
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
        write(out,dict(attempt="I",freeze_sha=sha(FROZEN),history_sha=load(FROZEN)["history_sha"],exact_hashes=bindings()))
        return
    release=science_gate(out)
    raw=FROZEN.read_bytes()
    require(sha256(raw).hexdigest()==release["freeze_sha"],"The exact decoded freeze differs from admission")
    outcome=launch(json.loads(raw),out,"science",release)
    print({key:outcome[key] for key in ("status","stop","charges","actual","peak","width")})

if __name__=="__main__":
    main()

