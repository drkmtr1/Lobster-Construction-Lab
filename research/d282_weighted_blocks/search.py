"""Prefix and independently assigned coordinate traversals."""
from collections import deque
from time import perf_counter, process_time

from . import model as m

INITIAL=[{"total":12_000_000,"local":2_000_000},{"total":24_000_000,"local":4_000_000}]
FIXED=[{"total":200_000,"local":50_000},{"total":400_000,"local":100_000}]


class Limit(Exception):
    pass


class Engine:
    def __init__(self,meter,limits):
        self.meter=meter
        self.limits=limits
        self.total=0
        self.local=0
        self.visits=0

    def start(self):
        self.visits+=1
        m.require(self.visits<=13,"exact class visits")
        self.local=0

    def tick(self):
        limits=self.meter.limits
        if (self.total>=self.limits["total"] or self.local>=self.limits["local"]
            or self.meter.events>=limits["events"]-2_000_000
            or process_time()-self.meter.start_cpu>=limits["cpu_seconds"]-12
            or perf_counter()-self.meter.start_wall>=limits["wall_seconds"]-12):
            raise Limit()
        self.total+=1
        self.local+=1
        self.meter.charge()

    def run(self,method,t):
        self.start()
        try:
            result=method(t,self)
        except Limit:
            return {"status":"INCOMPLETE","nodes":self.local}
        if result is None:
            return {"status":"EXHAUSTED","nodes":self.local}
        order,dirs=result
        return {"status":"SUPPLIED","nodes":self.local,"order":order,"directions":dirs}

    def counts(self):
        return {"visits":self.visits,"nodes":self.total}


def primary(t,engine):
    widths=t["widths"]
    total=sum(widths)
    adj=m.adjacent(t)
    order=[]
    starts=[-1]*len(widths)
    mask_for=[(1<<w)-1 for w in widths]
    full=(1<<(total-1))-1
    def extend(cursor,left,used):
        engine.tick()
        if not left:
            m.require(used==full,"primary resource exhaustion")
            data=m.blocks(t,starts,widths)
            edge_order=sorted(range(len(data)),key=lambda e:data[e][0])
            directions=m.local_directions(t,order,edge_order,engine.meter.charge)
            return (list(order),directions) if directions is not None else None
        candidates=left
        while candidates:
            bit=candidates&-candidates
            candidates-=bit
            v=bit.bit_length()-1
            engine.meter.charge(len(adj[v])+1)
            block=used
            for other in adj[v]:
                if starts[other]<0:
                    continue
                start=cursor-starts[other]-widths[other]+1
                w=max(widths[other],widths[v])
                if start<1 or start+w>total:
                    break
                mask=((1<<w)-1)<<(start-1)
                if block&mask:
                    break
                block|=mask
            else:
                starts[v]=cursor
                order.append(v)
                solved=extend(cursor+widths[v],left^bit,block)
                order.pop()
                starts[v]=-1
                if solved is not None:
                    return solved
        return None
    return extend(0,(1<<len(widths))-1,0)


def layout_intervals(t, order, widths):
    spans={}
    at=0
    for slot in order:
        spans[slot]=(at,at+widths[slot]-1)
        at+=widths[slot]
    result=[]
    for a,b in t["edges"]:
        x,y=spans[a],spans[b]
        if y[0]<x[0]:
            x,y=y,x
        result.append((y[0]-x[1],y[1]-x[0]))
    return result


def literal_directions(t,order,base_edges,charge):
    dirs=[]
    for _,group,marked in t["groups"]:
        if not marked:
            continue
        u,v=group
        for a,b in ((2,0),(1,1),(0,2)):
            widths=t["widths"].copy()
            widths[u]+=a
            widths[v]+=b
            limits=layout_intervals(t,order,widths)
            current=0
            charge(len(limits))
            for e in base_edges:
                lower,upper=limits[e]
                if lower!=current+1:
                    break
                current=upper
            else:
                dirs.append([u,a,v,b])
                break
        else:
            return None
    return dirs


def independent(t,engine):
    widths=t["widths"]
    total=sum(widths)
    adj=m.adjacent(t)
    # Fix the actual identities once. Neighbor-first order only selects which
    # identity chooses a coordinate next; every possible coordinate is retained.
    initial=max(range(len(adj)),key=lambda v:(len(adj[v]),-v))
    queue=deque([initial])
    seen={initial}
    identity=[]
    while queue:
        v=queue.popleft()
        identity.append(v)
        for other in sorted(adj[v]):
            if other not in seen:
                seen.add(other)
                queue.append(other)
    starts=[-1]*len(widths)
    full=(1<<(total-1))-1
    def extend(depth,labels,differences):
        engine.tick()
        if depth==len(identity):
            m.require(differences==full and labels==(1<<total)-1,"independent exact paired alphabets")
            order=sorted(identity,key=starts.__getitem__)
            intervals=layout_intervals(t,order,widths)
            eorder=sorted(range(len(intervals)),key=lambda e:intervals[e][0])
            d=literal_directions(t,order,eorder,engine.meter.charge)
            return (order,d) if d is not None else None
        v=identity[depth]
        span=(1<<widths[v])-1
        for x in range(total-widths[v]+1):
            engine.meter.charge()
            if (span<<x)&labels:
                continue
            new_known=differences
            engine.meter.charge(len(adj[v]))
            for u in adj[v]:
                y=starts[u]
                if y<0:
                    continue
                if y<x:
                    lo,hi=x-(y+widths[u]-1),(x+widths[v]-1)-y
                else:
                    lo,hi=y-(x+widths[v]-1),(y+widths[u]-1)-x
                if lo<1 or hi>=total:
                    break
                interval=((1<<(hi-lo+1))-1)<<(lo-1)
                if new_known&interval:
                    break
                new_known|=interval
            else:
                starts[v]=x
                answer=extend(depth+1,labels|(span<<x),new_known)
                starts[v]=-1
                if answer is not None:
                    return answer
        return None
    return extend(0,0,0)
