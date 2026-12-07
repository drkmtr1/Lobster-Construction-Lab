"""Unrelated fixed D394 controls with unchanged checker and literal small oracle."""
from copy import deepcopy
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import json

import fiber394 as f
from cyclic392 import identity
from cleancut389 import adjacency, graph_of
from lcl.verify import verify_certificate, verify_graph
from support366 import LimitReached


def check(flag, message, done):
    if not flag:
        raise ValueError(message)
    done.append(message)


class TestMeter:
    def __init__(self):
        self.frontier = SimpleNamespace(pending={"projection": None}, in_progress=[])

    def event(self, name, units, detail=()):
        pass

    def state(self, name, detail):
        pass


class StopAt(TestMeter):
    def __init__(self, target, detail):
        super().__init__()
        self.target=target
        self.detail=detail

    def event(self, name, units, detail=()):
        if (name,detail)==(self.target,self.detail):
            raise LimitReached("fixed-cursor")

    def state(self,name,detail):
        self.event(name,24,detail)


def check_cutoff(meter, invoke, expected, prefix, message, done):
    try:
        invoke()
    except LimitReached:
        check(all(meter.frontier.pending.get(k)==v for k,v in expected.items())
              and meter.frontier.in_progress==prefix,message,done)
    else:
        raise ValueError("fixed cursor cutoff not exercised")


def bare(target):
    adj = adjacency(target["vertices"], target["edges"])
    return {"target": target, "digest": identity(target),
            "core": sorted(u for u in adj if len(adj[u]) >= 2)}


def log_for(rec, removed):
    target = rec["target"]
    gone = set(removed)
    Q = f.source_graph(target, gone)
    B = sorted(set(rec["core"]) - gone)
    if len(Q["vertices"]) == 1:
        B = Q["vertices"]
    adj = adjacency(Q["vertices"], Q["edges"])
    restored = [e for e in target["edges"] if any(v in gone for v in e)]
    boundary = [{"host": v, "removed": u} for edge in restored for u, v in (edge, edge[::-1])
                if u in gone and v not in gone]
    return {"removed": sorted(gone), "graph": Q, "digest": identity(Q), "skeleton": B,
            "quotas": {u: sum(v not in B for v in adj[u]) for u in B},
            "restored_edges": restored, "boundary": boundary,
            "kind": "single" if len(gone) == 1 else ("terminal-arm" if len(boundary) == 1 else "two-leaves"),
            "class": sorted(gone)[0], "rooted_transports": []}


def star():
    return graph_of(list("abcdefr"), [("r", v) for v in "abcdef"])


def fixture_roster():
    rec = bare(star())
    singles = [log_for(rec, [v]) for v in "abcdef"]
    rep = singles[0]["graph"]
    start_labels = {"r": 0} | dict(zip("bcdef", range(1, 6)))
    for row in singles:
        v = row["removed"][0]
        transport = {x: ("a" if x == v and v != "a" else x) for x in rep["vertices"]}
        row["rooted_transports"] = [{"host": "r", "removed": v, "map": transport}]
        row["class"] = "a"
    pairs = [log_for(rec, names) for names in combinations("abcdef", 2)]
    for row in pairs:
        row["projection_ranks"] = [1, 2, 3, 4, 5]
    rec |= {"singles": singles, "pairs": pairs, "start": {
        "graph": rep, "digest": identity(rep), "representative": "a", "labels": start_labels,
        "kind": "FIXED_UNRELATED", "boundary": [{"host": "r", "removed": "a"}],
        "baseline": {"r": {"E0": True,"E1":True,"R":True,"L":True,"C":True}}
    }}
    return rec


def geometry(rec, log, labels):
    pools, edges = f.validate_log(rec, log)
    return f.prepare(log, pools, edges, {u: labels[u] for u in log["skeleton"]})


def run_stop_context(meter):
    rec = fixture_roster()
    log = rec["pairs"][0]
    p = 5
    h = f.compress_marks(rec["start"]["labels"], log["skeleton"], p, 5)
    g = geometry(rec, log, h)
    meter.frontier.pending = {"phase":"P2", "block":"distinct", "log":log["removed"],
                              "projection":p, "cuts":(2,4)}
    f.guarded(rec, log, g, (2,4), tuple(log["removed"]), meter)


def literal_oracle(geometry, cuts=(), word=None):
    R, W, hosts, h, q = (geometry[k] for k in ("R","W","hosts","h","q"))
    count = 0
    crossing = lambda x,y: sum(min(x,y) < c <= max(x,y) for c in cuts)
    for assignment in product(hosts, repeat=len(R)):
        if [assignment.count(u) for u in hosts] != list(q):
            continue
        got = [abs(x-h[u]) for x,u in zip(R,assignment,strict=True)]
        if sorted(got) != W:
            continue
        if word is None or all(word[d-1] == crossing(x,h[u])
                               for x,u,d in zip(R,assignment,got,strict=True)):
            count += 1
    return count


