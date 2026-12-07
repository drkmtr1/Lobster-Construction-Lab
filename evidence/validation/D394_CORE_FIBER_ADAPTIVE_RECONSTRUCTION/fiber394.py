"""D394 actual marked-core fibers with literal quota-masked gap guards."""
from hashlib import sha256
from itertools import combinations

from cyclic392 import identity, pack, rooted_transport
from cleancut389 import adjacency, graph_of
from lcl.verify import verify_certificate, verify_graph

CASES = tuple("ABCDEF")
LANES = ("C",)


def frontier(meter, **fields):
    meter.frontier.pending.update(fields)


def emit_row(meter, emit, row):
    meter.event("serialize-retained-row", 32_768, row["event"])
    emit(row)


def cross(x, y, cuts):
    lo, hi = sorted((x, y))
    return sum(lo < c <= hi for c in cuts)


def stretch(x, cuts):
    return x + sum(x >= c for c in cuts)


def source_graph(target, gone):
    return graph_of([v for v in target["vertices"] if v not in gone],
                    [e for e in target["edges"] if not any(v in gone for v in e)])


def validate_log(rec, log):
    target = rec["target"]
    removed = log["removed"]
    gone = set(removed)
    if len(gone) != len(removed) or removed != sorted(removed) or not 1 <= len(removed) <= 2:
        raise ValueError("invalid literal delete set")
    if not gone <= set(target["vertices"]):
        raise ValueError("unknown deleted original name")
    actual = source_graph(target, gone)
    if actual != log["graph"] or identity(actual) != log["digest"] or not verify_graph(actual)["valid"]:
        raise ValueError("invalid retained original")
    restored = [e for e in target["edges"] if any(v in gone for v in e)]
    boundary = sorted([{"host": v, "removed": u} for e in restored for u, v in (e, e[::-1])
                       if u in gone and v not in gone], key=lambda row: (row["host"], row["removed"]))
    if restored != log["restored_edges"] or boundary != sorted(log["boundary"], key=lambda r: (r["host"], r["removed"])):
        raise ValueError("wrong actual restored incidences or boundary host")
    bnames = log["skeleton"]
    expected = sorted(set(rec["core"]) - gone)
    if len(actual["vertices"]) == 1:
        expected = actual["vertices"]
    if bnames != expected or not bnames:
        raise ValueError("wrong actual marked skeleton")
    marked = set(bnames)
    adj = adjacency(actual["vertices"], actual["edges"])
    bedges = [e for e in actual["edges"] if all(v in marked for v in e)]
    if (len(bedges) != len(marked) - 1 or any(x["host"] not in marked for x in boundary)
        or any(v not in marked and (len(adj[v]) != 1 or adj[v][0] not in marked) for v in adj)):
        raise ValueError("disconnected skeleton, unmarked boundary or nonpendant residual")
    pools = {u: sorted(v for v in adj[u] if v not in marked) for u in bnames}
    if {u: len(names) for u, names in pools.items()} != log["quotas"]:
        raise ValueError("wrong literal host quotas")
    if len(gone) == 1 and log["rooted_transports"]:
        rep = next(x["graph"] for x in rec["singles"] if x["removed"] == [log["class"]])
        actual_log = {"graph": actual, "host": boundary[0]["host"]}
        if any(m["removed"] != removed[0] or not rooted_transport(rep, actual_log, m["host"], m["map"])
               for m in log["rooted_transports"]):
            raise ValueError("wrong rooted name transport on actual log")
    internal = sum(all(v in gone for v in e) for e in restored)
    if log["kind"] != ("single" if len(gone) == 1 else ("terminal-arm" if internal else "two-leaves")):
        raise ValueError("wrong physical deletion kind")
    return pools, bedges


