"""Actual names, deterministic frame recipes and exact bounded physical pool counts."""
from collections import Counter
import hashlib
import json

from entry368 import sweep
from lcl.verify import verify_certificate, verify_graph
from support366 import LimitReached


SHAPES = {
    "A": (4, ("p1", "p2"), (1,0,0,1,1,1), "p1"),
    "B": (5, ("p1", "p2", "p3"), (1,0,0,0,1,2,2,1), "p2"),
    "C": (3, ("p1", "p1", "p1"), (1,0,1,1,2,1), "b2"),
    "D": (6, ("p1", "p4"), (1,0,0,0,0,1,2,1), "p3"),
}
TOPOLOGY = {
    "A-L2": "e488f82c89cdca79d75d2fe094e4bf22d0a6b7aaa036cbdb6dc5980e0c80a5b0",
    "A-L5": "23405fb34d7f10cfa04eeb08a50e7ca7c950eaf236373af3ade8b8633274496f",
    "B-L2": "2e903ea415cba42eaee6a0ebf5405a7bfc3089a41634f449243f34a1e03d3b49",
    "B-L5": "6be7b113b6a00c9b74aeafba9954e622d33505cf1fc9df9ab86cccb3c568340d",
    "C-L2": "82d502cd61a7b0fca7883790510bf52b55c554bb97c9ed634809274514afed06",
    "C-L5": "7dc3725cef79571e9e5e6587d7fc9c1b1fc530f32d020d8cae5f2e3dfae2e575",
    "D-L2": "a860bb872a61a3e44d205649e88b163dc53268e4e26953dd5e7ecbd2fc01e328",
    "D-L5": "31eb267880f1cc871ebb3a7fdc3f80ee774be5e8476c944f18efdd38db95db77",
}