def fixed_math(done):
    meter = TestMeter()
    S = graph_of(list("abcdef"), [("a","b"),("a","c"),("a","d"),("b","e"),("b","f")])
    log = {"graph":S,"skeleton":["a","b"]}
    g = f.prepare(log, {"a":["c","d"],"b":["e","f"]}, [("a","b")], {"a":0,"b":5})
    unguarded, _ = f.allocate(g, (), None, meter)
    guarded = []
    for cuts in ((1,), (3,), (1,3), (2,4), (0,6)):
        for word in product(range(len(cuts)+1), repeat=5):
            if len(cuts)==2 and sum(word)>3 and word[0] != 0:
                continue
            answer, _ = f.allocate(g,cuts,word,meter)
            guarded.append((answer is not None) == (literal_oracle(g,cuts,word)>0))
    check(literal_oracle(g)==2 and unguarded is not None and all(guarded),
          "independent literal colored allocation oracle, positive even and guarded negatives", done)
    check(verify_certificate(S, f.named_source(g, unguarded))["valid"],
          "literal source construction preserves exact same-host names", done)
    star_rec = fixture_roster()
    qpair = star_rec["pairs"][0]
    gpair = geometry(star_rec, qpair, {"r":0})
    same = f.guarded(star_rec, qpair, gpair, (1,1), tuple(qpair["removed"]), meter)
    different = f.guarded(star_rec, qpair, gpair, (2,4), tuple(qpair["removed"]), meter)
    check(same["status"] == different["status"] == "POSITIVE",
          "true sibling coincident and distinct physical gap choices", done)
    q = graph_of(list("01234567"), [("0", str(i)) for i in (1,4,5,6,7)] + [("2","4"),("3","6")])
    T = graph_of(q["vertices"]+["j","z"], q["edges"]+[["1","j"],["7","z"]])
    rec = bare(T) | {"start":{"representative":"unrelated"}}
    log = log_for(rec, ["j","z"])
    gg = geometry(rec, log, {v:int(v) for v in log["skeleton"]})
    inv = f.guarded(rec, log, gg, (3,3), ("j","z"), meter)
    check(inv["status"]=="POSITIVE" and inv["witness"]["word"] == (0,2,0,2,2,2,2),
          "D355 literal 20 inversion with distinct actual hosts", done)
    rec = bare(graph_of(list("abxy"), [("a","b"),("a","x"),("x","y")])) | {"start":{"representative":"unrelated"}}
    log = log_for(rec, ["x","y"])
    gg = geometry(rec, log, {"a":0})
    positive = f.guarded(rec,log,gg,(1,1),("y","x"),meter)
    negative = f.guarded(rec,log,gg,(1,1),("x","y"),meter)
    check(positive["status"]=="POSITIVE" and negative["status"]=="RESTORED_WEIGHT_INVALID"
          and positive["witness"]["target"]["x"]==2 and positive["witness"]["target"]["y"]==1,
          "terminal arm literal inner edge and reversed assignment", done)
    T = graph_of(list("abc"), [("a","b"),("b","c")])
    rec = bare(T) | {"start":{"representative":"unrelated"}}
    log = log_for(rec, ["b","c"])
    g = geometry(rec, log, {"a":0})
    check(f.guarded(rec,log,g,(0,0),("b","c"),meter)["status"]=="POSITIVE",
          "elementary singleton, empty inventory and duplicated endpoint cut", done)
    star_edges = [("u",v) for v in "awcre"]
    Q = graph_of(list("awcreu"), star_edges)
    base = {"u":0,"a":1,"w":2,"c":3,"r":4,"e":5}
    for host, success in (("r", True), ("c", False)):
        T = graph_of(Q["vertices"]+["z"],Q["edges"]+[[host,"z"]])
        rec = bare(T) | {"start":{"representative":"z"}}
        log = log_for(rec, ["w"])
        g = geometry(rec, log, base)
        sol = f.guarded(rec,log,g,(6,),("w",),meter)
        check((sol["status"]=="POSITIVE") == success, "forced top tail and actual quota parity " + host, done)
        if success:
            check(sol["witness"]["target"]["w"]==6 and sol["witness"]["target"]["z"]==2
                  and f.midpoint_path(Q,base,["r","u"],"u","r")==[("u","r","w",2,2)]
                  and f.midpoint_path(Q,base,["r","u"],"r","u") is None,
                  "literal alternate delete, midpoint transfer and incompatible donor supply", done)
    bad_proj = lambda: f.compress_marks({"a":0,"b":1,"c":3},["a","b","c"],1,3)
    reduced = f.compress_marks({"a":0,"b":1,"c":3},["a","b","c"],2,3)
    l = {"graph":graph_of(list("abc"),[("a","b"),("b","c")]),"skeleton":list("abc")}
    check(f.prepare(l,dict.fromkeys("abc",[]),[("a","b"),("b","c")],reduced) is None,
          "unoccupied core projection can collide with consecutive actual weights",done)
    R = fixture_roster()
    bad = deepcopy(R["singles"][0])
    bad["skeleton"] = ["b"]
    wrong_boundary = deepcopy(R["singles"][0])
    wrong_boundary["boundary"][0]["host"] = "c"
    wrong_root = deepcopy(R["singles"][0])
    wrong_root["rooted_transports"][0]["map"]["r"] = "b"
    changed_original = deepcopy(R)
    changed_original["target"]["edges"].pop()
    changed_source = deepcopy(R)
    changed_source["start"]["labels"]["r"]=1
    for failure in (bad_proj, lambda:f.validate_log(R,bad), lambda:f.validate_log(R,wrong_boundary),
                    lambda:f.validate_log(R,wrong_root),
                    lambda:f.validate_input(changed_original,meter),lambda:f.validate_input(changed_source,meter)):
        try:
            failure()
        except ValueError:
            pass
        else:
            raise ValueError("misbound projection/original/source admitted")
    check(True,"wrong skeleton, source, original, actual boundary and occupied projection rejected",done)
    check(not verify_certificate(T,base,verify_graph(Q)["graph_digest"])["valid"],
          "unchanged checker rejects a source presented as an original",done)
    rejected = f.distinct_allowed({"status":"POSITIVE_STOP"})
    partial = f.distinct_allowed({"status":"INCOMPLETE"})
    check(not rejected and not partial and f.distinct_allowed({"status":"COMPLETE_NONFINDING"}),
          "two-block gate conditions",done)
    actual, witness = f.two_cells(star_rec, qpair, gpair, 5, "distinct", meter, lambda row:None)
    check(witness is not None and witness["cuts"][0]!=witness["cuts"][1] and actual["POSITIVE"]==1,
          "actual distinct block stream and literal first checked stop",done)

    small=graph_of(list("abcd"),[("a","b"),("a","c"),("b","d")])
    m=f.prepare({"graph":small,"skeleton":["a","b"]},{"a":["c"],"b":["d"]},[("a","b")],{"a":0,"b":3})
    stop=StopAt("dp-transition",(1,2,"b"))
    check_cutoff(stop,lambda:f.allocate(m,(),None,stop),
                 {"used_mask":0,"remaining":(1,1),"residual_label":1,"proposal":(1,2,"b")},[],
                 "fixed actual dead-end backtrack preserves parent quota before next proposal",done)

    stop=StopAt("word-tile",(2,0))
    stream=f.guarded_words(2,[1,4],stop)
    first=next(stream)
    check(first==(1,1),"fixed leading word before backtrack",done)
    f.frontier(stop,word=first)
    check_cutoff(stop,lambda:next(stream),{"word_prefix":(),"word":None},[],
                 "fixed 11 to 20 backtracking preserves exact tiling prefix",done)

    names=tuple(qpair["removed"])
    stop=StopAt("physical-gap-order",((1,1),tuple(reversed(names))))
    f.guarded(star_rec,qpair,gpair,(1,1),names,stop)
    check_cutoff(stop,lambda:f.guarded(star_rec,qpair,gpair,(1,1),tuple(reversed(names)),stop),
                 {"cuts":(1,1),"order":tuple(reversed(names)),"word":None,"used_mask":None},[],
                 "fixed second physical gap order precharged with exact fresh cursor",done)

    stop=StopAt("reuse-admitted-projected-source-fiber",(0,5))
    f.frontier(stop,block="coincident",projection=3,word=(1,1))
    check_cutoff(stop,lambda:f.distinct_block(star_rec,[(0,5,gpair)],stop,lambda row:None),
                 {"block":"distinct","projection":5,"log":qpair["removed"],"word":None},[],
                 "fixed distinct reuse precharge names the active projection",done)


