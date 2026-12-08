"""Disposable D423 SAT, ordered insertions, and actual native containment controls."""
from hashlib import sha256
from itertools import combinations_with_replacement,permutations,product
from pathlib import Path
import sys
from zipfile import ZipFile,ZIP_DEFLATED

TOOLS=Path(__file__).resolve().parent
sys.path.insert(0,str(TOOLS))
from d423_inputs import FIXTURE,RHO,base_graph,contract,induced,require,sha,sweeps,write
from d423_engine import (Meter,compile_frame,frame_run,joint_formula,pay_groups,solve,
                         source_map,stretched)
from d423_run import launch
from lcl.verify import verify_certificate

def make_fixture(arm=False):
    vertices=["p:0","p:1","p:2","x:0","x:1"]
    edges=[("p:0","p:1"),("p:1","p:2"),("p:0","x:0"),("x:0","x:1")]
    q=base_graph(vertices,edges)
    shell_names=set(vertices[:3])
    k,pieces=contract(q,shell_names)
    h=induced(q,shell_names)
    restored=[("p:0","z:0"),("z:0","z:1")] if arm else [("p:0","z:0"),("p:0","z:1")]
    original=base_graph(vertices+["z:0","z:1"],edges+restored)
    row=dict(key="fixture:port:0",Q=q,original=original,route="IJ",kind="arm" if arm else "sibling",
             deleted=["z:0","z:1"],restored=restored)
    return row,dict(H=h,K=k,parts=pieces),dict(labels={"p:0":0,"p:1":2,"p:2":1},cut=2),dict(labels={RHO:0,"x:0":2,"x:1":1})

def paired_fixture():
    q=base_graph(["L","U","a","b","c","w","z"],
                 [("L","U"),("a","L"),("a","b"),("b","c"),("w","z"),("z","L")])
    h=induced(q,{"L","U"})
    k,parts=contract(q,{"L","U"})
    target=base_graph([*q["vertices"],"j","k"],[*q["edges"],("j","a"),("k","L")])
    return q,target,dict(H=h,K=k,parts=parts),dict(labels={"L":0,"U":1},cut=1),dict(labels={RHO:0,"a":3,"b":2,"c":4,"w":1,"z":5})

