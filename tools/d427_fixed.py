"""Exact supplied-geometry D427 split frames and named residual completion."""

from collections import deque


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _edge(u, v):
    return tuple(sorted((u, v)))


def _tree(graph):
    vertices = graph["vertices"]
    names = set(vertices)
    actual = set()
    adjacency = {v: [] for v in vertices}
    _require(names and len(vertices) == len(names) and len(graph["edges"]) == len(names) - 1,
             "Invalid named tree inventory")
    for u, v in graph["edges"]:
        item = _edge(u, v)
        _require(u != v and {u, v} <= names and item not in actual, "Invalid or repeated literal tree edge")
        actual.add(item)
        adjacency[u].append(v)
        adjacency[v].append(u)
    order = [vertices[0]]
    seen = {vertices[0]}
    for u in order:
        for v in adjacency[u]:
            if v not in seen:
                seen.add(v)
                order.append(v)
    _require(seen == names, "Disconnected literal tree")
    return names, actual, {v: tuple(sorted(adj)) for v, adj in adjacency.items()}


def _physical(row):
    tv, te, ta = _tree(row["original"])
    qv, qe, qa = _tree(row["Q"])
    bv, be, ba = _tree(row["B"])
    u, v = row["hosts"]
    w = row["w"]
    _require(u < v and _edge(u, v) in te and len(ta[u]) >= 2 and len(ta[v]) >= 2 and w not in tv,
             "Expected the frozen actual nonleaf split edge")
    contraction = {x: w if x in (u, v) else x for x in tv}
    partition = {_edge(contraction[x], contraction[y]) for x, y in te if (x, y) != (u, v)}
    _require(row["contraction_map"] == contraction and set(contraction.values()) == qv and partition == qe,
             "Literal contraction changed")
    pools = row["pools"]
    hosts = {x: t for t in (u, v) for x in pools[t]}
    expected_pendants = {x for x in qa[w] if qa[x] == (w,)}
    _require(set(pools) == {u, v} and len(hosts) == len(pools[u]) + len(pools[v]) and set(hosts) == expected_pendants and
             all(ta[x] == (t,) for x, t in hosts.items()), "Invalid actual merged-leaf ownership")
    _require(qv - set(hosts) == bv and be == {e for e in qe if set(e) <= bv}, "Literal backbone changed")
    offered_components = {c["root"]: c for c in row["components"]}
    _require(len(offered_components) == len(row["components"]) and set(offered_components) == set(ba[w]),
             "Wrong literal component roots")
    branches = []
    for root in sorted(ba[w]):
        c = offered_components[root]
        host = c["host"]
        _require(host in (u, v) and _edge(root, host) in te, "Moved actual component attachment")
        tree = [(w, root)]
        names = {root}
        for prev, x in tree:
            for y in ba[x]:
                if y != prev:
                    tree.append((x, y))
                    names.add(y)
        _require(len(c["vertices"]) == len(names) and set(c["vertices"]) == names,
                 "Wrong literal component membership")
        branches.append((root, host, tuple(tree)))
    return dict(row=row, m=len(te), b=len(qe), u=u, v=v, w=w, bv=bv, tv=tv,
                target_core=tv - set(hosts), hosts=hosts, branches=branches)


def prepare(row, g, charge):
    """Check T1 on a supplied B map and freeze its exact residual owner data."""
    n = len(row["original"]["vertices"])
    charge(48 * n * n + 512)
    cell = _physical(row)
    b = cell["b"]
    _require(isinstance(g, dict) and set(g) == cell["bv"], "Source geometry must name exactly the frozen B")
    cell["g"] = dict(g)
    if any(type(x) is not int or not 0 <= x <= b for x in g.values()) or len(set(g.values())) != len(g):
        return cell | dict(status="GEOMETRY_RANGE")
    root, owner, physical, parent = g[cell["w"]], {}, {}, {}
    for index, (_, host, tree) in enumerate(cell["branches"]):
        for p, x in tree:
            d = abs(g[p] - g[x])
            if d in owner:
                return cell | dict(status="OLD_COLLISION", collision=d)
            owner[d] = (p, x)
            physical[d] = _edge(host if p == cell["w"] else p, x)
            parent[d] = index
    labels = tuple(sorted(set(range(b + 1)) - set(g.values())))
    differences = tuple(sorted(set(range(1, b + 1)) - set(owner)))
    weights = {abs(x - root): x for x in labels}
    if len(weights) != len(labels) or set(weights) != set(differences):
        return cell | dict(status="RESIDUAL_DISTANCE", residual_labels=labels, residual_weights=differences,
                           residual_distances=tuple(abs(x - root) for x in labels))
    canonical = dict(zip(sorted(cell["hosts"]), labels))
    leaf_weight = {leaf: abs(x - root) for leaf, x in canonical.items()}
    fixed = {d: _edge(cell["hosts"][leaf], leaf) for leaf, d in leaf_weight.items()}
    return cell | dict(status="READY", residual_labels=labels, residual_weights=differences, by_weight=weights,
                       canonical=canonical, leaf_weight=leaf_weight, owner=owner,
                       physical=physical, owner_branch=parent, fixed_owners=fixed)


