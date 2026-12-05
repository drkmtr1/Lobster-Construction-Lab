"""D352 parent-square menus and exact named label-order search."""
from collections import deque


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _tree(graph, meter):
    """Return a stable internal index without changing the literal original."""
    _need(isinstance(graph, dict), "graph must be a mapping")
    names = graph.get("vertices")
    edges = graph.get("edges")
    _need(isinstance(names, list) and names and all(type(v) is str and v for v in names),
          "vertices must be nonempty named strings")
    _need(len(names) == len(set(names)), "duplicate original vertex name")
    _need(isinstance(edges, list) and len(edges) == len(names) - 1, "wrong tree edge count")
    meter("events", 24 * (len(names) + len(edges)) + 16)
    names = tuple(sorted(names))
    index = {name: i for i, name in enumerate(names)}
    neighbors = [set() for _ in names]
    for edge in edges:
        _need(isinstance(edge, (list, tuple)) and len(edge) == 2
              and all(type(v) is str and v in index for v in edge), "malformed actual incidence")
        a, b = (index[v] for v in edge)
        _need(a != b and b not in neighbors[a], "loop or duplicate actual incidence")
        neighbors[a].add(b)
        neighbors[b].add(a)
    neighbors = tuple(tuple(sorted(row)) for row in neighbors)
    _parents(neighbors, 0, meter)
    return names, neighbors


def _parents(neighbors, root, meter):
    n = len(neighbors)
    parents = [-1] * n
    depths = [0] * n
    parents[root] = root
    queue = deque([root])
    while queue:
        a = queue.popleft()
        meter("events", 8 + 10 * len(neighbors[a]))
        for b in neighbors[a]:
            if parents[b] == -1:
                parents[b] = a
                depths[b] = depths[a] + 1
                queue.append(b)
    _need(-1 not in parents, "disconnected actual graph")
    return parents, depths


def _ordered_paths(neighbors, meter):
    all_mask = (1 << len(neighbors)) - 1
    roots = [_parents(neighbors, r, meter) for r in range(len(neighbors))]
    within_two = [sum(1 << u for u, d in enumerate(depth) if d <= 2) for _, depth in roots]
    meter("events", 9 * len(neighbors) ** 2)
    for root, (parent, depth) in enumerate(roots):
        for end in range(len(neighbors)):
            meter("events", 12 + 12 * (depth[end] + 1))
            current = end
            path = [end]
            covered = within_two[end]
            while current != root:
                current = parent[current]
                path.append(current)
                covered |= within_two[current]
            if covered == all_mask:
                yield tuple(reversed(path)), parent, depth


def witnessing_paths(graph, meter):
    """All ordered simple paths whose vertices are at distance ≤2 from every vertex."""
    names, neighbors = _tree(graph, meter)
    return [[names[v] for v in path] for path, _, _ in _ordered_paths(neighbors, meter)]


def _squared(path, parent, root, neighbors, meter):
    derived = tuple(reversed(path[1::2])) + path[::2]
    squared = [(v, parent[parent[v]]) for v in range(len(neighbors)) if v != root]
    source = [set() for _ in neighbors]
    for u, v in squared:
        source[u].add(v)
        source[v].add(u)
    for j, u in enumerate(derived):
        along = set(derived[max(0, j - 1):j] + derived[j + 1:j + 2])
        _need(along <= source[u], "derived source spine adjacency mismatch")
    spine_set = set(derived)
    _need(all(len(source[v]) == 1 and source[v] <= spine_set
              for v in range(len(neighbors)) if v not in spine_set), "nonpendant source vertex")
    meter("events", 40 * len(neighbors))
    return derived, squared, source, spine_set


def _blocks(sweep, source, spine_set, names, depth, low_first, meter):
    lo, hi = 0, len(names) - 1
    active_low = low_first
    blocks = []
    steps = []
    for center in sweep:
        label = lo if active_low else hi
        if active_low:
            lo += 1
        else:
            hi -= 1
        center_name = names[center]
        blocks.append((label, label, [center], "spine", center_name))
        leaves = sorted(source[center] - spine_set)
        count = len(leaves)
        steps.append({"spine": center_name, "pendants": [names[v] for v in leaves]})
        if count:
            if active_low:
                blocks.append((hi - count + 1, hi, leaves, "pendant", center_name))
                hi -= count
            else:
                blocks.append((lo, lo + count - 1, leaves, "pendant", center_name))
                lo += count
        active_low = not active_low
    meter("events", 64 * len(names) + 16 * len(blocks) * len(blocks).bit_length())
    _need(lo == hi + 1, "source sweep interval not exhausted")
    blocks.sort(key=lambda block: block[0])
    material = []
    lanes = {"E": [], "O": []}
    occupied = 0
    for left, right, vertices, kind, host in blocks:
        _need(left == occupied and right - left + 1 == len(vertices), "source block partition mismatch")
        occupied = right + 1
        material.append({"low": left, "high": right, "vertices": [names[v] for v in vertices],
                         "kind": kind, "host": host})
        for p, lane in enumerate(("E", "O")):
            subblock = [names[v] for v in vertices if depth[v] % 2 == p]
            if subblock:
                lanes[lane].append(subblock)
    _need(occupied == len(names), "source blocks fail their complete label inventory")
    return material, lanes, steps


