"""Exact lazy single-color extension of a supplied affine face."""

from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations_with_replacement, product
from math import prod


_MEMO_LIMIT = 32 * 1024**2


class _MemoCap(Exception):
    pass


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _edge(u, v):
    return tuple(sorted((u, v)))


def _plus(x, y):
    return tuple(a + b for a, b in zip(x, y))


def _difference(x, y):
    return tuple(a - b for a, b in zip(x, y))


def _prefix(order, widths, dimensions):
    result = [(0,) * dimensions]
    for item in order:
        result.append(_plus(result[-1], widths[item]))
    return tuple(result)


def prepare(certificate, charge):
    """Verify literal fixed orders, omitting only identically empty leaf blocks."""
    graph = certificate["graph"]
    vertices = tuple(graph["vertices"])
    widths = certificate["widths"]
    host_of = certificate["host_of"]
    core = certificate["core"]
    structural = tuple(core["vertices"] if isinstance(core, dict) else core)
    n = len(vertices)
    _require(n and len(widths) == n and structural, "Missing marked face or widths")
    dimensions = len(next(iter(widths.values())))
    charge(48 * (n + 1) ** 2 * (dimensions + 1) + 256)
    names, marked = set(vertices), set(structural)
    _require(n == len(names) and len(marked) == len(structural) and names == set(widths) and
             all(isinstance(name, str) and name for name in names) and
             marked.isdisjoint(host_of) and names == marked | set(host_of) and
             set(host_of.values()) <= marked, "Altered actual face names or physical host owners")
    one = (1,) + (0,) * (dimensions - 1)
    widths = {v: tuple(widths[v]) for v in vertices}
    _require(dimensions > 0 and all(len(w) == dimensions and all(type(x) is int and x >= 0 for x in w)
                                    for w in widths.values()) and
             all(widths[v] == one for v in marked), "Expected nonnegative exact widths with structural singletons")

    actual = set()
    core_edges = set()
    adjacency = defaultdict(set)
    for u, v in graph["edges"]:
        pair = _edge(u, v)
        _require(u != v and u in names and v in names and pair not in actual,
                 "Altered or duplicate actual face edge")
        actual.add(pair)
        if u in marked and v in marked:
            core_edges.add(pair)
            adjacency[u].add(v)
            adjacency[v].add(u)
    _require(actual == core_edges | {_edge(h, t) for t, h in host_of.items()} and len(actual) == n - 1,
             "Altered actual pendant incidence or tree edge count")
    if isinstance(core, dict):
        _require({_edge(u, v) for u, v in core["edges"]} == core_edges and
                 len(core["edges"]) == len(core_edges), "Altered actual marked skeleton")
    queue = [min(marked)]
    visited = set(queue)
    for v in queue:
        pending = adjacency[v] - visited
        queue.extend(sorted(pending))
        visited.update(pending)
    _require(visited == marked, "Disconnected marked face")

    order = tuple(certificate["object_order"])
    weights = tuple(_edge(u, v) for u, v in certificate["edge_order"])
    _require(len(order) == n and set(order) == names and
             len(weights) == len(actual) and set(weights) == actual, "Altered complete face orders")
    erased = {v for v, width in widths.items() if not any(width)}
    order = tuple(v for v in order if v not in erased)
    weights = tuple(e for e in weights if erased.isdisjoint(e))
    widths = {v: widths[v] for v in order}
    host_of = {v: h for v, h in host_of.items() if v not in erased}
    edge_widths = {e: next((widths[v] for v in e if v in host_of), one) for e in weights}
    vertex_prefix = _prefix(order, widths, dimensions)
    edge_prefix = _prefix(weights, edge_widths, dimensions)
    index = {v: i for i, v in enumerate(order)}
    endpoints = tuple(tuple(sorted((index[u], index[v]))) for u, v in weights)
    for ordinal, (a, b) in enumerate(endpoints):
        _require(_difference(vertex_prefix[b], vertex_prefix[a + 1]) == edge_prefix[ordinal],
                 f"Retained affine row {ordinal} fails the exact coefficient equation")
    _require(_difference(vertex_prefix[-1], edge_prefix[-1]) == one,
             "Retained affine label and difference totals disagree")
    _require(len(set(edge_prefix)) == len(edge_prefix), "Repeated nonempty vector prefix")
    return dict(graph=dict(vertices=sorted(order), edges=sorted(weights)),
                core=tuple(sorted(marked)), host_of=host_of, widths=widths, one=one,
                object_order=order, edge_order=weights, index=index, endpoints=endpoints,
                vertex_prefix=vertex_prefix, edge_prefix=edge_prefix,
                prefix_slots={vector: j for j, vector in enumerate(edge_prefix)},
                erased=tuple(sorted(erased)))