def _top_two(model, c, fixed):
    m, b = model["m"], model["b"]
    uv = (model["u"], model["v"])

    def possible(d):
        if d in model["physical"]:
            return (model["physical"][d],)
        if fixed:
            return (model["fixed_owners"][d],)
        return tuple(_edge(host, leaf) for leaf, host in model["hosts"].items())

    if c >= m - 1:
        return any(set(uv).intersection(e) for e in possible(b))
    return any(e != f and set(e).intersection(f) for e in possible(b) for f in possible(b - 1))


def cut_context(model, c, charge):
    """Compile branch-relative shifted marks and all exact maximum anchors."""
    _require(model["status"] == "READY" and type(c) is int and 1 <= c <= model["m"], "Invalid spectral cut")
    n = model["m"] + 1
    charge(40 * n * n + 256)
    m, b, w = model["m"], model["b"], model["w"]
    g = model["g"]
    offsets = []
    for root, host, tree in model["branches"]:
        potential = {w: 0}
        for p, x in tree:
            diff = g[x] - g[p]
            potential[x] = potential[p] + diff + ((1 if diff > 0 else -1) if abs(diff) >= c else 0)
        del potential[w]
        offsets.append((root, host, potential))
    eligible_f = _top_two(model, c, fixed=True)
    eligible_j = _top_two(model, c, fixed=False)
    if c == m:
        anchors = (0,)
    elif b not in model["owner"]:
        anchors = tuple(sorted({0, m - c}))
    else:
        p, x = model["owner"][b]
        _, host, offsets_at_max = offsets[model["owner_branch"][b]]
        start = c if host == model["v"] else 0
        a, z = offsets_at_max.get(p, 0), offsets_at_max[x]
        starts = (-min(start + sign * a, start + sign * z) for sign in (-1, 1))
        anchors = tuple(sorted({A for A in starts if 0 <= A <= m - c}))
    return dict(model=model, c=c, anchors=anchors, offsets=offsets,
                top_two=dict(F=eligible_f, J=eligible_j))


def _decompose(options, right, charge):
    """A balanced degree-two left incidence graph peels to forced edges and cycles."""
    n = len(right)
    charge(180 * (n + 1) + 64)
    if any(not w for w in options.values()):
        return None, "NO_SLOT_OR_DIFFERENCE"
    outgoing = {v: set() for v in right}
    for label, choices in options.items():
        _require(1 <= len(choices) <= 2, "A resource must have one or two literal neighbors")
        for item in choices:
            outgoing[item].add(label)

    forced = {}
    queue = deque(v for v in right if len(outgoing[v]) <= 1)
    pending = set(options)
    while queue:
        v = queue.popleft()
        if v not in outgoing:
            continue
        offers = outgoing.pop(v)
        if not offers:
            return None, "UNSUPPORTED_SLOT_OR_COMPONENT_BALANCE"
        label = offers.pop()
        forced[label] = v
        pending.remove(label)
        for other in options[label]:
            if other in outgoing:
                outgoing[other].remove(label)
                if len(outgoing[other]) <= 1:
                    queue.append(other)
    if len(outgoing) != len(pending):
        return None, "COMPONENT_BALANCE"
    if any(len(choices) != 2 for choices in outgoing.values()):
        return None, "COMPONENT_BALANCE"
    _require(all(len(options[x]) == 2 and all(v in outgoing for v in options[x]) for x in pending),
             "Residual incidence graph did not consist of cycles")

    cycles = []
    for first in right:
        if first not in outgoing:
            continue
        v, prev, group = first, None, []
        while v in outgoing:
            choices = outgoing.pop(v)
            label = min(choices) if prev is None else next(x for x in choices if x != prev)
            group.append((label, v))
            prev = label
            v = next(x for x in options[label] if x != v)
        _require(v == first, "A degree-two incidence component did not close")
        cycles.append(group)
    return (forced, cycles), None


