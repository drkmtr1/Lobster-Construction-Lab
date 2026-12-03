"""Signed mirrored-interval bounds and exact independent placements."""
from itertools import product
from time import perf_counter, process_time

from research.d314_mirror import model as mirror

CAP=dict(matching=4096,surplus=4096,frames=4,trials=500_000,
         generated=2_000_000,expanded=2_000_000,allocations=500_000)
SHARES={"C":40_000_000,"T":120_000_000,"audit":80_000_000}
RAILS={"C":(57,116),"T":(134,272),"audit":(24,50)}


class Capped(Exception):
    pass


class Budget:
    def __init__(self,meter):
        self.meter=meter
        self.counts=dict.fromkeys(CAP,0)
        self.limits=dict(CAP)
        self.events=dict.fromkeys(SHARES,0)
        self.times={key:[0.,0.] for key in SHARES}
        self.phase="audit"
        self.start=(process_time(),perf_counter())
        self.where={}

    def current(self):
        return process_time(),perf_counter()

    def switch(self,phase):
        now=self.current()
        for i in (0,1):
            self.times[self.phase][i]+=now[i]-self.start[i]
        self.phase=phase
        self.start=now

    def charge(self,n=1,key=None):
        if key is not None and self.counts[key]>=self.limits[key]:
            raise Capped(key)
        if self.events[self.phase]+n>SHARES[self.phase]:
            raise Capped(self.phase+"_events")
        now=self.current()
        if any(saved+tick-start>=limit for saved,tick,start,limit in
               zip(self.times[self.phase],now,self.start,RAILS[self.phase],strict=True)):
            raise Capped(self.phase+"_clock")
        self.meter.charge(n)
        self.events[self.phase]+=n
        if key is not None:
            self.counts[key]+=1

    def trace(self):
        self.switch(self.phase)
        return dict(counts=dict(self.counts),events=dict(self.events),
                    regions={p:dict(cpu=s[0],wall=s[1]) for p,s in self.times.items()})


def matching(row,budget):
    if len(row["original"]["vertices"])==2:
        budget.charge(7,"matching")
        return mirror.from_matching(row,row["original"]["edges"],budget),()
    core=row["core"]
    E=row["core_edges"]
    for mask in product((0,1),repeat=len(E)):
        budget.where={"mask":mask}
        budget.charge(6+8*len(E)+9*len(core),"matching")
        pairs=[tuple(edge) for flag,edge in zip(mask,E,strict=True) if flag]
        covered={v for edge in pairs for v in edge}
        if len(covered)!=2*len(pairs):
            continue
        lost=[v for v in core if v not in covered]
        if any(not row["pools"][v] for v in lost):
            continue
        pairs.extend((v,row["pools"][v][0]) for v in lost)
        state=mirror.from_matching(row,pairs,budget)
        if state is not None:
            return state,mask
    raise ValueError("no actual phase-balanced matching")


def longest_sweep(state,budget):
    k=len(state["pairs"])
    names={i:tuple(sorted(p)) for i,p in enumerate(state["pairs"])}
    tree=mirror.adjacency(range(k),[(i,j) for i,j,*_ in state["connectors"]])
    path=None
    code=None
    for i in range(k):
        def paths(seq):
            budget.charge(12*k)
            yield seq
            for j in tree[seq[-1]]:
                if len(seq)==1 or j!=seq[-2]:
                    yield from paths(seq+(j,))
        for seq in paths((i,)):
            key=(-len(seq),tuple(names[x] for x in seq))
            if code is None or key<code:
                code=key
                path=seq
    orders=[]
    for seq in (path,path[::-1]):
        budget.charge(22*k)
        order=[None]*k
        p,q=1,k-1
        order[0]=seq[0]
        for i,u in enumerate(seq):
            add=sorted((v for v in tree[u] if v not in seq),key=names.get)
            if i+1<len(seq):
                add.append(seq[i+1])
            for v in add:
                if i%2==0:
                    order[q]=v
                    q-=1
                else:
                    order[p]=v
                    p+=1
        value=tuple(order)
        if value not in orders:
            orders.append(value)
    return orders


def seed_frames(row,budget):
    s,mask=matching(row,budget)
    lowest=highest=None
    for vector in mirror.count_vectors(s,budget):
        if lowest is None:
            lowest=vector
        highest=vector
    if lowest is None:
        raise ValueError("exact same/opposite phase totals")
    vectors=[lowest] if lowest==highest else [lowest,highest]
    orders=longest_sweep(s,budget)
    frames=[]
    for v in vectors:
        for order in orders:
            budget.charge(12,"frames")
            frames.append((order,v))
    return s,mask,frames


