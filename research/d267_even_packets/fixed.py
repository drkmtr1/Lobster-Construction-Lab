"""One-worker fixed instantiation and immutable publication. No discovery path."""

from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"evidence/validation/D267_EVEN_PACKETS"
HERE = ROOT/"research/d267_even_packets"
PRIOR = ROOT/"evidence/validation/D266_BOUNDED_FREE/FREEZE.json"
FROZEN = OUT/"FREEZE_002.json"
LIMITS = {"events":4_000_000,"input_mib":96,"output_mib":48,"named_evaluations":64,
          "cpu_seconds":180,"wall_seconds":360}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def observed_sources():
    paths = set()
    for module in tuple(sys.modules.values()):
        location = getattr(module,"__file__",None)
        if location:
            path = Path(location).resolve()
            if path.is_relative_to(ROOT) and ".venv" not in path.parts:
                paths.add(path.relative_to(ROOT).as_posix())
    return paths


def adverse(m, sources, reconstruct, prior, meter, attempt):
    charge = meter.charge
    seed = m.corner(charge)
    require(m.marks(seed,charge).get(0) == 3, "exact empty seed")
    case = [*seed]
    case[0] = (case[0][0],case[0][1],False,case[0][3])
    rejection = [prior.reject("noninteger-coordinate",lambda: m.check(case,charge),"integer reflected")]
    case = [seed[1],*seed[1:]]
    rejection.append(prior.reject("duplicated-resource",lambda: m.check(case,charge),"packet inventories"))
    rejection.append(prior.reject("wrong-quota",lambda: m.check(seed,charge,(2,)*8),"prescribed demands"))
    rejection.append(prior.reject("fake-frontier",lambda: sources.steps(seed,((99,m.B0),),charge),"genuine mark"))
    rejection.append(prior.reject("false-empty-frontier-on-P2",lambda: sources.parity(m.P2,charge),"genuine parity"))
    wrong_tag = [*seed]
    h, _, x, y = wrong_tag[0]
    wrong_tag[0] = (h,"LU",x,y)
    rejection.append(prior.reject("wrong-reflected-mask",lambda: m.check(wrong_tag,charge),"reflected equation"))
    rejection.append(prior.reject("wrong-lanes",lambda: sources.archive_row("L1",-1,0,0,2),"archive lane"))
    rejection.append(prior.reject("invalid-odd-selection",
                                  lambda: reconstruct.require_even_pairs({"1":[{"values":[1,2]}]}),"positive even"))
    from research.d253_size_six_cap import named
    pins = named.core_seed(1)
    lost = [(h,x,y,e+(h=="L4")) for h,x,y,e in pins]
    rejection.append(prior.reject("missing-designation",lambda: m.attach(lost,seed,charge),"returned identities"))
    rejection.append(prior.reject("nonreturn-width-five",
                                  lambda: m.check(sources.D235[:10],charge),"packet inventories"))
    candidate = attempt/"interruption-fixture"
    candidate.mkdir()
    try:
        prior.durable_candidate(candidate,"raw-candidate",{"fixture":True,"rows":seed},meter,True)
    except InterruptedError:
        _, digest, size = meter.read(candidate/"raw-candidate.json")
        try:
            prior.durable_candidate(candidate,"raw-candidate",{"replaced":True},meter)
        except FileExistsError:
            meter.read(candidate/"raw-candidate.json",digest)
        else:
            raise ValueError("interrupted immutable candidate replaced")
        meter.write(candidate/"terminal.json",{"status":"INTERRUPTED","published":False,"sha256":digest,"bytes":size})
    else:
        raise ValueError("fixed interruption fixture did not interrupt")
    meter.write(attempt/"adverse.json",{"rejections":rejection,"interruption":"retained raw candidate"})


def run(m, sources, reconstruct, audit, prior, roster, attempt, meter):
    charge = meter.charge
    adverse(m, sources, reconstruct, prior, meter, attempt)
    menu, unresolved = sources.crosswalk(meter)
    for cert in menu.values():
        expected = dict(zip(m.HOSTS,cert["demands"],strict=True))
        for f in (9,11):
            audit.packet(cert["rows"],cert["n"],expected,cert["marks"],charge,f)
    custody = {"crosswalk":prior.durable_candidate(attempt,"crosswalk",
                 {"supplied":menu,"unresolved":unresolved},meter)}
    for entry in roster["targets"]:
        cert = reconstruct.verify(entry,menu,meter)
        for position,witness in enumerate(cert["named"]):
            original, folded = audit.endpoints(entry["profile"],witness["labels"],bool(position),charge)
            require((original,folded) == tuple(row["differences"] for row in witness["spectra"]),
                    "independent fixed named spectra agree exactly")
        custody[entry["id"]] = prior.durable_candidate(attempt,"certificate-"+entry["id"],
                                                       {"frozen":entry,"certificate":cert},meter)
    return custody, Counter(cert["source"]["kind"] for cert in menu.values()), unresolved