def r226(labels, differences, u, v, quota_u, charge):
    """R226 integral quota projection and exact label-value/physical-host extraction."""
    size = len(labels)
    charge(140 * (size + 1) + 128)
    _require(type(u) is int and type(v) is int and u < v and type(quota_u) is int and 0 <= quota_u <= size and
             len(set(labels)) == size == len(differences) == len(set(differences)) and
             all(type(x) is int for x in labels) and all(type(d) is int and d > 0 for d in differences) and
             not ({u, v} & set(labels)), "Invalid R226 reserved palettes")
    labels, differences = tuple(sorted(labels)), tuple(sorted(differences))
    available = set(differences)
    tags = {}
    for x in labels:
        possible = {}
        for side, h in enumerate((u, v)):
            d = abs(x - h)
            if d in available:
                possible.setdefault(d, []).append(side)
        tags[x] = possible
    outcome, reason = _decompose({x: tuple(sorted(tags[x])) for x in labels}, differences, charge)
    if outcome is None:
        return dict(status=reason, assign=None)
    forced, cycles = outcome
    midpoint = []
    result = {}
    for x, d in forced.items():
        choices = tags[x][d]
        if len(choices) == 2:
            midpoint.append((x, d))
        else:
            result[x] = (choices[0], d)
    _require(len(midpoint) <= 1 and all(len(group) == 2 for group in cycles),
             "Two-host difference geometry violated its midpoint/parallel-pair theorem")
    a0 = sum(side == 0 for side, _ in result.values())
    surplus = quota_u - a0
    pairs, use_mid = divmod(surplus, 2)
    projection = dict(A0=a0, pairs=len(cycles), midpoint=len(midpoint), quota_u=quota_u)
    if pairs < 0 or pairs > len(cycles) or use_mid > len(midpoint):
        return dict(status="QUOTA_PROJECTION", assign=None, projection=projection)
    for i, group in enumerate(cycles):
        side = 0 if i < pairs else 1
        for x, _ in group:
            d = next(d for d, row in tags[x].items() if side in row)
            result[x] = (side, d)
    if midpoint:
        x, d = midpoint[0]
        result[x] = (0 if use_mid else 1, d)
    _require(len(result) == size and len({d for _, d in result.values()}) == size and
             sum(side == 0 for side, _ in result.values()) == quota_u, "R226 integral extraction failed")
    return dict(status="POSITIVE", assign=result, projection=projection)


def _finish(model, c, A, target, charge, fixed, detail):
    m, u, v, w = (model[k] for k in ("m", "u", "v", "w"))
    g = model["g"]
    _require(type(c) is int and 1 <= c <= m and type(A) is int and 0 <= A <= m - c and
             set(target) == model["target_core"], "Invalid named split geometry")
    charge(28 * (m + 1) + 128)
    if (target[u] != A or target[v] != A + c or
            any(type(x) is not int or not 0 <= x <= m for x in target.values()) or
            len(set(target.values())) != len(target)):
        detail["reason"] = "TARGET_CORE_RANGE_OR_COLLISION"
        return None
    orientation = []
    for root, host, tree in model["branches"]:
        eps = None
        for p, x in tree:
            old = g[x] - g[p]
            new = target[x] - target[host if p == w else p]
            expected = old + ((1 if old > 0 else -1) if abs(old) >= c else 0)
            if eps is None:
                eps = 1 if new == expected else -1
            if new != eps * expected:
                detail["reason"] = "SPECTRAL_WEIGHT_OR_COMPONENT_SIGN"
                return None
        orientation.append((root, host, eps))
    vacancy = tuple(sorted(set(range(m + 1)) - set(target.values())))
    payments = tuple(d + (d >= c) for d in model["residual_weights"])
    allowed = set(vacancy)
    source = g.copy()
    completion = target.copy()
    allocation = []
    if fixed:
        choices = {}
        for leaf, host in sorted(model["hosts"].items()):
            old = model["leaf_weight"][leaf]
            d = old + (old >= c)
            choices[leaf] = tuple(x for x in (target[host] - d, target[host] + d) if x in allowed)
        out, reason = _decompose(choices, vacancy, charge)
        if out is None:
            detail["reason"] = reason
            return None
        assignment, cycles = out
        for group in cycles:
            assignment.update(group)
        source.update(model["canonical"])
    else:
        out = r226(vacancy, payments, A, A + c, len(model["row"]["pools"][u]), charge)
        detail["projection"] = out.get("projection")
        if out["assign"] is None:
            detail["reason"] = out["status"]
            return None
        slots = ([], [])
        for x, (side, _) in sorted(out["assign"].items()):
            slots[side].append(x)
        assignment = {leaf: x for side, host in enumerate((u, v))
                      for leaf, x in zip(sorted(model["row"]["pools"][host]), slots[side], strict=True)}
    for leaf, x in sorted(assignment.items()):
        host = model["hosts"][leaf]
        d = abs(x - target[host])
        old = d - (d > c)
        y = model["by_weight"][old]
        if fixed:
            _require(source[leaf] == y, "Fixed physical leaf lost its old difference owner")
        source[leaf], completion[leaf] = y, x
        allocation.append(dict(leaf=leaf, host=host, source_label=y, source_weight=old, target_label=x, target_weight=d))
    return dict(source=source, target=completion, c=c, A=A, orientations=orientation, allocation=allocation,
                residual=dict(source_labels=model["residual_labels"], source_weights=model["residual_weights"],
                              target_labels=vacancy, target_weights=payments), projection=detail.get("projection"))