def sum_starts(F):
    return [F["f0"][i]+F["f1"][i]+F["H"][i] for i in range(len(F["pairs"]))]


def reflected_starts(F,S,turn):
    c=2*F["K"]-1
    return [c-x-a-b if flip else x for x,a,b,flip in zip(S,F["a"],F["b"],turn,strict=True)]


def bounds(F,S):
    K=F["K"]
    return [(max(0,s-K+d1),min(K+F["eps"]-d0,s)) for s,d0,d1 in zip(S,F["d0"],F["d1"],strict=True)]


def mirrored(F,h):
    P=0
    B=[]
    for i,gap in enumerate(h):
        B.append(F["f0"][i]+P)
        P+=gap
    return B


def common(F,B,turn):
    if any(turn):
        return None
    p=[x-y for x,y in zip(B,F["f0"],strict=False)]+[F["even"]]
    if p[0]!=0:
        return None
    h=[v-u for u,v in zip(p,p[1:])]
    return h if all(0<=v<=q for v,q in zip(h,F["q"],strict=True)) else None


def nonoverlap(intervals):
    s=sorted(intervals)
    return all(a+n<=b for (a,n),(b,_) in zip(s,s[1:]))


def inverse(F,S,signed,budget):
    k=len(S)
    budget.charge(45*k,"trials")
    if len(signed)!=k-1 or any(type(x) is not int for x in signed):
        return dict(status="INVALID_WEIGHTS")
    w=[abs(x) for x in signed]
    if len(set(w))!=len(w) or any(not 1<=x<F["K"]+F["eps"] for x in w):
        return dict(status="INVALID_WEIGHTS")
    adj={i:[] for i in range(k)}
    for (i,j,phase,*_),d in zip(F["connectors"],signed,strict=True):
        a=F["ell"][i][phase]
        b=F["ell"][j][phase]
        inc=d-b+a if phase==0 else S[j]-S[i]+b-a-d
        adj[i].append((j,inc))
        adj[j].append((i,-inc))
    queue=[0]
    p={0:0}
    for i in queue:
        for j,a in adj[i]:
            if j not in p:
                p[j]=p[i]+a
                queue.append(j)
    if len(queue)!=k:
        raise ValueError("signed actual connector tree not covered")
    P=[p[i] for i in range(k)]
    lo,hi=zip(*[(a-v,b-v) for v,(a,b) in zip(P,bounds(F,S),strict=True)],strict=True)
    if max(lo)>min(hi):
        return dict(status="EMPTY_ANCHOR",potentials=P,anchor=[max(lo),min(hi)])
    if not nonoverlap(zip(P,F["d0"],strict=True)) or not nonoverlap(zip([s-b for s,b in zip(S,P,strict=True)],F["d1"],strict=True)):
        return dict(status="OVERLAP",potentials=P,anchor=[max(lo),min(hi)])
    return dict(status="FEASIBLE",potentials=P,anchor=[max(lo),min(hi)])


def geometry(F,S,B,turn,budget):
    k=len(B)
    budget.charge(70*k+26*sum(F["q"]))
    C=[s-b for s,b in zip(S,B,strict=True)]
    if any(type(b) is not int or not lo<=b<=hi for b,(lo,hi) in zip(B,bounds(F,S),strict=True)):
        raise ValueError("out-of-range block")
    if not (nonoverlap(zip(B,F["d0"],strict=True)) and nonoverlap(zip(C,F["d1"],strict=True))):
        raise ValueError("overlapping lane blocks")
    indices={}
    occupied=[set(),set()]
    for i,(p0,p1) in enumerate(F["pairs"]):
        for lane,x,y,start,d in ((0,p0,p1,B[i],F["d0"][i]),(1,p1,p0,C[i],F["d1"][i])):
            local=F["ell"][i][lane]
            indices[x]=lane,start+local
            leaf=F["opposite"].get(y,())
            if turn[i]:
                leaf=leaf[::-1]
            for v,j in zip(leaf,(a for a in range(d) if a!=local),strict=True):
                indices[v]=lane,start+j
            occupied[lane].update(range(start,start+d))
    signed=[indices[y][1]-indices[x][1] for _,_,_,x,y,_ in F["connectors"]]
    w=[abs(x) for x in signed]
    tokens=[(i,x) for i,n in ((0,F["K"]+F["eps"]),(1,F["K"])) for x in range(n) if x not in occupied[i]]
    unused=sorted(set(range(1,F["K"]+F["eps"]))-set(w))
    return dict(indices=indices,tokens=tokens,unused=unused,signed=signed,fixed=w,C=C)
