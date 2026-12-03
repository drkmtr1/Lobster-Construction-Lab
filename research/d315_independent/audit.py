"""Independent literal audit. No import of D315 candidate generation."""
from itertools import product
from lcl.verify import verify_certificate
from research.d314_mirror import audit as literal


def need(value,label):
    if not value:
        raise ValueError(label)


def frame_data(row,frame,budget):
    actual=tuple(map(tuple,frame["pairs"]))
    state=literal.unpack(row,actual,budget)
    need(state is not None and state["pairs"]==actual,"literal named pair orientation")
    raw=frame["opposite"]
    budget.charge(35*len(row["original"]["vertices"]))
    need(set(raw)==set(state["pool"]) and all(tuple(xs)==state["pool"][v][:len(xs)] for v,xs in raw.items()),
         "declared actual opposite siblings")
    same=[(v,x) for v,xs in state["pool"].items() for x in xs if x not in raw[v]]
    need([sum(state["phase"][v]==lane for v,x in same) for lane in (0,1)]==list(state["need"]),
         "exact same-phase quotas")
    d=[(1+len(raw.get(v,())),1+len(raw.get(u,()))) for u,v in actual]
    r=[a+b-2 for a,b in d]
    q=r[::-1]
    S=[]
    step=0
    for (a,b),n in zip(d,q,strict=True):
        S.append(step)
        step+=a+b+n
    need(S==frame["S"] and q==frame["q"],"independent mirrored sum word")
    return state,raw,same,d,r,q,S


