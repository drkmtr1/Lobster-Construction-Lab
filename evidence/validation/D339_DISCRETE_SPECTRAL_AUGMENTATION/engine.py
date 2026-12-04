"""Exact literal allocation, core transport and colored matching flips."""
from collections import defaultdict
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/"D337_CORE_FIBER_REPAIR"))
from fiber import completion, energy, neighbors, record, require, save, setup, verify_witness

CAPS = dict(zip(("fibers","nodes","allocations","rows"),(1250,2500000,900000,80000),strict=True))
HIST = dict(zip(CAPS,(310,620000,223200,19840),strict=True))
FIX = dict(zip(CAPS,(20,40000,14400,1280),strict=True))
PHASE = dict(zip(CAPS,(8500,17000000,6120000,544000),strict=True))
MIB = 1 << 20


class Limit(Exception):
    pass


class Meter:
    def __init__(self, caps, out, mode):
        self.caps = caps
        self.out = out
        self.counts = dict.fromkeys(CAPS,0)
        cpu, wall, raw = {"fixture":(81,105,4), "historical":(550,840,26),
                          "independent":(1130,1710,55)}[mode]
        self.cpu = time.process_time()+cpu
        self.wall = time.monotonic()+wall
        self.raw = raw*MIB
        self.written = self.ops = 0
        self.cursor = {}

    def use(self,key,detail=()):
        if self.ops % 256 == 0 or key=="fibers":
            if (self.out/"stop.request").exists():
                raise Limit("interruption",key,detail)
            if time.process_time()>=self.cpu:
                raise Limit("worker_cpu",key,detail)
            if time.monotonic()>=self.wall:
                raise Limit("worker_wall",key,detail)
        if self.counts[key]>=self.caps[key]:
            raise Limit(key,key,detail)
        self.ops+=1
        self.counts[key]+=1

    def emit(self,stream,row):
        data=record(row)
        if self.written+len(data)>self.raw:
            raise Limit("raw", "trace", ())
        stream.write(data)
        stream.flush()
        self.written+=len(data)


def partial_rows(h, free, weights, owners, preferred=()):
    core = set(weights)
    prior = set(preferred)
    chosen = {}
    for x,u in zip(free,owners,strict=True):
        d=abs(x-h[u])
        if d in core:
            continue
        row=(x,d,u)
        current=chosen.get(d)
        if current is None or row in prior or (current not in prior and row<current):
            chosen[d]=row
    return tuple(sorted(chosen.values()))


def transport(h,new,free,weights,old,meter):
    occupied=set(weights)
    labelset=set(free)
    survivors=[]
    for x,d,u in old:
        meter.use("rows",(x,d,u))
        if h[u]==new[u] and x in labelset and d not in occupied:
            survivors.append((x,d,u))
    return tuple(survivors)


