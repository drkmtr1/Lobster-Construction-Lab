"""Exact single-color dormant-layer synthesis on a named graceful baseline."""

from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations_with_replacement, product


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def formal_start(h, p):
    """Smallest difference of an empty pendant block at baseline gap p."""
    return h - p + 1 if p <= h else p - h


def prepare(graph, labels, charge):
    """Authenticate the baseline and tabulate literal old-row cut signatures."""
    vertices, edges = graph["vertices"], graph["edges"]
    n = len(vertices)
    charge(64 * (n + 1) ** 3 + 256)
    names = set(vertices)
    _require(n and n == len(names) and all(isinstance(v, str) and v for v in names) and
             names == set(labels) and all(type(r) is int for r in labels.values()) and
             sorted(labels.values()) == list(range(n)), "Invalid actual baseline label inventory")
    adjacency = {v: set() for v in names}
    old_rows = [None] * (n - 1)
    for u, v in edges:
        _require(u in names and v in names and u != v and v not in adjacency[u],
                 "Invalid or duplicated actual baseline edge")
        adjacency[u].add(v)
        adjacency[v].add(u)
        if labels[u] > labels[v]:
            u, v = v, u
        a, b = labels[u], labels[v]
        _require(old_rows[b - a - 1] is None, "Repeated actual baseline weight")
        old_rows[b - a - 1] = (u, v, a, b, b - a)
    _require(all(row is not None for row in old_rows), "Incomplete actual baseline weight inventory")
    frontier = [min(names)]
    reachable = set(frontier)
    for v in frontier:
        pending = adjacency[v] - reachable
        frontier.extend(sorted(pending))
        reachable.update(pending)
    _require(reachable == names, "Disconnected actual baseline")

    # A layer contains at most 2*n tokens. Every relevant signed coordinate
    # has absolute value at most 2*n, so modulo this radix detects exact sums.
    radix = 4 * n + 3
    powers = tuple(radix**i for i in range(n - 1))
    columns, packed, starts = {}, {}, {}
    for host in sorted(names):
        starts[host] = tuple(formal_start(labels[host], p) for p in range(n + 1))
        columns[host] = tuple(tuple(int(a < p <= b) - int(d >= threshold)
                                    for _, _, a, b, d in old_rows)
                              for p, threshold in enumerate(starts[host]))
        packed[host] = tuple(sum(c * value for c, value in zip(column, powers))
                             for column in columns[host])
    prefix = "D429:"
    while any(v.startswith(prefix) for v in names):
        prefix += ":"
    return dict(graph=graph, labels=dict(labels), m=n - 1, edge_order=tuple(old_rows),
                columns=columns, packed=packed, formal_starts=starts, token_prefix=prefix)


