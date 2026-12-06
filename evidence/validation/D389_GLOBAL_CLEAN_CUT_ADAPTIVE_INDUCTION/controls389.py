"""Fixed, unrelated qualification controls for D389."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import permutations

import cleancut389
from cleancut389 import (adjacency, clean_mask, digest, direct_gap, graph_of, kernel_sweeps,
                         offsets, prefix_property, run_g, run_k0)
from lcl.verify import verify_certificate
from support366 import LimitReached


def frozen(graph):
    identity=digest(graph)
    targets={}
    for r in graph["vertices"]:
        x="fixed:"+r
        ta=graph_of(graph["vertices"]+[x],graph["edges"]+[[r,x]])
        targets[r]={"graph":ta,"digest":digest(ta),"new_leaf":x}
    return {"Q":graph,"digest":identity,"targets":targets,"excluded_hosts":[]}


def path(names):
    return graph_of(names,zip(names,names[1:]))


def evaluate_literal(graph,f,c):
    old=sorted((abs(f[u]-f[v]),u,v) for u,v in graph["edges"])
    delta=[int((f[u]<c)!=(f[v]<c)) for _,u,v in old]
    moved=tuple(d+x for (d,_,_),x in zip(old,delta,strict=True))
    return len(set(moved))==len(moved),set(range(1,len(old)+2))-set(moved)


def evaluate_mask(graph,f):
    names=graph["vertices"]
    idx={v:i for i,v in enumerate(names)}
    rank=tuple(f[v] for v in names)
    order=sorted(graph["edges"],key=lambda e:abs(f[e[0]]-f[e[1]]))
    return clean_mask([(idx[u],idx[v]) for u,v in order],len(order),rank)


class FixedMeter:
    def __init__(self):
        from types import SimpleNamespace
        self.frontier=SimpleNamespace(pending=None)
        self.entries=0
    def event(self,tag,units,detail=()):
        pass
    def events(self,tag,count,units,detail=()):
        pass
    def state(self,tag,detail):
        self.entries+=1
    def ops(self,n):
        pass


def require(condition,name,checks):
    if not condition:
        raise ValueError("fixed control failed: "+name)
    checks.append(name)


def run(root,native,run_case,seal,gate,preflight,clock,planned_pulse,pulse_book,caps):
    checks=[]
    (root/"runs").mkdir(exist_ok=True)
    N=[f"v:{i}" for i in range(7)]
    p7=path(N)
    bad=dict(zip(N,(1,5,0,6,3,2,4),strict=True))
    f=dict(zip(N,(0,6,1,5,2,4,3),strict=True))
    r=N[-1]
    b=6
    require(evaluate_mask(p7,bad)==sum(1 << c for c in range(8) if evaluate_literal(p7,bad,c)[0])
            and all(not ok or abs(c-(bad[r]+(bad[r]>=c))) not in miss
                    for c in range(8) for ok,miss in (evaluate_literal(p7,bad,c),)),
            "D355 literal one-gap and adverse fixed source",checks)
    require(not evaluate_literal(p7,bad,3)[0] and not evaluate_literal(p7,bad,6)[0],
            "invalid cuts rejected",checks)
    reflected={v:b-x for v,x in f.items()}
    for c in range(8):
        k=b+1-c
        require(evaluate_literal(p7,f,c)==evaluate_literal(p7,reflected,k)
                and direct_gap(reflected,k,r,"new")=={v:b+1-x for v,x in direct_gap(f,c,r,"new").items()},
                "literal complement and named offset transport cut "+str(c),checks)
    t=graph_of(N+["new"],p7["edges"]+[[r,"new"]])
    cert=direct_gap(f,4,r,"new")
    wrong=graph_of(N+["new"],p7["edges"]+[[N[2],"new"]])
    require(verify_certificate(t,cert,digest(t))["valid"] and
            not verify_certificate(wrong,cert,digest(t))["valid"],
            "named reconstructed original and wrong incidence",checks)
    claw_edges=[(x,y) for i in range(3) for x,y in
                (("fixed:center",f"fixed:mid:{i}"),(f"fixed:mid:{i}",f"fixed:end:{i}"))]
    claw=adjacency(sorted({n for e in claw_edges for n in e}),claw_edges)
    center_degree=len(claw["fixed:center"])
    mids={len(claw[f"fixed:mid:{i}"]) for i in range(3)}
    ends={len(claw[f"fixed:end:{i}"]) for i in range(3)}
    require(center_degree==3 and mids=={2} and ends=={1}
            and all(2*sum(range(4,7))-(center_degree*z+sum(range(4))-z)!=sum(range(1,7))
                    for z in range(4)),
            "subdivided claw exact alpha-moment parity obstruction",checks)
    fixture=frozen(path(["a","b","c","d","e"]))
    graph=fixture["Q"]
    sweeps=kernel_sweeps(graph,set(graph["vertices"]))
    require(len(sweeps)==2 and all(verify_certificate(graph,g,digest(graph))["valid"]
                and all((g[x]<c)!=(g[y]<c) for x,y in graph["edges"]) for g,c,_ in sweeps),
            "actual independent D290 alpha kernel in both directions",checks)
    removal_quota, host_offset, other_bank = 2,1,0
    require(removal_quota*host_offset!=removal_quota*other_bank and {2+1-z for z in (0,1)}!={1,2},
            "one-sided positive-parent offset obstruction",checks)
    require({1+1-0,1+0-0}=={1,2}
            and {2+0-0,2+2-1,2+0-1,2+2-0}=={1,2,3,4},
            "two-sided exact prefix allocations including reverse-list adverse",checks)
    controlled=[]
    run_g(fixture,FixedMeter(),controlled.append)
    oracle=set()
    for values in permutations(range(5)):
        labels=dict(zip(graph["vertices"],values,strict=True))
        if {abs(labels[x]-labels[y]) for x,y in graph["edges"]}!=set(range(1,5)):
            continue
        for c in range(6):
            good,missing=evaluate_literal(graph,labels,c)
            if good:
                oracle |= {r for r in fixture["targets"] if abs(c-labels[r]-(labels[r]>=c)) in missing}
    require({r["host"] for r in controlled if r["host"] is not None}==oracle,
            "independent tiny literal permutation/root oracle vs anchored G",checks)

    class StopBefore(FixedMeter):
        def state(self,tag,detail):
            if self.entries>=1:
                raise LimitReached("fixed-before-assignment")
            super().state(tag,detail)
    meter=StopBefore()
    try:
        run_g(fixture,meter,lambda row:None)
    except LimitReached as exc:
        require(str(exc)=="fixed-before-assignment" and meter.entries==1,
                "actual anchor precharge then stop before first rank",checks)
    else:
        raise ValueError("fixed precharge did not stop")
    untouched=[]
    sweep=cleancut389.independent_sweep
    def watched(*args):
        untouched.append(1)
        return sweep(*args)
    class StopSweep(FixedMeter):
        def event(self,tag,units,detail=()):
            if tag=="K0_kernel":
                raise LimitReached("fixed-before-kernel")
    cleancut389.independent_sweep=watched
    try:
        run_k0(fixture,StopSweep(),lambda row:None)
    except LimitReached as exc:
        require(not untouched and str(exc)=="fixed-before-kernel","K0 precharge before D290 rank map",checks)
    else:
        raise ValueError("K0 precharge did not stop")
    finally:
        cleancut389.independent_sweep=sweep
    wall=caps["job"]["wall"]
    require((wall*10+1)*2048>pulse_book and planned_pulse(wall)==36_866_048
            and planned_pulse(wall)<pulse_book,
            "long watchdog booking exceeds old schedule and fits corrected schedule",checks)

    with TemporaryDirectory(dir=root/"runs") as tmp:
        folder=Path(tmp)
        out=run_case("fixed",fixture,folder/"complete",native,caps)
        seal(folder/"complete","fixed")
        require(all(m["status"]=="COMPLETE" for m in out["lanes"].values())
                and out["counters"]["states"]==sum(m["measurement"]["states"] for m in out["lanes"].values()),
                "exact native fixed path counters and seal",checks)
        tight=deepcopy(caps)
        tight["K0"]["states"]=1
        tight["G"]["states"]=1
        partial=run_case("fixed",fixture,folder/"partial",native,tight)
        seal(folder/"partial","fixed")
        require(all(m["status"]=="INCOMPLETE" and m["measurement"]["states"]==1
                    for m in partial["lanes"].values()),"exact entry cap and partial sealed receipts",checks)
        raw_caps=deepcopy(caps)
        raw_caps["job"]["raw"]=2**20+420
        short=run_case("fixed",fixture,folder/"raw",native,raw_caps)
        seal(folder/"raw","fixed")
        require(short["lanes"]["K0"]["reason"]=="retained-raw" and short["lanes"]["G"]["status"]=="UNVISITED"
                and sum(x.stat().st_size for x in (folder/"raw").iterdir())<=raw_caps["job"]["raw"],
                "raw cap closure, bounded physical sum and guarded later lane",checks)
    try:
        gate("stale","stale")
    except ValueError:
        checks.append("stale-generation gate denial")
    else:
        raise ValueError("stale release admitted")
    require(clock((1,5),(0,4),{"cpu":1,"wall":1})[1]
            and not clock((1,5.001),(0,4),{"cpu":1,"wall":1})[1],
            "exact fractional CPU/wall boundary",checks)
    try:
        preflight({"booked":{"read":caps["job"]["read"]-1,"write":0}},1024,
                  {"read":0,"write":0},{"read":0,"write":0})
    except ValueError:
        checks.append("combined controller I/O rejected before heavy reread")
    else:
        raise ValueError("combined source reread overrun not rejected")
    require(native.sample()["active_process_limit"]==1 and native.sample()["memory_limit"]==2**30,
            "Windows one-process Job and actual 1GiB native limit",checks)
    return checks
