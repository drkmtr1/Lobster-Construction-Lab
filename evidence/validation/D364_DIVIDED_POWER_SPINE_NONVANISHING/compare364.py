"""Independent literal canonical-core comparator for D364.

The caller owns executed admission, the bound graph identity and all output.
No grouped-factor, parity-pruning or primary-evaluator code is imported.
"""

from math import factorial, perm, prod


FLAGS = (
    "odd_and_aggregate_odd",
    "odd_but_aggregate_even",
    "graded_rescue",
    "graded_but_aggregate_zero",
    "positive_all_individual_graded_zero",
    "zero_count",
    "invalid_frame",
)


def _physical_case(case, pin, charge):
    graph = case["original"]
    vertices = tuple(graph["vertices"])
    edges = tuple(tuple(edge) for edge in graph["edges"])
    n = len(vertices)
    charge(1, 128 + 64 * (n + len(edges)) + 8 * n * n)
    if len(set(vertices)) != n or len(edges) != n - 1:
        raise ValueError("D364 comparator requires a named tree inventory")

    neighbors = {v: set() for v in vertices}
    for x, y in edges:
        if x == y or x not in neighbors or y not in neighbors or y in neighbors[x]:
            raise ValueError("D364 comparator found an invalid actual edge")
        neighbors[x].add(y)
        neighbors[y].add(x)

    core = tuple(case["core"])
    core_set = {v for v in neighbors if len(neighbors[v]) > 1}
    if len(set(core)) != len(core) or set(core) != core_set or len(core) < 3:
        raise ValueError("D364 comparator requires the actual nonleaf core")
    core_edges = tuple((x, y) for x, y in edges if x in core_set and y in core_set)
    if {frozenset(e) for e in case["core_edges"]} != {frozenset(e) for e in core_edges}:
        raise ValueError("D364 comparator core edge identities disagree")

    path = tuple(case["path"])
    path_set = {v for v in core if len(neighbors[v] & core_set) > 1}
    if (not path or len(set(path)) != len(path) or set(path) != path_set
            or any(y not in neighbors[x] for x, y in zip(path, path[1:]))
            or sum(y in path_set for x in path for y in neighbors[x]) != 2 * (len(path) - 1)):
        raise ValueError("D364 comparator requires the actual ordered induced path")
    if (len(pin) != len(path) or len(set(pin)) != len(pin)
            or any(type(x) is not int or not 0 <= x < n for x in pin)):
        raise ValueError("D364 comparator requires an injective integer pin")

    actual_quotas = {v: len(neighbors[v] - core_set) for v in core}
    if (any(v not in core_set or type(q) is not int or q < 0 for v, q in case["quotas"].items())
            or any(case["quotas"].get(v, 0) != q for v, q in actual_quotas.items())
            or sum(actual_quotas.values()) != n - len(core)
            or any(len(neighbors[v]) != 1 for v in neighbors if v not in core_set)):
        raise ValueError("D364 comparator requires all actual physical quotas")

    actual_groups = {}
    for center in core_set - path_set:
        parent_set = neighbors[center] & core_set
        quota = actual_quotas[center]
        if len(parent_set) != 1 or not quota:
            raise ValueError("D364 off-path center must have one core parent and positive quota")
        parent = next(iter(parent_set))
        if parent not in path_set:
            raise ValueError("D364 off-path center's actual parent must be on the path")
        actual_groups.setdefault((parent, quota), set()).add(center)

    given_groups = {}
    for group in case["groups"]:
        key = group["parent"], group["quota"]
        members = tuple(group["centers"])
        if (key in given_groups or type(group["quota"]) is not int
                or not members or tuple(sorted(set(members))) != members):
            raise ValueError("D364 comparator requires exact sorted physical center groups")
        given_groups[key] = set(members)
    if actual_groups != given_groups:
        raise ValueError("D364 comparator forbids merging actual parents or different quotas")

    groups = tuple(tuple(sorted(actual_groups[key])) for key in sorted(actual_groups))
    hosts = tuple(v for v in sorted(core) if actual_quotas[v])
    return n, core, core_edges, path, groups, hosts, tuple(actual_quotas[v] for v in hosts)


def _placements(n, path, groups, pin, charge):
    """Ordered injection with strictly increasing coordinates in each group."""
    h = dict(zip(path, pin, strict=True))
    occupied = set(pin)
    slots = tuple((v, group[i - 1] if i else None)
                  for group in groups for i, v in enumerate(group))
    charge(0, 32 + 16 * (len(path) + len(slots)))

    def visit(i):
        charge(0, 18)
        if i == len(slots):
            if 0 in occupied:
                yield dict(h)
            return
        vertex, predecessor = slots[i]
        lower = h[predecessor] + 1 if predecessor is not None else 0
        for label in range(lower, n):
            charge(1, 24)
            if label in occupied:
                continue
            h[vertex] = label
            occupied.add(label)
            charge(0, 28)
            yield from visit(i + 1)
            del h[vertex]
            occupied.remove(label)

    yield from visit(0)


def _count_words(h, free, fixed, hosts, quotas, charge):
    """Literal integer grades and at most two full host words per grade."""
    size = len(free)
    counts = [0] * (size + 1)
    examples = [[] for _ in counts]
    occupied = set(fixed)
    remaining = list(quotas)
    coordinates = tuple(h[v] for v in hosts)
    word = [""] * size
    charge(0, 48 + 20 * (size + len(fixed) + len(hosts)))

    def visit(i, grade):
        charge(0, 20)
        if i == size:
            counts[grade] += 1
            if len(examples[grade]) < 2:
                charge(0, 16 + 5 * size)
                examples[grade].append(tuple(word))
            return
        label = free[i]
        for j, center in enumerate(coordinates):
            charge(1, 24)
            if remaining[j] == 0:
                continue
            difference = abs(label - center)
            if difference in occupied:
                continue
            occupied.add(difference)
            remaining[j] -= 1
            word[i] = hosts[j]
            charge(0, 36)
            visit(i + 1, grade + int(center > 0 and label > center))
            remaining[j] += 1
            occupied.remove(difference)

    visit(0, 0)
    charge(0, 12 + 6 * (size + 1))
    return tuple(counts), examples


