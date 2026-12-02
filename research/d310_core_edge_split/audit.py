"""Independent fixed-subset and named-graph audit, without the discovery engine."""
from itertools import combinations, permutations

from lcl.verify import verify_certificate, verify_graph


def must(p, cause):
    if not p:
        raise ValueError(cause)


def audit_roster(rows, charge):
    total = 0
    for row in rows:
        original, reverse = row["original"], row["reverse"]
        original_edges = {frozenset(e) for e in original["edges"]}
        actual_map = row["reverse_map"]
        must(set(actual_map) == set(original["vertices"]) and
             set(actual_map.values()) == set(reverse["vertices"]) and
             len(actual_map) == len(reverse["vertices"]) and
             {frozenset(actual_map[x] for x in e) for e in original_edges} ==
             {frozenset(e) for e in reverse["edges"]}, "exact literal reversal")
        for kind, g in (("original", original), ("reverse", reverse)):
            got = verify_graph(g)
            must(got["valid"] and got["graph_digest"] == row[f"{kind}_digest"], "original digest")
        core = {x for x in original["vertices"] if sum(x in e for e in original_edges) > 1}
        must(core == set(row["core"]), "exact nonleaf core")
        charge(40 * len(original_edges)**2)
        must({frozenset(s["hosts"]) for s in row["streams"]} ==
             {e for e in original_edges if e <= core}, "actual full contraction menu")
        for stream in row["streams"]:
            total += 1
            u, v = stream["hosts"]
            w = stream["w"]
            images = stream["map"]
            must(set(images) == set(original["vertices"]) and
                 all(images[x] == (w if x in (u, v) else x) for x in images),
                 "literal contraction map")
            must({frozenset(images[x] for x in e) for e in original_edges if e != {u, v}} ==
                 {frozenset(e) for e in stream["quotient"]["edges"]}, "literal quotient incidences")
            restored = {e for e in original_edges if u in e or v in e} - {frozenset((u, v))}
            must(restored == {frozenset(e) for e in stream["incidences"]}, "inverse incidences")
            for host in (u, v):
                must(set(row["pools"][host]) ==
                     {next(iter(e - {host})) for e in restored if host in e and not e <= core},
                     "actual pendant pool")
            must(set(stream["merged_leaves"]) == set(row["pools"][u] + row["pools"][v]),
                 "released leaves")
            got = verify_graph(stream["quotient"])
            qc = {x for x in stream["quotient"]["vertices"]
                  if sum(x in e for e in stream["quotient"]["edges"]) > 1}
            must(got["valid"] and got["graph_digest"] == stream["digest"] and
                 qc == (core - {u, v}) | {w}, "quotient identity and nonleaf core")
            charge(50 * len(original_edges)**2)
    return total


def label_check(g, labels, digest, charge):
    weights = [abs(labels[a] - labels[b]) for a, b in g["edges"]]
    must(all(type(x) is int for x in labels.values()) and set(labels) == set(g["vertices"]) and
         sorted(labels.values()) == list(range(len(g["vertices"]))) and
         sorted(weights) == list(range(1, len(g["vertices"]))), "independent literal spectra")
    charge(60 * len(labels))
    must(verify_certificate(g, labels, digest)["valid"], "original-target verifier")
    return len(weights)


def direct(row, stream, f, restricted, charge, only_gap=None):
    """Enumerate ranks by insertion into a sorted list, then verify full actual edge lists."""
    u, v = stream["hosts"]
    w = stream["w"]
    U, V = row["pools"][u], row["pools"][v]
    removed = {w, *U, *V}
    m = len(f)
    if any(type(x) is not int for x in f.values()):
        raise ValueError("integer quotient coordinates required")
    order = sorted(f, key=f.__getitem__)
    weights = list(range(1, m + 1))
    counts = {"gaps": 0, "pairs": 0, "subsets": 0}
    for gap in range(m + 1) if only_gap is None else (only_gap,):
        changed = order[:gap] + [None] + order[gap:]
        frozen, palette = {}, []
        for j, x in enumerate(changed):
            if x is None or x in removed:
                palette.append(j)
            else:
                frozen[x] = j
        counts["gaps"] += 1
        charge(9 * m)
        for a, b in permutations(palette, 2):
            charge()
            if restricted and {a, b} != {gap, changed.index(w)}:
                continue
            counts["pairs"] += 1
            frozen[u], frozen[v] = a, b
            remaining = [x for x in palette if x != a and x != b]
            # No collision interval mask, residual-row filter or primary subtraction is used.
            for values in combinations(remaining, len(U)):
                counts["subsets"] += 1
                charge(15 * m + 30)
                candidate = frozen.copy()
                candidate.update(zip(U, values, strict=True))
                candidate.update(zip(V, (x for x in remaining if x not in values), strict=True))
                if sorted(abs(candidate[x] - candidate[y]) for x, y in row["original"]["edges"]) == weights:
                    return True, counts
    return False, counts


