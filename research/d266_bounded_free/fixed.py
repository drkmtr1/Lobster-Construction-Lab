"""Bound, one-worker D266 symbolic certificate instantiation."""

from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"evidence/validation/D266_BOUNDED_FREE"
PRIOR = ROOT/"evidence/validation/D265_ADJACENT_FIVE/FREEZE.json"
PRIOR_HASH = "768d799dd9caf72c1fa2c738db73c428efddb020aa57c12b2b34eecb412a2b4f"
LIMITS = {"events":4_000_000,"cpu_seconds":200,"wall_seconds":410,
          "input_mib":80,"output_mib":36,"named_evaluations":64}


def need(ok,why):
    if not ok:
        raise ValueError(why)


def catalog(c,independent,charge):
    result = []
    for q,u,p in c.REGISTRY:
        seed = c.base_seed(q,u,p,charge)
        row = {"key":[q,u,p],"status":"supplied" if seed else "bypassed-numerical"}
        if seed:
            rows,i,w,mark = seed
            expected = {"L1":q,"L4":1} | {h:u+2*(h in c.raised_hosts(q,u,p)) for h in c.FREE}
            expected |= dict.fromkeys(c.common.RIGHT,1)
            independent.audit([x[:3] for x in rows],expected,None,charge)
            need(sorted((h,e) for h,x,y,e in rows)==sorted((h,e) for h,k in expected.items() for e in range(k)),
                 "exact arithmetic terminal indices")
            row.update(rows=rows,cut=[i,w],mark=mark)
        elif p==(0,0):
            row["status"] = "restricted-shared-skew-negative"
        result.append(row)
    need(Counter(x["status"] for x in result)=={"supplied":157,"restricted-shared-skew-negative":7,
                                              "bypassed-numerical":26},"exact registry partition")
    return result


def fixtures(attempt,c,reconstruct,basis,independent,prior,meter):
    charge = meter.charge
    seed = c.base_seed(9,5,(0,0),charge)
    rows,i,w,mark = seed
    pumped,_,_ = c.pump(rows,i,w,mark,charge)
    grown,j,z,new_mark = c.closed(seed,c.adjacent.FREE4,charge)
    after,_,_ = c.pump(grown,j,z,new_mark,charge)
    need(c.counts(pumped)["L1"]==11 and c.counts(after)["L1"]==11,"independent L1 growth order")
    need(c.counts(after)==c.counts(pumped)+Counter({h:4 for h in c.FREE}),"exact selective FREE4 compatibility")
    ids = lambda rs:{(h,e) for h,x,y,e in rs}
    need(ids(rows)<=ids(pumped) and ids(grown)<=ids(after),"both pump orders preserve all old terminal IDs")
    bad_x = [(h,rows[1][1] if k==0 else x,y,e) for k,(h,x,y,e) in enumerate(rows)]
    bad_anchor = [(h,x,y,8 if h=="L4" else e) for h,x,y,e in rows]
    finite = basis.extract(c.core.seed("unit",charge)[0],"L1",charge)
    demand = dict(c.counts(rows))
    demand["L1"] -= 2
    demand["L2"] += 2
    arithmetic = lambda rs,quota: independent.audit([r[:3] for r in rs],quota,None,charge)
    bad = [prior.reject("resource-collision",lambda: arithmetic(bad_x,c.counts(rows)),"complete independent raw palettes"),
           prior.reject("wrong-multiplicity",lambda: arithmetic(rows,demand),"exact independent host quotas"),
           prior.reject("lost-anchor",lambda: c.at_mark(bad_anchor,i,w,mark,charge),"actual returned identities"),
           prior.reject("wrong-boundary",lambda: c.at_mark(rows,i,w,3,charge),"false selective L1 mark"),
           prior.reject("unclosed-prefix",
                        lambda: c.adjacent.closed_projection(c.adjacent.unit_right(1,1,charge)[0],
                                                            c.adjacent.FREE4,charge),"actual closed three-column prefix"),
           prior.reject("isolated-width",lambda: basis.place(finite,51,charge),"joined exact normalized equation")]
    fixture = attempt/"interrupted"
    fixture.mkdir()
    interrupted = {"role":"fixed-interruption-fixture","key":[9,5,[0,0]],"rows":rows}
    try:
        prior.durable_candidate(fixture,"candidate",interrupted,meter,True)
    except InterruptedError:
        _,digest,size = meter.read(fixture/"candidate.json")
        try:
            prior.durable_candidate(fixture,"candidate",{"replacement":True},meter)
        except FileExistsError:
            _,old,_ = meter.read(fixture/"candidate.json")
            need(old==digest and not (fixture/"publication.json").exists(),"exact candidate bytes after stop")
        else:
            raise ValueError("duplicate evidence path was accepted")
        meter.write(fixture/"status.json",{"status":"INTERRUPTED","promoted":False,"bytes":size,
                                         "sha256":digest,"collision_rejected":True})
    else:
        raise ValueError("missing intended fixed publication interruption")
    meter.write(attempt/"PUMPS.json",{"base":rows,"pump":pumped,"free4":grown,"both":after,
                                     "skew":[i,w],"mark":mark,"lifted_mark":new_mark,"adverse":bad})


