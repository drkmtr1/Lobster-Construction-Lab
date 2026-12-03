"""Bounded selected-frame comparison. T searches only additional geometry."""
from itertools import product

from research.d314_mirror import model as mirror
from research.d315_independent import audit
from research.d315_independent import geometry as geom


def packing(F,S,budget):
    k=len(S)
    limits=geom.bounds(F,S)
    connections={i:[] for i in range(k)}
    for i,j,lane,*_ in F["connectors"]:
        connections[j].append((i,lane))
    used=set()
    B=[]
    C=[]

    def place(i,em,om):
        budget.where["starts_prefix"]=list(B)
        budget.charge(7+i,"expanded")
        if i==k:
            yield list(B)
            return
        lo,hi=limits[i]
        for b in range(lo,hi+1):
            budget.where["next_even_start"]=b
            budget.charge(11+5*len(connections[i]),"trials")
            c=S[i]-b
            e=((1<<F["d0"][i])-1)<<b
            o=((1<<F["d1"][i])-1)<<c
            if em&e or om&o:
                continue
            weights=set()
            for j,lane in connections[i]:
                x,y=(b,B[j]) if lane==0 else (c,C[j])
                d=abs(x+F["ell"][i][lane]-y-F["ell"][j][lane])
                if d in used or d in weights or not 1<=d<F["K"]+F["eps"]:
                    break
                weights.add(d)
            else:
                budget.charge(5+len(weights),"generated")
                B.append(b)
                C.append(c)
                used.update(weights)
                yield from place(i+1,em|e,om|o)
                used.difference_update(weights)
                B.pop()
                C.pop()
    budget.charge(5+k,"generated")
    yield from place(0,0,0)


def frame_descriptor(F):
    return dict(pairs=F["pairs"],opposite=F["opposite"],q=F["q"],S=geom.sum_starts(F))


def fresh():
    return dict(status="UNVISITED",tested=0,connector_conflicts=0,allocation_failures=0,excluded_C=0)


