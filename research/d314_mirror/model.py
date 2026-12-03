"""Exact named component states, inverse geometry and isolate assignment."""
from itertools import product, permutations
from time import perf_counter, process_time

CAP = dict(matching=512, surplus=200_000, orders=100_000, trials=1_000_000,
           generated=8_000_000, expanded=8_000_000, allocations=1_000_000)
SHARES = {"primary":160_000_000,"audit":80_000_000}


class Capped(Exception):
    pass


class Budget:
    def __init__(self,meter):
        self.meter=meter
        self.start=(process_time(),perf_counter())
        self.counts=dict.fromkeys(CAP,0)
        self.events=dict.fromkeys(SHARES,0)
        self.limits=dict(CAP)
        self.phase="primary"
        self.where={}

    def charge(self,n=1,key=None):
        if key and self.counts[key]>=self.limits[key]:
            raise Capped(key)
        if self.events[self.phase]+n>SHARES[self.phase]:
            raise Capped(self.phase+"_events")
        if process_time()-self.start[0]>=212 or perf_counter()-self.start[1]>=420:
            raise Capped("shared_clock")
        self.meter.charge(n)
        self.events[self.phase]+=n
        if key:
            self.counts[key]+=1

    def trace(self):
        return dict(events=dict(self.events),counts=dict(self.counts))


def adjacency(names,edges):
    tree={v:[] for v in names}
    for u,v in edges:
        tree[u].append(v)
        tree[v].append(u)
    return tree