def components(old,new,quota,meter):
    """Index a colored symmetric difference by physical bipartite endpoints."""
    marks={}
    old_load=[0]*len(quota)
    new_load=[0]*len(quota)
    for side,source,loads in ((-1,old,old_load),(1,new,new_load)):
        labels=set()
        diffs=set()
        for row in source:
            meter.use("rows",row)
            x,d,u=row
            require(x not in labels and d not in diffs and 0<=u<len(quota),
                    "INVALID_PARTIAL_RESOURCE")
            labels.add(x)
            diffs.add(d)
            loads[u]+=1
            marks[row]=marks.get(row,0)+side
    require(all(a<=q and b<=q for a,b,q in zip(old_load,new_load,quota,strict=True)),
            "INADMISSIBLE_COLOR_LOAD")
    entries=tuple(sorted((side,row) for row,side in marks.items() if side))
    adj=defaultdict(list)
    for i,(side,row) in enumerate(entries):
        meter.use("rows",row)
        x,d,_=row
        adj[("label",x)].append(i)
        adj[("difference",d)].append(i)
    covered=set()
    result=[]
    load_total=[0]*len(quota)
    for i in range(len(entries)):
        if i in covered:
            continue
        covered.add(i)
        frontier=[i]
        load=[0]*len(quota)
        exits=[]
        removed=[]
        added=[]
        while frontier:
            j=frontier.pop()
            side,row=entries[j]
            meter.use("rows",row)
            x,d,u=row
            load[u]+=side
            load_total[u]+=side
            (added if side==1 else removed).append(row)
            for endpoint in (("label",x),("difference",d)):
                ids=adj[endpoint]
                if len(ids)==1:
                    exits.append((*endpoint,side))
                else:
                    require(len(ids)==2,"NONMATCHING_DEGREE")
                    other=ids[1] if ids[0]==j else ids[0]
                    if other not in covered:
                        covered.add(other)
                        frontier.append(other)
        gain=len(added)-len(removed)
        require((len(exits)==0 and gain==0) or
                (len(exits)==2 and gain==(exits[0][2]+exits[1][2])//2),
                "NONALTERNATING_COMPONENT")
        result.append({"kind":"path" if exits else "cycle","gain":gain,"ends":sorted(exits),
                       "removed":sorted(removed),"added":sorted(added),"loads":load})
    require(sum(x["gain"] for x in result)==len(new)-len(old)
            and [a-b for a,b in zip(new_load,old_load,strict=True)]==load_total,
            "BAD_COMPONENT_INVENTORY")
    return result


def literal(case,h,owners):
    _,_,hist=completion(case,h,owners)
    row=verify_witness(case,h,owners,hist)
    row["kappa"]=case["m"]-len(set(row["weights"]))
    return row


def evaluate(case,h,old_h,old,meter):
    meter.use("fibers",h)
    m,free,weights=setup(case,h)
    B=set(weights)
    survivors=transport(old_h,h,free,weights,old,meter)
    rank={x:u for x,_,u in survivors}
    prefix=[]
    remaining=list(case["quota"])
    histogram=[0]*(m+1)
    for w in weights:
        histogram[w]+=1
    options=tuple(tuple(abs(x-a) for a in h) for x in free)
    exact_phi=m*m+1
    best=None

    def visit(i,mask,kept):
        nonlocal exact_phi,best
        meter.use("nodes",prefix)
        if i==len(free):
            meter.use("allocations",prefix)
            phi=energy(histogram)
            exact_phi=min(exact_phi,phi)
            prefix_key=(m-len(B)-mask.bit_count(),-kept,phi)
            if best is None or prefix_key<=best[:3]:
                rows=partial_rows(h,free,weights,prefix,survivors)
                choice=(*prefix_key,rows,tuple(prefix))
                if best is None or choice<best:
                    best=choice
            return
        x=free[i]
        for u,c in enumerate(remaining):
            if not c:
                continue
            d=options[i][u]
            remaining[u]-=1
            histogram[d]+=1
            prefix.append(u)
            visit(i+1,mask|(0 if d in B else 1<<d),kept+(rank.get(x)==u))
            prefix.pop()
            histogram[d]-=1
            remaining[u]+=1

    visit(0,0,0)
    kappa,negative_kept,phi,rows,owners=best
    require(len(set(rows)&set(survivors))==-negative_kept and len(B)+len(rows)+kappa==m,
            "ALLOCATION_SCORE_MISMATCH")
    change=components(survivors,rows,case["quota"],meter)
    return {"core":h,"kappa":kappa,"psi":exact_phi,"phi":phi,"rows":rows,"owners":owners,
            "kept":-negative_kept,"transported":survivors,"components":change}


def order(row):
    return (row["kappa"],row["psi"],-row["kept"],row["core"],row["rows"],row["owners"])


def run(case,seed,out,meter,rounds):
    h=tuple(seed["core"])
    _,free,weights=setup(case,h)
    if seed["mode"]=="historical":
        owners=tuple(seed["owners"])
    else:
        owners=tuple(u for u in sorted(range(len(h)),key=h.__getitem__,reverse=True)
                     for _ in range(case["quota"][u]))
    initial=literal(case,h,owners)
    rows=partial_rows(h,free,weights,owners)
    if seed["mode"]=="historical":
        require(initial["phi"]==seed["old_psi"] and initial["labels"]==seed["prior_witness"]["labels"],
                "HISTORICAL_START_CHANGED")
    else:
        require(len(initial["weights"])-len(set(weights))-initial["kappa"]==len(rows)
                and len({abs(x-h[u]) for x,u in zip(free,owners,strict=True)})==len(free),
                "NONINJECTIVE_INDEPENDENT_START")
    disposition="INCOMPLETE"
    reason=None
    history=[]
    trace_count=0

    def emit(trace,row):
        nonlocal trace_count
        meter.emit(trace,row)
        trace_count+=1

    def vet(row,role):
        cert=literal(case,row["core"],row["owners"])
        require(cert["kappa"]==row["kappa"] and cert["phi"]==row["phi"],"FALSE_RETAINED_ALLOCATION")
        return {"role":role,**row,"actual":cert}

    def neighborhood(h,matching,trace,step,level,bridge_index):
        shells=[]
        for i,g in enumerate((h,*neighbors(h,case["m"]))):
            meter.cursor={"round":step,"level":level,"bridge_index":bridge_index,"index":i,"target":g}
            row=evaluate(case,g,h,matching,meter)
            emit(trace,{"kind":"fiber","round":step,"level":level,"bridge_index":bridge_index,"index":i,**row})
            shells.append(row)
        require(len({r["core"] for r in shells})==len(shells),"DUPLICATE_EXACT_CORE")
        return shells

    with (out/"trace.jsonl").open("xb") as trace:
        try:
            emit(trace,{"kind":"start","core":h,"owners":owners,"rows":rows,"mode":seed["mode"],"actual":initial})
            meter.cursor={"round":0,"level":"normalization","target":h}
            state=evaluate(case,h,h,rows,meter)
            point=vet(state,"normalized")
            emit(trace,{"kind":"point",**point})
            history.append(point)
            if seed["mode"]=="historical":
                require(state["psi"]==seed["old_psi"],"INHERITED_PSI_MISMATCH")
            for step in range(rounds):
                if state["kappa"]==0:
                    break
                first=neighborhood(state["core"],state["rows"],trace,step,"adjacent",None)
                base=state["kappa"]
                require(first[0]["kappa"]==base and first[0]["rows"]==state["rows"],"INCUMBENT_RETENTION_CHANGED")
                direct=[r for r in first[1:] if r["kappa"]<base]
                if direct:
                    state=min(direct,key=order)
                    point=vet(state,"strict")
                    emit(trace,{"kind":"point",**point})
                    history.append(point)
                    continue
                ties=sorted((r for r in first[1:] if r["kappa"]==base),key=order)
                selected=ties[:3]
                emit(trace,{"kind":"plateau","round":step,"selected":[r["core"] for r in selected],
                            "untraversed":[r["core"] for r in ties[3:]]})
                bridges=[]
                for j,middle in enumerate(selected):
                    second=neighborhood(middle["core"],middle["rows"],trace,step,"bridge",j)
                    bridges.extend((destination,middle) for destination in second[1:] if destination["kappa"]<base)
                if not bridges:
                    disposition="PROVISIONAL_NO_SELECTED_EXIT"
                    break
                state,middle=min(bridges,key=lambda pair:(order(pair[0]),order(pair[1])))
                for w,role in ((middle,"bridge_equal"),(state,"bridge_strict")):
                    point=vet(w,role)
                    emit(trace,{"kind":"point",**point})
                    history.append(point)
            if state["kappa"]==0:
                disposition="PROVISIONAL_ZERO"
            elif disposition=="INCOMPLETE":
                disposition="PROVISIONAL_ROUND_LIMIT"
        except Limit as error:
            cap,operation,prefix=error.args
            reason={"cap":cap,"operation":operation,"prefix":prefix,**meter.cursor}
            if isinstance(prefix,list):
                reason["prefix"]=tuple(prefix)
    result={"name":seed["name"],"case":seed["case"],"mode":seed["mode"],"direction":seed["direction"],
            "status":disposition,"cursor":reason,"counts":meter.counts,
            "history":history,"trace_bytes":meter.written,"trace_records":trace_count}
    save(out/"result.json",result)
    return result