def mathematical():
    meter=Meter(10_000_000)
    family=[(i,i) for i in range(4)]+[(u,v) for u,v in product(range(2),range(2,4))]
    oracle_calls=0
    for chosen in product((False,True),repeat=len(family)):
        forbids=[e for use,e in zip(chosen,family) if use]
        for k in range(3):
            for pins in product((0,1),repeat=k):
                admissible=[bits for bits in product((0,1),repeat=2) if bits[:k]==pins and
                            all(not(bits[u//2]==u%2 and bits[v//2]==v%2) for u,v in forbids)]
                sol=solve(2,forbids,pins,meter)
                require((sol is None and not admissible) or sol in admissible,"SCC disagrees with tiny exact oracle")
                oracle_calls+=1
    row,shell,h,g=make_fixture(arm=True)
    f=compile_frame(row["Q"],shell,h,g,meter)
    require(f["displacements"]==[1] and solve(1,f["clauses"],(),meter)==(1,),"Exact shifted-port positive failed")
    for order,expected in ((("z:1","z:0"),True),(("z:0","z:1"),False)):
        groups=pay_groups(row["original"],f,meter)
        _,formula=joint_formula(f,groups,(0,5),order,meter)
        feasible=formula is not None and solve(1,formula,(),meter) is not None
        require(feasible==expected,"Exact arm named ownership failure")
    q,target,shell,h,g=paired_fixture()
    f=compile_frame(q,shell,h,g,meter)
    require(solve(2,f["clauses"],(0,),meter) is not None and solve(2,f["clauses"],(1,),meter) is not None,
            "Physical two-option T1 fixture failed")
    groups=pay_groups(target,f,meter)
    oracle_cells=0
    for cuts in combinations_with_replacement(range(8),2):
        for order in permutations(("j","k")):
            _,formula=joint_formula(f,groups,cuts,order,meter)
            sol=None if formula is None else solve(2,formula,(),meter)
            good=[]
            for bits in product((0,1),repeat=2):
                qmap=source_map(f,bits)
                if verify_certificate(q,qmap)["valid"] and verify_certificate(target,stretched(qmap,cuts,order))["valid"]:
                    good.append(bits)
            require((sol is None and not good) or sol in good,"Joint fixed frame does not match literal oracle")
            oracle_cells+=1
    _,formula=joint_formula(f,groups,(3,7),("j","k"),meter)
    require(formula is not None and solve(2,formula,(0,),meter) is not None and solve(2,formula,(1,),meter) is None,
            "Target unary collision did not reject physical sign")
    require(compile_frame(q,shell,h,dict(labels={v:5-x for v,x in g["labels"].items()}),meter)["reason"] is None,
            "Valid extreme complement incorrectly rejected")
    qp=base_graph(["L","U","t0","t1","t3"],[("L","U"),("L","t3"),("t3","t0"),("L","t1")])
    k,parts=contract(qp,{"L","U"})
    g_inner={RHO:1,"t3":3,"t0":0,"t1":2}
    require(verify_certificate(k,g_inner)["valid"],"Bad nonextreme-root oracle operand")
    require(compile_frame(qp,dict(K=k,parts=parts),h,dict(labels=g_inner),meter)["reason"]=="NONEXTREME_QUOTIENT_ROOT",
            "Nonextreme quotient root accepted")
    h_edge=base_graph(["a","b"],[("a","b")])
    require(len(sweeps(h_edge,meter))==2,"Both elementary edge directions were not supplied")
    tiny=Meter(10)
    try:
        tiny.tick(11)
    except Exception as err:
        require(str(err)=="primitive cap" and tiny.count==0,"Bad denied precharge")
    else:
        raise ValueError("Precharge cap not enforced")
    return dict(exhaustive_boolean_queries=oracle_calls,exhaustive_joint_cut_queries=oracle_cells,
                displaced_positive=True,arm_names=True,nonextreme_obstruction=True,exact_pruning=True,
                elementary_edge_directions=True,no_overcharge=True,charged_support_ops=meter.count)

def native(root):
    row,_,_,_=make_fixture(arm=True)
    marked=dict(purpose=FIXTURE,rows=[row])
    records={}
    for mode in ("fixture","counter","guard","force","io","memory","tamper"):
        out=root/mode
        result=launch(marked,out,mode)
        record=result["results"][row["key"]]
        require(result["final_native"]["active_processes"]==0 and result["peak"]==1,
                "Disposable native tree failed to drain")
        local=out/record["path"]
        if mode in {"force","tamper"}:
            require(not record["authenticated"] and result["charges"]["frames"]==512,
                    "Invalid native receipt was not conservatively charged")
            if mode=="tamper":
                require("Altered D423 row identity" in (local/"stderr.txt").read_text(encoding="utf-8"),
                        "Tamper control did not exercise row hash rejection")
        else:
            require(record["authenticated"],"Missing actual native receipt")
            r=record["receipt"]
            if mode=="fixture":
                require(r["entered"]>0 and r["counts"]["I_positive"]>0 and r["counts"]["J_positive"]>0,
                        "Contained exact reconstruction fixture failed")
            if mode=="counter":
                require(r["counts"]["frame_caps"]>0,"Frame cap control failed")
            if mode in ("guard","io"):
                require(r["status"]=="PAUSED_FIXTURE","Cooperative drain failed")
            if mode=="memory":
                require(r["status"]=="MEMORY_DENIED","Hard memory denial failed")
        records[mode]=dict(authenticated=record["authenticated"],classifier=record["classifier"],
                           sha256=sha(out/"NATIVE_FINAL.json"),charge=result["charges"],actual=result["actual"])
    try:
        launch(marked,root/"fixture","fixture")
    except ValueError as exc:
        require("Fresh local path" in str(exc),"Wrong exclusive history failure")
    else:
        raise ValueError("Duplicate output run accepted")
    hashes={p.relative_to(root).as_posix():sha(p) for p in root.rglob("*") if p.is_file()}
    pack=root/"QUALIFICATION.zip"
    with ZipFile(pack,"x",ZIP_DEFLATED) as z:
        for name in sorted(hashes):
            z.write(root/name,name)
    with ZipFile(pack) as z:
        require(z.testzip() is None and {n:sha256(z.read(n)).hexdigest() for n in z.namelist()}==hashes,
                "Exact disposable archive verification failed")
    return dict(records=records,pack_sha=sha(pack),members=len(hashes),local=root.as_posix(),exclusive=True)

if __name__=="__main__":
    dest=Path(sys.argv[1]).resolve()
    dest.mkdir()
    m=mathematical()
    write(dest/"MATH.json",m)
    write(dest/"CONTROLS.json",dict(math=m,native=native(dest),status="PASS"))