def validate_input(rec, meter):
    meter.event("validate-original-and-topology-menu", 524_288)
    target = rec["target"]
    if not verify_graph(target)["valid"] or identity(target) != rec["digest"]:
        raise ValueError("wrong original identity")
    if not 3 <= len(target["vertices"]) <= 12:
        raise ValueError("unregistered original order")
    adj = adjacency(target["vertices"], target["edges"])
    core = sorted(v for v, neighbors in adj.items() if len(neighbors) >= 2)
    leaves = sorted(v for v, neighbors in adj.items() if len(neighbors) == 1)
    expected_pairs = set(combinations(leaves, 2))
    expected_pairs.update(tuple(sorted((v, adj[v][0]))) for v in leaves if len(adj[adj[v][0]]) == 2)
    if (rec["core"] != core or [log["removed"] for log in rec["singles"]] != [[v] for v in leaves]
        or [tuple(log["removed"]) for log in rec["pairs"]] != sorted(expected_pairs)):
        raise ValueError("incomplete or changed physical deletion menu")
    start = rec["start"]
    graph = source_graph(target, {start["representative"]})
    if (start["graph"] != graph or identity(graph) != start["digest"]
        or not verify_certificate(graph, start["labels"])["valid"]
        or not set(core) <= set(start["labels"])):
        raise ValueError("wrong independent representative source")
    if adj[start["representative"]] != [start["boundary"][0]["host"]]:
        raise ValueError("wrong initial physical boundary")


def prepare(log, pools, bedges, ranks):
    b = len(log["graph"]["edges"])
    if (set(ranks) != set(log["skeleton"]) or len(set(ranks.values())) != len(ranks)
        or any(type(y) is not int or not 0 <= y <= b for y in ranks.values())):
        raise ValueError("invalid marked coordinates")
    weights = [abs(ranks[u] - ranks[v]) for u, v in bedges]
    if len(set(weights)) != len(weights):
        return None
    R = sorted(set(range(b + 1)) - set(ranks.values()))
    W = sorted(set(range(1, b + 1)) - set(weights))
    hosts = tuple(sorted(ranks))
    q = tuple(len(pools[u]) for u in hosts)
    if not len(R) == len(W) == sum(q):
        raise ValueError("unequal residual inventories")
    return {"b": b, "h": ranks, "R": R, "W": W, "hosts": hosts, "q": q, "pools": pools,
            "bedges": [(u, v, d) for (u, v), d in zip(bedges, weights, strict=True)]}


def compress_marks(labels, B, p, b):
    if type(p) is not int or not 0 <= p <= b or p in (labels[v] for v in B):
        raise ValueError("inadmissible omitted numerical projection")
    return {v: labels[v] - int(labels[v] > p) for v in B}


def allocate(geometry, cuts, word, meter):
    R, W, hosts, q, h = (geometry[k] for k in ("R", "W", "hosts", "q", "h"))
    frontier(meter, residual_label=None, used_mask=None, remaining=q, proposal=None)
    meter.event("construct-row-column-index", 4096, (len(R), len(hosts)))
    col = {d: i for i, d in enumerate(W)}
    rows = []
    for x in R:
        frontier(meter, residual_label=x)
        meter.event("construct-actual-row", 1024, x)
        row = []
        for i, u in enumerate(hosts):
            meter.event("colored-row-test", 96, (x, u))
            d = abs(x - h[u])
            if q[i] and d in col and (word is None or cross(x, h[u], cuts) == word[d - 1]):
                row.append((d, i, 1 << col[d]))
        rows.append(row)
    memo = {}
    chosen = []
    stats = dict(keys=0, hits=0, transitions=0)

    def visit(mask, remaining):
        i = mask.bit_count()
        frontier(meter, residual_label=R[i] if i < len(R) else None, used_mask=mask,
                 remaining=remaining, proposal=None)
        key = (mask, remaining)
        meter.event("memo-probe", 192, (mask, remaining))
        if key in memo:
            stats["hits"] += 1
            return memo[key]
        meter.state("dp-key", key)
        stats["keys"] += 1
        if i == len(R):
            memo[key] = () if not any(remaining) else None
        else:
            memo[key] = None
            for d, j, bit in rows[i]:
                receipt = (R[i], d, hosts[j])
                frontier(meter, residual_label=R[i], used_mask=mask, remaining=remaining, proposal=receipt)
                meter.event("dp-transition", 384, receipt)
                stats["transitions"] += 1
                if not mask & bit and remaining[j]:
                    chosen.append(receipt)
                    next_q = remaining[:j] + (remaining[j] - 1,) + remaining[j + 1:]
                    suffix = visit(mask | bit, next_q)
                    chosen.pop()
                    frontier(meter, residual_label=R[i], used_mask=mask, remaining=remaining, proposal=None)
                    if suffix is not None:
                        memo[key] = (receipt,) + suffix
                        break
        return memo[key]

    meter.frontier.in_progress = chosen
    frontier(meter, used_mask=None, remaining=q, residual_label=None)
    answer = visit(0, q)
    meter.frontier.in_progress = []
    frontier(meter, used_mask=None, remaining=None, residual_label=None, proposal=None)
    return answer, stats


