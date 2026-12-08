"""Only fixed D420 controls and a disposable contained map lifecycle."""
from base64 import b64decode
import gzip
from itertools import accumulate
import json
from pathlib import Path
import sys
from urllib.parse import unquote
from zipfile import ZipFile

tools=Path(__file__).resolve().parent
sys.path[:0]=[str(tools),str(tools.parent)]
from a7_cps_r05_verify import Layout, canonical
from d420_engine import compare
from d420_inputs import DOC, FIXTURE, ROOT, Limit, Meter, digest, put, read, require, reservations, targets
from d420_run import launch, slug
from d420_row_verifier import classify, materialize
from lcl.model import graph_digest
from lcl.verify import verify_certificate


def control(graph,labels,cuts,hosts,kind,scales=()):
    verdict=classify(graph,labels,cuts,hosts)
    require(verdict["category"]==kind,"Exact fixed mathematical control failed")
    for t,want in scales:
        original,values=materialize(graph,labels,cuts,hosts,t)
        check=verify_certificate(original,values,graph_digest(original))
        require(check["valid"]==want,"Original checker disagreed on supplied fixed materialization")
    return dict(category=kind,gaps=cuts,hosts=hosts,spans=verdict["span_indices"],
                digest=graph_digest(graph),scales=scales)


def r05():
    prior=DOC.parent/"A7_CPS_R05_RETAINED_EVIDENCE"
    c=read(prior/"CUSTODY.json")
    package=ROOT/c["local_archive"]
    require(digest(package.read_bytes())==c["sha256"],"R05 package changed")
    with ZipFile(package) as z:
        p=z.read("certificates.json")
    require(digest(p)==read(prior/"DOMAINS.json")["manifest"]["certificates.json"]["sha256"],
            "R05 template evidence changed")
    ref="4698c7830eb8b0bf259f4acca95c2a48479a035e51793ea5566dccf95f451276"
    row=json.loads(p)["templates"][ref]
    require(canonical(row["template"])==ref,"R05 normalized template changed")
    layout=Layout(row["core"],row["template"])
    widths=[1,1,1,0,0,0,0,1,0,1,1,1,0] # A=0, B=1, z=y=0.
    starts=list(accumulate(widths,initial=0))
    labels={v:starts[j] for v,j in layout.core_slots.items()}
    edges=list(row["core"]["edges"])
    for slot in (7,9):
        name=f"retained:{slot}"
        labels[name]=starts[slot]
        edges.append([layout.slots[slot]["host"],name])
    original=dict(vertices=list(labels),edges=edges)
    require(verify_certificate(original,labels,graph_digest(original))["valid"],"R05 boundary source failed")
    return control(original,labels,(3,3),("s:0","b:2:1"),"F-only",((1,True),(2,False)))


def mathematics(out):
    a={"vertices":["L","H"],"edges":[["L","H"]]}
    f={"L":0,"H":1}
    cases={"opposite":control(a,f,(1,1),("H","L"),"NONE"),
           "opposite_reflected":control(a,f,(1,1),("L","H"),"NONE"),
           "doubled":control(a,f,(1,1,1),("H","L","H"),"P",((0,True),(1,True),(2,True))),
           "R05":r05()}
    star=dict(vertices=list("0123"),edges=[["0",str(i)] for i in range(1,4)])
    labels={v:int(v) for v in star["vertices"]}
    cases["star"]=control(star,labels,(1,2,3),("3","2","1"),"R-not-P",((1,True),(2,True),(4,True)))
    cases["scalar_failure"]=control(star,labels,(1,2,3),("2","3","1"),"NONE")
    reversal=dict(vertices=list("01234567"),edges=[["0",str(i)] for i in (1,2,4,5,6,7)]+[["3","6"]])
    cases["strict_inversion"]=control(reversal,{v:int(v) for v in reversal["vertices"]},
                    (5,5),("2","0"),"F-only",((1,True),(2,False)))
    try:
        classify(a,f,(True,1),("L","H"))
    except ValueError:
        cases["boolean_rejected"]=True
    else:
        raise ValueError("Boolean cut accepted")
    base=graph_digest(star)
    wrong,wrong_values=materialize(star,labels,(1,2,3),("3","2","1"),1)
    require(not verify_certificate(wrong,wrong_values,base)["valid"],"False caller original accepted")
    caps=dict(gaps=0,assignments=1,checks=1,operations=10000)
    m=Meter(caps,out/"nowhere")
    try:
        m("gaps")
    except Limit:
        require(m.count["gaps"]==0,"Precharge consumed the denied event")
    else:
        raise ValueError("Precharge failed to stop")
    return cases


