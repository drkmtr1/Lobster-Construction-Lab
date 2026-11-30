"""Immutable fixed execution; no scientific entry point."""

from collections import Counter
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import perf_counter, process_time

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/"research/d271_parity_shells"
OUT=ROOT/"evidence/validation/D271_PARITY_SHELLS"
PRIOR=ROOT/"evidence/validation/D270_REFLECTED_ALLOCATION/FREEZE-002.json"
B2=ROOT/"evidence/validation/D269_TRANSFER_ORDERS/repair-003/science-001/B2.json"
raw=PRIOR.read_bytes()
if sha256(raw).hexdigest()!="8c702d2ce7301154a3bdbdb98dd602fcc8799d591e19aecdc062dafce30b9ff4":
    raise ValueError("prior fixed identity")
ALLOWED={ROOT/k for k in json.loads(raw)["source"] if k.endswith(".py")}
ALLOWED.update(HERE/k for k in ("fixed.py","controls.py","shell.py"))
for p in ALLOWED:
    if p.with_suffix(".pyc").exists() or list((p.parent/"__pycache__").glob(p.stem+".*.pyc")):
        raise ValueError(f"repository bytecode candidate before import: {p.name}")
sys.path.insert(0,str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding, native_job
from research.d265_adjacent_five.fixed import durable_candidate
from research.d269_transfer_orders.run import runtime
from research.d270_reflected_allocation import algebra as a
from research.d271_parity_shells import controls, shell

FROZEN=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
LIMITS={"events":4_000_000,"cpu_seconds":220,"wall_seconds":420,
        "input_mib":48,"output_mib":30,"named_evaluations":32}


def sources():
    seen=set()
    for module in tuple(sys.modules.values()):
        loc=getattr(module,"__file__",None)
        if loc:
            path=Path(loc).resolve()
            if path.is_relative_to(ROOT) and ".venv" not in path.parts:
                seen.add(path)
    a.require(seen<=ALLOWED,"actual source closure")
    return {path.relative_to(ROOT).as_posix():path for path in seen} | {
        "prior":PRIOR,"registration":OUT/"REGISTRATION.md","B2-endpoints":B2}


def rejects(action,reason):
    try:
        action()
    except ValueError as error:
        a.require(reason in str(error),"precise adverse classification")
        return str(error)
    raise ValueError("adverse fixture did not fail")


def fixtures(meter):
    variants=[]
    for x,y in ((1,4),(2,3)):
        roles=[f"L{k}" for k in range(1,12) if k!=2*x]+[f"H{k}" for k in range(1,11) if k!=2*y]
        variants.append((1,None,roles))
    for cap in range(4,8):
        variants.append((3,cap,[f"{tag}{k}" for tag in "LH" for k in range(1,cap+1)]))
    covered={}
    for delta,cap,roles in variants:
        gen=shell.basis(roles,delta,cap)
        shell.select(gen,dict.fromkeys(roles,0),delta)
        for kind,r,g,rows in gen:
            meter.charge(4*len(rows))
            actual={(tag,x) for tag in "LU" for x in range(g)}
            a.require({(u,x) for _,u,x,_,_ in rows}==actual=={(v,y) for _,_,_,v,y in rows}
                      and len(rows)==len(actual),"each local block has two exact two-lane permutations")
            if kind not in covered:
                covered[kind]={"neutral":r,"width":g,"rows":rows}
            if cap==7 and any(h=="H7" for h,*_ in rows):
                covered["cap-endpoint"]={"neutral":r,"width":g,"rows":rows}
    a.require({"low-gap-four","low-midpoint","low-mirror","high-mirror","high-gap-two","cap-endpoint"}
              <=covered.keys(),"all specified local controls")
    seed_checks=[]
    roster=controls.core_roles(3,1)
    for parity in range(4):
        demand=controls.targets(roster,3,parity)
        rows=shell.seed(demand,3,True)
        f=len(rows)
        a.audit(rows,f,3,Counter(row[0] for row in rows),meter.charge)
        a.require({("L4",2,1),("L3",f-1,f-1)}<=set(rows),"exact seed designations")
        seed_checks.append({"parity":parity,"rows":rows})
    law=controls.targets(roster,3,0)
    law["L2"]+=1
    adverse=[
        rejects(lambda:shell.seed(law,3,True),"complete roster moment parity"),
        rejects(lambda:shell.select(shell.basis(roster,3),{"L3":1},3),"inadmissible shell parity syndrome"),
    ]
    historical,_,_=meter.read(B2)
    z=historical["labelings"][0]["labels"]
    good=[abs(z[f"b:{end}:0"]-z[f"s:{root}"]) for end,root in ((0,1),(3,2))]
    wrong=[abs(z[f"s:{end}"]-z[f"s:{root}"]) for end,root in ((0,1),(3,2))]
    a.require((good,wrong)==([1,4],[2,8]),"detached endpoint regression with real B2")
    return {"local_blocks":covered,"four_seeds":seed_checks,"adverse":adverse,"B2_fold":[good,wrong]}


def main():
    a.require(sys.version_info[:3]==(3,13,17) and sys.flags.isolated and sys.flags.no_site
              and sys.dont_write_bytecode and Path.cwd().resolve()==ROOT,"bound project interpreter")
    meter=Meter(LIMITS)
    files=sources()
    if sys.argv[1:]==["freeze"]:
        meter.write(ORIGINALS,controls.roster())
        meter.write(FROZEN,{"schema":"lcl.d271.fixed.v1","limits":LIMITS,"source":binding(files),"runtime":runtime(),
                            "originals":sha256(ORIGINALS.read_bytes()).hexdigest()})
        print(sha256(FROZEN.read_bytes()).hexdigest())
        return
    a.require(len(sys.argv)==4 and sys.argv[1]=="verify" and re.fullmatch("[a-f0-9]{64}",sys.argv[2])
              and re.fullmatch("fixed-[0-9]{3}",sys.argv[3]),"exact fixed attempt")
    dest=OUT/sys.argv[3]
    dest.mkdir()
    start, cpu=perf_counter(),process_time()
    try:
        with ExitStack() as locks:
            for path in (*files.values(),FROZEN,ORIGINALS):
                native.locked_file(locks,path)
            config,digest,_=meter.read(FROZEN,sys.argv[2])
            for k in config["runtime"]:
                p=Path(k)
                native.locked_file(locks,p if p.is_absolute() else ROOT/".venv/d269-runtime"/p)
            a.require(config["schema"]=="lcl.d271.fixed.v1" and config["limits"]==LIMITS
                      and config["source"]==binding(files) and config["runtime"]==runtime(),"exact fixed binding")
            roster,_,_=meter.read(ORIGINALS,config["originals"])
            a.require(roster==controls.roster() and len(roster["entries"])<=12,"frozen actual profiles")
            with native.Owned(native.CreateJob(None,None)) as job:
                native_job(native,job.handle)
                member=native.job_pids(job.handle)
                a.require(member["pids"]==[native.api("GetCurrentProcessId",native.DWORD)()],
                          "one exact native fixed member")
                meter.write(dest/"admission.json",{"freeze":digest,"originals":config["originals"],
                                                     "mode":"fixed","member":member,"scientific_nodes":0})
                checks={"fixtures":durable_candidate(dest,"fixtures",fixtures(meter),meter)}
                generated=0
                for entry in roster["entries"]:
                    is_compatible=entry["spec"]["kind"]=="compatible"
                    labels, trace=(controls.compatible if is_compatible else controls.ordinary)(entry,meter)
                    generated+=sum(len(trace.get(k,())) for k in ("rows","incoming","current","cap_rows","seed"))
                    a.require(generated<=200_000,"fixed allocation-row cap")
                    checks[entry["id"]]=durable_candidate(dest,entry["id"],entry | {"trace":trace,
                                                 "labelings":controls.verify_ends(entry,labels,meter)},meter)
                a.require(sources()==files and config["source"]==binding(files) and config["runtime"]==runtime(),
                          "exact after-run custody")
                native_stats=native.accounting(job.handle)
                peak=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                a.require(native_stats["active"]==native_stats["lifetime"]==1
                          and 0<peak.peak_process<=512*1024**2 and 0<peak.peak_job<=512*1024**2,"native fixed commitment")
                meter.write(dest/"receipt.json",meter.measurements() | {"status":"PASS","checks":checks,
                            "reported_rows":generated,"scientific_nodes":0,"peak_commit_bytes":[peak.peak_process,peak.peak_job],
                            "cpu_inclusive":process_time()-cpu,"wall_inclusive":perf_counter()-start})
    except Exception as failure:
        meter.write(dest/"failure.json",meter.measurements() | {"error":str(failure),
                    "cpu_inclusive":process_time()-cpu,"wall_inclusive":perf_counter()-start})
        raise


if __name__=="__main__":
    main()
