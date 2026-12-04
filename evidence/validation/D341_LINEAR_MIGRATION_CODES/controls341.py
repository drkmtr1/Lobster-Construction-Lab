"""Fixed controls on synthetic actual instances, separate from the science frames."""
from itertools import product
import time
from fiber import require, save, signal, verifier
from freeze341 import geometry, bound
from frame341 import CAPS, Limit, Meter, deletion, literal, quota_intervals, run, verify
from orbit341 import components, direct, options, physical, reduce, solve


def fixture(key,labels,edges,u,v,W,check):
    names=list(labels)
    reverse={x:"r:"+x for x in names}
    g=geometry(key,names,edges,u,v,W,reverse,check,[],{u:[v,*W]})
    src=g["source"]
    r=check.verify_certificate(src["original"],labels,src["digest"])
    require(r["valid"],"INVALID_CONTROL_SOURCE")
    return g,{"id":key,"key":key,"labels":labels,"source_digest":src["digest"],
              "source_weights":r["edge_differences"]}


def path_data(f):
    return tuple(zip(range(len(f)-1),range(1,len(f))))


def independent(edges,f,c):
    pairs=[(f.index(x),f.index(c-x)) for x in range(len(f)) if x<c-x<len(f)]
    best=len(edges)
    count=0
    for flags in product((False,True),repeat=len(pairs)):
        g={i:x for i,x in enumerate(f)}
        for (u,v),on in zip(pairs,flags,strict=True):
            if on:
                g[u],g[v]=c-g[u],c-g[v]
        k=len(edges)-len({abs(g[u]-g[v]) for u,v in edges})
        best=min(best,k)
        count+=1
    return best,count


def rejected(fn,msg):
    try:
        fn()
    except (ValueError,FileExistsError) as error:
        require(msg in str(error),"WRONG_REJECTION "+str(error))
    else:
        raise ValueError("ADVERSE_ACCEPTED "+msg)


