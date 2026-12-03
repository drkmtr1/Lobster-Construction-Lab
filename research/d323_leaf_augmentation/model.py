"""Lossless named signatures, exact unit moves and prospective Discovery counters."""
from time import perf_counter, process_time

LIMIT=dict(frames=1_400_000,masks=86_000_000,generated=90_000_000,expanded=90_000_000,
           records=200_000,events=30_000_000_000,cpu_seconds=2400,wall_seconds=3600,
           input_mib=384,output_mib=100)
RAILS={"K1":(9_000_000_000,500,800),"K2":(29_000_000_000,2050,3000),
       "K3":(29_000_000_000,2050,3000)}
COUNTERS=("frames","masks","generated","expanded","records")


class Capped(Exception):
    pass


class Budget:
    def __init__(self,meter,case=None,limits=None):
        self.meter=meter
        self.limits=LIMIT if limits is None else limits
        self.counts=dict.fromkeys(COUNTERS,0)
        self.events=self.calls=0
        self.cpu=process_time()
        self.wall=perf_counter()
        if case is None:
            self.event_cap,self.cpu_cap,self.wall_cap=19_000_000,55,108
        else:
            e,c,w=RAILS[case]
            self.event_cap,self.cpu_cap,self.wall_cap=e-20_000_000,c-65,w-100

    def charge(self,events=1):
        if self.events+events>self.event_cap:
            raise Capped("prospective event reserve")
        if self.calls%128==0 and (process_time()-self.cpu>=self.cpu_cap or
                                   perf_counter()-self.wall>=self.wall_cap):
            raise Capped("prospective combined time reserve")
        self.meter.charge(events)
        self.events+=events
        self.calls+=1

    def state(self,kind,events):
        keys=(kind,"generated","expanded")
        if any(self.counts[k]>=self.limits[k] for k in keys):
            raise Capped("prospective "+kind+" state limit")
        self.charge(events)
        for k in keys:
            self.counts[k]+=1

    def record(self):
        if self.counts["records"]>=self.limits["records"]:
            raise Capped("prospective predicate signature record cap")
        self.charge(10)
        self.counts["records"]+=1


def indexed_edges(row):
    index={name:i for i,name in enumerate(row["names"])}
    return tuple((index[u],index[v]) for u,v in row["edges"])


def signature(h,m,root,edges):
    """Caller precharges the frame; return its canonical signature or None."""
    b=len(edges)
    a=h[root]
    if len(h)!=b+1 or any(type(x) is not int or not 0<=x<=m for x in h):
        return None
    if not 0<=a<=min(b,m//2) or m<=b:
        return None
    labels=set(h)
    if len(labels)!=len(h):
        return None
    owners={h[w]-a:w for w in range(len(h)) if h[w]>2*a}
    weights=[]
    for u,v in edges:
        weights.append(abs(h[u]-h[v]))
    used=set(weights)
    if len(used)!=b:
        return None
    if any((a-d in labels)+(a+d in labels)!=1+(d in used) for d in range(1,a+1)):
        return None
    top=m-a
    if not all(d in used for d in range(top+1,m+1)):
        return None
    if {d for d in weights if a<d<=top}!=owners.keys():
        return None
    order=tuple(sorted(range(len(h)),key=h.__getitem__))
    lows=tuple(h[v] for v in order if h[v]<=2*a)
    codes=tuple(d if d<=a else top-d if d>top else b+1+owners[d] for d in weights)
    return a,order,lows,codes


def mask_choices(h,m,sig,budget):
    """Low bits fixed to zero; maximum retained high label must move."""
    a,order,lows,_=sig
    budget.charge(4+len(h))
    if m-1<2*a:
        return
    forced=next((v for v in order[len(lows):] if h[v]==m),None)
    free=[v for v in order[len(lows):] if v!=forced]
    for j in range(1<<len(free)):
        mask=0 if forced is None else 1<<forced
        for k,v in enumerate(free):
            mask|=((j>>k)&1)<<v
        yield mask


def unit(h,m,sig,edges,mask):
    a,order,lows,codes=sig
    if m-1<2*a or not 0<=mask<1<<len(h):
        return None
    b=len(edges)
    z=tuple((mask>>i)&1 for i in range(len(h)))
    if any(z[v] for v in order[:len(lows)]):
        return None
    target=tuple(x-bit for x,bit in zip(h,z,strict=True))
    if any(not 2*a<target[v]<=m-1 for v in order[len(lows):]):
        return None
    if any(target[v]>=target[w] for v,w in zip(order,order[1:])):
        return None
    for (u,v),code in zip(edges,codes,strict=True):
        delta=z[u]-z[v] if h[u]>h[v] else z[v]-z[u]
        desired=1 if code<0 else 0 if code<=b else z[code-b-1]
        if delta!=desired:
            return None
    return target
