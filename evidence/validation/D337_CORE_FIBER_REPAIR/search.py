"""One deterministic directional search, with independent work counters and raw cursors."""
from contextlib import ExitStack
from pathlib import Path
import time

from fiber import evaluate, neighbors, require, record, save, verify_witness

COUNTERS=("evaluations","retentions","expansions","neighbors","nodes","allocations")
DIRECTION=dict(zip(COUNTERS,(12000,12000,12000,300000,4000000,1500000),strict=True))
PHASE=dict(zip(COUNTERS,(80000,80000,80000,2400000,30000000,10000000),strict=True))
FIXTURE=dict(zip(COUNTERS,(100,100,100,5000,30000,12000),strict=True))
MIB=1<<20


class Limit(Exception):
    def __init__(self,key,cursor):
        self.key,self.cursor=key,cursor


class Meter:
    def __init__(self,limits,out,wall,cpu,start=None):
        self.counts={k:0 for k in COUNTERS}
        self.limits=limits
        self.out=out
        self.wall0,self.cpu0=start or (time.monotonic(),time.process_time())
        self.wall=wall
        self.cpu=cpu
        self.events=0

    def use(self,key,cursor):
        if self.counts[key]>=self.limits[key]:
            raise Limit(key,cursor)
        self.events+=1
        if self.events % 64 == 1:
            self.poll(cursor)
        self.counts[key]+=1

    def poll(self,cursor):
        if self.out is not None and (self.out/"stop.request").is_file():
            raise Limit("interruption",cursor)
        if time.monotonic()-self.wall0>=self.wall:
            raise Limit("wall",cursor)
        if time.process_time()-self.cpu0>=self.cpu:
            raise Limit("cpu",cursor)


class Trace:
    def __init__(self,out,lane,max_bytes):
        self.out=out
        self.lane=lane
        self.max_bytes=max_bytes
        self.total=0

    def __enter__(self):
        self.stack=ExitStack()
        try:
            self.files={kind:self.stack.enter_context((self.out/f"{self.lane}-{kind}.jsonl").open("xb",buffering=0))
                        for kind in ("cache","retained","expanded")}
        except BaseException:
            self.stack.close()
            raise
        return self

    def __exit__(self,*exc):
        return self.stack.__exit__(*exc)

    def write(self,kind,item):
        data=record(item)
        # Every payload row is bounded; the terminal reserves ample space for the cursor and witnesses.
        require(len(data)<=384 and self.total+len(data)<self.max_bytes,"UNEXPECTED_TRACE_BOUND")
        stream=self.files[kind]
        require(stream.write(data)==len(data),"SHORT_TRACE_WRITE")
        self.total+=len(data)


