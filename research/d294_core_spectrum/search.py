"""Complete bounded selectors for the actual D294 bank architecture."""

from itertools import combinations, permutations

from research.d293_compact_spectrum.search import Case, Limit, check_final, descending_ordinary
from research.d294_core_spectrum.model import Exchange, coarse, components, matching, need, options


def classify(ex, order, charge):
    for labels in permutations(range(ex.s+1)):
        charge(ex.s+2)
        g=dict(zip(ex.core,labels))
        if tuple(sorted(ex.parents,key=g.get))==order and ex.tree.core_ok(g):
            names=ex.tree.names
            return dict(classification="SOURCE_COMPATIBLE",source_core={names[u]:g[u] for u in ex.core})
    return dict(classification="DIRECT_BYPASS",source_core=None)


def endpoint(ex, h, used, R, rows, lowmap, charge, alt=False):
    tokens=ex.tokens(rows,lowmap,h,R,charge)
    if alt:
        assigned=matching(tokens,R,charge)
        graph=[]
    else:
        if False in coarse(h,ex.parents,tokens,R,charge):
            return None
        assigned,graph=components(tokens,R,charge)
    if assigned is None:
        return None
    return ex.certificate(h,used,rows,lowmap,tokens,assigned,charge)|{"components":graph}


def bank_select(ex,h,resources,charge):
    used,R,low=resources
    capacities={}
    cache={}

    def eligible(u,d):
        charge()
        if (u,d) not in cache:
            cache[u,d]=options(h[u],d,R,charge)
        return cache[u,d]

    def extend(u,differences,occupied):
        fixed=[]
        for d in differences:
            choices=eligible(u,d)
            if not choices:
                return None
            if len(choices)==1:
                x=choices[0]
                if x in occupied or x in fixed:
                    return None
                fixed.append(x)
        return occupied.union(fixed)

    def exchanged(rows, j, pending, lowmap, occupied):
        charge()
        if j==len(rows):
            need(not pending,"exact low partition")
            return endpoint(ex,h,used,R,rows,lowmap,charge)
        u,_,_,_,number=rows[j]
        for selected in combinations(pending,number):
            charge(1+len(pending))
            placed=extend(u,selected,occupied)
            if placed is not None:
                lowmap[u]=selected
                target=exchanged(rows,j+1,tuple(d for d in pending if d not in selected),lowmap,placed)
                if target is not None:
                    return target
        return None

    def ordered(remaining, start, rows, occupied):
        charge()
        if not remaining:
            return exchanged(rows,0,low,{},occupied)
        for u in remaining:
            charge(1+ex.q[u])
            end=start+ex.q[u]
            if (u,start) not in capacities:
                capacities[u,start]=tuple(d for d in range(start,end) if d not in used)
            high=capacities[u,start]
            placed=extend(u,high,occupied)
            if placed is not None:
                result=ordered(tuple(v for v in remaining if v!=u),end,
                               rows+[(u,start,end-1,high,end-start-len(high))],placed)
                if result is not None:
                    return result
        return None

    return ordered(ex.parents,ex.s+1,[],set())