def menu_registry(graph, meter):
    """Freeze every named path, derived-spine direction and sweep polarity."""
    names, neighbors = _tree(graph, meter)
    menus = []
    for path, parent, depth in _ordered_paths(neighbors, meter):
        root = path[0]
        derived, squared, source, spine_set = _squared(path, parent, root, neighbors, meter)
        for direction, sweep in (("forward", derived), ("reverse", derived[::-1])):
            for polarity, low_first in (("low", True), ("high", False)):
                blocks, lanes, steps = _blocks(sweep, source, spine_set, names, depth, low_first, meter)
                meter("events", 36 * len(names) + 45)
                menus.append({"id": f"menu-{len(menus) + 1:04d}", "root": names[root],
                              "path": [names[v] for v in path],
                              "parent": {names[v]: names[parent[v]] for v in range(len(names))},
                              "depth": {names[v]: depth[v] for v in range(len(names))},
                              "source_edges": [[names[u], names[v]] for u, v in squared],
                              "derived_spine": [names[v] for v in derived],
                              "sweep_spine": [names[v] for v in sweep], "direction": direction,
                              "polarity": polarity, "blocks": blocks, "lanes": lanes, "steps": steps})
    _need(menus, "no ordered witnessing path for the actual graph")
    return menus


def verify_menu_registry(graph, menus, meter):
    """Reject omission, mutation, nonliteral quotienting and reordered registration."""
    expected = menu_registry(graph, meter)
    meter("events", 100 * len(expected) * len(graph["vertices"]))
    _need(expected == menus, "frozen source menu registry is incomplete or changed")
    return True


def _precedence(menu, retained, index, all_mask, meter):
    prior_masks = [0] * len(index)
    allowed_last = all_mask
    for lane in retained:
        prior = 0
        last = 0
        for block in menu["lanes"][lane]:
            last = 0
            for v in block:
                vertex = index[v]
                last |= 1 << vertex
                prior_masks[vertex] = prior
            prior |= last
            meter("events", 12 * len(block) + 7)
        allowed_last &= ~(prior ^ last)
    return prior_masks, allowed_last


def witness_valid(graph, menus, predicate, witness, meter):
    """Check the literal edge spectrum and the precise registered lane restrictions."""
    names, neighbors = _tree(graph, meter)
    if not isinstance(witness, dict) or set(witness) != {"labels", "menu_id", "retained_lane"}:
        return False
    labels = witness["labels"]
    if not isinstance(labels, dict) or set(labels) != set(names) or any(type(x) is not int for x in labels.values()):
        return False
    if sorted(labels.values()) != list(range(len(names))):
        return False
    weights = sorted(abs(labels[names[a]] - labels[names[b]])
                     for a, row in enumerate(neighbors) for b in row if a < b)
    meter("events", 36 * len(names) + 16 * len(names) * len(names).bit_length())
    if weights != list(range(1, len(names))):
        return False
    if predicate == "U":
        return witness["menu_id"] is None and witness["retained_lane"] is None
    if predicate not in ("L2", "L1"):
        return False
    menu = next((row for row in menus if row["id"] == witness["menu_id"]), None)
    chosen = witness["retained_lane"]
    if menu is None or (predicate == "L2" and chosen is not None) or (predicate == "L1" and chosen not in ("E", "O")):
        return False
    for lane in ("E", "O") if predicate == "L2" else (chosen,):
        earlier_max = -1
        for block in menu["lanes"][lane]:
            assigned = [labels[v] for v in block]
            if min(assigned) <= earlier_max:
                return False
            earlier_max = max(assigned)
    return True


