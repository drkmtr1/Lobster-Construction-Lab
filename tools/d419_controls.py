"""Executed D419 fixed arithmetic, literal palette and native lifecycle fixtures."""
import argparse
from collections import Counter
from itertools import accumulate
import json
from pathlib import Path
import sys
from urllib.parse import unquote
from zipfile import ZipFile

tools = Path(__file__).resolve().parent
sys.path[:0] = [str(tools),str(tools.parent)]
from a7_cps_r05_verify import Layout, canonical
from d419_growth import growth, local_programs, pair_projections, precedence_order, visible
from d419_inputs import DOC, FIXTURE, Limit, Meter, PER_ROLE, ROOT, digest, freeze, named_core, put, require, role
from d419_run import launch, phase_key
from lcl.model import build_graph, graph_digest
from lcl.verify import verify_certificate


def materialize(layout,widths):
    start=list(accumulate(widths,initial=0))
    labels={v:start[p] for v,p in layout.core_slots.items()}
    edges=list(layout.core["edges"])
    for j in sorted(layout.leaves):
        for offset in range(widths[j]):
            name=f"r05:{j}:{offset}"
            edges.append([layout.slots[j]["host"],name])
            labels[name]=start[j]+offset
    return dict(vertices=list(labels),edges=edges),labels


def exact(graph,labels,expected=None):
    return verify_certificate(graph,labels,expected or graph_digest(graph))["valid"]


def r05_boundary():
    directory=DOC.parent/"A7_CPS_R05_RETAINED_EVIDENCE"
    receipt=json.loads((directory/"CUSTODY.json").read_bytes())
    archive=(ROOT/receipt["local_archive"]).read_bytes()
    require(digest(archive)==receipt["sha256"],"Changed R05 portable original")
    import io
    with ZipFile(io.BytesIO(archive)) as z:
        payload=z.read("certificates.json")
    domains=json.loads((directory/"DOMAINS.json").read_bytes())
    require(digest(payload)==domains["manifest"]["certificates.json"]["sha256"],"Changed certificate operand")
    key="4698c7830eb8b0bf259f4acca95c2a48479a035e51793ea5566dccf95f451276"
    r=json.loads(payload)["templates"][key]
    require(canonical(r["template"])==key,"Changed actual Job 12 literal frame")
    layout=Layout(r["core"],r["template"])
    cases=[
        ((0,0,0,0),True),((1,0,0,0),True),((0,1,0,0),True),((1,1,0,0),True),
        ((0,0,0,1),True),((1,0,0,1),False),((0,1,0,1),False),((1,1,0,1),True),
        ((1,2,1,0),True),((2,2,1,1),True),((1,2,1,1),False),
    ]
    rows=[]
    for (a,b,y,z),valid in cases:
        widths=[1,1,1,0,0,a,z,b,0,1,1,1,y]
        g,f=materialize(layout,widths)
        require(exact(g,f)==valid,"Wrong zero-width or active coupling")
        rows.append(dict(case=[a,b,y,z],valid=valid,digest=graph_digest(g)))
    g,f=materialize(layout,[1,1,1,0,0,1,1,1,0,1,1,1,1])
    bad=g|{"edges":[["s:2",v] if u=="s:0" and v=="r05:5:0" else [u,v] for u,v in g["edges"]]}
    require(graph_digest(bad)!=graph_digest(g) and not exact(bad,f,graph_digest(g)),"False original survived")
    failed=f|{"s:0":f["s:1"]}
    require(not exact(g,failed),"Duplicate vertex label survived")
    return rows


