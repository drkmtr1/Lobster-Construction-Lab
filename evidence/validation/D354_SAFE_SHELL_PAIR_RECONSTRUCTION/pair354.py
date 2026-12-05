"""Exact reconstruction for a supplied safe shell and fixed circular source.

No routine here searches for source ranks or for a shell. The caller must bind
the original and contraction independently and establish a graceful source cut.
"""

from collections import deque


def _charge(meter, count):
    if meter is not None:
        meter("events", count)


def _edge(u, v):
    return (u, v) if u < v else (v, u)


def _named_graph(graph, meter):
    vertices = graph["vertices"]
    if not isinstance(vertices, (list, tuple)) or not vertices:
        raise ValueError("expected a nonempty sequence of vertex names")
    _charge(meter, 10 * len(vertices))
    if any(type(v) is not str or not v for v in vertices):
        raise ValueError("invalid vertex name")
    names = set(vertices)
    if len(names) != len(vertices):
        raise ValueError("duplicate vertex name")
    edges = set()
    for pair in graph["edges"]:
        _charge(meter, 14)
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("invalid physical edge")
        u, v = pair
        if type(u) is not str or type(v) is not str or u == v or u not in names or v not in names:
            raise ValueError("invalid physical incidence")
        edge = _edge(u, v)
        if edge in edges:
            raise ValueError("duplicate physical incidence")
        edges.add(edge)
    if len(edges) != len(names) - 1:
        raise ValueError("incorrect named tree order")
    _charge(meter, 10 + 8 * len(edges) ** 2)
    return names, tuple(sorted(edges))


def _root_tree(root, edges, meter):
    adjacency = {root: []}
    for index, (u, v) in enumerate(edges):
        _charge(meter, 12)
        adjacency.setdefault(u, []).append((v, index))
        adjacency.setdefault(v, []).append((u, index))
    _charge(meter, 10 * len(edges) + len(edges) ** 2)
    for neighbors in adjacency.values():
        neighbors.sort()
    order = [root]
    path = {root: 0}
    component = {root: 0}
    component_count = 0
    for u in order:
        _charge(meter, 4)
        for v, index in adjacency[u]:
            _charge(meter, 12)
            if v in path:
                continue
            if u == root:
                component_count += 1
                component[v] = component_count
            else:
                component[v] = component[u]
            path[v] = path[u] ^ (1 << index)
            order.append(v)
    if len(order) != len(edges) + 1:
        raise ValueError("disconnected quotient")
    return path, component, component_count


def _bind(original, quotient, shell_map, meter):
    pattern, fixed = shell_map
    original_names, original_edges = _named_graph(original, meter)
    quotient_names, quotient_edges = _named_graph(quotient, meter)
    root = quotient["root"]
    m = len(original_edges)
    q = len(quotient_edges)
    if pattern not in ("A", "B") or m < 5 or q != m - 3:
        raise ValueError("expected a normalized A/B shell of a tree with at least five edges")
    if not isinstance(fixed, dict) or len(fixed) != 4 or not set(fixed) <= original_names:
        raise ValueError("invalid named shell labels")
    if any(type(x) is not int for x in fixed.values()):
        raise ValueError("shell labels must be integers")
    path = (m, 0, m - 1, 1)
    inside = ((0, m), (0, m - 1), (0, m - 2)) if pattern == "A" else tuple(zip(path, path[1:]))
    if set(fixed.values()) != {x for pair in inside for x in pair}:
        raise ValueError("incorrect shell label inventory")
    names_by_label = {value: name for name, value in fixed.items()}
    expected_inside = {_edge(names_by_label[x], names_by_label[y]) for x, y in inside}
    outside_names = original_names - set(fixed)
    if root in original_names or quotient_names != outside_names | {root}:
        raise ValueError("quotient root or outside names differ from the named contraction")
    actual_inside = set()
    expected_edges = set()
    expected_attachments = set()
    for u, v in original_edges:
        _charge(meter, 18)
        if u in fixed and v in fixed:
            actual_inside.add((u, v))
        elif u in fixed or v in fixed:
            host, neighbor = (u, v) if u in fixed else (v, u)
            expected_attachments.add((host, neighbor))
            expected_edges.add(_edge(root, neighbor))
        else:
            expected_edges.add((u, v))
    if actual_inside != expected_inside or expected_edges != set(quotient_edges):
        raise ValueError("physical shell or contracted incidences do not match")
    attachments = []
    for pair in quotient["attachments"]:
        _charge(meter, 12)
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                or any(type(v) is not str for v in pair)):
            raise ValueError("invalid inverse attachment")
        attachments.append(tuple(pair))
    if len(attachments) != len(expected_attachments) or set(attachments) != expected_attachments:
        raise ValueError("inverse shell attachment does not match its actual host")
    if len({neighbor for _, neighbor in attachments}) != len(attachments):
        raise ValueError("multiple original attachment objects collapse to one quotient edge")
    rooted = _root_tree(root, quotient_edges, meter)
    low, high = (0, m - 2) if pattern == "A" else (1, m - 1)
    ports = {}
    for host, neighbor in attachments:
        _charge(meter, 6)
        label = fixed[host]
        if label != low and label != high:
            return None, original_edges, quotient_edges, rooted
        ports[neighbor] = int(label == high)
    return ports, original_edges, quotient_edges, rooted


