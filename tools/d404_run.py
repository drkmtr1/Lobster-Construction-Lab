"""D404 serial native Job launch for exactly one verified initial allocation."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT, require, wire
from d403_run import Controller, runtime_files, sha
from v5_native import execute

MIB,GIB=1<<20,1<<30
BASE=dict(memory_bytes=GIB,processes=2,cpu_ms=5_350_000,wall_ms=3_510_000,
          read_stop_bytes=1920*MIB,write_stop_bytes=480*MIB,log_stop_bytes=2*MIB,
          controller_commit_stop_bytes=256*MIB)
DOC=ROOT/"evidence"/"validation"/"D404_MATCHING_DEFICIENCY_DESCENT"
FILES=("tools/d404_core.py","tools/d404_freeze.py","tools/d404_worker.py","tools/d404_run.py",
       "tools/d404_controls.py","tools/d403_signed.py","tools/d403_run.py","tools/v5_native.py",
       "lcl/verify.py","lcl/model.py","lcl/__init__.py")
DOCUMENTS=("D403_ACCEPTANCE.md","D404_ISSUED_PACKET.txt","PROOFS.md","MATH_REVIEW.md","DECISION.md",
           "FROZEN_PUBLIC.json","ADMISSION.md","CONTROLS.json","READINESS.md","ROSTER_REVIEW.md")


def identities():
    paths=[ROOT/p for p in FILES]+[DOC/p for p in DOCUMENTS]+runtime_files()
    base=Path(sys.executable).resolve().parent
    return {(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else
             "runtime/"+p.relative_to(base).as_posix()):sha(p) for p in paths}


def check_release(r,live,roster,out):
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    require(r["allocation"]=="I" and r["main"]==live==head,"Stale or unauthorized release")
    require(not subprocess.check_output(["git","status","--porcelain"],cwd=ROOT),"Dirty release")
    require(r["sources"]==identities() and r["roster_sha256"]==sha(roster) and
            r["limits"]==BASE and r["output"]==str(out),"Source/runtime/config/freeze drift")
    require(not out.exists(),"Allocation has an existing output")


def launch(mode,roster,out,*,caps=None,pause=False,kill=False):
    roster,out=roster.resolve(),out.resolve()
    require(out.is_relative_to(ROOT/"runs"),"Output must remain local")
    require(shutil.disk_usage(out.parent).free>=24*GIB+512*MIB,"Storage headroom")
    lim=BASE if caps is None else caps
    out.mkdir()
    if pause:
        (out/"pause").touch(exist_ok=False)
    (out/"roster.sha256").write_text(sha(roster),encoding="ascii")
    ctl=Controller()
    before=ctl.read()
    native={}
    peak=offset=0
    cursor=None
    journal=out/"progress.jsonl"

    def observe(sample):
        nonlocal peak
        native.update(sample)
        peak=max(peak,sample["active_processes"])

    def stop():
        nonlocal offset,cursor
        if journal.exists():
            with journal.open("rb") as f:
                f.seek(offset)
                data=f.read(65536)
            if (last:=data.rfind(b"\n"))>=0:
                for line in data[:last+1].splitlines():
                    r=json.loads(line)
                    if r["event"]=="chain_begin":
                        cursor=r
                    if r["event"] in ("chain_end","incomplete","allocation"):
                        cursor=None
                offset+=last+1
        now=ctl.read()
        total=native["user_100ns"]+native["kernel_100ns"]
        if now["peak_commit"]>=lim["controller_commit_stop_bytes"]:
            return "controller commit guard"
        if now["cpu_100ns"]-before["cpu_100ns"]+total>=lim["cpu_ms"]*10000:
            return "combined CPU guard"
        if (now["read"]-before["read"]+native["read_bytes"]>=lim["read_stop_bytes"] or
                now["write"]-before["write"]+native["write_bytes"]>=lim["write_stop_bytes"]):
            return "combined I/O guard"
        if shutil.disk_usage(out).free<24*GIB+16*MIB:
            return "storage floor guard"
        if cursor and (time.monotonic()-cursor["wall0"]>=880 or total/1e7-cursor["cpu0"]>=588):
            return "chain watchdog guard"
        if kill and (out/"prefix").is_file():
            return "disposable forced interruption"
        return None

    a=execute([sys.executable,"-I","-B",str(ROOT/"tools"/"d404_worker.py"),mode,str(roster),str(out),sha(roster)],
              lim,out/"stdout.txt",out/"stderr.txt",cwd=out,env=os.environ.copy(),stop=stop,observe=observe)
    child=a["measured"]
    after=ctl.read()
    combined=dict(read=after["read"]-before["read"]+child["read_bytes"],
                  write=after["write"]-before["write"]+child["write_bytes"],
                  cpu_100ns=after["cpu_100ns"]-before["cpu_100ns"]+child["user_100ns"]+child["kernel_100ns"])
    evidence=sum(f.stat().st_size for f in out.iterdir() if f.is_file())
    commit=after["peak_commit"]+child["peak_tree_commit"]
    a.update(limits=lim,combined=combined,evidence_bytes=evidence,controller_peak_commit=after["peak_commit"],
             combined_commit_upper=commit,active_sample_peak=peak,
             within_packet=(combined["read"]<=2*GIB and combined["write"]<=512*MIB and evidence<=512*MIB and
                            combined["cpu_100ns"]<=54_000_000_000 and a["wall_ms"]<=3_600_000 and
                            commit<=8*GIB and child["peak_tree_commit"]<=GIB and
                            child["active_processes"]==0 and 1<=child["total_processes"] and peak<=lim["processes"]))
    with (out/"native.json").open("xb") as f:
        f.write(wire(a))
    return a


def main():
    receipt,roster,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
    live=subprocess.check_output(["git","ls-remote","origin","refs/heads/main"],cwd=ROOT,text=True).split()
    require(len(live)==2 and live[1]=="refs/heads/main","Cannot reconcile live GitHub")
    check_release(json.loads(receipt.read_bytes()),live[0],roster,out)
    result=launch("initial",roster,out)
    print(json.dumps(result))
    if not result["within_packet"] or (result["exit_code"] and not result["stop"]):
        raise SystemExit(1)


if __name__=="__main__":
    main()

