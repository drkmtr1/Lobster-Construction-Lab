"""Actual deletion classes, anchored smaller sources and exact insertion menus."""
from hashlib import sha256
from collections import defaultdict

from frontier385 import pack
from cleancut389 import adjacency, anchored_order, graph_of
from lcl.verify import verify_certificate, verify_graph

CASES = tuple("ABCDEF")
LANES = ("C",)


def identity(value):
    return sha256(pack(value)).hexdigest()


def rooted_code(adj, root, parent=None):
    return "(" + "".join(sorted(rooted_code(adj, v, root) for v in adj[root] if v != parent)) + ")"


def log_graph(target, z):
    return graph_of([v for v in target["vertices"] if v != z],
                    [edge for edge in target["edges"] if z not in edge])


def rooted_transport(rep, log, host, m):
    if set(m) != set(rep["vertices"]) or set(m.values()) != set(log["graph"]["vertices"]):
        return False
    if host not in m or m[host] != log["host"]:
        return False
    return sorted(sorted([m[u], m[v]]) for u, v in rep["edges"]) == log["graph"]["edges"]


def validate_roster(rec):
    t = rec["target"]
    if not 2 <= len(t["vertices"]) <= 12 or not verify_graph(t)["valid"] or identity(t) != rec["digest"]:
        raise ValueError("invalid frozen target")
    adj = adjacency(t["vertices"], t["edges"])
    leaves = sorted(v for v in adj if len(adj[v]) == 1)
    if [row["removed"] for row in rec["logs"]] != leaves:
        raise ValueError("actual leaf log coverage")
    logs = {}
    by_code = defaultdict(list)
    for row in rec["logs"]:
        z = row["removed"]
        q = log_graph(t, z)
        if q != row["graph"] or identity(q) != row["digest"] or adj[z] != [row["host"]]:
            raise ValueError("invalid actual deletion")
        qa = adjacency(q["vertices"], q["edges"])
        codes = {v: rooted_code(qa, v) for v in qa}
        by_code[min(codes.values())].append(row)
        logs[z] = (row, codes)
    if len(rec["classes"]) != len(by_code) or set(by_code) != {r["signature"] for r in rec["classes"]}:
        raise ValueError("unrooted class partition")
    if [r["representative"] for r in rec["classes"]] != sorted(r["representative"] for r in rec["classes"]):
        raise ValueError("class ordering")
    for cls in rec["classes"]:
        actual = by_code[cls["signature"]]
        rep, codes = logs[cls["representative"]]
        if rep is not actual[0]:
            raise ValueError("representative identity")
        expected = {(host, row["removed"]) for row in actual for host in codes
                    if codes[host] == logs[row["removed"]][1][row["host"]]}
        actual_pairs = [(r["host"], r["removed"]) for r in cls["mappings"]]
        if len(actual_pairs) != len(set(actual_pairs)) or expected != set(actual_pairs):
            raise ValueError("rooted eligibility coverage")
        hosts = sorted({r for r, _ in expected})
        if hosts != cls["hosts"] or cls["vertex_cover"] != all(u in hosts or v in hosts for u, v in rep["graph"]["edges"]):
            raise ValueError("incorrect frozen host set or cover")
        for row in cls["mappings"]:
            if not rooted_transport(rep["graph"], logs[row["removed"]][0], row["host"], row["map"]):
                raise ValueError("incorrect named rooted isomorphism")
    return {z: row for z, (row, _) in logs.items()}


def rotate(labels, t, N):
    return {v: (x-t) % N for v, x in labels.items()}


def orbit_key(labels, names):
    """Literal rotation only, with physical-name order fixed."""
    return tuple((labels[v]-labels[names[0]]) % len(names) for v in names)


def stretch(labels, c):
    return {v: x + (x >= c) for v, x in labels.items()}


def compress(labels, hole):
    rank = labels[hole]
    return {v: x - (x > rank) for v, x in labels.items() if v != hole}


def weights(edges, labels):
    return [abs(labels[u]-labels[v]) for u, v in edges]


def spectrum(edges, labels):
    return sorted(weights(edges, labels)) == list(range(1, len(labels)))


