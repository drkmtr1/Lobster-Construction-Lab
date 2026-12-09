"""Exact fixed-order and released constant-plateau structural surgery."""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement, permutations, product

import d430_faces


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _edge(u, v):
    return tuple(sorted((u, v)))


def _positive_slope(width):
    return any(width[1:])


def _groups(order, widths):
    """Each group ends at its positive-slope object, when there is one."""
    zero_words, positive = [[]], []
    for owner in order:
        if _positive_slope(widths[owner]):
            positive.append(owner)
            zero_words.append([])
        else:
            zero_words[-1].append(owner)
    return tuple(map(tuple, zero_words)), tuple(positive) + (None,)


def _identity_core(core):
    return tuple(core["vertices"] if isinstance(core, dict) else core)


def prepare(source, target, charge, *, inserted=None, deleted_edges=None, added_edges=None):
    """Bind the exact retained widths, actual edit and both families of plateaus."""
    old = d430_faces.prepare(source, charge)
    _require(not old["erased"], "Retained original contains an identically empty object")
    graph = target["graph"]
    names = tuple(graph["vertices"])
    old_names, actual_names = set(old["object_order"]), set(names)
    n = len(names)
    d = len(old["one"])
    charge(68 * (n + 1)**2 * (d + 1) + 512)
    _require(len(actual_names) == n and old_names <= actual_names and
             all(isinstance(v, str) and v for v in actual_names), "Actual edit lost or duplicated a vertex name")
    new = tuple(sorted(actual_names - old_names))
    _require(1 <= len(new) <= 2, "Expected the registered one- or two-name structural edit")
    if inserted is not None:
        _require(len(inserted) == len(new) and set(inserted) == set(new), "Wrong registered inserted names")
    core = _identity_core(target["core"])
    host_of = dict(target["host_of"])
    _require(len(set(core)) == len(core) and set(old["core"]) <= set(core) and
             set(core).isdisjoint(host_of) and set(core) | set(host_of) == actual_names and
             set(host_of.values()) <= set(core) and
             {v: h for v, h in host_of.items() if v in old_names} == old["host_of"],
             "Actual edited core or retained physical owner differs")
    widths = old["widths"] | dict.fromkeys(new, old["one"])
    if "widths" in target:
        _require({v: tuple(w) for v, w in target["widths"].items()} == widths, "Registered edit altered literal widths")
    _require(all(widths[v] == old["one"] for v in core), "An actual structural singleton has variable width")
    actual, core_edges = set(), set()
    adjacency = {v: set() for v in actual_names}
    for u, v in graph["edges"]:
        edge = _edge(u, v)
        _require(u in actual_names and v in actual_names and u != v and edge not in actual,
                 "Actual edited edge is false or repeated")
        actual.add(edge)
        if u not in host_of and v not in host_of:
            core_edges.add(edge)
        adjacency[u].add(v)
        adjacency[v].add(u)
    _require(actual == core_edges | {_edge(v, h) for v, h in host_of.items()} and len(actual) == n - 1,
             "Actual edited edges do not realize their literal pendant ownership")
    if isinstance(target["core"], dict):
        _require(len(target["core"]["edges"]) == len(core_edges) and
                 {_edge(u, v) for u, v in target["core"]["edges"]} == core_edges,
                 "Edited marked skeleton differs from the registered target")
    seen, queue = {min(actual_names)}, [min(actual_names)]
    for v in queue:
        extra = adjacency[v] - seen
        seen.update(extra)
        queue.extend(sorted(extra))
    _require(seen == actual_names, "Actual edited graph is disconnected")

    source_edges = set(old["edge_order"])
    removed = tuple(sorted(source_edges - actual))
    added = tuple(sorted(actual - source_edges))
    if deleted_edges is not None:
        _require(len(deleted_edges) == len(removed) and
                 {_edge(u, v) for u, v in deleted_edges} == set(removed), "Wrong registered edge deletion set")
    if added_edges is not None:
        _require(len(added_edges) == len(added) and
                 {_edge(u, v) for u, v in added_edges} == set(added), "Wrong registered edge addition set")
    edge_widths = {e: next((widths[v] for v in e if v in host_of), old["one"]) for e in actual}
    _require(len(added) == len(removed) + len(new) and
             all(not any(_old_edge_width(old, e)[1:]) for e in removed) and
             all(not any(edge_widths[e][1:]) and all(not any(widths[v][1:]) for v in e) for e in added),
             "Structural surgery lost a variable row or changed the constant counts")

    physical = {h: [0] * d for h in core}
    for v, h in host_of.items():
        physical[h] = [a + b for a, b in zip(physical[h], widths[v])]
    baseline = {h: p[0] for h, p in physical.items()}
    directions = [{h: p[i] for h, p in physical.items() if p[i]} for i in range(1, d)]
    _require("baseline" not in target or baseline == target["baseline"], "Edited constant physical quotas differ")
    if "directions" in target:
        _require([{h: q for h, q in row.items() if q} for row in target["directions"]] == directions,
                 "Edited affine physical quotas differ")

    vertex_words, vertex_positive = _groups(old["object_order"], widths)
    vertex_prefix = _slope_prefix(vertex_positive, widths, d)
    old_edwidth = {e: _old_edge_width(old, e) for e in old["edge_order"]}
    edge_words, edge_positive = _groups(old["edge_order"], old_edwidth)
    edge_prefix = _slope_prefix(edge_positive, old_edwidth, d)
    index, edge_index = _within(vertex_words, vertex_positive), _within(edge_words, edge_positive)
    spectrum = {v: i for i, v in enumerate(edge_prefix)}
    _require(len(spectrum) == len(edge_prefix), "Variable spectral prefixes are not distinct")
    allowed = {}
    for i, before in enumerate(vertex_prefix):
        for k, after in enumerate(vertex_prefix[i:], i):
            slope = tuple(b - a for a, b in zip(before, after))
            if slope in spectrum:
                allowed[i, k] = allowed[k, i] = spectrum[slope]
    surviving = tuple(e for e in old["edge_order"] if e in actual)
    return dict(source=old, graph=dict(vertices=sorted(names), edges=sorted(actual)), core=list(core),
                widths=widths, host_of=host_of, baseline=baseline, directions=directions,
                inserted=new, removed=removed, added=added, surviving=surviving, edge_widths=edge_widths,
                vertex_words=vertex_words, vertex_positive=vertex_positive, vertex_prefix=vertex_prefix,
                vertex_plateau=index, old_gap_plateau=tuple(index[v] for v in old["object_order"]) + (len(vertex_words)-1,),
                edge_words=tuple(tuple(e for e in word if e in actual) for word in edge_words),
                edge_positive=edge_positive, edge_prefix=edge_prefix, edge_plateau=edge_index,
                allowed=allowed, const_vertices={v: w[0] for v, w in widths.items()})