def audit_result(row, stream, result, charge, named=lambda amount: None):
    must(result["stream"] == stream["id"] and result["original"] == row["id"] and
         result["quotient_digest"] == stream["digest"] and
         result["original_digest"] == row["original_digest"], "result input bindings")
    c = result["counters"]
    records = result["records"]
    termination = result["termination"]
    must(termination in {"both retained", "quotient traversal returned", "INCOMPLETE"} and
         set(records) <= {"positive", "negative", "contrast"} and
         (termination == "both retained") == ({"positive", "negative"} <= set(records)) and
         all(type(x) is int and x >= 0 for x in c.values()) and
         c["full_yes"] + c["full_no"] == c["completed"] <= c["labels"] and
         c["restricted_yes"] + c["contrasts"] == c["full_yes"] and
         all((k in records) == bool(c[n]) for k, n in
             (("positive","full_yes"),("negative","full_no"),("contrast","contrasts"))),
         "exact local verdict accounting")
    if termination != "INCOMPLETE":
        must(c["completed"] == c["labels"], "no censored quotient counted at return")
    audited = {}
    for kind, record in records.items():
        must(type(record["ordinal"]) is int and 1 <= record["ordinal"] <= c["completed"] and
             type(record["restricted"]) is bool, "completed local predicate identity")
        f = record["quotient"]
        differences = label_check(stream["quotient"], f, stream["digest"], charge)
        named(1)
        R, rc = direct(row, stream, f, True, charge)
        must(R == record["restricted"], "disputed restricted predicate")
        F, fc = direct(row, stream, f, False, charge)
        must(F == (record["full"] is not None) and F == (kind != "negative") and
             (kind != "contrast" or not R), "disputed full predicate")
        if F:
            got = record["full"]
            g = got["labels"]
            r = got["reverse_labels"]
            differences += label_check(row["original"], g, row["original_digest"], charge)
            differences += label_check(row["reverse"], r, row["reverse_digest"], charge)
            named(2)
            u, v = stream["hosts"]
            gap = got["gap"]
            must(type(gap) is int and 0 <= gap <= len(f) and all(type(x) is int for x in got["pair"]),
                 "integer gap and hosts")
            released = {stream["w"], *stream["merged_leaves"]}
            changed = {x: y + (y >= gap) for x, y in f.items()}
            palette = {gap, *(changed[x] for x in released)}
            must([g[u], g[v]] == got["pair"] and
                 all(g[x] == y for x, y in changed.items() if x not in released) and
                 {g[x] for x in (u, v, *stream["merged_leaves"])} == palette and
                 (not R or set(got["pair"]) == {gap, changed[stream["w"]]}),
                 "certificate exact split placement")
            leaves = set(stream["merged_leaves"])
            fixed = sorted(abs(g[x]-g[y]) for x, y in row["original"]["edges"] if x not in leaves and y not in leaves)
            remain = sorted(set(range(1, len(f)+1)) - set(fixed))
            must(got["fixed_differences"] == fixed and got["residual_differences"] == remain and
                 got["residual_labels"] == sorted(palette - {g[u], g[v]}) and
                 got["u_labels"] == [g[x] for x in row["pools"][u]], "literal allocation receipt")
            must(r == {row["reverse_map"][v]: len(f) - x for v, x in g.items()},
                 "literal reversal transport")
        audited[kind] = {"ordinal": record["ordinal"], "restricted": R, "full": F,
                         "restricted_counts": rc, "full_counts": fc, "differences": differences}
    return {"stream": stream["id"], "checks": audited}
