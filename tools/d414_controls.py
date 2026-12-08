"""Disposable D414 arithmetic, adverse scope and detached native controls."""
from copy import deepcopy
from itertools import permutations
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d403_signed import graph_id, require, wire
from d409_worker import verified
from d414_blocks import Frame, build, canonical, recognition, vectors
from d414_freeze import FIXTURE
from d414_run import launch
from d414_worker import execute, indexed_frames
from lcl.verify import verify_certificate


def row(role, edges, matching, order, sides):
    original = dict(vertices=sorted({u for e in edges for u in e}), edges=edges)
    model = build(original, matching)
    return dict(role=role, original=original, original_id=graph_id(original), matching=matching,
                model=model, quota=[len(g["leaves"]) for g in model["groups"]],
                frames=[dict(order=order,sides=canonical(model,order,sides))])


def fixtures():
    return [
        row("correlated", [("D","C"),("C","A"),("A","B"),("B","E"),("E","F"),("D","y"),("E","z")],
            [("A","B"),("C","D"),("E","F")], (0,1,2),(1,1,0)),
        row("defective", [("a","b"),("b","c"),("c","d"),("a","leaf")],
            [("a","b"),("c","d")], (0,1),(1,0)),
    ]


def reject(fn):
    try:
        fn()
    except (ValueError, TypeError):
        return
    raise AssertionError("Adverse fixture was incorrectly accepted")


def mathematics(rows):
    a,b = rows
    f = Frame(a["model"],(0,1,2),(1,1,0))
    natural=(1,2)
    actual = (0,1,1)
    vector, count = f.solve(actual,natural)
    require(vector==(0,0,0) and count==2 and f.compile(actual).payments(vector)==(6,3),
            "Correlated exact quota family")
    labels=f.labels(actual,vector)
    require(verify_certificate(a["original"],labels,a["original_id"])["valid"],"Named correlated check")
    require(recognition(a["model"],labels)==((0,1,2),(1,1,0),vector),"Literal recognition")
    for quota in ((0,1,0),(0,0,1)):
        require(all(f.solve(quota,p)[1]==0 for p in permutations((1,2))),"Unit incorrectly supplied")
    z = Frame(b["model"],(0,1),(1,0))
    quotas = (1,0)
    vector, count = z.solve(quotas,(1,))
    require(vector==(0,0) and count==1 and z.compile((0,0)).payments((0,0))==(1,),
            "Defective zero compression control")
    require(verify_certificate(b["original"],z.labels(quotas,vector),b["original_id"])["valid"],
            "Defective predecessor must not invalidate exact target")
    for bad in [lambda:Frame(a["model"],(False,1,2),(1,1,0)),
                lambda:f.solve(actual,(True,2)),lambda:f.compile((0,True,1)),
                lambda:recognition(a["model"],labels|{"B":False})]:
        reject(bad)
    for frame in (f,z):
        m=len(frame.order)
        for q in (tuple(range(m)),(1,)*m,(0,)*m):
            layout=frame.compile(q)
            for pi in permutations(range(1,m)):
                selected = tuple(layout.separators[t-1] for t in pi)
                exact = [x for x in vectors(q) if layout.payments(x)==selected]
                witness,count=frame.solve(q,pi)
                require(len(exact)==count and (witness in exact if count else witness is None),
                        "Exact signed-forest counting")
    lanes = [list(indexed_frames(a,dict(lane="B",index=i))) for i in range(4)]
    all_frames = [r for lane in lanes for r in lane]
    require(len(all_frames)==23 and len({r[0] for r in all_frames})==23,
            "Four unique permutation shards with literal A exclusion")
    return dict(correlated_unit_zero=True,defective_target=True,actual_identity=True,
                exact_interval_counts=True,shards=True,boolean_rejection=True)


def prepare(rows,tasks,out):
    with out.open("xb") as handle:
        handle.write(wire(dict(purpose=FIXTURE,rows=rows,jobs=tasks)))


def native(root,rows):
    source=root/"FIXTURE.json"
    # The first fixture is strong. The second uses a released-order shard.
    tasks=[dict(key="fixture-strong",role=0,lane="A",index=0,count=1,raw=1),
           dict(key="fixture-defective",role=1,lane="B",index=0,count=1,raw=2)]
    prepare(rows,tasks,source)
    result={}
    for tag,case,guard in [
        ("ordinary","normal",None),("cap","cap",None),
        ("global-read","read-guard",{"read":1}),("job-read","read-guard",{"job_read":1}),
        ("job-write","read-guard",{"job_write":1}),("memory","memory",None),
    ]:
        output=root/tag
        native=launch(source,output,case,fixture_guards=guard)
        require(native["within_allocation"] and len(native["roles"])==2
                and not native["measured"]["active_processes"], f"Native control {tag}")
        receipts=[json.loads(p.read_bytes()) for p in output.glob("*/RECEIPT.json")]
        require(len(receipts)==2,"Fixture journal failed to seal")
        if case in ("normal","memory"):
            require(all(r["status"]=="COMPLETE" for r in receipts),"Fixture completion")
            if case=="memory":
                require(len(list(output.glob("*/memory_denied")))==2,"Native hard memory denial")
        else:
            required="precharge-vectors" if case=="cap" else "native-orderly-pause"
            require(all(r["status"]=="INCOMPLETE" and r["reason"]==required and r["completed"]==0
                        for r in receipts),f"Native guard {tag}")
        reject(lambda:launch(source,output,case))
        result[tag]=native
    wide=root/"WIDE.json"
    prepare(rows,[tasks[0]|{"key":f"force-{i:02d}"} for i in range(32)],wide)
    forced=launch(wide,root/"force","force")
    require(forced["within_allocation"] and forced["peak_in_job"]==32
            and len(forced["roles"])==32 and all(j["killed"] for j in forced["roles"].values())
            and not forced["measured"]["active_processes"],"Wide interruption/drain")
    result["force"]=forced
    reject(lambda:verified(source,"0"*64))
    changed=deepcopy(rows[0])
    changed["quota"][0]=1
    folder=root/"stale-quota"
    folder.mkdir()
    reject(lambda:execute(changed,tasks[0],folder,"fixture","normal"))
    changed=deepcopy(rows[0])
    changed["original"]["edges"][0]=["D","E"]
    reject(lambda:execute(changed,tasks[0],folder,"fixture","normal"))
    return result


if __name__ == "__main__":
    folder=Path(sys.argv[1]).resolve()
    folder.mkdir(exist_ok=False)
    wall,cpu=time.monotonic(),time.process_time()
    rows=fixtures()
    result=dict(mathematical=mathematics(rows),native=native(folder,rows),
                controller_wall=time.monotonic()-wall,controller_cpu=time.process_time()-cpu)
    (folder/"CONTROLS.json").write_bytes(wire(result))
