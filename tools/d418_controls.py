"""Fixed arithmetic, private CPS receipt checks, and isolated native qualification."""
from collections import Counter
import json
from pathlib import Path
import sqlite3
import sys
import time
import zipfile

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]

from d403_run import Controller, sha
from d418_inputs import (FIXTURE, PER_JOB, ROOT, digest, graph_digest, h_data, induced, neighborhoods,
                         put, read, require, role, verify_certificate, wire)
from d418_port import Limit, Meter, Source, borrow, direct_lift, specs
from d418_run import launch


def graph(vertices,edges,spine):
    return dict(vertices=vertices,edges=edges,spine=spine)


def attach(g, new_edges):
    extra=list(dict.fromkeys(v for e in new_edges for v in e if v not in g["vertices"]))
    return graph(g["vertices"]+extra,g["edges"]+new_edges,g["spine"])


def borrow_scope(tail_one):
    size,host=(3,"2") if tail_one else (8,"2")
    vertices=[str(i) for i in range(size)]
    edges=[("0",str(i)) for i in range(1,size) if tail_one or i!=3]
    if not tail_one:
        edges.append(("3","6"))
    Q2=graph(vertices,edges,["0"])
    Q1=attach(Q2,[("0","y")])
    T=attach(Q1,[(host,"z")])
    marks=["0","2"] if tail_one else ["2","0","6"]
    labels={v:int(v) for v in vertices}|{"y":size}
    M=max(labels[v] for v in marks)
    item=dict(key="A-fixture",case="A",Q1=Q1,Q1_digest=graph_digest(Q1),original_digest=graph_digest(T),
              labels=labels,z="z",y="y",zero="0",marked=marks,M=M,tail=size-M,
              prior_lift=dict(positive_cuts=[]),occurrences=[["disposable","A",0]])
    return item,T


def paired_scope():
    H=graph(["A","B","C"],[("A","C"),("C","B")],["A","C","B"])
    core=h_data(H)
    Q=attach(H,[("A","A1"),("A","A2"),("B","B1"),("C","C1")])
    T=attach(Q,[("C","z"),("A","y")])
    return role("B-fixture","B","separate",T,"H",core,("z","y")),core,T


def arm_scope():
    H=graph(["A"],[],["A"])
    core=h_data(H)
    T=attach(H,[("A","B"),("A","C"),("A","u"),("u","z")])
    return role("arm-fixture","arm","arm",T,"armH",core,("z","u")),core,T


