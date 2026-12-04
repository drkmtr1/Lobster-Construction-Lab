"""Fixed pre-release controls. No research predicate is run here."""
from itertools import combinations,permutations
from pathlib import Path
import time
from threshold350 import ge,div,neg,conj,disj,solve,evaluate
from allocation350 import named_graph,select
from regions350 import admitted,SECTORS,initial
from audit350 import audit_region
from projection_audit350 import audit
from fiber import verifier

def need(test,message):
    if not test: raise ValueError(message)

def arithmetic(key,meter):
    groups={
        "arith-a": [(False,None),(conj(()),(0,))],
        "arith-b": [(conj((ge((1,),-4), ge((-1,),4))),(4,)),
                    (conj((ge((-1,),-1), ge((1,),10))),None)],
        "arith-c": [(conj((ge((2,),-1),neg(ge((2,),-2)))),None),
                    (conj((div(6,(4,),-2),div(4,(2,),0))),(2,))],
        "arith-d": [(conj((ge((1,),-1),neg(div(6,(1,),0)),div(4,(2,),0))),(2,)),
                    (disj((div(2,(2,),1),conj((ge((-1,),0),neg(div(2,(1,),1)))))),(0,))],
        "arith-e": [(conj((ge((1,-2),-1),ge((-1,2),1),ge((0,1),-3))),(7,3)),
                    (conj((ge((3,-1),-4),ge((-3,1),4),ge((0,1),-1),ge((0,-1),1))),None)],
        "arith-f": [(conj((ge((2,),-3),neg(div(3,(1,),-1)),ge((-3,),6))),(2,)),
                    (conj((ge((3,),1),ge((-2,),0),ge((-5,),0))),(0,))],
    }
    results=[]
    for idx,(formula,expected) in enumerate(groups[key]):
        order=tuple(range(len(expected))) if expected is not None else ((0,1) if key=="arith-e" else (0,))
        meter.emit({"type":"fixture_formula","index":idx,"formula":formula,"order":order,"expected":expected})
        captured=[]
        def keep(row):
            meter.emit(row)
            captured.append(row)
        result=solve(formula,order,meter.tick,keep)
        need(result==expected and (result is None or evaluate(formula,result)),"EXACT_ARITHMETIC_FIXTURE")
        checked=audit(formula,order,iter(captured),meter.tick)
        need(checked["status"]==("COMPLETE_INFEASIBLE" if expected is None else "WITNESS"),
             "INDEPENDENT_FIXTURE_REPLAY")
        if key=="arith-c" and idx==0:
            where=next(i for i,x in enumerate(captured) if x["kind"]=="substitution")
            altered=[captured[:where]+captured[where+1:],
                     captured[:where]+[captured[where]|{"result":999999}]+captured[where+1:]]
            for malformed in altered:
                try:
                    audit(formula,order,iter(malformed),meter.tick)
                except (ValueError,KeyError,TypeError):
                    meter.tick("events",100_000)
                else:
                    raise ValueError("INVALID_TRACE_ACCEPTED")
            meter.emit({"type":"independent_trace_adverses","cases":["omitted","wrong_substitution"]})
        results.append(result)
    return {"status":"PASS","answers":results}

def literal(s,ell,meter):
    graph=named_graph(s,ell)
    verts=graph["vertices"]
    edges=graph["edges"]
    core=sorted(v for v in verts if not v.startswith("leaf:"))
    leaves=sorted(set(verts)-set(core))
    path=("a","p","b") if s=="S1" else ("a","z","p","b")
    neighbors={v:set() for v in core}
    core_edges=[]
    for a,b in edges:
        if a in core and b in core:
            neighbors[a].add(b);neighbors[b].add(a);core_edges.append((a,b))
    ranks={path[0]:0}
    low,high,up=0,len(core)-1,False
    for i,v in enumerate(path):
        for extra in sorted(neighbors[v]-set(path)):
            ranks[extra]=low if up else high
            if up: low+=1
            else: high-=1
        if i+1<len(path):
            ranks[path[i+1]]=low if up else high
            if up: high-=1
            else: low+=1
            up=not up
    need(set(ranks)==set(core),"INDEPENDENT_LITERAL_SPINE")
    m=len(edges)
    expected=list(range(1,m+1))
    for values in combinations(range(1,m+1),len(core)-1):
        positions=(0,)+values
        layout={v:positions[ranks[v]] for v in core}
        unused=sorted(set(range(m+1))-set(positions))
        for word in permutations(unused):
            meter.tick("literal_maps",1)
            meter.tick("events",600)
            labels=layout|dict(zip(leaves,word))
            if sorted(abs(labels[a]-labels[b]) for a,b in edges)==expected:
                return labels
    return None

