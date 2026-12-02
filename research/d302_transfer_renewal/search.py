"""Deterministic bounded joint heuristic traversal; provisional endpoints only."""
from heapq import heappop, heappush

from lcl.verify import verify_certificate
from research.d293_compact_spectrum.model import need
from research.d302_transfer_renewal.model import CaseCap, Core, Count, packed, unpack

DEPTH=256


def endpoint(case,goal,state,meter,charge):
    hosts,values=state
    k=len(case["core"])
    m=len(values)-1
    charge(2*len(values))
    need(len(set(values))==len(values),"injective ordinary endpoint required")
    slots=[iter(goal["pools"][u]) for u in case["core"]]
    targets={u:u for u in case["core"]}
    labels=dict(zip(case["core"],values[:k],strict=True))
    for i,(token,host) in enumerate(zip(case["tokens"],hosts,strict=True)):
        charge()
        vertex=next(slots[host],None)
        need(vertex is not None,"exact host roster")
        targets[token]=vertex
        labels[vertex]=values[k+i]
    row=goal["row"]
    need(set(labels)==set(row["graph"]["vertices"]),"literal original slots")
    reversed_complement={row["reverse_map"][u]:m-label for u,label in labels.items()}
    for graph,values,seal in ((row["graph"],labels,row["digest"]),
                             (row["reversed"],reversed_complement,row["reverse_digest"])):
        meter.named+=1
        need(meter.named<=meter.limits["named_evaluations"],"protected checker ceiling")
        charge(1+len(values)+len(graph["edges"]))
        need(verify_certificate(graph,values,seal)["valid"],"unchanged checker exact original")
    return dict(case=row["case"],original_digest=row["digest"],reverse_digest=row["reverse_digest"],
                name_map=targets,labels=labels,reversed_complement=reversed_complement)


def features(x,core,charge):
    hosts,coords=x
    charge(len(hosts)+len(coords)+core.k)
    q=[0]*core.k
    for u in hosts:
        q[u]+=1
    return tuple(q),core.N-len(set(coords))


def priority(q,collisions,goals,charge):
    # Min L1/2 on the outstanding actual quota vectors.
    charge(len(goals)*(len(q)+1))
    shifts=min(sum(abs(p-r) for p,r in zip(q,g,strict=True))//2 for g in goals)
    return 4*shifts+collisions,shifts,collisions


def traverse(case,seed_rows,meter,bounds):
    core=Core(case)
    count=Count(meter,bounds)
    pending={tuple(g["quota"]):g for g in case["goals"]}
    nodes=[]
    seen=set()
    frontier=[]
    results={}
    depth_cut=False
    expanded_by_seed={s:0 for s in seed_rows}
    maximum_depth=0

    def enqueue(state,source,parent,op,depth):
        nonlocal maximum_depth
        need(core.valid(state,count),"legal generated compact spectrum")
        key=(source,core.key(state,count))
        count()
        if key in seen:
            return
        seen.add(key)
        q,collisions=features(state,core,count)
        slot=len(nodes)
        nodes.append((state,source,parent,op,depth,q,collisions))
        maximum_depth=max(maximum_depth,depth)
        if not collisions and q in pending:
            goal=pending[q]
            record=endpoint(case,goal,state,meter,count)
            chain=[]
            cursor=slot
            while cursor is not None:
                current,_,cursor,move,_,_,c=nodes[cursor]
                count(1+core.N)
                chain.append(dict(state=packed(current),operation=move,collisions=c))
            record["steps"]=list(reversed(chain))
            record["source"]=source
            record["depth"]=depth
            record["renewals"]=sum((x["operation"] or {}).get("kind")=="R" for x in chain)
            record["classification"]="T_ONLY_"+source if not record["renewals"] else "USES_R_"+source
            results[record["case"]]=record
            del pending[q]
        if pending:
            score=(-1,0,0) if depth==0 else priority(q,collisions,pending,count)
            count(max(1,len(frontier).bit_length()))
            heappush(frontier,(score,depth,slot))

    try:
        for source,value in seed_rows.items():
            count(1,"generated")
            enqueue(unpack(value),source,None,None,0)
        while pending and frontier:
            count(max(1,len(frontier).bit_length()))
            score,depth,slot=heappop(frontier)
            state,source,_,_,_,q,collisions=nodes[slot]
            actual=(-1,0,0) if depth==0 else priority(q,collisions,pending,count)
            if score!=actual:
                count(max(1,len(frontier).bit_length()))
                heappush(frontier,(actual,depth,slot))
                continue
            if depth>=DEPTH:
                depth_cut=True
                continue
            count(1,"expanded")
            expanded_by_seed[source]+=1
            for child,operation in core.neighbors(state,count):
                enqueue(child,source,slot,operation,depth+1)
                if not pending:
                    break
    except CaseCap as stop:
        reason=str(stop)
    else:
        reason="all frozen goals supplied" if not pending else ("depth stop" if depth_cut else "restricted frontier returned")
    return dict(case=case["key"],status="PROVISIONAL_SUPPLIED" if not pending else "INCOMPLETE",
                reason=reason,counters=count.record(),distinct=len(seen),maximum_depth=maximum_depth,
                expanded_by_seed=expanded_by_seed,goals={g["row"]["case"]:
                "PROVISIONAL" if g["row"]["case"] in results else "INCOMPLETE" for g in case["goals"]},
                histories=results)
