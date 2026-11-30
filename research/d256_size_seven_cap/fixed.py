"""Bound exact predeclared fixtures and symbolic hard-type certificates."""

from pathlib import Path
import json
import sys

from research.d254_archived_donor.crosswalk import Meter
from . import audit, known, model, named


EVIDENCE=Path("evidence/validation/D256_SIZE_SEVEN_CAP")


def assigned_mask(entry,rows):
    q=known.row_counts(rows)
    shape=tuple(map(tuple,entry["cap"]))
    return next((m for m in range(64) if model.shape(q,m)==shape),None)


def standard_lift(rows,meter):
    target={h:q+2*(h in model.INTERIOR and q>=5) for h,q in known.row_counts(rows).items()}
    return known.shell(known.grow(rows,target,meter.charge),meter.charge)


def pair_witness(entry,packet,lift,mask,meter):
    return {"id":entry["id"],"mask":mask,"variants":[named.certify(entry,0,packet,mask,meter),named.certify(entry,1,lift,mask,meter)]}


def fixed_control(target,meter):
    control=target["id"]
    if control=="raised-H1":
        raise ValueError("raised seed is not a qualification fixture")
    if control=="T5":
        first=second=known.left(5,meter.charge)
    elif control=="T7-9":
        first,second=known.left(7,meter.charge),known.left(9,meter.charge)
    elif control=="unit-base":
        first=known.UNIT
        second=known.shell(known.shell(first,meter.charge),meter.charge)
    else:
        first=known.UNIT
        second=known.shell(first,meter.charge)
    return pair_witness(target,first,second,0,meter)


def main():
    cfg=json.loads((EVIDENCE/"REGISTRATION.json").read_bytes())
    meter=Meter(cfg["fixed"])
    path=EVIDENCE/"ORIGINALS.json"
    if sys.argv[1:]==["freeze"]:
        meter.write(path,named.freeze())
        print(json.dumps(meter.measurements()))
        return
    audit.require(not sys.argv[1:],"unregistered fixed command")
    inventory,sha,_=meter.read(path)
    output=[]
    for target in inventory["targets"]:
        if target["hard"]=="five":
            is_left=target["id"].endswith("left")
            first=known.left(5,meter.charge) if is_left else known.PAIR_FIVE
            second=(known.shell(known.left(7,meter.charge),meter.charge)
                    if is_left else standard_lift(first,meter))
        elif target["id"].endswith("left"):
            first=known.shell(known.shell(known.UNIT,meter.charge,selective=True),meter.charge,selective=True)
            before=known.shell(first,meter.charge,selective=True)
            second=known.shell(before,meter.charge)
        else:
            continue
        mask=assigned_mask(target,first)
        audit.require(mask is not None,"known actual side assignment")
        output.append(pair_witness(target,first,second,mask,meter)|{"scope":"whole-type" if target["hard"]=="five" else "common elevated magnitude only"})
    controls=[fixed_control(t,meter) for t in inventory["controls"] if t["id"]!="raised-H1"]
    for v in (1,3,5,7,11):
        known.left(v,meter.charge)
    meter.write(EVIDENCE/"FIXED_CERTIFICATES.json",{"originals_sha256":sha,"hard":output,"controls":controls})
    log={"full_hard":[x["id"] for x in output if x["scope"]=="whole-type"],"equal_dense":[x["id"] for x in output if x["scope"]!="whole-type"],
         "controls":[x["id"] for x in controls],"meter":meter.measurements()}
    meter.write(EVIDENCE/"FIXED_MEASUREMENTS.json",log)
    print(json.dumps(log))


if __name__=="__main__":
    main()