def main():
    cpu_start, wall_start = process_time(), perf_counter()
    require(Path.cwd().resolve()==ROOT and sys.flags.isolated and sys.flags.no_site
            and sys.dont_write_bytecode and len(sys.argv) in (2,4), "exact fixed isolated invocation")
    prior_freeze = PRIOR.read_bytes()
    require(sha256(prior_freeze).hexdigest() ==
            "31db9bee1024748f71af7b341af6e803518a14e96486682fc0a7a7395040b22b",
            "D266 closure seed identity")
    allow = {p for p in json.loads(prior_freeze)["sources"] if p.endswith(".py")}
    allow |= {p.relative_to(ROOT).as_posix() for p in HERE.glob("*.py")}
    for rel in allow:
        path = ROOT/rel
        require(not path.with_suffix(".pyc").exists() and
                not list((path.parent/"__pycache__").glob(path.stem+".*.pyc")), "repo cache: "+rel)
    sys.path.insert(0,str(ROOT))
    from research.d204_readiness_v4 import native
    from research.d254_archived_donor.crosswalk import Meter
    from research.d264_small_right import fixed as retained
    from research.d265_adjacent_five import fixed as prior
    from research.d267_even_packets import audit, construct, reconstruct, suppliers, targets

    observed = observed_sources()
    require(observed <= allow, "unreviewed imported source: "+str(sorted(observed-allow)))
    paths = {p:ROOT/p for p in observed}
    paths["wrapper"] = HERE/"launch.ps1"
    paths["registration"] = OUT/"REGISTRATION.md"
    paths["archive-index"] = ROOT/suppliers.ARCHIVE/"RAW_SHA256_INVENTORY.json"
    for k,j in suppliers.RECORDS:
        for kind in ("primary","audit"):
            rel = f"raw/records/key-{k:03}-placement-{j:03}-{kind}.json"
            paths[rel] = ROOT/suppliers.ARCHIVE/rel
    runtime = retained.runtime()
    if sys.argv[1]=="freeze":
        raw = (OUT/"ORIGINALS.json").read_bytes()
        require(json.loads(raw)==json.loads(json.dumps(targets.frozen())), "previous unmodified independently frozen names")
        frozen = retained.write(FROZEN,{"schema":"lcl.d267.fixed.v1",
                               "originals":sha256(raw).hexdigest(),"sources":retained.binding(paths),
                               "observed":sorted(observed),"runtime":runtime,"limits":LIMITS})
        print(sha256(frozen).hexdigest())
        return
    require(sys.argv[1]=="verify" and len(sys.argv)==4 and re.fullmatch("[0-9a-f]{64}",sys.argv[2])
            and re.fullmatch("fixed-[a-z0-9-]+",sys.argv[3]), "fresh precise fixed invocation")
    attempt = OUT/sys.argv[3]
    attempt.mkdir()
    meter = Meter(LIMITS)
    try:
        with ExitStack() as stack:
            for source in (*paths.values(),FROZEN,OUT/"ORIGINALS.json"):
                native.locked_file(stack,source)
            freeze, _, _ = meter.read(FROZEN,sys.argv[2])
            require(freeze["schema"]=="lcl.d267.fixed.v1" and freeze["limits"]==LIMITS
                    and freeze["sources"]==retained.binding(paths) and freeze["runtime"]==runtime
                    and freeze["observed"]==sorted(observed),"exact source/runtime/registry binding")
            roster, _, _ = meter.read(OUT/"ORIGINALS.json",freeze["originals"])
            require(roster==json.loads(json.dumps(targets.frozen())), "exact independent named roster")
            with native.Owned(native.CreateJob(None,None)) as job:
                retained.native_job(native,job.handle)
                meter.write(attempt/"admission.json",{"freeze":sys.argv[2],"runtime":runtime,
                            "originals":freeze["originals"],"discovery":False,"commit_limit":512*1024**2})
                custody, counts, unresolved = run(construct,suppliers,reconstruct,audit,prior,roster,attempt,meter)
                require(observed_sources()==observed and freeze["sources"]==retained.binding(paths)
                        and retained.runtime()==runtime,"unchanged source and runtime binding")
                stats = native.accounting(job.handle)
                peak = native.job_info(job.handle,native.EXTENDED_LIMIT,native.ExtendedLimit)
                require(stats["active"]==stats["lifetime"]==1 and
                        0<peak.peak_job<=512*1024**2 and 0<peak.peak_process<=512*1024**2,
                        "observed fixed one-member Job")
                report = meter.measurements() | {"status":"PASS","native":stats,"unresolved":unresolved,
                         "proved":dict(counts),"custody":custody,"search_nodes":0,
                         "peak_process":peak.peak_process,"peak_job":peak.peak_job,
                         "whole_cpu_s":process_time()-cpu_start,"whole_wall_s":perf_counter()-wall_start}
                meter.write(attempt/"receipt.json",report)
                print(json.dumps(report))
    except Exception as error:
        retained.write(attempt/"failure.json",meter.measurements() | {"cause":str(error),
                       "error":type(error).__name__,"whole_cpu_s":process_time()-cpu_start,
                       "whole_wall_s":perf_counter()-wall_start,"discovery":False})
        raise


if __name__ == "__main__":
    main()
