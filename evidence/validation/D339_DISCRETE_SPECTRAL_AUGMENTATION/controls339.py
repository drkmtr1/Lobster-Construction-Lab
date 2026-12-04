"""D339 controls on small actual originals only."""
from itertools import permutations
import time

from engine import FIX, Limit, Meter, components, evaluate, literal, partial_rows, run, transport
from fiber import completion, make_case, require, save, seed_projection, setup, signal, verifier


def case_of(name, vertices, edges):
    check=verifier()
    r={v:"r:"+v for v in vertices}
    g={"vertices":list(vertices),"edges":list(edges)}
    rg={"vertices":list(reversed(list(r.values()))),"edges":[[r[b],r[a]] for a,b in reversed(edges)]}
    return make_case({"id":name,"original":g,"reverse":rg,"reversal":r,
                      "digest":check.verify_graph(g)["graph_digest"],
                      "reverse_digest":check.verify_graph(rg)["graph_digest"]},check)


def path(name,n):
    vs="abcdefghi"[:n]
    return case_of(name,vs,list(zip(vs,vs[1:])))


def rejected(action, diagnostic):
    try:
        action()
    except (ValueError,FileExistsError) as error:
        require(diagnostic in str(error),"WRONG_ADVERSE_DIAGNOSTIC "+str(error))
    else:
        raise ValueError("ADVERSE_ACCEPTED "+diagnostic)


def independent_oracle(case,h,preferred):
    m,free,cw=setup(case,h)
    graph=case["original"]["original"]
    actual_leaves=[v for bank in case["leaves"] for v in bank]
    owner_of={v:i for i,bank in enumerate(case["leaves"]) for v in bank}
    lower=None
    best=None
    tried=0
    for values in permutations(free):
        tried+=1
        f=dict(zip(case["core"],h,strict=True))|dict(zip(actual_leaves,values,strict=True))
        w=sorted(abs(f[a]-f[b]) for a,b in graph["edges"])
        phi=sum(abs(d-j) for j,d in enumerate(w,1))
        lower=phi if lower is None else min(lower,phi)
        rows=[]
        for d in sorted(set(w)-set(cw)):
            group=[(f[v],d,owner_of[v]) for v in actual_leaves if abs(f[v]-h[owner_of[v]])==d]
            rows.append(min(group,key=lambda row:(row not in preferred,row)))
        rows=tuple(sorted(rows))
        owners=tuple(owner_of[v] for v in sorted(actual_leaves,key=f.__getitem__))
        score=(m-len(set(w)),-len(set(rows)&set(preferred)),phi,rows,owners)
        if best is None or score<best:
            best=score
    return lower,best,tried


