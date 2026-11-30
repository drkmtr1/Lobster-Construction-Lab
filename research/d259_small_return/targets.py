"""Named D259 roster. Does not import any allocation constructor."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

from research.d242_binary_interior_kernel.originals import identity, original


EVIDENCE=Path("evidence/validation/D259_SMALL_RETURN")
CORE=("L1","L2","L3","L4","L5","L6","H2","H3","H4")
BASE={"unit":{},"A":{"L1":5,"L5":3,"H4":3},"B":{"H2":3,"H3":5,"H4":11}}


def stage(sides,quotas):
    return {"sides":sides,"quotas":quotas}


def paired(indices,mask,singletons):
    left,right=(list(s) for s in singletons)
    for bit,k in enumerate(indices):
        (left if mask>>bit&1 else right).extend((f"L{k}",f"H{k}"))
    return [left,right]


def square(kind,mask,rise=0):
    q=3 if kind=="mixed" else kind
    quotas={f"{tag}{k}":q+rise for k in range(1,5) for tag in ("L","H")}
    if kind=="mixed":
        quotas["L3"]+=2
    return stage(paired(range(1,5),mask,((),())),quotas)


def target(key,case,*,u=1,t=1,p=1,cap_h3=1,mode="postponed",core_mask=0,first_mask=0,cap_mask=0,
           first=1,other=0,other_mask=0,changes=None,cycles=()):
    base=dict.fromkeys(CORE,1)|BASE[case]|(changes or {})
    slots={h:t if h=="L4" else q+u-1 for h,q in base.items()}
    core=stage(paired((2,3),core_mask,(("L1",),("H4","L5","L6"))),slots)
    first_stage=square(first,first_mask,u-1 if mode=="postponed" else 0)
    extra=square(other,other_mask) if other else None
    cap=stage(paired((1,2,4),cap_mask,(("H3",),())),
              {"H3":cap_h3}|{f"{tag}{k}":1 for k in (1,2,4) for tag in ("L","H")})
    blocks=[core,first_stage]+([extra] if extra else [])+[cap]
    profile=[[p],*[list(block["quotas"][h] for block in blocks for h in block["sides"][s])
                   for s in range(2)],[t]]
    ell,j=len(profile[1]),len(profile[2])
    assert ell>=2 and j>=3 and ell%2==0 and j%2==1 and ell+j==23+8*int(bool(other))
    assert len(original(profile)["vertices"])<=224
    return {"id":key,"case":case,"u":u,"mode":mode,"core":core,"normalized":base,
            "first":first_stage,"first_kind":first,"other":extra,"other_kind":other,
            "cap":cap,"cycles":[list(x) for x in cycles],"profile":profile,
            "identities":[identity(original(q)) for q in (profile,profile[::-1])]}


def controls():
    return [
        target("F9-unit-first-P1","unit"),
        target("exterior-many-indices","unit",t=9,p=5,first_mask=1,cap_mask=4),
        target("even-guard-exact","unit",t=7,p=5,cap_h3=7,core_mask=3,
               changes={"L1":5,"L2":3,"L3":5,"L5":7,"L6":9,"H4":11}),
        target("packed-zero-reserve","unit",t=5,p=3,first_mask=8,
               changes={"L1":5,"L6":7},cycles=((5,2),)),
        target("A-exterior-ray","A",t=5,p=7,cap_h3=5,cap_mask=1),
        target("A-postponed-baseline","A",u=3,t=7,p=3,cap_h3=5,core_mask=1,
               changes={"L2":3,"L3":3,"L6":3,"H4":11}),
        target("B-five-level-physical","B",t=5,p=3,cap_h3=7,core_mask=3),
        target("B-independent-low-rises","B",u=3,t=11,p=7,cap_h3=9,core_mask=3,first_mask=1,
               changes={"L1":3,"L2":3,"L3":3,"L5":3,"L6":3,"H4":21}),
        target("B-core-above-independent-packet","B",u=3,mode="early",t=5,p=7,cap_h3=9,core_mask=3),
        target("early-common-twice","unit",u=5,mode="early",t=1,p=5,first=3,first_mask=3),
        target("literal-first-P3","unit",t=3,p=7,cap_h3=5,first=3,first_mask=5),
        target("normalized-adjacent-heterogeneous-packet","unit",u=3,t=5,p=3,cap_h3=7,first="mixed",first_mask=5),
        target("postponed-extra-P1","unit",u=3,t=7,p=5,cap_h3=11,first_mask=4,other=1,other_mask=1),
        target("extra-P3-many-ordinary-anchors","B",t=7,p=3,cap_h3=9,core_mask=3,other=3,other_mask=2),
    ]


def main():
    cpu,wall=process_time(),perf_counter()
    entries=controls()
    assert len(entries)==14
    payload=(json.dumps({"schema":"lcl.d259.fixed-originals.v1","controls":entries},
                        separators=(",",":"),allow_nan=False)+"\n").encode()
    with (EVIDENCE/"ORIGINALS.json").open("xb") as stream:
        stream.write(payload)
    print(json.dumps({"profiles":len(entries),"sha256":sha256(payload).hexdigest(),"bytes":len(payload),
                      "cpu_seconds":process_time()-cpu,"wall_seconds":perf_counter()-wall}))


if __name__=="__main__":
    main()
