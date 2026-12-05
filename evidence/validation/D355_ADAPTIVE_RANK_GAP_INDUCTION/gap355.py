"""Guarded exact D355 traversal and indexed rank-gap insertion."""


def _edge(u, v):
    return (u, v) if u < v else (v, u)


def _named(graph, meter):
    names = graph["vertices"]
    raw_edges = graph["edges"]
    meter("events", 24 * len(names) + 24 * len(raw_edges) + 8 * len(names) ** 2 + 30)
    if (not isinstance(names, (list, tuple)) or not names
            or any(type(v) is not str or not v for v in names)):
        raise ValueError("invalid named vertices")
    if len(set(names)) != len(names) or len(raw_edges) != len(names) - 1:
        raise ValueError("invalid named tree order")
    neighbors = {v: set() for v in names}
    edges = set()
    for pair in raw_edges:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("invalid named edge")
        u, v = pair
        if type(u) is not str or type(v) is not str or u not in neighbors or v not in neighbors or u == v:
            raise ValueError("invalid named incidence")
        edge = _edge(u, v)
        if edge in edges:
            raise ValueError("duplicate named edge")
        neighbors[u].add(v)
        neighbors[v].add(u)
        edges.add(edge)
    seen = {names[0]}
    pending = [names[0]]
    for u in pending:
        for v in neighbors[u]:
            if v not in seen:
                pending.append(v)
                seen.add(v)
    if seen != set(names):
        raise ValueError("disconnected named tree")
    return tuple(sorted(names)), tuple(sorted(edges))


def _bind_deletion(graph, log, meter):
    names, edges = _named(graph, meter)
    kept, retained = _named(log["retained"], meter)
    raw = log["removed"]
    meter("events", 26 * len(names) + 26 * len(edges) + 30)
    if (not isinstance(raw, list) or len(raw) not in (1, 2)
            or any(type(v) is not str for v in raw) or len(set(raw)) != len(raw)):
        raise ValueError("invalid removed names")
    removed = tuple(sorted(raw))
    removed_set = set(removed)
    if removed_set != set(names) - set(kept) or set(kept) != set(names) - removed_set:
        raise ValueError("retained graph has different physical vertices")
    kept_edges = tuple((u, v) for u, v in edges if u not in removed_set and v not in removed_set)
    new_edges = tuple((u, v) for u, v in edges if u in removed_set or v in removed_set)
    raw_new = log["removed_edges"]
    if (not isinstance(raw_new, list) or len(raw_new) != len(removed)
            or any(not isinstance(p, (tuple, list)) or len(p) != 2
                   or any(type(v) is not str for v in p) for p in raw_new)):
        raise ValueError("invalid inverse incidences")
    if (retained != kept_edges or len(new_edges) != len(removed)
            or tuple(sorted(_edge(*p) for p in raw_new)) != new_edges):
        raise ValueError("deleted edges or inverse physical hosts differ from original")
    return kept, retained, removed, new_edges


