"""Freeze and certify the former seven-right selection bottleneck at gap 22."""

import json
import sys

from research.d253_size_six_cap import known
from research.d254_archived_donor.crosswalk import Meter, recover, require
from . import core, verification
from .crosswalk import EVIDENCE, graph_target


def main():
    m=Meter({"events":400_000,"cpu_seconds":20,"wall_seconds":40,"input_mib":3,"output_mib":2,"named_evaluations":2})
    exact=EVIDENCE/"ADAPTIVE_ORIGINAL.json"
    profile=[[1],[1]*14,[29,35,23,41,5,11,17],[1]]
    if sys.argv[1:]==["freeze"]:
        m.write(exact,graph_target("seven-right-gap-22",None,[profile],restore=0))
        return
    require(not sys.argv[1:],"unexpected actual control argument")
    target,sha,_=m.read(exact)
    require(target["profiles"]==[profile],"frozen actual physical positions and values")
    certificate,source_sha,_=m.read(EVIDENCE/"KEY81_LITERAL_CERTIFICATE.json")
    packet=certificate["return_rows"]
    _,need,_=recover(packet,m.charge)
    packet=known.grow_to(packet,need|{"L1":29,"H1":35,"L4":23,"H4":41},m.charge)
    rows=core.nine_corner(1,17,11,5,1)
    roles={'L2':'b:1:7','H5':'b:2:6','L6':'b:2:5','L7':'b:2:4','L5':'b:3:0'}
    for i,slot in enumerate(slot for pair in core.PAIRS for slot in pair):
        roles[slot]=f'b:1:{8+i}'
    witness=verification.original_control(target,rows,roles,packet,26,(7,4),m)
    differences=sum(len(x["differences"]) for item in witness["outcomes"] for x in item["spectra"])
    m.write(EVIDENCE/"ADAPTIVE_CERTIFICATE.json",{"original_sha256":sha,"key81_certificate_sha256":source_sha,
        "witness":witness,"actual_differences":differences,"measurements_before_publication":m.measurements()})
    print(json.dumps({"named_evaluations":m.named,"actual_differences":differences}))


if __name__=="__main__":
    main()