def mathematics(output):
    counts=Counter()
    def count(event,n=1):
        counts[event]+=n
    # A fixed primitive interior cycle on the actual P4 and a strict pinned-port contrast.
    long= dict(vertices=list("0123"),edges=[["0","3"],["1","2"],["1","3"]],spine=["0","3","1","2"])
    labels={v:int(v) for v in long["vertices"]}
    result=growth(long,labels,["0","3"],count)
    require(any(row["gaps"]==(1,2,3) and visible(row,"L2") for row in result["options"][0]),
            "Missing primitive length-three cycle")
    require(not list(pair_projections(4,(0,3),0,(4,),1,(0,),count)), "Opposite exterior pair accepted")
    require(list(pair_projections(4,(0,3),0,(1,2,3),1,(0,),count)), "Primitive cycle failed pinned port")
    require(not list(pair_projections(2,(0,1),0,(1,),1,(1,),count)), "Incompatible primitive central pair")
    require(list(pair_projections(2,(0,1),0,(1,),1,(1,1),count)), "Coincident nonprimitive gluing lost")
    require(precedence_order(["a","b","c"],[("a","b"),("b","c"),("c","a")],lambda _:0) is None,
            "Cyclic shared-gap orders accepted")
    pinned=ROOT/"evidence/validation/D284_DORMANT_BANKS/release-002/fixed-001/NAMED_CERTIFICATES.json"
    record=json.loads(pinned.read_bytes())["fixed-split"]
    q=build_graph([[3,3,3]])
    target=build_graph([[5,5,5]])
    base,after=record["base"][0],record["expanded"][0]
    require(exact(q,base["labels"],base["digest"]) and exact(target,after["labels"],after["digest"]),
            "Retained D284 fixture identity or spectrum drift")
    edge_ranks=sorted((tuple(sorted(base["labels"][u] for u in e)) for e in q["edges"]),key=lambda t:t[1]-t[0])
    names=("b:0:0","b:0:1","b:0:2")
    for name,want in zip(names,((4,11),(5,10),(6,6)),strict=True):
        rows=local_programs(edge_ranks,base["labels"][name],count)
        require(any(r["gaps"]==want and visible(r,"L1") for r in rows),"Fixed D284 direction dropped")
    support_rows=r05_boundary()
    meter=Meter(PER_ROLE|{"dfs":0},output/"none")
    try:
        meter("dfs")
    except Limit:
        require(not meter.count["dfs"],"Stop occurred after entering candidate")
    else:
        raise ValueError("Node precharge failure")
    return dict(fixed_r05=support_rows,r05_false_original_rejected=True,r05_bad_palette_rejected=True,
                D284_sha256=digest(pinned.read_bytes()),long_cycle=[1,2,3],pinned_port=0,cyclic_order_rejected=True,
                coincident_control=True,precharge=True,support_event_counts=counts)


def native(output):
    names={}
    for row in freeze()["roles"]:
        for phase in ("source","growth"):
            literal=row["key"]
            slug=phase_key(literal,phase)
            require(unquote(slug.removesuffix("-"+phase))==literal and
                    not set(slug).intersection("\\/:*?\"<>|") and slug.casefold() not in names and
                    not slug.endswith((".", " ")),"Role alias or unsafe native component")
            names[slug.casefold()]=literal
    require(len(names)==138,"Missing role/phase path controls")
    g=named_core(3,{})
    key="fixture-at-b:1:0"
    row=role(key,g,["0","1","2"],[])
    scope=output/"DISPOSABLE.json"
    put(scope,dict(purpose=FIXTURE,roles=[row]))
    controls={}
    for mode,guards in (("lifecycle",{}),("memory",{}),("guard",{"job_wall":0.2}),
                        ("force",{}),("io",{"job_write":64*1024})):
        result=launch(scope,output/mode,mode=mode,fixture_guards=guards)
        require(result["within_allocation"] and result["shared_job"]["active_processes"]==0,"Undrained Job fixture")
        source=result["source"].get(key,{})
        # Reproduce the WinError path error through the same native lease path.
        require(":" not in phase_key(key,"source") and
                (output/mode/phase_key(key,"source")/"NATIVE.json").is_file(),"Unsafe role path")
        if mode=="lifecycle":
            require(key in result["growth"] and not result["lost"],"Incomplete isolated lifecycle")
        elif mode=="memory":
            require(source["status"]=="MEMORY_DENIED","No native memory denial")
        elif mode=="force":
            require(result["native"][phase_key(key,"source")]["killed"],"Native force guard did not execute")
        else:
            require(source["status"]=="INCOMPLETE","Expected native guard did not stop")
        controls[mode]=dict(native_sha256=digest((output/mode/"NATIVE.json").read_bytes()),
                            isolated_read=result["physical"]["read"],isolated_write=result["physical"]["write"],
                            cpu=result["physical"]["cpu"],elapsed=result["elapsed"],drained=True,
                            literal_role=key,safe_directory=phase_key(key,"source"))
    try:
        launch(scope,output/"lifecycle",mode="lifecycle")
    except ValueError as exc:
        require("Exclusive" in str(exc),"Wrong fresh-output guard")
    else:
        raise ValueError("Duplicate output was not rejected")
    return controls|{"issued_safe_components":len(names)}


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("local_output",type=Path)
    args=ap.parse_args()
    out=args.local_output.resolve()
    require(out.is_relative_to(ROOT/"runs"),"Disposable outputs must remain local")
    out.mkdir()
    print(put(out/"CONTROLS.json",dict(math=mathematics(out),native=native(out),science_jobs=0)))
