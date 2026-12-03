"""Complete registered prefix traversal, retaining each signature and its first unit witness."""
from itertools import permutations

from research.d323_leaf_augmentation.cohort import check_witness, need
from research.d323_leaf_augmentation.model import Budget, Capped, indexed_edges, mask_choices, signature, unit


def execute(row,meter,budget=None):
    budget=Budget(meter,row["id"]) if budget is None else budget
    root=row["root"]
    edges=indexed_edges(row)
    b=len(edges)
    n=b+1
    levels,comparisons=[],[]
    previous=None
    unfinished=None
    cost=60+32*n*n
    for q in row["levels"]:
        table={}
        m=b+q
        frame_count=feasible=masks=unit_sources=0
        ordinal=-1
        cursor=None
        try:
            for a in range(min(b,m//2)+1):
                cursor=dict(stage='root_anchor',ordinal=ordinal+1,a=a)
                budget.charge(4+m)
                available=tuple(x for x in range(m+1) if x!=a)
                for rest in permutations(available,b):
                    ordinal+=1
                    h=rest[:root]+(a,)+rest[root:]
                    cursor=dict(stage="frame",ordinal=ordinal,coords=h)
                    budget.state("frames",cost)
                    frame_count+=1
                    sig=signature(h,m,root,edges)
                    if sig is None:
                        continue
                    feasible+=1
                    cursor.update(stage="signature_record",signature=sig,source_feasibility_known=True)
                    if sig not in table:
                        if len(table)>=50_000:
                            raise Capped("prospective level signature record cap")
                        check_witness(row,q,h,budget)
                        budget.record()
                        table[sig]=[0,h,None]
                    record=table[sig]
                    record[0]+=1
                    if q<2:
                        continue
                    cursor.update(stage="unit_masks",attempted_masks_for_source=0)
                    for mask in mask_choices(h,m,sig,budget):
                        cursor["next_mask"]=mask
                        budget.state("masks",cost)
                        masks+=1
                        cursor["attempted_masks_for_source"]+=1
                        target=unit(h,m,sig,edges,mask)
                        if target is None:
                            continue
                        if record[2] is None:
                            cursor["stage"]="verify first unit witness"
                            need(signature(target,m-1,root,edges)==sig,"target signature preserved")
                            budget.charge(cost)
                            check_witness(row,q,h,budget)
                            check_witness(row,q-1,target,budget)
                            record[2]=[h,target,mask]
                        unit_sources+=1
                        break
            cursor=None
            status="PROVISIONAL_COMPLETED"
        except Capped as exc:
            status="INCOMPLETE"
            unfinished=(q,dict(cursor or {"stage":"level initialization"},reason=str(exc)))
        # Charge terminal evidence even if the soft search budget has stopped.
        meter.charge(40+24*len(table)+24*(len(previous) if previous is not None else 0))
        level=dict(q=q,m=m,status=status,frames=frame_count,feasible=feasible,masks=masks,
                   unit_sources=unit_sources,records=[[sig,*values] for sig,values in table.items()])
        levels.append(level)
        if unfinished is not None:
            break
        this=set(table)
        if previous is not None:
            # Administrative projection of sealed complete level supports.
            common=this&previous
            unit_set={sig for sig,values in table.items() if values[2] is not None}
            need(unit_set<=common,"every unit successor appears in the adjacent complete set")
            if unit_set:
                disposition="UNIT_DESCENT"
            elif common:
                disposition="SHARED_SIGNATURE_NO_UNIT"
            elif this and previous:
                disposition="CROSS_SIGNATURE_ONLY"
            elif this:
                disposition="PRIMARY_ONLY_LOWER_LEVEL_NONFINDING"
            else:
                disposition="NO_SOURCE"
            comparisons.append(dict(q=q,shared=len(common),unit_signatures=len(unit_set),
                                    shared_no_unit=len(common-unit_set),upper_only=len(this-previous),
                                    lower_only=len(previous-this),disposition=disposition))
        previous=this
    return dict(id=row["id"],status="INCOMPLETE" if unfinished else "PROVISIONAL_COMPLETED",
                names=row["names"],edges=row["edges"],levels=levels,comparisons=comparisons,
                counts=budget.counts,events=budget.events,untested_levels=[q for q in row["levels"]
                if all(q!=l["q"] for l in levels)],cursor=unfinished)
