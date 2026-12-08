"""Independent verifier for a supplied D420 named frame.

The identifiers and coefficients come from a literal ordered vertex-block word.
This module does not import the comparison engine or enumerate gap or host menus.
The caller also checks each materialization with the unchanged original verifier.
"""

from collections import Counter, defaultdict
from itertools import combinations


def _validate_frame(graph, labels, cuts, hosts, added_names):
    vertices = graph["vertices"]
    if (not vertices or any(not isinstance(v, str) or not v for v in vertices)
            or len(set(vertices)) != len(vertices) or set(vertices) != set(labels)
            or any(type(label) is not int for label in labels.values())
            or set(labels.values()) != set(range(len(vertices)))):
        raise ValueError("the source does not have an exact named label palette")

    edges = [tuple(edge) for edge in graph["edges"]]
    if (len(edges) != len(vertices) - 1
            or any(len(e) != 2 or e[0] == e[1] or not set(e) <= labels.keys() for e in edges)
            or len({frozenset(e) for e in edges}) != len(edges)
            or sorted(abs(labels[u] - labels[v]) for u, v in edges) != list(range(1, len(vertices)))):
        raise ValueError("the source does not have an exact named edge palette")
    neighbours = defaultdict(set)
    for u, v in edges:
        neighbours[u].add(v)
        neighbours[v].add(u)
    reached = {vertices[0]}
    stack = [vertices[0]]
    while stack:
        nxt = neighbours[stack.pop()] - reached
        reached.update(nxt)
        stack.extend(nxt)
    if len(reached) != len(vertices):
        raise ValueError("the named source is not connected")

    if (len(cuts) != len(hosts) or len(cuts) != len(added_names)
            or any(type(cut) is not int or not 0 <= cut <= len(vertices) for cut in cuts)
            or list(cuts) != sorted(cuts) or any(host not in labels for host in hosts)
            or any(not isinstance(v, str) or not v for v in added_names)
            or len(set(added_names)) != len(added_names) or set(added_names) & labels.keys()):
        raise ValueError("the cuts, physical hosts, and new leaf names do not define a named frame")
    return edges


def _names(cuts, supplied, target_graph):
    if supplied is None:
        if target_graph is not None:
            raise ValueError("bind the original added names explicitly")
        return tuple(f"d420:new:{index}" for index in range(len(cuts)))
    return tuple(supplied)


def _block_word(labels, cuts):
    by_gap = defaultdict(list)
    for index, cut in enumerate(cuts):
        by_gap[cut].append(("slot", index))
    word = []
    for rank, v in enumerate(sorted(labels, key=labels.__getitem__)):
        word.extend(by_gap.get(rank, ()))
        word.append(("vertex", v))
    word.extend(by_gap.get(len(labels), ()))
    return word


def _expand(graph, edges, hosts, added_names, word, t, target_graph):
    if type(t) is not int or t < 0:
        raise ValueError("growth scale must be a nonnegative integer")
    expanded_edges = [list(edge) for edge in edges]
    labels = {}
    old_and_unit_names = set(graph["vertices"]) | set(added_names)
    for kind, identity in word:
        if kind == "vertex":
            labels[identity] = len(labels)
        elif t > 0:
            for factor in range(t):
                name = added_names[identity] if factor == 0 else f"{added_names[identity]}:scale:{factor}"
                if name in labels or (factor and name in old_and_unit_names):
                    raise ValueError("a scaled sibling name collides with an existing name")
                labels[name] = len(labels)
                expanded_edges.append([hosts[identity], name])
    if t == 0:
        actual = dict(graph)
    else:
        actual = {"vertices": list(labels), "edges": expanded_edges}
        if "spine" in graph:
            actual["spine"] = graph["spine"]
    if target_graph is not None:
        if (Counter(actual["vertices"]) != Counter(target_graph["vertices"])
                or Counter(frozenset(e) for e in actual["edges"]) !=
                Counter(frozenset(e) for e in target_graph["edges"])):
            raise ValueError("materialization disagrees with the frozen named target incidence")
        actual = target_graph
    return actual, labels


def materialize(physical_graph, source_labels, cuts, slot_hosts, t,
                target_graph=None, added_names=None):
    """Build one actual named scale copy, reusing each unit sibling's name.

    The optional target_graph binds the actual graph of the requested scale.
    """
    cuts, hosts = tuple(cuts), tuple(slot_hosts)
    names = _names(cuts, added_names, target_graph)
    edges = _validate_frame(physical_graph, source_labels, cuts, hosts, names)
    return _expand(physical_graph, edges, hosts, names, _block_word(source_labels, cuts), t, target_graph)