def arithmetic(out):
    meter=Meter(PER_JOB,out/"never-pause")
    answer={}
    for one in (False,True):
        item,T=borrow_scope(one)
        Q1=item["Q1"]
        original_scores=[direct_lift(Q1,item["labels"],specs(T,Q1,("z",)),(c,),("z",))[0]
                         for c in range(len(Q1["vertices"])+1)]
        require("+" not in original_scores,"Failed-unit control is not actually blocked")
        pruned=borrow(item,T,meter)
        literal=borrow(item,T,meter,prune=False)
        require(pruned["positives"]==literal["positives"],"Exact pruning changed the fixed pair control")
        if one:
            chosen=next(r for r in pruned["positives"] if r["cuts"]==(0,1) and r["order"]==("z","y"))
            require(any(f["last"]=="z" and f["graceful"] and not f["supplied_map"] for f in chosen["factors"]),
                    "Tail-one prepend should have a different intermediate")
        else:
            chosen=next(r for r in pruned["positives"] if r["cuts"]==(5,5) and r["order"]==("z","y"))
            require(chosen["inversions"]==[3] and not any(f["graceful"] for f in chosen["factors"]),
                    "Both true simultaneous-only inversions/factors were not checked")
            bad=dict(item,labels=item["labels"]|{"y":2,"2":8})
            try:
                borrow(bad,T,meter)
            except ValueError:
                pass
            else:
                raise ValueError("Invalid source high owner accepted")
        answer[f"tail_{item['tail']}"]=dict(pruned=pruned["tape"],unpruned=literal["tape"],receipt=chosen)
    row,core,T=paired_scope()
    model=Source(row,core,(0,2,6))
    f=dict(A=0,B=2,C=6,A1=1,A2=5,B1=4,C1=3)
    g=dict(A=0,B=2,C=6,A1=3,A2=5,B1=1,C1=4)
    require(all(verify_certificate(row["q"],x,row["q_digest"])["valid"] for x in (f,g)), "Fixed source maps")
    require(direct_lift(row["q"],f,row["new_edges"],(2,7),("z","y"))[0]=="+"
            and direct_lift(row["q"],g,row["new_edges"],(2,7),("z","y"))[0]=="C","Exact same-mark contrast")
    status,plan=model.prep(T,(2,7),("z","y"))
    require(status=="ELIGIBLE","Positive dual cell rejected")
    solved=model.solve(plan,meter)
    require(solved["status"]=="POSITIVE","Exact dual recurrence lost fixed positive")
    require(model.solve(plan,meter,cap=0)["status"]=="INCOMPLETE","Placement precharge missed zero cap")
    source=row["q"]
    swapped=dict(source,edges=[*source["edges"][:-1],("B","C1")])
    require(not verify_certificate(swapped,solved["labels"],row["q_digest"])["valid"],"False incidence accepted")
    require(Source(row,core,(0,4,2)).status=="CORE_COLLISION","Core collision canary failed")
    require(Source(row,core,(0,1,6)).status=="SOURCE_PARITY","Odd source frame canary failed")
    require(model.prep(T,(2,7),("y","z"))[0]=="TARGET_TAIL_OWNER","Wrong new tail owner accepted")
    require(model.prep(T,(0,7),("z","y"))[0]=="TARGET_PREPEND","Nonadjacent leaf extremes accepted")
    arm,arm_core,arm_T=arm_scope()
    a=Source(arm,arm_core,(0,))
    status,plan=a.prep(arm_T,(0,3),("z","u"))
    require(status=="ELIGIBLE" and a.solve(plan,meter)["status"]=="POSITIVE","Terminal arm lost its inner edge")
    star=graph(["A","B","C","D"],[("A","B"),("A","C"),("A","D")],["B","A","C"])
    k=h_data(star)
    old=attach(star,[("B","B1"),("B","B2"),("B","B3"),("C","C1"),("D","D1")])
    target=attach(old,[("D","y"),("D","z")])
    rejected=role("reject","reject","siblings",target,"H",k,("z","y"))
    model=Source(rejected,k,(7,1,3,0))
    require(model.prep()[0]=="ELIGIBLE" and model.prep(target,(1,9),("z","y"))[0] in ("EMPTY_RESOURCE","HOST_CAPACITY"),
            "Dual-only palette rejection canary failed")
    return dict(answer,same_mark_dual=True,false_incidence=True,source_parity=True,core_collision=True,
                tail_owner=True,leaf_prepend=True,arm_inner=True,old_new_resource_rejection=True,t0=True)


