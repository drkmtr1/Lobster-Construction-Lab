"""Retained-only read of D375 frozen panel offsets and appended count records."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
from support366 import Native

BASE=ROOT/"runs"/"d375-initial-v1"
CASES=("A1","A2","B1","B2","C1","D1")


def read(p,budget):
    b=p.read_bytes()
    budget[0]+=len(b)
    return json.loads(b)


def select():
    native=Native()
    start=native.sample()
    budget=[0]
    totals=Counter()
    records={}
    for case in CASES:
        where=BASE/case
        panel=read(where/"PANEL.json",budget)
        summary=read(where/"SUMMARY.json",budget)
        seal=read(where/"SEAL.json",budget)
        assert panel==summary["panel"] and summary["status"]=="PROVISIONAL"
        with (where/"TRACE.jsonl").open("rb") as stream:
            startline=stream.readline()
            budget[0]+=len(startline)
            layouts=json.loads(startline)["layouts"]
            end=stream.seek(0,2)
            length=65536
            while True:
                assert length<=4*1024**2
                stream.seek(max(0,end-length))
                tail=stream.read()
                budget[0]+=len(tail)
                boundary=tail.rfind(b'{"event":"panel-freeze"')
                if boundary>=0:
                    break
                length*=2
            tailrows=[json.loads(line) for line in tail[boundary:].splitlines()]
            receipt=tailrows[0]
            assert receipt["panel"]==panel
            reports={tuple([r["key"][0],tuple(r["key"][1])]):r["result"] for r in tailrows[1:] if r["event"]=="count-result"}
            retained=[]
            for i,(key,offset) in enumerate(zip(panel["keys"],panel["offsets"],strict=True)):
                stream.seek(offset)
                line=stream.readline(65537)
                budget[0]+=len(line)
                frame=json.loads(line)
                assert frame["key"]==key and frame["event"]=="frame"
                report=reports[(key[0],tuple(key[1]))]
                complete=summary["completed"][i]
                assert complete["key"]==key and complete["N_h"]==report["N_h"]
                layout=layouts[key[0]]
                cross=report["crossings"]
                stats=Counter()
                for w in report["representatives"]:
                    circulation=w["statistics"]
                    if circulation:
                        stats["max_slot_cycle"]=max(stats["max_slot_cycle"],*(len(c) for c in circulation["cycles"]))
                        stats["max_used_SCC"]=max(stats["max_used_SCC"],*(len(c) for c in circulation["used_scc"]))
                retained.append({"key":key,"offset":offset,"frame_sha256":hashlib.sha256(line).hexdigest(),
                    "recipe":layout["recipe"],"host":layout["host"],"h":frame["h"],"weights":frame["weights"],
                    "R":frame["R"],"D":frame["D"],"raw_size":len(frame["raw"]),"extremes":frame["extremes"],
                    "full":frame["full"],"own":frame.get("own"),"necessary":frame["necessary"],
                    "bands":frame.get("bands"),"band_scc":frame.get("band_scc"),
                    "wave":frame["reduction"]["history"] and [i[0] for i in frame["reduction"]["history"]] or [],
                    "N":report["N_h"],"parity":report["parity"],"crossings":cross,"max_stats":dict(stats),
                    "representatives":report["representatives"]})
        totals.update(summary["statistics"])
        records[case]={"panel":panel,"observed":summary["statistics"],"seal_native":seal["preseal"],
                       "counted":len(retained),"retained":retained,"hosts":layouts[0]["hosts"]}
    end=native.sample()
    return {"read_scope":"existing six panel/summary/seal files and selected trace offsets/count tails only",
            "logical_bytes":budget[0],"native_start":start,"native_prewrite":end,
            "totals":dict(totals),"cases":records}


if __name__=="__main__":
    print(json.dumps(select(),sort_keys=True,separators=(",",":")))
