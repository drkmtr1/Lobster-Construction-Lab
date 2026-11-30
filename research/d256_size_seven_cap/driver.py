"""One scoped D256 marked cap attempt or isolated known-behavior qualification."""
import argparse
from time import perf_counter, process_time, sleep
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from . import audit, fixed, known, model, named, search
from research.d254_archived_donor.crosswalk import Meter, require
from .fixed import EVIDENCE
from .evidence import Evidence, Limit, unique_json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def admission(path,expected):
    config=unique_json(HERE/"registration.json")
    binding=unique_json(HERE/"binding.json")
    path=path.resolve(strict=True)
    receipt=unique_json(path)
    if os.name!="nt" or not sys.dont_write_bytecode or Path.cwd().resolve()!=ROOT:
        raise ValueError("intended runtime required")
    if (digest(path)!=expected or receipt.get("schema")!="lcl.d256.admission.v1"
            or receipt.get("authority_sha256")!=digest(ROOT/binding["authority"])
            or receipt.get("d255_acceptance")!=binding["d255_acceptance"]
            or receipt.get("registration_sha256")!=digest(HERE/"registration.json")):
        raise ValueError("receipt binding")
    manifest=HERE/"source_manifest.json"
    files=unique_json(manifest)["files"]
    if (receipt["manifest_sha256"]!=digest(manifest)
            or receipt["runtime_sha256"]!=digest(ROOT/binding["runtime"])
            or any(digest(ROOT/f)!=h for f,h in files.items())):
        raise ValueError("frozen source and runtime bytes")
    mode=receipt.get("mode")
    if mode not in ("qualification","interruption","scientific"):
        raise ValueError("unregistered release")
    paths=config[mode]
    live=ROOT/(paths["output"]+"-live.json")
    proof=unique_json(live)["probe"]
    if (path!=ROOT/paths["receipt"] or receipt["attempt"]!=paths["attempt"]
            or receipt["current_closure_sha256"]!=digest(live)
            or set(proof["source_paths"])!={f for f in files if f.endswith(".py")}
            or proof["closure_cache_objects"]!=0):
        raise ValueError("unbound task-current source closure")
    if mode=="scientific":
        qualified=ROOT/binding["qualification_record"]
        if (receipt["qualification_sha256"]!=digest(qualified)
                or unique_json(qualified)["manifest_sha256"]!=digest(manifest)
                or unique_json(qualified)["status"]!="QUALIFIED"):
            raise ValueError("qualification not bound")
    return mode,ROOT/paths["output"],config


class Worker(Meter):
    def __init__(self, fixture):
        super().__init__({"events":3_000_000 if fixture else 40_000_000,
                          "cpu_seconds":23 if fixture else 130,
                          "wall_seconds":55 if fixture else 310,
                          "input_mib":16, "output_mib":24,
                          "named_evaluations":64 if fixture else 768})
        self.primary=0

    def charge(self,amount=1):
        if (self.events+amount>self.limits["events"]
                or process_time()-self.start_cpu>=self.limits["cpu_seconds"]
                or perf_counter()-self.start_wall>=self.limits["wall_seconds"]):
            raise Limit("worker reserve")
        super().charge(amount)


class PlacementLimit(Exception):
    pass


def banned(action,message):
    try:
        action()
    except ValueError as exc:
        require(str(exc)==message,"exact adverse disposition")
    else:
        raise ValueError("adverse fixture accepted")


def inputs(meter,config):
    original,_,_=meter.read(EVIDENCE/"ORIGINALS.json",config["originals_sha256"])
    registration,_,_=meter.read(EVIDENCE/"REGISTRATION.json",config["registration_sha256"])
    meter.read(EVIDENCE/"FIXED_MEASUREMENTS.json",config["fixed_measurements_sha256"])
    require(len(original["targets"])==26 and len(original["controls"])==6,"exact frozen scope")
    return original,registration