def named_source(geometry, matched):
    labels = geometry["h"].copy()
    pools = {u: [] for u in geometry["hosts"]}
    for x, _, u in matched:
        pools[u].append(x)
    for u, names in geometry["pools"].items():
        labels.update(zip(names, sorted(pools[u]), strict=True))
    return labels


def assignment_weights(log, ranks, cuts, order):
    sent = {v: cuts[i] + i for i, v in enumerate(order)}
    h = {v: stretch(y, cuts) for v, y in ranks.items()} | sent
    weights = sorted(abs(h[u] - h[v]) for u, v in log["restored_edges"])
    k = len(cuts)
    m = len(log["graph"]["edges"]) + k
    if len(weights) != k or len(set(weights)) != k or not all(1 <= w <= m for w in weights):
        return None
    return weights, sent


def guarded_words(b, weights, meter):
    if len(weights) == 1:
        w = weights[0]
        meter.state("one-word-start", w)
        yield (0,) * (w - 1) + (1,) * (b - w + 1)
        return
    a = weights[0] - 1
    L = weights[1] - weights[0] - 1
    c = b - a - L
    if min(a, L, c) < 0:
        raise ValueError("invalid restored weight bounds")
    prefix = []

    def tile(left):
        frontier(meter, word_prefix=tuple(prefix), word=None)
        meter.state("word-prefix", (left, tuple(prefix)))
        if left == 0:
            meter.event("word-materialization", 128, (a, L, c))
            yield (0,) * a + tuple(prefix) + (2,) * c
            frontier(meter, word=None)
        else:
            meter.event("word-tile", 96, 1)
            prefix.append(1)
            yield from tile(left - 1)
            prefix.pop()
            frontier(meter, word_prefix=tuple(prefix), word=None)
            if left >= 2:
                meter.event("word-tile", 96, (2, 0))
                prefix.extend((2, 0))
                yield from tile(left - 2)
                del prefix[-2:]
                frontier(meter, word_prefix=tuple(prefix), word=None)

    yield from tile(L)


def exact_baseline(rec, log, source):
    start = rec["start"]
    if len(log["removed"]) != 1 or log["class"] != start["representative"]:
        return []
    rows = []
    for x in log["rooted_transports"]:
        if all(source[dst] == start["labels"][src] for src, dst in x["map"].items()):
            rows.append({"start_host": x["host"], "predicates": start["baseline"].get(x["host"])})
    return rows


def checked_lift(rec, log, geometry, matched, cuts, order, weights, word, sent, meter):
    meter.event("literal-original-and-source-reconstruction", 32768, (cuts, order))
    source = named_source(geometry, matched)
    target = {v: stretch(y, cuts) for v, y in source.items()} | sent
    if (not verify_certificate(log["graph"], source)["valid"]
        or not verify_certificate(rec["target"], target)["valid"]):
        raise ValueError("actual named Q or T certificate rejected")
    return {"removed": log["removed"], "kind": log["kind"], "cuts": cuts, "order": order,
            "restored_weights": weights, "word": word, "ranks": geometry["h"], "matching": matched,
            "source": source, "target": target, "baseline_exact": exact_baseline(rec, log, source)}


