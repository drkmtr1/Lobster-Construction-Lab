"""Fixed-only independent arithmetic and resource qualification controls."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import json

import cyclic392 as q
from lcl.verify import verify_certificate, verify_graph
from support366 import LimitReached


def check(condition, name, done):
    if not condition:
        raise ValueError("fixed control failed: "+name)
    done.append(name)


def path(names):
    return q.graph_of(names,zip(names,names[1:]))


class FixtureMeter:
    def __init__(self, block=None):
        self.frontier=SimpleNamespace(pending=None,in_progress=[])
        self.block=block

    def event(self,name,units,key=()):
        if name==self.block:
            raise LimitReached("fixed-precharge-"+name)

    def state(self,name,key):
        self.event(name,24,key)

    def ops(self,units):
        assert units>=0


def oracle(qgraph,h,r,z):
    n=len(h)
    E=[*qgraph["edges"],[r,z]]
    g=[]
    rr=[]
    def good(edges, f):
        return {abs(f[a]-f[b]) for a,b in edges}==set(range(1,len(f)))
    for s in range(n):
        hs={v:(x+n-s)%n for v,x in h.items()}
        if good(qgraph["edges"],hs):
            g.append(s)
            for c in range(n+1):
                new={v:sorted(set(range(n+1))-{c})[x] for v,x in hs.items()}
                new[z]=c
                if good(E,new):
                    rr.append([s,c])
    cc=[]
    for c in range(n+1):
        new={v:sorted(set(range(n+1))-{c})[x] for v,x in h.items()}
        new[z]=c
        ts=[]
        eligible=[]
        for t in range(n+1):
            ff={v:(x+n+1-t)%(n+1) for v,x in new.items()}
            if good(E,ff):
                ts.append(t)
                old=sorted(ff[v] for v in h)
                reduced={v:old.index(ff[v]) for v in h}
                if good(qgraph["edges"],reduced):
                    eligible.append(t)
        cc.append((c,ts,eligible))
    return g,rr,cc


def fixed_math(done):
    ns=list("abcdefg")
    qg=path(ns)
    h=dict(zip(ns,(1,5,0,6,3,2,4)))
    rows=q.compare(qg,h,"e","new",FixtureMeter())
    check(rows["tests"]=={"E0":False,"L":False,"E1":False,"R":False,"C":True} and
          4 in rows["circular"][1]["origins"] and 4 not in rows["circular"][1]["graceful_compressions"],
          "strict actual C rescue beyond R (fixed P7)",done)
    for host in ("a","e","g"):
        got=q.compare(qg,h,host,"new",FixtureMeter())
        expect=oracle(qg,h,host,"new")
        check((got["old_origins"],got["linear_hits"],
               [(r["c"],r["origins"],r["graceful_compressions"]) for r in got["circular"]])==expect,
              "literal full-menu oracle at fixed P7 host "+host,done)
        rev={v:6-x for v,x in h.items()}
        mirrored=q.compare(qg,rev,host,"new",FixtureMeter())
        check(got["tests"]==mirrored["tests"] and
              sorted([(-s)%7,7-c] for s,c in got["linear_hits"])==sorted(mirrored["linear_hits"])
              and all(sorted((-t)%8 for t in g["origins"])==mirrored["circular"][7-g["c"]]["origins"]
                      for g in got["circular"]), "named source and enlarged complement "+host,done)
    # A valid insertion balance cannot resolve incompatible physical orientation intervals.
    x=q.compare(qg,h,"c","new",FixtureMeter())["circular"][5]
    check(x["class_failure"] is None and not x["origins"],
          "actual balanced insertion with conflicting origin-XOR",done)
    star=q.graph_of(list("ruvwx"),[("r",v) for v in "uvwx"])
    h0=dict(zip(list("ruvwx"),range(5)))
    st=q.compare(star,h0,"v","new",FixtureMeter())
    check(st["tests"]=={"E0":False,"L":False,"E1":False,"R":True,"C":True}
          and 1 in st["circular"][4]["graceful_compressions"],
          "star R rescue, original linear adverse and E1 adverse",done)
    check(q.compare(star,h0,"u","new",FixtureMeter())["tests"]["L"],
          "linear positive at actual odd rank",done)
    check(q.compare(q.graph_of(["s"],[]),{"s":0},"s","n",FixtureMeter())["circular"][0]["A"]==[-1,1],
          "singleton exact double jump and self-complementary midpoint",done)
    check(q.origins(path(list("pqrs"))["edges"],dict(zip("pqrs",range(4))))[2] is not None,
          "repeated and missing complementary class",done)
    check(q.orbit_key(q.rotate(h,3,7),ns)==q.orbit_key(h,ns) and
          q.orbit_key({v:6-r for v,r in h.items()},ns)!=q.orbit_key(h,ns),
          "literal rotations equal while reversal retains separate oriented identity",done)
    cert=rows["witnesses"]["C_uncompressed"]["target"]
    target=q.graph_of([*ns,"new"],qg["edges"]+[["e","new"]])
    check(verify_certificate(target,cert)["valid"] and
          not verify_certificate(target,cert,verify_graph(qg)["graph_digest"])["valid"],
          "unchanged checker rejects caller-retained original mismatch",done)


def path_roster():
    target=path(list("abcde"))
    logs=[]
    for z,host in (("a","b"),("e","d")):
        g=q.log_graph(target,z)
        logs.append({"removed":z,"host":host,"graph":g,"digest":q.identity(g)})
    rep=logs[0]["graph"]
    maps=[]
    for er in (list("bcde"),list("abcd")):
        log=logs[0] if er[0]=="b" else logs[1]
        for m in (dict(zip("bcde",er)),dict(zip("bcde",reversed(er)))):
            host=next(v for v,x in m.items() if x==log["host"])
            maps.append({"host":host,"removed":log["removed"],"map":m})
    signature=min(q.rooted_code(q.adjacency(rep["vertices"],rep["edges"]),v) for v in rep["vertices"])
    return {"target":target,"digest":q.identity(target),"spine":list("abcde"),"logs":logs,
            "classes":[{"representative":"a","signature":signature,"hosts":["b","e"],
                        "vertex_cover":False,"mappings":maps}]}


def run(root,native,run_case,seal,gate,preflight,clock,planned,pulse_book,caps):
    done=[]
    (root/"runs").mkdir(exist_ok=True)
    fixed_math(done)
    rec=path_roster()
    q.validate_roster(rec)
    wrong=deepcopy(rec)
    m=wrong["classes"][0]["mappings"][0]["map"]
    m["b"],m["c"]=m["c"],m["b"]
    try:
        q.validate_roster(wrong)
    except ValueError:
        check(True,"invalid actual rooted isomorphism rejected",done)
    else:
        raise ValueError("wrong map admitted")
    try:
        q.compare(rec["logs"][0]["graph"],dict(zip("bcde",(0,3,1,2))),"b","a",
                  FixtureMeter("linear_gap"))
    except LimitReached:
        check(True,"linear proposal precharged before actual stretch",done)
    else:
        raise ValueError("uncharged fixed gate")
    with TemporaryDirectory(dir=root/"runs") as tmp:
        d=Path(tmp)
        # A different physical deletion precedes the class representative in every map list.
        # The inserted token must still be the absent representative name.
        cross_named=deepcopy(rec)
        cross_named["classes"][0]["mappings"].reverse()
        complete=run_case("fixed-path",cross_named,d/"full",native)
        seal(d/"full","fixed-path")
        events=[json.loads(x) for x in (d/"full"/"EVENTS.jsonl").read_bytes().splitlines()]
        ended=[r for r in events if r["event"]=="anchor_finish"]
        check(complete["lanes"]["C"]["status"]=="COMPLETE" and len(ended)==3 and
              any(r["status"]=="EXHAUSTED" and r["retained"]==0 for r in ended),
              "fixed sealed empty anchor distinct from two-order stop through crossed actual log mappings",done)
        partial_caps=deepcopy(caps)
        partial_caps["C"]["states"]=3
        partial=run_case("fixed-cap",rec,d/"cap",native,partial_caps)
        seal(d/"cap","fixed-cap")
        lane=partial["lanes"]["C"]
        check(lane["status"]=="INCOMPLETE" and lane["measurement"]["pending"]["anchor"]==["b","c"]
              and bool(lane["measurement"]["state_stack"]),
              "capped actual scan preserves named active anchor and rank prefix",done)
    try:
        gate("stale","stale")
    except ValueError:
        check(True,"stale source and release denied",done)
    else:
        raise ValueError("stale source admitted")
    check(planned(caps["job"]["wall"])==38_709_248 and planned(caps["job"]["wall"])<pulse_book,
          "full-ceiling pulse reservation",done)
    preflight({"booked":{"read":0,"write":0}},0,{"read":0,"write":0},{"read":0,"write":0})
    try:
        preflight({"booked":{"read":caps["job"]["read"],"write":0}},1,
                  {"read":0,"write":0},{"read":0,"write":0})
    except ValueError:
        check(True,"combined I/O metered and rejected before adverse seal read",done)
    else:
        raise ValueError("I/O excess admitted")
    check(clock((1.0,2.0),(0.0,0.0),{"cpu":1,"wall":2})[1],"exact inclusive boundary",done)
    check(not clock((1.01,2.0),(0.0,0.0),{"cpu":1,"wall":2})[1],"out-of-scope boundary rejected",done)
    return done