def lane_run(case,start,ceiling,lane,meter,cache,trace):
    frontier=[]
    known=set()
    parents={}
    expanded=[]
    emitted=None
    cursor=None
    cache_hits=0

    def value(h):
        nonlocal cache_hits
        if h not in cache:
            item=evaluate(case,h,ceiling,meter)
            trace.write("cache",item)
            cache[h]=item
        else:
            cache_hits+=1
        return cache[h]

    def retain(h,parent):
        meter.use("retentions",{"from":parent,"to":h})
        trace.write("retained",{"h":h,"from":parent})
        known.add(h)
        frontier.append(h)
        parents[h]=parent

    try:
        seed=value(start)
        require(seed["kind"]=="exact" and seed["psi"]==ceiling,"INITIAL_FIBER_CHANGED")
        retain(start,None)
        emitted=start if ceiling==0 else None
        index=0
        while index<len(frontier) and emitted is None:
            h=frontier[index]
            completed=0
            moving=None
            meter.use("expansions",{"core":h,"at":index})
            try:
                for j,after in enumerate(neighbors(h,case["m"])):
                    moving={"index":index,"pair":j,"from":h,"to":after}
                    meter.use("neighbors",moving)
                    z=value(after)
                    if z["kind"]=="exact":
                        bound=cache[h]["psi"] if lane=="M" else ceiling
                        if z["psi"]<=bound and after not in known:
                            retain(after,h)
                            if z["psi"]==0:
                                emitted=after
                                completed+=1
                                break
                    completed+=1
            finally:
                trace.write("expanded",{"h":h,"completed_neighbors":completed})
            expanded.append(h)
            index+=1
        disposition="PROVISIONAL_POSITIVE" if emitted is not None else "PROVISIONAL_NO_ENDPOINT"
    except Limit as error:
        disposition="INCOMPLETE"
        cursor={"reason":error.key,"stopped":error.cursor,
                "macro":locals().get("moving"),"completed_neighbors":locals().get("completed"),
                "complete_expansions":len(expanded),"retained_frontier_end":len(frontier)}
    path=[]
    if emitted is not None:
        target=emitted
        while target is not None:
            item=cache[target]
            checked=verify_witness(case,target,item["owners"],item["hist"])
            require(checked["phi"]==item["psi"],"WITNESS_MINIMUM_MISMATCH")
            item={"core":target,"psi":item["psi"],"owners":item["owners"],
                  "hist":item["hist"],"named_labels":checked["labels"]}
            require(len(record(item))<=512,"UNEXPECTED_PATH_CUSTODY_SIZE")
            path.append(item)
            target=parents[target]
        path.reverse()
        require(path[0]["psi"]==ceiling and path[-1]["psi"]==0,"MISBOUND_PATH")
    return {"lane":lane,"disposition":disposition,"cursor":cursor,"counts":meter.counts,
              "new_trace_bytes":trace.total,"path":path,"initial":start,"ceiling":ceiling,
              "cache_hits":cache_hits}


def direction_run(case,start,ceiling,out,remaining,control=None):
    scope=FIXTURE if control else DIRECTION
    shared={k:min(remaining[k],scope[k]) for k in COUNTERS}
    phase0=(time.monotonic(),time.process_time())
    m_limits={k:min(shared[k],FIXTURE[k] if control else DIRECTION[k]//2) for k in COUNTERS}
    if control=="cap":
        m_limits["nodes"]=1
    if control in ("neighbors","cache"):
        m_limits["neighbors"]=1
    m_wall,m_cpu=(70,60) if control else (840,550)
    h_wall,h_cpu=(74,65) if control else (1670,1100)
    cache={}
    pair=[]
    with Trace(out,"M",15*MIB) as log:
        m=lane_run(case,start,ceiling,"M",Meter(m_limits,out,m_wall,m_cpu,phase0),cache,log)
    save(out/"M.json",m)
    pair.append(m)
    unused={k:shared[k]-m["counts"][k] for k in COUNTERS}
    if control and control!="cache":
        pass
    elif m["disposition"]=="PROVISIONAL_POSITIVE":
        pair.append({"lane":"H","disposition":"PROVISIONAL_POSITIVE_INHERITED_M","counts":{k:0 for k in COUNTERS}})
    elif m["cursor"] and m["cursor"]["reason"]=="interruption":
        pair.append({"lane":"H","disposition":"UNVISITED","reason":"interruption","counts":{k:0 for k in COUNTERS}})
    else:
        with Trace(out,"H",30*MIB-m["new_trace_bytes"]) as log:
            b=lane_run(case,start,ceiling,"H",Meter(unused,out,h_wall,h_cpu,phase0),cache,log)
        save(out/"H.json",b)
        pair.append(b)
    flat=[{**{k:v for k,v in r.items() if k!="path"},"path_states":len(r.get("path",[]))} for r in pair]
    save(out/"result.json",{"case":case["original"]["id"],"original_digest":case["original"]["digest"],
                            "lanes":flat,"cache_size":len(cache),
                            "worker_cpu_s":round(time.process_time()-phase0[1],4),
                            "worker_wall_s":round(time.monotonic()-phase0[0],4)})
