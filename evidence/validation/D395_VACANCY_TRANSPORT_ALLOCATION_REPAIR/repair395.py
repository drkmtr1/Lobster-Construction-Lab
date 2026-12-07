"""Exact D395 supplied-geometry core, matching and physical repair primitives."""
from collections import defaultdict

from cyclic392 import pack, identity
from cleancut389 import adjacency, graph_of
from lcl.verify import verify_graph, verify_certificate


def cursor(meter, **fields):
    meter.frontier.pending.update(fields)


def emit_charged(meter, emit, row):
    meter.event("serialize-receipt", 32768, row["event"])
    emit(row)


def changed(g, edits):
    new = list(g)
    for j, amount in edits:
        new[j] += amount
    return tuple(new)


def deficit(g, G):
    return sum(max(x-y,0) for x,y in zip(g,G,strict=True))


def marks_from(order, gaps):
    prefix = 0
    ranks = {}
    for i,u in enumerate(order):
        prefix += gaps[i]
        ranks[u] = i + prefix
    return ranks


def gap_start(g, j):
    return j + sum(g[:j])


def validate(rec, meter):
    meter.event("validate-frozen-source-and-topology", 524288)
    T, Q, H = (rec[k] for k in ("target","source","H"))
    if not 3 <= len(T["vertices"]) <= 20 or len(Q["vertices"]) != len(T["vertices"])-1:
        raise ValueError("wrong actual order")
    if (not verify_graph(T)["valid"] or identity(T)!=rec["digest"]
        or not verify_certificate(Q,rec["source_labels"])["valid"] or identity(Q)!=rec["source_digest"]
        or not verify_certificate(H,rec["base_labels"])["valid"] or identity(H)!=rec["H_digest"]):
        raise ValueError("wrong bound original and independent sources")
    z = rec["deleted"]
    adj = adjacency(T["vertices"],T["edges"])
    if adj[z] != [rec["attachment"]] or delete(T,z) != Q:
        raise ValueError("wrong literal independently deleted source")
    core = sorted(v for v, adjv in adj.items() if len(adjv)>1)
    if core != rec["core"] or marks_from(rec["mark_order"],rec["gaps"]) != rec["marks"]:
        raise ValueError("wrong actual marked source core geometry")
    if {u:rec["source_labels"][u] for u in core} != rec["marks"]:
        raise ValueError("wrong supplied marked ranks")
    leaves = [v for v in adj if len(adj[v])==1]
    if [row["removed"] for row in rec["singles"]] != [[u] for u in sorted(leaves)]:
        raise ValueError("wrong actual single deletion menu")
    if (sum(rec["gaps"])+len(core)!=len(Q["vertices"])
        or len(rec["gaps"])>11 or sum(rec["gaps"])+1>14
        or {u:sum(v not in core for v in adj[u]) for u in core}!=rec["target_quotas"]):
        raise ValueError("invalid bound literal quotas or resource size")
    return adj, [e for e in T["edges"] if all(u in core for u in e)]


def delete(graph, z):
    return graph_of([v for v in graph["vertices"] if v!=z],[e for e in graph["edges"] if z not in e])


def pools(graph, marks):
    adj = adjacency(graph["vertices"],graph["edges"])
    return {u:sorted(x for x in adj[u] if x not in marks) for u in sorted(marks)}


def resources(graph,h,bedges):
    b = len(graph["edges"])
    d = [abs(h[u]-h[v]) for u,v in bedges]
    if len(set(d)) != len(d):
        return None
    R = sorted(set(range(b+1))-set(h.values()))
    W = sorted(set(range(1,b+1))-set(d))
    by_host = pools(graph,h)
    if len(R) != len(W) or len(R) != sum(map(len,by_host.values())):
        raise ValueError("mismatched actual resource inventories")
    return (R,W,by_host)


