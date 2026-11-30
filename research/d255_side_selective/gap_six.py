"""Fixed +6-only supplier instantiation for relative key 81."""

import json
from pathlib import Path
import sys

from research.d253_size_six_cap import known, model, named
from research.d254_archived_donor.crosswalk import Meter, recover, require
from research.d254_archived_donor.verification import bind_named
from .crosswalk import EVIDENCE, donor_rows, graph_target
from .selective import apply
from .verification import check


SCIENCE = Path("evidence/runs/d255-selective-shells-001")


def main():
    m=Meter({"events":250_000,"cpu_seconds":15,"wall_seconds":30,"input_mib":5,"output_mib":2,"named_evaluations":4})
    base_path=EVIDENCE/"GAP_SIX_ORIGINAL.json"
    if sys.argv[1:]==["freeze"]:
        original,_,_=m.read(EVIDENCE/"ORIGINALS.json")
        exact=original["keys"][81]
        a,b=exact["cap"]
        require(exact["family"]==1150 and a==[1]*7 and b==[1,5,5,5],"exact partial identity")
        profile=[[7],[3]*7+[1],[q+8+2*(q==5) for q in b]+[1]*9,[5]]
        frozen=graph_target(81,exact["cap"],[exact["profiles"][0],profile],restore=0,family=1150,elevated=1)
        m.write(base_path,frozen)
        return
    require(not sys.argv[1:],"unexpected exact instantiation argument")
    target,source_sha,_=m.read(base_path)
    data,_,_=m.read(EVIDENCE/"CROSSWALK.json")
    audit,_,_=m.read(EVIDENCE/"SCIENCE_AUDIT.json")
    inv,_,_=m.read(SCIENCE/"INVENTORY.json",audit["inventory_sha256"])
    name="shell-1150-26-3.json"
    source,sha,_=m.read(SCIENCE/name,inv[name]["sha256"])
    require(name in audit["literal_shell_positives"] and source["width"]==12,"actual audited +6 primitive")
    mask=26
    support=next(x for x in data["supports"] if x["id"]=="1150-26")
    link=data["links"]["81:1150-26"]
    packet=known.grow_to(donor_rows(data["donors"][link["donor"]],m),model.demands(link["target"]),m.charge)
    _,q,_=recover(packet,m.charge)
    plus={h:n+2*(h in model.INTERIOR and n==5) for h,n in q.items()}
    relative=known.grow_to(packet,plus,m.charge)
    upper=known.shell(apply(relative,support["hosts"],12,source["rows"],m.charge),m.charge)
    controls=[]
    count=0
    for i,arr in enumerate((packet,upper)):
        _,d,_=recover(arr,m.charge)
        record=named.variant(target,d,mask,arr,i,lambda g,l,k:check(g,l,k,m),m.charge)
        count+=bind_named(target,mask,i,record,arr,m)
        controls.append({"packet":arr,"named":record})
    m.write(EVIDENCE/"GAP_SIX_CERTIFICATE.json",{"originals_sha256":source_sha,"science_shell_sha256":sha,
              "link":link,"variations":controls,"differences":count,"measurements_before_publication":m.measurements()})
    print(json.dumps({"named_evaluations":m.named,"differences":count}))


if __name__=="__main__":
    main()
