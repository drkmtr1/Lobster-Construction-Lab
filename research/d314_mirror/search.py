"""Registered primary A/B menus with retained partial scope and independent audit."""
from itertools import permutations, product

from research.d314_mirror import audit, model


def candidate(row,state,F,h,menu,z,summary,budget):
    geom=model.positions(F,h,budget)
    if len(set(geom["fixed"]))!=len(geom["fixed"]):
        summary["fixed_collision"]+=1
        return None
    if menu=="A":
        if geom["fixed"]!=[j-i+z for i,j,*_ in F["connectors"]]:
            raise ValueError("inverse integration did not reproduce actual ownership")
    found=model.allocate(F,geom,budget)
    if found is None:
        summary["allocation_failed"]+=1
        return None
    counts={v:iter(xs) for v,xs in F["same"].items()}
    labels={v:model.emitted(index,state["K"]) for v,index in geom["indices"].items()}
    rows=[]
    for token,host,w in found:
        budget.charge(15)
        leaf=next(counts[host])
        labels[leaf]=model.emitted(token,state["K"])
        rows.append(dict(leaf=leaf,host=host,token=token,halfweight=w))
    n=len(row["original"]["vertices"])
    budget.charge(32*n)
    require_lanes=len(labels)==n and sorted(labels.values())==list(range(n))
    if not require_lanes:
        raise ValueError("incomplete physical alphabet")
    odd=set(geom["occupied_sums"])
    return dict(menu=menu,z=z,pairs=F["pairs"],opposite=F["opposite"],corners=F["corners"],h=h,
                q=F["q"],odd_sum_word="".join("1" if i in odd else "0" for i in range(2*state["K"])),
                connector_halfweights=geom["fixed"],isolate_slots=geom["tokens"],missing=geom["unused"],
                allocation=rows,labels=labels,
                reverse={row["reverse_map"][v]:n-1-x for v,x in labels.items()})


def new_report():
    return dict(status="UNVISITED",inverse_capacity_fail=0,fixed_collision=0,allocation_failed=0,
                feasible_geometries=0,order_uses=0,nonsweep_orders=0)


def frames(state,order,vectors,summary,budget):
    k=len(order)
    budget.where={"pairing":state["pairs"],"order":order}
    budget.charge(5+k,"orders")
    summary["order_uses"]+=1
    for counts in vectors:
        budget.where["opposite"]=counts
        for corners in product((0,1),repeat=k):
            budget.where["corners"]=corners
            budget.charge(10+k,"trials")
            yield model.frame(state,order,counts,corners,budget)


def search_a(row,states,summary,budget):
    for state,vectors,orders in states:
        for order in orders:
            for F in frames(state,order,vectors,summary,budget):
                t=state["K"]-len(order)
                for z in range(t+state["eps"]+1):
                    budget.where["band_z"]=z
                    h=model.inverse(F,[j-i+z for i,j,*_ in F["connectors"]],budget)
                    if h is None:
                        summary["inverse_capacity_fail"]+=1
                        continue
                    summary["feasible_geometries"]+=1
                    found=candidate(row,state,F,h,"A",z,summary,budget)
                    if found is not None:
                        return found
    return None


def search_b(row,states,summary,budget):
    for sweeps_first in (True,False):
        for state,vectors,sweeps in states:
            if sweeps_first:
                orders=iter(sweeps)
            else:
                known=set(sweeps)
                # Rejected duplicate sweep orders are explicitly charged in the wrapper below.
                def nonsweeps():
                    for p in permutations(range(len(state["pairs"]))):
                        budget.where["B_attempted_order"]=p
                        budget.charge(6+len(p),"orders")
                        if p not in known:
                            yield p
                orders=nonsweeps()
            for order in orders:
                if not sweeps_first:
                    summary["nonsweep_orders"]+=1
                for F in frames(state,order,vectors,summary,budget):
                    for h in model.distributions(F["q"],F["even"],budget):
                        before=summary["fixed_collision"]
                        found=candidate(row,state,F,h,"B",None,summary,budget)
                        if summary["fixed_collision"]==before:
                            summary["feasible_geometries"]+=1
                        if found is not None:
                            return found
    return None


def execute(row,meter,limits=None):
    budget=model.Budget(meter)
    if limits:
        budget.limits.update(limits)
    result=dict(id=row["id"],status="COMPLETE",A=new_report(),B=new_report())
    stage="operands"
    try:
        states=[]
        for state in model.matchings(row,budget):
            budget.where["pairing"]=state["pairs"]
            counts=tuple(model.count_vectors(state,budget))
            orders=tuple(model.sweep_orders(state,budget))
            if not counts or not orders:
                raise ValueError("balanced operands must provide counts and witnessing path")
            states.append((state,counts,orders))
        result["balanced_matchings"]=len(states)
        for menu,operation in (("A",search_a),("B",search_b)):
            stage=menu
            summary=result[menu]
            summary["status"]="STARTED"
            budget.phase="primary"
            found=operation(row,states,summary,budget)
            budget.phase="audit"
            if found is not None:
                summary["raw_positive"]=found
                summary["audit"]=audit.certificate(row,found,budget)
                summary["status"]="PROVISIONAL_POSITIVE"
                if menu=="A":
                    result["B"]["status"]="INCLUDED_BY_A"
                break
            summary["status"]="PRIMARY_EXHAUSTED_PENDING_AUDIT"
            summary["negative_audit"]={"structures":0,"checked_allocations":0}
            audit.complete_negative(row,menu,budget,summary["negative_audit"])
            summary["status"]="PROVISIONAL_MENU_NEGATIVE"
    except model.Capped as error:
        result["status"]="INCOMPLETE"
        result["interrupted"]=dict(stage=stage,phase=budget.phase,cap=str(error),where=dict(budget.where))
        if stage in ("A","B"):
            result[stage]["status_before_cap"]=result[stage]["status"]
            result[stage]["status"]="INCOMPLETE"
    return result|budget.trace()