def candidate(row,F,base,turn,B,h,menu,index,report,budget):
    S=geom.reflected_starts(F,base,turn)
    P=geom.geometry(F,S,B,turn,budget)
    report["tested"]+=1
    if len(set(P["fixed"]))!=len(P["fixed"]):
        report["connector_conflicts"]+=1
        return None
    assumed=geom.inverse(F,S,P["signed"],budget)
    if (assumed["status"]!="FEASIBLE" or not assumed["anchor"][0]<=B[0]<=assumed["anchor"][1]
            or [x-B[0] for x in B]!=assumed["potentials"]):
        raise ValueError("primary signed inverse disagrees with actual candidate")
    found=mirror.allocate(F,P,budget)
    if found is None:
        report["allocation_failures"]+=1
        return None
    draws={u:iter(xs) for u,xs in F["same"].items()}
    labels={v:mirror.emitted(x,F["K"]) for v,x in P["indices"].items()}
    alloc=[]
    for slot,host,d in found:
        budget.charge(15)
        name=next(draws[host])
        labels[name]=mirror.emitted(slot,F["K"])
        alloc.append(dict(leaf=name, host=host, slot=slot, weight=d))
    n=len(labels)
    max_even=2*((n-1)//2)
    kinds={r["leaf"] for r in alloc}
    budget.charge(34*n)
    hh=next(((u,v) for u,v in row["original"]["edges"] if abs(labels[u]-labels[v])==max_even),None)
    owner=None if hh is None else ("isolate" if any(x in kinds for x in hh) else "connector")
    even_order=sorted(range(len(B)),key=B.__getitem__)
    odd_order=sorted(range(len(B)),key=P["C"].__getitem__)
    return dict(menu=menu,frame=index,B=B,C=P["C"],starts=S,corners=F["corners"],reflected=turn,h=h,
                signed=P["signed"],anchor=assumed["anchor"],potentials=assumed["potentials"],
                missing=P["unused"],slots=P["tokens"],allocation=alloc,labels=labels,
                max_even_edge=hh,max_even_owner=owner,lane_orders=[even_order,odd_order],
                reverse={row["reverse_map"][v]:n-1-x for v,x in labels.items()})


def check_witness(row,frame,report,found,budget):
    report["raw_positive"]=found
    budget.switch("audit")
    report["audit"]=audit.certify(row,frame,found,budget)
    report["status"]="PROVISIONAL_POSITIVE"


def execute(row,meter,overrides=None):
    budget=geom.Budget(meter)
    if overrides:
        budget.limits.update(overrides)
    result=dict(id=row["id"],C=fresh(),T=fresh(),frames=[])
    stage="selection"
    try:
        state,mask,frames=geom.seed_frames(row,budget)
        result["mask"]=mask
        # Count/corner-independent part of each registered frame is recorded once.
        k=len(state["pairs"])
        descriptors=[frame_descriptor(mirror.frame(state,order,counts,(0,)*k,budget)) for order,counts in frames]
        result["frames"]=descriptors
        audit.validate_frames(row,mask,descriptors,budget)
    except geom.Capped as error:
        result["stopped"]=dict(stage=stage,phase=budget.phase,cap=str(error),where=budget.where)
        return result|budget.trace()
    stop=False
    C=result["C"]
    T=result["T"]
    C["frames"]=["UNVISITED"]*len(frames)
    T["unreflected"]=["UNVISITED"]*len(frames)
    T["reflected"]=["UNVISITED"]*len(frames)
    C["status"]="STARTED"
    try:
        won=False
        for i,(order,counts) in enumerate(frames):
            budget.switch("C")
            budget.where={"stream":"C","frame":i}
            C["frames"][i]="STARTED"
            for corners in product((0,1),repeat=k):
                budget.where["corners"]=corners
                budget.charge(9+k,"trials")
                F=mirror.frame(state,order,counts,corners,budget)
                S=geom.sum_starts(F)
                for h in mirror.distributions(F["q"],F["even"],budget):
                    B=geom.mirrored(F,h)
                    budget.where["B"]=B
                    found=candidate(row,F,S,(0,)*k,B,list(h),"C",i,C,budget)
                    if found is not None:
                        check_witness(row,descriptors[i],C,found,budget)
                        C["frames"][i]="PROVISIONAL_POSITIVE"
                        won=True
                        break
                if won:
                    break
            if won:
                break
            C["frames"][i]="TRAVERSED_PENDING_AUDIT"
            budget.switch("audit")
            audit.ensure_c_negative(row,descriptors[i],budget)
            C["frames"][i]="AUDITED_PROVISIONAL_NEGATIVE"
        if not won:
            C["status"]="AUDITED_PROVISIONAL_REGISTERED_NONFINDING"
    except geom.Capped as error:
        C["status"]="INCOMPLETE"
        C["interrupted"]=dict(cap=str(error),phase=budget.phase,where=dict(budget.where))
        # Only a local C region limit leaves a reserved T stream available.
        stop=budget.phase!="C" or not str(error).startswith("C_")
    if not stop:
        T["status"]="STARTED"
        try:
            won=False
            for reflected in (False,True):
                coverage=T["reflected" if reflected else "unreflected"]
                for i,(order,counts) in enumerate(frames):
                    budget.switch("T")
                    budget.where={"stream":"T","frame":i,"reflected":reflected}
                    coverage[i]="STARTED"
                    for turn in (product((0,1),repeat=k) if reflected else [(0,)*k]):
                        budget.where["reflection_mask"]=turn
                        budget.charge(8+k,"trials")
                        if reflected and not any(turn):
                            continue
                        for corners in product((0,1),repeat=k):
                            budget.where["corners"]=corners
                            budget.charge(9+k,"trials")
                            F=mirror.frame(state,order,counts,corners,budget)
                            S=geom.sum_starts(F)
                            chosen=geom.reflected_starts(F,S,turn)
                            for B in packing(F,chosen,budget):
                                if geom.common(F,B,turn) is not None:
                                    T["excluded_C"]+=1
                                    continue
                                found=candidate(row,F,S,turn,B,None,"T",i,T,budget)
                                if found is not None:
                                    check_witness(row,descriptors[i],T,found,budget)
                                    T["same_frame_rescue"]=C["frames"][i]=="AUDITED_PROVISIONAL_NEGATIVE"
                                    coverage[i]="PROVISIONAL_POSITIVE"
                                    won=True
                                    break
                            if won:
                                break
                        if won:
                            break
                    if won:
                        break
                    coverage[i]="TRAVERSED"
                if won:
                    break
            if not won:
                T["status"]="PROVISIONAL_REGISTERED_TRAVERSAL_NONFINDING"
        except geom.Capped as error:
            T["status"]="INCOMPLETE"
            T["interrupted"]=dict(cap=str(error),phase=budget.phase,where=dict(budget.where))
    return result|budget.trace()
