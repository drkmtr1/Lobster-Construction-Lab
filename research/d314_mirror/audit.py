"""Independent direct lane-list, actual host-slot and complete-menu audits."""
from itertools import combinations, permutations, product
from lcl.verify import verify_certificate


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def unpack(row,pairs,budget):
    original=row["original"]
    vertices=original["vertices"]
    budget.charge(70*len(vertices)**2)
    actual_edges={frozenset(e) for e in original["edges"]}
    matching={frozenset(p) for p in pairs}
    members={v:pos for pos,pair in enumerate(pairs) for v in pair}
    require(len(members)==2*len(pairs) and len(matching)==len(pairs) and
            matching<=actual_edges and set(row["core"])<=members.keys(),"audit literal core saturation")
    todo=list(original["edges"])
    phase={vertices[0]:0}
    while todo:
        pending=[]
        for u,v in todo:
            if u not in phase and v not in phase:
                pending.append((u,v))
            else:
                if v in phase and u not in phase:
                    u,v=v,u
                value=phase[u]^int(frozenset((u,v)) in matching)
                require(phase.get(v,value)==value,"audit actual edge phases")
                phase[v]=value
        require(len(pending)<len(todo),"audit graph connected")
        todo=pending
    pool={v:tuple(x for x in xs if x not in members) for v,xs in row["pools"].items()}
    counts=[0,0]
    for v,xs in pool.items():
        counts[phase[v]]+=len(xs)
    eps=len(vertices)%2
    if not eps and (counts[0]%2 or counts[1]%2):
        return None
    if eps and counts[0]%2==0:
        phase={v:1-x for v,x in phase.items()}
        counts.reverse()
    edges=[(members[u],members[v]) for u,v in original["edges"]
           if u in members and v in members and members[u]!=members[v]]
    require(len(edges)==len(pairs)-1,"audit quotient tree order")
    slots=(counts[0]+eps)//2,counts[1]//2
    return dict(pairs=tuple(tuple(sorted(p,key=phase.get)) for p in pairs),phase=phase,
                edges=edges,pool=pool,need=slots,K=len(vertices)//2,eps=eps)


def direct_matchings(row,budget):
    if len(row["original"]["vertices"])==2:
        budget.charge(4,"matching")
        yield unpack(row,row["original"]["edges"],budget)
        return
    neighbors={v:set() for v in row["core"]}
    for u,v in row["core_edges"]:
        neighbors[u].add(v)
        neighbors[v].add(u)
    def choose(left,pairs):
        budget.where["covered"]=pairs
        budget.charge(9+5*len(left))
        if not left:
            budget.charge(10,"matching")
            state=unpack(row,pairs,budget)
            if state is not None:
                yield state
            return
        v,*rest=left
        for w in rest:
            budget.charge(5)
            if w in neighbors[v]:
                yield from choose([x for x in rest if x!=w],pairs+[(v,w)])
        if row["pools"][v]:
            yield from choose(rest,pairs+[(v,row["pools"][v][0])])
    yield from choose(list(row["core"]),[])


def direct_counts(state,budget):
    by_phase=[[(u,x) for u,xs in state["pool"].items() if state["phase"][u]==lane for x in xs] for lane in (0,1)]
    mats=[]
    for lane in (0,1):
        table=[]
        actual=by_phase[lane]
        r=len(actual)-state["need"][lane]
        for chosen in combinations(actual,r):
            budget.charge(8+len(actual),"surplus")
            data={u:tuple(x for y,x in chosen if u==y) for u in state["pool"] if state["phase"][u]==lane}
            if all(xs==state["pool"][u][:len(xs)] for u,xs in data.items()):
                table.append(data)
        mats.append(table)
    for a,b in product(*mats):
        budget.charge(10+len(a)+len(b),"surplus")
        yield a|b


def direct_sweeps(state,budget):
    n=len(state["pairs"])
    edges=state["edges"]
    adj={i:set() for i in range(n)}
    for u,v in edges:
        adj[u].add(v)
        adj[v].add(u)
    inner={i for i in adj if len(adj[i])>=2}
    seen=set()
    for u in range(n):
        for v in range(n):
            budget.where["endpoint_pair"]=(u,v)
            budget.charge(18*n)
            path=[u]
            def route(parent,z):
                if z==v:
                    return True
                for child in sorted(adj[z]-{parent}):
                    path.append(child)
                    if route(z,child):
                        return True
                    path.pop()
                return False
            require(route(None,u),"audit actual backbone path")
            if not inner<=set(path):
                continue
            rows=[]
            for z in path:
                off=sorted(adj[z]-set(path))
                for _ in off:
                    budget.charge(3)
                rows.append(list_bounded_perms(off,budget))
            for group in product(*rows):
                budget.charge(11*n,"orders")
                indices=[None]*n
                indices[0]=u
                avail=list(range(1,n))
                for step,(z,extras) in enumerate(zip(path,group,strict=True)):
                    marks=list(extras)+([path[step+1]] if step+1<len(path) else [])
                    for x in marks:
                        indices[avail.pop(-1 if step%2==0 else 0)]=x
                order=tuple(indices)
                if order not in seen:
                    seen.add(order)
                    yield order


def list_bounded_perms(values,budget):
    out=[]
    for p in permutations(values):
        budget.charge(4+len(values))
        out.append(p)
    return out


def direct_gaps(q,needed,budget):
    # Choose actual even positions within the linear string of all mirrored slots.
    owners=[i for i,n in enumerate(q) for _ in range(n)]
    for chosen in combinations(range(len(owners)),needed):
        budget.where["direct_gap_positions"]=chosen
        budget.charge(10+len(q)+len(owners),"trials")
        h=[0]*len(q)
        for pos in chosen:
            h[owners[pos]]+=1
        # Canonicalize each gap to its first h entries. No distribution is lost.
        at=0
        key=[]
        for x,n in zip(h,q,strict=True):
            key.extend(range(at,at+x))
            at+=n
        if tuple(key)==chosen:
            yield h


def slots(row,state,order,opposite,corners,gaps,budget):
    n=len(order)
    b=state["K"]
    eps=state["eps"]
    budget.charge(550+65*len(row["original"]["vertices"]))
    groups=[state["pairs"][i] for i in order]
    q=list(reversed([len(opposite.get(v,()))+len(opposite.get(w,())) for v,w in groups]))
    require(len(gaps)==n and sum(gaps)==state["need"][0]-eps and
            all(0<=x<=y for x,y in zip(gaps,q,strict=True)),"audit direct gap capacities")
    lanes=[[],[]]
    for i,(p0,p1) in enumerate(groups):
        for lane,(v,w) in enumerate(((p0,p1),(p1,p0))):
            names=list(opposite.get(w,()))
            front=(corners[i]==lane)
            lanes[lane].extend([v]+names if front else names+[v])
            lanes[lane].extend([None]*(gaps[i] if lane==0 else q[i]-gaps[i]))
    if eps:
        lanes[0].append(None)
    require([len(x) for x in lanes]==[b+eps,b],"audit lane dimensions")
    fixed={}
    free={}
    for lane,names in enumerate(lanes):
        for i,name in enumerate(names):
            label=2*i if lane==0 else 2*b-1-2*i
            if name is None:
                free[label]=(lane,i)
            else:
                require(name not in fixed,"audit repeated physical vertex")
                fixed[name]=label
    parity=[[],[]]
    root_edge={}
    for u,v in row["original"]["edges"]:
        if u in fixed and v in fixed:
            d=abs(fixed[u]-fixed[v])
            parity[d%2].append(d)
            if d%2==0:
                root_edge[frozenset((u,v))]=d//2
    require(sorted(parity[1])==list(range(1,2*b,2)),"direct actual odd spectrum")
    missing=set(range(2,2*(b+eps),2))-set(parity[0])
    same=[(v,x) for v,xs in state["pool"].items() for x in xs if x not in opposite.get(v,())]
    return dict(fixed=fixed,free=free,even=parity[0],missing=missing,same=same,owner=root_edge)


def direct_allocate(L,budget):
    available=set(L["free"])
    need=set(L["missing"])
    rows=L["same"]
    chosen={}
    if len(need)!=len(rows) or len(available)!=len(rows):
        return None
    def visit(i):
        budget.where["direct_assignment"]=dict(chosen)
        budget.charge(7+i,"expanded")
        if i==len(rows):
            budget.charge(3,"allocations")
            return not need and not available
        host,leaf=rows[i]
        parent=L["fixed"][host]
        for x in sorted(available):
            budget.charge(9)
            w=abs(x-parent)
            if w in need:
                budget.charge(5,"generated")
                chosen[leaf]=x
                available.remove(x)
                need.remove(w)
                if visit(i+1):
                    return True
                need.add(w)
                available.add(x)
                del chosen[leaf]
        return False
    budget.charge(5,"generated")
    return chosen if visit(0) else None


def certificate(row,cert,budget):
    # The published component order is represented by the ordered actual pairs.
    state=unpack(row,cert["pairs"],budget)
    require(state is not None and tuple(map(tuple,cert["pairs"]))==state["pairs"],"audit pair orientation")
    order=tuple(range(len(state["pairs"])))
    delta=cert["opposite"]
    budget.charge(20*len(row["original"]["vertices"]))
    for u,xs in state["pool"].items():
        require(tuple(delta[u])==xs[:len(delta[u])],"audit named opposite siblings")
    counts=[sum(len(xs) for u,xs in delta.items() if state["phase"][u]==lane) for lane in (0,1)]
    require(counts==[sum(len(xs) for v,xs in state["pool"].items() if state["phase"][v]==lane)-state["need"][lane]
                     for lane in (0,1)],"audit exact opposite quotas")
    require(set(delta)==set(state["pool"]) and len(cert["corners"])==len(order)
            and all(type(x) is int and x in (0,1) for x in cert["corners"])
            and all(type(x) is int for x in cert["h"]),"exact retained corner and isolate configuration")
    mirror=list(reversed([len(delta.get(u,()))+len(delta.get(v,())) for u,v in state["pairs"]]))
    require(cert["q"]==mirror,"independent mirrored capacity inventory")
    direct=slots(row,state,order,delta,cert["corners"],cert["h"],budget)
    labels=cert["labels"]
    require(all(labels[v]==x for v,x in direct["fixed"].items()),"literal block labels")
    expected=set(direct["free"])
    require({labels[leaf] for _,leaf in direct["same"]}==expected,"independent unused isolate slots")
    require(len(direct["even"])==len(set(direct["even"])),"distinct connector spectrum")
    K=state["K"]
    actual_tokens=sorted(direct["free"].values())
    require(actual_tokens==list(map(tuple,cert["isolate_slots"])) and
            sorted(direct["owner"].values())==sorted(cert["connector_halfweights"]) and sorted(d//2 for d in direct["missing"])==cert["missing"],"exact retained inventories")
    def weight(edge):
        return abs(labels[edge[0]]-labels[edge[1]])
    lit=[weight(e) for e in row["original"]["edges"]]
    sums=[]
    for u,v in row["original"]["edges"]:
        if u in direct["fixed"] and v in direct["fixed"] and weight((u,v))%2:
            ev,od=(u,v) if labels[u]%2==0 else (v,u)
            sums.append(labels[ev]//2+(2*K-1-labels[od])//2)
    require(sorted(sums)==[i for i,v in enumerate(cert["odd_sum_word"]) if v=="1"] and
            len(cert["odd_sum_word"])==2*K and set(cert["odd_sum_word"])<={"0","1"},"literal odd sum word crosscheck")
    require(len(cert["allocation"])==len(direct["same"]) and
            {r["leaf"]:(r["host"],tuple(r["token"]),r["halfweight"]) for r in cert["allocation"]}==
            {leaf:(host,direct["free"][labels[leaf]],weight((host,leaf))//2)
             for host,leaf in direct["same"]},"literal named allocation audit")
    require(sorted(lit)==list(range(1,len(labels))),"independent complete edge spectrum")
    require(direct_allocate(direct,budget) is not None,"separate literal host-slot allocation")
    g_sweep=any(test==order for test in direct_sweeps(state,budget))
    idx={v:i for i,pair in enumerate(state["pairs"]) for v in pair}
    owners=[frozenset((u,v)) for u,v in row["original"]["edges"]
            if u in idx and v in idx and idx[u]!=idx[v]]
    require([direct["owner"][pair] for pair in owners]==cert["connector_halfweights"],
            "actual connector half-weight ownership")
    shifts=[direct["owner"][pair]-abs(idx[u]-idx[v]) for pair in owners for u,v in [tuple(pair)]]
    if cert["menu"]=="A":
        budget.charge(6)
        legal=[]
        for h in direct_gaps(mirror,state["need"][0]-state["eps"],budget):
            test=slots(row,state,order,delta,cert["corners"],h,budget)
            if test["owner"]==direct["owner"]:
                legal.append(h)
        require(legal==[list(cert["h"])],"unique inverse ownership by direct gap enumeration")
    is_band=not shifts or len(set(shifts))==1 and 0<=shifts[0]<=len(direct["same"])
    require(cert["menu"]!="A" or g_sweep and is_band and (not shifts or shifts[0]==cert["z"]),
            "independent audit of inverse band ownership")
    require(cert["menu"]!="B" or not(g_sweep and is_band),"B result was also in completed-negative A")
    reverse={row["reverse_map"][v]:len(labels)-1-x for v,x in labels.items()}
    require(reverse==cert["reverse"],"literal reversal and complement")
    checks=[]
    for graph,mapping,name in ((row["original"],labels,"original"),(row["reverse"],reverse,"reverse")):
        budget.charge(100*len(labels)**2)
        budget.meter.named+=1
        test=verify_certificate(graph,mapping,row[name+"_digest"])
        require(test["valid"],"unchanged original-target checker")
        checks.append(test["graph_digest"])
    return dict(literal_differences=lit,checked=checks,sweep=g_sweep,band=is_band)


def complete_negative(row,menu,budget,summary):
    for state in direct_matchings(row,budget):
        counts=list(direct_counts(state,budget))
        n=len(state["pairs"])
        if menu=="A":
            orders=direct_sweeps(state,budget)
        else:
            orders=permutations(range(n))
        for order in orders:
            budget.where["direct_order"]=order
            if menu=="B":
                budget.charge(7+n,"orders")
            rank={v:i for i,v in enumerate(order)}
            d={frozenset((state["pairs"][u][0],state["pairs"][v][0])):abs(rank[u]-rank[v]) for u,v in state["edges"]}
            for op in counts:
                budget.where["direct_opposite"]=op
                r=[sum(len(op.get(v,())) for v in state["pairs"][i]) for i in order]
                q=list(reversed(r))
                for corner in product((0,1),repeat=n):
                    budget.where["direct_corners"]=corner
                    budget.charge(8+n,"trials")
                    for h in direct_gaps(q,state["need"][0]-state["eps"],budget):
                        direct=slots(row,state,order,op,corner,h,budget)
                        summary["structures"]+=1
                        if len(direct["even"])!=len(set(direct["even"])):
                            continue
                        if menu=="A":
                            budget.charge(10+8*n)
                            base={v:p[0] for p in state["pairs"] for v in p}
                            shifts={w-d[frozenset(base[x] for x in pair)] for pair,w in direct["owner"].items()}
                            if len(shifts)>1 or shifts and not 0<=next(iter(shifts))<=len(direct["same"]):
                                continue
                        summary["checked_allocations"]+=1
                        require(direct_allocate(direct,budget) is None,"independent exact menu found a missing positive")
    summary["status"]="COMPLETE_AGREEMENT"