def guarded(rec, log, geometry, cuts, order, meter):
    frontier(meter, cuts=cuts, order=order, word_prefix=(), word=None, residual_label=None,
             used_mask=None, remaining=None, proposal=None)
    meter.state("physical-gap-order", (cuts, order))
    meter.event("actual-restored-weights", 4096, (cuts, order))
    shape = assignment_weights(log, geometry["h"], cuts, order)
    if shape is None:
        return {"status": "RESTORED_WEIGHT_INVALID", "words": 0}
    weights, sent = shape
    digest = sha256()
    tested = dict(words=0, skeleton_rejects=0, dp_negative=0, keys=0, hits=0, transitions=0)
    for word in guarded_words(geometry["b"], weights, meter):
        frontier(meter, word=word)
        meter.event("skeleton-word-crossing-check", 2048, word)
        tested["words"] += 1
        if any(cross(geometry["h"][u], geometry["h"][v], cuts) != word[d - 1]
               for u, v, d in geometry["bedges"]):
            tested["skeleton_rejects"] += 1
            digest.update(pack((word, "SKELETON_REJECT")))
            continue
        M, stats = allocate(geometry, cuts, word, meter)
        for k, n in stats.items():
            tested[k] += n
        meter.event("digest-accounted-word-result", 512, word)
        digest.update(pack((word, stats, M is not None)))
        if M is not None:
            witness = checked_lift(rec, log, geometry, M, cuts, order, weights, word, sent, meter)
            return {"status": "POSITIVE", **tested, "digest": digest.hexdigest(), "witness": witness}
        tested["dp_negative"] += 1
    return {"status": "NEGATIVE", **tested, "digest": digest.hexdigest()}


def unguarded(log, geometry, meter, emit):
    M, stats = allocate(geometry, (), None, meter)
    if M is not None:
        meter.event("literal-unguarded-source-check", 16384, log["removed"])
        labels = named_source(geometry, M)
        if not verify_certificate(log["graph"], labels)["valid"]:
            raise ValueError("unguarded source rejected")
    else:
        labels = None
    emit_row(meter, emit, {"event": "source_fiber", "removed": log["removed"],
                           "p": meter.frontier.pending["projection"], "h": geometry["h"],
                           "R": geometry["R"], "W": geometry["W"], "q": geometry["q"], "metrics": stats,
                           "status": "POSITIVE" if M is not None else "NEGATIVE",
                           "matching": M, "source": labels})
    return M is not None


def midpoint_path(graph, labels, core, donor, recipient):
    if donor == recipient:
        return []
    h = {v: labels[v] for v in core}
    arcs = {v: [] for v in core}
    for u, v in graph["edges"]:
        if (u in h) == (v in h):
            continue
        host, leaf = (u, v) if u in h else (v, u)
        x = labels[leaf]
        for alt in core:
            if alt != host and h[host] + h[alt] == 2 * x:
                arcs[host].append((alt, leaf, x, abs(x - h[host])))
    queue = [(donor, [])]
    visited = {donor}
    for u, path in queue:
        for v, leaf, x, d in arcs[u]:
            if v in visited:
                continue
            transfer = path + [(u, v, leaf, x, d)]
            if v == recipient:
                return transfer
            visited.add(v)
            queue.append((v, transfer))
    return None


def one_relation(rec, log):
    start = rec["start"]
    if log["removed"] == [start["representative"]]:
        return "SAME_DELETE"
    if log["class"] != start["representative"]:
        return "OTHER_UNROOTED_CLASS"
    old_host = start["boundary"][0]["host"]
    if any(x["host"] == old_host for x in log["rooted_transports"]):
        return "EQUIVALENT_ROOTED_CLASS"
    return "SAME_UNROOTED_OTHER_ROOT"


