"""Exact retained-map arithmetic for the A7-CPS ingestion adapter."""

from collections import Counter
import hashlib
import json

from lcl.verify import verify_certificate, verify_graph


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def identity(value):
    return hashlib.sha256(compact(value).encode("ascii")).hexdigest()


def named(graph):
    return {"vertices": sorted(graph["vertices"]), "edges": sorted(sorted(edge) for edge in graph["edges"])}


def induced(graph, names):
    require(set(names) <= set(graph["vertices"]), "Induced graph has an unknown name")
    return {"vertices": sorted(names), "edges": [edge for edge in graph["edges"] if set(edge) <= names]}


def graph_check(graph):
    verdict = verify_graph(graph)
    require(verdict["valid"], f"Invalid actual named graph: {verdict['errors']}")
    return verdict["graph_digest"]


def label_check(graph, labels):
    require(type(labels) is dict and labels.keys() == set(graph["vertices"]), "Wrong named label inventory")
    require(all(type(x) is int for x in labels.values()) and
            set(labels.values()) == set(range(len(graph["vertices"]))), "Labels must biject onto [0,m]")
    differences = [abs(labels[u] - labels[v]) for u, v in graph["edges"]]
    counts = Counter(differences)
    missing = [d for d in range(1, len(graph["vertices"])) if d not in counts]
    repeated = {str(d): n for d, n in sorted(counts.items()) if n > 1}
    return differences, missing, repeated


def graceful(graph, labels):
    verdict = verify_certificate(graph, labels)
    require(verdict["valid"], f"Invalid exact graceful map: {verdict['errors']}")


def deletion(target, deleted):
    require(type(deleted) is list and len(deleted) in (1, 2) and
            len(set(deleted)) == len(deleted) and set(deleted) < set(target["vertices"]),
            "Invalid physical deleted-name set")
    remain = set(target["vertices"]) - set(deleted)
    source = induced(target, remain)
    graph_check(source)
    return source


def reconstruct(target, deleted, holes, old, inserted, *, final=None):
    source = deletion(target, deleted)
    graceful(source, old)
    k = len(deleted)
    require(type(holes) is list and len(holes) == k and
            all(type(h) is int and 0 <= h < len(target["vertices"]) for h in holes) and
            sorted(set(holes)) == holes, "Invalid numerical hole inventory")
    require(type(inserted) is dict and inserted.keys() == set(deleted)
            and all(type(v) is int for v in inserted.values())
            and sorted(inserted.values()) == holes, "Hole order does not bind actual names")
    cuts = [h - i for i, h in enumerate(holes)]
    n = len(old)
    require(all(0 <= c <= n for c in cuts), "Cut outside old rank alphabet")
    embed = [r + sum(c <= r for c in cuts) for r in range(n)]
    expanded = {v: embed[r] for v, r in old.items()}
    expanded.update(inserted)
    if final is not None:
        label_check(target, final)
        require(final == expanded, "Recorded map disagrees with the literal rank lift")

    # Keep actual edge owners, sorted in compressed weight order.
    old_edges = sorted(([abs(old[u] - old[v]), u, v, abs(expanded[u] - expanded[v])]
                        for u, v in source["edges"]), key=lambda edge: edge[0])
    crossing = [edge[3] - edge[0] for edge in old_edges]
    for d, u, v, changed in old_edges:
        lo, hi = sorted((old[u], old[v]))
        require(changed == d + sum(lo < c <= hi for c in cuts), "Rank interval crossing mismatch")
    counts = Counter(row[3] for row in old_edges)
    missing = [d for d in range(1, len(target["vertices"])) if d not in counts]
    host_ranks = {}
    restored = []
    for u, v in target["edges"]:
        if u in old and v in old:
            continue
        restored.append([u, v, abs(expanded[u] - expanded[v])])
        if u in old:
            host_ranks[u] = old[u]
        if v in old:
            host_ranks[v] = old[v]
    require(len(restored) == k, "Wrong number of actual restored edges")
    distinct = len(counts) == len(old_edges)
    if k == 1:
        formed = crossing == sorted(crossing)
        require(formed == distinct, "Unit crossing criterion disagrees with retained spectrum")
        if distinct:
            require(missing == [crossing.count(0) + 1], "Wrong unit missing-weight threshold")
    payment = [w for _, _, w in restored]
    status = ("retained_collision" if not distinct else
              "compatible" if sorted(payment) == missing else "restored_mismatch")
    if status == "compatible":
        graceful(target, expanded)
    kind = ("unit" if k == 1 else "terminal-arm" if len(host_ranks) == 1 and
            any(u not in old and v not in old for u,v,_ in restored) else
            "sibling-leaves" if len(host_ranks) == 1 else "separate-host-leaves")
    return {
        "attachment_kind":kind,
        "inversions_20":[i for i,(a,b) in enumerate(zip(crossing,crossing[1:]),1) if (a,b)==(2,0)],
        "source": source, "source_order": n, "target_order": len(expanded), "labels": expanded,
        "deleted": deleted, "holes": holes, "cuts": cuts, "embedding": embed, "inserted": inserted,
        "host_ranks": host_ranks, "extremal": all(r in (0, n - 1) for r in host_ranks.values()),
        "old_edges": old_edges, "crossing": crossing, "missing": missing, "restored": restored,
        "retained_repeated": {str(w): c for w, c in sorted(counts.items()) if c > 1},
        "status": status,
    }


def step(target, item):
    removed = item["deleted"]
    recorded = item["labels"]
    require(type(recorded) is dict and set(removed) <= recorded.keys(), "Missing restored label")
    out = reconstruct(target, removed, item["holes"], item["source_labels"],
                      {v: recorded[v] for v in removed}, final=recorded)
    require(out["status"] == "compatible", "Positive step disagrees with exact reconstructed weights")
    return out