def maximum_screen(m,h,bedges,by_host):
    ends = [next((u for u,y in h.items() if y==a),None) for a in (0,m)]
    if all(u is not None for u in ends):
        return set(ends) in [set(e) for e in bedges], ends
    if all(u is None for u in ends):
        return False,ends
    u = next(x for x in ends if x is not None)
    return bool(by_host[u]),ends


def numerical_realization(rec,G,lineage):
    g = rec["gaps"]
    old = rec["source_labels"]
    if len(lineage)==1:
        p = None
        holes = [gap_start(G,lineage[0])]
    else:
        i,j,k = lineage
        p = gap_start(g,i)
        holes = [gap_start(G,j),gap_start(G,k)+int(k==j)]
    omit = next((v for v,y in old.items() if y==p),None)
    if p is not None and (omit is None or omit in rec["core"]):
        raise ValueError("transport omitted a marked or nonexistent old rank")
    remaining = sorted((y,v) for v,y in old.items() if y!=p)
    universe = [x for x in range(len(rec["target"]["vertices"])) if x not in holes]
    actual = {v:x for (_,v),x in zip(remaining,universe,strict=True)}
    if {u:actual[u] for u in rec["core"]}!=marks_from(rec["mark_order"],G):
        raise ValueError("transport history did not realize its declared marks")
    return p,holes,omit,actual


def initialize_partial(rec,G,lineage,h,res,meter):
    meter.event("construct-source-derived-partial", 32768, lineage)
    p,holes,omit,labels = numerical_realization(rec,G,lineage)
    rows = defaultdict(list)
    old_by_d={}
    old=rec["source_labels"]
    for u,v in rec["source"]["edges"]:
        meter.event("literal-old-edge-weight", 160, (u,v))
        if omit in (u,v):
            continue
        d=abs(labels[u]-labels[v])
        anchor=(u in h and v in h)
        if anchor:
            leaf=None
            host=None
        else:
            host,leaf = (u,v) if u in h else (v,u)
            if host not in h or leaf in h:
                raise ValueError("unmarked edge not an actual leaf")
        rows[d].append((not anchor,leaf,host))
        old_by_d[abs(old[u]-old[v])]=d-abs(old[u]-old[v])
    discarded=[]
    M0=[]
    for d, items in sorted(rows.items()):
        items.sort()
        for index,(pendant,leaf,host) in enumerate(items):
            if not pendant and index:
                raise ValueError("colliding marked owner reached partial initialization")
            if index:
                discarded.append([leaf,labels[leaf],d,host])
            elif pendant:
                M0.append((labels[leaf],d,host))
    R,W,q=res
    if (any(x not in R or d not in W for x,d,u in M0)
        or len({x for x,d,u in M0})!=len(M0) or len({d for x,d,u in M0})!=len(M0)
        or any(sum(u==host for x,d,u in M0)>len(pool) for host,pool in q.items())):
        raise ValueError("illegal partial source-derived receipts")
    defect=len(R)-len(M0)
    if len(lineage)==1:
        descents=[d for d in range(1,len(old)-1) if (old_by_d[d],old_by_d[d+1])==(1,0)]
        if len(descents)+1!=defect or len(descents)!=len(discarded):
            raise ValueError("literal 10 count disagrees with exact deficit")
    else:
        descents=None
        if 2+len(discarded)!=defect:
            raise ValueError("incorrect transported partial deficit")
    return {"removed_rank":p,"removed_name":omit,"holes":holes,"old_stretched":labels,
            "matching":sorted(M0),"discarded":discarded,"deficit":defect,
            "descents":descents,"exposed_labels":sorted(set(R)-{x for x,d,u in M0}),
            "exposed_weights":sorted(set(W)-{d for x,d,u in M0})}


def edge_rows(res,h,meter,cut=None,w=None):
    R,W,by_host=res
    meter.event("residual-row-index", 4096,(len(R),len(W)))
    out=[]
    for x in R:
        cursor(meter,residual_label=x,proposed=None)
        for u,names in by_host.items():
            cursor(meter,proposed=(x,None,u))
            meter.event("actual-physical-option",96,(x,u))
            d=abs(x-h[u])
            if names and d in W and (cut is None or (min(x,h[u])<cut<=max(x,h[u]))==(d>=w)):
                out.append((x,d,u))
    return out


