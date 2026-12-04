"""Fixed independent arithmetic and qualified lifecycle controls."""
from itertools import combinations,permutations

from fiber import (HERE,ROOT,completion,evaluate,make_case,read,require,save,seed_projection,setup,
                   verify_witness,verifier)
from search import FIXTURE,Meter,direction_run

P4={"vertices":list("ABCD"),"edges":[list(e) for e in ("AB","BC","CD")]}
P5={"vertices":list("auvwb"),"edges":[list(e) for e in ("au","uv","vw","wb")]}


def fixture(key,graph,rev=None):
    if rev is None:
        rev={v:v for v in graph["vertices"]}
    v=verifier()
    ident=v.verify_graph(graph)["graph_digest"]
    return make_case({"id":key,"original":graph,"reverse":graph,"reversal":rev,
                      "digest":ident,"reverse_digest":ident},v)


def double(q,r):
    left=[f"a{i}" for i in range(q)]
    right=[f"b{i}" for i in range(r)]
    return {"vertices":["u","v",*left,*right],
            "edges":[["u","v"],*[["u",w] for w in left],*[["v",w] for w in right]]}


def literal_psi(case,h):
    row=case["original"]["original"]
    leaves=[w for v in case["leaves"] for w in v]
    fs=[x for x in range(case["m"]+1) if x not in h]
    scores,sums=[],[]
    for perm in permutations(fs):
        names=dict(zip(case["core"],h,strict=True))
        names.update(zip(leaves,perm,strict=True))
        weights=sorted(abs(names[u]-names[v]) for u,v in row["edges"])
        scores.append(sum(abs(d-k) for k,d in enumerate(weights,1)))
        sums.append(sum(weights))
    return min(scores),min(sums),max(sums),len(scores)


def exact_oracle(out):
    measure=Meter(FIXTURE,out,40,35)
    examples=[fixture("singleton",{"vertices":["x"],"edges":[]}),
              fixture("edge",{"vertices":["x","y"],"edges":[["x","y"]]}),
              fixture("star",{"vertices":list("zabc"),"edges":[list(e) for e in ("za","zb","zc")]})]
    examples += [fixture(f"double-{q}-{r}",double(q,r)) for q,r in ((1,1),(1,4),(2,3),(4,1))]
    examples.append(fixture("path5",P5))
    records=[]
    for case in examples:
        m=case["m"]
        for orient in (0,1):
            g=seed_projection(case,orient)
            trial=[g]
            if case["core"]:
                trial.append(tuple(x+1 for x in g))
            if case["original"]["id"]=="path5":
                trial.append((0,1,2))
            for h in trial:
                got=evaluate(case,h,m*m+1,measure)
                require(got["kind"]=="exact","ORACLE_FALSE_EXCLUSION")
                witness=verify_witness(case,h,got["owners"],got["hist"])
                require(witness["phi"]==got["psi"],"ORACLE_WITNESS")
                if not h:
                    expected=(0,m,m,1)
                else:
                    expected=literal_psi(case,h)
                    b=got["bounds"]
                    require((b["smin"],b["smax"])==expected[1:3],"BAD_REARRANGEMENT")
                    require(got["psi"]>=b["duplicates"] and got["psi"]%2==b["parity"],"BAD_PARITY_OR_DUPLICATES")
                    require(got["lb"]<=expected[0],"LB_EXCEEDS_LITERAL")
                require(got["psi"]==expected[0],"LITERAL_FIBER_MISMATCH")
                records.append({"id":case["original"]["id"],"h":h,"expected":expected,"minimum":got})
    require(any(x["minimum"].get("bounds",{}).get("duplicates",0)>0 for x in records),"DUPLICATE_CORE_NOT_EXERCISED")
    require(sum(r["expected"][3] for r in records)+measure.counts["allocations"]<=FIXTURE["allocations"],
            "UNBOUND_LITERAL_ORACLE")
    save(out/"result.json",{"case":"oracles","status":"PASS","meter":measure.counts,
                            "literal_completed":sum(r["expected"][3] for r in records),"rows":records})


