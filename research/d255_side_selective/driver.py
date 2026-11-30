"""One scoped D255 selective shell attempt or isolated known-behavior qualification."""
import argparse
from time import perf_counter, process_time, sleep
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from research.d253_size_six_cap import known, model
from . import selective, shell_search, verification
from research.d254_archived_donor.crosswalk import Meter, require
from .crosswalk import EVIDENCE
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
    if (digest(path)!=expected or receipt.get("schema")!="lcl.d255.admission.v1"
            or receipt.get("authority_sha256")!=digest(ROOT/binding["authority"])
            or receipt.get("d254_acceptance")!=binding["d254_acceptance"]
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
        super().__init__({"events":3_000_000 if fixture else 30_000_000,
                          "cpu_seconds":23 if fixture else 105,"wall_seconds":55 if fixture else 275,
                          "input_mib":16 if fixture else 64,"output_mib":3 if fixture else 24,
                          "named_evaluations":64 if fixture else 768})
        self.primary=0

    def charge(self, amount=1):
        if (self.events+amount>self.limits["events"] or process_time()-self.start_cpu>=self.limits["cpu_seconds"] or
                perf_counter()-self.start_wall>=self.limits["wall_seconds"]):
            raise Limit("global worker reserve")
        super().charge(amount)


class CaseLimit(Exception):
    pass


class Investigation:
    def __init__(self,meter):
        self.meter=meter
        self.events=0
        self.projection_events=0

    def charge(self,amount=1):
        if self.events+amount>100_000:
            raise CaseLimit
        if self.meter.primary+amount>8_000_000:
            raise Limit("global primary reserve")
        self.events+=amount
        self.meter.primary+=amount
        self.meter.charge(amount)

    def projected(self,amount=1):
        if self.projection_events+amount>18_000:
            raise shell_search.ProjectionLimit
        self.projection_events+=amount
        self.charge(amount)


def inputs(meter,config):
    frozen,digest,_=meter.read(EVIDENCE/"ORIGINALS.json",config["originals_sha256"])
    relation,_,_=meter.read(EVIDENCE/"CROSSWALK.json",config["crosswalk_sha256"])
    fixed,_,_=meter.read(EVIDENCE/"FIXED_MEASUREMENTS.json",config["fixed_measurements_sha256"])
    require(relation["originals_sha256"]==digest and len(relation["supports"])==55 and len(frozen["keys"])==158,
            "exact registered relative and support census")
    return frozen,relation,fixed


def fixture(evidence,meter,config):
    from research.d254_archived_donor.crosswalk import recover
    from research.d253_size_six_cap import known
    from . import core
    frozen,relation,_=inputs(meter,config)
    cases,_,_=meter.read(EVIDENCE/"UNEQUAL_ORIGINALS.json",config["unequal_sha256"])
    for record in verification.regressions({"controls":frozen["restoration_controls"]},meter):
        evidence.write(record["id"]+".json",record)
    support=next(x for x in relation["supports"] if x["id"]=="617-24")
    hosts=support["hosts"]
    witness,_=shell_search.shell(hosts,6,meter.charge,meter.charge)
    require(witness is not None,"fixed supplied shell found")
    def immediate_projection_stop(_):
        raise shell_search.ProjectionLimit
    joint_solved,code=shell_search.shell(hosts,6,meter.charge,immediate_projection_stop)
    require(joint_solved is not None and code=="JOINT_POSITIVE","actual joint search resumes after local projection stop")
    # D252's audited joint cap shell disproves use of projected parity as a joint obstruction.
    joint_hosts=("L1","L2","L4","L5","H1","H2","H3","H4","H5")
    doubled=selective.doubled((("L1",6,8),("L2",5,6),("L4",8,7),("H2",4,2),("H3",1,4),("H4",3,1),("H5",0,3)))
    joint=doubled+[("L5",0,2,0,0),("L5",1,7,1,5),("H1",1,2,0,5),("H1",0,7,1,0)]
    selective.validate(joint_hosts,9,joint)
    packet=known.rows(known.LEFT)
    shifted=selective.apply(packet,hosts,6,witness,meter.charge)
    _,_,marks=recover(shifted,meter.charge)
    require(6 in marks[2],"translated actual retained Sigma cut")
    require(shell_search.shell(("L4","H4"),6,meter.charge,meter.charge)[1]=="SCOPED_MAXIMUM_OBSTRUCTION","isolated pair regression")
    try:
        selective.validate(hosts,6,[witness[0],*witness[:-1]])
    except ValueError as error:
        require(str(error)=="exact fresh outer blocks","duplicate slot adverse control")
    else:
        raise ValueError("duplicate slot accepted")
    for entry in cases:
        profile=entry["profiles"][0]
        rows,names,sizes=core.two_unequal(profile,meter.charge)
        base=known.rows(known.UNIT)
        for _ in range((profile[1][0]-1)//2):
            base=known.shell(base,meter.charge)
        evidence.write(entry["id"]+".json",verification.original_control(entry,rows,names,base,31,sizes,meter))
    try:
        evidence.write("return-P1.json",{})
    except FileExistsError:
        pass
    else:
        raise ValueError("immutable fixture overwritten")
    evidence.write("fixture.json",{"known_shell":witness,"joint_operand":joint,"translated_cut":6,
                                  "fixed_joint_after_projection_stop":joint_solved,
                                  "isolated_pair_rejected":True,"duplicate_slot_rejected":True,
                                  "wrong_anchor_rejected":True,"discovery":False})
    return {"status":"QUALIFIED_FIXTURES_PASSED"}


def investigate(evidence,meter,config):
    frozen,relation,fixed=inputs(meter,config)
    shells=selective.symbolic(relation["supports"])
    supports={x["id"]:x for x in relation["supports"]}
    by_support={s:set() for s in supports}
    for link in relation["links"].values():
        by_support[link["support"]].add(link["key"])
    initial=set(fixed["relative"])
    covered=set(initial)
    dispositions={}
    stop=None
    from .shell_search import signs_mixed
    for s,item in supports.items():
        if not signs_mixed(item["hosts"]):
            dispositions[s]={"status":"SCOPED_MAXIMUM_OBSTRUCTION"}
    try:
        for multiplier in (1,2,3):
            candidates=sorted(supports,key=lambda s:(-len(by_support[s]-covered),s))
            for key in candidates:
                item=supports[key]
                if key in dispositions or not (by_support[key]-covered) or selective.eligible(shells,key):
                    continue
                width=multiplier*len(item["hosts"])
                budget=Investigation(meter)
                try:
                    rows,code=shell_search.shell(item["hosts"],width,budget.charge,budget.projected)
                except CaseLimit:
                    rows,code=None,"UNRESOLVED_INVESTIGATION_CAP"
                if rows is not None:
                    shells.setdefault(key,{})[multiplier]=rows
                    if selective.eligible(shells,key):
                        covered.update(by_support[key])
                status={"support":key,"width":width,"primary_charges":budget.events,"status":code,"rows":rows}
                dispositions[f"{key}-{multiplier}"]=status
                evidence.write(f"shell-{key}-{multiplier}.json",status)
    except Limit as error:
        stop=str(error)
        evidence.write("effort-limit.json",{"reason":stop})
    added=set()
    for link in relation["links"].values():
        key,support=link["key"],link["support"]
        if key in initial or key in added or not selective.eligible(shells,support):
            continue
        proof=verification.relative(frozen["keys"][key],link,supports[support],shells[support],relation["donors"],meter)
        evidence.write(f"key-{key:03d}.json",proof)
        added.add(key)
    require(covered==initial|added,"exact audited relative partition")
    unresolved=sorted(set(range(158))-covered)
    return {"status":"COMPLETE_RELATIVE_MENU" if not unresolved else "INCOMPLETE_RELATIVE_MENU","known":sorted(initial),
            "added":sorted(added),"unresolved":unresolved,"support_status":{key:d["status"] for key,d in dispositions.items()},
            "investigations":sum("width" in d for d in dispositions.values()),"stop":stop,"physical_exclusions":[]}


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
    result=investigate(evidence,meter,config) if mode=="scientific" else fixture(evidence,meter,config)
    meter.output=evidence.total
    evidence.write("terminal.json",result|meter.measurements()|{"primary_charges":meter.primary})


if __name__=="__main__":
    main()