def pack(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8") + b"\n"


def original(spine, core_edges, quotas):
    leaves = {u: [f"l:{u}:{j}" for j in range(q)] for u, q in quotas.items()}
    edges = sorted(sorted(edge) for edge in [*core_edges, *((u, x) for u, pool in leaves.items() for x in pool)])
    vertices = sorted([*quotas, *(x for pool in leaves.values() for x in pool)])
    graph = {"vertices": vertices, "edges": edges, "spine": spine}
    report = verify_graph(graph)
    actual_core = set(u for u, degree in Counter(x for edge in edges for x in edge).items() if degree >= 2)
    if not report["valid"] or actual_core != set(quotas):
        raise ValueError("wrong actual named original")
    return {"graph": graph, "m": len(edges), "quotas": quotas, "leaves": leaves,
            "core_edges": sorted(sorted(edge) for edge in core_edges), "digest": report["graph_digest"],
            "topology_sha256": hashlib.sha256(pack({"edges": edges, "vertices": vertices})).hexdigest()}


def registry():
    cases = {}
    for family, (n, attach, amounts, receiver) in SHAPES.items():
        spine = [f"p{i}" for i in range(n)]
        branches = [f"b{i+1}" for i in range(len(attach))]
        edges = [*zip(spine, spine[1:]), *zip(branches, attach)]
        old_q = dict(zip([*spine, *branches], amounts, strict=True))
        base = original(spine, edges, old_q)
        for width in (2,5):
            case = f"{family}-L{width}"
            target = original(spine, edges, {**old_q, receiver:old_q[receiver]+width})
            if (target["topology_sha256"] != TOPOLOGY[case] or target["m"] >= 20 or
                    not set(map(tuple,base["graph"]["edges"])) <= set(map(tuple,target["graph"]["edges"]))):
                raise ValueError("independent original identity mismatch")
            cases[case] = {"base": base, "target": target, "receiver": receiver, "L": width}
    return cases


def placement_key(h):
    return tuple(sorted(h.items()))


def geometry(original):
    spine = original["graph"]["spine"]
    for end, path in enumerate((spine, spine[::-1])):
        for retained in (False, True):
            v0 = original["leaves"][path[0]][0] if retained else None
            base_edges = original["core_edges"] + ([[v0,path[0]]] if retained else [])
            adj = {u:set() for u in original["quotas"]}
            if retained:
                adj[v0] = set()
            for u, v in base_edges:
                adj[u].add(v)
                adj[v].add(u)
            ranks = sweep([v0,*path] if retained else path, adj)
            e = len(base_edges)
            free = original["m"]-e
            a,b = divmod(free,e)
            for name in ("first","last","middle","balanced"):
                index = {"first":0,"last":e-1,"middle":(e-1)//2}
                gaps = [a+int(j<b) if name=="balanced" else free*int(index[name]==j) for j in range(e)]
                h = {u:i+sum(gaps[:i]) for u,i in ranks.items()}
                yield h, v0, [end,retained,name,gaps]


def inventory(original, h, v0=None):
    core = set(original["quotas"])
    fixed = core | ({v0} if v0 is not None else set())
    m = original["m"]
    if set(h)!=fixed or any(type(x) is not int or not 0<=x<=m for x in h.values()) or len(set(h.values()))!=len(h):
        return {"reject":"labels"}
    edges = [edge for edge in original["graph"]["edges"] if set(edge)<=fixed]
    weights = [abs(h[u]-h[v]) for u,v in edges]
    if not all(weights) or len(set(weights))!=len(edges):
        return {"reject":"duplicate-or-zero-fixed-weight","edges":edges,"weights":weights}
    R = sorted(set(range(m+1))-set(h.values()))
    D = sorted(set(range(1,m+1))-set(weights))
    leaves = {u:[x for x in pool if x!=v0] for u,pool in original["leaves"].items()}
    if len(R)!=len(D) or len(R)!=sum(map(len,leaves.values())):
        raise ValueError("physical inventory discrepancy")
    return {"R":R,"D":D,"edges":edges,"weights":weights,"leaves":leaves}


def stretch(h,p,width):
    return {u:x+width*int(x>=p) for u,x in h.items()}


def guard378(original,h,v0,p,U,inv):
    m = original["m"]
    mirrored = h[U]<p
    values = {u:m-x if mirrored else x for u,x in h.items()}
    cut = m+1-p if mirrored else p
    cross = sorted(abs(values[u]-values[v]) for u,v in inv["edges"] if (values[u]<cut)!=(values[v]<cut))
    old_rows = [m-x if mirrored else x for x in inv["R"]]
    old_hosts = [u for u,pool in inv["leaves"].items() if pool]
    d = cross[0] if cross else None
    reasons = []
    if v0 is None or values[v0]!=0 or not any(v0 in pool and values[u]==m for u,pool in original["leaves"].items()):
        reasons.append("designated-max-receipt")
    if d is None or cross!=list(range(d,m+1)):
        reasons.append("crossed-suffix")
    if any(x<cut for x in old_rows) or any(values[u]<cut for u in old_hosts):
        reasons.append("old-resources-side")
    if d is None or values[U]!=cut+d-1:
        reasons.append("receiver")
    if d is None or any(abs(x-values[u])>=d for x in old_rows for u in set(old_hosts)|{U}):
        reasons.append("old-target-host-eligibility")
    return {"pass":not reasons,"reasons":reasons,"mirrored":mirrored,"threshold":d,"crossed":cross}


def count_frame(original,h,v0,inv,meter,frame_caps=(100_000,800_000)):
    if "reject" in inv:
        raise ValueError("count called for rejected frame")
    expected_leaves = {u:[x for x in pool if x!=v0] for u,pool in original["leaves"].items()}
    if inv["leaves"]!=expected_leaves or len(inv["R"])!=sum(map(len,expected_leaves.values())):
        raise ValueError("wrong physical quotas or names")
    hosts = sorted(u for u,pool in inv["leaves"].items() if pool)
    masks = {d:1<<i for i,d in enumerate(inv["D"])}
    data = [(x,[(i,masks[d]) for i,u in enumerate(hosts)
               if (d:=abs(x-h[u])) in masks]) for x in inv["R"]]
    rows = sorted(data,key=lambda row:(len(row[1]),row[0]))
    quotas = [len(inv["leaves"][u]) for u in hosts]
    chosen = []
    n = prefixes = options = 0
    witness = None

    def visit(i,used):
        nonlocal n, prefixes, options, witness
        if prefixes>=frame_caps[0]:
            raise FrameLimit("frame-prefixes")
        meter.charge("prefixes")
        prefixes += 1
        if i == len(rows):
            if witness is None:
                pools = {u:[] for u in hosts}
                for (x,_),j in zip(rows,chosen,strict=True):
                    pools[hosts[j]].append(x)
                labels = dict(h)
                for u,pool in pools.items():
                    labels.update(zip(inv["leaves"][u],sorted(pool),strict=True))
                if not verify_certificate(original["graph"],labels,original["digest"])["valid"]:
                    raise ValueError("original checker rejected positive")
                witness = {"labels":labels,"pools":{u:sorted(pool) for u,pool in pools.items()}}
            n += 1
            return
        for j,bit in rows[i][1]:
            if options>=frame_caps[1]:
                raise FrameLimit("frame-options")
            meter.charge("options")
            options += 1
            if not used&bit and quotas[j]:
                quotas[j] -= 1
                chosen.append(j)
                visit(i+1,used|bit)
                chosen.pop()
                quotas[j] += 1

    reason, job_stop = None, False
    try:
        visit(0,0)
    except FrameLimit as exc:
        reason = str(exc)
    except (LimitReached, KeyboardInterrupt) as exc:
        reason, job_stop = str(exc) or "interrupt", True
    return {"status":"EXACT" if reason is None else "INCOMPLETE","reason":reason,
            "N":n if reason is None else None, "parity":n%2 if reason is None else None,
            "lower_bound":n,"prefixes":prefixes,"options":options,"witness":witness,"job_stop":job_stop}


class FrameLimit(Exception):
    """Expected finite evidence boundary, never a zero result."""


def migrations(h,p,L,U,base_inv,witness):
    old_low = set(x for x in base_inv["R"] if x<p)
    new_exceptions, old_receipts = [], []
    for u,pool in sorted(witness["pools"].items()):
        side = "high" if h[u]>=p else "low"
        shifted = h[u]+L*int(side=="high")
        for x in pool:
            if p<=x<p+L:
                new_exceptions.extend([[x-p,u,side,abs(x-shifted)]] if u!=U else [])
            else:
                old_label = x if x<p else x-L
                if (old_label<p)!=(old_label in old_low) or old_label not in base_inv["R"]:
                    raise ValueError("stretched old inventory mismatch")
                old_receipts.append([x,old_label,u,side,abs(x-shifted),abs(old_label-h[u])])
    m = len(base_inv["edges"])+len(base_inv["D"])
    clean = [c for c in range(m+1,(L-2)//2+1)
             if all(min(abs(row[0]-c),abs(row[0]-(L-1-c)))>m for row in new_exceptions)]
    return {"exceptional_new":new_exceptions,"old_receipts":old_receipts,
            "clean_delete_pairs":[[c,L-1-c] for c in clean],
            "uniform_admissibility_bound_met":L>=m,
            "periodic_tail_bound_met":L>=8*(m+1)*(sum(len(pool) for u,pool in base_inv["leaves"].items() if u!=U)+2)}
