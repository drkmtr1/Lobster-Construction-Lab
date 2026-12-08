"""D425 contained graph worker with precharged and sealed exact prefixes."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

if __name__=="__main__" and sys.stdin.buffer.readline()!=b"contained\n":
    raise RuntimeError("Both Jobs must contain D425 before worker import")
sys.path.insert(0,str(Path(__file__).resolve().parent))
from d425_baseline import signature
from d425_engine import Cap, GEOMETRY_OPS, GEOMETRY_STATES, Meter, run_geometry
from d425_geometry import geometry_charge, geometry_maps
from d425_inputs import FIXTURE, PURPOSE, encode, require, sha, write


def run(row,out,mode,reservation,baseline):
    require(not Path(sys.pycache_prefix).exists(),"Isolation cache prefix occupied")
    geometry = {}
    offers = []
    planning = Meter(out/"pause",reservation["ops"])
    planning_stop = None
    try:
        for shell in row["shells"]:
            n=len(row["Q"]["vertices"])
            alias_charge=512*n+1
            planning.tick(alias_charge)
            offer = geometry_maps(row,shell,planning,materialize=False)
            shell_charge=geometry_charge(n)+alias_charge
            for group in offer["geometries"]:
                key=group["digest"]
                if key in geometry:
                    prior=geometry[key]
                    require(all(prior[k]==group[k] for k in ("h","a","s","singletons","moment")),
                            "Numerical alias changed physical operands")
                    prior["aliases"].extend(group["aliases"])
                    prior["local_planning_reservation"]+=shell_charge
                    if prior.get("independent") is None:
                        prior["independent"] = group.get("independent")
                else:
                    geometry[key] = group | dict(local_planning_reservation=shell_charge)
            offers.append(dict(shell=shell["id"],selectors=offer["selectors"],
                               moment_progression=offer.get("moment_progression")))
    except Cap as exc:
        planning_stop=str(exc)
    require(len(geometry)<=reservation["geometries"],"Geometry inventory above static reservation")
    layout_sha=write(out/"GEOMETRIES.json",dict(geometries=list(geometry.values()),offers=offers,
                       planning_stop=planning_stop,unentered_shells=[s["id"] for s in row["shells"][len(offers):]]))
    counts=Counter()
    ops=planning.count
    with ((out/"BANKS.jsonl").open("xb") as banks,
          (out/"RESULTS.jsonl").open("xb") as results,
          (out/"SEALS.jsonl").open("xb") as seals):
        for group in geometry.values():
            if (out/"pause").exists() or ops>=reservation["ops"] or counts["memo_states"]>=reservation["states"]:
                break
            planning_reservation=group["local_planning_reservation"]
            require(planning_reservation<GEOMETRY_OPS,"Geometry planning reservation exceeds local cap")
            remaining_ops=min(GEOMETRY_OPS-planning_reservation,reservation["ops"]-ops)
            if mode=="counter":
                remaining_ops=min(12,remaining_ops)
            if mode=="midcell":
                remaining_ops=min(reservation.get("fixture_cell_cap",GEOMETRY_OPS),remaining_ops)
            meter=Meter(out/"pause",remaining_ops,min(GEOMETRY_STATES,reservation["states"]-counts["memo_states"]))
            bank_bytes=0

            def freeze(bank):
                nonlocal bank_bytes
                payload=encode(dict(group=group["digest"],bank=bank))
                bank_bytes=len(payload)
                require(bank_bytes <= 32*1024,"Source bank exceeds reservation")
                banks.write(payload)
                banks.flush()
                return sha256(payload).hexdigest()

            historical=baseline.get(signature(row["key"],group))
            rec=run_geometry(row,group,meter,freeze,historical)
            payload=encode(rec)
            require(len(payload)+bank_bytes+768<=64*1024,"Geometry evidence exceeds reservation")
            results.write(payload)
            results.flush()
            seals.write(encode(dict(group=group["digest"],bank=rec["bank_sha"],
                                    result=sha256(payload).hexdigest(),ops=rec["ops"])))
            seals.flush()
            counts.update(rec["counts"])
            counts["entered"]+=1
            counts["capped"]+="cap" in rec
            counts["reused"]+=historical is not None
            ops+=rec["ops"]
    return dict(registered=len(geometry),planned_shells=len(offers),planning_ops=planning.count,
                planning_stop=planning_stop,unplanned_shells=len(row["shells"])-len(offers),entered=counts["entered"],
                unentered=list(geometry)[counts["entered"]:],ops=ops,counts=dict(counts),layout_sha=layout_sha,
                banks_sha=sha(out/"BANKS.jsonl"),results_sha=sha(out/"RESULTS.jsonl"),seals_sha=sha(out/"SEALS.jsonl"))


def main():
    path,digest,destination,mode=sys.argv[1:]
    raw=Path(path).read_bytes()
    require(sha256(raw).hexdigest()==digest,"Altered D425 row identity")
    scope=json.loads(raw)
    require(scope["purpose"]==(PURPOSE if mode=="science" else FIXTURE),"Fixture/science context mismatch")
    row,out=scope["row"],Path(destination)
    rec=dict(key=row["key"],row_sha=digest)
    if mode in {"memory","guard","force","io"}:
        (out/"ready").touch(exist_ok=False)
        if mode=="memory":
            try:
                bytearray(530*2**20)
            except MemoryError:
                write(out/"FINAL.json",rec | dict(status="MEMORY_DENIED"))
                return
            raise ValueError("Native private commitment was not enforced")
        if mode=="io":
            with (out/"io.bin").open("xb") as f:
                f.write(bytes(2**20))
        while not (out/"pause").exists():
            time.sleep(.020)
        write(out/"FINAL.json",rec | dict(status="PAUSED_FIXTURE"))
        return
    write(out/"FINAL.json",rec | dict(status="SEALED") |
          run(row,out,mode,scope["reservation"],scope["baseline"]))
    if mode=="corrupt":
        with (out/"RESULTS.jsonl").open("ab") as f:
            f.write(b"disposable altered D425 result\n")


if __name__=="__main__":
    main()
