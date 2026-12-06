"""Fixed support controls, disjoint from all 24 registered originals."""
from copy import deepcopy
from itertools import combinations, permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import frontier387
from lcl.verify import verify_certificate
from frontier387 import digest, local_receipt, pack, path_completion, traverse
from support366 import LimitReached


def fixed_window(edges, q):
    window = sorted(sorted(edge) for edge in edges)
    names = sorted({x for edge in window for x in edge})
    variants = {}
    for suffix in ("S", "P"):
        suffix_names = [f"fx:{i}" for i in range(q)]
        if suffix == "S":
            tail = [("w", x) for x in suffix_names]
            spine = ["u", "w"]
        else:
            path = ["w", *suffix_names]
            tail = list(zip(path, path[1:]))
            spine = ["u", *path]
        graph = {"vertices": sorted(names+suffix_names),
                 "edges": sorted([*window, *(sorted(edge) for edge in tail)]), "spine": spine}
        variants[suffix] = {"graph": graph,"digest": digest(graph),"tail": suffix_names}
    return {"k": len(window),"q": q,"names": names,"window": window,"variants": variants}


def oracle(rec, j):
    q, k = rec["q"], rec["k"]
    p, threshold = q+k, q+j+1
    result = set()
    original = set(range(p+1))
    for a in range(1, k-j+1):
        hull = set(range(a, a+q+j+1))
        for absent in combinations(sorted(hull-{a, a+q+j}), j):
            for c in (a, a+q+j):
                sign = 1 if c == a else -1
                residual = original-(hull-set(absent))-{0}
                for order in permutations(sorted(residual)):
                    named = dict(zip(sorted(set(rec["names"])-{"u","w"}),order,strict=True))
                    named.update(u=0,w=c)
                    weights = [abs(named[x]-named[y]) for x,y in rec["window"]]
                    if len(set(weights))!=k or not set(range(threshold,p+1)) <= set(weights):
                        continue
                    low = tuple((index,d) for index,d in enumerate(weights) if d<threshold)
                    result.add((a,sign,tuple(sorted(sign*(x-c) for x in absent)),
                                tuple(sorted(d for _,d in low)),low))
    return result


class FixedMeter:
    def __init__(self):
        self.frontier = SimpleNamespace(pending=None)
        self.counters = {"states":0,"events":0,"ops":0}

    def event(self, tag, units, detail):
        self.counters["events"] += 1
        self.counters["ops"] += units

    def state(self, tag, detail):
        self.event(tag,24,detail)
        self.counters["states"] += 1

    def ops(self, units):
        self.counters["ops"] += units


def require(condition, name, checks):
    if not condition:
        raise ValueError("fixed control failed: "+name)
    checks.append(name)


