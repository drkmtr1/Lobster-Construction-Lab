"""Predeclare and verify two unequal elevated-pair original controls."""

import json
import sys

from . import core, verification
from .crosswalk import EVIDENCE, graph_target
from research.d253_size_six_cap import known
from research.d254_archived_donor.crosswalk import Meter, require


def main():
    meter=Meter({"events":250_000,"cpu_seconds":15,"wall_seconds":30,"input_mib":2,"output_mib":2,"named_evaluations":4})
    registrar=EVIDENCE/"UNEQUAL_ORIGINALS.json"
    if sys.argv[1:]==["freeze"]:
        records=[]
        for i,(p,u,right,t) in enumerate(((3,1,[9,7,5,11,13],5),(7,3,[7,7,7,9,7],9))):
            records.append(graph_target(f"unequal-right-{i}",None,[[[p],[u]*16,right,[t]]],restore=0))
        meter.write(registrar,records)
        return
    require(not sys.argv[1:], "unexpected fixed argument")
    records,sha,_=meter.read(registrar)
    witnesses=[]
    for entry in records:
        profile=entry["profiles"][0]
        rows,names,sizes=core.two_unequal(profile,meter.charge)
        packet=known.rows(known.UNIT)
        for _ in range((profile[1][0]-1)//2):
            packet=known.shell(packet,meter.charge)
        witnesses.append(verification.original_control(entry,rows,names,packet,31,sizes,meter))
    meter.write(EVIDENCE/"UNEQUAL_CHECKS.json",{"originals_sha256":sha,"controls":witnesses,
                "missing_designation_rejected":True,"boundary":meter.measurements()})
    print(json.dumps(meter.measurements()))


if __name__=="__main__":
    main()
