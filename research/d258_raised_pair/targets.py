"""Independent frozen actual names and arithmetic crosswalk. No allocation imports."""

import json
from hashlib import sha256
from pathlib import Path
from time import perf_counter, process_time

from research.d242_binary_interior_kernel.originals import identity, original
from . import crosswalk


EVIDENCE=Path("evidence/validation/D258_RAISED_PAIR")
CONTROLS=(
    ("small-4-r5",(4,4,0),1,5,3,1,0),
    ("small-4-r7",(4,4,0),1,7,5,1,0),
    ("small-10-r5",(10,10,0),1,5,7,5,0),
    ("small-10-r7",(10,10,0),1,7,3,7,0),
    ("small-16-r5-common",(16,16,0),3,7,7,3,0),
    ("small-16-r7",(16,16,0),1,7,5,7,0),
    ("boundary-r9",(4,4,0),3,11,3,7,0),
    ("large-r11-axis",(4,4,0),1,11,5,1,0),
    ("large-r13-grow",(4,4,0),1,13,3,7,0),
    ("common-high-free",(2,0,18),1,5,3,5,0),
    ("two-high-gap-four",(18,16,0),1,5,5,3,0),
    ("two-high-gap-six",(18,16,0),3,9,1,5,0),
    ("guard-original-return-P1",(12,0,11),1,5,3,5,1),
    ("guard-left-low",(6,0,16),1,5,3,7,0),
    ("guard-right-one-return-P3",(16,15,1),3,7,3,5,3),
    ("guard-all-unit-singles",(4,3,0),1,5,3,7,0),
)


def freeze(catalog):
    keyed={tuple(row["key"]):row for row in catalog["patterns"]}
    entries=[]
    for key,pattern,u,v,p,t,restore in CONTROLS:
        entry=crosswalk.physical(keyed[pattern],u,v,p,t,restore)
        profile=entry["profile"]
        entries.append(entry|{"id":key,"identities":[identity(original(a)) for a in (profile,profile[::-1])]})
    if len(entries)!=16:
        raise ValueError("fixed profile ceiling")
    return entries


def write(path,value):
    data=(json.dumps(value,separators=(",",":"),allow_nan=False)+"\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(data)
    return sha256(data).hexdigest(),len(data)


def main():
    cpu,wall=process_time(),perf_counter()
    events=0
    def charge(n):
        nonlocal events
        events+=n
        if events>2_000_000 or process_time()-cpu>30 or perf_counter()-wall>60:
            raise ValueError("bounded arithmetic phase reserve")
    catalog=crosswalk.scan(charge)
    for row in catalog["patterns"]:
        assignment=crosswalk.physical(row,1,5,1,1)
        row["canonical_named_ports"]=[
            {"cap":{h:f"b:{side}:{i}" for i,h in enumerate(a)},
             "core":{h:f"b:{side}:{i+len(a)}" for i,h in enumerate(b)}}
            for side,(a,b) in enumerate(zip(assignment["cap_hosts"],assignment["core_hosts"],strict=True),1)
        ]
        charge(23)
    entries=freeze(catalog)
    digest,size=write(EVIDENCE/"CROSSWALK.json",catalog)
    originals,count=write(EVIDENCE/"ORIGINALS.json",{"schema":"lcl.d258.fixed-originals.v1",
                               "crosswalk_sha256":digest,"controls":entries})
    measured={"counts":catalog["counts"],"paired_signatures":catalog["signatures"],"controls":len(entries),
              "charged_arithmetic_events":events,"output_bytes":size+count,
              "crosswalk_sha256":digest,"originals_sha256":originals,
              "cpu_seconds":process_time()-cpu,"wall_seconds":perf_counter()-wall,"primary_charges":0}
    write(EVIDENCE/"FREEZE_MEASUREMENTS.json",measured)
    print(json.dumps(measured))


if __name__=="__main__":
    main()