def one_name(rec, meter, emit):
    start = rec["start"]
    h = {u: start["labels"][u] for u in rec["core"]}
    positive = zero_source = guarded_fibers = 0
    records = []
    for log in rec["singles"]:
        frontier(meter, phase="P1", log=log["removed"], projection=None, cuts=None, order=None,
                 word_prefix=None, word=None, used_mask=None, remaining=None, residual_label=None)
        meter.state("single-log", log["removed"])
        meter.event("validate-and-build-single-log", 32768, log["removed"])
        pools, edges = validate_log(rec, log)
        geometry = prepare(log, pools, edges, h)
        if geometry is None:
            raise ValueError("initial graceful source has repeated core weights")
        host = log["boundary"][0]["host"]
        r = start["boundary"][0]["host"]
        parity = (h[r] - h[host]) % 2
        endpoint = h[host] in (0, geometry["b"])
        meter.event("midpoint-and-endpoint-diagnostic", 16384, (host, r))
        path = midpoint_path(start["graph"], start["labels"], rec["core"], host, r) if endpoint else None
        compatible = unguarded(log, geometry, meter, emit)
        if (parity and compatible) or (path is not None and not compatible):
            raise ValueError("exact quota parity or midpoint path contradiction")
        summary = {"removed": log["removed"], "host": host, "relation": one_relation(rec, log),
                   "parity_obstruction": bool(parity), "end_eligible": endpoint,
                   "midpoint_path": path, "source_positive": compatible, "cuts": 0, "positive": 0}
        if not compatible:
            zero_source += 1
            summary["skipped_dependent_cuts"] = geometry["b"] + 2
            emit_row(meter, emit, {"event": "single_finish", **summary})
            records.append(summary)
            continue
        guarded_fibers += 1
        for c in range(geometry["b"] + 2):
            frontier(meter, cuts=(c,), order=None, word_prefix=None, word=None)
            meter.event("one-cut-generation", 128, c)
            result = guarded(rec, log, geometry, (c,), tuple(log["removed"]), meter)
            emit_row(meter, emit, {"event": "one_cell", "removed": log["removed"], "cuts": (c,), "result": result})
            summary["cuts"] += 1
            if result["status"] == "POSITIVE":
                summary["positive"] += 1
                positive += 1
            if path is not None and ((h[host] == 0 and c == geometry["b"] + 1)
                                     or (h[host] == geometry["b"] and c == 0)) and result["status"] != "POSITIVE":
                raise ValueError("literal midpoint transfer failed to yield mandatory endpoint readiness")
        emit_row(meter, emit, {"event": "single_finish", **summary})
        records.append(summary)
    return {"status": "COMPLETE", "positive": positive, "negative_source": zero_source,
            "positive_source": guarded_fibers, "logs": records}


def p2_allowed(p1):
    return p1["status"] == "COMPLETE" and p1["positive"] == 0


def distinct_allowed(coincident):
    return coincident["status"] == "COMPLETE_NONFINDING"


def two_cells(rec, log, geometry, p, block, meter, emit):
    b = geometry["b"]
    results = {}
    for c1 in range(b + 2):
        c2s = (c1,) if block == "coincident" else range(c1 + 1, b + 2)
        for c2 in c2s:
            cuts = (c1, c2)
            frontier(meter, cuts=cuts, word_prefix=None, word=None, order=None)
            meter.event("two-cut-generation", 128, cuts)
            for order in (tuple(log["removed"]), tuple(reversed(log["removed"]))):
                result = guarded(rec, log, geometry, cuts, order, meter)
                status = result["status"]
                results[status] = results.get(status, 0) + 1
                emit_row(meter, emit, {"event": "two_cell", "block": block, "removed": log["removed"],
                                       "p": p, "cuts": cuts, "order": order, "result": result})
                if status == "POSITIVE":
                    return results, result["witness"]
    return results, None


def add_counts(dest, src):
    for k, n in src.items():
        dest[k] = dest.get(k, 0) + n


