"""Freeze actual relative targets and match exact archived numerical resources."""

from collections import Counter
from itertools import combinations_with_replacement
import json
from pathlib import Path
import sys

from research.d242_binary_interior_kernel.originals import identity, original
from research.d253_size_six_cap import model
from research.d254_archived_donor.crosswalk import Meter, assign, constraints, recover, require


EVIDENCE = Path("evidence/validation/D255_SIDE_SELECTIVE")
D253 = Path("evidence/runs/d253-size-six-cap-001")
D254 = Path("evidence/runs/d254-donor-excursions-001")
D254_FIXED = Path("evidence/validation/D254_ARCHIVED_DONOR/FIXED_CERTIFICATES.json")
D254_CUSTODY = D254_FIXED.with_name("CLOSEOUT_ARTIFACTS.json")
D253_TARGETS = Path("evidence/validation/D253_SIZE_SIX_CAP/ORIGINALS.json")


def graph_target(key, cap, profiles, **extra):
    graphs = [[identity(original(p)),identity(original(p[::-1]))] for p in profiles]
    return {"id":key,"cap":cap,"profiles":profiles,"graph_digests":graphs,**extra}


def freeze(cfg, meter):
    previous,_,_=meter.read(D253_TARGETS,cfg["d253_originals"])
    targets=[]
    for family in cfg["families"]:
        base=previous["types"][family]["cap"]
        elevated=next(s for s,side in enumerate(base) if side and set(side)=={5})
        for upper in combinations_with_replacement((1,3,5),len(base[elevated])):
            if upper[0]!=1:
                continue
            cap=[[1]*len(side) for side in base]
            cap[elevated]=list(upper)
            sizes=(len(cap[0]),len(cap[1]))
            profiles=[[[1],cap[0]+[1],cap[1]+[1]*9,[1]]]
            lifted=[[q+2+(4+2*(q==5) if s==elevated else 0) for q in part] for s,part in enumerate(cap)]
            profiles.append([[7],lifted[0]+[1],lifted[1]+[1]*9,[5]])
            targets.append(graph_target(len(targets),cap,profiles,family=family,elevated=elevated,restore=0))
            meter.charge(sum(sizes))
    controls=[]
    for j in range(3,20,2):
        left,right=21-j,j
        for mode,u,v in (("low-left",1,5),("high-left",5,1)):
            # Freeze a named graph before any numerical dispatch or labeling.
            controls.append(graph_target(f"{mode}-{j}",None,[[[3],[u]*left,[v]*right,[5]]],restore=0))
    for u,v in ((3,7),(5,9)):
        controls.append(graph_target(f"corner-{u}-{v}",None,[[[7],[u]*16,[v]*5,[9]]],restore=0))
    return {"schema":"lcl.d255.originals.v1","keys":targets,"homogeneous_controls":controls,
            "restoration_controls":previous["controls"]}


def donor_rows(source, meter):
    record,_,_=meter.read(Path(source["path"]),source["sha256"])
    return record["rows"] if source.get("index") is None else record["operands"][source["index"]]["rows"]


def source_bound_donors(cfg,meter):
    custody,_,_=meter.read(D254_CUSTODY,cfg["d254_fixed_artifact_register"])
    inventory,_,_=meter.read(D253/"INVENTORY.json",cfg["d253_inventory"])
    science,_,_=meter.read(D254/"INVENTORY.json",cfg["d254_inventory"])
    result=[]
    def add(path,sha,index=None):
        source={"path":path.as_posix(),"sha256":sha,"index":index}
        rows=donor_rows(source,meter)
        n,q,marks=recover(rows,meter.charge)
        vector=[q[h] for h in model.INTERIOR]
        require(all(v in (1,3,5) for v in vector) and 1 in vector and n<=26 and
                all(q[h]==1 for h in ("L3","L9","L10")) and model.required(q)<=marks.keys(),"exact accepted normalized donor")
        result.append(source|{"width":n,"vector":vector,"marks":marks})
    for name, claim in sorted(inventory.items()):
        if name.startswith("candidate-") and name.endswith(".json"):
            add(D253/name,claim["sha256"])
    require(len(result)==389,"D253 archive donor census")
    sha=custody["artifacts"][D254_FIXED.as_posix()]["sha256"]
    fixed,_,_=meter.read(D254_FIXED,sha)
    for i,_ in enumerate(fixed["operands"]):
        add(D254_FIXED,sha,i)
    require(len(result)==395,"D254 direct donor census")
    for name,claim in sorted(science.items()):
        if name.startswith("candidate-") and name.endswith(".json"):
            add(D254/name,claim["sha256"])
    require(len(result)==412,"exact combined donor census")
    return result


def plan(cfg,frozen,meter):
    donors=source_bound_donors(cfg,meter)
    families={}
    for record in frozen["keys"]:
        families.setdefault(record["family"],[]).append((record["id"],tuple(map(Counter,record["cap"]))))
    support_plan=[]
    assignments=0
    for family, records in families.items():
        sample=next(r for r in frozen["keys"] if r["family"]==family)
        left=len(sample["cap"][0])
        masks=[mask for mask in range(32) if len(model.cap_roles(mask)[0])==left]
        assignments+=len(records)*len(masks)
        for mask in masks:
            roles=model.cap_roles(mask)
            support=list(roles[sample["elevated"]])
            support_plan.append((family,mask,roles,support,records))
    tests=assignments*len(donors)
    meter.charge(tests)
    require((len(frozen["keys"]),assignments,len(support_plan),tests)==(158,1160,55,477920),"exact relative census")
    links={}
    support_records=[]
    for family,mask,roles,support,records in support_plan:
        support_id=f"{family}-{mask}"
        support_records.append({"id":support_id,"family":family,"mask":mask,"hosts":support})
        for i,d in enumerate(donors):
            q=model.demands(d["vector"])
            marks=d["marks"]
            l=constraints(roles[0],q,marks)
            r=constraints(roles[1],q,marks)
            for key,(a,b) in records:
                k=f"{key}:{support_id}"
                one=assign(roles[0],l,a,q)
                two=assign(roles[1],r,b,q) if one is not None else None
                if two is not None and k not in links:
                    links[k]={"key":key,"support":support_id,"donor":i,"target":[(one|two)[h] for h in model.INTERIOR]}
            meter.charge()
    return {"combinations":tests,"relative_assignments":assignments,"supports":support_records,"donors":donors,"links":links}


def main():
    cfg=json.loads((EVIDENCE/"REGISTRATION.json").read_bytes())
    meter=Meter(cfg["direct_pass"])
    if sys.argv[1:]==["freeze"]:
        frozen=freeze(cfg,meter)
        meter.write(EVIDENCE/"ORIGINALS.json",frozen)
        report={"targets":len(frozen["keys"]),"measurements":meter.measurements()}
        meter.write(EVIDENCE/"FREEZE_MEASUREMENTS.json",report)
    else:
        require(not sys.argv[1:],"unexpected crosswalk argument")
        frozen,source_hash,_=meter.read(EVIDENCE/"ORIGINALS.json")
        result=plan(cfg,frozen,meter)|{"originals_sha256":source_hash}
        meter.write(EVIDENCE/"CROSSWALK.json",result)
        report={"links":len(result["links"]),"keys_with_matching_donor":len({v["key"] for v in result["links"].values()}),
                "measurements":meter.measurements()}
        meter.write(EVIDENCE/"CROSSWALK_MEASUREMENTS.json",report)
    print(json.dumps(report))


if __name__=="__main__":
    main()
