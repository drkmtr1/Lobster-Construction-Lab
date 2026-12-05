"""Named top-spectrum shells, exact circular cuts, and guarded Discovery."""

from itertools import permutations


class SearchLimit(RuntimeError):
    """An enforced limit, with the scope whose remaining work must stop."""

    def __init__(self, scope, reason):
        if scope not in {"Q", "R", "U", "job"}:
            raise ValueError("invalid limit scope")
        super().__init__(reason)
        self.scope = scope


def _charge(meter, events):
    if meter is not None:
        meter("events", events)


def _attempt(meter):
    if meter is not None:
        meter("attempts", 1)


def _tree(graph, meter=None):
    vertices = graph["vertices"]
    edges = graph["edges"]
    if not vertices or any(type(v) is not str or not v for v in vertices):
        raise ValueError("invalid vertex names")
    adjacency = {v: set() for v in vertices}
    _charge(meter, 8 * len(vertices))
    if len(adjacency) != len(vertices) or len(edges) != len(vertices) - 1:
        raise ValueError("invalid named tree order")
    canonical = []
    for pair in edges:
        _charge(meter, 14)
        if len(pair) != 2:
            raise ValueError("malformed incidence")
        u, v = pair
        if u == v or u not in adjacency or v not in adjacency or v in adjacency[u]:
            raise ValueError("invalid or repeated incidence")
        adjacency[u].add(v)
        adjacency[v].add(u)
        canonical.append(tuple(sorted((u, v))))
    pending = [vertices[0]]
    seen = {vertices[0]}
    for u in pending:
        for v in adjacency[u]:
            _charge(meter, 4)
            if v not in seen:
                seen.add(v)
                pending.append(v)
    if len(seen) != len(vertices):
        raise ValueError("tree is disconnected")
    return tuple(sorted(vertices)), tuple(sorted(canonical)), adjacency


def _edge(u, v):
    return (u, v) if u < v else (v, u)


def shells(graph, meter=None):
    """List every named connected three-edge subtree in canonical order."""
    vertices, edges, adjacency = _tree(graph, meter)
    result = []
    for u in vertices:
        neighbors = sorted(adjacency[u])
        _charge(meter, 5 + len(neighbors) ** 2)
        for i, a in enumerate(neighbors):
            for j in range(i + 1, len(neighbors)):
                b = neighbors[j]
                for k in range(j + 1, len(neighbors)):
                    _charge(meter, 16)
                    c = neighbors[k]
                    result.append(tuple(sorted((_edge(u, a), _edge(u, b), _edge(u, c)))))
    for u, v in edges:
        for a in sorted(adjacency[u] - {v}):
            for b in sorted(adjacency[v] - {u}):
                _charge(meter, 16)
                result.append(tuple(sorted((_edge(u, a), (u, v), _edge(v, b)))))
    _charge(meter, 2 + len(result) ** 2)
    return tuple(sorted(result))


def shell_assignments(shell, m, meter=None):
    """Return every normalized literal A/B/C assignment for the supplied H."""
    names = sorted({v for edge in shell for v in edge})
    _charge(meter, 20)
    if len(names) != 4 or len(shell) != 3 or m < 5:
        raise ValueError("a normalized shell needs three edges and m at least five")
    local = {v: set() for v in names}
    for u, v in shell:
        local[u].add(v)
        local[v].add(u)
    middle = [v for v in names if len(local[v]) == 3]
    if middle:
        u = middle[0]
        for ordered in permutations(v for v in names if v != u):
            _charge(meter, 15)
            yield "A", {u: 0, **dict(zip(ordered, (m, m - 1, m - 2), strict=True))}
    else:
        endpoints = [v for v in names if len(local[v]) == 1]
        if len(endpoints) != 2 or any(len(local[v]) not in (1, 2) for v in names):
            raise ValueError("shell is neither a star nor a path")
        for start in endpoints:
            path = [start]
            while len(path) < 4:
                nxt = local[path[-1]].difference(path)
                if len(nxt) != 1:
                    raise ValueError("disconnected shell path")
                path.append(next(iter(nxt)))
            for kind, values in (("B", (m, 0, m - 1, 1)), ("C", (m - 1, 0, m, 2))):
                _charge(meter, 20)
                yield kind, dict(zip(path, values, strict=True))


