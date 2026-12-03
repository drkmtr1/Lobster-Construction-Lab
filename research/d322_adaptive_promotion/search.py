"""Deterministic surviving-core sweep and all feasible promotion counts at each source."""
from itertools import permutations

from research.d322_adaptive_promotion.cohort import certify, need
from research.d322_adaptive_promotion.model import Budget, Capped, Supports


def frame(row,h,budget):
    n=len(row["variants"][0]["original"]["vertices"])
    budget.charge(3+2*n)
    need(set(h)==set(row["skeleton"])-{row["terminal"]}
         and len(set(h.values()))==len(h) and all(type(x) is int and 0<=x<n for x in h.values()),
         "injective surviving-core coordinates")
    weights=set()
    for u,v in row["skeleton_edges"]:
        budget.charge(3)
        if row["terminal"] in (u,v):
            continue
        d=abs(h[u]-h[v])
        if d in weights:
            return None
        weights.add(d)
    return tuple(x for x in range(n) if x not in h.values()),tuple(d for d in range(1,n) if d not in weights)


def source(row,h,label_values,differences,budget):
    return Supports(label_values,differences,h,row["fixed"],row["donor"],None,budget)


def promotion(row,h,label_values,differences,b,budget):
    d=abs(b-h[row["donor"]])
    if d not in differences:
        return None
    coords=h|{row["terminal"]:b}
    budget.charge(4+len(label_values)+len(differences))
    return Supports(tuple(x for x in label_values if x!=b),tuple(w for w in differences if w!=d),
                    coords,row["fixed"],row["donor"],row["terminal"],budget)


def gap(mask,Q,budget):
    for parity in (0,1):
        previous=None
        for t in range(parity,Q+1,2):
            budget.charge(2)
            if mask>>t&1:
                if previous is not None and t>previous+2:
                    return previous,previous+2,t
                previous=t
    return None


def execute(row,meter,budget=None):
    budget=Budget(meter,row["id"]) if budget is None else budget
    Q=len(row["movable"])
    names=sorted(set(row["skeleton"])-{row["terminal"]})
    n=len(row["variants"][0]["original"]["vertices"])
    profiles,examples=[],{}
    stats=dict(geometries=0,repeated_core_weights=0,source_infeasible=0,source_feasible=0,
               completed_profiles=0,pin_gap=0,union_gap=0,pinned_gap=0,separation=0,
               target=0,target_pinned=0,target_only_adaptive=0)
    eligible_masks=[]
    cursor={}
    try:
        for ordinal,values in enumerate(permutations(range(n),len(names))):
            eligible_masks=[]
            cursor=dict(ordinal=ordinal,coords=values,stage="geometry")
            budget.state("frames")
            stats["geometries"]+=1
            h=dict(zip(names,values,strict=True))
            palettes=frame(row,h,budget)
            if palettes is None:
                stats["repeated_core_weights"]+=1
                continue
            labels,weights=palettes
            cursor["stage"]="source"
            old=source(row,h,labels,weights,budget)
            if not old.support():
                stats["source_infeasible"]+=1
                continue
            stats["source_feasible"]+=1
            cursor["source_feasible"]=True
            tables={}
            union=pinned=0
            first_pin_gap=None
            for b in labels:
                cursor.update(stage="promotion",b=b)
                budget.state("promotions")
                table=promotion(row,h,labels,weights,b,budget)
                if table is None:
                    continue
                mask=table.support()
                tables[b]=table
                eligible_masks.append((b,mask))
                union|=mask
                if mask&1:
                    pinned|=mask
                if (b-h[row["donor"]])%2:
                    odd=sum(1<<t for t in range(1,Q+1,2))
                    need(not mask&odd,"actual parity necessity")
                if first_pin_gap is None:
                    a_gap=gap(mask,Q,budget)
                    if a_gap is not None:
                        first_pin_gap=(b,a_gap)
            need(pinned&1 and union&1,"source feasibility iff a zero-support pin exists")
            cursor.pop("b",None)
            cursor["stage"]="complete profile and witness extraction"
            ugap,pgap=gap(union,Q,budget),gap(pinned,Q,budget)
            surplus=union&~pinned
            target=bool(union>>row["target"]&1)
            same_pin=bool(pinned>>row["target"]&1)
            discoveries={}
            if not examples:
                discoveries["source"]=[]
            if first_pin_gap:
                b,(lo,mid,hi)=first_pin_gap
                discoveries["pin_gap"]=[(b,lo),(b,hi)]
            if ugap:
                discoveries["union_gap"]=[(next(b for b,m in eligible_masks if m>>t&1),t)
                                           for t in (ugap[0],ugap[2])]
            if pgap:
                discoveries["pinned_gap"]=[(next(b for b,m in eligible_masks if m&1 and m>>t&1),t)
                                            for t in (pgap[0],pgap[2])]
            if surplus:
                t=(surplus&-surplus).bit_length()-1
                discoveries["separation"]=[(next(b for b,m in eligible_masks if m>>t&1),t)]
            if target:
                discoveries["target"]=[(next(b for b,m in eligible_masks if m>>row["target"]&1),row["target"])]
            if same_pin:
                b=next(b for b,m in eligible_masks if m&1 and m>>row["target"]&1)
                discoveries["target_pinned"]=[(b,0),(b,row["target"])]
            if target and not same_pin:
                discoveries["target_only_adaptive"]=discoveries["target"]
            new_examples={}
            for typ,pairs in discoveries.items():
                budget.charge(10+len(eligible_masks)*5)
                if typ in examples:
                    continue
                controls=[]
                for b,t in pairs:
                    coordinates=h|{row["terminal"]:b}
                    controls.append(certify(row,t,coordinates,tables[b].witness(t),budget))
                new_examples[typ]=dict(ordinal=ordinal,coords=values,supports=eligible_masks,
                                  union=union,pinned=pinned,pairs=pairs,witnesses=controls,
                                  source=certify(row,0,h,old.witness(0),budget),
                                  gap={"pin_gap":first_pin_gap,"union_gap":ugap,"pinned_gap":pgap}.get(typ))
            budget.charge(5+len(eligible_masks))
            examples.update(new_examples)
            for typ in discoveries:
                if typ!="source":
                    stats[typ]+=1
            profiles.append((ordinal,values,eligible_masks,union,pinned))
            stats["completed_profiles"]+=1
    except Capped as exc:
        cursor["reason"]=str(exc)
        cursor["completed_pin_masks"]=eligible_masks
        status="INCOMPLETE"
    else:
        cursor=None
        status="PROVISIONAL_COMPLETED"
    return dict(id=row["id"],status=status,names=names,target=row["target"],Q=Q,
                counts=budget.counts,events=budget.events,stats=stats,profiles=profiles,
                examples=examples,cursor=cursor)
