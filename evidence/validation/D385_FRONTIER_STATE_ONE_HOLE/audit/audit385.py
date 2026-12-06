"""Independent retained-only D385 audit. No candidate producer imports."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "evidence/validation/D385_FRONTIER_STATE_ONE_HOLE"
sys.path[:0] = [str(ROOT), str(ROOT / "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from lcl.verify import verify_certificate, verify_graph
from support366 import Native

EXPECTED = json.loads(r'''{"A":["75819f6a7babd8a95aed6575a5cdd91c78633e933f35ba5c9eef1ad949a0454c","552b2fd52f19fe8926cbd8c8e2df71766ac8e09fbebeccbea545b8b8359da592",[5,9,8,4]],"B":["57c53da5a2eb89bd453c46593b93bf7c0e48d16d3b8e06427c5e0950abac8129","ab214fed8b54344e12a2c88905ae42e3b7494bc1ad6f128abfb0db0cca165ab0",[5,9,8,4]],"C":["05755fecb837796f4a2bb2ea61c755425240883aaf79030850b72b8aefbc6675","fc93fa9ab727590874a9bc0f538f7286150fab8ca6b68fb122f6d81edc4360e9",[5,11,10,6]],"D":["454a0e2b63555e6100f675246660f40b0627091c9407b643dfd73acd5a22fa5d","3db8a7af7debbad9b30e18b7eb15004d813ba9a56c478d7029435f0c2f4102de",[5,11,10,6]],"E":["2813cb11cc966d3e6dc5f92a94f4dd6535b68f595114dcf0970b41caf97dfcba","7b281ebc3a7d2988c1863edfc6e67c44446142a62d6c72182b022a90c40b6dd4",[7,12,11,5]],"F":["7c50b5cf69ba4ba5bae2568361e5a44a344d4d0cabbe3ade22dcbb9af7cf3c53","feb55ab438e07aca94f2c78b207b55cdd934f7144a96b9d00cd0c3d1df9bf278",[7,12,11,5]],"G":["31808705d9c51f6fe2d4a203f235e672023dcc122a5a27a7cce964e12abf5969","8448b3f7b9897e3ce57c4e804694ce91a4fd6e27dbae8c6804428fc347351028",[7,14,13,7]],"H":["52fb025668afe47a9ad918ee6a21493cc64cd977db6e0ea30118f953033e8c58","dc5d08633cb8d750bc5629c3a77845e61cae34bc8d7e247bae6bdc9c214e2b4d",[7,14,13,7]]}''')
U = (0, 0)


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(path):
    with path.open("rb") as f:
        import hashlib
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path, cap=64 * 2**20):
    assert 0 < path.stat().st_size <= cap, path
    return json.loads(path.read_bytes())


def edge(pair):
    assert len(pair) == 2 and pair[0] != pair[1], pair
    return tuple(sorted(pair))


def actual_graph(case, row):
    graph = row["graph"]
    reverse = dict(graph, spine=graph["spine"][::-1])
    stable, flipped, dims = EXPECTED[case]
    assert sha256(canonical(graph)).hexdigest() == row["digest"] == stable
    assert sha256(canonical(reverse)).hexdigest() == flipped
    check = verify_graph(graph)
    assert check["valid"] and check["graph_digest"] == stable, check
    adj = {v: set() for v in graph["vertices"]}
    for u, v in graph["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    core = {v for v in adj if len(adj[v]) > 1}
    assert [len(core), len(adj), len(graph["edges"]), len(adj) - len(core)] == dims
    return graph, adj, core


def suffixes(graph, adj, spine):
    """Derive physical suffixes by deleting actual predecessor edges."""
    original = set(map(edge, graph["edges"]))
    assert all(edge((u, v)) in original for u, v in zip(spine, spine[1:]))
    names, edges = [], []
    for i, root in enumerate(spine):
        blocked = {spine[i - 1]} if i else set()
        known, queue = {root}, [root]
        for v in queue:
            for u in adj[v] - known - blocked:
                known.add(u)
                queue.append(u)
        names.append(known)
        edges.append({(a, b) for a, b in original if {a, b} <= known})
        assert len(edges[-1]) + 1 == len(known)
    return names + [set()], edges + [set()]


def palette(p, state):
    h, g = tuple(state)
    assert type(h) is int and type(g) is int
    if (h, g) == U:
        return set(range(p + 1)), set(range(1, p + 1))
    assert 1 <= h <= p and 1 <= g <= p + 1, (p, state)
    return set(range(p + 2)) - {h}, set(range(1, p + 2)) - {g}


def local(row, spine, parts, adj, core, lane):
    names, edges = parts
    i, j = row["i"], row["j"]
    entering, outgoing = tuple(row["in"]), row["out"]
    assert 0 <= i < j <= len(spine) and j-i <= (1 if lane == "U1" else 2), row
    if lane != "H2":
        assert entering == U and (outgoing is None or tuple(outgoing) == U), row
    if i == 0:
        assert entering == U, row
    L, D = palette(len(edges[i]), entering)
    assert [row["incoming_L"], row["incoming_D"]] == [sorted(L), sorted(D)], row
    c, eps = row["c"], row["epsilon"]
    assert type(c) is int and type(eps) is int and eps in {-1, 1}, row
    future = j < len(spine)
    assert (outgoing is not None) == future, row
    R, W = palette(len(edges[j]), outgoing) if future else (set(), set())
    assert [row["outgoing_L"], row["outgoing_D"]] == [sorted(R), sorted(W)], row
    image = {c + eps*x for x in R}
    assert 0 not in image and image <= L and W <= D, row
    if not future:
        assert (c, eps) == (0, 1), row
    f = row["settled"]
    settled = names[i] - names[j]
    settled_edges = edges[i] - edges[j]
    assert set(f) == settled and f[spine[i]] == 0 and all(type(x) is int for x in f.values()), row
    assert sorted(f.values()) == sorted(L - image), row
    assert sorted(map(edge, row["settled_edges"])) == sorted(settled_edges), row
    assert row["quota"] == {u: len(adj[u] - core) for u in settled & core}, row
    endpoints = dict(f)
    if future:
        endpoints[spine[j]] = c
    by_weight = {abs(endpoints[a] - endpoints[b]): (a, b) for a, b in settled_edges}
    assert len(by_weight) == len(settled_edges) and sorted(by_weight) == sorted(D - W), row
    if outgoing is None or tuple(outgoing) == U:
        return None
    h, g = outgoing
    h = c + eps*h
    local_owner = next((v for v,x in f.items() if x == h), None)
    if h not in L:
        assert entering != U and entering[0] == h and local_owner is None, row
    else:
        assert local_owner is not None, row
    if g not in D:
        assert entering != U and entering[1] == g and g not in by_weight, row
    else:
        assert g in by_weight, row
    return {"relative_label": h, "weight": g,
            "local_label_owner": local_owner,
            "local_weight_owner": by_weight.get(g),
            "label_inherited": h not in L, "weight_inherited": g not in D}


def certificate(graph, graph_digest, f):
    report = verify_certificate(graph, f, graph_digest)
    assert report["valid"], report
    m = len(graph["edges"])
    assert sorted(f.values()) == list(range(m + 1))
    assert sorted(abs(f[u] - f[v]) for u,v in graph["edges"]) == list(range(1,m+1))
    return m


def complete(solution, graph, graph_digest, spine, parts, adj, core, lane):
    f, path, details = {}, solution["path"], []
    assert path
    place, sign, index, prior = 0, 1, 0, U
    checks = 0
    for row in path:
        assert (row["i"], tuple(row["in"])) == (index, prior), row
        hole = local(row, spine, parts, adj, core, lane)
        checks += len(row["settled_edges"])
        labels = row["settled"]
        assert not (labels.keys() & f.keys()), row
        f.update({v: place + sign*x for v,x in labels.items()})
        if hole is not None:
            details.append((row["j"], place + sign*hole["relative_label"], hole))
        if row["out"] is not None:
            place, sign = place + sign*row["c"], sign*row["epsilon"]
            prior = tuple(row["out"])
        index = row["j"]
    assert index == len(spine) and path[-1]["out"] is None and f == solution["labels"]
    assert checks == certificate(graph, graph_digest, f)
    owners_x = {x: v for v,x in f.items()}
    owners_d = {abs(f[u]-f[v]): edge((u,v)) for u,v in graph["edges"]}
    holes = []
    for j, x, info in details:
        g = info["weight"]
        u, e = owners_x[x], owners_d[g]
        assert u not in parts[0][j] and e not in parts[1][j], (j, x, info)
        assert info["local_label_owner"] in {None, u}
        assert info["local_weight_owner"] in {None, e}
        holes.append({"frontier": j, "label": x, "label_owner": u,
                      "weight": g, "weight_owner": list(e)})
    assert holes == solution["holes"], (holes,solution["holes"])
    return checks, holes

DIRECTIONS = ("forward", "reverse")
LANES = ("U1", "U2", "H2")
BOOK_FILES = ("SEEDS.json", "EVENTS.jsonl", "PULSE.json", "OUTCOME.json")
MIB, GIB = 2**20, 2**30
ATTEMPT_LIMITS = {"events": 1_500_000, "states": 1_000_000, "ops": 500_000_000, "cpu": 120, "wall": 180}
BASELINE_LIMITS = {"events": 1_000_000, "ops": 1_000_000_000, "cpu": 180, "wall": 270}
LANE_LIMITS = {"attempts": 2, "events": 3_000_000, "ops": 1_000_000_000, "cpu": 240, "wall": 360}
JOB_LIMITS = {"attempts": 6, "events": 10_000_000, "ops": 4_000_000_000, "cpu": 900, "wall": 1350,
              "read": 512*MIB, "write": 512*MIB}
RAW_LIMIT = 64*MIB


def need_leq(row, limits):
    for k, bound in limits.items():
        assert type(row[k]) in {int,float} and 0 <= row[k] <= bound, (k, row, bound)


def sha_shape(ident):
    assert isinstance(ident,str) and len(ident) == 64 and set(ident) <= set("0123456789abcdef"), ident


def events(path):
    with path.open("rb") as stream:
        for ordinal, data in enumerate(stream, 1):
            assert len(data) <= MIB and data.endswith(b"\n"), (path, ordinal, len(data))
            row = json.loads(data)
            assert isinstance(row,dict) and isinstance(row.get("event"),str), (path, ordinal)
            yield ordinal, row


def scope_seed(seed, graph, spine, parts, core):
    f = seed["labels"]
    assert set(f) == set(graph["vertices"]) and all(type(x) is int for x in f.values())
    assert sorted(f.values()) == list(range(len(f))) and f[spine[0]] == 0
    local_defects = []
    edges = parts[1]
    for i, v in enumerate(spine):
        actual = Counter(abs(f[a]-f[b]) for a,b in edges[i]-edges[i+1])
        intended = Counter(range(len(edges[i+1])+1, len(edges[i])+1))
        local_defects.append([v, sorted([d, actual[d]-intended[d]]
                                        for d in actual.keys() | intended.keys() if actual[d]!=intended[d])])
    assert seed["local_defects"] == local_defects, (seed, local_defects)
    ds = {abs(f[u]-f[v]) for u,v in graph["edges"]}
    repeats = Counter(abs(f[u]-f[v]) for u,v in graph["edges"] if u in core and v in core)
    assert seed["delta"] == len(graph["edges"])-len(ds)
    assert seed["repeated_core"] == sorted([d,n] for d,n in repeats.items() if n>1)


def reflected_receipt(seed, baseline, adj, root):
    candidate, switches = baseline["reflection"], baseline["switches"]
    if candidate is None:
        assert not switches
        return
    parent = {root: None}
    order = [root]
    for v in order:
        for u in sorted(adj[v] - parent.keys()):
            parent[u] = v
            order.append(u)
    assert switches == [v for v in order if v in set(switches)] and root not in switches
    descendants = {v: {v} for v in order}
    for v in reversed(order[1:]):
        descendants[parent[v]].update(descendants[v])
    f = dict(seed["labels"])
    for v in switches:
        labels = {f[u] for u in descendants[v]}
        axis = min(labels)+max(labels)
        assert {axis-x for x in labels} == labels, (v, labels)
        for u in descendants[v]:
            f[u] = axis-f[u]
    assert f == candidate


def prefix_owner(prefix, spine):
    place, sign = 0, 1
    by_label, by_weight = {}, {}
    for row in prefix:
        f = dict(row["settled"])
        for v,x in f.items():
            absolute = place+sign*x
            assert absolute not in by_label
            by_label[absolute]=v
        if row["out"] is not None:
            f[spine[row["j"]]] = row["c"]
            place, sign = place+sign*row["c"], sign*row["epsilon"]
        for a,b in row["settled_edges"]:
            difference=abs(f[a]-f[b])
            assert difference not in by_weight
            by_weight[difference]=list(edge((a,b)))
    out=prefix[-1]["out"]
    if out is None or tuple(out)==U:
        return None
    label, weight = place+sign*out[0], out[1]
    return {"label": label, "label_owner": by_label[label],
            "weight": weight, "weight_owner": by_weight[weight]}


class Attempt:
    def __init__(self, direction, lane, spine, parts, adj, core):
        self.direction, self.lane = direction, lane
        self.spine, self.parts, self.adj, self.core = spine, parts, adj, core
        self.stack, self.finished = [], {}
        self.counts = Counter()
        self.local_holes = []
        self.nonrenewable = []
        self.local_edges = 0
        self.evidence = []

    def handle(self, ordinal, row):
        name = row["event"]
        if name=="state_entry":
            key=(row["i"],tuple(row["state"]))
            assert key not in self.finished and key not in [s["key"] for s in self.stack], row
            if self.stack:
                transition=self.stack[-1]["pending"]
                assert transition is not None and transition["out"] is not None
                assert key==(transition["j"],tuple(transition["out"])), row
            else:
                assert key==(0,U) and not self.finished, row
            palette(len(self.parts[1][key[0]]), key[1])
            self.stack.append({"key":key,"pending":None,"chosen":None})
            self.counts["states"]+=1
        elif name=="local_positive":
            state=self.stack[-1]
            t=row["transition"]
            assert state["pending"] is None and state["chosen"] is None
            assert state["key"]==(t["i"],tuple(t["in"])), row
            hole=local(t,self.spine,self.parts,self.adj,self.core,self.lane)
            arrival=[s["pending"] for s in self.stack[:-1]]+[t]
            owner=prefix_owner(arrival,self.spine)
            assert owner==row["holes"], (ordinal,owner,row)
            state["pending"]=t
            state["ordinal"]=ordinal
            state["hole"]=owner
            self.local_edges+=len(t["settled_edges"])
            self.counts["local_feasible"]+=1
            if t["out"] is not None and (t["j"],tuple(t["out"])) in self.finished:
                self.counts["memo_hits"]+=1
            if hole is not None:
                self.local_holes.append({"ordinal":ordinal, "i":t["i"],"j":t["j"],"in":t["in"],"out":t["out"],
                                         "embedding":[t["c"],t["epsilon"]],"owners":owner,
                                         "inherited":[hole["label_inherited"],hole["weight_inherited"]]})
        elif name=="local_suffix":
            state=self.stack[-1]
            t=state["pending"]
            assert t is not None and all(row[k]==t[k] for k in ("i","j","in","out")), row
            status="POSITIVE" if t["out"] is None else self.finished[t["j"],tuple(t["out"])]["status"]
            assert row["status"]==status, row
            if status=="POSITIVE":
                state["chosen"]=t
            else:
                self.counts["local_dead"]+=1
                if state["hole"] is not None and len(self.nonrenewable)<8:
                    self.nonrenewable.append({"arrival_ordinal":state["ordinal"],"suffix_ordinal":ordinal,
                                              "transition":t,"hole_owners":state["hole"]})
            state["pending"]=None
        elif name=="state_finish":
            state=self.stack.pop()
            assert (row["i"],tuple(row["state"]))==state["key"] and state["pending"] is None, row
            status="POSITIVE" if state["chosen"] is not None else "EXHAUSTED"
            assert status==row["status"], row
            self.finished[state["key"]]=state | {"status":status}
        else:
            raise ValueError(("unexpected attempt event",row))

    def finish(self, row, graph, graph_digest):
        assert (row["direction"],row["lane"])==(self.direction,self.lane), row
        status=row["status"]
        assert status in {"POSITIVE","EXHAUSTED","INCOMPLETE"} and (row["reason"] is None)==(status!="INCOMPLETE"), row
        measurement=row["measurement"]
        need_leq(measurement,ATTEMPT_LIMITS)
        sha_shape(measurement["digest"])
        assert measurement["within_time"] is True
        assert 0 <= row["counts"]["embeddings"] <= measurement["events"]
        for key in ("states","local_feasible","local_dead","memo_hits"):
            declared=row["counts"][key]
            observed=self.counts[key]
            if status=="INCOMPLETE" and key in {"local_feasible","states"}:
                assert observed<=declared<=observed+1,(key,observed,declared,row)
            elif status=="INCOMPLETE" and key=="memo_hits":
                assert max(0,observed-1)<=declared<=observed,(key,observed,declared,row)
            else:
                assert declared==observed,(key,declared,observed,row)
        root=self.finished.get((0,U))
        full=row["witness"]
        if status!="INCOMPLETE":
            assert not self.stack and measurement["state_stack"]==[] and measurement["pending"] is None, row
            assert root is not None and root["status"]==status, row
        else:
            observed=[[s["key"][0],list(s["key"][1])] for s in self.stack]
            stored=measurement["state_stack"]
            assert stored==observed or (stored[:-1]==observed and len(stored)==len(observed)+1),row
        assert (full is not None)==(status=="POSITIVE"),row
        count, holes, windows = 0, [], []
        if full is not None:
            cursor=root
            recovered=[]
            while cursor is not None:
                t=cursor["chosen"]
                assert t is not None
                recovered.append(t)
                cursor=None if t["out"] is None else self.finished[t["j"],tuple(t["out"])]
            assert recovered==full["path"],row
            count,holes=complete(full,graph,graph_digest,self.spine,self.parts,self.adj,self.core,self.lane)
            windows=[t["j"]-t["i"] for t in recovered]
        return {"status":status,"finish_counts":row["counts"],"measurement":measurement,
                "original_edges": count,"checked_local_edges":self.local_edges,"windows":windows,"holes":holes,
                "local_hole_receipts":len(self.local_holes),"local_hole_examples":self.local_holes[:8],
                "nonrenewable_H_examples":self.nonrenewable}

def audit_case(folder, case, frozen, booking):
    graph,adj,core=actual_graph(case,frozen)
    graph_id=frozen["digest"]
    known_paths={direction:(graph["spine"] if direction=="forward" else graph["spine"][::-1]) for direction in DIRECTIONS}
    parts={d:suffixes(graph,adj,spine) for d,spine in known_paths.items()}
    result=read(folder/"OUTCOME.json",MIB)
    seal=read(folder/"SEAL.json",MIB)
    assert seal["case"]==result["case"]==case and result["graph_digest"]==graph_id
    assert booking["seal"]==digest(folder/"SEAL.json")
    assert set(seal["files"])==set(BOOK_FILES)
    size=(folder/"SEAL.json").stat().st_size
    scope_read=0
    for name in BOOK_FILES:
        path=folder/name
        nbytes=path.stat().st_size
        assert path.resolve().is_relative_to(folder.resolve()) and nbytes<=RAW_LIMIT
        assert {"bytes":nbytes,"sha256":digest(path)}==seal["files"][name],name
        size+=nbytes
        scope_read+=nbytes
    assert size<=RAW_LIMIT
    native,booked=seal["native"],seal["booked"]
    need_leq(booked,{k:JOB_LIMITS[k] for k in ("cpu","wall","read","write")})
    assert native["memory_limit"]==GIB and native["active_process_limit"]==1
    assert 0<native["peak_commit"]<=GIB
    assert booked["read"]>=native["read"]+scope_read
    for key in ("read","write"):
        control=booking["controller_io"][key]
        assert 0<=control<=RAW_LIMIT and booked[key]+control<=JOB_LIMITS[key], (key,booking,booked)
    assert booking["poll"]["booked_bytes"]>=0
    pulse=read(folder/"PULSE.json",2048)
    assert pulse["mode"] is None and pulse["job"]==result["counters"] and pulse["candidate_digest"] is None,pulse
    seeds=read(folder/"SEEDS.json",MIB)
    assert set(seeds)<=set(DIRECTIONS)
    for direct,row in seeds.items():
        scope_seed(row,graph,known_paths[direct],parts[direct],core)
    phases = result["directions"]
    assert set(phases)==set(DIRECTIONS) and all(set(phases[d])==set(LANES) for d in DIRECTIONS)
    attempts={}
    local=None
    active=None
    baseline=None
    seed_freeze=False
    baseline_positive=[]
    registered=[(d,ln) for d in DIRECTIONS for ln in LANES]
    book_order=[]
    baseline_limit=None
    last_ordinal=0
    implied={}
    for ordinal,row in events(folder/"EVENTS.jsonl"):
        name=row["event"]
        last_ordinal=ordinal
        if name=="seeds_frozen":
            assert baseline is None and not seed_freeze
            assert row["sha256"]==seal["files"]["SEEDS.json"]["sha256"] and set(seeds)==set(DIRECTIONS)
            seed_freeze=True
        elif name=="baseline_limit":
            assert baseline is None and baseline_limit is None and isinstance(row["reason"],str)
            baseline_limit=row["reason"]
        elif name=="baseline_finish":
            assert baseline is None and row["status"]==result["baseline"]
            assert row["status"]==("COMPLETE" if baseline_limit is None else "INCOMPLETE")
            assert row["seeds_frozen"] is seed_freeze
            baseline=row
            measured=baseline["measurement"]
            need_leq(measured,BASELINE_LIMITS)
            sha_shape(measured["digest"])
            assert measured["within_time"] is True
            if row["status"]=="COMPLETE":
                assert seed_freeze and set(row["corrections"])==set(DIRECTIONS)
            for direct,correction in row["corrections"].items():
                reflected_receipt(seeds[direct],correction,adj,known_paths[direct][0])
                for kind in ("composition","reflection"):
                    labels=correction[kind]
                    if labels is not None:
                        baseline_positive.append({"direction":direct,"kind":kind,
                                                  "original_edges":certificate(graph,graph_id,labels),
                                                  "label_sha256":sha256(canonical(labels)).hexdigest()})
                if correction["composition"] is not None:
                    lengths=correction["tile_lengths"]
                    assert all(k in {1,2} for k in lengths) and sum(lengths)==len(known_paths[direct])
                    f0=correction["composition"]
                    i=0
                    for k in lengths:
                        names,edges=parts[direct]
                        numbers=sorted(f0[u] for u in names[i])
                        assert numbers==list(range(numbers[0],numbers[-1]+1))
                        assert f0[known_paths[direct][i]] in {numbers[0],numbers[-1]}
                        p=len(edges[i])
                        assert sorted(abs(f0[a]-f0[b]) for a,b in edges[i])==list(range(1,p+1))
                        i+=k
                else:
                    assert correction["tile_lengths"] is None
        elif name in {"attempt_start","implied"}:
            assert seed_freeze and baseline is not None and local is active is None
            key=(row["direction"],row["lane"])
            assert key in registered and key not in book_order
            if book_order:
                assert registered.index(key)>registered.index(book_order[-1]),row
            book_order.append(key)
            if name=="attempt_start":
                active=key
                direct,lane=key
                assert not any(d==direct and x["status"]=="POSITIVE" for (d,_),x in attempts.items())
                local=Attempt(direct,lane,known_paths[direct],parts[direct],adj,core)
            else:
                d,ln=key
                src=row["source"]
                assert LANES.index(src)<LANES.index(ln) and attempts[d,src]["status"]=="POSITIVE"
                expected={"status":"IMPLIED","source":src}
                assert phases[d][ln]==expected
                implied[key]=expected
        elif name=="attempt_finish":
            assert local is not None and active==(row["direction"],row["lane"])
            d,ln=active
            attempts[d,ln]=local.finish(row,graph,graph_id)
            expected={k:v for k,v in row.items() if k not in {"event","direction","lane","witness"}}
            assert phases[d][ln]==expected,(row,phases[d][ln])
            local=active=None
        else:
            assert local is not None,row
            local.handle(ordinal,row)
    assert baseline is not None and local is active is None
    for d,ln in registered:
        if (d,ln) not in attempts and (d,ln) not in implied:
            assert phases[d][ln]["status"]=="UNVISITED",(d,ln,phases[d][ln])
            if seed_freeze:
                assert isinstance(phases[d][ln].get("reason"),str),(d,ln,phases[d][ln])
    lane_sums={ln:dict.fromkeys(("events","ops","cpu","wall","attempts"),0) for ln in LANES}
    for (_,ln),att in attempts.items():
        lane_sums[ln]["attempts"]+=1
        for k in ("events","ops","cpu","wall"):
            lane_sums[ln][k]+=att["measurement"][k]
    for ln,subset in lane_sums.items():
        need_leq(subset,LANE_LIMITS)
        for k,v in subset.items():
            assert abs(v-result["lane_counters"][ln][k])<1e-7,(ln,k,v,result)
    combined={
       "attempts":len(attempts),
       "events":baseline["measurement"]["events"]+sum(row["events"] for row in lane_sums.values()),
       "ops":baseline["measurement"]["ops"]+sum(row["ops"] for row in lane_sums.values()),
    }
    assert combined==result["counters"], (combined,result)
    need_leq(combined,{k:JOB_LIMITS[k] for k in combined})
    return {"original":graph_id,"seal":booking["seal"],"raw_bytes":size,"events_rows":last_ordinal,
            "seed_summary":{d:{k:row[k] for k in ("delta","repeated_core")} for d,row in seeds.items()},
            "baseline_measurement":baseline["measurement"],"baseline_positives":baseline_positive,
            "baseline_status":result["baseline"],"booking":booking,"native":native,"worker_booked":booked,
            "attempts":{"/".join(key):row for key,row in attempts.items()},"lane_status":phases,
            "charges":combined,"controller_io":booking["controller_io"]}


def main(group_id, output):
    assert len(group_id)>5 and group_id.startswith("d385-") and all(x.isalnum() or x=="-" for x in group_id)
    group=(ROOT/"runs"/group_id).resolve()
    assert group.is_dir() and group.is_relative_to(ROOT/"runs")
    assert output.resolve().is_relative_to(Path(__file__).resolve().parent)
    assert not output.exists()
    native=Native()
    before=native.sample()
    frozen=read(DOC/"FROZEN_ROSTER.json",MIB)
    assert sorted(frozen)==list(EXPECTED)
    for case,row in frozen.items():
        actual_graph(case,row)
    freeze,release=(digest(DOC/name) for name in ("SOURCE_FREEZE.json","RELEASE.json"))
    approval=read(DOC/"RELEASE.json",MIB)
    assert approval["group"]==group_id and approval["cases"]==list(EXPECTED)
    assert approval["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED"
    assert approval["files"]["SOURCE_FREEZE.json"]==freeze
    for name,hash_value in approval["files"].items():
        path=(DOC/name).resolve()
        assert path.is_relative_to(DOC) and path.is_file()
        assert hash_value==digest(path),path
    journal=list(events(group/"JOURNAL.jsonl"))
    assert len(journal)<=2*len(EXPECTED)
    results={}
    invalid=None
    for i in range(0,len(journal),2):
        case=list(EXPECTED)[i//2]
        _,book=journal[i]
        assert book=={"event":"book","case":case,"freeze":freeze,"release":release},book
        if i+1==len(journal):
            invalid={"case":case,"event":"no-terminal-controller-receipt"}
            break
        _,terminal=journal[i+1]
        assert terminal["case"]==case,terminal
        if terminal["event"]!="sealed":
            assert terminal["event"]=="unsealed" and i+2==len(journal),terminal
            invalid=terminal
            break
        results[case]=audit_case(group/case,case,frozen[case],terminal)
    unvisited=[case for case in EXPECTED if case not in results and (invalid is None or case!=invalid["case"])]
    receipt={"status":"PASS_RETAINED_AUDIT" if invalid is None else "UNSEALED_SCOPE_RETAINED",
             "method":"Literal audit of retained evidence and accounting only; no scientific menu, count, producer import, or exhaustion replay.",
             "freeze":freeze,"release":release,"journal_sha256":digest(group/"JOURNAL.jsonl"),
             "roster_sha256":digest(DOC/"FROZEN_ROSTER.json"),"audit_source_sha256":digest(Path(__file__)),
             "cases":results,"unsealed":invalid,"unvisited":unvisited,"native_before":before,"native_after":native.sample()}
    output.write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    detail={case:{"scope":{d:{ln:row["status"] for ln,row in lanes.items()} for d,lanes in r["lane_status"].items()},
                  "baseline":[(x["direction"],x["kind"]) for x in r["baseline_positives"]],
                  "hole_positive":{k:x["holes"] for k,x in r["attempts"].items() if x["holes"]},
                  "charges":r["charges"],"bytes":r["raw_bytes"]} for case,r in results.items()}
    print(json.dumps({"receipt":str(output),"sha256":digest(output),"detail":detail,
                      "receipt_native_before":before,"native_after_write":native.sample()},sort_keys=True))


if __name__ == "__main__":
    if not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:
        raise SystemExit("isolated audit requires -I -S -B")
    assert len(sys.argv)==3
    main(sys.argv[1],Path(sys.argv[2]))