def run_control(key,out):
    mt=Meter(FIX,out,"fixture")
    p4=path(key,4)
    if key=="oracles":
        p8=path(key,8)
        p9=path(key,9)
        star=case_of(key,"abcde",[("a",x) for x in "bcde"])
        double=case_of(key,"abcde",[("a","b"),("a","c"),("a","d"),("b","e")])
        require(all(literal(path(key,n),(),())["kappa"]==0 for n in (1,2)),"EMPTY_CORE_BOUNDARY")
        results=[]
        opts=[(p4,(0,3),((1,1,0),)),(p4,(0,2),((1,1,0),)),(star,(0,),()),
              (double,(0,4),((1,1,0),(2,2,0))),
              (p8,(1,6,0,7,3,5),()), (p9,(0,7,1,3,8,5,2),())]
        for c,h,preferred in opts:
            row=evaluate(c,h,h,preferred,mt)
            psi,best,tried=independent_oracle(c,h,preferred)
            observed=(row["kappa"],-row["kept"],row["phi"],row["rows"],row["owners"])
            require(observed==best and psi==row["psi"],"LITERAL_PERMUTATION_DISAGREEMENT")
            results.append({"row":row,"literal_named_assignments":tried})
        require([(r["row"]["kappa"],r["row"]["psi"]) for r in results]==
                [(1,1),(0,0),(0,0),(0,0),(1,2),(2,4)],"WRONG_FIXED_CONTROL_SCOPE")
        require(results[-1]["row"]["phi"]==6,"DISJOINT_MINIMA_MERGED")
        details=results
    elif key=="transport":
        s=(0,2)
        moved=(0,1)
        old=((1,1,1),(3,3,0))
        m,free,weights=setup(p4,moved)
        survivors=transport(s,moved,free,weights,old,mt)
        require(survivors==((3,3,0),),"WRONG_PHYSICAL_TRANSPORT")
        z=evaluate(p4,s,s,((1,1,0),),mt)
        require(z["kappa"]==0 and sorted(x["kind"] for x in z["components"])==["cycle","path"]
                and sorted(x["gain"] for x in z["components"])==[0,1],"LOST_COMPOUND_FLIP")
        details={"transport":survivors,"compound":z,"literal":literal(p4,s,z["owners"])}
    elif key=="adverse":
        rejected(lambda:components(((1,1,0),(1,2,1)),(),(1,1),mt),"INVALID_PARTIAL_RESOURCE")
        rejected(lambda:components((),((1,1,0),(2,2,0)),(1,1),mt),"INADMISSIBLE_COLOR_LOAD")
        rejected(lambda:setup(p4,(False,2)),"INVALID_CORE_INJECTION")
        rejected(lambda:completion(p4,(0,2),(1,1)),"INCORRECT_ACTUAL_QUOTA")
        row=p4["original"]
        rejected(lambda:make_case(row|{"reversal":dict.fromkeys(row["reversal"],"r:a")},verifier()),
                 "WRONG_ACTUAL_REVERSAL")
        signal(out/"exclusive.json",{"state":"first"})
        rejected(lambda:signal(out/"exclusive.json",{"state":"second"}),"PREEXISTING_IPC_SIGNAL")
        require((out/"exclusive.json").read_bytes()==b'{"state":"first"}\n',"OVERWRITTEN_CONTROL")
        details={"rejections":6}
    elif key in ("node-cap","row-cap","interrupt","wall"):
        if key in ("interrupt","wall"):
            signal(out/"exercising.json",{"fixture":key,"operation":"allocation"})
            until=time.monotonic()+8
            while not (out/"stop.request").exists():
                require(time.monotonic()<until,"MISSING_NATIVE_INTERRUPT")
                time.sleep(.01)
        cut={"node-cap":"nodes","row-cap":"rows"}.get(key)
        if cut:
            mt.caps=FIX|{cut:1}
        try:
            evaluate(p4,(0,2),(0,2),((1,1,0),),mt)
        except Limit as error:
            require(error.args[0]==(cut or "interruption"),"WRONG_CONTROL_STOP")
            details={"reason":error.args[0],"operation":error.args[1],"prefix":error.args[2]}
        else:
            raise ValueError("UNSTOPPED_CONTROL")
    elif key=="memory":
        try:
            _=bytearray(320<<20)
        except MemoryError:
            details={"allocation_denied":True}
        else:
            raise ValueError("UNENFORCED_MEMORY")
    elif key in ("production","terminal"):
        c=path(key,4) if key=="terminal" else path(key,6)
        h=seed_projection(c,0)
        seed={"core":h,"name":key,"case":key,"direction":0,"mode":"independent"}
        r=run(c,seed,out,mt,1)
        require(r["trace_records"]>=2,"INCOMPLETE_PRODUCTION_CONTROL")
        if key=="terminal":
            require(r["status"]=="PROVISIONAL_ZERO","FAILED_NOMINAL_ZERO_CONTROL")
        return
    else:
        raise ValueError("UNREGISTERED_CONTROL")
    save(out/"result.json",{"name":key,"case":key,"mode":"fixture","direction":0,
                           "status":"PASS","details":details,"counts":mt.counts,"trace_bytes":0})
