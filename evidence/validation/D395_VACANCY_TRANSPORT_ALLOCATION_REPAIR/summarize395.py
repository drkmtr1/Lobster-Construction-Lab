"""Extract current sealed D395 records without re-running geometry or allocation."""
from pathlib import Path
import sys

if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
    raise SystemExit("Use the qualified isolated support runtime")
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE),str(ROOT),str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR"))]
from collections import Counter
from hashlib import sha256
import json
from support366 import Native


def digest(data):
    return sha256(data).hexdigest()


def require(condition,message):
    if not condition:
        raise ValueError(message)


def save(path,obj):
    with path.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(obj,f,ensure_ascii=False,sort_keys=True,indent=2)
        f.write("\n")


def main():
    native=Native()
    start=native.sample()
    group=ROOT/"runs"/"d395-initial"
    raw_book=(group/"JOURNAL.jsonl").read_bytes()
    journal=[json.loads(s) for s in raw_book.splitlines()]
    roster=json.loads((HERE/"FROZEN_ROSTER.json").read_bytes())
    cases={}
    selected={}
    manifest=Counter()
    logical=len(raw_book)
    for case in "ABCDEF":
        visiting=[x for x in journal if x["case"]==case]
        if not visiting:
            cases[case]={"status":"UNVISITED"}
            continue
        loc=group/case
        if visiting[-1]["event"]!="sealed":
            cases[case]={"status":"UNSEALED","journal":visiting}
            continue
        raw_seal=(loc/"SEAL.json").read_bytes()
        require(digest(raw_seal)==visiting[-1]["seal"],"current seal identity")
        seal=json.loads(raw_seal)
        raw={}
        for p,info in seal["files"].items():
            file=loc/p
            require(0<file.stat().st_size==info["bytes"]<64*(1<<20),"retained artifact size bound")
            raw[p]=file.read_bytes()
            require(digest(raw[p])==info["sha256"],"retained raw member hash")
        raw_bytes=len(raw_seal)+sum(map(len,raw.values()))
        require(raw_bytes<=64*(1<<20),"exact retained seal envelope")
        logical+=raw_bytes
        result=json.loads(raw["OUTCOME.json"])
        record=roster[case]
        count=Counter()
        geometry_rows=[]
        selected[case]={}
        positives=[]
        gates=[]
        offset=0
        current=None
        for line in raw["EVENTS.jsonl"].splitlines(keepends=True):
            row=json.loads(line)
            at=offset
            offset+=len(line)
            event=row["event"]
            count[event]+=1
            if event=="actual_start":
                require(row["source"]==record["source_digest"] and row["marks"]==record["marks"]
                        and row["gaps"]==record["gaps"],"exact start identity")
            elif event=="geometry_enter":
                desc=row["descriptor"]
                lane="L0" if len(desc["lineage"])==1 else "L1"
                current={"lane":lane,"offset":at,"descriptor":desc,"marks":row["marks"],
                         "screens":row["screens"],"guard_cells":Counter()}
                geometry_rows.append(current)
            elif event=="partial":
                current["partial_offset"]=at
                current["defect"]=row["literal"]["deficit"]
                current["path"]=bool(row["fixed_weight_host_path"] is not None)
                if current["path"]:
                    selected[case].setdefault("fixed_weight_host_path",{"geometry":current,"receipt":row})
            elif event=="ordinary_positive":
                current["ordinary_offset"]=at
                current["repair_paths"]=sum(p["kind"]=="path" for p in row["repair_components"])
                current["repair_cycles"]=sum(p["kind"]=="cycle" for p in row["repair_components"])
                positives.append({"geometry":current,"ordinary":row,"guards":[]})
                manifest[current["lane"]+"_ordinary_positive"]+=1
            elif event=="guard_cell":
                current["guard_cells"][row["status"]]+=1
                if row["status"]=="POSITIVE":
                    positives[-1]["guards"].append({"offset":at,"receipt":row})
                    manifest["verified_guarded_positive_cells_retained"]+=1
            elif event=="geometry_finish":
                current["finish"]={k:v for k,v in row.items() if k!="allocation"}
                if row["ordinary_positive"]:
                    selected[case].setdefault(current["lane"]+"_"+row["guard"],positives[-1])
                    manifest["ordinary_with_guarded_"+row["guard"].lower()]+=1
                else:
                    selected[case].setdefault(row["status"],{"geometry":current,"receipt":row})
            elif event in ("L1_gate","lane_finish"):
                gates.append(row)
        manifest["initial_sealed_jobs"]+=1
        manifest["L0_completed_jobs"]+=any(x["event"]=="L1_gate" for x in gates)
        manifest["L1_releases"]+=sum(x["event"]=="L1_gate" and x["released"] for x in gates)
        manifest["incomplete_jobs"]+=result["lanes"]["C"]["status"]=="INCOMPLETE"
        cases[case]={"status":result["lanes"]["C"]["status"],"seal":seal,"outcome":result,
                     "controller":visiting[-1]["controller_io"],"row_count":sum(count.values()),
                     "row_types":count,"gates":gates,"geometries":geometry_rows,"positive_certificates":positives,
                     "retained_bytes":raw_bytes}
    manifest.update({"reruns":0,"invalidations":0,"reserves_closed_unused":3,
                     "historical_archive_traversals":0,"numerical_promotions":0})
    end=native.sample()
    save(HERE/"RESULTS.json",{"cases":cases,"manifest_science":manifest,"journal":journal,
                              "support":{"start":start,"end":end,"logical_input":logical}})
    save(HERE/"SELECTED_RECEIPTS.json",selected)
    print(json.dumps({"manifest_science":manifest,"logical_input":logical,
                      "start":start,"end":native.sample()}))


if __name__=="__main__":
    main()