def classify(physical_graph, source_labels, cuts, slot_hosts,
             target_graph=None, added_names=None):
    """Verify a named unit frame and solve each ordered partition row exactly.

    NONE is the unit failure, F-only has only a unit certificate, R-not-P has
    a common-scale ray, and P has both root and coefficient identities for
    every independently scaled host. The caller meters and runs the original
    target checker separately from this partition-row check.
    """
    cuts, hosts = tuple(cuts), tuple(slot_hosts)
    names = _names(cuts, added_names, target_graph)
    edges = _validate_frame(physical_graph, source_labels, cuts, hosts, names)
    word = _block_word(source_labels, cuts)
    actual, labels = _expand(physical_graph, edges, hosts, names, word, 1, target_graph)
    differences = [abs(labels[u] - labels[v]) for u, v in actual["edges"]]
    ordinary = sorted(differences) == list(range(1, len(actual["vertices"])))

    positions = {block: index for index, block in enumerate(word)}
    old_rows = sorted(edges, key=lambda e: abs(source_labels[e[0]] - source_labels[e[1]]))
    endpoints = [(('old', *sorted((u, v))), ('vertex', u), ('vertex', v)) for u, v in old_rows]
    endpoints.extend((('slot', i), ('vertex', host), ('slot', i)) for i, host in enumerate(hosts))
    blocks = []
    for owner, u, v in endpoints:
        lo, hi = sorted((positions[u], positions[v]))
        interior = word[lo + 1:hi]
        constant = 1 + sum(kind == "vertex" for kind, _ in interior)
        coefficients = Counter(hosts[j] for kind, j in interior if kind == "slot")
        unit_weight = constant + coefficients.total()
        blocks.append((unit_weight, owner, constant, coefficients))
    b = len(old_rows)
    aggregate = [coefficients.total() for _, _, _, coefficients in blocks[:b]]
    span_indices = [coefficients.total() for _, _, _, coefficients in blocks[b:]]
    thresholds = [constant for _, _, constant, _ in blocks[b:]]
    extended = [0, *aggregate, len(cuts)]
    required = None
    if all(a <= z for a, z in zip(extended, extended[1:])):
        required = [d for d, (a, z) in enumerate(zip(extended, extended[1:]), start=1) for _ in range(z - a)]
    aggregate_pass = (required is not None and sorted(span_indices) == list(range(len(cuts)))
                      and all(threshold == required[i] for threshold, i in zip(thresholds, span_indices)))
    old_unit_weights = [unit_weight for unit_weight, _, _, _ in blocks[:b]]
    inversions = [(a + 1, z + 1) for a, z in combinations(range(b), 2)
                  if old_unit_weights[a] > old_unit_weights[z]]

    rows, ray_failures, independent_failures, order = [], [], [], []
    if ordinary:
        prefix_old = 0
        prefix_new = Counter()
        for unit_weight, owner, constant, counts in sorted(blocks, key=lambda block: block[0]):
            root = constant - 1 - prefix_old
            slope = counts.total() - prefix_new.total()
            order.append(owner)
            rows.append({"owner": owner, "unit_weight": unit_weight, "constant": constant,
                         "span_by_host": dict(counts), "preceding_old": prefix_old,
                         "preceding_by_host": dict(prefix_new), "residual_constant": root,
                         "residual_slope": slope})
            if root or slope:
                ray_failures.append({"owner": owner, "constant": root, "slope": slope})
            for host in sorted(counts.keys() | prefix_new.keys()):
                if counts[host] != prefix_new[host]:
                    independent_failures.append({"owner": owner, "host": host,
                                                 "actual_span": counts[host],
                                                 "required_prefix": prefix_new[host]})
            if owner[0] == "old":
                prefix_old += 1
            else:
                prefix_new[hosts[owner[1]]] += 1
    ray = ordinary and not ray_failures
    if ray != aggregate_pass:
        raise AssertionError("independent partition rows and aggregate span identities disagree")
    category = "NONE"
    if ordinary:
        category = "F-only" if not ray else "R-not-P" if independent_failures else "P"
    return {"category": category, "labels": labels, "differences": differences,
            "aggregate": aggregate, "required_thresholds": required, "span_indices": span_indices,
            "thresholds": thresholds, "block_order": order, "row_equations": rows,
            "ray_failures": ray_failures, "independent_failures": independent_failures,
            "old_weight_inversions": inversions}
