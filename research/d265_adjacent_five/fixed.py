"""One-worker D265 fixed evidence and executed publication fixtures."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"evidence/validation/D265_ADJACENT_FIVE"
PARENT_FREEZE = ROOT/"evidence/validation/D264_SMALL_RIGHT/FREEZE.json"
PARENT_HASH = "72b23bdd6ba8035d2d6ee3e59b20fec93554e8b7454bcc6a30e4264f9b230cc3"
LIMITS = {"events":4_000_000,"cpu_seconds":200,"wall_seconds":410,
          "input_mib":80,"output_mib":36,"named_evaluations":64}


def require(ok,message):
    if not ok:
        raise ValueError(message)


def source_check(expected,check_imports):
    for rel in expected:
        p = ROOT/rel
        require(not p.with_suffix(".pyc").exists() and
                not list((p.parent/"__pycache__").glob(p.stem+".*.pyc")),"repository cache: "+rel)
    if check_imports:
        observed = set()
        for mod in tuple(sys.modules.values()):
            location = getattr(mod,"__file__",None)
            if location:
                p = Path(location).resolve()
                if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                    observed.add(p.relative_to(ROOT).as_posix())
        require(observed==expected,"exact current import closure: "+repr(sorted(observed^expected)))


def durable_candidate(directory,name,data,meter,interrupted=False):
    raw = directory/f"{name}.json"
    meter.write(raw,data)
    if interrupted:
        raise InterruptedError("fixed-control interruption after raw candidate, before custody receipt")
    obj,digest,n = meter.read(raw)
    expected = (json.dumps(data,separators=(",",":"),allow_nan=False)+"\n").encode("utf-8")
    meter.charge(1+len(expected)//64)
    require(type(obj) is dict and n==len(expected) and digest==sha256(expected).hexdigest(),
            "exact retained candidate bytes")
    return {"sha256":digest,"bytes":n}


def reject(name,call,message):
    try:
        call()
    except ValueError as error:
        require(message in str(error),"wrong rejection for "+name)
    else:
        raise ValueError("adverse fixture accepted: "+name)
    return name


def arithmetic(attempt,construct,reconstruct,basis,independent,common,meter):
    charge = meter.charge
    seeds = []
    rows_unit = {}
    for u,e,m in construct.BASE_KEYS:
        right = construct.BINARY[m]
        rows,cut = construct.supply(u,e,right,1,charge)
        independent.audit([r[:3] for r in rows],construct.demand(u,e,right,1),None,charge)
        seeds.append({"key":[u,e,m],"rows":rows,"skew":cut})
        if m==0:
            rows_unit[u,e] = rows
    require(len(seeds)==32 and [tuple(s["key"]) for s in seeds[:8]]==list(construct.HARDEST),"complete hard-gated fixed roster")
    # Actual local-pump control, including closed-prefix transport before growth.
    base,c = common.marked_control(charge)
    old = independent.indexed(base)
    raised = construct.closed_projection(old,common.COMMON4,charge)
    c += len(common.COMMON4)
    independent.audit([r[:3] for r in raised],construct.demand(11,0,(1,1,1),5),c,charge)
    pumped = independent.pump(raised,c,charge)
    independent.audit([r[:3] for r in pumped],construct.demand(11,0,(1,1,1),7),c,charge)
    free4 = construct.closed_projection(rows_unit[5,1],construct.FREE4,charge)
    gain = Counter(h for h,*_ in free4)-Counter(h for h,*_ in rows_unit[5,1])
    require(gain=={"L2":4,"H2":4,"L3":4,"H3":4},"exact optional four-free increase")
    invalid = list(pumped)
    h,x,y,e = invalid[0]
    invalid[0] = (h,invalid[1][1],y,e)
    unpinned = [(*r[:3],r[3]+1 if r[0]=="L4" and r[1]==2 else r[3]) for r in raised]
    isolated = basis.extract(common.core.seed("unit",charge)[0],"L1",charge)
    swapped = deepcopy(next(e for e in reconstruct.roster() if e["spec"][-1]=="right-core-pair"))
    same_quota = [k for k in construct.FIVE_ROLES if k not in ("L2","H2","L1")]
    g = swapped["g5"]
    g["L2"],g[same_quota[0]] = g[same_quota[0]],g["L2"]
    bad = [
        reject("duplicate-resource",lambda: independent.audit([r[:3] for r in invalid],
               construct.demand(11,0,(1,1,1),7),c,charge),"complete independent raw palettes"),
        reject("wrong-demand",lambda: independent.audit([r[:3] for r in pumped],
               construct.demand(11,0,(1,1,3),5),c,charge),"exact independent host quotas"),
        reject("anchor-index-loss",lambda: independent.pump(unpinned,c,charge),"exact old terminal indices"),
        reject("incompatible-closed-prefix",lambda: construct.closed_projection(rows_unit[1,1],common.COMMON4,charge),
               "actual closed three-column prefix"),
        reject("false-pending-mark",lambda: independent.audit([r[:3] for r in raised],
               construct.demand(11,0,(1,1,1),5),3,charge),"independent exact exterior mark"),
        reject("historical-isolated-width",lambda: basis.place(isolated,51,charge),"joined exact normalized equation"),
        reject("wrong-physical-pair",lambda: reconstruct.validate_ports(swapped,
               construct.demand(7,0,(1,3,3),3)),"literal same-side whole pairs"),
    ]
    fixture = attempt/"interrupted"
    fixture.mkdir()
    try:
        durable_candidate(fixture,"candidate",{"seed":seeds[0],"qualification_only":True},meter,True)
    except InterruptedError as error:
        require(not (fixture/"promotion.json").exists(),"unpromoted interrupted record")
        data,hash_,count = meter.read(fixture/"candidate.json")
        require(data["qualification_only"] and data["seed"]["key"]==list(construct.HARDEST[0]),"exact retained interruption bytes")
        try:
            durable_candidate(fixture,"candidate",{"replacement":True},meter)
        except FileExistsError:
            _,retained_hash,_ = meter.read(fixture/"candidate.json")
            require(retained_hash==hash_,"exclusive collision preserves bytes")
        else:
            raise ValueError("duplicate candidate path admitted")
        meter.write(fixture/"status.json",{"status":"INTERRUPTED","candidate_sha256":hash_,"bytes":count,
                                         "reason":str(error),"promoted":False,"collision_rejected":True})
    else:
        raise ValueError("interrupted publication fixture failed")
    meter.write(attempt/"arithmetical.json",{"all_base":seeds,"mark":{"source":old,"raised":raised,
                "pumped":pumped,"cut":c},"free4":{"source":rows_unit[5,1],"grown":free4},"adverse":bad})
    return pumped,c


def main():
    start_cpu,start_wall = process_time(),perf_counter()
    mode = sys.argv[1]
    require(mode in ("freeze","verify") and Path.cwd().resolve()==ROOT and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode,"isolated fixed entry")
    prior = PARENT_FREEZE.read_bytes()
    require(sha256(prior).hexdigest()==PARENT_HASH,"exact prior executed closure seed")
    expected = {s for s in json.loads(prior)["sources"] if s.endswith(".py")} | {
        "research/d265_adjacent_five/construct.py","research/d265_adjacent_five/reconstruct.py",
        "research/d265_adjacent_five/fixed.py"}
    source_check(expected,False)
    sys.path.insert(0,str(ROOT))
    from research.d264_small_right import fixed as retained
    from research.d204_readiness_v4 import native
    from research.d254_archived_donor.crosswalk import Meter
    from research.d261_exceptional_basis import basis
    from research.d264_small_right import reconstruction as independent, construct as common, weighted
    from research.d265_adjacent_five import construct,reconstruct
    source_check(expected,True)
    admitted = {s:ROOT/s for s in expected | set(reconstruct.CAP_BINDINGS)}
    admitted["registration"] = OUT/"REGISTRATION.md"
    admitted["wrapper"] = ROOT/"research/d265_adjacent_five/launch.ps1"
    admitted["prior_executed_closure"] = PARENT_FREEZE
    runtime = retained.runtime()
    if mode=="freeze":
        data = retained.write(OUT/"ORIGINALS.json",reconstruct.roster())
        freeze = retained.write(OUT/"FREEZE.json",{"schema":"lcl.d265.fixed.freeze.v1","originals":sha256(data).hexdigest(),
                "sources":retained.binding(admitted),"runtime":runtime,"limits":LIMITS})
        print(sha256(freeze).hexdigest())
        return
    require(len(sys.argv)==4,"exact fixed admission arguments")
    tag = sys.argv[3]
    require(tag.startswith("fixed-") and all(c in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in tag),"fresh identity")
    attempt = OUT/tag
    attempt.mkdir()
    meter = Meter(LIMITS)
    try:
        with ExitStack() as stack:
            for path in (*admitted.values(),OUT/"FREEZE.json",OUT/"ORIGINALS.json"):
                native.locked_file(stack,path)
            frozen,_,_ = meter.read(OUT/"FREEZE.json",sys.argv[2])
            require(frozen["schema"]=="lcl.d265.fixed.freeze.v1" and frozen["limits"]==LIMITS
                    and frozen["runtime"]==runtime and frozen["sources"]==retained.binding(admitted),"exact fixed closure binding")
            roster,_,_ = meter.read(OUT/"ORIGINALS.json",frozen["originals"])
            require(roster==reconstruct.roster(),"exact frozen named ports")
            with native.Owned(native.CreateJob(None,None)) as job:
                retained.native_job(native,job.handle)
                meter.write(attempt/"admission.json",{"freeze":sys.argv[2],"originals":frozen["originals"],"runtime":runtime,
                                                     "discovery":False,"commit_limit":512*1024**2})
                pumped,c = arithmetic(attempt,construct,reconstruct,basis,independent,common,meter)
                custody = {}
                for j,e in enumerate(roster):
                    u,k,right,t,*_,flavor = e["spec"]
                    if flavor=="transported-mark":
                        rows,cut,mark = pumped,{"local_cut":c},c
                    else:
                        rows,cut = construct.supply(u,k,right,t,meter.charge)
                        mark = None
                    require(len(rows)<=67,"fixed numerical width ceiling")
                    result = reconstruct.verify(e,rows,mark,meter)
                    name = f"certificate-{j:02}"
                    custody[name] = durable_candidate(attempt,name,{"frozen":e,"cut":cut,"certificate":result},meter)
                source_check(expected,True)
                require(frozen["sources"]==retained.binding(admitted) and frozen["runtime"]==retained.runtime(),
                        "unchanged executed package and actual runtime")
                stats = native.accounting(job.handle)
                peak = native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                require(stats["active"]==stats["lifetime"]==1 and 0<peak.peak_process<=512*1024**2
                        and 0<peak.peak_job<=512*1024**2,"actual fixed native resource check")
                result = meter.measurements() | {"peak_process":peak.peak_process,"peak_job":peak.peak_job,
                           "whole_cpu_s":process_time()-start_cpu,"whole_wall_s":perf_counter()-start_wall,
                           "native":stats,"protected_checks":meter.named,"search_nodes":0,"status":"PASS",
                           "audited_publication":custody}
                meter.write(attempt/"receipt.json",result)
                print(meter.measurements())
    except Exception as error:
        retained.write(attempt/"failure.json",meter.measurements() | {"error":type(error).__name__,"cause":str(error),
                     "whole_cpu_s":process_time()-start_cpu,"whole_wall_s":perf_counter()-start_wall})
        raise


if __name__=="__main__":
    main()