def local_programs(base, demand, layer, charge, *, cap_type=(), limit=24, progress=None):
    """Retain a deterministic exact prefix of all local programs for one color.

    Exhaustion covers all two-gap multisets and within-gap orders, modulo the
    exchange of two equal-width siblings at the same host in this color.
    """
    _require(type(layer) is int and layer >= 0 and type(limit) is int and limit > 0,
             "Expected an actual layer ordinal and positive program limit")
    result = {} if progress is None else progress
    result.clear()
    result.update(status="INCOMPLETE", feasible=None, programs=[], counts={}, cursor=None, adverse={})
    counts = Counter()

    def event(action, work, states=0, **position):
        result["cursor"] = dict(action=action, layer=layer, **position)
        charge(work, states)
        counts[action] += 1

    def reject(reason, **witness):
        counts[reason] += 1
        if reason not in result["adverse"]:
            result["adverse"][reason] = witness

    try:
        event("initialization", 48 * (base["m"] + 2))
        if isinstance(demand, dict):
            _require(all(type(q) is int and q in (0, 2) for q in demand.values()), "Expected parity layer demand")
            hosts = tuple(sorted(h for h, q in demand.items() if q))
            _require(set(demand) <= set(base["labels"]), "Wrong physical layer host")
        else:
            _require(not isinstance(demand, str), "Layer demand must give a collection of actual hosts")
            hosts = tuple(sorted(demand))
        _require(len(hosts) == len(set(hosts)) and set(hosts) <= set(base["labels"]), "Wrong physical layer host")
        result["hosts"] = hosts
        result["limit"] = limit
        length = 2 * len(hosts)
        pair_options = []
        for h in hosts:
            host_options = []
            old_column = base["packed"][h]
            for p, q in combinations_with_replacement(range(base["m"] + 2), 2):
                event("host_pair", 42, host=h, gaps=(p, q))
                host_options.append((p, q, old_column[p] + old_column[q]))
            pair_options.append(host_options)

        mid = len(hosts) // 2
        left, right = pair_options[:mid], pair_options[mid:]
        table = defaultdict(list)
        for ordinal, item in enumerate(product(*left)):
            event("left_signature", 40 + 12 * len(item), 1, ordinal=ordinal)
            table[sum(option[2] for option in item)].append(item)
        counts["distinct_left_signatures"] = len(table)
        result["left_domain"] = tuple(len(bucket) for bucket in left)
        result["right_domain"] = tuple(len(bucket) for bucket in right)

        def add_orders(choices, left_ordinal, right_ordinal):
            event("zero_signature", 74 + 24 * length, 1, left_bucket_ordinal=left_ordinal,
                  right_ordinal=right_ordinal)
            gaps = {h: choice[:2] for h, choice in zip(hosts, choices)}
            tokens = []
            for h in hosts:
                for arm, p in enumerate(gaps[h]):
                    tokens.append(dict(id=f"{base['token_prefix']}{layer}:{h}:{arm}", host=h, gap=p,
                                       start=base["formal_starts"][h][p]))
            by_gap = sorted(range(length), key=lambda i: tokens[i]["gap"])
            slots = [tokens[i]["gap"] for i in by_gap]
            last_before_host = {h: bisect_right(slots, base["labels"][h]) for h in hosts}
            same_gap = defaultdict(list)
            for i in by_gap:
                same_gap[tokens[i]["gap"]].append(i)

            order, by_span = [], [None] * length
            used = set()
            def search():
                j = len(order)
                event("order_state", 40 + 10 * length, 1, left_bucket_ordinal=left_ordinal,
                      right_ordinal=right_ordinal, gaps=gaps, prefix=tuple(order))
                if j == length:
                    event("program_extraction", 120 + (64 + 22 * base["m"]) * length,
                          left_bucket_ordinal=left_ordinal, right_ordinal=right_ordinal, gaps=gaps,
                          prefix=tuple(order))
                    for token in tokens:
                        token["old_signature"] = tuple((d, c) for d, c in enumerate(
                            base["columns"][token["host"]][token["gap"]], 1) if c)
                    result["programs"].append(dict(
                        layer=layer, tokens=tuple(dict(token) for token in tokens), host_gaps=gaps,
                        vertex_order=tuple(tokens[i]["id"] for i in order),
                        edge_order=tuple(tokens[i]["id"] for i in by_span),
                    ))
                    result["feasible"] = True
                    return len(result["programs"]) == limit

                offered_hosts = set()
                for i in same_gap[slots[j]]:
                    token = tokens[i]
                    h = token["host"]
                    event("order_choice", 36 + 10 * length, left_bucket_ordinal=left_ordinal,
                          right_ordinal=right_ordinal, gaps=gaps, prefix=tuple(order), candidate=i)
                    if i in used or h in offered_hosts:
                        continue
                    offered_hosts.add(h)
                    at = last_before_host[h]
                    span = at - j - 1 if j < at else j - at
                    if by_span[span] is not None:
                        reject("DUPLICATE_SPAN", host_gaps=gaps, prefix=tuple(order), tokens=(by_span[span], i),
                               required_span=span)
                        continue
                    d = token["start"]
                    conflict = next((k for k, other in enumerate(by_span) if other is not None and
                                     ((k < span and tokens[other]["start"] > d) or
                                      (k > span and tokens[other]["start"] < d))), None)
                    if conflict is not None:
                        reject("FORMAL_START_ORDER", host_gaps=gaps, prefix=tuple(order), tokens=(by_span[conflict], i),
                               spans=(conflict, span), starts=(tokens[by_span[conflict]]["start"], d))
                        continue
                    used.add(i)
                    order.append(i)
                    by_span[span] = i
                    if search():
                        return True
                    by_span[span] = None
                    order.pop()
                    used.remove(i)
                return False

            return search()

        for ordinal, item in enumerate(product(*right)):
            event("right_signature", 42 + 12 * len(item), 1, ordinal=ordinal)
            need = -sum(option[2] for option in item)
            matches = table.get(need)
            if not matches:
                reject("NO_OPPOSITE_SIGNATURE", right_ordinal=ordinal, signature=str(need))
                continue
            for offset, match in enumerate(matches):
                if add_orders(match + item, offset, ordinal):
                    result["status"] = "PROGRAM_CAP"
                    return result
        result["status"] = "EXHAUSTED"
        result["feasible"] = bool(result["programs"])
        result["cursor"] = None
        return result
    except cap_type as exc:
        result["reason"] = str(exc)
        return result
    finally:
        result["counts"] = dict(counts)