def control(key,out):
    mt=Meter(CAPS,out,True)
    check=verifier()
    if key in ("production","terminal"):
        v=1 if key=="production" else 3
        rest=[x for x in (1,2,3,4) if x!=v]
        f={"u":0,"v":v}|{f"w{i}":x for i,x in enumerate(rest)}
        W=[x for x in f if x.startswith("w")]
        g,a=fixture(key,f,[("u",x) for x in f if x!="u"],"u","v",W,check)
        r=run(g,a,out,check,mt)
        require(r["status"]=="PROVISIONAL_COMPLETE" and r["support"]==([0,3] if v==1 else [0,1,2,3]),
                "STAR_CONTROL_QUOTA_SUPPORT")
        return
    if key=="independent":
        rows=[]
        source_cases=[((3,0,1,2),1),((0,2,1,3),2),((0,4,1,3,2),4),
                      ((0,1,2,3,4),1),((0,2,1),2),((0,1),1)]
        for f,c in source_cases:
            e=path_data(f)
            mt.begin(c,-1)
            a=direct(e,f,c,mt)
            l=literal(e,f,c,mt)
            k,count=independent(e,f,c)
            mt.add("fixture_oracle",count*(48*len(f)+12))
            mt.counter("subsets",count)
            require(l["kappa"]==k and (k==0)==(a["state"]=="ZERO"),"INDEPENDENT_SUBSET_MISMATCH")
            rows.append({"f":f,"c":c,"zero":k==0,"kappa":k,"basis":a.get("C"),"direct":a["state"]})
            mt.per=None
        names=("only",)
        single=bound(names,(),{"only":"r:only"},check,key)
        require(verify(single,names,(0,),check,mt)["weights"]==[],"SINGLETON")
        require(rows[0]["direct"]=="PARITY_INCONSISTENT" and rows[2]["zero"] and
                rows[3]["direct"]=="RELAXED_TREE_DEFICIT","MISSED_CONTROL_CATEGORIES")
        details=rows
    elif key=="codes":
        tests=[([1,2,3],[0,3]),([1,1,0],[0,1,2,3]),([],[0])]
        details=[]
        for cols,expected in tests:
            a,b,c=quota_intervals(cols,mt)
            require(c==expected,"BAD_QUOTA_PARITY_INTERVAL")
            details.append({"columns":cols,"classes":a,"intervals":b,"support":c})
        s=reduce([1,1],[1],2,mt)
        require(solve(s,1,mt)==(None,3),"BAD_LEFT_NULLSPACE_CERT")
        cyc=direct(((0,1),(0,2),(0,3)),(0,1,2,3),3,mt)
        require(cyc["state"]=="ZERO" and cyc["C"]==[3],"BAD_PARALLEL_OR_NO_ANCHOR")
    elif key=="transport":
        f=(0,2,1,3)
        old=((0,1),(0,2),(0,3))
        new=((0,1),(1,2),(0,3))
        opt=options(old,f,1,mt)
        s=direct(new,f,1,mt)
        d=deletion(opt,1,s["options"][1],mt)
        require(d["tree"]==[1,2,3] and d["relaxed_zero"] and s["state"]=="ZERO"
                and physical(old,f,1,mt)["H"]!=physical(new,f,1,mt)["H"],"ARBITRARY_AXIS_CONTROL")
        source={"u":0,"v":4,"r":2,"w":3,"x":1}
        g,frame=fixture(key,source,[("u","v"),("u","r"),("r","x"),("u","w")],"u","v",["w"],check)
        old=[(0,1),(0,2),(2,4),(0,3)]
        new=[(0,1),(0,2),(2,4),(1,3)]
        f=tuple(source[x] for x in g["source"]["original"]["vertices"])
        a=direct(new,f,4,mt)
        require(a["state"]=="ZERO","NONLOCAL_MIDPOINT_PORT_MISSING")
        hostsum=tuple((4-x if x in (1,3) else x) for x in f)
        cert=verify(g["targets"][1]["graph"],tuple(source),hostsum,check,mt)
        details={"deletion":d,"midpoint_witness":cert}
    elif key=="adverse":
        f={"u":0,"v":1,"w":2}
        g,a=fixture(key,f,[("u","v"),("u","w")],"u","v",["w"],check)
        row=g["targets"][1]["graph"]
        rejected(lambda:verify(row,tuple(f),(0,0,2),check,mt),"RETAINED_TARGET_CHECKER_REJECTED")
        wrong=row|{"reversal":dict.fromkeys(f,"r:u")}
        rejected(lambda:verify(wrong,tuple(f),(0,2,1),check,mt),"RETAINED_TARGET_CHECKER_REJECTED")
        signal(out/"exclusive.json",{"state":"first"})
        rejected(lambda:signal(out/"exclusive.json",{"state":"second"}),"PREEXISTING_IPC_SIGNAL")
        require((out/"exclusive.json").read_bytes()==b'{"state":"first"}\n',"OVERWROTE_CONTROL")
        details={"rejections":3}
    elif key in ("interrupt","wall","event-cap","subset-cap"):
        if key in ("interrupt","wall"):
            signal(out/"exercising.json",{"fixture":key})
            until=time.monotonic()+8
            while not (out/"stop.request").exists():
                require(time.monotonic()<until,"MISSING_INTERRUPT")
                time.sleep(.01)
        if key=="event-cap":
            mt.caps=CAPS|{"events":1}
        if key=="subset-cap":
            mt.caps=CAPS|{"subsets":1}
        try:
            mt.begin(2,0)
            literal(((0,1),(1,2)),(0,1,2),2,mt)
        except Limit as e:
            require(str(e)=={"event-cap":"events","subset-cap":"subsets"}.get(key,"interruption"),
                    "WRONG_CONTROL_LIMIT")
            details={"cap":str(e),"cursor":mt.cursor}
        else:
            raise ValueError("UNSTOPPED_CONTROL")
    elif key=="memory":
        try:
            _=bytearray(320<<20)
        except MemoryError:
            details={"allocation_denied":True}
        else:
            raise ValueError("UNENFORCED_MEMORY")
    else:
        raise ValueError("UNREGISTERED_CONTROL")
    save(out/"result.json",{"id":key,"key":key,"status":"PASS","details":details,
                            "counts":mt.count,"events_by_kind":dict(mt.parts),"trace_bytes":0})