def _host_names(face, demands, supplied):
    hosts = tuple(h for h, count in sorted(demands.items()) if count)
    if supplied is None:
        prefix = "D430:"
        while any(name.startswith(prefix) for name in face["index"]):
            prefix += ":"
        return {host: tuple(f"{prefix}{host}:{i}" for i in range(demands[host])) for host in hosts}
    _require(isinstance(supplied, dict) and set(supplied) == set(hosts),
             "Actual token-name pools must match positive physical demands")
    names = {h: tuple(supplied[h]) for h in hosts}
    all_names = [v for group in names.values() for v in group]
    _require(all(len(names[h]) == demands[h] for h in hosts) and
             all(isinstance(v, str) and v for v in all_names) and
             len(set(all_names)) == len(all_names) and set(all_names).isdisjoint(face["index"]),
             "Duplicate, retained or missing actual new pendant names")
    return names


def _select_sides(options, entry_cost, available_bytes):
    left, right = [], []
    left_size = right_size = 1
    for h in sorted(options, key=lambda h: (-len(options[h]), h)):
        if left_size <= right_size:
            left.append(h)
            left_size *= len(options[h])
        else:
            right.append(h)
            right_size *= len(options[h])
    if left_size > right_size:
        left, right = right, left
        left_size = right_size
    while left and left_size * entry_cost > available_bytes:
        h = max(left, key=lambda h: (len(options[h]), h))
        left.remove(h)
        right.append(h)
        left_size //= len(options[h])
    return tuple(sorted(left)), tuple(sorted(right))


