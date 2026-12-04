"""Declared independent fixed fixtures, separate from the research roster."""
from itertools import permutations
from hashlib import sha256
import time

from gap344 import (B, CASE_CAP, FIX_CAP, Meter, N, U, Z, checked_witness,
                    forest_labels, forest_solution, geometry, graph_data, optional_anchor, run_case, route_bits)
from fiber import read, require, save, signal, verifier

FIXTURES=("elementary","geometry","shifted","oracle","inventory","prefix","cap","interrupt","wall","memory")


def fixture(name,core_edges,quota):
    core=[str(i) for i in range(len(quota))]
    edges=[[str(a),str(b)] for a,b in core_edges]
    pendants=[[u,f"x:{u}:{j}"] for i,u in enumerate(core) for j in range(quota[i])]
    graph={"vertices":core+[v for _,v in pendants],"edges":edges+pendants,"spine":core}
    rev={u:u for u in graph["vertices"]}
    reverse=graph|{"spine":list(reversed(core))}
    return {"id":name,"core":core,"core_edges":edges,"quota":list(quota),
            "original":graph,"reverse":reverse,"reversal":rev}


def test_reject(fn, why):
    try:
        fn()
    except ValueError as error:
        require(why in str(error),"UNEXPECTED_ADVERSE")
    else:
        raise ValueError("ADVERSE_NOT_REJECTED")


def fixed_geometry():
    ep=((0,1),(1,2),(2,3),(3,4))
    good, layout=geometry((2,3,1,6,0),ep,6)
    require(good and layout["intervals"]==[(2,3),(1,3),(1,6),(0,6)] and not layout["both"],
            "NESTED_INTERVAL")
    distinct,zero=geometry((1,0,2),((0,1),(1,2)),3)
    require(distinct and zero["intervals"]==[(0,1),(0,2)] and
            zero["bands"]==[([3],3,3,[1])],"ZERO_INTERNAL_GAPS")
    require(geometry((0,1,2),((0,1),(1,2)),3)==(False,None),"REPEATED_WEIGHTS")
    require(geometry((0,1,3),((0,1),(1,2)),4)==(True,None),"NONNESTED")
    require(geometry((1,3,4),((0,2),(1,2)),5)[1]["both"],"EXTERIOR_SIDES")
    synthetic=[([1,2],1,2,[0,1]),([4,5,6],4,6,[1,2])]
    require(forest_solution(synthetic,(1,2,2),False) is None,"REFLECTION_PARITY")
    receipts=forest_solution(synthetic,(0,3,2),False)
    require(receipts=={0:(0,2),1:(1,2)} and forest_labels(synthetic,receipts)[5]==1,"FOREST_MIDPOINT")
    test_reject(lambda:forest_solution(synthetic+[([9],9,9,[2,0])],(0,4,2),False),"ANCHOR_CYCLE")
    test_reject(lambda:optional_anchor({1},1),"REPEATED_OPTIONAL_ANCHOR")
    return {"nested":layout,"receipts":receipts}


def shifted(check):
    # Literal B-not-Z fixed core placement from the mathematical challenge.
    row=fixture("own-shift",[(0,1),(1,2),(2,3),(3,4)],[1,0,0,0,1])
    x=(2,3,1,6,0)
    _,layout=geometry(x,[(0,1),(1,2),(2,3),(3,4)],6)
    options,_=route_bits(x,layout,[4,5])
    require(options[4][4]==2 and options[5][0]==2
            and forest_solution(layout["bands"],row["quota"],False) is None,"SHIFTED_OWN_BAND")
    a=checked_witness(row,dict(zip(row["original"]["vertices"],x+(5,4))),check)
    row=fixture("cross-band",[(0,1),(1,2)],[2,1,2])
    x=(0,7,3)
    _,layout=geometry(x,[(0,1),(1,2)],7)
    options,_=route_bits(x,layout,[1,2,4,5,6])
    require(not options[2][0]&2,"CROSS_BAND_REQUIRED")
    b=checked_witness(row,dict(zip(row["original"]["vertices"],x+(2,5,1,4,6))),check)
    return {"own":a,"cross":b}


