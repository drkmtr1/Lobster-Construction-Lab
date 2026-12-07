"""D394 concise extraction of current sealed rows, with no comparator replay."""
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


def require(condition,message):
    if not condition:
        raise ValueError(message)


def write(path,data):
    with path.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(data,f,indent=2,sort_keys=True)
        f.write("\n")


def digest(raw):
    return sha256(raw).hexdigest()


def classify(w,old):
    R={x:(d,u) for x,d,u in w["matching"]}
    return {"changed_rows":len(set(R.items()) ^ set(old.items()))//2,
            "changed_pairs":sum(R[x][0]!=old[x][0] for x in R),
            "changed_colors":sum(R[x][1]!=old[x][1] for x in R)}


def old_rows(rec):
    C=set(rec["core"])
    h=rec["start"]["labels"]
    return {h[leaf]:(abs(h[host]-h[leaf]),host) for edge in rec["start"]["graph"]["edges"]
            for host,leaf in (edge,edge[::-1]) if host in C and leaf not in C}


def main():
    native=Native()
    start=native.sample()
    group=ROOT/"runs"/"d394-initial"
    book=(group/"JOURNAL.jsonl").read_bytes()
    journal=[json.loads(row) for row in book.splitlines()]
    roster=json.loads((HERE/"FROZEN_ROSTER.json").read_bytes())
    cases={}
    selected={}
    totals=Counter()
    logical=len(book)
    for name in "ABCDEF":
        rows=[x for x in journal if x["case"]==name]
        if not rows:
            cases[name]={"status":"UNVISITED"}
            continue
        if rows[-1]["event"]!="sealed":
            cases[name]={"status":"UNSEALED","journal":rows}
            continue
        loc=group/name
        sr=(loc/"SEAL.json").read_bytes()
        require(digest(sr)==rows[-1]["seal"], "current raw seal linkage")
        seal=json.loads(sr)
        raw={}
        for k,meta in seal["files"].items():
            p=loc/k
            require(0<p.stat().st_size==meta["bytes"]<64*2**20, "bounded sealed file")
            raw[k]=p.read_bytes()
            require(digest(raw[k])==meta["sha256"], "current raw byte consistency")
        current_size=len(sr)+sum(map(len,raw.values()))
        require(current_size<=64*2**20, "current per-job retained bytes")
        logical+=current_size
        result=json.loads(raw["OUTCOME.json"])
        rec=roster[name]
        old=old_rows(rec)
        relations={}
        totals["initial_sealed_jobs"]+=1
        catalogue={}
        counted=Counter()
        outcomes=Counter()
        pos=[]
        gates=[]
        offset=0
        for line in raw["EVENTS.jsonl"].splitlines(keepends=True):
            row=json.loads(line)
            e=row["event"]
            at=offset
            offset+=len(line)
            counted[e]+=1
            if e=="actual_start":
                require(row["start"]==rec["start"] and row["core"]==rec["core"], "exact freeze and named start")
            elif e=="single_finish":
                relations[row["removed"][0]]=row
            elif e in {"P2_gate","distinct_gate","two_finish"}:
                gates.append(row)
            elif e in {"one_cell","two_cell"}:
                val=row["result"]
                outcomes[e+":"+val["status"]]+=1
                if val["status"]=="POSITIVE":
                    w=val["witness"]
                    if e=="one_cell":
                        log=next(x for x in rec["singles"] if x["removed"]==row["removed"])
                        changes=classify(w,old)
                        degree=1 if row["cuts"][0] in (0,len(log["graph"]["vertices"])) else 0
                    else:
                        changes={}
                        degree=0
                    found={"offset":at,"event":e,"projection":row.get("p"),"block":row.get("block"),
                           "end_cut":bool(degree),"changes":changes,"witness":w}
                    pos.append(found)
            elif e=="source_fiber":
                outcomes["source_fiber:"+row["status"]]+=1
            elif e=="projection":
                outcomes["projection:"+row["status"]]+=1
                current=catalogue.setdefault(row["status"],{"offset":at,"receipt":row})
        for value in pos:
            w=value["witness"]
            if value["event"]=="one_cell":
                relation=relations[w["removed"][0]]
                value["relation"]=relation["relation"]
                value["host"]=relation["host"]
                value["midpoint_path"]=relation["midpoint_path"]
            marker=(value["event"],value.get("relation",""),value["end_cut"],
                    bool(value["changes"].get("changed_pairs",0)),bool(value.get("midpoint_path")),
                    2 in w["word"] and any(x==2 and y==0 for x,y in zip(w["word"],w["word"][1:])))
            catalogue.setdefault(repr(marker),value)
        selected[name]=catalogue
        cases[name]={"status":result["lanes"]["C"]["status"],"seal":seal,"outcome":result,
                     "controller":rows[-1]["controller_io"],"counts":counted,"dispositions":outcomes,
                     "retained_bytes":current_size,"gates":gates,"P1_single_logs":list(relations.values()),
                     "positive_cells":pos}
        totals["complete_P1_jobs"]+=any(x["event"]=="P2_gate" for x in gates)
        totals["P2_releases"]+=sum(x["event"]=="P2_gate" and x["released"] for x in gates)
        totals["distinct_releases"]+=sum(x["event"]=="distinct_gate" and x["released"] for x in gates)
        totals["retained_P1_positive_cells"]+=outcomes["one_cell:POSITIVE"]
        totals["retained_P2_positive_cells"]+=outcomes["two_cell:POSITIVE"]
        totals["positive_unguarded_sources"]+=outcomes["source_fiber:POSITIVE"]
        totals["incomplete_jobs"]+=result["lanes"]["C"]["status"]=="INCOMPLETE"
    totals.update({"reruns":0,"historical_archive_traversals":0,"numerical_promotions":0,
                   "invalidations":0,"reserves_closed_unused":3})
    measured=native.sample()
    write(HERE/"RESULTS.json",{"cases":cases,"journal":journal,"manifest_science":totals,
                              "support":{"start":start,"end":measured,"logical_input":logical}})
    write(HERE/"SELECTED_RECEIPTS.json",selected)
    print(json.dumps({"manifest_science":totals,"logical_input":logical,
                      "start":start,"end":native.sample()}))


if __name__=="__main__":
    main()
