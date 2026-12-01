"""Frozen fixed-only execution and inert qualification."""

from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import perf_counter, process_time

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=ROOT/"evidence/validation/D272_SUPPORT_SEPARATED"
PRIOR=ROOT/"evidence/validation/D271_PARITY_SHELLS/FREEZE.json"
B2=ROOT/"evidence/validation/D269_TRANSFER_ORDERS/repair-003/science-001/B2.json"
raw=PRIOR.read_bytes()
if sha256(raw).hexdigest()!="f3a96de8cbb595be8bc94157397b0fdfa61e6495882e954d886276e35e0e5200":
    raise ValueError("accepted predecessor fixed identity")
allowed={ROOT/k for k in json.loads(raw)["source"] if k.endswith(".py")}
allowed.update(HERE/k for k in ("fixed.py","controls.py","supply.py"))
allowed.add(ROOT/"research/d270_reflected_allocation/native_controls.py")
for path in allowed:
    if path.with_suffix(".pyc").exists() or list((path.parent/"__pycache__").glob(path.stem+".*.pyc")):
        raise ValueError(f"repository bytecode candidate before import: {path.name}")
sys.path.insert(0,str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding, native_job
from research.d265_adjacent_five.fixed import durable_candidate
from research.d269_transfer_orders.run import runtime
from research.d270_reflected_allocation import algebra as a
from research.d270_reflected_allocation.native_controls import observe
from research.d271_parity_shells.controls import verify_ends
from research.d272_support_separated import controls,supply

FROZEN=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
LIMITS={"events":4_000_000,"cpu_seconds":220,"wall_seconds":420,
        "input_mib":48,"output_mib":30,"named_evaluations":32}


def sources():
    seen=set()
    for module in tuple(sys.modules.values()):
        file=getattr(module,"__file__",None)
        if file:
            path=Path(file).resolve()
            if path.is_relative_to(ROOT) and ".venv" not in path.parts:
                seen.add(path)
    a.require(seen<=allowed,"actual repository module closure")
    return {p.relative_to(ROOT).as_posix():p for p in seen}|{
        "prior":PRIOR,"registration":OUT/"REGISTRATION.md","B2-endpoints":B2}


def rejected(func,expected):
    try:
        func()
    except ValueError as e:
        a.require(expected in str(e),"precise adverse scope")
        return str(e)
    raise ValueError("unexpected adverse success")


def fixtures(meter):
    results=[]
    for kind,r,g,rows in (supply.low_block("L16",1),supply.high_block(4,5,4,3),supply.high_block(3,4,0,3)):
        both={(tag,i) for tag in "LU" for i in range(g)}
        a.require(len(rows)==2*g and {(u,x) for _,u,x,_,_ in rows}==both=={(v,y) for _,_,_,v,y in rows},
                  "full normalized independent palettes")
        results.append({"kind":kind,"neutral":r,"width":g,"rows":rows})
    no_neutral={"L1":2,"L3":2,"H1":2,"H2":2}
    adverse=[rejected(lambda:supply.independent_seed(no_neutral,["L3","H1","H2"],1,False),"support neutral seed")]
    wrong=controls.roster()["entries"][1]["profile"]
    wrong[0][0]=1
    adverse.append(rejected(lambda:controls.placement(wrong,2),"support flanks"))
    former,_,_=meter.read(B2)
    values=former["labelings"][0]["labels"]
    right=[abs(values[f"b:{e}:0"]-values[f"s:{s}"]) for e,s in ((0,1),(3,2))]
    wrong=[abs(values[f"s:{e}"]-values[f"s:{s}"]) for e,s in ((0,1),(3,2))]
    a.require((right,wrong)==([1,4],[2,8]),"actual detached exterior regression")
    return {"local_blocks":results,"adverse":adverse,"B2_fold":[right,wrong]}


def main():
    a.require(Path.cwd().resolve()==ROOT and sys.flags.isolated and sys.flags.no_site
              and sys.dont_write_bytecode and sys.version_info[:3]==(3,13,17),"exact project runtime")
    meter=Meter(LIMITS)
    files=sources()
    if sys.argv[1:]==["freeze"]:
        meter.write(ORIGINALS,controls.roster())
        meter.write(FROZEN,{"schema":"lcl.d272.fixed.v1","limits":LIMITS,"source":binding(files),"runtime":runtime(),
                            "originals":sha256(ORIGINALS.read_bytes()).hexdigest()})
        print(sha256(FROZEN.read_bytes()).hexdigest())
        return
    if sys.argv[1:]==["inert"]:
        meter.write(OUT/"NATIVE-001.json",[observe(False),observe(True)])
        return
    a.require(len(sys.argv)==4 and sys.argv[1]=="verify" and re.fullmatch("[a-f0-9]{64}",sys.argv[2])
              and re.fullmatch("fixed-[0-9]{3}",sys.argv[3]),"exact fixed attempt")
    dest=OUT/sys.argv[3]
    dest.mkdir()
    start,cpu=perf_counter(),process_time()
    try:
        with ExitStack() as locks:
            for path in (*files.values(),FROZEN,ORIGINALS):
                native.locked_file(locks,path)
            config,digest,_=meter.read(FROZEN,sys.argv[2])
            for key in config["runtime"]:
                p=Path(key)
                native.locked_file(locks,p if p.is_absolute() else ROOT/".venv/d269-runtime"/p)
            a.require(config["schema"]=="lcl.d272.fixed.v1" and config["limits"]==LIMITS
                      and config["source"]==binding(files) and config["runtime"]==runtime(),"exact fixed binding")
            roster,_,_=meter.read(ORIGINALS,config["originals"])
            a.require(roster==controls.roster() and len(roster["entries"])<=12,"independently frozen actual profiles")
            with native.Owned(native.CreateJob(None,None)) as job:
                native_job(native,job.handle)
                member=native.job_pids(job.handle)
                a.require(member["pids"]==[native.api("GetCurrentProcessId",native.DWORD)()],"one exact native member")
                meter.write(dest/"admission.json",{"freeze":digest,"originals":config["originals"],"member":member,
                                                     "mode":"fixed","scientific_nodes":0})
                checks={"fixtures":durable_candidate(dest,"fixtures",fixtures(meter),meter)}
                generated=0
                for entry in roster["entries"]:
                    maker=controls.compatible if entry["spec"]["kind"]=="compatible" else controls.direct
                    labels,trace,kind=maker(entry,meter)
                    generated+=sum(len(trace.get(k,())) for k in ("rows","incoming","current","cap_rows","base_rows"))
                    a.require(generated<=200_000,"fixed row cap")
                    check_entry=entry|{"spec":entry["spec"]|{"kind":kind}}
                    checks[entry["id"]]=durable_candidate(dest,entry["id"],entry|{"construction":kind,"trace":trace,
                                         "labelings":verify_ends(check_entry,labels,meter)},meter)
                a.require(sources()==files and config["source"]==binding(files) and config["runtime"]==runtime(),
                          "exact after-run custody")
                stats=native.accounting(job.handle)
                peak=native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                a.require(stats["active"]==stats["lifetime"]==1 and 0<peak.peak_process<=512*1024**2
                          and 0<peak.peak_job<=512*1024**2,"observed native commitment")
                meter.write(dest/"receipt.json",meter.measurements()|{"status":"PASS","checks":checks,"reported_rows":generated,
                            "scientific_nodes":0,"peak_commit_bytes":[peak.peak_process,peak.peak_job],
                            "cpu_inclusive":process_time()-cpu,"wall_inclusive":perf_counter()-start})
    except Exception as error:
        meter.write(dest/"failure.json",meter.measurements()|{"error":str(error),
                     "cpu_inclusive":process_time()-cpu,"wall_inclusive":perf_counter()-start})
        raise


if __name__=="__main__":
    main()