def from_matching(row,pairs,budget):
    g=row["original"]
    budget.charge(60*len(g["vertices"])**2)
    edges=g["edges"]
    if len(g["vertices"])<2:
        raise ValueError("matching boundary consists of at least one edge")
    tree=adjacency(g["vertices"],edges)
    pair_edges={frozenset(e) for e in pairs}
    if len(pair_edges)!=len(pairs) or any(v not in tree or w not in tree[v] for v,w in pairs):
        raise ValueError("literal matched edges")
    member={v:i for i,pair in enumerate(pairs) for v in pair}
    if len(member)!=2*len(pairs) or any(len(tree[v])>1 and v not in member for v in tree):
        raise ValueError("nonleaf saturation")
    walk=[g["vertices"][0]]
    phase={walk[0]:0}
    for u in walk:
        for v in tree[u]:
            if v not in phase:
                phase[v]=phase[u]^int(frozenset((u,v)) in pair_edges)
                walk.append(v)
    pool={v:tuple(x for x in names if x not in member) for v,names in row["pools"].items()}
    counts=[sum(len(xs) for v,xs in pool.items() if phase[v]==i) for i in (0,1)]
    eps=len(walk)%2
    if not eps and any(n%2 for n in counts):
        return None
    if eps and counts[0]%2==0:
        phase={v:1-p for v,p in phase.items()}
        counts.reverse()
    p=tuple((v,w) if phase[v]==0 else (w,v) for v,w in pairs)
    connectors=[(member[u],member[v],phase[u],u,v) for u,v in edges
                if u in member and v in member and member[u]!=member[v]]
    if (len(connectors)!=len(p)-1 or sum(counts)!=len(walk)-2*len(p)
            or any(phase[u]!=phase[v] for _,_,_,u,v in connectors)):
        raise ValueError("literal contracted tree")
    return dict(pairs=p,phase=phase,pool=pool,U=counts,s=( (counts[0]+eps)//2,counts[1]//2),
                K=len(walk)//2,eps=eps,connectors=connectors)


def matchings(row,budget):
    core=row["core"]
    edges=row["core_edges"]
    if len(row["original"]["vertices"])==2:
        budget.charge(8,"matching")
        yield from_matching(row,row["original"]["edges"],budget)
        return
    for mask in range(1<<len(edges)):
        budget.where={"matching_mask":mask}
        budget.charge(8+8*len(edges),"matching")
        pairs=[tuple(e) for i,e in enumerate(edges) if mask&(1<<i)]
        marked={x for e in pairs for x in e}
        if len(marked)!=2*len(pairs):
            continue
        budget.charge(7*len(core))
        for h in core:
            if h not in marked:
                if not row["pools"][h]:
                    break
                pairs.append((h,row["pools"][h][0]))
        else:
            state=from_matching(row,pairs,budget)
            if state is not None:
                yield state


def count_vectors(state,budget):
    pool,phase=state["pool"],state["phase"]
    names=tuple(pool)
    for ns in product(*(range(len(pool[h])+1) for h in names)):
        budget.where["opposite_counts"]=ns
        budget.charge(10+9*len(names),"surplus")
        opp=[sum(n for h,n in zip(names,ns,strict=True) if phase[h]==lane) for lane in (0,1)]
        if all(opp[i]==state["U"][i]-state["s"][i] for i in (0,1)):
            yield dict(zip(names,ns,strict=True))


def sweep_orders(state,budget):
    k=len(state["pairs"])
    budget.charge(8*k)
    tree=adjacency(range(k),[(u,v) for u,v,*_ in state["connectors"]])
    required={v for v in tree if len(tree[v])>1}
    seen=set()

    def paths(path):
        budget.charge(6*k)
        if required<=set(path):
            yield path
        for v in tree[path[-1]]:
            if len(path)==1 or v!=path[-2]:
                yield from paths(path+(v,))

    for u in tree:
        for path in paths((u,)):
            budget.where["sweep_path"]=path
            budget.charge(10*k)
            off=[tuple(v for v in tree[u] if v not in path) for u in path]
            rank=[None]*k
            rank[0]=u
            def fill(i,lo,hi,far):
                budget.charge(6)
                for order in permutations(off[i]):
                    budget.charge(8+4*len(order))
                    a,b=lo,hi
                    for v in order:
                        rank[b if far else a]=v
                        a+=int(not far)
                        b-=int(far)
                    if i+1==len(path):
                        budget.charge(10*k,"orders")
                        out=tuple(rank)
                        if out not in seen:
                            seen.add(out)
                            yield out
                    else:
                        rank[b if far else a]=path[i+1]
                        yield from fill(i+1,a+int(not far),b-int(far),not far)
            yield from fill(0,1,k-1,True)


def frame(state,order,counts,corners,budget):
    k=len(order)
    budget.charge(32*k+12*len(counts))
    pairs=[state["pairs"][u] for u in order]
    opposite={v:xs[:counts[v]] for v,xs in state["pool"].items()}
    same={v:xs[counts[v]:] for v,xs in state["pool"].items()}
    a=[len(opposite.get(v,())) for v,w in pairs]
    b=[len(opposite.get(w,())) for v,w in pairs]
    q=list(reversed([a[i]+b[i] for i in range(k)]))
    d0=[v+1 for v in b]
    d1=[v+1 for v in a]
    f0,f1,H=[0],[0],[0]
    for i in range(k):
        f0.append(f0[-1]+d0[i])
        f1.append(f1[-1]+d1[i])
        H.append(H[-1]+q[i])
    ell=[(b[i],0) if corners[i] else (0,a[i]) for i in range(k)]
    rank={v:i for i,v in enumerate(order)}
    c=[]
    for u,v,lane,x,y in state["connectors"]:
        i,j=rank[u],rank[v]
        if i>j:
            i,j,x,y=j,i,y,x
        f=f0 if lane==0 else f1
        A=f[j]-f[i]+ell[j][lane]-ell[i][lane]+(H[j]-H[i] if lane else 0)
        c.append((i,j,lane,x,y,A))
    return dict(pairs=pairs,order=order,corners=corners,opposite=opposite,same=same,
                q=q,a=a,b=b,d0=d0,d1=d1,f0=f0,f1=f1,H=H,ell=ell,
                even=state["s"][0]-state["eps"],K=state["K"],eps=state["eps"],connectors=c)


def inverse(F,proposed,budget):
    k=len(F["pairs"])
    budget.charge(46*k,"trials")
    if (len(proposed)!=k-1 or len(set(proposed))!=len(proposed)
            or any(type(w) is not int or not 1<=w<F["K"]+F["eps"] for w in proposed)):
        return None
    adj={i:[] for i in range(k)}
    for (i,j,lane,_,_,A),w in zip(F["connectors"],proposed,strict=True):
        diff=(w-A)*(1-2*lane)
        adj[i].append((j,diff))
        adj[j].append((i,-diff))
    walk=[0]
    P={0:0}
    for i in walk:
        for j,delta in adj[i]:
            if j not in P:
                P[j]=P[i]+delta
                walk.append(j)
    if len(P)!=k:
        raise ValueError("inverse did not span actual groups")
    p=[P[i] for i in range(k)]+[F["even"]]
    h=[p[i+1]-p[i] for i in range(k)]
    return h if all(0<=x<=y for x,y in zip(h,F["q"],strict=True)) else None


def distributions(q,even,budget):
    for h in product(*(range(n+1) for n in q)):
        budget.where["gap_h"]=h
        budget.charge(8+3*len(q),"trials")
        if sum(h)==even:
            yield h


def positions(F,h,budget):
    k=len(F["pairs"])
    total=sum(h)
    if len(h)!=k or total!=F["even"] or any(type(u) is not int or u<0 or u>q for u,q in zip(h,F["q"],strict=True)):
        raise ValueError("exact gap capacities")
    budget.charge(66*k+16*sum(F["q"]))
    index={}
    tokens=[]
    sums=[]
    P=0
    for i,(p0,p1) in enumerate(F["pairs"]):
        first=(F["f0"][i]+P,F["f1"][i]+F["H"][i]-P)
        e0,e1=F["ell"][i]
        index[p0],index[p1]=(0,first[0]+e0),(1,first[1]+e1)
        for lane,host in ((0,p1),(1,p0)):
            local=[x for x in range(F[f"d{lane}"][i]) if x!=F["ell"][i][lane]]
            for v,x in zip(F["opposite"].get(host,()),local,strict=True):
                index[v]=(lane,first[lane]+x)
        sums.extend(range(sum(first),sum(first)+F["a"][i]+F["b"][i]+1))
        n0=F["f0"][i+1]+P
        n1=F["f1"][i+1]+F["H"][i]-P
        tokens.extend((0,n0+x) for x in range(h[i]))
        tokens.extend((1,n1+x) for x in range(F["q"][i]-h[i]))
        P+=h[i]
    if F["eps"]:
        tokens.append((0,F["K"]))
    fixed=[abs(index[x][1]-index[y][1]) for _,_,_,x,y,_ in F["connectors"]]
    unused=sorted(set(range(1,F["K"]+F["eps"]))-set(fixed))
    return dict(indices=index,tokens=sorted(tokens),fixed=fixed,unused=unused,occupied_sums=sums)


def allocate(F,geom,budget):
    budget.charge(19*(len(geom["tokens"])+len(F["same"])))
    edges={}
    pool=geom["indices"]
    need=set(geom["unused"])
    for token in geom["tokens"]:
        budget.charge(14*max(1,len(F["same"])))
        lane,x=token
        edges[token]=[(v,abs(x-pool[v][1])) for v,leaves in F["same"].items()
                      if leaves and pool[v][0]==lane and abs(x-pool[v][1]) in need]
        if not edges[token]:
            return None
    order=sorted(edges,key=lambda token:(len(edges[token]),token))
    quotas={v:len(p) for v,p in F["same"].items()}
    pick=[]
    def visit(i):
        budget.where["allocation_prefix"]=list(pick)
        budget.charge(4+len(pick),"expanded")
        if i==len(order):
            budget.charge(6+len(quotas),"allocations")
            return not need and not any(quotas.values())
        token=order[i]
        for v,w in edges[token]:
            budget.charge(10)
            if w in need and quotas[v]:
                budget.charge(5,"generated")
                quotas[v]-=1
                need.remove(w)
                pick.append((token,v,w))
                if visit(i+1):
                    return True
                pick.pop()
                need.add(w)
                quotas[v]+=1
        return False
    budget.charge(4,"generated")
    return pick if visit(0) else None


def emitted(index,K):
    lane,x=index
    return 2*x if lane==0 else 2*K-1-2*x