def evaluate(case, pin, charge, record=None):
    """Compare one frozen pin using integer canonical-fiber counts.

    The optional record callback receives a tuple
    (local ordinal, "R"/"F", core coordinates, integer grades or None).
    Core coordinates follow case["core"]; original names in emitted witness
    words align with their sorted unused labels. Completion, caps and stream
    charges are owned by the caller. Any meter exception propagates.
    """
    if not callable(charge) or (record is not None and not callable(record)):
        raise ValueError("D364 comparator needs a charge callback and optional record callback")
    n, core, core_edges, path, groups, hosts, quotas = _physical_case(case, pin, charge)
    size = n - len(core)
    totals = [0] * (size + 1)
    path_weights = [abs(x - y) for x, y in zip(pin, pin[1:])]
    invalid = len(set(path_weights)) != len(path_weights)
    placements = admissible = odd_fibers = graded_fibers = positive_fibers = 0
    first = {}
    pairs = {"grades": {}}
    pending_ungraded = None
    pending_grades = {}

    for h in _placements(n, path, groups, pin, charge):
        charge(1, 64 + 18 * len(core_edges) + 12 * len(core))
        placements += 1
        fixed = {abs(h[x] - h[y]) for x, y in core_edges}
        core_labels = tuple(h[v] for v in core) if record is not None else None
        if len(fixed) != len(core_edges):
            if record is not None:
                record((placements, "R", core_labels, None))
            continue
        admissible += 1
        occupied_labels = set(h.values())
        free = tuple(x for x in range(1, n) if x not in occupied_labels)
        charge(0, 32 + 14 * n)
        if len(free) != size or sum(quotas) != size:
            raise ArithmeticError("D364 literal resources lost their exact cardinality")
        counts, examples = _count_words(h, free, fixed, hosts, quotas, charge)
        charge(0, 48 + 28 * (size + 1))
        if record is not None:
            record((placements, "F", core_labels, counts))
        for degree, count in enumerate(counts):
            totals[degree] += count
        present = [r for r, count in enumerate(counts) if count]
        odd = [r for r in present if counts[r] & 1]
        if not present:
            continue
        positive_fibers += 1

        def witness(degree, index=0):
            charge(0, 48 + 16 * (len(core) + size))
            return {"ordinal": placements, "h": h, "free": free, "counts": counts,
                    "grade": degree, "word": examples[degree][index]}

        if "positive" not in first:
            first["positive"] = witness(present[0])
        if not odd and "zero_graded_positive" not in first:
            r = present[0]
            first["zero_graded_positive"] = witness(r)
            pairs["within_zero_polynomial"] = (first["zero_graded_positive"], witness(r, 1))
        if odd:
            graded_fibers += 1
            if "graded" not in first:
                first["graded"] = witness(odd[0])
            elif "second_graded" not in first:
                first["second_graded"] = witness(odd[0])
            for degree in odd:
                if degree in pending_grades:
                    prior = pending_grades.pop(degree)
                    if degree not in pairs["grades"]:
                        pairs["grades"][degree] = (prior, witness(degree))
                else:
                    pending_grades[degree] = witness(degree)
        if len(odd) & 1:
            odd_fibers += 1
            if "odd" not in first:
                first["odd"] = witness(odd[0])
            elif "second_odd" not in first:
                first["second_odd"] = witness(odd[0])
            if pending_ungraded is None:
                pending_ungraded = witness(odd[0])
            else:
                if "ungraded" not in pairs:
                    pairs["ungraded"] = (pending_ungraded, witness(odd[0]))
                pending_ungraded = None

    charge(0, 48 + 16 * (len(core) + size))
    remaining = n - len(path)
    off_path = len(core) - len(path)
    raw = perm(remaining, off_path)
    if 0 not in pin:
        raw -= perm(remaining - 1, off_path)
    divisor = prod(factorial(len(group)) for group in groups)
    if raw % divisor or placements != raw // divisor:
        raise ArithmeticError("D364 literal canonical enumeration has wrong per-pin coverage")

    mask = sum((count & 1) << degree for degree, count in enumerate(totals))
    aggregate_odd = bool(sum(totals) & 1)
    if (set(pending_grades) != {r for r, count in enumerate(totals) if count & 1}
            or (pending_ungraded is not None) != aggregate_odd):
        raise ArithmeticError("D364 literal aggregate parity disagrees with pairing")
    flags = dict(zip(FLAGS, (
        bool(odd_fibers) and aggregate_odd,
        bool(odd_fibers) and not aggregate_odd,
        bool(mask) and not aggregate_odd,
        bool(graded_fibers) and not mask,
        bool(positive_fibers) and not graded_fibers,
        not positive_fibers and not invalid,
        invalid,
    ), strict=True))
    return {"mask": mask, "counts": tuple(totals), "placements": placements,
            "admissible": admissible, "invalid": invalid, "any_odd": bool(odd_fibers),
            "any_graded": bool(graded_fibers), "positive_total": bool(positive_fibers),
            "odd_fibers": odd_fibers, "graded_fibers": graded_fibers,
            "positive_fibers": positive_fibers, "flags": flags, "first": first,
            "pairs": pairs, "aggregate_grade_witnesses": pending_grades}