def control(key,out,limits):
    check=verifier()
    row=fixture(key,[(0,1)],[1,1])
    if key in ("oracle","prefix","interrupt","wall","cap"):
        if key in ("interrupt","wall"):
            signal(out/"exercising.json",{"fixed":True})
            until=time.monotonic()+10
            while not (out/"stop.request").exists():
                require(time.monotonic()<until,"STOP_FIXTURE_TIMEOUT")
                time.sleep(.015)
        limits=limits|({"maps":1} if key=="cap" else {})
        run_case(row,out,check,Meter(limits,out),mode="fixture",fixture_prefix=2 if key=="prefix" else None)
        if key=="oracle":
            g=row["original"]
            target=list(range(1,len(g["vertices"])))
            hits=0
            for p in permutations(range(len(g["vertices"]))):
                h=dict(zip(g["vertices"],p))
                hits+=sorted(abs(h[u]-h[v]) for u,v in g["edges"])==target
            counts=read(out/"result.json")["classification"]
            require(hits==sum(v for k,v in counts.items() if int(k)&U),"FIXED_LITERAL_ORACLE")
            save(out/"oracle.json",{"attempts":24,"hits":hits})
        return
    if key=="elementary":
        details=[]
        for n in (1,2,5):
            graph={"vertices":[str(i) for i in range(n)],"edges":[["0",str(i)] for i in range(1,n)],
                   "spine":["0"]}
            details.append(check.verify_certificate(graph,{str(i):i for i in range(n)})["valid"])
        require(all(details),"ELEMENTARY_FALSE")
    elif key=="geometry":
        details=fixed_geometry()
    elif key=="shifted":
        details=shifted(check)
        # D313 n=4, with genuine named star incidences and original spectra.
        g={"vertices":["u","a1","a2","a3","b1","b2","b3","d0","d1","d2"],
           "edges":[["u",f"a{i}"] for i in range(1,4)]+[[f"a{i}",f"b{i}"] for i in range(1,4)]
                   +[["u",f"d{i}"] for i in range(3)],"spine":["u"]}
        h=dict(zip(g["vertices"],(0,2,4,6,5,3,1,9,8,7)))
        require(check.verify_certificate(g,h)["valid"],"D313_FIXED_CONTROL")
        _,hub=geometry((0,2,4,6),((0,1),(0,2),(0,3)),9)
        require(forest_solution(hub["bands"],(3,1,1,1),hub["both"]) is None,
                "STAR_Z_OBSTRUCTION")
        details["D313"]=h
    elif key=="inventory":
        test_reject(lambda:graph_data(row|{"quota":[0,2]},check),"ACTUAL_QUOTAS")
        test_reject(lambda:graph_data(row|{"reversal":{}},check),"LITERAL_REVERSAL")
        require(not check.verify_certificate(row["original"],dict.fromkeys(row["original"]["vertices"],0))["valid"],
                "LABEL_INVENTORY_ACCEPTED")
        test_reject(lambda:run_case(row,out,check,Meter(limits,out),fixture_prefix=1),"FIXTURE_PREFIX_SCIENCE")
        details={"rejections":4}
    elif key=="memory":
        try:
            buffer=bytearray(220<<20)
            del buffer
        except MemoryError:
            details={"native_worker_memory_rejected":True}
        else:
            raise ValueError("MEMORY_LIMIT_NOT_ENFORCED")
    else:
        raise ValueError("UNREGISTERED_CONTROL")
    save(out/"result.json",{"id":key,"status":"PASS","counts":{"cores":0,"maps":0,"states":0,"events":10000},
                           "details":details,"trace_bytes":0,"trace_sha256":sha256(b"").hexdigest()})
