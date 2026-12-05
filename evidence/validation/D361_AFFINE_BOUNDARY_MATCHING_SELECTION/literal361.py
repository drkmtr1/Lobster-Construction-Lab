"""Independent fixed-frame G3 comparison on the actual named original."""

from fiber import require


def literal_extremes(row, h, meter):
    """Pair actual sorted holes with actual sorted host slots in each direction."""
    graph = row["original"]
    names, edges = graph["vertices"], graph["edges"]
    n = len(names)
    meter.tick("events", 1500 + 60*n*n + 50*len(edges))
    adjacency = {name: set() for name in names}
    require(len(adjacency) == n, "D361_LITERAL_DUPLICATE_NAME")
    for u, v in edges:
        require(u in adjacency and v in adjacency and u != v and v not in adjacency[u],
                "D361_LITERAL_BAD_EDGE")
        adjacency[u].add(v)
        adjacency[v].add(u)
    actual_core = {v for v, neighbors in adjacency.items() if len(neighbors) > 1}
    require(type(h) is dict and h.keys() == actual_core and
            all(type(x) is int and 0 <= x < n for x in h.values()) and len(set(h.values())) == len(h),
            "D361_LITERAL_INVALID_FIXED_CORE")
    pools = {v: sorted(adjacency[v] - actual_core) for v in actual_core}
    terminal_names = [w for pool in pools.values() for w in pool]
    require(len(set(terminal_names)) == len(terminal_names) and set(terminal_names) == set(names) - actual_core,
            "D361_LITERAL_INVALID_PHYSICAL_POOLS")
    holes = sorted(set(range(n)) - set(h.values()))
    desired = set(range(1, n))
    outcomes = []
    for descending in (False, True):
        host_order = sorted(actual_core, key=h.__getitem__, reverse=descending)
        slots = [leaf for host in host_order for leaf in pools[host]]
        labels = h | dict(zip(slots, holes, strict=True))
        outcomes.append(len(edges) == n - 1 and {abs(labels[u] - labels[v]) for u, v in edges} == desired)
    return tuple(outcomes)