def origins(edges, labels):
    """D353 interval-XOR. Return all origins, and exact class owner buckets."""
    N = len(labels)
    group = [[] for _ in range(N//2+1)]
    for u, v in edges:
        x, y = sorted((labels[u], labels[v]))
        d = y-x
        if not 1 <= d < N:
            raise ValueError("invalid circle edge endpoints")
        q = min(d, N-d)
        group[q].append((u, v, x+1, y+1, int(d != q), d))
    for i, rows in enumerate(group[1:], 1):
        expected = 1 if i*2 == N else 2
        if len(rows) != expected:
            return [], group, {"class": i, "observed": len(rows), "required": expected}
    forbid = [0]*(N+1)
    for rows in group[1:]:
        if len(rows) == 1:
            continue
        (_, _, a, b, beta, _), (_, _, c, d, gamma, _) = rows
        need = 1 ^ beta ^ gamma
        points = sorted({0,N,a,b,c,d})
        for l, r in zip(points,points[1:]):
            if ((a <= l < b) ^ (c <= l < d)) != need:
                forbid[l] += 1
                forbid[r] -= 1
    ok = []
    total = 0
    for t in range(N):
        total += forbid[t]
        if not total:
            ok.append(t)
    return ok, group, None


def crossing_profile(q, h, c, w):
    n = len(h)
    eps = [0]*(n+1)
    eps[n] = 1
    for u, v in q["edges"]:
        d = abs(h[u]-h[v])
        eps[d] = int((h[u] < c) != (h[v] < c))
    A = [eps[j]-eps[n-j] for j in range(n+1)]
    jump = [j for j in range(1,n+1) for _ in range(max(0,A[j]-A[j-1]))]
    expected = sorted([w,n+1-w])
    balanced = all(A[j] == -1+(j >= expected[0])+(j >= expected[1]) for j in range(n+1))
    return eps, A, jump, balanced


def compare(q, h, host, hole, meter):
    """Complete finite menus for one actual representative host."""
    n = len(h)
    edges = q["edges"]
    te = edges+[[host,hole]]
    meter.event("old_origins", 4096+4096*n)
    old_origins, _, bad = origins(edges,h)
    if bad or 0 not in old_origins:
        raise ValueError("the supplied source is not graceful")
    E0 = h[host] in (0,n-1)
    E1 = []
    linear = []
    certificates = {}

    def add(kind, labels, source_origin=None, cut=None, origin=None, source_gap=None, groups=None):
        if kind in certificates:
            return
        meter.event("retain_representative_receipt", 8192)
        certificates[kind] = {"target":labels,"compression":compress(labels,hole),
                              "source_origin":source_origin,"cut":cut,"origin":origin,
                              "source_gap":source_gap,"classes":groups}

    for s in old_origins:
        if meter.frontier.pending is not None:
            meter.frontier.pending.update(stage="linear", source_origin=s, cut=None, origin=None)
        meter.event("source_rotation", 1024+256*n, s)
        rh = rotate(h,s,n)
        e = rh[host] in (0,n-1)
        if e:
            E1.append(s)
        for c in range(n+1):
            if meter.frontier.pending is not None:
                meter.frontier.pending.update(cut=c)
            meter.event("linear_gap", 2048+256*n, [s,c])
            target = {**stretch(rh,c),hole:c}
            if not spectrum(te,target):
                continue
            linear.append([s,c])
            add("R",target,s,source_gap=c)
            if s == 0:
                add("L",target,s,source_gap=c)
            if e and ((rh[host] == 0 and c == n) or (rh[host] == n-1 and c == 0)):
                add("E1",target,s,source_gap=c)
                if s == 0:
                    add("E0",target,s,source_gap=c)

    circular=[]
    for c in range(n+1):
        if meter.frontier.pending is not None:
            meter.frontier.pending.update(stage="circular", cut=c, source_origin=None, origin=None)
        meter.event("circular_gap_class_and_origins", 8192+4096*n, c)
        raw = {**stretch(h,c),hole:c}
        w = abs(raw[host]-c)
        eps, A, jump, balanced = crossing_profile(q,h,c,w)
        ts, groups, bad = origins(te,raw)
        if balanced != (bad is None):
            raise ValueError("jump and literal class balance disagree")
        good_compression = []
        for t in ts:
            if meter.frontier.pending is not None:
                meter.frontier.pending.update(origin=t)
            meter.event("circular_lift_compression", 4096+512*n, [c,t])
            target=rotate(raw,t,n+1)
            cc=compress(target,hole)
            good=spectrum(edges,cc)
            if good:
                good_compression.append(t)
            add("C_compressed" if good else "C_uncompressed",target,cut=c,origin=t,
                groups=groups[1:])
        circular.append({"c":c,"w":w,"eps":eps,"A":A,"jumps":jump,
                         "class_failure":bad,"origins":ts,"graceful_compressions":good_compression})
    outcomes={"E0":E0,"L":any(s==0 for s,c in linear),"E1":bool(E1),"R":bool(linear),
              "C":any(r["origins"] for r in circular)}
    if (outcomes["R"] != ("C_compressed" in certificates)
        or E0 != ("E0" in certificates) or ("E1" in certificates) != bool(E1)):
        raise ValueError("scope correspondence disagrees")
    return {"tests":outcomes,"old_origins":old_origins,"E1_origins":E1,"linear_hits":linear,
            "circular":circular,"witnesses":certificates}


def record_host(rec, q, cls, logs, labels, host, meter, emit, anchor_index, source_index):
    mapping_rows=[r for r in cls["mappings"] if r["host"]==host]
    if not mapping_rows:
        raise ValueError("no actual physical leaf for rooted representative")
    hole=cls["representative"]
    assert hole not in q["vertices"]
    row=compare(q,labels,host,hole,meter)
    # Each retained witness is verified on every corresponding caller-frozen actual log.
    physical=[]
    for mapping in mapping_rows:
        if meter.frontier.pending is not None:
            meter.frontier.pending.update(stage="transport", cut=None, origin=None, source_origin=None,
                                          removed=mapping["removed"], witness_kind=None)
        meter.event("named_root_transport", 2048, mapping["removed"])
        old=mapping["map"]
        z=mapping["removed"]
        named_h={old[v]:x for v,x in labels.items()}
        witnesses={}
        lm=logs[z]
        if not verify_certificate(lm["graph"],named_h)["valid"]:
            raise ValueError("mapped exact source rejected")
        for kind, w in row["witnesses"].items():
            if meter.frontier.pending is not None:
                meter.frontier.pending.update(witness_kind=kind)
            meter.event("named_target_validation", 32000, kind)
            f={(z if v==hole else old[v]):x for v,x in w["target"].items()}
            cc={old[v]:x for v,x in w["compression"].items()}
            if not verify_certificate(rec["target"],f)["valid"]:
                raise ValueError("mapped exact lift rejected on the original")
            cg=verify_certificate(lm["graph"],cc)["valid"]
            if cg != (kind != "C_uncompressed"):
                raise ValueError("mapped compression scope")
            witnesses[kind]={"labels":f,"compression":cc}
        physical.append({"removed":z,"parent":lm["host"],"source":named_h,"witnesses":witnesses})
    emit({"event":"host_menu","class":cls["representative"],"anchor_index":anchor_index,
          "source_index":source_index,"host":host,"hole":hole,"physical":physical,**row})
    return row["tests"]


def run(rec,meter,emit):
    meter.event("literal_roster_and_map_validation", 1_000_000)
    logs=validate_roster(rec)
    samples=0
    for class_index, cls in enumerate(rec["classes"]):
        rep=cls["representative"]
        meter.frontier.pending={"class":rep,"class_index":class_index}
        meter.state("class", rep)
        q=logs[rep]["graph"]
        names=q["vertices"]
        n=len(names)
        idx={v:i for i,v in enumerate(names)}
        es=[tuple(idx[v] for v in e) for e in q["edges"]]
        adj=adjacency(range(n),es)
        anchors=es if es else [None]
        emit({"event":"class_start","class":rep,"class_index":class_index,"host_set":cls["hosts"],
              "anchor_count":len(anchors),"vertex_cover":cls["vertex_cover"]})
        for anchor_index, anchor in enumerate(anchors):
            actual=[names[i] for i in anchor] if anchor else []
            frontier={"class":rep,"class_index":class_index,"anchor":actual,"anchor_index":anchor_index}
            meter.frontier.pending=frontier
            meter.frontier.in_progress=[]
            meter.state("anchor", actual)
            meter.ops(4096+128*n*n)
            emit({"event":"anchor_start",**frontier})
            ranks=[-1]*n
            seen=set()
            menus=0
            repeats=0

            def leaf():
                nonlocal menus, repeats, samples
                meter.event("complete_source_labeled",8192+128*n)
                h=dict(zip(names,ranks,strict=True))
                key=orbit_key(h,names)
                if key in seen:
                    repeats+=1
                    return False
                seen.add(key)
                if not verify_certificate(q,h)["valid"]:
                    raise ValueError("actual graceful source rejected")
                source_index=len(seen)-1
                emit({"event":"source_start",**frontier,"source_index":source_index,"labels":h,
                      "cycle":key})
                union=dict.fromkeys(("E0","L","E1","R","C"),False)
                for host in cls["hosts"]:
                    meter.frontier.pending={**frontier,"source_index":source_index,"host":host}
                    meter.state("host_menu",host)
                    found=record_host(rec,q,cls,logs,h,host,meter,emit,anchor_index,source_index)
                    union={k:union[k] or found[k] for k in union}
                    menus+=1
                emit({"event":"source_complete",**frontier,"source_index":source_index,"union":union})
                samples+=1
                meter.frontier.pending=frontier
                return len(seen)==2

            def dfs(depth,free,used,order):
                if depth==len(order):
                    return leaf()
                v,u=order[depth]
                choices=free
                while choices:
                    meter.state("rank_trial",depth)
                    meter.ops(384)
                    bit=choices & -choices
                    choices ^= bit
                    x=bit.bit_length()-1
                    flag=1 << abs(x-ranks[u])
                    if used & flag:
                        continue
                    ranks[v]=x
                    meter.frontier.in_progress.append([names[v],x])
                    if dfs(depth+1,free^bit,used|flag,order):
                        return True
                    meter.frontier.in_progress.pop()
                    ranks[v]=-1
                return False

            if anchor:
                u,v=anchor
                b=n-1
                ranks[u],ranks[v]=0,b
                order=anchored_order(adj,u,v)
                assert n<=11 and len(order)<=9
                full=dfs(0,((1 << b)-1)^1,1 << b,order)
            else:
                ranks[0]=0
                full=leaf()
            emit({"event":"anchor_finish",**frontier,"status":"TWO_ORDERS" if full else "EXHAUSTED",
                  "retained":len(seen),"repeats":repeats,"complete_host_menus":menus})
        emit({"event":"class_finish","class":rep,"class_index":class_index})
    return {"complete_source_menus":samples}
