"""D395 unrelated fixed qualification controls."""
from copy import deepcopy
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import json

import repair395 as f
import transport395 as c
from cyclic392 import identity, pack
from cleancut389 import adjacency, graph_of
from lcl.verify import verify_certificate
from support366 import LimitReached


def check(condition, name, done):
    if not condition:
        raise ValueError(name)
    done.append(name)


class FixedMeter:
    def __init__(self, cutoff=None):
        self.frontier=SimpleNamespace(pending={},in_progress=[])
        self.cutoff=cutoff

    def event(self,name,units,detail=()):
        if self.cutoff==(name,detail):
            raise LimitReached("fixed-cutoff")

    def state(self,name,detail):
        self.event(name,24,detail)


def path(names):
    return graph_of(names,list(zip(names,names[1:])))


def fixture(Q,labels,r):
    T=graph_of(Q["vertices"]+["z"],Q["edges"]+[[r,"z"]])
    adj=adjacency(T["vertices"],T["edges"])
    C=sorted(u for u in adj if len(adj[u])>1)
    order=sorted(C,key=labels.__getitem__)
    g=[]
    last=-1
    for u in order:
        g.append(labels[u]-last-1)
        last=labels[u]
    g.append(len(labels)-last-1)
    logs=[]
    for z in sorted(v for v in adj if len(adj[v])==1):
        Y=f.delete(T,z)
        zhost=adj[z][0]
        log={"removed":[z],"kind":"single","graph":Y,"digest":identity(Y),"skeleton":C,
             "quotas":{u:len(a) for u,a in f.pools(Y,C).items()},
             "boundary":[{"host":zhost,"removed":z}],"restored_edges":[sorted((zhost,z))]}
        logs.append(log)
    rec={"H":Q,"H_digest":identity(Q),"base_labels":labels,"source":Q,"source_digest":identity(Q),
         "source_labels":labels,"target":T,"digest":identity(T),"core":C,"mark_order":order,
         "marks":{u:labels[u] for u in C},"gaps":g,"deleted":"z","attachment":r,"singles":logs,
         "target_quotas":{u:len(a) for u,a in f.pools(T,C).items()},"counts":{},"lineage_sha256":{}}
    for lane in ("L0","L1"):
        tally=dict(attempts=0,geometries=0,duplicates=0,grammar_omitted=0)
        digest=sha256()
        for desc in c.descriptors(rec,lane,FixedMeter(),tally):
            digest.update(pack(desc))
        rec["counts"][lane+"_generation_attempts"]=tally["attempts"]
        rec["counts"][lane+"_unique_geometries"]=tally["geometries"]
        rec["lineage_sha256"][lane]=digest.hexdigest()
    return rec


def star_fixture(r="o"):
    return fixture(graph_of(["o",*"abcde"],[("o",x) for x in "abcde"]),
                   {"o":0,**dict(zip("abcde",range(1,6)))},r)


def path_fixture():
    return fixture(path(list("abcd")),dict(zip("abcd",(0,3,1,2))),"a")


def run_stop_context(meter):
    rec=star_fixture()
    G=f.changed(rec["gaps"],[(1,1)])
    h=f.marks_from(rec["mark_order"],G)
    with_gap={"lineage":(1,),"G":G,"predecessors":[(1,G[1],tuple(rec["gaps"]))]}
    meter.frontier.pending={"lane":"L0","lineage":(1,),"G":G,"phase":"guarded-pending"}
    c.guard_search(rec,h,[],with_gap,meter,lambda row:None)


def lift_two(Q,h,children,cuts):
    h2={v:y+sum(y>=j for j in cuts) for v,y in h.items()}
    T=graph_of(Q["vertices"]+[z for z,r in children],Q["edges"]+children)
    h2.update({z:cuts[i]+i for i,(z,r) in enumerate(children)})
    first=[]
    for i,(z,r) in enumerate(children):
        Qfirst=graph_of(Q["vertices"]+[z],Q["edges"]+[(z,r)])
        hfirst={v:y+int(y>=cuts[i]) for v,y in h.items()} | {z:cuts[i]}
        first.append(verify_certificate(Qfirst,hfirst)["valid"])
    return verify_certificate(T,h2)["valid"],first