def projected_hall(R,W,options,meter):
    neighbor={x:sorted({d for a,d,u in options if a==x}) for x in R}
    mate={}
    for x in sorted(R,key=lambda a:(len(neighbor[a]),a)):
        touched=set()
        reached=set()
        def visit(a):
            reached.add(a)
            for d in neighbor[a]:
                cursor(meter,residual_label=a,proposed=(a,d,None))
                meter.event("projected-Hall-probe",96,(a,d))
                if d in touched:
                    continue
                touched.add(d)
                if d not in mate or visit(mate[d]):
                    mate[d]=a
                    return True
            return False
        if not visit(x):
            if len(touched)>=len(reached):
                raise ValueError("invalid projected Hall observation")
            return {"rows":sorted(reached),"neighbors":sorted(touched)}
    return None


def solve_fiber(res,h,meter,cut=None,w=None):
    """Sound forcing/Hall then exact remaining-magnitude-bitmask and color quotas."""
    R0,W0,by_host=res
    R,W=set(R0),set(W0)
    q={u:len(l) for u,l in by_host.items()}
    forced=[]
    meter.frontier.in_progress=forced
    cursor(meter,residual_labels=R0,residual_weights=W0,remaining=q.copy(),mask=None,
           residual_label=None,proposed=None,allocation_phase="options")
    opts=edge_rows(res,h,meter,cut,w)
    def stats(status,detail=None,**counts):
        return {"status":status,"forced":forced.copy(),"detail":detail,**counts}
    while True:
        cursor(meter,allocation_phase="reduce",residual_labels=sorted(R),residual_weights=sorted(W),
               remaining=q.copy(),mask=None,residual_label=None,proposed=None)
        meter.event("reduce-physical-resources", 4096,len(opts))
        available=[]
        for row in opts:
            cursor(meter,proposed=row)
            meter.event("reduce-option-active",96,row)
            x,d,u=row
            if x in R and d in W and q[u]:
                available.append(row)
        opts=available
        bx={x:[] for x in R}
        bw={d:[] for d in W}
        hostR={u:set() for u in q}
        hostW={u:set() for u in q}
        for row in opts:
            x,d,u=row
            bx[x].append(row)
            bw[d].append(row)
            hostR[u].add(x)
            hostW[u].add(d)
        missing_r=sorted(x for x in bx if not bx[x])
        missing_w=sorted(d for d in bw if not bw[d])
        if missing_r or missing_w:
            return None,stats("EMPTY_RESOURCE",{"labels":missing_r,"weights":missing_w})
        shortage=[u for u,n in q.items() if n>min(len(hostR[u]),len(hostW[u]))]
        if shortage:
            return None,stats("HOST_CAPACITY",shortage)
        singles=sorted({rows[0] for rows in (*bx.values(),*bw.values()) if len(rows)==1})
        if not singles:
            break
        x,d,u=singles[0]
        cursor(meter,proposed=(x,d,u))
        meter.event("forced-literal-row",512,(x,d,u))
        forced.append((x,d,u))
        R.remove(x)
        W.remove(d)
        q[u]-=1
    R=sorted(R,key=lambda x:(len(bx[x]),x))
    W=sorted(W)
    cursor(meter,allocation_phase="hall",residual_labels=R,residual_weights=W,remaining=q.copy(),
           residual_label=None,mask=None,proposed=None)
    meter.event("projected-Hall-index",8192,(len(R),len(W)))
    H=projected_hall(R,W,opts,meter)
    if H is not None:
        return None,stats("HALL",H)
    order=sorted(q)
    col={d:1<<i for i,d in enumerate(W)}
    host={u:i for i,u in enumerate(order)}
    active=[[(d,u,col[d],host[u]) for x,d,u in bx[a]] for a in R]
    stack=list(forced)
    meter.frontier.in_progress=stack
    negative=set()
    counts=dict(keys=0,hits=0,transitions=0)
    def seek(mask,qv):
        i=mask.bit_count()
        x=R[i] if i<len(R) else None
        key=(mask,qv)
        cursor(meter,allocation_phase="DP",residual_label=x,mask=mask,remaining=qv,proposed=None)
        meter.event("quota-memo-probe",256,key)
        if key in negative:
            counts["hits"]+=1
            return False
        meter.state("quota-key",key)
        counts["keys"]+=1
        if x is None:
            return not any(qv)
        for d,u,bit,j in active[i]:
            row=(x,d,u)
            cursor(meter,residual_label=x,mask=mask,remaining=qv,proposed=row)
            meter.event("quota-transition",384,row)
            counts["transitions"]+=1
            if not mask&bit and qv[j]:
                stack.append(row)
                more=qv[:j]+(qv[j]-1,)+qv[j+1:]
                if seek(mask|bit,more):
                    return True
                stack.pop()
                cursor(meter,residual_label=x,mask=mask,remaining=qv,proposed=None)
        negative.add(key)
        return False
    good=seek(0,tuple(q[u] for u in order))
    M=sorted(stack) if good else None
    return M,stats("POSITIVE" if good else "DP_NEGATIVE",None,**counts)