def _old_edge_width(old, edge):
    return next((old["widths"][v] for v in edge if v in old["host_of"]), old["one"])


def _slope_prefix(positive, widths, d):
    prefix = [(0,) * (d-1)]
    for v in positive[:-1]:
        prefix.append(tuple(a + b for a, b in zip(prefix[-1], widths[v][1:])))
    return tuple(prefix)


def _within(words, positive):
    out = {v: i for i, word in enumerate(words) for v in word}
    out.update({v: i for i, v in enumerate(positive) if v is not None})
    return out


def _new_spectral(base, assignment):
    """Return the only possible plateau for each new actual edge, or a failed row."""
    old = base["vertex_plateau"]
    out = {}
    for u, v in base["added"]:
        p = assignment[u] if u in assignment else old[u]
        q = assignment[v] if v in assignment else old[v]
        j = base["allowed"].get((p, q))
        if j is None:
            left, right = sorted((p, q))
            slope = tuple(b - a for a, b in zip(base["vertex_prefix"][left], base["vertex_prefix"][right]))
            return None, dict(edge=(u, v), vertex_plateaus=(p, q), slope=slope)
        out[u, v] = j
    return out, None


def _completion(base, order, new_spectral, enter):
    n = len(order)
    enter("constant_completion", 96 * n + 48 * len(base["edge_words"]) + 192, 1)
    widths = base["const_vertices"]
    edges = base["edge_widths"]
    index, length = {}, 0
    prefix = [0]
    for i, v in enumerate(order):
        index[v] = i
        length += widths[v]
        prefix.append(length)

    starts = {}
    groups = [dict() for _ in base["edge_words"]]

    def constant_start(edge):
        a, b = sorted((index[edge[0]], index[edge[1]]))
        return prefix[b] - prefix[a + 1]

    for edge, plateau in (*((e, base["edge_plateau"][e]) for e in base["surviving"]), *new_spectral.items()):
        start = constant_start(edge)
        starts[edge] = start
        if not _positive_slope(edges[edge]):
            occupied = groups[plateau].get(start)
            if occupied is not None:
                return None, "CONSTANT_COLLISION", dict(plateau=plateau, start=start, edges=(occupied, edge))
            groups[plateau][start] = edge

    spectral_order, intervals = [], []
    cursor = 0
    for j, (group, positive) in enumerate(zip(groups, base["edge_positive"])):
        for _ in range(len(group)):
            e = group.pop(cursor, None)
            if e is None:
                return None, "CONSTANT_INTERVAL", dict(plateau=j, missing_start=cursor,
                                                        first_remaining=min(group), remaining_count=len(group))
            spectral_order.append(e)
            intervals.append((e, j, cursor, edges[e][0]))
            cursor += edges[e][0]
        if positive is not None:
            if starts[positive] != cursor:
                return None, "VARIABLE_BLOCK_START", dict(plateau=j, edge=positive, expected=cursor,
                                                           actual=starts[positive], width=edges[positive])
            spectral_order.append(positive)
            intervals.append((positive, j, cursor, edges[positive][0]))
            cursor += edges[positive][0]
    _require(cursor == prefix[-1] - 1, "Edited constant alphabet cardinality mismatch")
    return (spectral_order, intervals), None, None