def validate_frames(row,mask,frames,budget):
    best=None
    for state in literal.direct_matchings(row,budget):
        edges={frozenset(e) for e in state["pairs"]}
        bits=tuple(int(frozenset(e) in edges) for e in row["core_edges"])
        if best is None or bits<best[0]:
            best=(bits,edges,state)
    need(best is not None and best[0]==tuple(mask),"independent first actual lex matching")
    _,edges,state=best
    count_order=lambda x:tuple(len(x[v]) for v in row["core"])
    choices=list(literal.direct_counts(state,budget))
    extremes={count_order(min(choices,key=count_order)),count_order(max(choices,key=count_order))}
    names={v:tuple(sorted(p)) for v,p in enumerate(state["pairs"])}
    k=len(names)
    adj={v:set() for v in names}
    for u,v in state["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    best_path=None
    for root in adj:
        queue=[(root,)]
        for path in queue:
            budget.charge(15*k)
            key=(-len(path),tuple(names[x] for x in path))
            if best_path is None or key<best_path[0]:
                best_path=(key,path)
            queue.extend(path+(v,) for v in adj[path[-1]] if v not in path)
    expected_orders=set()
    for path in (best_path[1],best_path[1][::-1]):
        empty=list(range(1,k))
        order=[None]*k
        order[0]=names[path[0]]
        for i,p in enumerate(path):
            budget.charge(12*k)
            others=sorted(adj[p]-set(path),key=names.get)
            if i+1<len(path):
                others.append(path[i+1])
            for w in others:
                order[empty.pop(-1 if i%2==0 else 0)]=names[w]
        expected_orders.add(tuple(order))
    seen=set()
    for frame in frames:
        budget.charge(20*k)
        need({frozenset(p) for p in frame["pairs"]}==edges,"unchanged exact selected matching")
        frame_data(row,frame,budget)
        seen.add((tuple(tuple(sorted(p)) for p in frame["pairs"]),count_order(frame["opposite"])))
    need(seen=={(o,v) for o in expected_orders for v in extremes} and len(seen)==len(frames),
         "independently reconstructed frame extrema and orders")


def coordinates(state,raw,d,r,S,corners,turn,B,C,budget):
    k=len(d)
    K,eps=state["K"],state["eps"]
    budget.charge(70*k+20*sum(r))
    need(len(corners)==len(turn)==len(B)==len(C)==k and
         all(type(x) is int and x in (0,1) for x in (*corners,*turn)) and
         all(type(x) is int for x in (*B,*C)),"literal integer placement")
    lanes=[[None]*(K+eps),[None]*K]
    actual_sums=[]
    for i,(p0,p1) in enumerate(state["pairs"]):
        expected=2*K-1-S[i]-r[i] if turn[i] else S[i]
        need(B[i]+C[i]==expected,"literal exact odd sum start")
        actual_sums.append(expected)
        for lane,start,host,other in ((0,B[i],p0,p1),(1,C[i],p1,p0)):
            ext=list(raw.get(other,()))
            if turn[i]:
                ext.reverse()
            names=[host,*ext] if corners[i]==lane else [*ext,host]
            need(len(names)==d[i][lane] and 0<=start<=len(lanes[lane])-len(names),"literal bounds")
            need(all(x is None for x in lanes[lane][start:start+len(names)]),"literal lane overlap")
            lanes[lane][start:start+len(names)]=names
    fixed,free={},{}
    for lane,vertices in enumerate(lanes):
        for j,v in enumerate(vertices):
            x=2*j if lane==0 else 2*K-1-2*j
            if v is None:
                free[x]=(lane,j)
            else:
                need(v not in fixed,"one slot per actual vertex")
                fixed[v]=x
    return fixed,free,actual_sums


def literal_geometry(row,data,corners,turn,B,C,budget):
    state,raw,same,d,r,q,S=data
    fixed,free,starts=coordinates(state,raw,d,r,S,corners,turn,B,C,budget)
    k=len(d)
    budget.charge(700+42*len(row["original"]["vertices"]))
    idx={v:i for i,p in enumerate(state["pairs"]) for v in p}
    odds=[]
    even=[]
    signed=[]
    for a,b in row["original"]["edges"]:
        if a in fixed and b in fixed:
            delta=fixed[b]-fixed[a]
            if delta%2:
                odds.append(abs(delta))
            else:
                need(a in idx and b in idx,"literal same-lane connector roles")
                if idx[a]>idx[b]:
                    a,b=b,a
                    delta=-delta
                signed.append(delta//2 if fixed[a]%2==0 else -delta//2)
                even.append(abs(delta))
    need(len(even)==k-1 and sorted(odds)==list(range(1,2*state["K"],2)),"literal full odd spectrum")
    need(len(same)==len(free),"literal isolate name inventory")
    missing=set(range(2,2*(state["K"]+state["eps"]),2))-set(even)
    return dict(fixed=fixed,free=free,even=even,odds=odds,missing=missing,same=same,
                signed=signed,starts=starts)


def common_slots(data,B,C,turn):
    state,raw,same,d,r,q,S=data
    if any(turn) or B[0]!=0 or C[0]!=0:
        return None
    E=B[1:]+[state["K"]+state["eps"]]
    O=C[1:]+[state["K"]]
    h=[]
    for i,(m,n) in enumerate(d):
        a,b=E[i]-B[i]-m,O[i]-C[i]-n
        if i==len(d)-1:
            a-=state["eps"]
        if min(a,b)<0 or a+b!=q[i]:
            return None
        h.append(a)
    return h if sum(h)==state["need"][0]-state["eps"] else None


def certify(row,frame,cert,budget):
    data=frame_data(row,frame,budget)
    B,C,turn=cert["B"],cert["C"],cert["reflected"]
    L=literal_geometry(row,data,cert["corners"],turn,B,C,budget)
    budget.charge(500+45*len(row["original"]["vertices"]))
    need(L["starts"]==cert["starts"] and L["signed"]==cert["signed"] and
         sorted(d//2 for d in L["missing"])==cert["missing"] and
         sorted(L["free"].values())==cert["slots"],"literal slot and signed ownership receipt")
    common=common_slots(data,B,C,turn)
    groups=len(B)
    K=data[0]["K"]
    eps=data[0]["eps"]
    p=[b-B[0] for b in B]
    anchors=[]
    for x in range(K+eps):
        budget.charge(14*groups,"trials")
        if all(0<=x+p[i]<=K+eps-e and 0<=L["starts"][i]-x-p[i]<=K-o
               for i,(e,o) in enumerate(data[3])):
            anchors.append(x)
    need(bool(anchors) and cert["anchor"]==[anchors[0],anchors[-1]] and cert["potentials"]==p,
         "independent direct inverse anchor readback")
    need((common is not None)==(cert["menu"]=="C") and common==cert["h"],"exact C/T separation")
    labels=cert["labels"]
    need(L["fixed"]=={v:labels[v] for v in L["fixed"]} and
         {labels[x] for _,x in L["same"]}==set(L["free"]),"literal reserved and isolate alphabets")
    need(len(cert["allocation"])==len(L["same"]) and
         {r["leaf"]:(r["host"],tuple(r["slot"]),r["weight"]) for r in cert["allocation"]}==
         {x:(v,L["free"][labels[x]],abs(labels[x]-labels[v])//2) for v,x in L["same"]},
         "actual isolate host receipts")
    need(literal.direct_allocate(L,budget) is not None,"independent physical host slot allocation")
    orders=[sorted(range(groups),key=B.__getitem__),sorted(range(groups),key=C.__getitem__)]
    need(orders==cert["lane_orders"],"exact physical lane order")
    extreme=2*((len(labels)-1)//2)
    owner=[(u,v) for u,v in row["original"]["edges"] if abs(labels[u]-labels[v])==extreme]
    edge_kind=None if not owner else ("isolate" if any(labels[x] in L["free"] for x in owner[0]) else "connector")
    need((not owner and cert["max_even_edge"] is None or len(owner)==1 and tuple(cert["max_even_edge"])==owner[0])
         and cert["max_even_owner"]==edge_kind,"actual maximum even owner")
    rev={row["reverse_map"][v]:len(labels)-1-x for v,x in labels.items()}
    need(rev==cert["reverse"],"literal named reversal")
    checks=[]
    weights=[]
    for side,mapping in (("original",labels),("reverse",rev)):
        budget.charge(85*len(labels)**2)
        g=row[side]
        w=[abs(mapping[v]-mapping[u]) for u,v in g["edges"]]
        need(sorted(w)==list(range(1,len(labels))),"direct actual graceful differences")
        result=verify_certificate(g,mapping,row[side+"_digest"])
        budget.meter.named+=1
        need(result["valid"],"unchanged original-target verifier")
        checks.append(result["graph_digest"])
        weights.append(w)
    return dict(identities=checks,differences=weights,odd=L["odds"],even_connectors=L["even"])


def ensure_c_negative(row,frame,budget):
    data=frame_data(row,frame,budget)
    state,raw,same,d,r,q,S=data
    k=len(d)
    n=0
    for h in literal.direct_gaps(q,state["need"][0]-state["eps"],budget):
        B,C=[],[]
        u=v=0
        for i,(a,b) in enumerate(d):
            B.append(u)
            C.append(v)
            u,v=u+a+h[i],v+b+q[i]-h[i]
        for corners in product((0,1),repeat=k):
            budget.charge(12+k,"trials")
            L=literal_geometry(row,data,corners,(0,)*k,B,C,budget)
            n+=1
            if len(set(L["even"]))==k-1:
                need(literal.direct_allocate(L,budget) is None,"independent C audit found a missed witness")
    return n