def finish(row, g, c, A, target_nonpendant, charge, *, fixed=False, prepared=None, detail=None):
    """Complete one supplied physical placement, also used by the joint A lane."""
    if prepared is None:
        model = prepare(row, g, charge)
    else:
        charge(25 * (prepared["m"] + 1))
        _require(prepared["row"] is row and prepared["g"] == g,
                 "Prepared geometry is bound to a different actual split or B map")
        model = prepared
    detail = {} if detail is None else detail
    if model["status"] != "READY":
        detail["reason"] = model["status"]
        return None
    return _finish(model, c, A, target_nonpendant, charge, fixed, detail)


def solve_frame(cut, A, charge, *, lanes=("F", "J"), progress=None):
    """Visit one shared complete orientation prefix, stopping each lane when sound."""
    model, c = cut["model"], cut["c"]
    _require(type(A) is int and A in cut["anchors"] and len(set(lanes)) == len(lanes) and set(lanes) <= {"F", "J"},
             "Wrong admitted cut/anchor or lane")
    result = {} if progress is None else progress
    result.update(F="UNENTERED", J="UNENTERED", F_positive=None, J_positive=None, c=c, A=A, states=0,
                  placements=0, cursor=None, failures={})
    for lane in lanes:
        result[lane] = "PENDING" if cut["top_two"][lane] else "EXHAUSTED"
        if result[lane] == "EXHAUSTED":
            result["failures"][lane] = {"TOP_TWO_OWNERS": 1}
    if all(result[lane] != "PENDING" for lane in lanes):
        return result

    m, b, w, u, v = (model[k] for k in ("m", "b", "w", "u", "v"))
    fixed_hosts = {u: A, v: A + c}
    used = (1 << A) | (1 << (A + c))
    result["cursor"] = dict(action="component_compilation", choices=())
    charge(85 * (m + 1) + 256)
    options = []
    for i, (_, host, potential) in enumerate(cut["offsets"]):
        available = []
        for eps in (-1, 1):
            positions = {x: fixed_hosts[host] + eps * f for x, f in potential.items()}
            values = set(positions.values())
            if len(values) != len(positions) or any(not 0 <= x <= m or x in fixed_hosts.values() for x in values):
                continue
            if c < m and model["owner_branch"].get(b) == i:
                p, x = model["owner"][b]
                if {fixed_hosts[host] if p == w else positions[p], positions[x]} != {0, m}:
                    continue
            available.append((eps, positions, sum(1 << x for x in values)))
        options.append(available)
    if any(not row for row in options):
        for lane in lanes:
            if result[lane] == "PENDING":
                result[lane] = "EXHAUSTED"
                result["failures"][lane] = {"NO_COMPONENT_OPTION": 1}
        result["cursor"] = None
        return result

    signs = []
    target = dict(fixed_hosts)

    def pending():
        return any(result[lane] == "PENDING" for lane in lanes)

    def visit(index, occupied):
        result["cursor"] = dict(action="orientation_state", choices=tuple(signs), entered=False)
        charge(2 * (m + 1) + 32, states=1)
        result["states"] += 1
        result["cursor"]["entered"] = True
        if index == len(options):
            result["placements"] += 1
            for lane in ("F", "J"):
                if result[lane] != "PENDING":
                    continue
                result["cursor"] = dict(action="pendant_completion", lane=lane, choices=tuple(signs), entered=True)
                detail = {}
                witness = _finish(model, c, A, target, charge, lane == "F", detail)
                if witness is None:
                    failures = result["failures"].setdefault(lane, {})
                    reason = detail["reason"]
                    failures[reason] = failures.get(reason, 0) + 1
                else:
                    result[lane], result[lane + "_positive"] = "POSITIVE", witness
                    if lane == "F" and result["J"] == "PENDING":
                        result["J"] = "INHERITED_F"
            return
        for sign, positions, payment in options[index]:
            result["cursor"] = dict(action="orientation_candidate", choices=tuple(signs), candidate=sign, entered=False)
            charge(2 * len(positions) + 24)
            result["cursor"]["entered"] = True
            if payment & occupied:
                continue
            signs.append(sign)
            target.update(positions)
            visit(index + 1, occupied | payment)
            for x in positions:
                del target[x]
            signs.pop()
            if not pending():
                return

    visit(0, used)
    for lane in lanes:
        if result[lane] == "PENDING":
            result[lane] = "EXHAUSTED"
    result["cursor"] = None
    return result