def _run_admitted(context, operation, graph, meter, *, log=None, labels=None, placement=None, progress=None):
    """Run exactly one worker-admitted operation. There is no standalone CLI.

    ``meter(counter, count)`` is the worker's cooperative counter and cap check.
    The caller may retain ``progress`` after a cap exception. Edge lists and
    ordered hole labels in that receipt refer to original physical names.
    """
    from guard355 import admit_kernel

    admit_kernel(context, operation, graph, log, labels, placement=placement)
    if not callable(meter) or (progress is not None and type(progress) is not dict):
        raise ValueError("worker meter or progress binding missing")
    if operation not in {"log", "ordinary", "sources", "fixed", "one_fixed"}:
        raise ValueError("unknown D355 kernel operation")
    if (placement is not None) != (operation == "one_fixed"):
        raise ValueError("only one_fixed accepts a prescribed placement")
    state = {} if progress is None else progress
    if state:
        raise ValueError("D355 kernel requires fresh progress storage")
    state.update(status="INCOMPLETE", exhausted=False, prefix_attempts=0,
                 hole_attempts=0, source_count=0, cursor=None)

    def dfs_sources(names, edges):
        """Lexicographic rank maps using only already determined edge collisions."""
        size = len(names)
        meter("events", 20 * size + 18 * len(edges) + 20)
        index = {name: i for i, name in enumerate(names)}
        prior = [[] for _ in names]
        for u, v in edges:
            left, right = index[u], index[v]
            prior[right].append(left)
        values = [0] * size
        state["vertex_order"] = list(names)

        def visit(depth, unused, weights):
            if depth == size:
                meter("events", 8 * size + 10)
                state["source_count"] += 1
                yield dict(zip(names, values))
                return
            choices = unused
            while choices:
                meter("events", 30 + 4 * depth + 12 * len(prior[depth]))
                meter("attempts", 1)
                state["prefix_attempts"] += 1
                bit = choices & -choices
                choices ^= bit
                candidate = bit.bit_length() - 1
                state["cursor"] = {"phase": "source", "depth": depth,
                                   "prior_labels": values[:depth], "candidate": candidate}
                new_weights = weights
                for neighbor in prior[depth]:
                    weight = 1 << abs(values[neighbor] - candidate)
                    if new_weights & weight:
                        break
                    new_weights |= weight
                else:
                    values[depth] = candidate
                    yield from visit(depth + 1, unused ^ bit, new_weights)

        yield from visit(0, (1 << size) - 1, 0)

    if operation in {"ordinary", "sources"}:
        names, edges = _named(graph, meter)
        traversal = dfs_sources(names, edges)
        if operation == "ordinary":
            witness = next(traversal, None)
            state.update(status="POSITIVE" if witness is not None else "NO_POSITIVE_RETAINED",
                         exhausted=witness is None, labels=witness)
        else:
            state["sources"] = []
            for source in traversal:
                meter("events", 5 * len(names) + 10)
                state["sources"].append(source)
            state.update(status="COMPLETE", exhausted=True)
        return state

    state.update(first=None, pending_first=None, liftable=None, nonliftable=None, E=None, B=None)
    kept, retained, removed, new_edges = _bind_deletion(graph, log, meter)
    b, k = len(retained), len(removed)
    m = b + k
    state.update(log_id=log["id"], removed=list(removed),
                 new_edges=[list(pair) for pair in new_edges])

    def placements(source):
        """Sweep cuts in order, changing weights through actual rank incidences.

        Counts and the maintained missing/duplicate sets are indexed by weight.
        Fix the first cut for two holes. Advancing the swept cut past a rank
        updates just the edges incident to that rank. Working space is linear
        with respect to tree order, apart from any requested output records.
        """
        meter("events", 34 * len(kept) + 32 * b + 30)
        if (type(source) is not dict or set(source) != set(kept)
                or any(type(rank) is not int for rank in source.values())
                or set(source.values()) != set(range(b + 1))):
            raise ValueError("fixed source differs from named rank alphabet")
        bounds = [None] * (b + 1)
        changes = [[] for _ in kept]
        for u, v in retained:
            low, high = sorted((source[u], source[v]))
            weight = high - low
            if bounds[weight] is not None:
                raise ValueError("source is not graceful on actual retained edges")
            bounds[weight] = (low, high)
            changes[low].append((weight, 1))
            changes[high].append((weight, -1))

        def new_weights(cuts, order):
            inserted = {v: cut + i for i, (v, cut) in enumerate(zip(order, cuts))}

            def value(v):
                if v in inserted:
                    return inserted[v]
                rank = source[v]
                return rank + sum(rank >= cut for cut in cuts)

            return [abs(value(u) - value(v)) for u, v in new_edges]

        def measure(cuts, order, missing, duplicate):
            meter("events", 149)
            meter("attempts", 1)
            state["hole_attempts"] += 1
            state["cursor"] = {"phase": "holes", "source_ordinal": state["source_count"],
                               "cuts": list(cuts), "order": list(order)}
            added = new_weights(cuts, order)
            repeated = bool(duplicate)
            gap = None if repeated else sorted(missing)
            if repeated:
                status = "DUPLICATE_RETAINED"
            elif sorted(added) != gap:
                status = "MISSING_WEIGHT_MISMATCH"
            else:
                status = "LIFTABLE"
            return {"cuts": list(cuts), "order": list(order), "new_weights": added,
                    "retained_duplicate": repeated, "missing": gap, "status": status}

        def initial(cuts):
            meter("events", 52 * (m + 1) + 20)
            counts = [0] * (m + 1)
            missing = set(range(1, m + 1))
            duplicate = set()
            weights = [0] * (b + 1)

            def increase(weight):
                count = counts[weight]
                counts[weight] = count + 1
                if count == 0:
                    missing.remove(weight)
                elif count == 1:
                    duplicate.add(weight)

            def decrease(weight):
                count = counts[weight]
                counts[weight] = count - 1
                if count == 1:
                    missing.add(weight)
                elif count == 2:
                    duplicate.remove(weight)

            for old in range(1, b + 1):
                low, high = bounds[old]
                weight = old + sum(low < cut <= high for cut in cuts)
                weights[old] = weight
                increase(weight)
            return weights, missing, duplicate, increase, decrease

        if placement is not None:
            if not isinstance(placement, (tuple, list)) or len(placement) != 2:
                raise ValueError("expected one prescribed cut and name order pair")
            cuts, order = placement
            if (not isinstance(cuts, (tuple, list)) or len(cuts) != k
                    or any(type(c) is not int or not 0 <= c <= b + 1 for c in cuts)
                    or tuple(sorted(cuts)) != tuple(cuts)
                    or not isinstance(order, (tuple, list)) or len(order) != k
                    or any(type(v) is not str for v in order) or set(order) != set(removed)):
                raise ValueError("invalid prescribed cut or actual name order")
            _, missing, duplicate, _, _ = initial(cuts)
            yield measure(cuts, order, missing, duplicate)
            return

        leads = (None,) if k == 1 else range(b + 2)
        for lead in leads:
            initial_cuts = (0,) if lead is None else (lead, lead)
            weights, missing, duplicate, increase, decrease = initial(initial_cuts)

            start = 0 if lead is None else lead
            for swept in range(start, b + 2):
                meter("events", 18)
                cuts = (swept,) if lead is None else (lead, swept)
                orders = (removed,) if lead is None else (removed, removed[::-1])
                for order in orders:
                    yield measure(cuts, order, missing, duplicate)

                if swept <= b:
                    # [low, high] straddles the moved cut iff low < cut <= high.
                    meter("events", 22 + 32 * len(changes[swept]))
                    for old, change in changes[swept]:
                        previous = weights[old]
                        current = previous + change
                        decrease(previous)
                        increase(current)
                        weights[old] = current

    def witness(source, row):
        cuts, order = row["cuts"], row["order"]
        meter("events", 40 * len(source) + 30)
        combined = {v: rank + sum(rank >= cut for cut in cuts) for v, rank in source.items()}
        combined.update({v: cut + i for i, (v, cut) in enumerate(zip(order, cuts))})
        return {"cuts": cuts, "order": order, "labels": combined}

    def examine(source, fixed=False):
        occurrence = {"source": source, "lift": None, "hole_candidates": 0,
                      "hole_dispositions": None, "complete": False, "exhausted_holes": False}
        if state["first"] is None:
            state["pending_first"] = occurrence
        meter("events", 12 * len(source) + 30)
        rows = [] if fixed or state["nonliftable"] is None else None
        for row in placements(source):
            occurrence["hole_candidates"] += 1
            if rows is not None:
                rows.append(row)
            if row["status"] == "LIFTABLE" and occurrence["lift"] is None:
                occurrence["lift"] = witness(source, row)
                state["E"] = True
                if state["liftable"] is None:
                    state["liftable"] = occurrence
                if not fixed:
                    break
        else:
            occurrence["exhausted_holes"] = placement is None
        occurrence["complete"] = True
        if fixed or occurrence["lift"] is None:
            occurrence["hole_dispositions"] = rows
        if occurrence["lift"] is None and placement is None:
            state["B"] = True
            if state["nonliftable"] is None:
                state["nonliftable"] = occurrence
        if state["first"] is None:
            state["first"] = occurrence
            state["pending_first"] = None
        return occurrence

    if operation in {"fixed", "one_fixed"}:
        state["source_count"] = 1
        occurrence = examine(labels, fixed=True)
        if occurrence["lift"] is not None:
            state["status"] = "LIFTABLE"
        elif operation == "one_fixed":
            state["status"] = "PLACEMENT_REJECTED"
        else:
            state["status"] = "NONLIFTABLE"
        if operation == "fixed":
            state.update(E=occurrence["lift"] is not None, B=occurrence["lift"] is None)
        state["exhaustive_holes"] = occurrence["exhausted_holes"]
        return state

    for source in dfs_sources(kept, retained):
        examine(source)
        if state["E"] and state["B"]:
            state["status"] = "MIXED"
            return state
    state["exhausted"] = True
    state["E"] = state["E"] is True
    state["B"] = state["B"] is True
    if not state["source_count"]:
        state["status"] = "NO_GRACEFUL_SOURCE"
    elif state["E"]:
        state["status"] = "ALL_LIFTABLE"
    else:
        state["status"] = "ALL_NONLIFTABLE"
    return state
