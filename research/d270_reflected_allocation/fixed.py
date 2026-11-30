"""Source-bound fixed verification only; no graph generation or scientific entry point."""

from collections import Counter
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "research/d270_reflected_allocation"
OUT = ROOT / "evidence/validation/D270_REFLECTED_ALLOCATION"
OLD = ROOT / "evidence/validation/D269_TRANSFER_ORDERS/repair-003"
PRIOR = OLD / "FREEZE.json"
before = PRIOR.read_bytes()
if sha256(before).hexdigest() != "3015440be86b7d5f851d37185d85a17e6b8aa514b8b57e3cf105bde1da3d5458":
    raise ValueError("accepted predecessor freeze identity")
ALLOWED = {ROOT / key for key in json.loads(before)["sources"] if key.endswith(".py")}
ALLOWED.update(HERE / name for name in ("fixed.py","controls.py","algebra.py"))
for candidate in ALLOWED:
    if candidate.with_suffix(".pyc").exists() or list((candidate.parent/"__pycache__").glob(candidate.stem+".*.pyc")):
        raise ValueError(f"repository cache candidate before import: {candidate.name}")
sys.path.insert(0, str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding, native_job
from research.d265_adjacent_five.fixed import durable_candidate
from research.d269_transfer_orders.run import runtime
from research.d270_reflected_allocation import algebra as a, controls

ORIGINALS = OUT / "ORIGINALS-002.json"
FREEZE = OUT / "FREEZE-002.json"
LIMITS = {"events": 1_000_000, "cpu_seconds": 120, "wall_seconds": 180,
          "input_mib": 32, "output_mib": 12, "named_evaluations": 32}


def source_files():
    observed = set()
    for mod in tuple(sys.modules.values()):
        loc = getattr(mod,"__file__",None)
        if loc:
            p = Path(loc).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                observed.add(p)
    a.require(observed<=ALLOWED,"actual repository module closure including entry")
    return {p.relative_to(ROOT).as_posix():p for p in observed} | {
        "prior": PRIOR,
        "registration": OUT / "REGISTRATION.md",
        "B2": OLD / "science-001/B2.json",
        "B2-raw": OLD / "science-001/B2-raw.json",
        "mixed-raw": OLD / "qualification-001/known-raw.json",
        "mixed-split": OLD / "qualification-001/mixed-split.json",
    }


def reject(action, why):
    try:
        action()
    except ValueError as failure:
        a.require(why in str(failure), "precise adverse disposition")
        return str(failure)
    raise RuntimeError("adverse path unexpectedly admitted")


def controls_only(meter):
    odd = [("L1",0,2),("H1",1,0),("L4",2,1)]
    quota = Counter(r[0] for r in odd)
    _, exceptions = a.audit(odd,3,3,quota,meter.charge)
    a.require(len(exceptions)==3 and a.fold(1,3)==("L",1), "single actual center and every tiny exception")
    failures = [
        reject(lambda:a.audit(odd,3,3,quota+Counter({"L1":1}),meter.charge),"exact multiplicities"),
        reject(lambda:a.audit(odd[:2]+[("L4",2,2)],3,3,quota,meter.charge),"exact two raw palettes"),
        reject(lambda:a.audit([("L1",0,0),("H1",1,2),("L4",2,1)],3,3,quota,meter.charge),
               "exact central exception"),
    ]
    source = [tuple(row) for row in controls.load("science-001","B2-raw",meter)["rows"]]
    failures.append(reject(lambda:a.sparse(source,1,[[1,"H2",1]],meter.charge),"actual sparse splice mark"))
    fails = []
    for u in (0,4,5):
        demands = {f"L{k}": 2 if k in (1,4,8,14) else 1 for k in range(1,15) if k!=2}
        demands.update({f"H{k}":1 for k in range(1,14) if k!=8})
        demands["L14"] += 2*u
        total = sum(demands.values())
        qh = sum(q for h,q in demands.items() if h.startswith("H"))
        moment = sum((int(h[1:])-(h.startswith("L")))*q for h,q in demands.items())
        cap = qh*(total-qh)
        a.require((moment,cap)==(196+26*u,204+24*u) and (moment>cap)==(u==5),"A2 exact moment threshold")
        fails.append([u,moment,cap])
    return {"three_row_center": odd, "actual_exceptions": exceptions, "rejections": failures, "A2_moment": fails}


def main():
    a.require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
              and sys.version_info[:3]==(3,13,17) and Path.cwd().resolve()==ROOT,"isolated project CPU interpreter")
    m = Meter(LIMITS)
    files = source_files()
    if sys.argv[1:] == ["freeze"]:
        m.write(ORIGINALS,controls.roster(m))
        m.write(FREEZE,{"schema":"lcl.d270.fixed.v1","limits":LIMITS,"source":binding(files),"runtime":runtime(),
                        "originals":sha256(ORIGINALS.read_bytes()).hexdigest()})
        print(sha256(FREEZE.read_bytes()).hexdigest())
        return
    a.require(len(sys.argv)==4 and sys.argv[1]=="verify" and re.fullmatch("[a-f0-9]{64}",sys.argv[2])
              and re.fullmatch("fixed-[0-9]{3}",sys.argv[3]),"fresh exact fixed identity")
    attempt = OUT / sys.argv[3]
    attempt.mkdir()
    start_cpu, start_wall = process_time(), perf_counter()
    try:
        with ExitStack() as held:
            for p in (*files.values(),ORIGINALS,FREEZE):
                native.locked_file(held,p)
            config,digest,_ = m.read(FREEZE,sys.argv[2])
            root_runtime = ROOT/".venv/d269-runtime"
            for fname in config["runtime"]:
                p = Path(fname)
                native.locked_file(held,p if p.is_absolute() else root_runtime/p)
            a.require(config["schema"]=="lcl.d270.fixed.v1" and config["limits"]==LIMITS
                      and config["source"]==binding(files) and config["runtime"]==runtime(),"immutable admission")
            roster,_,_ = m.read(ORIGINALS,config["originals"])
            a.require(roster==controls.roster(m),"independently frozen roster")
            with native.Owned(native.CreateJob(None,None)) as job:
                native_job(native,job.handle)
                initial = native.job_pids(job.handle)
                a.require(initial["pids"]==[native.api("GetCurrentProcessId",native.DWORD)()],
                          "exact live single contained fixed process")
                m.write(attempt/"admission.json",{"freeze":digest,"mode":"fixed-only","originals":config["originals"],
                                                "native":initial,"scientific_nodes":0})
                files_before = source_files()
                checks = {"fixtures":durable_candidate(attempt,"fixtures",controls_only(m),m)}
                for entry in roster["entries"]:
                    maker = controls.exchange_rows if entry["id"].startswith("exchange") else controls.preservation_rows
                    labels,trace = maker(entry,m)
                    cert = entry | {"trace":trace,"labelings":controls.endpoint_audit(entry,labels,m)}
                    checks[entry["id"]] = durable_candidate(attempt,entry["id"],cert,m)
                a.require(files_before==source_files() and config["source"]==binding(files)
                          and config["runtime"]==runtime(),"post-verification source and runtime")
                live = native.accounting(job.handle)
                limits = native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                a.require(live["active"]==live["lifetime"]==1 and 0<limits.peak_process<=512*1024**2
                          and 0<limits.peak_job<=512*1024**2,"actual normal fixed commitment")
                m.write(attempt/"receipt.json",m.measurements() | {"status":"PASS","checks":checks,
                         "scientific_nodes":0,"native":live,"peaks":[limits.peak_process,limits.peak_job],
                         "cpu_inclusive":process_time()-start_cpu,"wall_inclusive":perf_counter()-start_wall})
    except Exception as failure:
        m.write(attempt/"failure.json",m.measurements() | {"error":str(failure),
                 "cpu_inclusive":process_time()-start_cpu,"wall_inclusive":perf_counter()-start_wall})
        raise


if __name__=="__main__":
    main()
