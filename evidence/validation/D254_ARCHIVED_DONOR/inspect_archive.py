"""Read-only source-bound arithmetic and raw byte audit for the new D254 attempt."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from research.d253_size_six_cap import known, model
from research.d254_archived_donor.crosswalk import ARCHIVE, EVIDENCE, Meter, recover, require
from research.d254_archived_donor.verification import bind_named


NEW = Path("evidence/runs/d254-donor-excursions-001")
RUNS = Path("runs")


def custody(directory,meter):
    inventory, inventory_hash, _=meter.read(directory/"INVENTORY.json")
    listed=set(inventory)
    require({p.name for p in directory.iterdir()}==listed|{"INVENTORY.json","ACCOUNTING.json"},"exact archive filenames")
    raw_run=RUNS/directory.name
    originals={p.name:p for p in raw_run.iterdir()}
    originals.update({p.name:p for p in RUNS.glob(directory.name+"-*") if p.is_file()})
    require(set(originals)==listed,"exact raw filenames")
    for name, claims in inventory.items():
        size=claims["bytes"]
        meter.input+=2*size
        require(meter.input<=meter.limits["input_mib"]*1024**2,"raw archive inspection budget")
        require(originals[name].stat().st_size==(directory/name).stat().st_size==size,"actual immutable record size")
        data=(directory/name).read_bytes()
        require(data==originals[name].read_bytes() and sha256(data).hexdigest()==claims["sha256"],"raw/archive byte identity")
        meter.charge(1+size//64)
    return inventory,inventory_hash


def verify_operand(key, donor, proposal, result, target, meter):
    clean,_,_=meter.read(ARCHIVE/donor["file"],donor["sha256"])
    _,original_demands,marks=recover(clean["rows"],meter.charge)
    require(proposal["donor_sha256"]==donor["sha256"] and proposal["key"]==result["id"]==target["id"]==key,
            "exact operand source and physical identity")
    cut,s=proposal["cut"],proposal["starting"]
    block=proposal["closed_block"]
    span=len(block)//2
    require(span>0 and cut in marks[s] and Counter((a,x) for _,a,x,_,_ in block)==
            Counter((lane,x) for lane in (0,1) for x in range(span)),"every added input first forms a full column")
    expanded=[]
    for host,a,x,b,y in clean["rows"]:
        delta=span if x>=cut else 0
        expanded.append((host,a,x+delta,b,y+delta))
    expanded.extend((host,a,x+cut,b,y+cut) for host,a,x,b,y in block)
    _,used,new_marks=recover(expanded,meter.charge)
    require(cut in new_marks[s] and cut+span in new_marks[s],"exact actual return cuts")
    want=model.demands(proposal["vector"])
    require(all(original_demands[h]<=used[h]<=want[h] for h in model.HOSTS),"quota-compatible insertion")
    expected=known.grow_to(expanded,want,meter.charge)
    require(Counter(expected)==Counter(map(tuple,proposal["rows"]))==Counter(map(tuple,result["rows"])),"exact quota-finishing loops")
    n,q,final_marks=recover(result["rows"],meter.charge)
    require(result["n"]==n and q==want and {int(s):c for s,c in result["marks"].items()}==final_marks and
            model.required(q)<=final_marks.keys(),"complete final normalized packet and marks")
    mask=proposal["mask"]
    require(mask==result["mask"] and tuple(map(tuple,target["cap"]))==model.shape(q,mask),"physical crosswalk key")
    lifted,_=known.lifted(result["rows"],q,meter.charge)
    count=0
    for step,packet in enumerate((result["rows"],lifted)):
        count+=bind_named(target,mask,step,result["variants"][step],packet,meter)
        meter.named+=2
    require(count==result["endpoint_differences"],"actual original and fold endpoint counts")
    return span,n,count


def main():
    meter=Meter({"events":2_500_000,"cpu_seconds":35,"wall_seconds":70,"input_mib":24,"output_mib":1,"named_evaluations":128})
    inventory,digest=custody(NEW,meter)
    frozen,_,_=meter.read(EVIDENCE/"ORIGINALS.json")
    sources,_,_=meter.read(EVIDENCE/"DIRECT_CROSSWALK.json")
    terminal,_,_=meter.read(NEW/"terminal.json")
    by_id={t["id"]:t for t in frozen["types"]}
    by_name={d["file"]:d for d in sources["donors"]}
    published=sorted(int(name[5:-5]) for name in inventory if name.startswith("type-"))
    require(published==terminal["covered"] and terminal["unresolved"]==sorted(set(sources["unresolved"])-set(published)) and
            not terminal["physical_exclusions"],"exact D254 terminal partition")
    verified={}
    for key in published:
        proposal,_,_=meter.read(NEW/f"candidate-{key}.json")
        record,_,_=meter.read(NEW/f"type-{key}.json")
        verified[key]=verify_operand(key,by_name[proposal["donor"]],proposal,record,by_id[key],meter)
    require(meter.named==terminal["named_evaluations"],"exact published named check count")
    record={"inventory_sha256":digest,"raw_records":len(inventory),"raw_bytes":sum(x["bytes"] for x in inventory.values()),
            "verified_excursions_columns_width_differences":verified,"unresolved":terminal["unresolved"],
            "additional_protected_calls":0,"measurements_before_publication":meter.measurements()}
    meter.write(EVIDENCE/"SCIENCE_AUDIT.json",record)
    print(json.dumps(record))


if __name__=="__main__":
    main()