def fixture(evidence,meter,config):
    originals,_=inputs(meter,config)
    for entry in originals["controls"]:
        if entry["id"] in {"return-P1","return-P3","T5","T7-9"}:
            w=fixed.fixed_control(entry,meter)
            evidence.write(entry["id"]+".json",w)
            if entry["restore"]:
                carries=w["variants"][0]["return_carries"]
                banned(lambda:named.verify_return_log([],True),"exact expected returning anchor indices")
                banned(lambda:named.verify_return_log([carries[0]]*2,True),"exact expected returning anchor indices")
                banned(lambda:named.verify_return_log(carries,False),"exact expected returning anchor indices")
    positive=known.row_counts(known.UNIT)
    rows=search.solve(positive,meter.charge,goal=())
    require(rows is not None,"production row cover reaches fixed unit profile")
    audit.verify(rows,positive,meter.charge)
    require(search.solve(positive,meter.charge,goal=(3,)) is None,"empty-band missing-slot adverse")
    banned(lambda:audit.verify(known.UNIT,positive,meter.charge,required=(0,)),"missing actual marked growth boundary")
    duplicate=[known.UNIT[0],*known.UNIT[:-1]]
    banned(lambda:audit.verify(duplicate,positive,meter.charge),"actual canonical tagged endpoint and uniqueness")
    wrong=positive.copy()
    wrong.update({"L3":2})
    banned(lambda:audit.verify(known.UNIT,wrong,meter.charge),"exact complete size-seven resources")
    swapped=list(known.UNIT)
    h,a,x,b,w=swapped[1]
    h2,a2,x2,b2,w2=swapped[2]
    swapped[1]=(h,a,x,b2,w2)
    swapped[2]=(h2,a2,x2,b,w)
    banned(lambda:audit.verify(swapped,positive,meter.charge),"actual raw cap row equation")
    listed=known.left(7,meter.charge)
    n,marks=audit.verify(known.shell(listed,meter.charge),{h:q+2*(h in model.INTERIOR)
                         for h,q in known.row_counts(listed).items()},meter.charge,required=(3,))
    require(n==23 and 13 in marks[3],"actual common-shell cut transport")
    evidence.write("fixture.json",{"production_unit_rows":rows,"discovery":False,
        "false_marks_rejected":True,"shared_cut_translated":13,"duplicate_slots_rejected":True,
        "wrong_quota_rejected":True,"designated_P1_P3_and_reversal":True})
    try:
        evidence.write("fixture.json",{"overwrite":"adverse"})
    except FileExistsError:
        pass
    else:
        raise ValueError("immutable record overwritten")
    return {"status":"QUALIFIED_FIXTURES_PASSED"}


def investigate(evidence,meter,config):
    originals,registration=inputs(meter,config)
    schedule=registration["scientific_schedule"]
    require(schedule["numeric_systems"]==["H1-unit","raised-H1"],"exact bounded numerical schedule")
    promoted={}
    attempts=[]
    for system in schedule["numeric_systems"]:
        quota=model.demands((5,)*13)
        quota.update({"H1":1} if system=="H1-unit" else {"H3":1,"H1":7})
        goal=model.required(quota)|({5} if system=="raised-H1" else set())
        for order in schedule["orders"]:
            count=0
            def charge(n=1):
                nonlocal count
                if count+n>schedule["placement_cap"]:
                    raise PlacementLimit
                if meter.primary+n>registration["limits"]["primary"]:
                    raise Limit("primary reserve")
                meter.charge(n)
                meter.primary+=n
                count+=n
            try:
                rows=search.solve(quota,charge,goal=goal,order=order)
                state="CANDIDATE" if rows is not None else "PRIMARY_COMPLETE_NO_WITNESS"
            except PlacementLimit:
                rows,state=None,"INCOMPLETE_PLACEMENT_CAP"
            attempts.append({"system":system,"order":order,"primary_charges":count,"disposition":state})
            evidence.write(f"placement-{system}-{order}.json",attempts[-1]|{"goal":sorted(goal),"quotas":quota,"rows":rows})
            if rows is None:
                # A completed exact traversal cannot gain information from another row order.
                if state=="PRIMARY_COMPLETE_NO_WITNESS":
                    break
                continue
            audit.verify(rows,quota,meter.charge,required=goal)
            lift=fixed.standard_lift(rows,meter)
            targets=(originals["targets"] if system=="H1-unit" else
                     [x for x in originals["controls"] if x["id"]==system])
            for target in targets:
                if system=="H1-unit" and target["hard"]!="unit":
                    continue
                mask=fixed.assigned_mask(target,rows)
                if mask is None:
                    continue
                witness=fixed.pair_witness(target,rows,lift,mask,meter)
                evidence.write(f"audit-{target['id']}.json",witness)
                promoted[target["id"]]=mask
            break
    require(not ({x["system"] for x in attempts if x["disposition"]=="CANDIDATE"}-{
            "raised-H1" if "raised-H1" in promoted else "", "H1-unit" if len(set(promoted)-{"raised-H1"})==12 else ""}),
            "every candidate must pass all associated named audits")
    return {"status":"TARGETED_RESULTS","placements":attempts,"audited_named_keys":promoted,
            "physical_exclusions":[]}


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--admission",type=Path,required=True)
    cli.add_argument("--admission-sha256",required=True)
    args=cli.parse_args()
    mode,directory,config=admission(args.admission,args.admission_sha256)
    meter=Worker(mode!="scientific")
    evidence=Evidence(directory,(24 if mode=="scientific" else 3)*1024**2)
    evidence.write("start.json",{"admission_sha256":args.admission_sha256,"mode":mode})
    if mode=="interruption":
        with (directory/"interrupted.json.tmp").open("xb") as stream:
            stream.write(b'{"pending":"controlled interruption"\n')
            stream.flush()
            os.fsync(stream.fileno())
            sleep(30)
        raise ValueError("controlled interruption did not stop")
    result=investigate(evidence,meter,config) if mode=="scientific" else fixture(evidence,meter,config)
    meter.output=evidence.total
    evidence.write("terminal.json",result|meter.measurements()|{"primary_charges":meter.primary})


if __name__=="__main__":
    main()