def coincident_block(rec, meter, emit):
    start = rec["start"]
    B0 = len(start["graph"]["edges"])
    positive_projections = []
    counts = dict(projections=0, core_collisions=0, negative_source=0, positive_source=0)
    cells = {}
    for position, log in enumerate(rec["pairs"]):
        frontier(meter, phase="P2", block="coincident", log=log["removed"], projection=None,
                 cuts=None, order=None, word=None, word_prefix=None, used_mask=None, remaining=None)
        meter.state("actual-terminal-or-two-leaf-log", log["removed"])
        meter.event("validate-and-build-two-log", 32768, log["removed"])
        pools, edges = validate_log(rec, log)
        b = len(log["graph"]["edges"])
        allowed = sorted(set(range(B0 + 1)) - {start["labels"][v] for v in log["skeleton"]})
        if allowed != log["projection_ranks"]:
            raise ValueError("wrong literal projection mark scope")
        for p in log["projection_ranks"]:
            frontier(meter, projection=p, cuts=None, order=None, word_prefix=None, word=None)
            meter.state("numerical-core-projection", p)
            meter.event("marked-compression-and-spectrum", 4096, p)
            h = compress_marks(start["labels"], log["skeleton"], p, B0)
            geometry = prepare(log, pools, edges, h)
            counts["projections"] += 1
            if geometry is None:
                counts["core_collisions"] += 1
                emit_row(meter, emit, {"event": "projection", "removed": log["removed"], "p": p, "h": h,
                                       "status": "CORE_COLLISION", "coincident_skipped": 2*(b+2),
                                       "distinct_skipped": (b+2)*(b+1)})
                continue
            compatible = unguarded(log, geometry, meter, emit)
            if not compatible:
                counts["negative_source"] += 1
                emit_row(meter, emit, {"event": "projection", "removed": log["removed"], "p": p, "h": h,
                                       "status": "SOURCE_NEGATIVE", "coincident_skipped": 2*(b+2),
                                       "distinct_skipped": (b+2)*(b+1)})
                continue
            counts["positive_source"] += 1
            positive_projections.append((position, p, geometry))
            emit_row(meter, emit, {"event": "projection", "removed": log["removed"], "p": p, "h": h,
                                   "status": "SOURCE_POSITIVE"})
            current, witness = two_cells(rec, log, geometry, p, "coincident", meter, emit)
            add_counts(cells, current)
            if witness is not None:
                return {"status": "POSITIVE_STOP", **counts, "cells": cells, "witness": witness,
                        "projection": p}, positive_projections
    return {"status": "COMPLETE_NONFINDING", **counts, "cells": cells}, positive_projections


def distinct_block(rec, positive_projections, meter, emit):
    counts = {}
    visited = 0
    for index, p, geometry in positive_projections:
        log = rec["pairs"][index]
        frontier(meter, phase="P2", block="distinct", log=log["removed"], projection=p, cuts=None,
                 order=None, word_prefix=None, word=None, used_mask=None, remaining=None,
                 residual_label=None, proposal=None)
        meter.event("reuse-admitted-projected-source-fiber", 1024, (index, p))
        visited += 1
        emit_row(meter, emit, {"event": "reuse_projection", "removed": log["removed"], "p": p})
        current, witness = two_cells(rec, log, geometry, p, "distinct", meter, emit)
        add_counts(counts, current)
        if witness is not None:
            return {"status": "POSITIVE_STOP", "reused": visited, "cells": counts, "witness": witness,
                    "projection": p}
    return {"status": "COMPLETE_NONFINDING", "reused": visited, "cells": counts}


def run(rec, meter, emit):
    meter.frontier.pending = {"phase": "validate"}
    validate_input(rec, meter)
    emit_row(meter, emit, {"event": "actual_start", "start": rec["start"], "core": rec["core"]})
    p1 = one_name(rec, meter, emit)
    release = p2_allowed(p1)
    emit_row(meter, emit, {"event": "P2_gate", "P1": p1, "released": release})
    if not release:
        return {"P1": p1, "coincident": {"status": "UNVISITED"}, "distinct": {"status": "UNVISITED"}}
    coincident, positive_projections = coincident_block(rec, meter, emit)
    release = distinct_allowed(coincident)
    emit_row(meter, emit, {"event": "distinct_gate", "coincident": coincident, "released": release})
    distinct = distinct_block(rec, positive_projections, meter, emit) if release else {"status": "UNVISITED"}
    emit_row(meter, emit, {"event": "two_finish", "distinct": distinct})
    return {"P1": p1, "coincident": coincident, "distinct": distinct}