def quotient(graph, shell, meter=None):
    """Contract H and retain each original incident endpoint in an inverse log."""
    vertices, edges, _ = _tree(graph, meter)
    shell = tuple(_edge(*pair) for pair in shell)
    names = {v for edge in shell for v in edge}
    inside = set(shell)
    if len(names) != 4 or len(inside) != 3 or not inside <= set(edges):
        raise ValueError("shell does not bind three actual edges")
    # Three distinct edges on four vertices in a tree are connected.
    root = "contracted:H"
    while root in vertices:
        _charge(meter, 2)
        root += "@"
    q_edges, attachments = [], []
    q_vertices = [root, *(v for v in graph["vertices"] if v not in names)]
    for u, v in edges:
        _charge(meter, 10)
        if (u, v) in inside:
            continue
        if u in names:
            attachments.append((u, v))
            q_edges.append(_edge(root, v))
        elif v in names:
            attachments.append((v, u))
            q_edges.append(_edge(u, root))
        else:
            q_edges.append((u, v))
    contracted = {"root": root, "vertices": q_vertices, "edges": sorted(q_edges),
                  "attachments": sorted(attachments), "shell": tuple(sorted(names))}
    if "spine" in graph:
        spine = []
        for v in graph["spine"]:
            _charge(meter, 6)
            u = root if v in names else v
            if not spine or spine[-1] != u:
                spine.append(u)
        if len(set(spine)) != len(spine):
            raise ValueError("invalid projected witnessing path")
        contracted["spine"] = spine
    _tree(contracted, meter)
    return contracted


def _mark_interval(events, low, high):
    if low < high:
        events[low] += 1
        events[high] -= 1


