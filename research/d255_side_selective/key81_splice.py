"""Verify the single literal crossing of Sigma1 and Sigma-1 for key 81."""

import json

from research.d253_size_six_cap import known, model, named
from research.d254_archived_donor.crosswalk import Meter, recover, require
from research.d254_archived_donor.verification import bind_named
from .crosswalk import EVIDENCE, donor_rows
from .verification import check


# (host, input tag, relative input, output tag, relative output).
BLOCK=(('H4',0,0,1,-1),('L4',1,0,1,1),('H4',0,1,1,0),('L4',1,1,1,2),
       ('L4',0,2,0,1),('H4',1,2,0,3),('L4',0,3,0,2),('H4',1,3,0,4))
HIGH=('L1','H1','L4','H4')


def main():
    m=Meter({"events":250_000,"cpu_seconds":15,"wall_seconds":30,"input_mib":5,"output_mib":2,"named_evaluations":4})
    registry,sha,_=m.read(EVIDENCE/"ORIGINALS.json")
    relation,_,_=m.read(EVIDENCE/"CROSSWALK.json")
    require(relation["originals_sha256"]==sha,"literal fixed relative identities")
    target=registry["keys"][81]
    require(target["cap"]==[[1]*7,[1,5,5,5]],"exact relative key 81")
    link=relation["links"]["81:1150-26"]
    require(link["donor"]==311 and model.cap_roles(26)[1]==list(HIGH),"literal datum and exact elevated support")
    origin=relation["donors"][311]
    n,q,marks=recover(donor_rows(origin,m),m.charge)
    packet=known.grow_to(donor_rows(origin,m),model.demands(link["target"]),m.charge)
    nn,baseline,cuts=recover(packet,m.charge)
    require(n==nn and q==baseline and marks==cuts and 5 in cuts[1],"exact bound original donor already at target")
    c=5
    adjusted=tuple((h,a,i+c,b,w+c) for h,a,i,b,w in BLOCK)
    inserted=known.splice(packet,c,adjusted,4)
    _,after,marked=recover(inserted,m.charge)
    require(after==q|{"H4":q["H4"]+4,"L4":q["L4"]+4} and 7 in marked[-1] and
            {5,9}<=set(marked[1]) and all(model.offset(h) in marked for h in HIGH),"exact new excursion, return and four independent marks")
    lifted_demand={h:v+(4+2*(v==5) if h in HIGH else 0) for h,v in q.items()}
    with_loops=known.grow_to(inserted,lifted_demand,m.charge)
    final=known.shell(with_loops,m.charge)
    named_data=[]
    counts=0
    for stage,rows in enumerate((packet,final)):
        _,demands,_=recover(rows,m.charge)
        record=named.variant(target,demands,26,rows,stage,lambda g,l,k:check(g,l,k,m),m.charge)
        counts+=bind_named(target,26,stage,record,rows,m)
        named_data.append({"packet":rows,"named":record})
    m.write(EVIDENCE/"KEY81_LITERAL_CERTIFICATE.json",{"donor":origin,"link":link,"cut":c,"block":BLOCK,"return_rows":inserted,
         "return_marks":marked,"frozen_originals_sha256":sha,"named_variants":named_data,"actual_differences":counts,
         "measurements_before_publication":m.measurements()})
    print(json.dumps({"donor":origin["path"],"initial_marks":marks,"return_marks":marked,"named":m.named,"differences":counts}))


if __name__=="__main__":
    main()