def fixture(key,meter,out,certificate):
    if key.startswith("arith-"): return arithmetic(key,meter)
    if key in ("literal-s1","literal-s4"):
        s="S1" if key=="literal-s1" else "S4"
        ell=(1,)*(3 if s=="S1" else 4)
        original=named_graph(s,ell,meter.tick)
        meter.emit({"type":"fixture_original","identity":s,"lengths":ell,"graph":original})
        expected=literal(s,ell,meter)
        got=select(s,ell,meter.tick,meter.emit)
        need(got is not None and expected is not None,"FIXED_LITERAL_POSITIVE")
        audit_region(s,ell,got,meter.tick)
        c=certificate(s,ell,got,meter,original)
        meter.emit({"type":"fixture_comparison","independent_labels":expected,"selected":got,"checked":c})
        return {"status":"PASS","comparison":"exact independent positive existence at declared fixed control"}
    if key=="reference":
        # D347 accepted scoped membership: off-ratio has N, the ratio-two has both.
        zz=(29,29,0)
        yes=any(evaluate(f,zz) for _,f in initial("S1"))
        ref={"off_ratio_n":yes,"off_ratio_own_band":False,"on_ratio_own_band":True,
             "source":"D347 APPLICATION §§1–2; predicate here is N"}
        need(yes and len({(k,unit) for k,units in SECTORS.items() for unit in units})==21
             and not admitted("S6",(1,2,2,1,1)),"REFERENCE_SCOPE")
        # Literal D347 three-hole construction at its proved off-ratio S1 control.
        graph=named_graph("S1",(30,30,1),meter.tick)
        path=["a"]+[f"edge0:{i}" for i in range(29,0,-1)]+["p"]+[
             f"edge1:{i}" for i in range(1,30)]+["b"]
        lo,hi,side=0,61,True
        ranks={"a":0}
        for i,v in enumerate(path[:-1]):
            if v=="p":
                ranks["c"]=hi
                need(side,"D347_CONTROL_POLARITY")
                hi-=1
            ranks[path[i+1]]=hi if side else lo
            if side: lo+=1
            else: hi-=1
            side=not side
        gaps=(19,22,31)
        labels={v:j+sum(x<=j for x in gaps) for v,j in ranks.items()}
        labels.update({"leaf:a:1":19,"leaf:c:1":23,"leaf:b:1":33})
        chk=verifier()
        meter.tick("events",100_000)
        need(chk.verify_certificate(graph,labels)["valid"],"D347_LITERAL_CONTROL")
        # D349 designated-cut adverse: a contiguous suffix can have the wrong interval.
        bad_labels={"r":0,"q":4,"v":2,"rp":5,"qp":1,"vp":3}
        bad_edges=[["r","q"],["q","v"],["r","rp"],["q","qp"],["v","vp"]]
        need(chk.verify_certificate({"vertices":list(bad_labels),"edges":bad_edges},
                                    bad_labels)["valid"],"D349_CONTROL_ORIGINAL")
        suffix=[bad_labels[x] for x in ("q","v","qp","vp")]
        need(sorted(suffix)==[1,2,3,4] and set(suffix)!={2,3,4},"DESIGNATED_CUT_CONTROL")
        meter.emit({"type":"reference","disposition":ref})
        return {"status":"PASS"}
    if key=="prefix":
        # Force a genuine incomplete cursor in the threshold path before full projection.
        return arithmetic("arith-e",meter)
    if key in ("interrupt","wall"):
        (out/"exercising.json").open("xb").close()
        while True:
            meter.tick("events",10)
            time.sleep(.01)
    if key=="memory":
        try:
            retained=bytearray(360<<20)
        except MemoryError:
            meter.emit({"type":"native_memory_refused","bytes":360<<20})
            return {"status":"PASS"}
        raise ValueError(f"NATIVE_MEMORY_LIMIT_INEFFECTIVE {len(retained)}")
    raise ValueError("UNREGISTERED_FIXTURE")
