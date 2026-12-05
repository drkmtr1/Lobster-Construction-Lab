"""Independently expand and check retained D362 affine layouts."""

from lcl.verify import verify_certificate


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _edge_set(edges):
    return {frozenset((u, v)) for u, v in edges}


def _support_checks(case, ranks):
    nodes = set(case["nodes"])
    neighbors = {v: set() for v in nodes}
    _require(len(nodes) == len(case["nodes"]), "duplicate original name")
    for u, v in case["edges"]:
        _require(u in nodes and v in nodes and u != v and v not in neighbors[u],
                 "invalid minimum-support incidence")
        neighbors[u].add(v)
        neighbors[v].add(u)
    core = {v for v in nodes if len(neighbors[v]) > 1}
    _require(core == set(case["core"]) == set(ranks)
             and len(core) == len(case["core"]) == len(ranks) and len(core) >= 2,
             "rank order does not cover the actual core once")
    core_edges = _edge_set((u, v) for u, v in case["edges"] if u in core and v in core)
    _require(core_edges == _edge_set(case["core_edges"])
             and len(core_edges) == len(case["core_edges"]) == len(core) - 1,
             "declared core edges differ from actual core edges")
    hosts = {v for v in core if neighbors[v] - core}
    _require(hosts == set(case["hosts"]) and len(hosts) == len(case["hosts"])
             and all(len(neighbors[v] - core) == 1 for v in hosts)
             and all(len(neighbors[v] & core) != 1 or v in hosts for v in core),
             "invalid minimum positive support")
    return core


def _check_path(path, k, p):
    _require(len(path) == k + p - 1, "wrong number of path cells")
    _require(all(len(cell) == 2 and all(type(i) is int for i in cell) for cell in path),
             "invalid cell coordinates")
    _require(tuple(path[0]) == (1, 0) and tuple(path[-1]) == (k, p - 1),
             "incorrect path endpoints")
    _require(all((b[0] - a[0], b[1] - a[1]) in ((1, 0), (0, 1))
                 for a, b in zip(path, path[1:])), "nonunit path step")


def _chamber(case, owners, base, rays):
    hosts = set(case["hosts"])
    _require(len(rays) == len(hosts), "wrong number of layer vectors")
    for vector in (base, *rays):
        _require(len(vector) == len(owners)
                 and all(type(x) is int and x in (0, 1) for x in vector),
                 "non-unit run coefficient")
    occupied = [host for host, bit in zip(owners, base, strict=True) if bit]
    _require(set(occupied) == hosts and len(occupied) == len(hosts),
             "base must contain one unit per actual host")
    chamber = []
    seen = set()
    for i, ray in enumerate(rays, 1):
        current = {host for host, bit in zip(owners, ray, strict=True) if bit}
        _require(sum(ray) == len(current) == i and seen < current,
                 "ray must assign exactly one unit to each host in its prefix")
        chamber.append(next(iter(current - seen)))
        seen = current
    matching = [i for i, order in enumerate(case["chambers"]) if list(order) == chamber]
    _require(len(matching) == 1, "inferred quota order is unregistered or ambiguous")
    return chamber, matching[0]


