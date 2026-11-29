"""One inherited-mark pass over the new, already audited excursion returns."""

from collections import Counter
import json
from pathlib import Path

from research.d253_size_six_cap import known, model
from .crosswalk import ARCHIVE, EVIDENCE, Meter, assign, constraints, recover, require
from .verification import produce


SCIENCE=Path("evidence/runs/d254-donor-excursions-001")


def main():
    meter=Meter({"events":1_500_000,"cpu_seconds":20,"wall_seconds":40,
                 "input_mib":16,"output_mib":4,"named_evaluations":28})
    report,report_hash,_=meter.read(EVIDENCE/"SCIENCE_AUDIT.json")
    inventory,_,_=meter.read(SCIENCE/"INVENTORY.json",report["inventory_sha256"])
    frozen,frozen_hash,_=meter.read(EVIDENCE/"ORIGINALS.json")
    direct,_,_=meter.read(EVIDENCE/"DIRECT_CROSSWALK.json")
    require(direct["originals_sha256"]==frozen_hash,"fixed residual crosswalk identity")
    donors={d["file"]:d for d in direct["donors"]}
    targets={x["id"]:x for x in frozen["types"] if x["id"] in report["unresolved"]}
    combinations=len(report["verified_excursions_columns_width_differences"])*32*len(targets)
    require(combinations<=30*32*30,"new roots only")
    meter.charge(combinations)
    links={}
    available={k:tuple(map(Counter,x["cap"])) for k,x in targets.items()}
    for key in sorted(report["verified_excursions_columns_width_differences"],key=int):
        label=f"candidate-{key}.json"
        found,digest,_=meter.read(SCIENCE/label,inventory[label]["sha256"])
        src=donors[found["donor"]]
        root,_,_=meter.read(ARCHIVE/src["file"],src["sha256"])
        block=found["closed_block"]
        c=found["cut"]
        extent=len(block)//2
        expanded=[(h,a,x+extent*(x>=c),b,y+extent*(x>=c)) for h,a,x,b,y in root["rows"]]
        expanded.extend((h,a,x+c,b,y+c) for h,a,x,b,y in block)
        _,retained,marks=recover(expanded,meter.charge)
        require(all(q in (1,3,5) for h,q in retained.items()),"odd normalized new donor")
        for mask in range(32):
            l,r=model.cap_roles(mask)
            l_supply=constraints(l,retained,marks)
            r_supply=constraints(r,retained,marks)
            for target,(a,b) in available.items():
                if target in links or sum(a.values())!=len(l):
                    continue
                x=assign(l,l_supply,a,retained)
                y=assign(r,r_supply,b,retained) if x is not None else None
                if y is None:
                    continue
                vector=tuple((x|y)[h] for h in model.INTERIOR)
                packet=known.grow_to(expanded,model.demands(vector),meter.charge)
                cert=produce(targets[target],mask,packet,meter)
                links[target]={"excursion":label,"excursion_sha256":digest,"before_final_vector":vector,"certificate":cert}
    measured=meter.measurements()
    evidence={"combinations":combinations,"science_audit_sha256":report_hash,"new":links,
              "unresolved":sorted(targets.keys()-links.keys()),"measurements_before_publication":measured}
    meter.write(EVIDENCE/"INCREMENTAL_CROSSWALK.json",evidence)
    print(json.dumps({"new":sorted(links),"unresolved":evidence["unresolved"],"meter":measured}))


if __name__=="__main__":
    main()