def cps_controls():
    base=ROOT/"evidence/validation/A7_CPS_RETAINED_EVIDENCE"
    custody=read(base/"CUSTODY.json")
    entry=next(v for v in custody["local_files"] if v["path"].endswith("/index.sqlite"))
    cfg="423d93ac3581b20f86a21eb6fc097df1c3b8da91bf9cf2a95a322ad63123684c"
    index=ROOT/entry["path"]
    require(sha(index)==entry["sha256"]==cfg and entry["schema"]==2,"CPS exact schema-2 hash required before open")
    out=[]
    with sqlite3.connect(index.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        db.row_factory=sqlite3.Row
        for case,job,line,relation,depth in ((126,113,746,"explicit_final",0),(11,220,2,"explicit_final",0),
                                             (63,38,6689,"explicit_final",0),(11,220,80,"derivation",4)):
            rows=db.execute("""SELECT v.*, gs.named_graph AS sg, gt.named_graph AS tg
                FROM lift_steps v JOIN graphs gs ON gs.id=v.source_graph JOIN graphs gt ON gt.id=v.target_graph
                WHERE v.job=? AND v.line=? AND v.relation=? AND v.depth=?""",(job,line,relation,depth)).fetchall()
            require(len(rows)==1 and rows[0]["case_id"]==case,"CPS locator or original identity changed")
            r=rows[0]
            source,target,old,new,features=map(json.loads,[r["sg"],r["tg"],r["source_labels"],r["target_labels"],r["features"]])
            require(verify_certificate(source,old)["valid"] and verify_certificate(target,new)["valid"],
                    "CPS actual bound palettes failed")
            order=sorted(set(new)-set(old),key=new.__getitem__)
            cuts=tuple(new[u]-i for i,u in enumerate(order))
            real_edges=specs(target,source,order)
            require({tuple(sorted(x)) for x in source["edges"]}==
                    {tuple(sorted(e)) for e in target["edges"] if not set(order).intersection(e)},
                    "CPS induced actual source changed")
            status,lift,inversions=direct_lift(source,old,real_edges,cuts,order)
            require(status=="+" and lift==new,"CPS named restored coordinates did not reproduce")
            hits=[abs(new[x]-new[y]) for x,y in real_edges]
            ports={v for e in real_edges for v in e if v in old}
            marks={v for v,row in neighborhoods(source).items() if len(row)>1}|ports
            M=max(old[v] for v in marks)
            if case==126:
                require((len(old),cuts,[old[v] for v in ports],hits,M)==(18,(10,),[11],[2],16)
                        and r["provenance"]=="constructive_source_first_reported","CPS126 scope")
                tail={v for v,x in old.items() if x>M}
                for graph0,lab in ((source,old),(target,new)):
                    # The accepted CPS literal graph may omit an optional spine witness.
                    clipped=dict(vertices=[v for v in graph0["vertices"] if v not in tail],
                                 edges=[e for e in graph0["edges"] if not tail.intersection(e)])
                    if "spine" in graph0:
                        clipped["spine"]=[v for v in graph0["spine"] if v not in tail]
                    require(verify_certificate(clipped,{v:x for v,x in lab.items() if v not in tail})["valid"],
                            "Literal T1 peeled CPS graph failed")
            elif line==2:
                require([new[u] for u in order]==[6,17] and r["provenance"]=="solver_source_first_reported","CPS11 scope")
            elif case==63:
                require(cuts==(9,14) and sorted(hits)==[5,11] and len(ports)==2
                        and features["source_provenance"]=="prior_chain_output","CPS63 scope")
            else:
                require(cuts==(5,6) and [new[u] for u in order]==[5,7] and 4 in inversions,"CPS strict 20 scope")
            out.append(dict(case=case,job=job,line=line,relation=relation,depth=depth,status="PASS",
                            retained_record_sha256=digest(wire([r["source_graph"],r["target_graph"],old,new,features]))))
    return dict(verified_index_sha256=cfg,controls=out)


def disposable():
    br,T=borrow_scope(False)
    row,core,target=paired_scope()
    return dict(purpose=FIXTURE,originals={"A":dict(graph=T,digest=graph_digest(T)),
                                         "B":dict(graph=target,digest=graph_digest(target))},
                marked={"H":core},banks={"H":core},borrowed=[br],paired=[row],direct=[],existing={})


def run(out):
    out.mkdir()
    ctl=Controller()
    start,tick=ctl.read(),time.monotonic()
    path=out/"FROZEN.json"
    put(path,disposable())
    math=arithmetic(out)
    cps=cps_controls()
    modes={}
    for mode,guards in (("lifecycle",None),("guard",{"job_wall":.5}),("force",None),
                        ("memory",None),("io",{"job_write":32768})):
        folder=out/mode
        result=launch(path,folder,mode=mode,fixture_guards=guards)
        require(result["within_allocation"] and result["worker_account"]["active_processes"]==0,"Fixture native stop")
        lease=result["roles"]["H"]
        if mode=="force":
            require(lease["killed"] and "H" in result["missing"],"Forced disposable interruption missing")
        else:
            record=read(folder/"H/RECEIPT.json")
            expected={"lifecycle":"COMPLETE","memory":"MEMORY_DENIED","guard":"INCOMPLETE","io":"INCOMPLETE"}
            require(record["status"]==expected[mode],f"Unsealed fixture {mode}")
        if mode=="lifecycle":
            require(read(folder/"A-fixture/RECEIPT.json")["positives"] and
                    read(folder/"B-fixture/RECEIPT.json")["dispositions"],"Two-branch native lifecycle missing")
        if mode=="io":
            require(lease["measured"]["write_bytes"]>=32768,"I/O guard not exercised")
        modes[mode]=dict(native=sha(folder/"NATIVE.json"),readback=result["worker_account"],
                         receipts=result["receipts"],elapsed=result["elapsed"])
    folder=out/"lifecycle"
    archive=out/"DISPOSABLE.zip"
    payloads=sorted(p for p in folder.rglob("*") if p.is_file())
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for p in payloads: z.write(p,p.relative_to(folder).as_posix())
    with zipfile.ZipFile(archive) as z:
        require(z.testzip() is None and all(digest(z.read(p.relative_to(folder).as_posix()))==sha(p) for p in payloads),
                "Disposable archive hash mismatch")
    return dict(status="PASS",arithmetic=math,cps=cps,native=modes,archive_sha256=sha(archive),
                disposable_entries=len(payloads),support=dict(start=start,end=ctl.read(),wall=time.monotonic()-tick))


if __name__=="__main__":
    out=Path(sys.argv[1]).resolve()
    result=run(out)
    put(out/"CONTROLS.json",result)
    print("D418 disposable controls PASS, including four hash-bound CPS rows.")