def preferred(ex, old_state, charge):
    if old_state is not None:
        charge(ex.n)
        yield {u:old_state[u] for u in ex.core}
    g=ex.tree.sweep()
    for step in range(1,ex.m//max(1,ex.s)+1):
        for shift in (0,ex.m-step*ex.s):
            charge(ex.s+1)
            yield {u:shift+step*g[u] for u in ex.core}
    for split in range(1,ex.s+1):
        for gap in range(1,ex.m-ex.s+1):
            charge(ex.s+1)
            yield {u:g[u]+gap*(g[u]>=split) for u in ex.core}


def placements(ex,charge):
    order=sorted(ex.core,key=lambda u:(-len(ex.tree.adj[u]),u))
    priorities=sorted(range(ex.n),key=lambda x:(min(x,ex.m-x),x))
    h={}
    def visit(i,spare,used,extreme):
        charge()
        if i==len(order):
            if extreme:
                yield dict(h)
            return
        u=order[i]
        for x in priorities:
            charge(1+len(ex.tree.adj[u]))
            if x not in spare or (i+1==len(order) and not extreme and x not in (0,ex.m)):
                continue
            values=[abs(x-h[v]) for v,_ in ex.tree.adj[u] if v in h]
            if len(values)!=len(set(values)) or used.intersection(values):
                continue
            h[u]=x
            yield from visit(i+1,spare-{x},used.union(values),extreme or x in (0,ex.m))
            del h[u]
    yield from visit(0,set(priorities),set(),False)


def main_engine(ex,case,old_state=None):
    charge=case.charge
    count=0
    try:
        from itertools import chain
        for h in chain(preferred(ex,old_state,charge),placements(ex,charge)):
            count+=1
            charge()
            resources=ex.resources(h,charge)
            if resources is None:
                continue
            found=bank_select(ex,h,resources,charge)
            if found is not None:
                names={v:i for i,v in enumerate(ex.tree.names)}
                order=tuple(names[u] for u in found["order"])
                try:
                    found.update(classify(ex,order,charge))
                except Limit:
                    found.update(classification="ORDER_COMPATIBILITY_UNRESOLVED",source_core=None)
                    return dict(status="POSITIVE_AT_CAP",placements=count,certificate=found)
                return dict(status="POSITIVE",placements=count,certificate=found)
    except Limit as error:
        return dict(status="INCOMPLETE",reason=str(error),placements=count)
    return dict(status="PRIMARY_EXHAUSTED",placements=count)


def independent_placements(ex,charge):
    """Enumerate actual signed core edges, then integrate each legal root translation."""
    core=set(ex.core)
    root=ex.core[0]
    traversal=[(root,-1)]
    for u,p in traversal:
        traversal.extend((v,u) for v,_ in ex.tree.adj[u] if v!=p and v in core)
    coordinates={root:0}
    def next_value(j,avail,seen):
        charge()
        if j==len(traversal):
            lo,hi=min(seen),max(seen)
            for shift in range(-lo,ex.m-hi+1):
                charge(len(traversal)+1)
                yield {u:x+shift for u,x in coordinates.items()}
            return
        u,p=traversal[j]
        for d in sorted(avail,reverse=True):
            for sign in (-1,1):
                charge()
                x=coordinates[p]+sign*d
                if x in seen:
                    continue
                grown=seen|{x}
                if max(grown)-min(grown)>ex.m:
                    continue
                coordinates[u]=x
                yield from next_value(j+1,avail-{d},grown)
                del coordinates[u]
    yield from next_value(1,set(range(1,ex.n)),{0})


def inverse_engine(ex,case):
    charge=case.charge
    count=0
    try:
        for h in independent_placements(ex,charge):
            count+=1
            used,R,L=ex.resources(h,charge)
            for order in permutations(reversed(ex.parents)):
                charge(1+len(order)+ex.m)
                rows=ex.banks(order,used)
                need_slots=[slot for u,_,_,_,r in rows for slot in [u]*r]
                for shuffle in permutations(L):
                    charge(1+len(L)+len(order))
                    groups={u:[] for u in order}
                    for u,d in zip(need_slots,shuffle):
                        groups[u].append(d)
                    cert=endpoint(ex,h,used,R,rows,groups,charge,alt=True)
                    if cert is not None:
                        return dict(status="POSITIVE",placements=count,certificate=cert)
    except Limit as error:
        return dict(status="INCOMPLETE",reason=str(error),placements=count)
    return dict(status="INDEPENDENT_EXHAUSTED",placements=count)


def run_science(roster, prior_states, folder, meter):
    outcomes=[]
    adverse_starts=0
    for row in roster:
        ex=Exchange(row)
        need(ex.n==row["order"]<=19,"registered science order")
        case=Case(meter,16_000_000)
        hint=prior_states.get(row["digest"])
        result=main_engine(ex,case,hint)
        case.flush()
        result.update(case=row["case"],digest=row["digest"],events=case.events)
        if "certificate" in result:
            check_final(row,result["certificate"]["labels"],meter)
        if result["status"]=="PRIMARY_EXHAUSTED":
            need(adverse_starts==0,"sole independent adverse start")
            adverse_starts+=1
            other=Case(meter,32_000_000)
            corroboration=inverse_engine(ex,other)
            ordinary=hint
            if corroboration["status"]=="INDEPENDENT_EXHAUSTED" and ordinary is None:
                try:
                    ordinary=next(descending_ordinary(ex.tree,other.charge),None)
                except Limit as error:
                    corroboration["ordinary_witness_refusal"]=str(error)
            other.flush()
            result["corroboration"]=corroboration|{"events":other.events}
            if corroboration["status"]=="INDEPENDENT_EXHAUSTED" and ordinary is not None:
                check_final(row,ordinary,meter)
                result.update(status="EXCLUDED",ordinary=ordinary)
            elif corroboration["status"]=="POSITIVE":
                check_final(row,corroboration["certificate"]["labels"],meter)
                result.update(status="CONTRADICTION_REVIEW_REQUIRED")
            else:
                result.update(status="INCOMPLETE",reason="no complete corroboration and ordinary operand")
        meter.write(folder/f"{row['case']}.json",result)
        outcomes.append(dict(case=row["case"],status=result["status"]))
        if result["status"]!="POSITIVE":
            break
    dispositions=outcomes+[dict(case=r["case"],status="UNVISITED_AFTER_STOP") for r in roster[len(outcomes):]]
    meter.write(folder/"RAW_DISPOSITIONS.json",dispositions)
    return dict(visited=len(outcomes),adverse_starts=adverse_starts,dispositions=dispositions)