def search(graph, menus, predicate, meter, emit):
    """Return the earliest named witness or None after complete exact coverage.

    `attempts` is the number of eligible vertices proposed for a next label.
    `events` charges traversal, candidate scans, comparisons, and weight checks.
    A resource exception propagates with `search_cursor`. No partial traversal is
    returned as a nonfinding.
    """
    _need(predicate in ("L2", "L1", "U"), "unregistered predicate")
    circumstance = {"predicate": predicate, "stage": "validate_frozen_menus"}
    names = ()
    answers = []
    active = {"label": 0, "candidate": None}
    total = {"completed_choices": 0, "attempts": 0, "duplicate_prunes": 0, "extreme_prunes": 0}
    try:
        verify_menu_registry(graph, menus, meter)
        names, neighbors = _tree(graph, meter)
        n = len(names)
        maximum = n - 1
        full = (1 << n) - 1
        all_weights = (1 << n) - 2
        adjacency = [sum(1 << b for b in row) for row in neighbors]
        index = {v: i for i, v in enumerate(names)}
        if predicate == "L2":
            choices = [(m, ("E", "O"), None) for m in menus]
        elif predicate == "L1":
            choices = [(m, (lane,), lane) for m in menus for lane in ("E", "O")]
        else:
            choices = [(None, (), None)]
        meter("events", 20 * len(choices) + 24 * n)
        labels = [-1] * n
        emit({"kind": "predicate_begin", "predicate": predicate, "registered_choices": len(choices)})

        def visit(remaining, weights):
            label = len(answers)
            active.update(label=label, candidate=None)
            meter("events", 25)
            if not remaining:
                _need(weights == all_weights, "completed candidate lacks actual difference inventory")
                return True
            todo = remaining
            while todo:
                bit = todo & -todo
                todo ^= bit
                vertex = bit.bit_length() - 1
                active.update(label=label, candidate=names[vertex])
                meter("events", 15)
                if prior_masks[vertex] & remaining:
                    continue
                meter("attempts", 1)
                total["attempts"] += 1
                meter("events", 24)
                later = remaining ^ bit
                root = answers[0] if answers else vertex
                # Weight m requires the label-zero vertex adjacent to the
                # eventual last vertex. A last vertex has no lane successor.
                if label < maximum and not adjacency[root] & later & allowed_last:
                    total["extreme_prunes"] += 1
                    continue
                finished = adjacency[vertex] & (full ^ remaining)
                new_weights = weights
                while finished:
                    vbit = finished & -finished
                    finished ^= vbit
                    other = vbit.bit_length() - 1
                    delta = 1 << (label - labels[other])
                    meter("events", 15)
                    if new_weights & delta:
                        break
                    new_weights |= delta
                else:
                    labels[vertex] = label
                    answers.append(vertex)
                    if visit(later, new_weights):
                        return True
                    answers.pop()
                    labels[vertex] = -1
                    continue
                total["duplicate_prunes"] += 1
            return False

        for serial, (menu, retained, chosen) in enumerate(choices, 1):
            menu_id = menu["id"] if menu is not None else None
            circumstance.update(stage="label_order", choice=serial, menu_id=menu_id, retained_lane=chosen)
            prior_masks, allowed_last = _precedence(menu, retained, index, full, meter)
            before = total.copy()
            if visit(full, 0):
                witness = {"labels": {v: labels[index[v]] for v in names}, "menu_id": menu_id,
                           "retained_lane": chosen}
                _need(witness_valid(graph, menus, predicate, witness, meter), "invalid positive search witness")
                emit({"kind": "predicate_terminal", "predicate": predicate, "status": "WITNESS",
                      "registered_choices": len(choices), "used_choice": serial,
                      "unvisited_choices": len(choices) - serial, "counts": total.copy(),
                      "witness": witness})
                return witness
            total["completed_choices"] += 1
            emit({"kind": "choice_exhausted", "predicate": predicate, "choice": serial, "menu_id": menu_id,
                  "retained_lane": chosen, "attempts": total["attempts"] - before["attempts"],
                  "duplicate_prunes": total["duplicate_prunes"] - before["duplicate_prunes"],
                  "extreme_prunes": total["extreme_prunes"] - before["extreme_prunes"]})
        emit({"kind": "predicate_terminal", "predicate": predicate, "status": "COMPLETE_NONFINDING",
              "registered_choices": len(choices), "unvisited_choices": 0, "counts": total.copy()})
        return None
    except Exception as error:
        error.search_cursor = circumstance | active | {"counts": total.copy(),
                                                       "prefix_vertices": [names[v] for v in answers]}
        raise
