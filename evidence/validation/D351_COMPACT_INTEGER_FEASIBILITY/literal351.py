"""Exact D350 literal reconstruction with only its named order envelope raised for D351."""
from collections import Counter
from allocation350 import _check, _chain, _pendant, _expand_port, _unpack, _noop, region_holds

def named_graph(ident, lengths, meter=None):
    """Independent named incidence register, constructed before allocation."""
    meter = _noop if meter is None else meter
    edges, quota = _check(ident, lengths)
    order = 1 + sum(lengths) + sum(quota.values())
    if order > 4096:
        raise ValueError("literal materialization exceeds 4096")
    meter("events", 120 * order + 1000)
    original_edges = []
    for i, ends in enumerate(edges):
        chain = _chain(i, ends, lengths[i])
        original_edges.extend(zip(chain, chain[1:]))
    for host, count in sorted(quota.items()):
        original_edges.extend((host, _pendant(host, j))
                              for j in range(1, count + 1))
    names = sorted({x for edge in original_edges for x in edge})
    return {"vertices": names,
            "edges": [list(edge) for edge in original_edges]}


def materialize(ident, lengths, witness, meter=None):
    """Expand a selected compatible branch and transport its literal reversal."""
    meter = _noop if meter is None else meter
    edges, quota = _check(ident, lengths, witness["sector"])
    if witness["skeleton"] != ident:
        raise ValueError("wrong branch skeleton")
    meter("events", 4000)
    if not region_holds(witness["region"], lengths):
        raise ValueError("literal lengths rejected by branch guards")
    graph = named_graph(ident, lengths, meter)
    meter("events", 2000 + 220 * len(graph["vertices"]))
    core = {}
    for i, ends in enumerate(edges):
        path = _chain(i, ends, lengths[i])
        for u, v in zip(path, path[1:]):
            core.setdefault(u, set()).add(v)
            core.setdefault(v, set()).add(u)
    start = _expand_port(witness["spine"][0], lengths)
    end = _expand_port(witness["spine"][-1], lengths)
    todo = [start]
    parent = {start: None}
    for here in todo:
        for neighbor in sorted(core[here]):
            if neighbor not in parent:
                parent[neighbor] = here
                todo.append(neighbor)
    path = []
    at = end
    while at is not None:
        path.append(at)
        at = parent[at]
    path.reverse()
    expected_order = [_expand_port(v, lengths) for v in witness["spine"]]
    if [v for v in path if v in expected_order] != expected_order:
        raise ValueError("actual spine disagrees with compressed template")
    leaves = {v: [] for v in path}
    for v, order in zip(expected_order, witness["leaves"]):
        leaves[v] = list(order)
    path_set = set(path)
    if any(set(leaves[v]) != core[v] - path_set for v in path):
        raise ValueError("actual leaf assignments disagree with template")
    raw_ranks = {}
    low, high, active_low = 0, sum(lengths), True
    for index, vertex in enumerate(path):
        raw_ranks[vertex] = low if active_low else high
        for leaf in leaves[vertex]:
            raw_ranks[leaf] = high if active_low else low
            if active_low:
                high -= 1
            else:
                low += 1
        if index < len(path) - 1:
            if active_low:
                low += 1
            else:
                high -= 1
            active_low = not active_low
    if (set(raw_ranks) != set(core)
            or any(raw_ranks[v] != _unpack(form, lengths)
                   for v, form in witness["host_ranks"].items())):
        raise ValueError("expanded and compressed rank inventories differ")
    gap_values = tuple(_unpack(form, lengths) for form in witness["gap_forms"])
    actual_holes = sorted(g for g, width in zip(gap_values, witness["widths"])
                          for _ in range(width))
    labels = {v: rank + sum(g <= rank for g in actual_holes)
              for v, rank in raw_ranks.items()}
    taken = Counter()
    for a, (g, host) in enumerate(zip(actual_holes, witness["colors"]), 1):
        taken[host] += 1
        labels[_pendant(host, taken[host])] = g - 1 + a
    tail = sum(lengths) + len(actual_holes)
    for step in range(1, witness["exterior"] + 1):
        taken[start] += 1
        labels[_pendant(start, taken[start])] = tail + step
    if taken != Counter(quota):
        raise ValueError("wrong named host quotas")
    if set(labels) != set(graph["vertices"]) or set(labels.values()) != set(range(len(labels))):
        raise ValueError("wrong literal label inventory")
    if {abs(labels[u] - labels[v]) for u, v in graph["edges"]} != set(range(1, len(labels))):
        raise ValueError("wrong literal difference inventory")
    reverse = {"vertices": [f"rev:{v}" for v in graph["vertices"]],
               "edges": [[f"rev:{u}", f"rev:{v}"] for u, v in graph["edges"]]}
    return {"graph": graph, "labels": labels,
            "reversal": {"graph": reverse, "labels": {f"rev:{v}": label
                                                     for v, label in labels.items()}}}