def _evaluate(case, core, ranks, host_order, path, widths, weight_order, row):
    nodes, edges = row["nodes"], row["edges"]
    graph = {"vertices": nodes, "edges": edges}
    _require(len(nodes) <= 20 and len(nodes) == len(set(nodes)), "bad literal witness order")
    _require(set(case["nodes"]) <= set(nodes) and _edge_set(case["edges"]) <= _edge_set(edges),
             "frozen parameter graph changed the minimum-support original")
    if not any(row["parameters"]):
        _require(set(case["nodes"]) == set(nodes) and _edge_set(case["edges"]) == _edge_set(edges),
                 "zero-parameter graph differs from issued base")
    _require(_edge_set((u, v) for u, v in edges if u in core and v in core)
             == _edge_set(case["core_edges"]), "frozen parameter graph changed the core")
    pools = {v: [] for v in host_order}
    for u, v in edges:
        if u in core and v in core:
            continue
        if v in core:
            u, v = v, u
        _require(u in pools and v not in core, "unexpected parameter pendant incidence")
        pools[u].append(v)
    for pool in pools.values():
        pool.sort()

    labels = {}
    run_slots = []
    owners_at_labels = []
    host_cursor = dict.fromkeys(host_order, 0)
    cell = 0
    for gap, vertex in enumerate(ranks, 1):
        labels[vertex] = len(labels)
        while cell < len(path) and path[cell][0] == gap:
            owner = host_order[path[cell][1]]
            width = widths[cell]
            start = len(labels)
            stop = host_cursor[owner] + width
            names = pools[owner][host_cursor[owner]:stop]
            _require(len(names) == width, "insufficient frozen actual names at run owner")
            run_slots.append((owner, start, names))
            host_cursor[owner] = stop
            for name in names:
                _require(name not in labels, "name expanded twice")
                labels[name] = len(labels)
                owners_at_labels.append(owner)
            cell += 1
    _require(cell == len(path) and set(labels) == set(nodes)
             and all(host_cursor[v] == len(pools[v]) for v in host_order),
             "unexhausted literal names or slots")
    _require(owners_at_labels == [v for v in host_order for _ in pools[v]],
             "expanded host order is not extremal")

    minima = []
    lengths = []
    for u, v in case["core_edges"]:
        minima.append(abs(labels[u] - labels[v]))
        lengths.append(1)
    for owner, start, names in run_slots:
        literal = sorted(abs(labels[owner] - labels[name]) for name in names)
        if literal:
            minimum = literal[0]
            _require(literal == list(range(minimum, minimum + len(names))),
                     "nonconsecutive literal run weights")
        else:
            # The virtual run lies between start - 1 and start. The nearer
            # boundary is the formal closest endpoint, even at width zero.
            parent = labels[owner]
            minimum = start - parent if parent < start else parent - (start - 1)
        minima.append(minimum)
        lengths.append(len(names))

    cursor = 1
    for edge in weight_order:
        _require(minima[edge] == cursor, "ordered literal or formal minimum mismatch")
        cursor += lengths[edge]
    _require(cursor == len(nodes), "ordered blocks fail to exhaust literal weights")

    reversal = row["reversal"]
    _require(set(reversal) == set(nodes) and len(set(reversal.values())) == len(nodes)
             and set(reversal.values()) == set(row["reversed_nodes"])
             and all(reversal[v] == case["reversal"][v] for v in case["nodes"])
             and _edge_set((reversal[u], reversal[v]) for u, v in edges)
             == _edge_set(row["reversed_edges"]), "bad frozen reversal transport")
    reverse_graph = {"vertices": row["reversed_nodes"], "edges": row["reversed_edges"]}
    reverse_labels = {reversal[v]: label for v, label in labels.items()}
    checks = {"parameters": row["parameters"]}
    for key, operand, assignment in (("original", graph, labels),
                                    ("reversal", reverse_graph, reverse_labels)):
        report = verify_certificate(operand, assignment, row[key + "_digest"])
        _require(report["valid"], f"{key} rejects literal assignment: {report['errors']}")
        checks[key] = {"graph_digest": report["graph_digest"], "labels": assignment,
                       "edge_differences": report["edge_differences"]}
    return ([minima[i] for i in weight_order], [lengths[i] for i in weight_order], checks)


def verify(case, ranks, orientation, path, base, rays, weight_order):
    """Bind an affine certificate to previously frozen named originals."""
    core = _support_checks(case, ranks)
    _require(orientation in ("up", "down"), "unknown extremal orientation")
    rank_order = list(ranks) if orientation == "up" else list(reversed(ranks))
    host_order = [v for v in rank_order if v in case["hosts"]]
    p = len(host_order)
    _require(p >= 2, "nontrivial retained core must have two supported leaves")
    _check_path(path, len(core), p)
    owners = [host_order[t] for _, t in path]
    chamber, chamber_index = _chamber(case, owners, base, rays)
    k_edges = len(case["core_edges"])
    actual = set(range(k_edges))
    actual.update(k_edges + i for i in range(len(path))
                  if base[i] or any(ray[i] for ray in rays))
    _require(all(type(i) is int for i in weight_order)
             and set(weight_order) == actual and len(weight_order) == len(actual),
             "weight order omits or duplicates an active edge object")

    controls = case["verification"][chamber_index]
    expected = [[0] * p] + [[int(i == j) for i in range(p)] for j in range(p)] + [[1] * p]
    _require([row["parameters"] for row in controls] == expected,
             "incorrect frozen zero/unit/ones menu")
    observations = []
    for parameters, row in zip(expected, controls, strict=True):
        widths = [value + sum(ray[i] * t for ray, t in zip(rays, parameters, strict=True))
                  for i, value in enumerate(base)]
        observations.append(_evaluate(case, core, ranks, host_order, path,
                                      widths, weight_order, row))

    coefficients = []
    for column in (0, 1):
        baseline = observations[0][column]
        vectors = [[value] + [row[column][i] - value for row in observations[1:-1]]
                   for i, value in enumerate(baseline)]
        _require([sum(vector) for vector in vectors] == observations[-1][column],
                 "all-ones observations disagree with affine coefficients")
        coefficients.append(vectors)
    starts, lengths = coefficients
    cursor = [1] + [0] * p
    for start, length in zip(starts, lengths, strict=True):
        _require(start == cursor, "literal affine starts and cumulative length disagree")
        cursor = [a + b for a, b in zip(cursor, length, strict=True)]
    _require(cursor == [len(case["nodes"]), *range(1, p + 1)], "affine terminal mismatch")
    return {"chamber": chamber, "starts": starts, "lengths": lengths,
            "checks": [row[-1] for row in observations]}