def _interleavings(old, inserted):
    for gaps in combinations_with_replacement(range(len(old) + 1), len(inserted)):
        for order in permutations(inserted):
            yield gaps, order


def _merge(old, gaps, order):
    out, start = [], 0
    for gap, v in zip(gaps, order):
        out.extend(old[start:gap])
        out.append(v)
        start = gap
    out.extend(old[start:])
    return tuple(out)


def check_order(base, order, charge):
    """Check a single literal proposed order without enumerating other orders."""
    order = tuple(order)
    charge(112 * (len(order) + 1), 1)
    _require(len(order) == len(base["widths"]) and set(order) == set(base["widths"]),
             "Proposed order changed actual edited names")
    words, ends = _groups(order, base["widths"])
    placement = _within(words, ends)
    if ends != base["vertex_positive"] or any(placement[v] != j for v, j in base["vertex_plateau"].items()):
        violation = next((v for v, j in base["vertex_plateau"].items() if placement[v] != j), None)
        return dict(status="REJECTED", reason="VARIABLE_BLOCK_CROSSING", owner=violation)
    spectral, facts = _new_spectral(base, {v: placement[v] for v in base["inserted"]})
    if facts is not None:
        return dict(status="REJECTED", reason="NO_SPECTRAL_PLATEAU", facts=facts)
    data, reason, facts = _completion(base, order, spectral, lambda action, work, states: charge(work, states))
    if reason:
        return dict(status="REJECTED", reason=reason, facts=facts)
    charge(96 * (len(order) + 1)**2 + 256, 1)
    return dict(status="POSITIVE", witness=_witness(base, order, *data, charge))


def select(base, lane, charge, *, cap_type=(), progress=None):
    """Find the first exact F or P candidate, respecting the lane's disjoint scope."""
    _require(lane in ("F", "P"), "Unknown plateau transport lane")
    report = {} if progress is None else progress
    report.clear()
    report.update(lane=lane, status="INCOMPLETE", cursor=None, counts={}, adverse={})
    counts = Counter()
    context = {}

    def enter(action, ops, states=0, **facts):
        report["cursor"] = dict(action=action, **(context | facts))
        charge(ops, states)
        counts[action] += 1

    def reject(kind, facts):
        counts[kind] += 1
        report["adverse"].setdefault(kind, dict(cursor=report["cursor"].copy(), **facts))

    def compile_assignment(assignment):
        enter("slope_assignment", 40 + 24 * len(base["added"]), 1, assignment=assignment)
        spectral, failed = _new_spectral(base, assignment)
        if failed is not None:
            reject("NO_SPECTRAL_PLATEAU", failed)
        return spectral

    def evaluate(order, spectral):
        data, reason, failure = _completion(base, order, spectral, enter)
        if reason:
            reject(reason, failure)
            return None
        enter("witness_extraction", 96 * (len(order) + 1)**2 + 256, 1)
        return _witness(base, order, *data, charge)

    def fixed():
        old = base["source"]["object_order"]
        for gaps, order in _interleavings(old, base["inserted"]):
            context.update(gaps=gaps, inserted_order=order)
            enter("fixed_placement", 54 + 16 * len(order), 1)
            assignment = {v: base["old_gap_plateau"][p] for p, v in zip(gaps, order)}
            spectral = compile_assignment(assignment)
            if spectral is not None:
                found = evaluate(_merge(old, gaps, order), spectral)
                if found is not None:
                    return found
        return None

    def released():
        original = base["vertex_words"]
        if not any(len(group) > 1 for group in original):
            return None
        for values in product(range(len(original)), repeat=len(base["inserted"])):
            assignment = dict(zip(base["inserted"], values))
            context.clear()
            context["assignment"] = assignment
            spectral = compile_assignment(assignment)
            if spectral is None:
                continue
            named = defaultdict(list)
            for v, j in assignment.items():
                named[j].append(v)
            old_groups = []
            vertex_word = []

            def place(j):
                if j == len(original):
                    context["order"] = tuple(vertex_word)
                    found = evaluate(tuple(vertex_word), spectral)
                    context.pop("order")
                    return found
                old = old_groups[j]
                for gaps, names in _interleavings(old, named[j]):
                    enter("released_placement", 44 + 24 * len(old) + 24 * len(names), 1,
                          plateau=j, vertex_prefix=tuple(vertex_word), local_gaps=gaps, local_names=names)
                    mark = len(vertex_word)
                    vertex_word.extend(_merge(old, gaps, names))
                    v = base["vertex_positive"][j]
                    if v is not None:
                        vertex_word.append(v)
                    found = place(j + 1)
                    del vertex_word[mark:]
                    if found is not None:
                        return found
                return None

            def old_orders(j, changed):
                if j == len(original):
                    if not changed:
                        counts["F_ORDER_SKIPPED"] += 1
                        return None
                    context["old_plateau_orders"] = tuple(old_groups)
                    answer = place(0)
                    context.pop("old_plateau_orders")
                    return answer
                for group in permutations(sorted(original[j])):
                    enter("old_permutation", 48 + 30 * len(group), 1,
                          plateau=j, old_prefix=tuple(old_groups), local_order=group)
                    old_groups.append(group)
                    answer = old_orders(j + 1, changed or group != original[j])
                    old_groups.pop()
                    if answer is not None:
                        return answer
                return None

            answer = old_orders(0, False)
            if answer is not None:
                return answer
        return None

    try:
        enter("initialization", 256 + 64 * len(base["graph"]["vertices"]), 1)
        witness = fixed() if lane == "F" else released()
        if witness is None:
            report.update(status="EXHAUSTED", cursor=None)
        else:
            _require(witness["old_vertex_order_preserved"] == (lane == "F"), "Overlapping F/P scope")
            report.update(status="POSITIVE", witness=witness)
    except cap_type as exc:
        report["reason"] = str(exc)
    finally:
        report["counts"] = dict(counts)
    return report