def main():
    start_cpu,start_wall = process_time(),perf_counter()
    mode = sys.argv[1]
    need(mode in ("freeze","verify") and Path.cwd().resolve()==ROOT and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode,"exact isolated fixed entry")
    old = PRIOR.read_bytes()
    need(sha256(old).hexdigest()==PRIOR_HASH,"exact prior executed closure seed")
    expected = {s for s in json.loads(old)["sources"] if s.endswith(".py")} | {
        "research/d266_bounded_free/fixed.py","research/d266_bounded_free/construct.py",
        "research/d266_bounded_free/reconstruct.py"}
    for s in expected:
        p = ROOT/s
        need(not p.with_suffix(".pyc").exists() and not list((p.parent/"__pycache__").glob(p.stem+".*.pyc")),
             "current repository cache candidate")
    sys.path.insert(0,str(ROOT))
    from research.d204_readiness_v4 import native
    from research.d254_archived_donor.crosswalk import Meter
    from research.d261_exceptional_basis import basis
    from research.d264_small_right import fixed as retained, reconstruction as independent, weighted
    from research.d265_adjacent_five import fixed as prior
    from research.d266_bounded_free import construct as c,reconstruct
    prior.source_check(expected,True)
    admitted = {s:ROOT/s for s in expected | set(reconstruct.DEPENDS)}
    admitted.update(wrapper=ROOT/"research/d266_bounded_free/launch.ps1",prior=PRIOR,
                    registration=OUT/"REGISTRATION.md")
    runtime = retained.runtime()
    if mode=="freeze":
        payload = retained.write(OUT/"ORIGINALS.json",reconstruct.roster())
        frozen = retained.write(OUT/"FREEZE.json",{"schema":"lcl.d266.fixed.freeze.v1","originals":sha256(payload).hexdigest(),
                                "sources":retained.binding(admitted),"runtime":runtime,"limits":LIMITS})
        print(sha256(frozen).hexdigest())
        return
    need(len(sys.argv)==4,"exact fixed admission arguments")
    tag = sys.argv[3]
    need(tag.startswith("fixed-") and all(x in "abcdefghijklmnopqrstuvwxyz0123456789-" for x in tag),"fresh fixed name")
    attempt = OUT/tag
    attempt.mkdir()
    meter = Meter(LIMITS)
    try:
        with ExitStack() as stack:
            for path in (*admitted.values(),OUT/"FREEZE.json",OUT/"ORIGINALS.json"):
                native.locked_file(stack,path)
            frozen,_,_ = meter.read(OUT/"FREEZE.json",sys.argv[2])
            need(frozen["schema"]=="lcl.d266.fixed.freeze.v1" and frozen["limits"]==LIMITS
                 and frozen["sources"]==retained.binding(admitted) and frozen["runtime"]==runtime,"fixed actual frozen binding")
            roster,_,_ = meter.read(OUT/"ORIGINALS.json",frozen["originals"])
            need(roster==reconstruct.roster(),"exact frozen prelabel dossier")
            with native.Owned(native.CreateJob(None,None)) as job:
                retained.native_job(native,job.handle)
                meter.write(attempt/"admission.json",{"freeze":sys.argv[2],"originals":frozen["originals"],"discovery":False,
                                                     "runtime":runtime,"commit_limit":512*1024**2})
                fixtures(attempt,c,reconstruct,basis,independent,prior,meter)
                docket = catalog(c,independent,meter.charge)
                meter.write(attempt/"CROSSWALK.json",docket)
                custody = {}
                for j,entry in enumerate(roster):
                    cert = reconstruct.verify(entry,meter)
                    name = f"certificate-{j:02}"
                    custody[name] = prior.durable_candidate(attempt,name,{"frozen":entry,"certificate":cert},meter)
                prior.source_check(expected,True)
                need(frozen["sources"]==retained.binding(admitted) and frozen["runtime"]==retained.runtime(),"postrun bindings")
                stats = native.accounting(job.handle)
                peak = native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                need(stats["active"]==stats["lifetime"]==1 and 0<peak.peak_process<=512*1024**2
                     and 0<peak.peak_job<=512*1024**2,"actual one-process resource outcome")
                meter.write(attempt/"receipt.json",meter.measurements() | {"status":"PASS","native":stats,
                            "peak_process":peak.peak_process,"peak_job":peak.peak_job,"search_nodes":0,
                            "whole_cpu_s":process_time()-start_cpu,"whole_wall_s":perf_counter()-start_wall,
                            "audited_publication":custody})
                print(meter.measurements())
    except Exception as error:
        retained.write(attempt/"failure.json",meter.measurements() | {"error":type(error).__name__,"cause":str(error),
                     "whole_cpu_s":process_time()-start_cpu,"whole_wall_s":perf_counter()-start_wall})
        raise


if __name__=="__main__":
    main()
