"""Exact compact named states, transfer T and component isometry R."""
from itertools import combinations, permutations, product
from time import perf_counter, process_time

from research.d293_compact_spectrum.model import need


class CaseCap(Exception):
    """Prospective resource stop, never mathematical exhaustion."""


class Count:
    def __init__(self,meter,bounds):
        self.meter=meter
        self.bounds=bounds
        self.wall=perf_counter()
        self.cpu=process_time()
        self.events=self.generated=self.expanded=self.moves=0

    def __call__(self,n=1,kind=None):
        if (self.events+n>self.bounds["events"] or process_time()-self.cpu>=self.bounds["cpu_seconds"]
                or perf_counter()-self.wall>=self.bounds["wall_seconds"]):
            raise CaseCap("case event or time cap")
        if kind is not None:
            old=getattr(self,kind)
            if old>=self.bounds[kind]:
                raise CaseCap(kind)
            setattr(self,kind,old+1)
        self.meter.charge(n)
        self.events+=n

    def record(self):
        return dict(events=self.events,generated=self.generated,expanded=self.expanded,moves=self.moves,
                    cpu_seconds=process_time()-self.cpu,wall_seconds=perf_counter()-self.wall)


def unpack(s):
    return tuple(s["hosts"]),tuple(s["coords"])


def packed(s):
    return {"hosts":list(s[0]),"coords":list(s[1])}