def pins(out):
    verify=verifier()
    case=fixture("p4",P4,dict(zip("ABCD","DCBA",strict=True)))
    graph=case["original"]["original"]
    old=(2,0,1,3)
    observed=[]
    for u,v in combinations(range(4),2):
        a=list(old)
        a[u],a[v]=a[v],a[u]
        names=dict(zip(graph["vertices"],a))
        ws=sorted(abs(names[x]-names[y]) for x,y in graph["edges"])
        observed.append(sum(abs(x-k) for k,x in enumerate(ws,1)))
    require(observed==[1,2,1,1,2,1],"P4_STRICT_DESCENT_CONTROL")
    measure=Meter(FIXTURE,out,30,25)
    m=evaluate(case,(0,2),1,measure)
    lower_only=evaluate(case,(1,2),0,measure)
    require(m["psi"]==0 and lower_only["kind"]=="lower" and lower_only["lb"]>0,"EXPECTED_ZERO_AND_EXCLUSION")
    smaller={"vertices":list("abc"),"edges":[list("ab"),list("bc")]}
    base=case["original"]
    incorrect=[
        (lambda:setup(case,(0,False)),"INVALID_CORE_INJECTION"),
        (lambda:setup(case,(0,0)),"INVALID_CORE_INJECTION"),
        (lambda:completion(case,(0,2),(1,1)),"INCORRECT_ACTUAL_QUOTA"),
        (lambda:verify_witness(case,(0,2),m["owners"],[False,1,1,1]),"FALSE_FIBER_HISTOGRAM"),
        (lambda:verify_witness(case,(0,2),m["owners"],[0,0,2,1]),"FALSE_FIBER_HISTOGRAM"),
        (lambda:make_case(base|{"reversal":dict(zip("ABCD","ABDC"))},verify),"WRONG_ACTUAL_REVERSAL"),
        (lambda:make_case(base|{"reverse":smaller,"reverse_digest":verify.verify_graph(smaller)["graph_digest"],
                                "reversal":dict(zip("ABCD","abcb"))},verify),"WRONG_ACTUAL_REVERSAL"),
        (lambda:make_case(base|{"digest":"0"*64},verify),"WRONG_ORIGINAL_GRAPH"),
    ]
    for action,text in incorrect:
        try:
            action()
        except ValueError as error:
            require(text in str(error),"UNEXPECTED_CONTROL_DIAGNOSTIC")
        else:
            raise ValueError(f"ADVERSE_ACCEPTED {text}")
    checks=verify_witness(case,(0,2),m["owners"],m["hist"])
    save(out/"result.json",{"case":"adverse-fiber","status":"PASS","p4_swap_energies":observed,
                            "failure_count":len(incorrect),"meter":measure.counts,"literal_moves":6,
                            "lower_bound_exclusion":lower_only,"zero_check":checks})


def old_signed(out):
    prior=ROOT/"evidence/validation/D336_TAIL_DEFECT_TRANSPORT/READBACK.json"
    witness=next(r for r in read(prior)["read_only_records"] if r["run"]=="science-u5-0-b")
    row=next(r for r in read(HERE/"ORIGINALS.json")["rows"] if r["id"]=="U5")
    case=make_case(row,verifier())
    v=row["original"]["vertices"]
    measure=Meter(FIXTURE,out,30,25)
    checked=[]
    for state in witness["path"]:
        named=dict(zip(v,state["labels"],strict=True))
        h=tuple(named[x] for x in case["core"])
        m=evaluate(case,h,15,measure)
        require(m["kind"]=="exact" and m["psi"]<=state["phi"],"SIGNED_B_PROJECTION_EXCEEDS_CEILING")
        checked.append({"old_energy":state["phi"],"source_signed":min(state["discrepancy"])<0,
                        "exact_fiber":m})
    require(checked[-1]["exact_fiber"]["psi"]==0 and any(x["source_signed"] for x in checked),
            "SIGNED_B_CONTROL_SCOPE")
    save(out/"result.json",{"case":"signed-projection","status":"PASS","meter":measure.counts,"rows":checked})


def run(key,out):
    if key=="oracles":
        exact_oracle(out)
    elif key=="adverse-fiber":
        pins(out)
    elif key=="signed-projection":
        old_signed(out)
    elif key in ("cap","neighbors","cache","interrupt","wall"):
        c=fixture(key,P4)
        h=seed_projection(c,0)
        if key in ("interrupt","wall"):
            import time
            deadline=time.monotonic()+12
            while not (out/"stop.request").exists() and time.monotonic()<deadline:
                time.sleep(.025)
            require((out/"stop.request").exists(),"MISSING_CONTROL_STOP")
        direction_run(c,h,sum(q*x for q,x in zip(c["quota"],h,strict=True)),out,FIXTURE,key)
    elif key=="memory":
        try:
            _=bytearray(320<<20)
        except MemoryError:
            save(out/"result.json",{"case":key,"status":"PASS","denied":True})
        else:
            raise ValueError("UNCAPPED_WORKER_MEMORY")
    else:
        raise ValueError("UNREGISTERED_CONTROL")