def literal_oracle(res,h,cut=None,w=None):
    R,W,by=res
    count=0
    for word in product(sorted(h),repeat=len(R)):
        if any(word.count(u)!=len(pool) for u,pool in by.items()):
            continue
        weights=[abs(x-h[u]) for x,u in zip(R,word,strict=True)]
        if sorted(weights)!=W:
            continue
        if cut is None or all((min(x,h[u])<cut<=max(x,h[u]))==(d>=w)
                              for x,u,d in zip(R,word,weights,strict=True)):
            count+=1
    return count


def fixed_math(done):
    meter=FixedMeter()
    H=path(list("uvw")); gh=dict(zip("uvw",(0,2,1)))
    for q in (1,2,4):
        d=q+1
        M=3*d-1
        h={u:d*v for u,v in gh.items()}
        edges=H["edges"].copy()
        for u,i in gh.items():
            for j in range(q):
                x=f"{u}:{j}"
                edges.append([u,x])
                h[x]=M-d*i-j
        h["root-tail"]=M+1
        edges.append(["u","root-tail"])
        check(verify_certificate(graph_of(list(h),edges),h)["valid"],
              "actual uniform-corona and root tail q="+str(q),done)
    rec=star_fixture("d")
    check("d" in rec["core"] and len(adjacency(rec["source"]["vertices"],rec["source"]["edges"])["d"])==1,
          "a former actual pendant retains its original marked core coordinate",done)
    g=(0,3,1)
    fixture_case={"gaps":g}
    totals=dict(attempts=0,geometries=0,duplicates=0,grammar_omitted=0)
    dst=list(c.descriptors(fixture_case,"L1",meter,totals))
    brute={p for p in product(range(sum(g)+2),repeat=3) if sum(p)==sum(g)+1 and f.deficit(g,p)==1}
    check({d["G"] for d in dst}==brute and len(dst)==len(brute)
          and f.marks_from(("o","d"),g)=={"o":0,"d":4}
          and totals["grammar_omitted"]>0,"exact displacement geometry, literal uniqueness and cancellation",done)
    T=path(list("abcde"))
    h={"b":0,"c":1,"d":2}
    check(f.resources(T,h,[["b","c"],["c","d"]]) is None,
          "actual repeated core weights rejected",done)
    rec=path_fixture()
    adj,be=f.validate(rec,meter)
    g=rec["gaps"]
    good=0
    for j in range(len(g)):
        h=f.marks_from(rec["mark_order"],f.changed(g,[(j,1)]))
        good+=c.ordinary_screens(rec,adj,be,h,f.resources(rec["target"],h,be))["parity"]==0
    check(good>0,"degree suffix selects an actual parity-admissible L0 gap",done)
    Q=graph_of(list("o1234"),[["o",x] for x in "1234"])
    h={"o":0,**{x:int(x) for x in "1234"}}
    check(lift_two(Q,h,[("a","o"),("b","o")],(1,1))==(True,[True,True]),
          "actual factorable D355 coincident siblings",done)
    check(lift_two(Q,h,[("a","2"),("b","4")],(2,2))==(True,[False,False]),
          "D390 clean same-bank pair defeats both first-name receipts",done)
    Q=graph_of(list("01234567"),[("0",str(x)) for x in (1,4,5,6,7)]+[("2","4"),("3","6")])
    h={u:int(u) for u in Q["vertices"]}
    check(lift_two(Q,h,[("a","1"),("b","7")],(3,3))==(True,[False,False]),
          "actual D355 genuine 20 simultaneous lift excludes factorization",done)
    # Promoting the old leaf 2 makes cut 3 the canonical first slot.
    rec=fixture(Q,{u:int(u) for u in Q["vertices"]},"2")
    adj,be=f.validate(rec,meter)
    j=sum(y<3 for y in rec["marks"].values())
    G=f.changed(rec["gaps"],[(j,1)])
    h=f.marks_from(rec["mark_order"],G)
    start=f.initialize_partial(rec,G,(j,),h,f.resources(rec["target"],h,be),meter)
    check(start["holes"]==[3] and start["descents"]==[2] and start["deficit"]==2
          and start["discarded"][0][0]=="3","literal 10 duplicate prioritizes its marked actual owner",done)
    M0=[(1,1,"u"),(2,2,"u")]
    M=[(1,1,"u"),(2,2,"v"),(3,3,"u")]
    ways=f.repair_components(M0,M,meter)
    net={}
    for p in ways:
        for u,n in p["net"].items():net[u]=net.get(u,0)+n
    check({p["kind"] for p in ways}=={"path","cycle"} and len(ways)==2 and net=={"u":0,"v":1}
          and net!={"u":1,"v":0},"physical parallel color cycle, augmenting path and exact incompatible quota total",done)
    S=graph_of(list("abcdef"),[("a","b"),("a","c"),("a","d"),("b","e"),("b","f")])
    h={"a":0,"b":5}
    res=f.resources(S,h,[["a","b"]])
    M,_=f.solve_fiber(res,h,meter)
    good=literal_oracle(res,h)==2 and M is not None
    for cut in range(7):
        for w in range(1,7):
            success,_=f.solve_fiber(res,h,meter,cut,w)
            good=good and (success is not None)==(literal_oracle(res,h,cut,w)>0)
    no=(res[0],res[1],{"a":["c"],"b":["d","e","f"]})
    check(good and literal_oracle(no,h)==0 and f.solve_fiber(no,h,meter)[0] is None,
          "independent literal oracle, even-positive and exact zero with physical colors and guards",done)

    rec=path_fixture()
    adj,be=f.validate(rec,meter)
    out=[]
    G=f.changed(rec["gaps"],[(1,1)])
    result=c.evaluate_geometry(rec,adj,be,{"lineage":(1,),"G":G,
                                "predecessors":[(1,G[1],tuple(rec["gaps"]))]},meter,out.append)
    pos=next(r for r in out if r["event"]=="partial")
    check(result==("POSITIVE",True) and out[-1]["guard"]=="COMPLETE_NONFINDING"
          and pos["literal"]["deficit"]==1 and pos["fixed_weight_host_path"]["steps"]==[(1,3,1,"c")],
          "ordinary one-defect reflection positive with all stipulated guarded predecessors absent",done)
    out=[]
    c.run(star_fixture(),meter,out.append)
    check(any(r["event"]=="guard_cell" and r["status"]=="POSITIVE" for r in out),
          "target positive with independently solved guarded predecessor",done)

    stop=FixedMeter(("vacancy-descriptor",(0,)))
    try:
        next(c.descriptors(rec,"L0",stop,dict(attempts=0,geometries=0,duplicates=0,grammar_omitted=0)))
    except LimitReached:
        check(stop.frontier.pending["lineage"]==(0,) and stop.frontier.pending["G"] is None,
              "precharge preserves unmaterialized geometry cursor",done)
    else:
        raise ValueError("geometry precharge not reached")

    Q=path(list("cabd"))
    res=f.resources(Q,{"a":0,"b":3},[["a","b"]])
    stop=FixedMeter(("quota-transition",(1,2,"b")))
    try:
        f.solve_fiber(res,{"a":0,"b":3},stop)
    except LimitReached:
        cp=stop.frontier.pending
        check(cp["mask"]==0 and cp["remaining"]==(1,1) and cp["proposed"]==(1,2,"b")
              and stop.frontier.in_progress==[],"backtrack restores actual parent before next DP proposal",done)
    else:
        raise ValueError("actual negative child/parent backtrack absent")

    stop=FixedMeter(("actual-physical-option",(1,"b")))
    try:
        f.solve_fiber(res,{"a":0,"b":3},stop)
    except LimitReached:
        cp=stop.frontier.pending
        check(cp["proposed"]==(1,None,"b") and cp["residual_label"]==1
              and cp["allocation_phase"]=="options" and stop.frontier.in_progress==[],
              "physical host precharge preserves next unconstructed option",done)
    else:
        raise ValueError("actual second candidate host precharge absent")