def circular_cuts(vertices, edges, ranks, meter=None):
    """All cuts whose rotated labels have the exact quotient spectrum."""
    n = len(vertices)
    _charge(meter, 9 * n)
    if (len(edges) != n - 1 or len(ranks) != n or set(ranks) != set(vertices)
            or any(type(value) is not int for value in ranks.values())
            or set(ranks.values()) != set(range(n))):
        raise ValueError("ranks must biject the supplied quotient to its alphabet")
    owners = [[] for _ in range(n // 2 + 1)]
    for u, v in edges:
        _charge(meter, 12)
        a, b = sorted((ranks[u], ranks[v]))
        d = b - a
        if not d:
            raise ValueError("invalid quotient incidence")
        rep = min(d, n - d)
        count = 1 if 2 * rep == n else 2
        owners[rep].append((a + 1, b + 1, int(d != rep)))
        if len(owners[rep]) > count:
            return ()
    events = [0] * (n + 1)
    for rep in range(1, len(owners)):
        _charge(meter, 8)
        if 2 * rep == n:
            if len(owners[rep]) != 1:
                return ()
            continue
        if len(owners[rep]) != 2:
            return ()
        a, b, x = owners[rep][0]
        c, d, y = owners[rep][1]
        required = 1 ^ x ^ y
        ends = sorted((0, a, b, c, d, n))
        for low, high in zip(ends, ends[1:]):
            _charge(meter, 12)
            flips = (a <= low < b) ^ (c <= low < d)
            if flips != required:
                _mark_interval(events, low, high)
    cuts = []
    illegal = 0
    for t in range(n):
        _charge(meter, 5)
        illegal += events[t]
        if illegal == 0:
            cuts.append(t)
    return tuple(cuts)


def check_labels(graph, labels, meter=None):
    """Pure literal check. The worker separately uses the retained checker."""
    vertices, edges = graph["vertices"], graph["edges"]
    n = len(vertices)
    _charge(meter, 10 * n)
    if (set(labels) != set(vertices)
            or any(type(value) is not int for value in labels.values())
            or set(labels.values()) != set(range(n))):
        return False
    seen = set()
    for u, v in edges:
        _charge(meter, 6)
        d = abs(labels[u] - labels[v])
        if d in seen:
            return False
        seen.add(d)
    return seen == set(range(1, n))


def lift(graph, shell_map, ranks, meter=None):
    """Evaluate a specified shell map on a supplied outside-rank bijection."""
    kind, fixed = shell_map
    if kind not in {"A", "B", "C"}:
        raise ValueError("unregistered shell pattern")
    vertices = graph["vertices"]
    outside = [v for v in vertices if v not in fixed]
    m = len(graph["edges"])
    paths = {"A": ((0, m), (0, m - 1), (0, m - 2)),
             "B": ((m, 0), (0, m - 1), (m - 1, 1)),
             "C": ((m - 1, 0), (0, m), (m, 2))}
    _charge(meter, 12 * len(vertices))
    if (m < 5 or len(fixed) != 4 or not set(fixed) <= set(vertices)
            or any(type(value) is not int for value in fixed.values())
            or set(outside) != set(ranks)
            or any(type(g) is not int for g in ranks.values())
            or set(ranks.values()) != set(range(1, len(outside) + 1))):
        raise ValueError("outside ranks or shell names do not match the original")
    owner = {value: v for v, value in fixed.items()}
    edge_set = {_edge(u, v) for u, v in graph["edges"]}
    _charge(meter, 5 * m + 20)
    if any(a not in owner or b not in owner or _edge(owner[a], owner[b]) not in edge_set
           for a, b in paths[kind]):
        raise ValueError("shell map does not bind its required named top incidences")
    labels = dict(fixed)
    for v, g in ranks.items():
        _charge(meter, 5)
        labels[v] = g + int(kind == "B" or (kind == "C" and g > 1))
    return labels if check_labels(graph, labels, meter) else None


def run_search(graph, release, meter, on_record):
    """Admitted exact search. No candidate generator exists outside this gate."""
    from guard353 import admit_search, registry

    mode = admit_search(graph, release)
    if mode not in {"science", "fixture"}:
        raise PermissionError("unrecognized executed admission")
    vertices, edges, adjacency = _tree(graph, meter)
    if mode == "fixture" and len(vertices) > 3:
        raise PermissionError("fixture candidate search is limited to order at most three")
    if mode == "science" and not 7 <= len(vertices) <= 14:
        raise PermissionError("scientific original order is outside the registered envelope")

    def bfs(root, adj):
        order = [root]
        parents = {root: None}
        for v in order:
            _charge(meter, 4 + len(adj[v]) ** 2)
            for u in sorted(adj[v]):
                _charge(meter, 4)
                if u not in parents:
                    parents[u] = v
                    order.append(u)
        return order, parents

    def result(status, witness=None):
        obj = {"status": status, "evidence_level": "PROVISIONAL"}
        if witness is not None:
            obj["witness"] = witness
        return obj

    def ordinary():
        root = min(vertices, key=lambda v: (-len(adjacency[v]), v))
        order, parents = bfs(root, adjacency)
        labels = {}
        occupied = 0
        used = 0
        full = (1 << len(vertices)) - 1

        def visit(i):
            nonlocal occupied, used
            if i == len(order):
                return dict(labels)
            v = order[i]
            p = parents[v]
            choices = full ^ occupied
            while choices:
                _attempt(meter)
                _charge(meter, 20)
                bit = choices & -choices
                choices ^= bit
                value = bit.bit_length() - 1
                diff = 0 if p is None else 1 << abs(value - labels[p])
                if diff & used:
                    continue
                labels[v] = value
                occupied ^= bit
                used ^= diff
                output = visit(i + 1)
                if output is not None:
                    return output
                used ^= diff
                occupied ^= bit
                del labels[v]
            return None

        return visit(0)

    def search_ordinary():
        on_record({"kind": "stage_begin", "stage": "U"})
        try:
            labels = ordinary()
            if labels is None:
                outcome = result("NO_POSITIVE_RETAINED")
            else:
                if not check_labels(graph, labels, meter):
                    raise RuntimeError("invalid ordinary witness")
                outcome = result("POSITIVE", {"labels": labels})
                on_record({"kind": "positive", "level": "U", "witness": outcome["witness"]})
        except SearchLimit as exc:
            outcome = {**result("INCOMPLETE"), "limit": str(exc), "limit_scope": exc.scope}
        on_record({"kind": "stage_end", "stage": "U", **outcome})
        return outcome

    def source_scan(q, stats, consume):
        """Traverse solely Q, with the same candidate loop on tiny fixtures."""
        _, _, q_adj = _tree(q, meter)
        order, parents = bfs(q["root"], q_adj)
        n = len(order)
        counts = [0] * (n // 2 + 1)
        ranks = {q["root"]: 0}

        def prefix(i, unused):
            if i == n:
                stats["balanced_ranks"] += 1
                _charge(meter, 4)
                cuts = circular_cuts(order, q["edges"], ranks, meter)
                if not cuts:
                    stats["cut_free_ranks"] += 1
                    return False
                stats["circular_sources"] += 1
                t = cuts[0]
                graceful = {v: (g - t) % n for v, g in ranks.items()}
                if not check_labels(q, graceful, meter):
                    raise RuntimeError("circular selector yielded an invalid source")
                _charge(meter, 8 * n)
                return consume(ranks, cuts, graceful)
            v = order[i]
            p = parents[v]
            choices = unused
            while choices:
                _attempt(meter)
                _charge(meter, 24)
                bit = choices & -choices
                choices ^= bit
                value = bit.bit_length() - 1
                d = abs(value - ranks[p])
                rep = min(d, n - d)
                capacity = 1 if 2 * rep == n else 2
                if counts[rep] == capacity:
                    continue
                counts[rep] += 1
                ranks[v] = value
                stop = prefix(i + 1, unused ^ bit)
                del ranks[v]
                counts[rep] -= 1
                if stop:
                    return True
            return False

        return prefix(1, ((1 << n) - 1) ^ 1)

    def empty_stats():
        return {"balanced_ranks": 0, "cut_free_ranks": 0, "circular_sources": 0}

    if mode == "fixture":
        stats = empty_stats()
        source_scan(graph | {"root":vertices[0]}, stats, lambda *_: False)
        if stats["circular_sources"] != (2 if len(vertices)==3 else 1):
            raise ValueError("tiny circular source count")
        on_record({"kind":"tiny_quotient", **stats})
        return {"R0": result("NOT_APPLICABLE"), "R": result("NOT_APPLICABLE"),
                "U": search_ordinary()}

    witnesses = {"R0": None, "R": None}
    incomplete = False
    completed = False
    total_sources = 0
    on_record({"kind": "stage_begin", "stage": "R"})
    try:
        all_shells = shells(graph, meter)
        frozen = next(r for r in registry() if r["id"]==release["configuration"]["operand"])["shells"]
        if all_shells != tuple(tuple(map(tuple,row["edges"])) for row in frozen):
            raise ValueError("complete physical shell registry mismatch")
        if len(all_shells) > 32:
            raise RuntimeError("complete shell inventory exceeds the registered envelope")
        on_record({"kind": "shell_inventory", "stage": "R", "shell_count": len(all_shells)})
        for shell_id, shell in enumerate(all_shells, 1):
            q = quotient(graph, shell, meter)
            physical = frozen[shell_id-1]
            expected_edges = set(map(tuple,physical["quotient"]["edges"]))
            expected_attachments = {(row["host"],next(v for v in row["original"] if v!=row["host"]))
                                    for row in physical["inverse"] if row["host"] is not None}
            if (q["root"]!=physical["root"] or q["vertices"]!=physical["quotient"]["vertices"] or
                    set(q["edges"])!=expected_edges or set(q["attachments"])!=expected_attachments or
                    list(q["shell"])!=physical["names"]):
                raise ValueError("physical quotient/inverse attachment mismatch")
            assignments = tuple(shell_assignments(shell, len(edges), meter))
            if len(q["vertices"]) > 11:
                raise ValueError("quotient order scope")
            stats = empty_stats()
            stop = False
            local_status = "COMPLETE"
            limit = None

            def consume(ranks, cuts, graceful):
                t = cuts[0]
                outside = {v: rank for v, rank in ranks.items() if v != q["root"]}
                for shell_map in assignments:
                    labels = lift(graph, shell_map, outside, meter)
                    if labels is None:
                        continue
                    target = {"shell_id": shell_id, "shell": shell, "pattern": shell_map[0],
                              "shell_labels": shell_map[1], "quotient": q,
                              "ranks": dict(ranks), "valid_cuts": cuts, "cut": t,
                              "source_labels": graceful, "labels": labels}
                    if witnesses["R"] is None:
                        on_record({"kind": "positive", "level": "R", "witness": target})
                        witnesses["R"] = target
                    if t in (0, 1):
                        on_record({"kind": "positive", "level": "R0", "witness": target})
                        witnesses["R0"] = target
                        return True
                return False

            on_record({"kind": "quotient_begin", "stage": "R", "shell_id": shell_id,
                       "shell": shell, "quotient": q, "assignments": assignments})
            try:
                stop = source_scan(q, stats, consume)
                if stop:
                    local_status = "POSITIVE_STOP"
            except SearchLimit as exc:
                incomplete = True
                local_status = "INCOMPLETE"
                limit = exc
            total_sources += stats["circular_sources"]
            on_record({"kind": "quotient_end", "stage": "R", "shell_id": shell_id,
                       "status": local_status, **stats,
                       "limit": str(limit) if limit else None})
            if limit is not None and limit.scope != "Q":
                raise limit
            if stop:
                break
        else:
            completed = not incomplete
    except SearchLimit:
        incomplete = True
    outcomes = {}
    for level in ("R0", "R"):
        witness = witnesses[level]
        if witness is not None:
            outcomes[level] = result("POSITIVE", witness)
        else:
            outcomes[level] = result("NONFINDING" if completed else "INCOMPLETE")
    on_record({"kind": "stage_end", "stage": "R", "outcomes": outcomes,
               "searched_circular_sources": total_sources, "exhausted": completed})
    outcomes["U"] = (search_ordinary() if outcomes["R"]["status"] == "NONFINDING"
                     else result("UNVISITED"))
    return outcomes