def run(root, native, run_case, seal, gate, preflight, clock, pulse, caps):
    checks = []
    root.joinpath("runs").mkdir(exist_ok=True)
    fixture = fixed_window([("u","w"),("u","fx-a"),("u","fx-b")],3)
    class EntryStop(FixedMeter):
        def state(self, tag, detail):
            if self.counters["states"] == 2:
                raise LimitReached("fixture-entry-cap")
            super().state(tag, detail)
    literal_permutations = frontier387.permutations
    pulls = []
    def observe_pulls(positions):
        for item in literal_permutations(positions):
            pulls.append(item)
            yield item
    frontier387.permutations = observe_pulls
    try:
        traverse(fixture,1,EntryStop(),lambda row: None)
    except LimitReached as exc:
        require(str(exc)=="fixture-entry-cap" and len(pulls)==1,
                "precharge before retrieving the next literal candidate",checks)
    else:
        raise ValueError("fixed entry cap not triggered")
    finally:
        frontier387.permutations = literal_permutations
    full = []
    for j in (0,1,2):
        rows = []
        traversal = FixedMeter()
        traverse(fixture, j, traversal, rows.append)
        expected = oracle(fixture,j)
        actually = {(r["a"],r["sign"],tuple(r["S"]),tuple(r["G"]),
                     tuple((i,d) for i,d,_ in r["low"])) for r in rows}
        require(expected==actually and traversal.counters["states"]>0,
                f"independent literal permutation oracle j={j}",checks)
        full.extend(rows)
    star = next(r for r in full if r["S"]==r["G"]==[1] and r["location"]=="endpoint" and "S" in r["complete"])
    require("P" not in star["complete"] and star["path_G"]==[3],
            "coincident holes and named star vs supplied path", checks)
    tail, g = path_completion(4,[1,3])
    require(sorted(tail)==[2,4,5,6] and g==[2,5],
            "path nested intervals and exact holes",checks)
    require(any("P" in r["complete"] for r in full), "actual named supplied-path completion",checks)

    verify_graph = fixture["variants"]["S"]["graph"]
    verified = star["complete"]["S"]
    wrong = deepcopy(verify_graph)
    wrong["edges"].remove(["fx:0","w"])
    wrong["edges"].append(["fx:0","u"])
    require(not verify_certificate(wrong,verified["labels"],verified["digest"])["valid"]
            and not verify_certificate(verify_graph,verified["labels"],"0"*64)["valid"],
            "wrong original, different actual incidence and checked named witness",checks)

    require(local_receipt([0,4,1,2],[(0,1),(1,2),(0,3)],4,2,0)==[]
            and local_receipt([0,2,1],[(0,1),(0,2)],2,1,0)==[],
            "D386 sharp q=k−2 literal window and compact threshold base",checks)
    require(all(frozenset(abs(z[x]-z[y]) for x,y in edges)==spectrum for z,edges,spectrum in (
            ((0,4,3,5), ((0,1),(0,2),(0,3)), frozenset((3,4,5))),
            ((0,6,2,3,7), ((0,1),(1,2),(1,3),(2,4)), frozenset((3,4,5,6))),
            ((0,7,5,4,1,3), ((0,1),(0,2),(2,3),(1,4),(1,5)), frozenset((1,4,5,6,7))),
            )), "D386 exact launch, discharge and replacement",checks)
    require(local_receipt([0,7,5,6],[(0,1),(1,2),(0,3)],7,6,1)==[(1,2)],
            "all-central local budget attainment", checks)
    one_sided=fixed_window([("u","w"),("u","branch"),("branch","x"),("branch","y")],4)
    rows=[]
    traverse(one_sided,1,FixedMeter(),rows.append)
    require(not any(row["location"]=="central" for row in rows),
            "forbidden one-sided all-central budget",checks)
    incoming=set(range(8))-{3}
    weights=set(range(1,8))-{2}
    hull=set(range(2,7))
    require(not (set(range(3,7))-{4})<=incoming and (hull-{3})<=incoming
            and not (hull-{4})<=incoming and {1,3,4}<=weights and not {2,3,4}<=weights
            and local_receipt([0,1,2],[(0,1),(1,2)],2,2,2) is None,
            "unavailable endpoint, inherited hole and low collision rejection",checks)
    require(local_receipt([0,5,2,4],[(0,1),(1,2),(2,3)],5,5,2)==[(1,3),(2,2)],
            "distinct low exceptions",checks)

    with TemporaryDirectory(dir=root/"runs") as tmp:
        base=Path(tmp)
        done=run_case("fixture",fixture,base/"complete",native,caps)
        seal(base/"complete","fixture")
        lanes=done["lanes"]
        require(all(lanes[str(j)]["status"]=="COMPLETE" for j in (0,1,2))
                and sum(row["measurement"]["states"] for row in lanes.values())==done["counters"]["states"],
                "exact charged fixture counters and immutable seal",checks)
        small=deepcopy(caps)
        small["attempt"]["states"]=3
        limited=run_case("fixture",fixture,base/"partial",native,small)
        seal(base/"partial","fixture")
        require(all(row["status"]=="INCOMPLETE" and row["measurement"]["states"]==3
                    for row in limited["lanes"].values()),"entry cap, partial receipts and continuation",checks)
        raw_limited=deepcopy(caps)
        raw_limited["job"]["raw"]=2**20+400
        bounded=run_case("fixture",fixture,base/"raw",native,raw_limited)
        seal(base/"raw","fixture")
        require(any(row["reason"]=="retained-raw" for row in bounded["lanes"].values())
                and sum(p.stat().st_size for p in (base/"raw").iterdir())<=raw_limited["job"]["raw"],
                "raw cutoff and later-prefix closure below allocation",checks)
    try:
        gate("stale","stale")
    except ValueError:
        checks.append("stale release denied")
    else:
        raise ValueError("stale release admitted")
    require(clock((1,5),(0,4),{"cpu":1,"wall":1})[1]
            and not clock((1,5.01),(0,4),{"cpu":1,"wall":1})[1],
            "exact fractional CPU/wall boundary",checks)
    try:
        preflight({"booked":{"read":caps["job"]["read"]-1,"write":0}},1024,
                  {"read":0,"write":0},{"read":0,"write":0})
    except ValueError:
        checks.append("combined controller I/O rejected before heavy reread")
    else:
        raise ValueError("combined source reread overrun not rejected")
    require(native.sample()["active_process_limit"]==1 and native.sample()["memory_limit"]==2**30,
            "native containment exact one process and 1 GiB",checks)
    return checks
