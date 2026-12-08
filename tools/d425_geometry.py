"""Independently select D425 shell coordinates on a frozen physical shell."""

from collections import Counter
from hashlib import sha256

from d423_inputs import adjacency, encode, induced, nonleaf, require, verify_certificate


def geometry_charge(order):
    """Reserve one shell's at-most-eight selectors and their exact checks."""
    return 512 * order**2 + 4096


def shell_scope(row, shell):
    graph, H = row["Q"], shell["H"]
    adj = adjacency(graph)
    core = nonleaf(adj)
    names = set(H["vertices"])
    spine = shell["spine"]
    path = set(spine)
    included = set(shell["included"])
    require(core and path <= core and len(path) == len(spine) and spine and
            all(v in adj[u] for u, v in zip(spine, spine[1:])), "Invalid actual shell spine")
    require(len(included) == len(shell["included"]) and included <= set(adj) - core and
            all(adj[v][0] in path for v in included), "Invalid included physical leaves")
    require(names == core | included and H == induced(graph, names), "Wrong literal shell")
    marked = {v for edge in row.get("restored", ()) for v in edge}
    require(set(shell["selected_marked"]) == included & marked, "Incorrect shell marked membership")

    singletons = [(v, adj[v][0]) for v in sorted(set(adj) - names)]
    require(all(len(adj[v]) == 1 and host in core for v, host in singletons),
            "An exterior component is not an actual pendant at its recorded host")
    quotas = Counter(host for _, host in singletons)
    require(dict(quotas) == shell["quotas"], "Exterior quota differs from actual remaining leaves")
    h_adj = adjacency(H)
    require(nonleaf(h_adj) <= path, "The supplied path omits a shell nonleaf")
    blocks = {u: tuple(sorted(v for v in h_adj[u] if v not in path)) for u in spine}
    require({v for siblings in blocks.values() for v in siblings} == names - path and
            all(h_adj[v] == (u,) for u, siblings in blocks.items() for v in siblings),
            "Only actual off-spine siblings can change shell ranks")
    return blocks, singletons, quotas, marked


def sweep_shell(spine, blocks):
    """Use the D290 alternating-extreme recurrence on the issued directed path."""
    mark = {spine[0]: 0}
    lo, hi = 1, len(spine) + sum(map(len, blocks.values())) - 1
    last = None
    for j, u in enumerate(spine):
        forward = spine[j + 1:j + 2]
        for v in (*blocks[u], *forward):
            if j % 2:
                mark[v] = lo
                lo += 1
            else:
                mark[v] = hi
                hi -= 1
            last = (u, v)
    require(lo == hi + 1, "D290 shell slots were not fully consumed")
    cut = 1 if last is None else min(mark[v] for v in last) + 1
    for siblings in blocks.values():
        ranks = sorted(mark[v] for v in siblings)
        require(not ranks or (ranks == list(range(ranks[0], ranks[-1] + 1)) and
                             (ranks[0] < cut) == (ranks[-1] < cut)),
                "An off-path block is not a consecutive slot interval on one side")
    return mark, cut


def offset(rank, cut):
    return cut - 1 - rank if rank < cut else rank - cut


def weighted_sum(labels, cut, coefficients):
    return sum(coefficients.get(v, 0) * offset(rank, cut) for v, rank in labels.items())


def extremum(labels, cut, blocks, coefficients, maximize=False):
    result = labels.copy()
    direction = 1 if maximize else -1
    for siblings in blocks.values():
        names = sorted(siblings, key=lambda v: (direction * coefficients.get(v, 0), v))
        ranks = sorted((labels[v] for v in siblings), key=lambda rank: offset(rank, cut))
        result.update(zip(names, ranks))
    return result


def opposite(labels, cut, blocks, coefficients):
    """Return the closest opposite-parity assignment to a sorted extremum."""
    exchanges = []
    for u, siblings in blocks.items():
        names = sorted(siblings, key=lambda v: offset(labels[v], cut))
        for v, w in zip(names, names[1:]):
            change = abs(coefficients.get(v, 0) - coefficients.get(w, 0))
            if change % 2:
                exchanges.append((change, u, v, w))
    if not exchanges:
        return None, None
    change, parent, v, w = min(exchanges)
    result = labels.copy()
    result[v], result[w] = result[w], result[v]
    return result, dict(cost=change, parent=parent, names=[v, w])


