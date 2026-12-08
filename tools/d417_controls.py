"""Disposable arithmetic, allocation and native lifecycle qualification."""
from itertools import pairwise
import json
from pathlib import Path
import sys
import time
import zipfile

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parent)]
from d403_run import Controller, sha
from d417_geometry import (FIXTURE, JOB, Limit, Meter, allocate, attach, defects, digest, graph_digest,
                           literal, literal_lifts, put, reflection_blocks, require, verify_certificate, wire)
from d417_run import launch


def operand(edges, pools, spine):
    graph = dict(vertices=[str(i) for i in range(len(pools))],
                 edges=[[str(u),str(v)] for u,v in edges],spine=list(map(str,spine)))
    return graph, attach(graph,pools)


def disposable():
    edges = ((0,1),(0,2),(0,3))
    pools = [["0:0"],[],["2:0","2:1"],["3:0"]]
    core, original = operand(edges,pools,(1,0,2))
    marked, source = operand(edges,[[],*pools[1:]],(1,0,2))
    return dict(purpose=FIXTURE,
                cores={"T":dict(k=4,graph=core,digest=graph_digest(core),edge_indices=edges)},
                originals={"tiny":dict(core="T",graph=original,digest=graph_digest(original))},
                roles=[dict(key="tiny-D0",core="T",original="tiny",host=0,removed="0:0",
                            graph=source,digest=graph_digest(source),pools=[[],*pools[1:]])])


