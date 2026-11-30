"""Read-only exact numerical and named audit of the new D255 shell evidence."""

from collections import Counter
import json
from pathlib import Path

from evidence.validation.D254_ARCHIVED_DONOR.inspect_archive import custody
from research.d253_size_six_cap import known, model
from research.d254_archived_donor.crosswalk import Meter, recover, require
from research.d254_archived_donor.verification import bind_named
from research.d255_side_selective import selective
from research.d255_side_selective.crosswalk import EVIDENCE, donor_rows


ARCHIVE=Path("evidence/runs/d255-selective-shells-001")


def expand(rows,hosts,width,shell,meter):
    n,before,cuts=recover(rows,meter.charge)
    deep=width-6
    new=[(h,a,x+width,b,y+width) for h,a,x,b,y in rows]
    new.extend((h,a,x if a==0 else deep-x,b,y if b==0 else deep-y) for h,a,x,b,y in shell)
    nn,demand,changed=recover(new,meter.charge)
    expected=Counter({h:q+(2*width//len(hosts) if h in hosts else 0) for h,q in before.items()})
    require(nn==n+width and demand==expected and
            all(shifted+width in changed.get(s,[]) for s,positions in cuts.items() for shifted in positions),
            "independent reflected transport, demand and marked cuts")
    for h in ("L9","L10"):
        require(sum(row[0]==h for row in shell)==0 and sum(row[0]==h for row in new)==1,"literal inherited slot")
    return new


def main():
    m=Meter({"events":5_000_000,"cpu_seconds":45,"wall_seconds":100,"input_mib":32,"output_mib":2,"named_evaluations":480})
    inventory,digest=custody(ARCHIVE,m)
    relations,_,_=m.read(EVIDENCE/"CROSSWALK.json")
    targets,_,_=m.read(EVIDENCE/"ORIGINALS.json",relations["originals_sha256"])
    terminal,_,_=m.read(ARCHIVE/"terminal.json")
    supports={s["id"]:s for s in relations["supports"]}
    shells=selective.symbolic(relations["supports"])
    positive_cases={}
    for label in inventory:
        if not label.startswith("shell-"):
            continue
        case,_,_=m.read(ARCHIVE/label,inventory[label]["sha256"])
        support=supports[case["support"]]
        k=len(support["hosts"])
        width=case["width"]
        require(case["primary_charges"]<=100_000 and width%k==0 and 1<=width//k<=3,"bounded exact support")
        if case["rows"] is not None:
            selective.validate(support["hosts"],width,case["rows"])
            shells.setdefault(support["id"],{})[width//k]=case["rows"]
            positive_cases[label]=[width,len(case["rows"])]
    checked={}
    for label in sorted(inventory):
        if not label.startswith("key-"):
            continue
        record,_,_=m.read(ARCHIVE/label,inventory[label]["sha256"])
        k=record["key"]
        entry=targets["keys"][k]
        link=record["link"]
        support=supports[link["support"]]
        require(link==relations["links"][f"{k}:{support['id']}"] and record["source"]==relations["donors"][link["donor"]],
                "immutable closure and donor crosswalk")
        levels=shells[support["id"]]
        old=donor_rows(record["source"],m)
        actual=known.grow_to(old,model.demands(link["target"]),m.charge)
        n,need,marks=recover(actual,m.charge)
        require(model.required(need)<=marks.keys() and model.shape(need,support["mask"])==tuple(map(tuple,entry["cap"])),
                "literal normalized target and required marks")
        plus={h:v+2*(h in model.INTERIOR and v==5) for h,v in need.items()}
        lifted=known.grow_to(actual,plus,m.charge)
        # Two +2 applications or the +4 primitive are needed at the frozen gap.
        width=len(support["hosts"])
        if 1 in levels:
            for _ in range(2):
                lifted=expand(lifted,support["hosts"],width,levels[1],m)
        else:
            require({2,3}<=levels.keys(),"all even gaps, same support")
            lifted=expand(lifted,support["hosts"],2*width,levels[2],m)
        lifted=known.shell(lifted,m.charge)
        counts=0
        for stage,rows in enumerate((actual,lifted)):
            stored=record["variants"][stage]
            require(Counter(map(tuple,rows))==Counter(map(tuple,stored["packet"])),"exact published packet lift")
            counts+=bind_named(entry,support["mask"],stage,stored["named"],rows,m)
            m.named+=2
        require(counts==record["differences"],"independent endpoint count")
        checked[k]=[len(actual),len(lifted),counts]
    require(sorted(checked)==terminal["added"] and not terminal["physical_exclusions"] and
            terminal["unresolved"]==sorted(set(range(158))-set(terminal["known"])-checked.keys()) and
            m.named==terminal["named_evaluations"],"exact physical disposition")
    summary={"inventory_sha256":digest,"record_count":len(inventory),"raw_bytes":sum(x["bytes"] for x in inventory.values()),
             "literal_shell_positives":positive_cases,"new_rows_and_differences":checked,
             "unresolved":terminal["unresolved"],"measurements_before_publication":m.measurements(),"additional_protected_calls":0}
    m.write(EVIDENCE/"SCIENCE_AUDIT.json",summary)
    print(json.dumps({"keys":len(checked),"shells":len(positive_cases),"unresolved":terminal["unresolved"],"meter":m.measurements()}))


if __name__=="__main__":
    main()
