"""Executed unrelated positive/adverse controls for the native D404 path."""
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import graph_id, require, wire
from d404_core import data, descend, freeze_chain, graph
from d404_run import BASE, check_release, launch


def path_fixture(n):
    names=[f"v{i:02d}" for i in range(n)]
    return graph(names,zip(names,names[1:]))


def full_path_sweep(q):
    # For these fixed paths the physical order is the sorted name order.
    k=len(q["vertices"])//2
    labels={}
    for j in range(k):
        rank=j//2 if j%2==0 else k-1-j//2
        even,odd=2*rank,2*k-1-2*rank
        left,right=q["vertices"][2*j:2*j+2]
        labels[left],labels[right]=(even,odd) if j%2==0 else (odd,even)
    return labels


def fixture():
    p=path_fixture(11)
    fork=graph(["a","h0","h1","h2","y0","y1","y2"],
               [("a",f"h{i}") for i in range(3)]+[(f"h{i}",f"y{i}") for i in range(3)])
    star=graph(["s","w0","w1","w2","w3","w4"],[("s",f"w{i}") for i in range(5)])
    cases=[]
    for id_,g in [("path",p),("fork",fork)]:
        cases.append(dict(corpus="fixture",original=g,original_id=graph_id(g),
                          chains=[dict(id=id_,**freeze_chain(g,0))]))
    a,b="v03","v05"
    x="v04"
    q=graph(set(p["vertices"])-{x},[e for e in p["edges"] if x not in e]+[[a,b]])
    labels=full_path_sweep(q)
    n1,n2,n0="v01","v03","v02"
    near=graph(set(p["vertices"])-{n0},[e for e in p["edges"] if n0 not in e]+[[n1,n2]])
    near_labels=full_path_sweep(near)
    target=graph(star["vertices"]+["inserted"],
                 [e for e in star["edges"] if e!=["s","w1"]]+[["s","inserted"],["w1","inserted"]])
    cf=[dict(id="blocked",original=p,original_id=graph_id(p),source=q,source_labels=labels,
             log=dict(kind="internal",removed=x,neighbors=[a,b],merge=[a,b])),
        dict(id="near-end",original=p,original_id=graph_id(p),source=near,source_labels=near_labels,
             log=dict(kind="internal",removed=n0,neighbors=[n1,n2],merge=[n1,n2])),
        dict(id="star",original=target,original_id=graph_id(target),source=star,
             source_labels={"s":0,**{f"w{i}":i+1 for i in range(5)}},
             log=dict(kind="comparison",removed="inserted",neighbors=["s","w1"],merge=[]))]
    return dict(originals=cases,controls=cf)


def events(path):
    return [json.loads(r) for r in path.read_bytes().splitlines()]


def rejection(fn,label):
    try:
        fn()
    except (ValueError,KeyError) as exc:
        require(label in str(exc),"Wrong rejection")
        return str(exc)
    raise ValueError("Adverse control admitted")


def main():
    out=Path(sys.argv[1]).resolve()
    out.mkdir()
    s=fixture()
    control=out/"fixture.json"
    control.write_bytes(wire(s))
    require(data(path_fixture(1))[5]["mu"]==1 and data(path_fixture(2))[5]["mu"]==0,
            "Elementary deficiency control")
    require(data(s["originals"][0]["original"])[5]["mu"]==1 and
            data(s["originals"][1]["original"])[5]["mu"]==1,"Calculated fixture original deficiency")
    require(descend(s["originals"][1]["original"],0)[1]["kind"]=="terminal","Terminal structural control")
    normal=launch("fixture",control,out/"normal")
    require(normal["exit_code"]==0 and normal["within_packet"] and normal["stop"] is None,"Normal fixture failed")
    js=events(out/"normal"/"progress.jsonl")
    steps={r["chain"]:r for r in js if r["event"]=="step_end"}
    require(steps["path"]["selected"]["kind"]=="pure", "Prescribed path uses the terminal-arm priority")
    require(steps["near-end"]["selected"]["kind"]=="release" and
            any(r["event"]=="row" and r["chain"]=="near-end" and r["kind"]=="release" and
                r["host"]=="v01" and r["cut"]==10 and 0 in r["defects"] for r in js),
            "Separate near-end full local rescue")
    require(steps["fork"]["selected"]["kind"]=="pure" and
            any(m["kind"]=="release" and m["hits"] for m in steps["fork"]["menus"]),
            "Terminal pure and local comparison")
    require(steps["blocked"]["selected"] is None and len(steps["blocked"]["menus"])==3,
            "Fixed and both local releases should fail")
    require(steps["star"]["selected"]["cut"]==4,"Even-rank star subdivision")
    charges=[r for r in js if r["event"]=="charge"]
    rec=js[-1]
    require(all(sum(r.get(k,0) for r in charges)==rec["charges"][k] for k in rec["charges"]),
            "Charges do not reconcile")
    require(sum(len(r["defects"]) for r in js if r["event"]=="row")==rec["charges"]["candidates"],
            "Complete row accounting")
    bad=deepcopy(s)
    bad["originals"][0]["chains"][0]["steps"][0]["log"]["removed"]="v09"
    broken=out/"bad-lineage.json"
    broken.write_bytes(wire(bad))
    adverse=launch("fixture",broken,out/"bad-lineage")
    require(adverse["exit_code"]!=0 and "Frozen literal path differs" in
            (out/"bad-lineage"/"stderr.txt").read_text(encoding="utf-8"),"Changed lineage not denied")
    pause=launch("fixture",control,out/"pause",pause=True)
    require(pause["exit_code"]==0 and pause["within_packet"] and
            events(out/"pause"/"progress.jsonl")[-1]["charges"]=={},"Orderly pause failed")
    guard=BASE|dict(cpu_ms=1000,wall_ms=1500)
    stop=launch("stop-control",control,out/"kill",caps=guard,kill=True)
    require(stop["within_packet"] and stop["stop"]=="disposable forced interruption" and
            (out/"kill"/"prefix").is_file(),"Forced stop or retained prefix failed")
    io=launch("stop-control",control,out/"io",caps=guard|{"read_stop_bytes":1})
    require(io["within_packet"] and io["stop"] in ("combined I/O guard","sampled native I/O stop threshold"),
            "Combined I/O guard failed")
    memory=launch("stop-control",control,out/"memory",caps=guard|{"controller_commit_stop_bytes":1})
    require(memory["within_packet"] and memory["stop"]=="controller commit guard","Memory guard failed")
    stale=rejection(lambda:check_release(dict(allocation="I",main="stale"),"stale",control,out/"stale"),
                    "Stale or unauthorized")
    try:
        launch("fixture",control,out/"normal")
    except FileExistsError:
        exclusive=True
    else:
        raise ValueError("Existing output admitted")
    report=dict(status="PASS",normal=normal,pause=pause,hard_stop=stop,io_guard=io,memory_guard=memory,
                malformed_lineage=adverse,stale=stale,exclusive=exclusive,charges=rec["charges"],
                controls={k:[(m["kind"],m["host"],m["hits"]) for m in v["menus"]]
                          for k,v in steps.items()})
    with (out/"CONTROL_RECEIPT.json").open("xb") as f:
        f.write(wire(report))
    print(json.dumps(report))


if __name__=="__main__":
    main()