def arithmetic(out, fixture):
    meter = Meter(JOB,out/"inactive")
    edges = fixture["cores"]["T"]["edge_indices"]
    task = fixture["roles"][0]
    pools = task["pools"]
    ranks = (0,1,2,3)
    marks,labels = literal(ranks,pools,reflection_blocks(ranks,pools))
    require(marks==(0,2,5,6) and defects(task["graph"]["edges"],labels,7)==([3,4],[2,5]),
            "Fixed/free contrast fixture drift")
    free = allocate(edges,marks,pools,meter)
    require(free["status"]=="POSITIVE" and verify_certificate(task["graph"],free["labels"],task["digest"])["valid"],
            "Literal fixed/free control failed")
    capped = allocate(edges,marks,pools,meter,limit=0)
    require(capped["status"]=="INCOMPLETE" and capped["transitions"]==0 and capped["memo"]==0,
            "Allocation cap should stop before a state")
    wrong = free["labels"]|{"3:0":free["labels"]["2:0"],"2:0":free["labels"]["3:0"]}
    require(not verify_certificate(task["graph"],wrong,task["digest"])["valid"]
            and not verify_certificate(task["graph"],free["labels"],"0"*64)["valid"],
            "False original or actual host mutation accepted")
    receipt = dict(entered=0,retained_collision=0,wrong_actual_payment=0,positive_cuts=[],cut_tape="")
    literal_lifts(task,fixture["originals"]["tiny"],free["labels"],meter,receipt)
    require(receipt["entered"]==8 and 7 in receipt["positive_cuts"] and len(receipt["cut_tape"])==8,
            "Exterior cut fixture did not restore the actual removed leaf")

    path = tuple(pairwise(range(5)))
    pools = [[],[],[],[],["4:0"]]
    _, graph = operand(path,pools,range(5))
    ranks = (3,0,4,2,1)
    owners = list(reflection_blocks(ranks,pools))
    fixed,_ = literal(ranks,pools,owners)
    require(allocate(path,fixed,pools,meter)["status"]=="CORE_COLLISION","G collision control failed")
    owners[2:4] = reversed(owners[2:4])
    new,altered = literal(ranks,pools,owners)
    require(new==(4,0,5,2,1) and verify_certificate(graph,altered,graph_digest(graph))["valid"]
            and allocate(path,new,pools,meter)["status"]=="POSITIVE","Adjacent width control failed")
    substituted = dict(graph,edges=[*graph["edges"][:-1],["2","4:0"]])
    require(verify_certificate(substituted,altered)["valid"]
            and not verify_certificate(substituted,altered,graph_digest(graph))["valid"],
            "A numerically graceful wrong actual host passed the original binding")

    for k in (1,4,5):
        edges = tuple(pairwise(range(k)))
        path_ranks = tuple(i//2 if i%2==0 else k-1-i//2 for i in range(k))
        for quotas in ([2]*k,[i%3 for i in range(k)]):
            if k==1 and quotas==[0]:
                continue
            pools = [[f"{i}:{j}" for j in range(q)] for i,q in enumerate(quotas)]
            _, g = operand(edges,pools,range(k))
            _, labels = literal(path_ranks,pools,reflection_blocks(path_ranks,pools))
            require(verify_certificate(g,labels,graph_digest(g))["valid"],"Weighted shell control failed")

    before = meter.count.copy()
    try:
        meter.touch("checks",JOB["checks"]+1)
    except Limit:
        require(meter.count==before,"Job precharge changed counters beyond limit")
    else:
        raise RuntimeError("Counter ceiling control failed")
    return dict(fixed_free=free,cap=capped,cut=receipt,collision_and_move=True,
                uniform_and_path=True,false_original_and_wrong_host=True,precharge=True)


def run(out):
    require(not out.exists(),"Disposable fixture output must be new")
    out.mkdir()
    ctl = Controller()
    start,tick = ctl.read(),time.monotonic()
    fixture = disposable()
    path = out/"FROZEN.json"
    put(path,fixture)
    facts = arithmetic(out,fixture)
    runs = {}
    for mode,guards in (("lifecycle",None),("guard",{"job_wall":.3}),("force",None),
                        ("memory",None),("io",{"job_write":32768})):
        folder = out/mode
        result = launch(path,folder,mode=mode,fixture_guards=guards)
        lease = result["roles"]["core-T"]
        require(result["within_allocation"] and result["worker_account"]["active_processes"]==0,
                f"Native fixture outside envelope: {mode}")
        if mode=="force":
            require(lease["killed"] and "core-T" in result["missing"], "Force fixture did not terminate")
        else:
            record = json.loads((folder/"core-T/RECEIPT.json").read_bytes())
            expect = {"lifecycle":"COMPLETE","memory":"MEMORY_DENIED","guard":"INCOMPLETE","io":"INCOMPLETE"}
            require(record["status"]==expect[mode],f"Unexpected disposable seal: {mode}")
            if mode=="io":
                require(lease["measured"]["write_bytes"]>=32768,"Native I/O stop did not exercise its threshold")
            if mode=="lifecycle":
                role = json.loads((folder/"tiny-D0/RECEIPT.json").read_bytes())
                require(role["status"]=="COMPLETE" and role["positive"]["F"],"Contained fixed/free witness absent")
        runs[mode] = dict(native=sha(folder/"NATIVE.json"),measured=result["worker_account"],
                          missing=result["missing"],receipts=result["receipts"],elapsed=result["elapsed"])
    archive = out/"fixture.zip"
    files = sorted(p for p in (out/"lifecycle").rglob("*") if p.is_file())
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p,p.relative_to(out/"lifecycle").as_posix())
    with zipfile.ZipFile(archive) as z:
        require(z.testzip() is None and z.namelist()==[p.relative_to(out/"lifecycle").as_posix() for p in files]
                and all(digest(z.read(p.relative_to(out/"lifecycle").as_posix()))==sha(p) for p in files),
                "Disposable archive lifecycle retained mismatched bytes")
    return dict(status="PASS",fixture=sha(path),arithmetic=facts,native=runs,archive=sha(archive),
                support=dict(controller_start=start,controller_end=ctl.read(),wall=time.monotonic()-tick))


if __name__=="__main__":
    out = Path(sys.argv[1]).resolve()
    result = run(out)
    put(out/"CONTROLS.json",result)
    print(wire(result).decode())