class Core:
    def __init__(self,case):
        self.names=case["core"]+case["tokens"]
        self.k=len(case["core"])
        self.N=len(self.names)
        self.m=self.N-1
        index={u:i for i,u in enumerate(self.names)}
        self.edges=[(index[u],index[v]) for u,v in case["edges"]]

    def all_edges(self,hosts,charge):
        charge(len(self.edges)+len(hosts))
        return self.edges+[(u,self.k+i) for i,u in enumerate(hosts)]

    def valid(self,state,charge):
        hosts,values=state
        charge(len(values)+len(hosts)+self.m)
        if (len(hosts)!=self.N-self.k or len(values)!=self.N
                or any(type(u) is not int or not 0<=u<self.k for u in hosts)
                or any(type(x) is not int for x in values) or min(values)!=0 or max(values)!=self.m):
            return False
        mask=0
        for u,v in self.all_edges(hosts,charge):
            w=abs(values[u]-values[v])
            if not 1<=w<=self.m or mask>>w&1:
                return False
            mask|=1<<w
        return mask==(1<<(self.m+1))-2

    def key(self,state,charge):
        """Only distinguished token reassignments within the multiset are quotiented."""
        hosts,values=state
        charge(self.k+len(hosts)*(len(hosts)+1))
        return values[:self.k],tuple(sorted(zip(hosts,values[self.k:])))

    def transfer(self,state,donor,receiver,items,charge,generated=False):
        hosts,values=state
        charge(len(items)+len(hosts)+1)
        if (type(donor) is not int or type(receiver) is not int
                or not 0<=donor<self.k or not 0<=receiver<self.k or donor==receiver
                or len(items) not in (1,2) or len(set(items))!=len(items)
                or any(type(t) is not int or not 0<=t<len(hosts) or hosts[t]!=donor for t in items)):
            return None
        a,b=values[donor],values[receiver]
        if len(items)==1:
            x=values[self.k+items[0]]
            if not (a==b or 2*x==a+b):
                return None
        elif sum(values[self.k+t] for t in items)!=a+b:
            return None
        if generated:
            charge(1,"generated")
        moved=list(hosts)
        for t in items:
            moved[t]=receiver
        return (tuple(moved),values)

    def cut_frame(self,edges,cuts,values,charge):
        adj=[[] for _ in values]
        charge(len(values)+len(edges)+len(cuts))
        for i,(u,v) in enumerate(edges):
            if i not in cuts:
                adj[u].append(v);adj[v].append(u)
        cid=[-1]*len(values)
        groups=[]
        for start in range(len(values)):
            charge()
            if cid[start]>=0:
                continue
            group=[start]
            cid[start]=len(groups)
            for u in group:
                charge(len(adj[u])+1)
                for v in adj[u]:
                    if cid[v]<0:
                        cid[v]=cid[u]
                        group.append(v)
            groups.append(group)
        need(len(groups)==len(cuts)+1,"actual cut tree components")
        intervals=[(min(values[u] for u in g),max(values[u] for u in g)) for g in groups]
        links=[[] for _ in groups]
        old=[]
        for i,e in enumerate(cuts):
            u,v=edges[e]
            links[cid[u]].append((cid[v],u,v,i,1))
            links[cid[v]].append((cid[u],v,u,i,-1))
            old.append(abs(values[u]-values[v]))
        charge(2*len(values)+len(cuts))
        return cid,intervals,links,old

    def renew(self,frame,values,eps,signed,charge,generated=False):
        cid,intervals,links,_=frame
        offsets=[0]+[None]*(len(links)-1)
        walk=[0]
        for i in walk:
            charge(len(links[i])+1)
            for j,u,v,k,direction in links[i]:
                if offsets[j] is not None:
                    continue
                offsets[j]=offsets[i]+eps[i]*values[u]+direction*signed[k]-eps[j]*values[v]
                walk.append(j)
        lows=[]; highs=[]
        for (a,b),e,offset in zip(intervals,eps,offsets,strict=True):
            charge()
            lows.append(offset+(a if e==1 else -b))
            highs.append(offset+(b if e==1 else -a))
        charge(2*len(lows))
        shift=min(lows)
        if max(highs)-shift!=self.m:
            return None
        charge(len(values),"generated") if generated else charge(len(values))
        moved=tuple(eps[i]*x+offsets[i]-shift for i,x in zip(cid,values,strict=True))
        return moved,offsets,shift

    def apply(self,state,operation,charge):
        hosts,values=state
        if operation["kind"]=="T":
            return self.transfer(state,operation["donor"],operation["receiver"],operation["tokens"],charge)
        if operation["kind"]!="R":
            return None
        cuts,eps,signed=(operation[k] for k in ("cuts","eps","signed"))
        edges=self.all_edges(hosts,charge)
        if (len(cuts) not in (1,2) or len(set(cuts))!=len(cuts)
                or any(type(i) is not int or not 0<=i<len(edges) for i in cuts)
                or len(eps)!=len(cuts)+1 or any(type(e) is not int or e not in (-1,1) for e in eps)
                or len(signed)!=len(cuts) or any(type(w) is not int for w in signed)
                or sorted(map(abs,signed))!=sorted(abs(values[edges[i][0]]-values[edges[i][1]]) for i in cuts)):
            return None
        out=self.renew(self.cut_frame(edges,cuts,values,charge),values,eps,signed,charge)
        if out is None:
            return None
        moved,offsets,shift=out
        declared_offsets=operation.get("offsets",offsets)
        declared_shift=operation.get("shift",shift)
        if (not isinstance(declared_offsets,list) or any(type(x) is not int for x in declared_offsets)
                or type(declared_shift) is not int or declared_offsets!=offsets or declared_shift!=shift):
            return None
        return hosts,moved

    def neighbors(self,state,counter):
        hosts,values=state
        at=[[] for _ in range(self.k)]
        for i,u in enumerate(hosts):
            counter()
            at[u].append(i)
        for donor,tokens in enumerate(at):
            for receiver in range(self.k):
                counter()
                if donor==receiver:
                    continue
                for k in (1,2):
                    for items in combinations(tokens,k):
                        counter(1,"moves")
                        s=self.transfer(state,donor,receiver,items,counter,generated=True)
                        if s is not None:
                            yield s,dict(kind="T",donor=donor,receiver=receiver,tokens=list(items))
        edges=self.all_edges(hosts,counter)
        families=(combinations(range(len(edges)),1),combinations(range(len(self.edges)),2))
        for family in families:
            for cuts in family:
                frame=self.cut_frame(edges,cuts,values,counter)
                for tail in product((1,-1),repeat=len(cuts)):
                    eps=(1,)+tail
                    for p in permutations(frame[3]):
                        for signs in product((1,-1),repeat=len(cuts)):
                            counter(1,"moves")
                            signed=tuple(d*w for d,w in zip(signs,p,strict=True))
                            out=self.renew(frame,values,eps,signed,counter,generated=True)
                            if out is not None:
                                moved,offsets,shift=out
                                yield (hosts,moved),dict(kind="R",cuts=list(cuts),eps=list(eps),
                                    signed=list(signed),offsets=offsets,shift=shift)