def safe_ports(original, quotient, shell_map, meter=None):
    """Map root neighbors to their actual lower (0) or upper (1) port.

    The quotient attachment log consists of ordered (original host, outside
    neighbor) pairs. Return None for a literal A/B shell with an unsafe port.
    Invalid named inputs or inverse attachments raise ValueError.
    """
    ports, _, _, _ = _bind(original, quotient, shell_map, meter)
    return ports


def _classes(ranks, edges, size, meter):
    owners = [None] * size
    _charge(meter, 14 * size)
    if (not isinstance(ranks, dict) or len(ranks) != size
            or any(type(x) is not int or x < 0 or x >= size for x in ranks.values())):
        raise ValueError("invalid quotient ranks")
    for name, rank in ranks.items():
        _charge(meter, 5)
        if owners[rank] is not None:
            raise ValueError("duplicate quotient rank")
        owners[rank] = name
    groups = [[] for _ in range(size // 2 + 1)]
    for index, (u, v) in enumerate(edges):
        _charge(meter, 12)
        d = abs(ranks[u] - ranks[v])
        k = min(d, size - d)
        groups[k].append((index, int(d != k)))
    for k in range(1, len(groups)):
        _charge(meter, 5)
        if len(groups[k]) != (1 if 2 * k == size else 2):
            raise ValueError("incompatible complementary source classes")
    return owners, groups


def _literal(original_edges, shell_map, ranks, root, vertex_bits, meter):
    pattern, fixed = shell_map
    size = len(ranks)
    labels = dict(fixed)
    _charge(meter, 10)
    for vertex, rank in ranks.items():
        _charge(meter, 9)
        if vertex != root:
            labels[vertex] = (size - rank if vertex_bits.get(vertex, 0) else rank) + int(pattern == "B")
    m = len(original_edges)
    _charge(meter, 12 * (m + 1))
    if set(labels.values()) != set(range(m + 1)):
        return None
    differences = set()
    for u, v in original_edges:
        _charge(meter, 6)
        differences.add(abs(labels[u] - labels[v]))
    return labels if len(differences) == m else None


def _outcome(labels, certificate):
    return {"labels": labels, "certificate": certificate}


def _component_plan(size, root, quotient_edges, ports, owners, groups, component, count, meter):
    constraints = []
    for k in range(1, (size + 1) // 2):
        _charge(meter, 7)
        constraints.append((component[owners[k]], component[owners[size - k]], 0))

    def edge_expr(index):
        u, v = quotient_edges[index]
        if root not in (u, v):
            return 0, 0
        neighbor = v if u == root else u
        return component[neighbor], ports[neighbor]

    for group in groups:
        _charge(meter, 6)
        if len(group) == 2:
            (e, b_e), (f, b_f) = group
            x, p_e = edge_expr(e)
            y, p_f = edge_expr(f)
            constraints.append((x, y, 1 ^ b_e ^ b_f ^ p_e ^ p_f))
    adjacency = [[] for _ in range(count + 1)]
    for u, v, rhs in constraints:
        _charge(meter, 8)
        adjacency[u].append((v, rhs))
        adjacency[v].append((u, rhs))
    bits = [None] * (count + 1)
    for anchor in range(count + 1):
        _charge(meter, 4)
        if bits[anchor] is not None:
            continue
        # The real constant node is first, so its signed component uses 0.
        bits[anchor] = 0
        pending = [anchor]
        for u in pending:
            _charge(meter, 4)
            for v, rhs in adjacency[u]:
                _charge(meter, 8)
                expected = bits[u] ^ rhs
                if bits[v] is None:
                    bits[v] = expected
                    pending.append(v)
                elif bits[v] != expected:
                    return None, {"reason": "inconsistent_component_equations",
                                  "component": component, "equations": constraints,
                                  "contradictory_adjacency": (u, v, rhs)}
    certificate = {"component": component, "equations": constraints, "component_bits": bits}
    return {v: bits[node] for v, node in component.items()}, certificate


def _options(root, ranks, edges, ports, meter):
    size = len(ranks)
    options = []
    for e in edges:
        _charge(meter, 15)
        u, v = e
        if root in e:
            neighbor = v if u == root else u
            d = ranks[neighbor]
            d0, d1 = (size - d, d) if ports[neighbor] else (d, size - d)
        else:
            d0 = abs(ranks[u] - ranks[v])
            d1 = abs(size - ranks[u] - ranks[v])
        options.append((d0, d1))
    return options


def _relaxed(options, meter):
    q = len(options)
    incidence = [[] for _ in range(q + 1)]
    degree = [0] * (q + 1)
    endpoints = []
    for index, (a, b) in enumerate(options):
        _charge(meter, 16)
        second = b if b else a
        endpoints.append((a, second))
        incidence[a].append(index)
        degree[a] += 1
        degree[second] += 1
        if a != second:
            incidence[second].append(index)

    # An actual edge object is counted once, including at a loop or parallel cycle.
    seen = set()
    for start in range(1, q + 1):
        _charge(meter, 4)
        if start in seen:
            continue
        seen.add(start)
        weights = [start]
        edges = set()
        for weight in weights:
            _charge(meter, 3)
            for index in incidence[weight]:
                _charge(meter, 10)
                edges.add(index)
                a, b = endpoints[index]
                mate = b if a == weight else a
                if mate not in seen:
                    seen.add(mate)
                    weights.append(mate)
        if len(weights) != len(edges):
            _charge(meter, 8 * q ** 2)
            return None, None, {"reason": "unbalanced_option_component",
                                "weights": sorted(weights), "edge_objects": sorted(edges)}

    alive = [True] * q
    leaves = deque(i for i in range(1, q + 1) if degree[i] == 1)
    t0 = 0
    _charge(meter, 5 * q)
    while leaves:
        weight = leaves.popleft()
        _charge(meter, 5)
        if degree[weight] != 1:
            continue
        for index in incidence[weight]:
            _charge(meter, 4)
            if alive[index]:
                break
        else:
            raise RuntimeError("option degree and incidence disagree")
        a, b = endpoints[index]
        if a == b:
            raise RuntimeError("loop at a leaf of the option multigraph")
        alive[index] = False
        if b == weight:
            t0 |= 1 << index
        mate = b if a == weight else a
        degree[weight] -= 1
        degree[mate] -= 1
        if degree[mate] == 1:
            leaves.append(mate)

    cycles = []
    for index, (a, b) in enumerate(endpoints):
        _charge(meter, 7)
        if not alive[index]:
            continue
        if a == b:
            alive[index] = False
            if options[index][1] != 0:
                # Neutral loop: same weight either way, independent switch bit.
                cycles.append(1 << index)
            continue
        start = a
        weight = start
        edge = index
        cycle = 0
        while True:
            _charge(meter, 13)
            x, y = endpoints[edge]
            target = y if weight == x else x
            if target == y:
                t0 |= 1 << edge
            alive[edge] = False
            cycle |= 1 << edge
            if target == start:
                break
            weight = target
            for edge in incidence[target]:
                _charge(meter, 4)
                if alive[edge]:
                    break
            else:
                raise RuntimeError("remaining option edges do not close a cycle")
        cycles.append(cycle)
    return t0, cycles, None


def _parity(bits):
    return bits.bit_count() & 1


def _solve_binary(rows, meter):
    pivots = {}
    for i, (mask, rhs) in enumerate(rows):
        _charge(meter, 7)
        combination = 1 << i
        while mask:
            _charge(meter, 8)
            left = mask & -mask
            if left not in pivots:
                pivots[left] = mask, rhs, combination
                break
            old, old_rhs, old_combination = pivots[left]
            mask ^= old
            rhs ^= old_rhs
            combination ^= old_combination
        else:
            if rhs:
                return None, combination
    _charge(meter, 6 * len(pivots) ** 2)
    output = 0
    for left in sorted(pivots, reverse=True):
        _charge(meter, 9)
        mask, rhs, _ = pivots[left]
        if _parity(mask & output) ^ rhs:
            output |= left
    return output, None


def _pair_plan(root, ranks, quotient_edges, ports, physical_path, owners, meter):
    size = len(ranks)
    options = _options(root, ranks, quotient_edges, ports, meter)
    t0, cycles, obstruction = _relaxed(options, meter)
    certificate = {"quotient_edges": quotient_edges, "options": options}
    if obstruction is not None:
        return None, certificate | obstruction

    paths = []
    for k in range(1, (size + 1) // 2):
        _charge(meter, 7)
        paths.append(physical_path[owners[k]] ^ physical_path[owners[size - k]])
    if size % 2 == 0:
        # Root is fixed at bit zero, as is the actual midpoint.
        paths.append(physical_path[owners[size // 2]])
    rows = []
    for path in paths:
        _charge(meter, 5)
        mask = 0
        for index, cycle in enumerate(cycles):
            _charge(meter, 5)
            mask |= _parity(path & cycle) << index
        rows.append((mask, _parity(path & t0)))
    y, contradiction = _solve_binary(rows, meter)
    certificate.update(t0=t0, cycle_basis=cycles, path_constraints=paths, binary_rows=rows)
    if y is None:
        return None, certificate | {"reason": "inconsistent_physical_switches",
                                    "contradictory_row_combination": contradiction}
    t = t0
    for index, cycle in enumerate(cycles):
        _charge(meter, 5)
        if y & (1 << index):
            t ^= cycle
    bits = {}
    for vertex, path in physical_path.items():
        _charge(meter, 6)
        bits[vertex] = _parity(path & t)
    return bits, certificate | {"cycle_choice": y, "switch_mask": t}


def solve(original, quotient, shell_map, ranks, meter=None, *, pair_only=False):
    """Return exact per-level labels and certificates for this safe shell/source.

    R_s fixes all ranks, C reflects selected quotient components, and P swaps
    arbitrary complementary rank owners. Pair-only mode omits the first two
    predicates, for already admitted continuation. Edge masks use the sorted
    named quotient edge order. A zero second option means a forced old weight.
    """
    ports, original_edges, quotient_edges, rooted = _bind(original, quotient, shell_map, meter)
    if ports is None:
        raise ValueError("unsafe shell attachment")
    root = quotient["root"]
    if (not isinstance(ranks, dict) or set(ranks) != set(quotient["vertices"])
            or type(ranks[root]) is not int or ranks[root] != 0):
        raise ValueError("invalid root-normalized ranks")
    size = len(quotient_edges) + 1
    owners, groups = _classes(ranks, quotient_edges, size, meter)
    paths, components, component_count = rooted
    result = {}
    if not pair_only:
        plain = _literal(original_edges, shell_map, ranks, root, {}, meter)
        result["R_s"] = _outcome(plain, {"reason": "literal" if plain is not None else "missing_residual_weight"})
        bits, certificate = _component_plan(size, root, quotient_edges, ports, owners, groups,
                                            components, component_count, meter)
        labels = None
        if bits is not None:
            labels = _literal(original_edges, shell_map, ranks, root, bits, meter)
            if labels is None:
                raise RuntimeError("C equations produced an invalid literal witness")
            certificate["vertex_bits"] = bits
        result["C"] = _outcome(labels, certificate)
        if plain is not None and labels is None:
            raise RuntimeError("fixed-rank positive excluded from component reflection")

    bits, certificate = _pair_plan(root, ranks, quotient_edges, ports, paths, owners, meter)
    labels = None
    if bits is not None:
        labels = _literal(original_edges, shell_map, ranks, root, bits, meter)
        if labels is None:
            raise RuntimeError("P affine system produced an invalid literal witness")
        certificate["vertex_bits"] = bits
    result["P"] = _outcome(labels, certificate)
    if not pair_only and result["C"]["labels"] is not None and labels is None:
        raise RuntimeError("component reflection positive excluded from pair reflection")
    return result
