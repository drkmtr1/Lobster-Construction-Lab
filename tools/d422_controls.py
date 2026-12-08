"""D422 disposable qualification, without scientific source or original operands."""
from hashlib import sha256
from itertools import permutations,product
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

TOOLS=Path(__file__).resolve().parent
sys.path.insert(0,str(TOOLS))
from d422_inputs import FIXTURE_PURPOSE,base_graph,binding,require,sha,write
from d422_engine import (Meter,Stop,anchor_options,anchors,band_ranges,eligible_weights,host_options,
                         interval_support,mask,orientations,population_counts,search,typed_layout)
from d422_run import load,run

def path(names):
    return base_graph(names,zip(names,names[1:]))

def chosen_fixture():
    names=("s:0","s:1","s:2","s:3")
    edges=list(zip(names,names[1:]))
    qt=base_graph(names,edges)
    original=base_graph([*names,"leaf:X","leaf:Y"],[*edges,("s:2","leaf:X"),("s:2","leaf:Y")])
    log=binding(original,("leaf:X","leaf:Y"))
    p=dict(types=[2,2,2],family="one",attempt=0,path=list(names[:3]))
    c=dict(A=0,B=0,C=3,j=0,W=[1,2])
    return dict(purpose=FIXTURE_PURPOSE,key="control:case:0",original=original,
                log=log,lane="V",jobs=[dict(pattern=p,cell=c)])

def mathematics():
    m=Meter(100_000,20_000_000)
    q=path(list("abcdef"))
    typed=[2,1,1,1,1]
    layout=typed_layout(q,typed,m)
    exact=[]
    for values in product(range(3),repeat=6):
        mapping=dict(zip(q["vertices"],values))
        if all(abs(mapping[u]-mapping[v])==t for (u,v),t in zip(q["edges"],typed)):
            exact.append(mapping)
    actual=list(orientations(layout["V"],layout["middle"],mask(range(7)),m))
    key=lambda d:tuple(d[v] for v in q["vertices"])
    require({key(a) for _,a in actual}=={key(a) for a in exact} and len(actual)==8,
            "Corrected forest disagrees with literal independent tiny oracle")
    totals={}
    for row in exact:
        n=sum(x==0 for x in row.values())
        totals[n]=totals.get(n,0)+1
    require(population_counts(layout["V"],m)==totals and sum(population_counts(layout["U"],m).values())==2,
            "Actual component population DP")
    require(not population_counts(layout["V"],m,{"c":0},layout["middle"]),"Contradictory middle pin accepted")
    q0=path(list("abcd"))
    l0=typed_layout(q0,[0,2,1],m)
    require(not population_counts(l0["V"],m,{"a":0,"b":2},l0["middle"]),"Contradictory zero-fiber pin accepted")
    try:
        Meter(99,1).tick(2)
    except Stop:
        pass
    else:
        raise ValueError("Primitive precharge failed")
    fixture=chosen_fixture()
    d,cell=fixture["log"],fixture["jobs"][0]["cell"]
    q=d["Q"]
    domain={v:15 for v in q["vertices"]}
    found={tuple(z[v] for v in q["vertices"]) for a in anchors(q,m)
           for z in search(q,domain,[{v:1<<i for v,i in a.items()}],m)}
    oracle={r for r in permutations(range(4)) if {abs(r[i]-r[i+1]) for i in range(3)}=={1,2,3}}
    require(found==oracle,"Anchored old graceful enumeration differs from tiny independent oracle")

    path_q=path(list("abcd"))
    types=[2,0,2]
    w={0:{1},1:set(),2:{2,3}}
    band,size=band_ranges(dict(a=2,b=0,c=0,d=2),4)
    require(size==[2,0,2] and interval_support(path_q,band,types,w,m) and not list(anchors(path_q,m,types=types,weights=w)),
            "Interval support versus disjoint top-two obstruction")
    distinct=base_graph([*q["vertices"],"leaf:X","leaf:Y"],
                       [*q["edges"],["s:1","leaf:X"],["s:2","leaf:Y"]])
    named=binding(distinct,("leaf:X","leaf:Y"))
    st=[2,1,1]
    cell=dict(A=0,B=2,C=1,j=0,W=[1,4])
    support=eligible_weights(cell,3)
    require(support[1]=={1,2} and support[2]=={3},"Old second maximum forced to type 2")
    bands,_=band_ranges({"s:0":0,"s:1":2,"s:2":1,"s:3":2},4)
    dom={v:mask(r) for v,r in bands.items()}
    plans=anchor_options(q,st,support,dom,host_options(named,(1,2),cell["W"],dom,m),m)
    require(any(a=={"s:0":0,"s:1":3,"s:2":1} for a,_ in plans),"Legitimate second-largest type-1 anchor lost")
    return dict(mixed_height_maps=len(actual),uniform=2,graceful_path=len(oracle),counter=True,
                contradictory_pins=True,shared_endpoint=True,marks_and_type_one_anchor=True,charges=m.counts())

