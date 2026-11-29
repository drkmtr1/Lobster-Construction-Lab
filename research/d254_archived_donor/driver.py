"""One scoped D254 donor excursion attempt or isolated known-behavior qualification."""
import argparse
from heapq import nsmallest
from time import perf_counter, process_time, sleep
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from research.d253_size_six_cap import known, model
from . import excursions, verification
from .crosswalk import ARCHIVE, EVIDENCE, Meter, recover, require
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
    if (digest(path)!=expected or receipt.get("schema")!="lcl.d254.admission.v1"
            or receipt.get("authority_sha256")!=digest(ROOT/binding["authority"])
            or receipt.get("d253_acceptance")!=binding["d253_acceptance"]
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
    def __init__(self, mode):
        fixture=mode!="scientific"
        super().__init__({"events":2_000_000 if fixture else 35_000_000,
                          "cpu_seconds":23 if fixture else 105,"wall_seconds":55 if fixture else 275,
                          "input_mib":16 if fixture else 64,"output_mib":3 if fixture else 24,
                          "named_evaluations":24 if fixture else 256})
        self.primary=0

    def charge(self, amount=1):
        if (self.events+amount>self.limits["events"] or process_time()-self.start_cpu>=self.limits["cpu_seconds"] or
                perf_counter()-self.start_wall>=self.limits["wall_seconds"]):
            raise Limit("global worker reserve")
        super().charge(amount)


class TypeLimit(Exception):
    pass


class Investigation:
    def __init__(self, meter):
        self.meter=meter
        self.events=0

    def charge(self, amount=1):
        if self.events+amount>500_000:
            raise TypeLimit
        if self.meter.primary+amount>15_000_000:
            raise Limit("global primary reserve")
        self.meter.charge(amount)
        self.events+=amount
        self.meter.primary+=amount


def materials(meter, config):
    frozen, digest, _=meter.read(EVIDENCE/"ORIGINALS.json",config["originals_sha256"])
    return frozen, digest


def fixture(evidence, meter, config):
    frozen, _=materials(meter,config)
    for record in verification.regressions(frozen,meter):
        evidence.write(record["id"]+".json",record)
    donor=known.rows(known.LEFT)
    n,quota,marks=recover(donor,meter.charge)
    target=quota|{"L1":5,"H1":5}
    vector=tuple(target[h] for h in model.INTERIOR)
    result=excursions.application(donor,vector,marks,2,marks[2][0],meter.charge,1200)
    if result is None:
        raise ValueError("fixed Σ2→Σ4 fixture did not return")
    _,q,got=recover(result[0],meter.charge)
    require(q==target and 4 in got,"exact wider marked fixture")
    require(excursions.find_block(tuple(quota[h] for h in model.INTERIOR),vector,marks,2,meter.charge,0) is None,
            "zero node budget adverse regression")
    unpaid=tuple(2 if h=="L2" else 0 for h in model.INTERIOR)
    require(not excursions.can_finish(unpaid,1<<5,1<<5), "unmarked quota-three remainder rejected")
    try:
        excursions.application(donor,vector,marks,2,n,meter.charge,15)
    except ValueError as error:
        require(str(error)=="exact donor starting cut", "false cut adverse identity")
    else:
        raise ValueError("false cut accepted")
    try:
        evidence.write("return-P1.json",{})
    except FileExistsError:
        pass
    else:
        raise ValueError("immutable fixture overwritten")
    evidence.write("fixture.json",{"width":n,"baseline_marks":marks,"lifted_marks":got,"rows":result[0],
                                  "known_wider_return":True,"zero_budget_rejected":True,"unmarked_three_rejected":True,"false_cut_rejected":True,
                                  "exact_restoration_identity_regressions":True,"discovery":False})
    return {"status":"QUALIFIED_FIXTURES_PASSED"}


def scientific(evidence, meter, config):
    frozen,digest=materials(meter,config)
    source,_,_=meter.read(EVIDENCE/"DIRECT_CROSSWALK.json",config["crosswalk_sha256"])
    require(source["originals_sha256"]==digest and source["unresolved"]==config["targets"], "fresh residual binding")
    by_id={entry["id"]:entry for entry in frozen["types"]}
    donors={d["file"]:d for d in source["donors"]}
    covered=[]
    dispositions={}
    current=None
    global_stop=None
    try:
        for current in (220, *(i for i in config["targets"] if i!=220)):
            investigation=Investigation(meter)
            result=None
            tried=0
            groups=0
            target=by_id[current]
            try:
                scheduled=nsmallest(960,excursions.options(source["donors"],target,investigation.charge))
                # Within one physical key, equal vector and starting offset give the same local continuation.
                seen=set()
                for _,_,_,file,mask,vector,starting,cut in scheduled:
                    identity=file,vector,starting
                    if identity in seen:
                        continue
                    seen.add(identity)
                    groups+=1
                    if file not in donors:
                        raise ValueError("unbound excursion donor")
                    data,_,_=meter.read(ARCHIVE/file,donors[file]["sha256"])
                    marks={int(s):cuts for s,cuts in donors[file]["marks"].items()}
                    tried+=1
                    result=excursions.application(data["rows"],vector,marks,starting,cut,investigation.charge,110)
                    if result is None:
                        continue
                    packet,block=result
                    finding={"key":current,"donor":file,"donor_sha256":donors[file]["sha256"],"mask":mask,
                             "vector":vector,"starting":starting,"cut":cut,"rows":packet,"closed_block":block}
                    evidence.write(f"candidate-{current}.json",finding)
                    evidence.write(f"type-{current}.json",verification.produce(target,mask,packet,meter))
                    covered.append(current)
                    code="CERTIFIED_POSITIVE"
                    break
                else:
                    code="UNRESOLVED_BOUNDED_SCHEDULE"
            except TypeLimit:
                code="UNRESOLVED_TYPE_CHARGE_CAP"
            item={"status":code,"primary_charges":investigation.events,"tried":tried,"distinct_scheduled_seen":groups}
            dispositions[current]=item
            evidence.write(f"disposition-{current}.json",item)
    except Limit as error:
        global_stop={"key":current,"reason":str(error)}
        evidence.write("effort-limit.json",global_stop)
    unresolved=sorted(set(config["targets"])-set(covered))
    return {"status":"COMPLETE" if not unresolved else "INCOMPLETE",
            "covered":sorted(covered),"unresolved":unresolved,"physical_exclusions":[],
            "investigations":dispositions,"partial_stop":global_stop}


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--admission",type=Path,required=True)
    cli.add_argument("--admission-sha256",required=True)
    args=cli.parse_args()
    mode,directory,config=admission(args.admission,args.admission_sha256)
    meter=Worker(mode)
    evidence=Evidence(directory,(24 if mode=="scientific" else 3)*1024**2)
    evidence.write("start.json",{"admission_sha256":args.admission_sha256,"mode":mode})
    if mode=="interruption":
        with (directory/"interrupted.json.tmp").open("xb") as stream:
            stream.write(b'{"pending":"controlled interruption"\n')
            stream.flush()
            os.fsync(stream.fileno())
            sleep(30)
        raise ValueError("controlled interruption did not stop")
    outcome=scientific(evidence,meter,config) if mode=="scientific" else fixture(evidence,meter,config)
    meter.output=evidence.total
    evidence.write("terminal.json",outcome|meter.measurements()|{"primary_charges":meter.primary})


if __name__=="__main__":
    main()