def run(root,native,run_case,seal,gate,preflight,clock,planned,pulse_book,caps):
    done=[]
    (root/"runs").mkdir(exist_ok=True)
    fixed_math(done)
    rec=star_fixture()
    with TemporaryDirectory(dir=root/"runs") as tmp:
        d=Path(tmp)
        complete=run_case("fixed",rec,d/"full",native)
        seal(d/"full","fixed")
        rows=[json.loads(x) for x in (d/"full"/"EVENTS.jsonl").read_bytes().splitlines()]
        check(complete["lanes"]["C"]["tally"]["L0"]["positive"]>0
              and any(r["event"]=="L1_gate" and not r["released"] for r in rows),
              "actual complete positive L0 denies L1",done)
        limited=deepcopy(caps)
        limited["C"]["states"]=1
        partial=run_case("fixed-cap",rec,d/"cap",native,limited)
        seal(d/"cap","fixed-cap")
        logs=[json.loads(x) for x in (d/"cap"/"EVENTS.jsonl").read_bytes().splitlines()]
        row=partial["lanes"]["C"]
        check(row["status"]=="INCOMPLETE" and row["measurement"]["pending"]["lane"]=="L0"
              and not any(r["event"]=="L1_gate" for r in logs),
              "actual INCOMPLETE L0 has pending geometry and no L1 release",done)
        orig=c.comparison
        def fixed_negative(rec,adj,be,lane,meter,emit):
            if lane=="L0":
                return {"status":"COMPLETE","positive":0,"test_injection":True}
            return orig(rec,adj,be,lane,meter,emit)
        c.comparison=fixed_negative
        try:
            out=run_case("fixed-L1",star_fixture("d"),d/"l1",native)
            seal(d/"l1","fixed-L1")
            got=[json.loads(x) for x in (d/"l1"/"EVENTS.jsonl").read_bytes().splitlines()]
            check(out["lanes"]["C"]["tally"]["L1"]["status"]=="POSITIVE_STOP"
                  and any(r["event"]=="L1_gate" and r["released"] and r["L0"]["test_injection"] for r in got)
                  and any(r["event"]=="ordinary_positive" for r in got),
                  "test-only complete-negative L0 drives actual L1 and checked positive stop",done)
            real_guard=c.guard_search
            def guard_cutoff(rec,h,edges,declared,meter,emit):
                # Isolated fixed per-case caps. The actual source search and
                # state meter perform the next check and keep the true cursor.
                meter.caps["C"]["states"]=meter.lanes["C"]["states"]
                return real_guard(rec,h,edges,declared,meter,emit)
            fixed=star_fixture("d")
            c.guard_search=guard_cutoff
            try:
                capped=run_case("fixed-L1-guard-cap",fixed,d/"l1-gcap",native,deepcopy(caps))
                seal(d/"l1-gcap","fixed-L1-guard-cap")
                raw=[json.loads(x) for x in (d/"l1-gcap"/"EVENTS.jsonl").read_bytes().splitlines()]
                p=next(i for i,row in enumerate(raw) if row["event"]=="ordinary_positive")
                lane=capped["lanes"]["C"]
                cp=lane["measurement"]["pending"]
                check(lane["status"]=="INCOMPLETE" and cp["lane"]=="L1" and cp["phase"]=="guarded-source"
                      and cp["hole"] is not None and cp["predecessor"] is not None and cp["removed"] is None
                      and verify_certificate(fixed["target"],raw[p]["target"])["valid"]
                      and not any(row["event"] in {"geometry_enter","geometry_finish","lane_finish"} for row in raw[p+1:]),
                      "actual L1 ordinary certificate survives separately capped pending guarded predecessor",done)
            finally:
                c.guard_search=real_guard
        finally:
            c.comparison=orig
    try:
        gate("stale","stale")
    except ValueError:
        check(True,"stale release denied on standalone path",done)
    else:
        raise ValueError("stale release accepted")
    check(planned(caps["job"]["wall"])==38_709_248 and planned(caps["job"]["wall"])<pulse_book,
          "full-ceiling watchdog native I/O exact booking",done)
    preflight({"booked":{"read":0,"write":0}},0,{"read":0,"write":0},{"read":0,"write":0})
    try:
        preflight({"booked":{"read":caps["job"]["read"],"write":0}},1,
                  {"read":0,"write":0},{"read":0,"write":0})
    except ValueError:
        check(True,"combined native I/O adverse pre-digest guard",done)
    else:
        raise ValueError("combined adverse book accepted")
    check(clock((1.,2.),(0.,0.),{"cpu":1,"wall":2})[1]
          and not clock((1.01,2.),(0.,0.),{"cpu":1,"wall":2})[1],
          "enforced exact clock boundary",done)
    return done
