"""Read the nine issued D370 frames and their existing witnesses, with no menu traversal."""
from math import gcd
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PRE=HERE.with_name("D370_EXCEPTIONAL_LABEL_NONVANISHING")
sys.path[:0]=[str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")),str(ROOT)]
from support366 import Native
from lcl.verify import verify_certificate,verify_graph

SELECTED={"E1":("G1:001","G1:016","G2:013"),"E4":("G2:027","G1:007","G1:008"),
          "E3":("G1:027",),"M2":("G0:015",),"M1":("G0:003",)}


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def options(h,R,D,q):
    allowed=set(D)
    return {x:[[abs(x-h[u]),u] for u in sorted(q) if q[u] and abs(x-h[u]) in allowed] for x in R}


def moments(h,R,D,q,I):
    H=[u for u in sorted(q) if q[u]]
    left=[u for u in H if h[u]<min(I)] if I else []
    right=[u for u in H if h[u]>max(I)] if I else []
    out={"T":sum(D),"J":sum(R),"positive_hosts":H,
         "twice_Q":sum(x*x for x in R)+sum(q[u]*h[u]**2 for u in H)-sum(d*d for d in D)}
    elig=options(h,R,D,q)
    out["options"]=elig
    out["maximum_row_options"]=max(map(len,elig.values()),default=0)
    if sorted(left+right)!=H or (R and not set(R)<=set(I)) or len(R)!=len(D) or sum(q.values())!=len(R):
        return {**out,"separated":False}
    left_count=sum(q[u] for u in left)
    L=sum(q[u]*h[u] for u in left)
    U=sum(q[u]*h[u] for u in right)
    twice_F=out["T"]+out["J"]+L-U
    pL=h[left[0]] if left else 0
    pU=h[right[0]] if right else 0
    G=gcd(*(h[u]-pL for u in left),*(h[u]-pU for u in right))
    twice_ref=pL*twice_F+pU*(2*out["J"]-twice_F)
    integral=twice_F%2==0 and out["twice_Q"]%2==0
    difference=out["twice_Q"]-twice_ref
    passes=integral and (difference%(2*G)==0 if G else difference==0)
    return {**out,"separated":True,"c":left_count,"L":L,"U":U,"twice_F":twice_F,"p_L":pL,
            "p_U":pU,"G":G,"twice_ref":twice_ref,"congruence":passes}


def verify_words(record,f,result):
    original=record["graph"]; h=f["h"]
    all_words=result["witnesses"]
    items=[(key,all_words[key]) for key in ("first","canonical") if all_words[key] is not None]
    items+=list(all_words["by_exceptional_host"].items())
    for key,row in items:
        labels=row["labels"]
        assert all(labels[u]==v for u,v in h.items())
        pool={u:sorted(labels[x] for x in leaves) for u,leaves in record["pendants"].items() if leaves}
        assert pool==row["pools"]
        cert=verify_certificate(original,labels,record["graph_digest"])
        assert cert["valid"] and cert==row["checker"],key
        if key in result["B_u"]:
            assert f["z"] in pool[key]
        if key=="canonical":
            assert sorted(x for u,vals in pool.items() if h[u]<min(f["R"]) for x in vals)==result["canonical_subset"]
    return len(items)


def inspect_frame(record, f, result):
    h,R,D,initial=f["h"],f["R"],f["D"],f["quota"]
    check=verify_graph(record["graph"])
    assert check["valid"] and check["graph_digest"]==record["graph_digest"]
    assert initial=={u:len(vals) for u,vals in record["pendants"].items()}
    m=check["m"]
    actual_core=[abs(h[u]-h[v]) for u,v in record["core_edges"]]
    assert actual_core==f["weights"] and f["admissible"] and f["scalar"]["exact"]
    assert sorted([*R,*h.values()])==list(range(m+1))
    assert sorted([*D,*actual_core])==list(range(1,m+1))
    I=f["scalar"]["I"]
    z=f["z"]
    assert sorted(I+([] if z is None else [z]))==R
    counts=result["B_u"]
    conditional=[]
    if z is not None:
        assert sum(counts.values())==result["N_h"]
        for u,x in result["conditioned"].items():
            d=abs(z-h[u])
            assert x["eligible"]==(d in D) and initial[u]>0
            if d not in D:
                assert counts[u]==0
                continue
            q={**initial,u:initial[u]-1}
            remaining_d=[v for v in D if v!=d]
            conditional.append({"host":u,"difference":d,"B_u":counts[u],"q":q,"R":I,
                                "D":remaining_d,"moments":moments(h,I,remaining_d,q,I)})
    rr,dd=list(R),list(D);q=dict(initial)
    forced=[]
    for x,d,u in result["mechanisms"]["forced"]:
        opts=options(h,rr,dd,q)
        pairs=[(a,b) for a,ds in opts.items() for b in ds if b[0]==d]
        assert [d,u] in opts[x] and (len(opts[x])==1 or len(pairs)==1)
        assert q[u]>0
        rr.remove(x);dd.remove(d);q[u]-=1
        forced.append([x,d,u])
    checks=verify_words(record,f,result)
    return {"frame":f,"spectral":result,"graph_digest":record["graph_digest"],
            "actual_core_edges":record["core_edges"],"pendants":record["pendants"],
            "checker_receipt_occurrences":checks,"eligible_debits":conditional,
            "retained_forced":forced,"post_forced":{"R":rr,"D":dd,"q":q,
                  "moments":moments(h,rr,dd,q,I)}}


def main():
    native=Native()
    start=native.sample()
    i=(PRE/"ARCHIVE_INDEX.json").read_bytes()
    raw_roster=(PRE/"FROZEN_ROSTER.json").read_bytes()
    roster={r["case"]:r for r in json.loads(raw_roster)["entries"]}
    total=len(i)+len(raw_roster)
    selected={}
    for a in json.loads(i)["archives"]:
        case=a["case"]
        if case not in SELECTED:
            continue
        archive=PRE/a["path"]
        b=archive.read_bytes();total+=len(b)
        assert sha(b)==a["sha256"] and len(b)==a["bytes"]
        member=next(x for x in a["members"] if x["path"]=="TRACE.jsonl")
        with ZipFile(archive) as z:
            info=z.getinfo(member["path"]); trace=z.read(info)
        total+=len(trace)
        assert (len(trace),sha(trace),f"{info.CRC:08x}")== (member["bytes"],member["sha256"],member["crc32"])
        assert total < 64*(1<<20)
        filters={x:f'"id":"{x}"'.encode() for x in SELECTED[case]}
        rows={}
        for line in trace.splitlines():
            if b'"kind":"frame"' not in line and b'"event":"spectral_result"' not in line:
                continue
            if not any(mark in line for mark in filters.values()):
                continue
            obj=json.loads(line)
            key=obj["id"]
            assert key in filters
            kind="frame" if obj.get("kind")=="frame" else "result"
            found=rows.setdefault(key,{})
            assert kind not in found
            found[kind]=obj
        assert set(rows)==set(filters)
        selected[case]={"archive":a["path"],"archive_sha256":a["sha256"],"member":member,
                        "frames":{}}
        for key in SELECTED[case]:
            row=rows[key]
            selected[case]["frames"][key]=inspect_frame(roster[case],row["frame"],row["result"]["result"])
    assert sum(len(x["frames"]) for x in selected.values())==9
    end=native.sample()
    payload={"scope":"Only nine issued sealed frames decoded; no candidate, coefficient or menu traversal",
             "archive_index_sha256":sha(i),"roster_sha256":sha(raw_roster),"logical_input_bytes":total,
             "native_start":start,"native_prewrite":end,"cases":selected}
    raw=(json.dumps(payload,sort_keys=True,indent=2)+"\n").encode()
    assert len(raw)<16*(1<<20)
    with Path(sys.argv[1]).open("xb") as out:
        out.write(raw)
    print(len(raw),sha(raw),total,end["peak_commit"])


if __name__=="__main__":
    main()
