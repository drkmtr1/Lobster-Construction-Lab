"""Compact documentary extraction from selected retained offsets and count tail."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
from support366 import Native
from roster377 import GRAPH_REVIEW


def main():
    assert sys.argv[1:]==["retained-selected-only"]
    native=Native()
    start=native.sample()
    directory=ROOT/"runs/d377-initial-v2"
    selected={}
    totals=Counter()
    for case in GRAPH_REVIEW:
        base=directory/case
        done=json.loads((base/"SUMMARY.json").read_bytes())
        panel=done["panel"]
        case_obj={"status":done["status"],"statistics":done["statistics"],"panel":panel,"cases":[]}
        selected[case]=case_obj
        if panel is None:
            continue
        trace=base/"TRACE.jsonl"
        with trace.open("rb") as f:
            layouts=json.loads(f.readline())["layouts"]
            case_obj["layouts"]=layouts
            suffix=b""
            end=trace.stat().st_size
            find=b'{"event":"panel-freeze"'
            while find not in suffix and end:
                size=min(end,65536)
                end-=size
                f.seek(end)
                suffix=f.read(size)+suffix
                assert len(suffix)<=8<<20,"bounded selected count suffix"
            if find not in suffix:
                assert done["status"]=="INCOMPLETE" and not done["completed"]
                continue
            after=[json.loads(l) for l in suffix[suffix.index(find):].splitlines()]
            counts={json.dumps(row["key"]):row["result"] for row in after if row["event"]=="count-result"}
            assert len(counts)==len(done["completed"])
            for key,offset in zip(panel["keys"],panel["offsets"],strict=True):
                if json.dumps(key) not in counts:
                    continue
                f.seek(offset)
                raw=f.readline(65537)
                assert len(raw)<=65536 and raw.endswith(b"\n")
                frame=json.loads(raw)
                assert frame["key"]==key
                retained={k:frame[k] for k in ("key","h","R","D","bands","cut_caps","own","extremes","nonanchor",
                      "nonanchor_capacity","necessary","pair_choices","W_screen") if k in frame}
                observed=counts[json.dumps(key)]
                case_obj["cases"].append({"offset":offset,"frame_sha256":hashlib.sha256(raw).hexdigest(),
                                         "frame":retained,"result":observed})
                totals["counted"]+=1
                totals["odd" if observed["parity"] else "positive-even" if observed["N_h"] else "zero"]+=1
                totals["W-positive"]+=bool(observed["W"])
                totals["O-positive"]+=bool(observed["O"])
                totals["named-representatives"]+=len(observed["representatives"])
    end=native.sample()
    with (HERE/"SELECTED_SYNTHESIS.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump({"selected":selected,"totals":dict(totals),"native_start":start,"native_prewrite":end},
                  out,sort_keys=True,separators=(",",":"))
        out.write("\n")
    print(json.dumps({"totals":dict(totals),"native_start":start,"native_prewrite":end},sort_keys=True))


if __name__=="__main__":
    main()