def native(root):
    row=chosen_fixture()
    outcomes={}
    for mode,lane in (("fixture","V"),("fixture","U"),("fixture","baseline"),("counter","baseline"),
                      ("guard","V"),("force","V"),("io","V"),("memory","V"),("tamper","V")):
        local=row|dict(lane=lane)
        note=f"{mode}-{lane}"
        if lane=="baseline":
            local=local|dict(jobs=[dict(pattern=None,cell=None)])
        out=root/note
        result=run(dict(purpose=FIXTURE_PURPOSE),[local],out,mode)
        rec=result["groups"][row["key"]]
        require(result["final_native"]["active_processes"]==0 and result["peak"]==1,
                "Disposable native tree did not drain")
        data=None
        if mode in {"force","tamper"}:
            require(not rec["sealed"] and rec["counts"]["ranks"]>0,"Failed worker not conservatively charged")
            if mode=="tamper":
                stderr=(out/rec["relative_group"]/"stderr.txt").read_text(encoding="utf-8")
                require("Altered D422 input row" in stderr,"Altered row fixture did not exercise identity rejection")
        else:
            require(rec["sealed"],"Expected valid native receipt")
            if mode in {"guard","io"}:
                require(rec["classification"]=="PAUSED_FIXTURE","Cooperative path not exercised")
            elif mode=="memory":
                require(rec["classification"]=="MEMORY_DENIED","Hard commitment path not exercised")
            else:
                item=rec["results"][0]
                data=load(out/rec["relative_group"]/item["file"])
                if mode=="counter":
                    require(data["counts"]["ranks"]==2 and "rank assignment cap" in data["source_scope"],
                            "Native rank precharge fixture failed")
                else:
                    require(data["recon"]["POSITIVE"]>0 and data["restore_scope"]=="COMPLETE",
                            "Exact contained disposable reconstruction failed")
        outcomes[note]=dict(sealed=rec["sealed"],classification=rec["classification"],counts=rec["counts"],
                            final_sha=rec.get("final_sha"),total=result["observed"],
                            positive=None if data is None else data["recon"].get("POSITIVE",0),
                            record_sha=sha(out/"NATIVE_FINAL.json"))
    try:
        run({},[row],root/"fixture-V","fixture")
    except ValueError as err:
        require("fresh local custody" in str(err),"Wrong exclusive path regression")
    else:
        raise ValueError("Duplicate fixture launch accepted")
    originals={p.relative_to(root).as_posix():sha(p) for p in root.rglob("*.json")}
    pack=root/"QUALIFICATION.zip"
    with ZipFile(pack,"x",ZIP_DEFLATED) as z:
        for name in sorted(originals):
            z.write(root/name,name)
    with ZipFile(pack) as z:
        require(z.testzip() is None and {n:sha256(z.read(n)).hexdigest() for n in z.namelist()}==originals,
                "Archived disposable records disagree")
    return dict(outcomes=outcomes,native_lifecycle=True,exclusive_path=True,archive_sha=sha(pack),
                archived=len(originals),local_root=str(root))

if __name__=="__main__":
    dest=Path(sys.argv[1]).resolve()
    dest.mkdir()
    math=mathematics()
    write(dest/"MATH.json",math)
    data=native(dest)
    write(dest/"CONTROLS.json",dict(math=math,native=data,status="PASS"))