def progression(blocks, quotas, least, greatest):
    """Recognize the exact common two-level step, including constant blocks."""
    steps = set()
    for siblings in blocks.values():
        levels = sorted({quotas[v] for v in siblings})
        if len(levels) > 2:
            return None
        if len(levels) == 2:
            steps.add(levels[1] - levels[0])
    if len(steps) > 1:
        return None
    return dict(first=least, last=greatest, step=next(iter(steps), 0))


def side_totals(labels, cut, singletons, rare_lower):
    rare = []
    common = []
    for v, u in singletons:
        (rare if (labels[u] < cut) == rare_lower else common).append((offset(labels[u], cut), v, u))
    return rare, common


def side_domain(s, beta, delta):
    bound = min(beta - 2, 2 * s - beta)
    passes = (beta - delta) % 2 == 0 and 0 <= delta <= bound
    return dict(beta=beta, delta=delta, bound=bound, valid=passes,
                t=(beta - delta) // 2 if passes else None,
                y=(beta + delta) // 2 if passes else None)


def select_one_side(seed, cut, blocks, singletons, quotas, rare_lower):
    rare, _ = side_totals(seed, cut, singletons, rare_lower)
    if len(rare) != 1:
        return None, dict(status="INAPPLICABLE", incidences=len(rare))
    _, leaf, host = rare[0]
    coefficients = {v: q for v, q in quotas.items() if (seed[v] < cut) != rare_lower}
    least = extremum(seed, cut, blocks, coefficients)
    opposite_parity, change = opposite(least, cut, blocks, coefficients)
    minimum = weighted_sum(least, cut, coefficients)
    by_parity = {minimum % 2: (minimum, least)}
    if opposite_parity is not None:
        next_sum = minimum + change["cost"]
        by_parity[next_sum % 2] = (next_sum, opposite_parity)

    siblings = next((names for names in blocks.values() if host in names), (host,))
    trials = []
    choice = None
    for rank in sorted(seed[v] for v in siblings):
        beta = len(singletons) + 1 + offset(rank, cut)
        domain = dict(beta=beta, delta=None, bound=min(beta - 2, 2 * len(singletons) - beta), valid=False)
        available = by_parity.get(beta % 2)
        if available is not None:
            delta, proposal = available
            domain = side_domain(len(singletons), beta, delta)
            if domain["valid"] and choice is None:
                choice = proposal.copy()
                other = next(v for v in siblings if proposal[v] == rank)
                choice[host], choice[other] = choice[other], choice[host]
        trials.append(dict(rank=rank, **domain))
    evidence = dict(status="GENERATED" if choice is not None else "EXACT_NO_GEOMETRY", host=host,
                    leaf=leaf, trials=trials, minimum_by_parity={p: v[0] for p, v in by_parity.items()})
    return choice, evidence


def independent_source(row, labels, cut, singletons, marked, materialize):
    """Materialize a fixed-map one-sided or one-rare-incidence construction."""
    s = len(singletons)
    assignment = {}
    evidence = {}
    mechanism = None
    for rare_lower in (True, False):
        rare, common = side_totals(labels, cut, singletons, rare_lower)
        name = "ONE_LOWER" if rare_lower else "ONE_UPPER_REFLECTED"
        if len(rare) == 1:
            eta, v, _ = rare[0]
            domain = side_domain(s, s + 1 + eta, sum(e for e, _, _ in common))
            evidence[name] = domain
            if domain["valid"] and mechanism is None:
                mechanism = name
                if materialize:
                    t, y = domain["t"], domain["y"]
                    assignment[t] = v
                    for e, w, _ in sorted(common):
                        if e:
                            assignment[y] = w
                            y -= e
                    require(y == t, "An independent shell cycle did not return to its first index")
                    remaining = sorted(set(range(1, s + 1)) - assignment.keys())
                    assignment.update(zip(remaining, sorted(w for e, w, _ in common if e == 0)))
        elif not rare and not any(e for e, _, _ in common) and mechanism is None:
            mechanism = ("EMPTY" if s == 0 else "ALL_UPPER_IDENTITY" if rare_lower else "ALL_LOWER_REVERSAL")
            if materialize:
                assignment.update(enumerate(sorted(v for _, v, _ in common), 1))
    if mechanism is None:
        return None, evidence

    if not materialize:
        return dict(mechanism=mechanism, construction="exact quota-only arithmetic"), evidence

    require(set(assignment) == set(range(1, s + 1)) and len(set(assignment.values())) == s,
            "Incomplete independent quotient rank permutation")
    hosts = dict(singletons)
    class_key = {v: (u, v if v in marked else "") for v, u in singletons}
    classes = {key: i for i, key in enumerate(sorted(set(class_key.values())))}
    source = {v: x + s * (x >= cut) for v, x in labels.items()}
    allocated = []
    for i, v in sorted(assignment.items()):
        u = hosts[v]
        rank = source[u] + (i if labels[u] < cut else -i)
        require(cut <= rank < cut + s, "Independent named quotient label escaped the exterior interval")
        source[v] = rank
        allocated.append((i, v, u, rank))
    require(verify_certificate(row["Q"], source)["valid"], "The independent shell source did not verify")
    return dict(mechanism=mechanism, labels=source, orientation=0, allocated=allocated,
                word=[classes[class_key[v]] for _, v, _, _ in allocated]), evidence


def geometry_maps(row, shell, meter, *, materialize=True):
    """Precharge and generate the eight permitted policies, retaining aliases."""
    charge = geometry_charge(len(row["Q"]["vertices"]))
    meter.tick(charge)
    blocks, singletons, quotas, marked = shell_scope(row, shell)
    s = len(singletons)
    seed, cut = sweep_shell(shell["spine"], blocks)
    coefficients = {v: (q if seed[v] < cut else -q) for v, q in quotas.items()}
    lower = sum(q for v, q in quotas.items() if seed[v] < cut)
    bound = lower * (s - lower)
    reversed_blocks = seed.copy()
    for siblings in blocks.values():
        reversed_blocks.update(zip(siblings, (seed[v] for v in reversed(siblings))))
    low = extremum(seed, cut, blocks, coefficients)
    high = extremum(seed, cut, blocks, coefficients, maximize=True)
    low_odd, low_exchange = opposite(low, cut, blocks, coefficients)
    high_odd, high_exchange = opposite(high, cut, blocks, coefficients)
    one_lower, low_side = select_one_side(seed, cut, blocks, singletons, quotas, rare_lower=True)
    one_upper, high_side = select_one_side(seed, cut, blocks, singletons, quotas, rare_lower=False)
    proposals = (
        ("canonical", seed, {}),
        ("reversed", reversed_blocks, {}),
        ("moment_min", low, {}),
        ("moment_max", high, {}),
        ("odd_above_min", low_odd, low_exchange or {"status": "PARITY_INVARIANT"}),
        ("odd_below_max", high_odd, high_exchange or {"status": "PARITY_INVARIANT"}),
        ("one_lower", one_lower, low_side),
        ("one_upper", one_upper, high_side),
    )
    selectors, geometries = [], {}
    for selector, labels, details in proposals:
        if labels is None:
            selectors.append(dict(selector=selector, **details))
            continue
        moment = weighted_sum(labels, cut, coefficients)
        expanded = {v: rank + s * (rank >= cut) for v, rank in labels.items()}
        identity = dict(row=row["key"], h=expanded, a=cut, s=s, singletons=singletons)
        digest = sha256(encode(identity)).hexdigest()
        alias = digest in geometries
        if not alias:
            require(verify_certificate(shell["H"], labels)["valid"] and
                    all((labels[u] < cut) != (labels[v] < cut) for u, v in shell["H"]["edges"]),
                    "The selected actual shell is not alpha-graceful")
            independent, side_checks = independent_source(row, labels, cut, singletons, marked, materialize)
            parity = (moment - lower * (s + 1)) % 2 == 0
            geometries[digest] = dict(
                digest=digest, h=expanded, a=cut, s=s, d=0, g={}, component=None, pool=list(range(1, s + 1)),
                singletons=singletons, prior=None, shell_id=shell["id"], shell_labels=labels,
                aliases=[], moment=dict(lower=lower, value=moment, bound=bound,
                                        parity=parity, necessary=parity and abs(moment) <= bound),
                side_checks=side_checks, independent=independent)
        lane = ("C" if shell["included"] else "A") if selector == "canonical" else (
            "D" if shell["included"] else "B")
        geometries[digest]["aliases"].extend(dict(policy, lane=lane, selector=selector, shell_id=shell["id"])
                                               for policy in shell["aliases"])
        selectors.append(dict(details, selector=selector, digest=digest, moment=moment,
                              status="ALIAS" if alias else "GENERATED"))
    least, greatest = weighted_sum(low, cut, coefficients), weighted_sum(high, cut, coefficients)
    return dict(geometries=list(geometries.values()), selectors=selectors, charged_ops=charge,
                moment_progression=progression(blocks, quotas, least, greatest))