def assign(h,res,M):
    output=h.copy()
    for u,names in res[2].items():
        x=sorted(a for a,d,v in M if u==v)
        output.update(zip(names,x,strict=True))
    return output


def repair_components(M0,M,meter):
    meter.event("literal-alternating-repair",32768,(len(M0),len(M)))
    canceled=set(M0)&set(M)
    tagged={(sign,x,d,u) for sign, rows in (("-",M0),("+",M))
            for x,d,u in rows if (x,d,u) not in canceled}
    incidence=defaultdict(list)
    for e in sorted(tagged):
        _,x,d,_=e
        incidence[(0,x)].append(e)
        incidence[(1,d)].append(e)
    result=[]
    while tagged:
        endpoint=min((v for v in incidence if len(incidence[v])==1 and incidence[v][0] in tagged),
                     default=None)
        if endpoint is None:
            endpoint=min(v for v in incidence if any(e in tagged for e in incidence[v]))
        is_path=len(incidence[endpoint])==1
        u=endpoint
        walk=[]
        balance=defaultdict(int)
        while True:
            options=[e for e in incidence[u] if e in tagged]
            if not options:
                break
            e=options[0]
            tagged.remove(e)
            sign,x,d,host=e
            u=(1,d) if u[0]==0 else (0,x)
            walk.append(e)
            balance[host]+=1 if sign=="+" else -1
        result.append({"kind":"path" if is_path else "cycle","endpoints":[endpoint,u],"arcs":walk,
                       "net":{k:v for k,v in sorted(balance.items()) if v}})
    if sum(c["kind"]=="path" for c in result)!=len(M)-len(M0):
        raise ValueError("alternating decomposition deficit")
    return result


def preserve_weight_hosts(partial,h,host,meter):
    """Exact one-defect reachability with fixed already-paid weight owners."""
    if partial["deficit"]!=1:
        return None
    [start]=partial["exposed_labels"]
    [w]=partial["exposed_weights"]
    allowed={start}|{x for x,d,u in partial["matching"]}
    arcs=defaultdict(list)
    meter.event("weight-host-reflection-index",4096,start)
    for x,d,u in partial["matching"]:
        meter.event("old-weight-host-reflection",96,(x,d,u))
        y=2*h[u]-x
        if y in allowed and y!=x:
            arcs[y].append((x,d,u))
    queue=[(start,[])]
    seen={start}
    for x,trace in queue:
        meter.event("weight-host-path-probe",192,x)
        if abs(x-h[host])==w:
            return {"steps":trace,"finish":(x,w,host)}
        for y,d,u in arcs[x]:
            if y not in seen:
                seen.add(y)
                queue.append((y,trace+[(x,y,d,u)]))
    return None