def _witness(base, order, spectra, intervals, charge):
    cert = {k: base[k] for k in ("graph", "core", "host_of", "baseline", "directions")}
    cert.update(object_order=order, edge_order=tuple(spectra),
                widths={v: list(w) for v, w in base["widths"].items()})
    checked = d430_faces.prepare(cert, charge)
    _require(not checked["erased"], "Witness erased an actual original name")
    old_order = base["source"]["object_order"]
    kept = base["surviving"]
    geometric = tuple(v for v in order if v not in base["inserted"]) == old_order
    spectral = tuple(e for e in spectra if e in base["edge_plateau"]) == kept
    rows = _surgery_rows(base, order, spectra)
    counts = [(e, nx, nf, ne) for e, nx, nf, ne, _, _ in rows] if geometric and spectral else None
    variable_words, variable_ends = _groups(order, base["widths"])
    return dict(certificate=cert, old_vertex_order_preserved=geometric, old_edge_order_preserved=spectral,
                original_vertex_plateaus=base["vertex_words"], original_positive_objects=base["vertex_positive"],
                vertex_plateaus=variable_words, positive_objects=variable_ends,
                vertex_prefix=base["vertex_prefix"], spectral_prefix=base["edge_prefix"],
                intervals=intervals, inserted=base["inserted"], deleted_edges=base["removed"],
                added_edges=base["added"], retained_counts=counts, constant_surgery=rows)


def _surgery_rows(base, order, spectra):
    """Edge, inserted/deleted/added counts, and retained span/prefix shifts."""
    old = base["source"]
    new_index = {v: i for i, v in enumerate(order)}
    old_index = old["index"]
    old_rank = {e: i for i, e in enumerate(old["edge_order"])}
    new_rank = {e: i for i, e in enumerate(spectra)}
    rows = []
    for e in base["surviving"]:
        a, b = sorted(new_index[v] for v in e)
        l, r = sorted(old_index[v] for v in e)
        nx = sum(a < new_index[v] < b for v in base["inserted"])
        nf = sum(old_rank[f] < old_rank[e] for f in base["removed"])
        ne = sum(new_rank[f] < new_rank[e] for f in base["added"])
        span = sum(base["const_vertices"][v] *
                   (int(a < new_index[v] < b) - int(l < old_index[v] < r)) for v in old_index)
        spectral = sum(base["edge_widths"][f][0] *
                       (int(new_rank[f] < new_rank[e]) - int(old_rank[f] < old_rank[e]))
                       for f in base["surviving"])
        _require(nx + nf + span == ne + spectral, "Witness failed constant surgery balance")
        rows.append((e, nx, nf, ne, span, spectral))
    return rows