def run(root,native,run_case,seal,gate,preflight,clock,planned,pulse_book,caps):
    done=[]
    (root/"runs").mkdir(exist_ok=True)
    fixed_math(done)
    rec=fixture_roster()
    with TemporaryDirectory(dir=root/"runs") as tmp:
        d=Path(tmp)
        complete=run_case("fixed",rec,d/"full",native)
        seal(d/"full","fixed")
        events=[json.loads(x) for x in (d/"full"/"EVENTS.jsonl").read_bytes().splitlines()]
        check(complete["lanes"]["C"]["status"]=="COMPLETE"
                and any(r["event"]=="P2_gate" and not r["released"] and r["P1"]["positive"] for r in events),
              "actual completed positive P1 denies P2",done)
        limited=deepcopy(caps)
        limited["C"]["states"]=3
        partial=run_case("fixed-cap",rec,d/"cap",native,limited)
        seal(d/"cap","fixed-cap")
        row=partial["lanes"]["C"]
        kept=[json.loads(x) for x in (d/"cap"/"EVENTS.jsonl").read_bytes().splitlines()]
        check(row["status"]=="INCOMPLETE" and row["measurement"]["pending"]["phase"]=="P1"
              and row["measurement"]["states"]==3 and not any(r["event"]=="P2_gate" for r in kept),
              "actual INCOMPLETE P1 preserves pending quota and does not release P2",done)
        # Fixed mock P1 terminal return qualifies downstream gates. It is never
        # reachable from any production worker argument or record field.
        real=f.one_name
        def negative_p1(rec,meter,emit):
            return {"status":"COMPLETE","positive":0,"test_injection":True}
        f.one_name=negative_p1
        try:
            p2=run_case("fixed-p2",rec,d/"p2",native)
            seal(d/"p2","fixed-p2")
            raw=[json.loads(x) for x in (d/"p2"/"EVENTS.jsonl").read_bytes().splitlines()]
            what=p2["lanes"]["C"]["tally"]
            check(what["coincident"]["status"]=="POSITIVE_STOP" and what["distinct"]["status"]=="UNVISITED"
                  and any(r["event"]=="P2_gate" and r["P1"]["test_injection"] and r["released"] for r in raw)
                  and any(r["event"]=="distinct_gate" and not r["released"] for r in raw),
                  "fixed completed-negative P1 drives actual P2, positive coincident denies distinct",done)
            partial=run_case("fixed-p2-cap",rec,d/"p2-cap",native,limited)
            seal(d/"p2-cap","fixed-p2-cap")
            active=partial["lanes"]["C"]
            raw=[json.loads(x) for x in (d/"p2-cap"/"EVENTS.jsonl").read_bytes().splitlines()]
            check(active["status"]=="INCOMPLETE" and active["measurement"]["pending"]["block"]=="coincident"
                  and active["measurement"]["state_stack"]
                  and any(r["event"]=="P2_gate" and r["released"] for r in raw)
                  and not any(r["event"]=="distinct_gate" for r in raw),
                  "actual capped coincident allocation preserves pending log/projection/receipt and denies distinct",done)
            actual_coincident=f.coincident_block
            def completed_negative_coincident(rec,meter,emit):
                log=rec["pairs"][0]
                p=5
                ranks=f.compress_marks(rec["start"]["labels"],log["skeleton"],p,5)
                f.frontier(meter,phase="P2",block="coincident",projection=p,log=log["removed"])
                supplied=geometry(rec,log,ranks)
                if not f.unguarded(log,supplied,meter,emit):
                    raise ValueError("fixed distinct-release fixture lacks actual unguarded source")
                return {"status":"COMPLETE_NONFINDING","test_injection":True}, [(0,p,supplied)]
            f.coincident_block=completed_negative_coincident
            try:
                actual_distinct=run_case("fixed-distinct",rec,d/"distinct",native)
                seal(d/"distinct","fixed-distinct")
                raw=[json.loads(x) for x in (d/"distinct"/"EVENTS.jsonl").read_bytes().splitlines()]
                what=actual_distinct["lanes"]["C"]["tally"]
                check(what["distinct"]["status"]=="POSITIVE_STOP"
                      and any(r["event"]=="distinct_gate" and r["released"] and r["coincident"]["test_injection"] for r in raw)
                      and any(r["event"]=="two_cell" and r["block"]=="distinct" and r["result"]["status"]=="POSITIVE" for r in raw),
                      "fixed completed-negative coincident drives actual distinct gate and checked witness",done)
            finally:
                f.coincident_block=actual_coincident
        finally:
            f.one_name=real
    try:
        gate("stale","stale")
    except ValueError:
        check(True,"stale release denied before worker",done)
    else:
        raise ValueError("stale release accepted")
    check(planned(caps["job"]["wall"])==38_709_248 and planned(caps["job"]["wall"])<pulse_book,
          "full-ceiling controller watchdog native I/O booking",done)
    preflight({"booked":{"read":0,"write":0}},0,{"read":0,"write":0},{"read":0,"write":0})
    try:
        preflight({"booked":{"read":caps["job"]["read"],"write":0}},1,
                  {"read":0,"write":0},{"read":0,"write":0})
    except ValueError:
        check(True,"combined native pre-digest guard rejects adverse booking",done)
    else:
        raise ValueError("unsafe combined book accepted")
    check(clock((1.,2.),(0.,0.),{"cpu":1,"wall":2})[1]
          and not clock((1.01,2.),(0.,0.),{"cpu":1,"wall":2})[1],
          "exact inclusive native clock boundary",done)
    return done
