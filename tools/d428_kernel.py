"""Named D428 unit-point kernels, exact P/N selectors and affine certificates."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, prod


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _edge(u, v):
    return tuple(sorted((u, v)))


def _topology(graph, core, host_of):
    names = set(graph["vertices"])
    structural = tuple(core["vertices"] if isinstance(core, dict) else core)
    marked = set(structural)
    _require(marked and names == marked | set(host_of) and not marked.intersection(host_of) and
             len(names) == len(graph["vertices"]) and len(marked) == len(structural) and
             set(host_of.values()) <= marked and all(isinstance(v, str) and v for v in names),
             "Wrong actual marked singleton or pendant-token inventory")
    actual = set()
    spine_edges = set()
    links = {v: set() for v in marked}
    for u, v in graph["edges"]:
        e = _edge(u, v)
        _require(u != v and {u, v} <= names and e not in actual, "False or repeated auxiliary incidence")
        actual.add(e)
        if u in marked and v in marked:
            spine_edges.add(e)
            links[u].add(v)
            links[v].add(u)
    if isinstance(core, dict):
        _require(len(core["vertices"]) == len(marked) and
                 {_edge(u, v) for u, v in core["edges"]} == spine_edges and len(core["edges"]) == len(spine_edges),
                 "Actual induced marked skeleton differs")
    _require(actual == spine_edges | {_edge(v, h) for v, h in host_of.items()} and len(actual) == len(names) - 1,
             "Pendant token has the wrong actual physical owner")
    reached = {min(marked)}
    ordered = list(reached)
    for v in ordered:
        pending = links[v] - reached
        reached.update(pending)
        ordered.extend(sorted(pending))
    _require(reached == marked, "Marked skeleton must be connected")
    return tuple(sorted(marked)), actual


def _domain(core, baseline, layers):
    names = set(core)
    const = dict.fromkeys(core, 0) | dict(baseline)
    _require(set(const) == names and all(type(q) is int and q >= 0 for q in const.values()),
             "Invalid actual constant quota vector")
    slopes = []
    for demand in layers:
        row = dict(demand) if isinstance(demand, dict) else dict.fromkeys(demand, 2)
        _require(set(row) <= names and all(type(q) is int and q >= 0 for q in row.values()),
                 "Invalid actual layer demand")
        slopes.append(dict.fromkeys(core, 0) | row)
    return const, tuple(slopes)


def build(graph, core, host_of, labels, charge):
    """Check the independently supplied all-ones seed and pack its exact K columns."""
    n = len(graph["vertices"])
    charge(56 * (n + 1) ** 2 + 256)
    marked, actual = _topology(graph, core, host_of)
    _require(set(labels) == set(graph["vertices"]) and all(type(x) is int for x in labels.values()) and
             sorted(labels.values()) == list(range(n)), "Invalid exact one-point rank alphabet")
    endpoints = {_edge(u, v): sorted((labels[u], labels[v])) for u, v in actual}
    edge_order = sorted(actual, key=lambda e: endpoints[e][1] - endpoints[e][0])
    _require([endpoints[e][1] - endpoints[e][0] for e in edge_order] == list(range(1, n)),
             "Invalid exact one-point difference alphabet")
    tokens = tuple(sorted(host_of))
    base = 2 * len(tokens) + 3
    powers = [base**i for i in range(n - 1)]
    columns, packed = {}, []
    by_host = {h: [] for h in marked}
    for index, token in enumerate(tokens):
        h = host_of[token]
        rank, d = labels[token], abs(labels[token] - labels[h])
        values = tuple(int(endpoints[e][0] < rank < endpoints[e][1]) - (d < r)
                       for r, e in enumerate(edge_order, 1))
        columns[token] = values
        # Any relevant signed sum has each coefficient at most 2*len(tokens)
        # in absolute value. Reduction modulo base proves injectivity here.
        packed.append(sum(k * p for k, p in zip(values, powers)))
        by_host[h].append(index)
    return dict(graph=graph, core=marked, host_of=dict(host_of), labels=dict(labels),
                tokens=tokens, columns=columns, packed=tuple(packed),
                by_host={h: tuple(ids) for h, ids in by_host.items()},
                object_order=tuple(sorted(labels, key=labels.__getitem__)), edge_order=tuple(edge_order))


def check_affine(graph, core, host_of, object_order, edge_order, widths, baseline, layers, charge):
    """Independently check physical quota coefficients and every exact block equation."""
    n = len(graph["vertices"])
    d = len(layers) + 1
    charge((n + 1) * (52 * d + 22 * (n + 1)) + 256)
    marked, actual = _topology(graph, core, host_of)
    const, slopes = _domain(marked, baseline, layers)
    objects = tuple(object_order)
    edges = tuple(_edge(u, v) for u, v in edge_order)
    _require(len(objects) == len(set(objects)) == n and set(objects) == set(graph["vertices"]) == set(widths) and
             len(edges) == len(set(edges)) and set(edges) == actual, "Affine object or edge order changed the literal graph")
    unit = (1,) + (0,) * (d - 1)
    widths = {v: tuple(x) for v, x in widths.items()}
    for v, x in widths.items():
        if (len(x) != d or any(type(i) is not int or i < 0 for i in x) or
                (v not in host_of and x != unit)):
            return dict(valid=False, reason="OBJECT_WIDTH", owner=v)
    host_counts = {h: [0] * d for h in marked}
    for leaf, host in host_of.items():
        for j, x in enumerate(widths[leaf]):
            host_counts[host][j] += x
    for host in marked:
        expected = [const[host], *(row[host] for row in slopes)]
        if host_counts[host] != expected:
            return dict(valid=False, reason="PHYSICAL_QUOTA", host=host, expected=expected,
                        actual=host_counts[host])
    rank = {v: i for i, v in enumerate(objects)}
    prefix = [(0,) * d]
    for v in objects:
        prefix.append(tuple(a + b for a, b in zip(prefix[-1], widths[v])))
    paid = (0,) * d
    for ordinal, (u, v) in enumerate(edges, 1):
        left, right = sorted((rank[u], rank[v]))
        inside = tuple(a - b for a, b in zip(prefix[right], prefix[left + 1]))
        if inside != paid:
            return dict(valid=False, reason="EDGE_EQUATION", edge=(u, v), ordinal=ordinal,
                        inside=inside, preceding=paid)
        token = u if u in host_of else v if v in host_of else None
        width = unit if token is None else widths[token]
        paid = tuple(a + b for a, b in zip(paid, width))
    _require(tuple(a - b for a, b in zip(prefix[-1], paid)) == unit,
             "Affine label and difference inventory totals disagree")
    return dict(valid=True, rows=len(edges), coordinates=d, host_widths=host_counts,
                label_count=prefix[-1], weight_count=paid)


def _certificate(kernel, const, demands, masks, charge):
    n, d = len(kernel["object_order"]), len(demands)
    charge(32 * (n + 1) * (d + 1))
    tokens = kernel["tokens"]
    groups = [[v for i, v in enumerate(tokens) if mask & (1 << i)] for mask in masks]
    layer_of = {v: j for j, group in enumerate(groups) for v in group}
    _require(len(layer_of) == sum(map(len, groups)), "A physical leaf was spent in two layers")
    unit = (1,) + (0,) * d
    widths = dict.fromkeys(kernel["object_order"], unit)
    for v, j in layer_of.items():
        widths[v] = tuple(int(k == j + 1) for k in range(d + 1))
    verified = check_affine(kernel["graph"], kernel["core"], kernel["host_of"], kernel["object_order"],
                            kernel["edge_order"], widths, const, demands, charge)
    _require(verified["valid"], "Kernel selection failed the independent coefficient equations")
    return dict(graph=kernel["graph"], core=kernel["core"], host_of=kernel["host_of"],
                labels=kernel["labels"], object_order=kernel["object_order"], edge_order=kernel["edge_order"],
                widths=widths, baseline=const, directions=demands,
                token_layers=layer_of, layers=groups, checks=verified)


def _pure(kernel, demands, charge):
    tokens = kernel["tokens"]
    charge(108 * (len(tokens) + 1) * (len(demands) + 1) + 128)
    masks = [0] * len(demands)
    projected = []
    for host in kernel["core"]:
        buckets = defaultdict(list)
        for i in kernel["by_host"][host]:
            buckets[kernel["packed"][i]].append(i)
        half = [tuple(pair) for pair in zip(buckets[0][::2], buckets[0][1::2])]
        for column in sorted(buckets):
            if column > 0:
                half.extend(zip(buckets[column], buckets.get(-column, ())))
        counts = [row[host] // 2 for row in demands]
        need = sum(counts)
        projected.append(dict(host=host, required_pairs=need, available_pairs=len(half)))
        if len(half) < need:
            return None, projected
        use = iter(half)
        for j, q in enumerate(counts):
            for _ in range(q):
                a, b = next(use)
                masks[j] |= (1 << a) | (1 << b)
    return masks, projected


def _subset_solver(kernel, demands, charge, progress):
    """Meet in the middle on each color layer, then join disjoint token masks."""
    packed, by_host = kernel["packed"], kernel["by_host"]
    d = len(demands)
    progress["cursor"] = dict(lane="N", action="setup")
    charge(144 * (len(packed) + 1) * (d + 1) + 128)
    sizes = [prod(comb(len(by_host[h]), q) for h, q in need.items() if q) for need in demands]
    schedule = sorted(range(d), key=lambda j: (sizes[j], j))
    per_host, tables = {}, {}
    stats = Counter()
    progress["N_counts"] = stats

    def cursor(action, **data):
        progress["cursor"] = dict(lane="N", action=action, **data)

    def groups(j):
        if j in tables:
            return tables[j]
        picks, products = ([], []), [1, 1]
        demand = [(h, q) for h, q in demands[j].items() if q]
        for h, q in sorted(demand, key=lambda pair: (-comb(len(by_host[pair[0]]), pair[1]), pair[0])):
            if (h, q) not in per_host:
                local = []
                for n, ids in enumerate(combinations(by_host[h], q), 1):
                    cursor("host_choices", layer=j, host=h, combination=n)
                    charge(168 + 22 * q)
                    stats["host_choices"] += 1
                    local.append((sum(1 << i for i in ids), sum(packed[i] for i in ids)))
                per_host[h, q] = local
            side = int(products[1] < products[0])
            options = per_host[h, q]
            picks[side].append(options)
            products[side] *= len(options)
        left = int(products[1] < products[0])
        lookup = defaultdict(list)
        for n, choice in enumerate(product(*picks[left]), 1):
            cursor("half_table", layer=j, combination=n)
            charge(168 + 22 * len(choice))
            stats["half_table"] += 1
            mask, value = (sum(col) for col in zip(*choice)) if choice else (0, 0)
            lookup[value].append(mask)
        tables[j] = lookup, picks[1 - left]
        return tables[j]

    def candidates(j, used, prefix):
        lookup, right = groups(j)
        for n, choice in enumerate(product(*right), 1):
            cursor("right_join", layer=j, combination=n, selected=prefix)
            charge(42 + 20 * len(choice))
            stats["right_join"] += 1
            mask, value = (sum(col) for col in zip(*choice)) if choice else (0, 0)
            if mask & used:
                continue
            for ordinal, left in enumerate(lookup.get(-value, ()), 1):
                cursor("left_join", layer=j, combination=n, hit=ordinal, selected=prefix)
                charge(38)
                stats["left_join"] += 1
                if not (left & used):
                    yield left | mask

    individual = {}
    for j in schedule:
        first = next(candidates(j, 0, ()), None)
        if first is None:
            return None, dict(reason="NO_INDIVIDUAL_LAYER", layer=j, independent_layer_masks=individual,
                              counts=dict(stats))
        cursor("retain_individual_layer", layer=j)
        charge(18)
        individual[j] = first

    # A successful disjoint combination of the first local choices is enough.
    used = 0
    for j in schedule:
        cursor("first_disjoint_check", layer=j)
        charge(12)
        if used & individual[j]:
            break
        used |= individual[j]
    else:
        return [individual[j] for j in range(d)], dict(reason="DISJOINT_FIRST_CHOICES", counts=dict(stats))

    failed = set()
    chosen = [0] * d

    def visit(at, used):
        prefix = tuple(chosen[j] for j in schedule[:at])
        cursor("disjoint_state", index=at, selected=prefix)
        charge(32 + 6 * at, states=1)
        stats["disjoint_states"] += 1
        if at == d:
            return True
        key = (used << d.bit_length()) | at
        if key not in failed:
            j = schedule[at]
            for mask in candidates(j, used, prefix):
                cursor("disjoint_choose", index=at, layer=j, selected=prefix, mask=mask)
                charge(22)
                chosen[j] = mask
                if visit(at + 1, used | mask):
                    return True
            cursor("memo_negative", index=at, selected=prefix)
            charge(45)
            failed.add(key)
        return False

    found = visit(0, 0)
    return list(chosen) if found else None, dict(reason="DISJOINT_JOIN" if found else "DISJOINT_EXHAUSTED",
                                                 independent_layer_masks=individual, counts=dict(stats))


def compare(kernel, baseline, layers, charge, *, progress=None):
    """Run exact matched P/N selection on one frozen seed; expose the live cap cursor."""
    result = {} if progress is None else progress
    result.update(P="PENDING", N="PENDING", P_certificate=None, N_certificate=None,
                  cursor=dict(lane="P", action="quota_input"))
    core, host_of = kernel["core"], kernel["host_of"]
    charge((len(core) + len(host_of) + 1) * (32 + 14 * len(layers)))
    const, demands = _domain(core, baseline, layers)
    _require(all(q % 2 == 0 for row in demands for q in row.values()), "Pure-pair demands must be even")
    _require(all(len(kernel["by_host"][h]) == const[h] + sum(row[h] for row in demands) for h in core),
             "Frozen auxiliary host payroll is not the declared all-ones quota")
    result["cursor"] = dict(lane="P", action="opposite_pairs")
    pure, profile = _pure(kernel, demands, charge)
    result["P_details"] = dict(reason="PAIR_DEFICIT" if pure is None else "OPPOSITE_COLUMNS", hosts=profile)
    if pure is not None:
        result["cursor"] = dict(lane="P", action="affine_check", masks=pure)
        cert = _certificate(kernel, const, demands, pure, charge)
        result.update(P="POSITIVE", N="INHERITED_P", P_certificate=cert, cursor=None)
        return result
    result["P"] = "EXHAUSTED"
    coordinated, details = _subset_solver(kernel, demands, charge, result)
    result["N_details"] = details
    if coordinated is None:
        result.update(N="EXHAUSTED", cursor=None)
        return result
    result["cursor"] = dict(lane="N", action="affine_check", masks=coordinated)
    cert = _certificate(kernel, const, demands, coordinated, charge)
    result.update(N="POSITIVE", N_certificate=cert, cursor=None)
    return result


def materialize(certificate, parameters, charge, *, actual_leaves=None):
    """Extract literal names and coordinates at one nonnegative integral point."""
    objects = certificate["object_order"]
    charge((len(objects) + 1) * (12 * (len(parameters) + 1) + 32))
    _require(len(parameters) == len(certificate["directions"]) and
             all(type(t) is int and t >= 0 for t in parameters), "Invalid exact nonnegative affine parameters")
    numeric = (1, *parameters)
    sizes = {v: sum(x * y for x, y in zip(certificate["widths"][v], numeric)) for v in objects}
    n = sum(sizes.values())
    charge(224 * (n + len(objects) + 1) + 256)
    host_of, core = certificate["host_of"], certificate["core"]
    known = set(objects)
    names = {}
    if actual_leaves is not None:
        need = Counter()
        for v, host in host_of.items():
            need[host] += sizes[v]
        supplied = {h: tuple(xs) for h, xs in actual_leaves.items()}
        leaves = [x for xs in supplied.values() for x in xs]
        _require(set(supplied) <= set(core) and len(set(leaves)) == len(leaves) and
                 set(leaves).isdisjoint(core) and all(isinstance(x, str) and x for x in leaves) and
                 all(len(supplied.get(h, ())) == need[h] for h in core), "Wrong actual reconstruction leaf names or quotas")
        choices = {h: iter(supplied.get(h, ())) for h in core}
    else:
        stem = "@D428:"
        while any(v.startswith(stem) for v in known):
            charge(12 * (len(known) + 1))
            stem += ":"
    labels, restored = {}, []
    for slot, v in enumerate(objects):
        if v not in host_of:
            _require(sizes[v] == 1, "A marked structural singleton vanished")
            labels[v] = len(labels)
            continue
        size, host = sizes[v], host_of[v]
        if actual_leaves is None:
            values = () if size == 0 else (v, *(f"{stem}{slot}:{j}" for j in range(1, size)))
        else:
            values = tuple(next(choices[host]) for _ in range(size))
        for x in values:
            labels[x] = len(labels)
            restored.append(_edge(host, x))
        names[v] = values
    skeleton = [_edge(u, v) for u, v in certificate["edge_order"] if u not in host_of and v not in host_of]
    _require(len(labels) == n, "Literal materialization reused an actual vertex name")
    return dict(graph=dict(vertices=sorted(labels), edges=sorted(skeleton + restored)), labels=labels, slot_names=names)
