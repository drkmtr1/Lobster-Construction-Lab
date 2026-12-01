"""Exact independent primary and permutation support traversals."""
from itertools import permutations
from time import perf_counter, process_time

from . import model as m

INITIAL=[{"total":22_343_205,"local":109_601},{"total":8_219_622,"local":40_320}]
FIXED=[{"total":440_000,"local":110_000},{"total":164_000,"local":41_000}]


class StopBudget(Exception):
    pass


class Engine:
    def __init__(self,meter,limits):
        self.meter=meter
        self.limits=limits
        self.nodes=0
        self.local=0
        self.visits=0
        self.mask_checks=0

    def tick(self):
        if (self.nodes>=self.limits["total"] or self.local>=self.limits["local"]
            or self.meter.events>=self.meter.limits["events"]-1_000_000
            or process_time()-self.meter.start_cpu>=self.meter.limits["cpu_seconds"]-12
            or perf_counter()-self.meter.start_wall>=self.meter.limits["wall_seconds"]-12):
            raise StopBudget()
        self.nodes+=1
        self.local+=1
        self.meter.charge()

    def start(self,entry):
        self.visits+=1
        self.mask_checks+=len(entry["targets"])
        self.local=0
        m.require(self.visits<=324 and self.mask_checks<=1776,"exact engine visit and mask ceilings")

    def receipt(self):
        return {"visits":self.visits,"mask_checks":self.mask_checks,"nodes":self.nodes}


def maximal_put(found,mask,labels):
    if any(mask&q==mask for q in found):
        return
    for prior in list(found):
        if prior&mask==prior:
            del found[prior]
    found[mask]=dict(labels)


def limits(entry):
    full=len(entry["targets"])-1
    return [full^(1<<i) for i in range(len(entry["groups"]))] if entry["star_obstruction"] else [full]


def done(found,goals):
    return all(any(g&mask==g for mask in found) for g in goals)


def primary(entry,work):
    work.start(entry)
    graph=m.original(entry["profile"])
    vertices=graph["vertices"]
    rank={v:i for i,v in enumerate(vertices)}
    before=[[] for _ in vertices]
    for u,v in graph["edges"]:
        a,b=sorted((rank[u],rank[v]))
        before[b].append(a)
    current=[0]*len(vertices)
    found={}
    goals=limits(entry)
    graceful=0
    def collect(depth,available,weights):
        nonlocal graceful
        work.tick()
        if not available:
            graceful+=1
            lab=dict(zip(vertices,current,strict=True))
            cols=m.columns(graph,entry["groups"],lab,work.meter.charge)
            mask=sum(1<<i for i in m.widths_for(entry["groups"],cols))
            m.require(not (entry["star_obstruction"] and mask==len(entry["targets"])-1),
                      "analytic singleton-star obstruction")
            maximal_put(found,mask,lab)
            return done(found,goals)
        left=available
        while left:
            bit=left&-left
            left-=bit
            value=bit.bit_length()-1
            active=weights
            work.meter.charge(len(before[depth])+1)
            for earlier in before[depth]:
                diff=1<<abs(current[earlier]-value)
                if diff&active:
                    break
                active|=diff
            else:
                current[depth]=value
                if collect(depth+1,available^bit,active):
                    return True
        return False
    try:
        closed=collect(0,(1<<len(vertices))-1,0)
    except StopBudget:
        return found,"INCOMPLETE",graceful
    return found,"FULL_BOUND_WITNESSED" if closed else "EXHAUSTED",graceful


def direct_support(spans,diffs,gs,candidate,meter):
    status=0
    for i,(parent,tokens) in enumerate(gs):
        signatures=[]
        for t in tokens:
            x=candidate[t]
            threshold=abs(candidate[parent]-x)
            plus,minus=0,0
            meter.charge(len(diffs))
            for j,(a,b) in enumerate(spans):
                crosses=min(a,b)<x<max(a,b)
                earlier=diffs[j]>threshold
                if crosses and not earlier:
                    plus|=1<<j
                if earlier and not crosses:
                    minus|=1<<j
            signatures.append((plus,minus))
        if (0,0) in signatures or len(signatures)==2 and signatures[0]==signatures[1][::-1]:
            status|=1<<i
    return status


def independent(entry,work):
    work.start(entry)
    graph=m.original(entry["profile"])
    vertices=graph["vertices"]
    index={v:i for i,v in enumerate(vertices)}
    endpoints=[(index[u],index[v]) for u,v in graph["edges"]]
    gs=[(index[p],tuple(index[t] for t in tokens)) for p,tokens in entry["groups"]]
    found={}
    graceful=0
    for values in permutations(range(len(vertices))):
        try:
            work.tick()
        except StopBudget:
            return found,"INCOMPLETE",graceful
        seen=0
        spans=[]
        diffs=[]
        work.meter.charge(len(endpoints))
        for i,j in endpoints:
            a,b=values[i],values[j]
            diff=abs(a-b)
            marker=1<<diff
            if marker&seen:
                break
            seen|=marker
            spans.append((a,b))
            diffs.append(diff)
        else:
            graceful+=1
            mask=direct_support(spans,diffs,gs,values,work.meter)
            m.require(not (entry["star_obstruction"] and mask==len(entry["targets"])-1),
                      "independent analytic singleton-star obstruction")
            maximal_put(found,mask,zip(vertices,values,strict=True))
            if done(found,limits(entry)):
                return found,"FULL_BOUND_WITNESSED",graceful
    return found,"EXHAUSTED",graceful
