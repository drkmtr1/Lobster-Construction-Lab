"""Exact D403 signed receipts on the supplied named source and physical unit log."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate, verify_graph

CHUNK = 128
RECORD = struct.Struct("<BBBB")
LIMITS = dict(contexts=123, sources=70, order=128, context_triples=250_000,
              triples=4_000_000, columns=2_000_000, witnesses=500,
              context_cpu=120, context_wall=300, cpu=900, wall=1800)
PASS, U0, V0, Z0, SPLIT, CANCEL = 1, 2, 4, 8, 16, 32


def require(condition, message):
    if not condition:
        raise ValueError(message)


def wire(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode("utf-8")


def digest(value):
    return hashlib.sha256(wire(value)).hexdigest()


def named(graph):
    return dict(vertices=sorted(graph["vertices"]),
                edges=sorted(sorted(e) for e in graph["edges"]))


def graph_id(graph):
    result = verify_graph(graph)
    require(result["valid"], "Invalid named graph")
    return result["graph_digest"]


def graceful(graph, labels, identity):
    result = verify_certificate(graph, labels, identity)
    require(result["valid"], "Source or original fails the unchanged checker")
    return result["edge_differences"]


def groups(graph):
    adj = {v: [] for v in graph["vertices"]}
    for u, v in graph["edges"]:
        adj[u].append(v)
        adj[v].append(u)
    result = defaultdict(list)
    for t, nbrs in adj.items():
        if len(nbrs) == 1 and len(adj[nbrs[0]]) > 1:
            result[nbrs[0]].append(t)
    return {host: sorted(pool) for host, pool in sorted(result.items())}


def menu_size(pools, r):
    return sum(len(p) * (len(p) - 1) * max(0, len(pools.get(r, ())) - 2 * (s == r))
               for s, p in pools.items())


def menu(pools, r):
    for leaves in pools.values():
        for z in leaves:
            for u in leaves:
                if u != z:
                    for v in pools.get(r, ()):
                        if v not in (z, u):
                            yield z, u, v


def check_context(c):
    q, t, y, r = c["source"], c["target"], c["added"], c["host"]
    require(named(q) == q and named(t) == t, "Frozen graphs are not canonical named graphs")
    require(len(t["vertices"]) <= LIMITS["order"] and y not in q["vertices"] and
            r in q["vertices"], "Invalid unit attachment or order")
    expect = named(dict(vertices=q["vertices"] + [y], edges=q["edges"] + [[r, y]]))
    require(t == expect and graph_id(t) == c["target_id"], "Target differs from exact unit attachment")
    ancestry = c["provenance"]
    arm = c["arm"]
    expected = {"A": "D401-source-only", "B": "D399-source-only",
                "C": "CPS-source-first", "control": "fixed-control"}
    require(arm in expected and ancestry.get("origin") == expected[arm], "Ineligible source lineage")
    if arm == "A":
        require(type(ancestry.get("map_line")) is int and bool(ancestry.get("lineage_lines")) and
                all(type(i) is int and 0 < i < ancestry["map_line"] for i in ancestry["lineage_lines"]),
                "Unbound D401 source ancestry")
    if arm == "B":
        require(ancestry.get("sequence") == 129940 and len(ancestry.get("receipt_id", "")) == 64,
                "Unbound D399 source receipt")
    if arm == "C":
        require(ancestry.get("depth") == 1 and ancestry.get("method") in
                ("caterpillar-plus-sibling-reflection", "independent-propagated-source") and
                len(ancestry.get("line_sha256", "")) == 64, "Unbound CPS base ancestry")
    graceful(q, c["labels"], c["source_id"])
    require(c["triples"] == menu_size(groups(q), r), "Frozen triple count mismatch")


def columns(q, labels, pools):
    by_weight = [None] * len(q["edges"])
    parents = {t: s for s, pool in pools.items() for t in pool}
    for a, b in q["edges"]:
        lo, hi = sorted((labels[a], labels[b]))
        by_weight[hi - lo - 1] = (lo, hi)
    result = {}
    for t, s in sorted(parents.items()):
        rank = labels[t]
        p = abs(rank - labels[s])
        pos = neg = 0
        for i, (lo, hi) in enumerate(by_weight):
            crosses = lo < rank < hi
            later = p <= i
            if crosses and not later:
                pos |= 1 << i
            if later and not crosses:
                neg |= 1 << i
        result[t] = (pos, neg, p)
    return result


def classify(col, z, u, v):
    pz, nz, d = col[z]
    keep = ~(1 << (d - 1))
    pu, nu = (mask & keep for mask in col[u][:2])
    pv, nv = (mask & keep for mask in col[v][:2])
    if pu & pv or nu & nv:
        return 0
    positive, negative = pu | pv, nu | nv
    if (positive & ~negative, negative & ~positive) != (pz & keep, nz & keep):
        return 0
    split = bool((pu & ~nv or nu & ~pv) and (pv & ~nu or nv & ~pu))
    return (PASS | (U0 if not (pu | nu) else 0) | (V0 if not (pv | nv) else 0) |
            (Z0 if not ((pz | nz) & keep) else 0) | (SPLIT if split else 0) |
            (CANCEL if positive & negative else 0))


def lift(c, z, u, v):
    """The literal old z name temporarily serves as donor and returns beside u."""
    result = {}
    for name in sorted(c["labels"], key=c["labels"].__getitem__):
        if name == z:
            continue
        result[name] = len(result)
        if name == u:
            result[z] = len(result)
        elif name == v:
            result[c["added"]] = len(result)
    return result