def native(out):
    retained=read(DOC/"FROZEN.json")
    expected=[r["key"] for r in retained["roles"]]
    scalars=[slug(k) for k in expected]
    require(len({s.casefold() for s in scalars})==430 and
            all(unquote(s)==k and not set(s).intersection("\\/:*?\"<>|") for k,s in zip(expected,scalars,strict=True)),
            "Native role path regression")
    key="literal:b:1:0:map:00"
    graph=dict(vertices=list("acbd"),edges=[["a","c"],["c","b"],["b","d"]],spine=list("acbd"))
    labels=dict(a=0,c=3,b=1,d=2)
    row=dict(key=key,graph=graph,graph_digest=graph_digest(graph),labels=labels,
             hosts=list("abcd"),targets=targets(graph,"a","d",list("abcd")))
    capsule=out/"FIXTURE.json"
    put(capsule,dict(purpose=FIXTURE,roles=[row]))
    results={}
    for mode,guards in (("lifecycle",{}),("memory",{}),("guard",{"job_wall":0.2}),
                        ("io",{"job_write":64*1024}),("force",{})):
        done=launch(capsule,out/mode,mode=mode,fixture_guards=guards)
        require(done["within_allocation"] and done["native_job"]["active_processes"]==0,"Native fixture failed")
        lease=out/mode/slug(key)
        require(lease.is_dir() and (lease/"NATIVE.json").is_file(),"Literal colon-bearing role did not drain")
        receipt=done["completed"].get(key,{})
        if mode=="lifecycle":
            limits,_,_=reservations({"roles":[row]})
            require(receipt["status"]=="COMPLETE" and receipt["counts"]["assignments"]==limits[key]["assignments"]
                    and done["counters"]==receipt["counts"],"Native counter carry/scope failed")
            raw=(lease/"TARGETS.jsonl.gz").read_bytes()
            require(receipt["raw_sha256"]==digest(raw) and
                    len(gzip.decompress(raw).splitlines())==len(row["targets"]),"Fixture tape seal mismatch")
        elif mode=="memory":
            require(receipt["status"]=="MEMORY_DENIED","Memory denial did not execute")
        elif mode=="force":
            require(done["native"][key]["killed"],"Controlled interruption did not execute")
        else:
            require(receipt["status"]=="INCOMPLETE","Controlled I/O or wall guard failed")
        results[mode]=dict(record=digest((out/mode/"NATIVE.json").read_bytes()),physical=done["physical"],
                           elapsed=done["elapsed"],key=key,encoded=slug(key))
    try:
        launch(capsule,out/"lifecycle",mode="lifecycle")
    except ValueError as err:
        require("Fresh" in str(err),"Wrong exclusive-output test failure")
    else:
        raise ValueError("Reissued fixture output")
    return dict(results=results,path_components=len(expected))


if __name__=="__main__":
    root=Path(sys.argv[1]).resolve()
    require(root.is_relative_to(ROOT/"runs"),"Disposable capsule outside local custody")
    root.mkdir()
    print(put(root/"CONTROLS.json",dict(math=mathematics(root),native=native(root),science_jobs=0)))