def extensions(face, demand, charge, *, cap_type=(), progress=None,
               implementation_limit=None, token_names=None, memo_limit=_MEMO_LIMIT):
    """Yield all exact observable orders modulo same-host new sibling exchange.

    The goal/caller may stop at a positive. Unless search finishes, progress
    stays INCOMPLETE and exposes the last program or the next denied event.
    A memo cap also leaves the exact prefix rather than claiming exhaustion.
    """
    _require(isinstance(demand, dict) and set(demand) <= set(face["core"]) and
             all(type(q) is int and q >= 0 for q in demand.values()), "Wrong physical demand or structural host")
    _require(implementation_limit is None or (type(implementation_limit) is int and implementation_limit > 0),
             "Expected a positive implementation program cap")
    _require(type(memo_limit) is int and 0 < memo_limit <= _MEMO_LIMIT,
             "Invalid per-extension memo commitment")
    report = {} if progress is None else progress
    counts = Counter()
    report.clear()
    report.update(status="INCOMPLETE", reason="OPEN_PREFIX", adverse={}, counts={}, cursor=None,
                  memo_limit=memo_limit, memo_reserved=0)
    n = len(face["object_order"])
    dimensions = len(face["one"])
    length = sum(demand.values())
    choices, placement = {}, {}
    reserved = 0
    caught = (_MemoCap,) + (cap_type if isinstance(cap_type, tuple) else (cap_type,))

    def enter(action, work, states=0, **cursor):
        report["cursor"] = dict(action=action, **cursor)
        charge(work, states)
        counts[action] += 1
        report["counts"] = dict(counts)

    def reserve(bytes_):
        nonlocal reserved
        if reserved + bytes_ > memo_limit:
            raise _MemoCap("IMPLEMENTATION_MEMO_LIMIT")
        reserved += bytes_
        report["memo_reserved"] = reserved

    def reject(kind, **facts):
        counts[kind] += 1
        if kind not in report["adverse"]:
            report["adverse"][kind] = facts

    try:
        enter("initialization", 256 + 64 * n + 72 * length)
        # Every packed digit in an actual total has magnitude at most length.
        # A balanced radix therefore makes a packed zero equivalent to rowwise zero.
        radix = 2 * length + 3
        # Conservative Python container/key/item overhead plus signed bigint storage.
        scalar_bytes = 64 + 8 * ((n + 1) * radix.bit_length() // 30 + 1)
        reserve(2048 + sum(q > 0 for q in demand.values()) * 512 + length * 128 + n * scalar_bytes)
        names = _host_names(face, demand, token_names)
        hosts = tuple(names)
        powers = tuple(radix**i for i in range(n - 1))
        vp = face["vertex_prefix"]
        prefix_slots = face["prefix_slots"]
        for h in hosts:
            at = face["index"][h]
            eligible = []
            for p in range(n + 1):
                enter("vector_prefix", 48 + 24 * dimensions + 28 * n, host=h, vertex_gap=p)
                inside = _difference(vp[at], vp[p]) if p <= at else _difference(vp[p], vp[at + 1])
                j = prefix_slots.get(inside)
                if j is None:
                    reject("NO_EQUAL_PREFIX", host=h, vertex_gap=p, formal_start=_plus(face["one"], inside))
                    continue
                reserve(192 + scalar_bytes)
                packed = sum((int(a < p <= b) - int(j <= row)) * power
                             for row, ((a, b), power) in enumerate(zip(face["endpoints"], powers)))
                eligible.append((p, j, packed))
            if not eligible:
                report.update(status="EXHAUSTED", reason="HOST_WITHOUT_VECTOR_PREFIX", excluded_host=h, cursor=None)
                return
            placement[h] = tuple(eligible)
            choice = []
            for group in combinations_with_replacement(range(len(eligible)), demand[h]):
                enter("host_multiset", 48 + 20 * len(group), 1, host=h, placements=group)
                reserve(192 + scalar_bytes + 48 * len(group))
                choice.append((group, sum(eligible[i][2] for i in group)))
            choices[h] = choice
        report["eligible_counts"] = {h: len(arg) for h, arg in placement.items()}
        enter("split", 128 + 96 * len(hosts) ** 2)
        entry_bytes = 440 + scalar_bytes + 40 * len(hosts)
        left, right = _select_sides(choices, entry_bytes, memo_limit - reserved)
        report["split"] = dict(left=left, right=right,
                               left_domain=prod(len(choices[h]) for h in left),
                               right_domain=prod(len(choices[h]) for h in right))

        table = defaultdict(list)
        for ordinal, item in enumerate(product(*(choices[h] for h in left))):
            enter("left_signature", 48 + 26 * len(item), 1, ordinal=ordinal)
            reserve(entry_bytes)
            table[sum(arg[1] for arg in item)].append(item)
        counts["distinct_left_signatures"] = len(table)

        def orders(selection, left_slot, right_slot):
            enter("zero_signature", 116 + 32 * length, 1, left_slot=left_slot, right_slot=right_slot)
            tokens = []
            host_gaps = {}
            for h in hosts:
                indices = selection[h][0]
                gaps = []
                for name, i in zip(names[h], indices):
                    p, j, _ = placement[h][i]
                    gaps.append(p)
                    tokens.append((name, h, p, j))
                host_gaps[h] = tuple(gaps)
            by_gap = sorted(range(length), key=lambda i: tokens[i][2])
            slots = [tokens[i][2] for i in by_gap]
            at_host = {h: bisect_right(slots, face["index"][h]) for h in hosts}
            groups = defaultdict(list)
            for i in by_gap:
                groups[tokens[i][2]].append(i)
            word, owner, used = [], [None] * length, set()

            def walk():
                position = len(word)
                location = dict(left_slot=left_slot, right_slot=right_slot, host_gaps=host_gaps,
                                vertex_prefix=tuple(word))
                enter("order_state", 52 + 12 * length, 1, **location)
                if position == length:
                    enter("program", 224 + 16 * (length + n) * (n + dimensions), **location)
                    yield _program(face, tokens, word, owner, host_gaps)
                    return
                seen = set()
                for i in groups[slots[position]]:
                    _, h, _, j = tokens[i]
                    enter("order_choice", 48 + 18 * length, candidate=i, **location)
                    if i in used or h in seen:
                        continue
                    seen.add(h)
                    H = at_host[h]
                    span = H - 1 - position if position < H else position - H
                    if owner[span] is not None:
                        reject("DUPLICATE_SPAN", **location, tokens=(owner[span], i), span=span)
                        continue
                    invalid = next((k for k, z in enumerate(owner) if z is not None and
                                    ((k < span and tokens[z][3] > j) or (k > span and tokens[z][3] < j))), None)
                    if invalid is not None:
                        reject("EDGE_GAP_ORDER", **location, tokens=(owner[invalid], i),
                               spans=(invalid, span), edge_gaps=(tokens[owner[invalid]][3], j))
                        continue
                    used.add(i)
                    word.append(i)
                    owner[span] = i
                    yield from walk()
                    owner[span] = None
                    word.pop()
                    used.remove(i)

            yield from walk()

        for ordinal, item in enumerate(product(*(choices[h] for h in right))):
            enter("right_signature", 48 + 26 * len(item), 1, ordinal=ordinal)
            need = -sum(arg[1] for arg in item)
            matches = table.get(need)
            if not matches:
                reject("NO_OPPOSITE_SIGNATURE", right_ordinal=ordinal, expected_packed=str(need))
                continue
            for offset, match in enumerate(matches):
                selection = dict(zip(left + right, match + item))
                for program in orders(selection, offset, ordinal):
                    capped = implementation_limit is not None and counts["program"] >= implementation_limit
                    if capped:
                        report["reason"] = "IMPLEMENTATION_PROGRAM_LIMIT"
                    yield program
                    if capped:
                        return
        report.update(status="EXHAUSTED", reason="COMPLETE_MENU", cursor=None)
    except caught as exc:
        report["reason"] = str(exc)
    finally:
        report["counts"] = dict(counts)


def _program(face, tokens, vertex_order, edge_order, host_gaps):
    def merge(old, new, coordinate, values):
        blocks = defaultdict(list)
        for i in new:
            blocks[tokens[i][coordinate]].append(values[i])
        result = []
        for j, item in enumerate(old):
            result.extend(blocks[j])
            result.append(item)
        result.extend(blocks[len(old)])
        return tuple(result)

    names = tuple(t[0] for t in tokens)
    pendant = tuple(_edge(v, h) for v, h, _, _ in tokens)
    objects = merge(face["object_order"], vertex_order, 2, names)
    edges = merge(face["edge_order"], edge_order, 3, pendant)
    widths = {v: w + (0,) for v, w in face["widths"].items()}
    widths.update(dict.fromkeys(names, (0,) * len(face["one"]) + (1,)))
    host_of = dict(face["host_of"])
    host_of.update({v: h for v, h, _, _ in tokens})
    physical = {h: (0,) * (len(face["one"]) + 1) for h in face["core"]}
    for v, h in host_of.items():
        physical[h] = _plus(physical[h], widths[v])
    cert = dict(graph=dict(vertices=sorted(objects), edges=sorted(edges)), core=face["core"], host_of=host_of,
                object_order=objects, edge_order=edges, widths=widths,
                baseline={h: q[0] for h, q in physical.items()},
                directions=[{h: q[i] for h, q in physical.items()} for i in range(1, len(face["one"]) + 1)])
    retained = []
    for name, host, p, j in tokens:
        old_signature = []
        for row, (a, b) in enumerate(face["endpoints"]):
            value = int(a < p <= b) - int(j <= row)
            if value:
                old_signature.append((row, value))
        retained.append(dict(id=name, host=host, vertex_gap=p, edge_gap=j,
                             formal_start=_plus(face["one"], face["edge_prefix"][j]), old_signature=old_signature))
    return dict(certificate=cert, tokens=retained, host_gaps=host_gaps,
                vertex_order=tuple(names[i] for i in vertex_order), edge_order=tuple(names[i] for i in edge_order))
