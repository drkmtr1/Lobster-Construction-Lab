"""Exact D426 disposable proof and native lifecycle controls."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED,ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d426_engine import (AssignmentMeter,Meter,anchor,compare,edge_model,rank_menu,signed_release,spectral_menu,weights_for)
from d426_inputs import FIXTURE,base_graph,encode,require,sha,write
from d426_run import launch


def row_and_source(names,old,added,restored,values,key):
    q=base_graph(names,old)
    t=base_graph([*names,*added],[*old,*restored])
    f=dict(zip(names,values))
    source=dict(labels=f,digest=sha256(encode(f)).hexdigest(),provenance={"method":"fixed disposable literal"})
    return dict(key=key,Q=q,original=t,deleted=sorted(added),restored=[list(x) for x in restored],reused=[source]),source


def path_fixture():
    names=[f"v{i}" for i in range(7)]
    return row_and_source(names,list(zip(names,names[1:])),["v7"],[("v6","v7")],
                          [1,5,0,6,3,2,4],"proof:adverse:07")


def inversion_fixture():
    names=[str(i) for i in range(8)]
    return row_and_source(names,[("0",v) for v in names[1:] if v!="3"]+[("3","6")],
                          ["y","z"],[("0","y"),("2","z")],range(8),"proof:old:inversion")


def tiny_arm():
    return row_and_source(["a","b","c"],[("a","b"),("b","c")],["d","e"],
                          [("c","d"),("d","e")],[0,2,1],"proof:tiny:arm")


def sign_oracle(model,weights):
    """Literal sign oracle with its own actual traversal and no mask/leaf reduction."""
    adj=model["adj"]
    for signs in product((-1,1),repeat=len(weights)):
        ranks={0:0}
        frontier=[0]
        for v in frontier:
            for u,e in adj[v]:
                if u in ranks:
                    continue
                orientation=1 if model["edges"][e]==(v,u) else -1
                ranks[u]=ranks[v]+orientation*signs[e]*weights[e]
                frontier.append(u)
        if len(set(ranks.values()))==len(ranks) and max(ranks.values())-min(ranks.values())==len(weights):
            return True
    return False


def mathematical():
    proof,source=path_fixture()
    meter=Meter(None,100_000_000,200_000)
    out=compare(proof,source,meter)
    require((out["R"],out["W0"],out["W1"])==("EXHAUSTED","EXHAUSTED","POSITIVE"),"Strict separation lost")
    literal=[1,6,0,7,3,4,2,5]
    witness=next(w for w in out["witnesses"]["W1"] if w["cuts"]==(3,))
    require([witness["labels"][f"v{i}"] for i in range(8)] in (literal,[7-x for x in literal]),"Wrong cut-three rescue")
    # Two nested releases superpose their literal descendant translations.
    h=[1,5,0,6,3,2,4]
    weights=[5,6,7,4,1,2,3]
    directions=[1 if y>x else -1 for x,y in zip(h,h[1:])]+[1]
    base=[1]
    for sign,weight in zip(directions,weights):
        base.append(base[-1]+sign*weight)
    for edge in (4,5):
        for v in range(edge+1,len(base)):
            base[v]-=2*directions[edge]*weights[edge]
    require(base==literal,"Signed actual descendant translations disagree")
    complement={v:6-x for v,x in source["labels"].items()}
    other=source|dict(labels=complement,digest=sha256(encode(complement)).hexdigest())
    complement_out=compare(proof,other,Meter(None,100_000_000,200_000))
    require(out["tapes"]["W1"]==complement_out["tapes"]["W1"]
            and (complement_out["R"],complement_out["W0"])==("EXHAUSTED","EXHAUSTED"),
            "Exact signed menu changed under source complement")
    reused=source|dict(prior_R=dict(scope="COMPLETE",checked=8,menu=8,status="-"*8,positive=None,
                                    origin="literal prepared all-cut negative",inherited=False))
    reuse=compare(proof,reused,Meter(None,100_000_000,200_000))
    require(reuse["tapes"]==out["tapes"] and reuse["counts"].get("R_cells",0)==0,"Exact R scope replayed")
    inv,old=inversion_fixture()
    inverse=compare(inv,old,Meter(None,100_000_000,200_000))
    require(any(x["cuts"]==(5,5) and x["old_weight_inversions"]==[3]
                for x in inverse["witnesses"]["R"]),"Repeated rank gap lost its strict inversion")
    tested=0
    for row,record in (path_fixture(),tiny_arm()):
        model=edge_model(row,record["labels"],meter)
        for cuts,owner_order in spectral_menu(model):
            w=weights_for(model,cuts,owner_order)
            a=anchor(model,w,meter)
            status,value=signed_release(model,w,a,AssignmentMeter(meter))
            require(bool(value)==sign_oracle(model,w),"Anchored kernel disagrees with independent literal signs")
            tested+=1
        require(any(c[0]==1 for c,_ in spectral_menu(model))
                and any(c[-1]==len(row["Q"]["vertices"]) for c,_ in spectral_menu(model)),"Missing spectral endpoint")
    model=edge_model(proof,source["labels"],meter)
    w=weights_for(model,(7,),tuple(model["restored"]))
    require(anchor(model,w,meter)[0]=="MAX_DISJOINT","Expected parity-passing top-owner obstruction")
    return dict(disposable_sign_cells=tested,repeated_rank_inversion=True,terminal_arm=True,strict=True,
                rank_reuse_no_replay=True,parity_false_positive=True,charged_support_ops=meter.count)

def first(out,entry):
    return json.loads((out/entry["path"]/"RESULTS.jsonl").read_bytes().splitlines()[0])


def native(root):
    row,_=path_fixture()
    scope=dict(purpose=FIXTURE,rows=[row])
    modes=("fixture","counter","source-cap","midcell","guard","force","io","memory","tamper","corrupt")
    records={}
    limit=None
    for mode in modes:
        out=root/mode
        native=launch(scope,out,mode,fixture_cap=limit if mode=="midcell" else None)
        entry=native["results"][row["key"]]
        require(native["peak"]==1 and not native["final_native"]["active_processes"],"Native process did not drain")
        expected=dict(guard="PAUSED_FIXTURE",io="PAUSED_FIXTURE",force="UNSEALED_FULL_RESERVATION",
                      tamper="UNSEALED_FULL_RESERVATION",memory="MEMORY_DENIED",corrupt="ALTERED_SEAL_FULL_RESERVATION").get(mode,"SEALED")
        require(entry["classifier"]==expected,"Wrong native terminal disposition")
        if mode in ("force","corrupt","tamper"):
            require(native["charges"]["maps"]==3 and native["charges"]["ops"]==550_000_000,"Wrong unsealed reservation")
        if mode=="fixture":
            rec=first(out,entry)
            require((rec["R"],rec["W0"],rec["W1"])==("EXHAUSTED","EXHAUSTED","POSITIVE"),"Native strict fixture")
            paid=sum(x[0] for x in rec["w1_charges"])
            j=next(i for i,x in enumerate(rec["w1_charges"]) if x[1]>=2)
            n=len(row["original"]["vertices"])
            entry_cost=76*n+40*n*n+24
            limit=rec["ops"]-paid+sum(x[0] for x in rec["w1_charges"][:j])+entry_cost
        elif mode=="counter":
            require(first(out,entry)["R"]=="INCOMPLETE","Denied source comparison precharge")
        elif mode=="source-cap":
            require(entry["receipt"]["generation"]=="INCOMPLETE" and entry["receipt"]["registered"]==1,
                    "Source-generation interruption lost scoped bank")
        elif mode=="midcell":
            rec=first(out,entry)
            require(rec["cap"]["stage"]=="W1" and rec["cap"]["cursor"]["entered"]
                    and rec["cap"]["assignment_spent"][1]>0,"Wrong exact mid-assignment cursor")
        records[mode]=dict(classifier=expected,actual=native["actual"],charges=native["charges"],
                           sha256=sha(out/"NATIVE_FINAL.json"))
    try:
        launch(scope,root/"fixture","fixture")
    except ValueError as exc:
        require("Fresh local path" in str(exc),"Unexpected run exclusivity error")
    else:
        raise ValueError("Existing native path accepted")
    payloads={p.relative_to(root).as_posix():sha(p) for p in root.rglob("*") if p.is_file()}
    pack=root/"QUALIFICATION.zip"
    with ZipFile(pack,"x",ZIP_DEFLATED) as z:
        for name in sorted(payloads):
            z.write(root/name,name)
    with ZipFile(pack) as z:
        require(z.testzip() is None and len(z.namelist())==len(payloads)
                and {n:sha256(z.read(n)).hexdigest() for n in z.namelist()}==payloads,"Safety archive failed")
    return dict(records=records,members=len(payloads),pack_sha=sha(pack),path=root.as_posix(),fixture_limit=limit)


def carry_control(root):
    from d426_engine import literal_rank
    from d426_source import generate_sources
    from lcl.verify import verify_certificate

    row,_=path_fixture()
    made=generate_sources(row["Q"],row["reused"],Meter(None,50_000_000,2_000_000))["maps"][0]
    status=[]
    positive=None
    for c,order in rank_menu(row):
        ranks=literal_rank(made["labels"],c,order)
        ok=verify_certificate(row["original"],ranks)["valid"]
        status.append("+" if ok else "-")
        if ok:
            positive=dict(target=ranks,cuts=c,hole_names=order)
            break
    lookup={made["digest"]:dict(labels=made["labels"],prior_R=dict(
        scope="COMPLETE" if len(status)==8 else "POSITIVE_PREFIX",checked=len(status),menu=8,
        status="".join(status),positive=positive,inherited=False,origin="disposable independent prior rank oracle"))}
    name=row["key"]
    out=root/"rank-carry"
    result=launch(dict(purpose=FIXTURE,rows=[row],rank_carry={name:lookup}),out,"fixture")
    entry=result["results"][name]
    require(entry["authenticated"] and not result["final_native"]["active_processes"],"Carry lifecycle failed")
    files=out/entry["path"]
    raw=[json.loads(x) for x in (files/"RESULTS.jsonl").read_bytes().splitlines()]
    sr=next(x for x in raw if x["digest"]==made["digest"])
    require(sr["R_prior"]["checked"]==len(status) and sr["tapes"]["R"].startswith("".join(status))
            and sr["counts"].get("R_cells",0)==8-len(status),"Exact generated-map receipt was replayed")
    return dict(digest=made["digest"],copied=len(status),new=8-len(status),receipt=sha(out/"NATIVE_FINAL.json"))



if __name__=="__main__":
    root=Path(sys.argv[1]).resolve()
    root.mkdir()
    math=mathematical()
    write(root/"MATH.json",math)
    carry=carry_control(root)
    write(root/"CONTROLS.json",dict(math=math,rank_carry=carry,native=native(root),status="PASS"))
