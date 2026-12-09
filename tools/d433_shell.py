"""Exact source-only alpha and strict compensated shell selectors."""

from collections import Counter, defaultdict


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def prepare(graph, charge):
    """Bind the literal named outer tree, without any grafted target."""
    vertices = tuple(graph["vertices"])
    n = len(vertices)
    charge(64 * (n + 1)**2 + 256)
    _require(n and all(isinstance(v, str) and v for v in vertices) and len(set(vertices)) == n,
             "Invalid actual outer vertex inventory")
    names = tuple(sorted(vertices))
    at = {v: i for i, v in enumerate(names)}
    links = [set() for _ in names]
    owners = set()
    for u, v in graph["edges"]:
        _require(u in at and v in at and u != v, "False actual outer edge")
        a, b = sorted((at[u], at[v]))
        _require((a, b) not in owners, "Repeated actual outer edge")
        owners.add((a, b))
        links[a].add(b)
        links[b].add(a)
    _require(len(owners) == n - 1, "Outer graph does not have the actual tree edge count")
    queue = [0]
    phases = {0: 0}
    for i in queue:
        for j in sorted(links[i]):
            if j not in phases:
                phases[j] = 1 - phases[i]
                queue.append(j)
            else:
                _require(phases[i] != phases[j], "Actual outer edge violates the tree bipartition")
    _require(len(phases) == n, "Disconnected actual outer tree")
    return dict(names=names, at=at, edges=tuple(sorted(owners)), links=tuple(tuple(sorted(x)) for x in links),
                sides=tuple(tuple(i for i in range(n) if phases[i] == phase) for phase in (0, 1)),
                order=tuple(sorted(range(n), key=lambda i: (-len(links[i]), names[i]))), m=n - 1)


def _named(outer, labels):
    return dict(zip(outer["names"], labels))


def _check_labels(outer, labels):
    _require(set(labels) == set(outer["names"]) and all(type(x) is int for x in labels.values()) and
             sorted(labels.values()) == list(range(outer["m"] + 1)), "Altered actual outer label inventory")
    return [labels[v] for v in outer["names"]]


def residue_chains(non_crossing_payments, n, m):
    """Exact missing and duplicate endpoints of the raw, not corrected, inventory."""
    keys = tuple(non_crossing_payments)
    _require(type(n) is int and n > 0 and type(m) is int and m >= 0 and
             all(type(j) is int and 1 <= j <= m - n for j in keys) and len(set(keys)) == len(keys),
             "Invalid distinct corrected noncrossing inventory")
    actual = set(keys)
    result = []
    for start in sorted(j for j in actual if j - n not in actual):
        run = [start]
        while run[-1] + n in actual:
            run.append(run[-1] + n)
        result.append(dict(residue=start % n, corrected=run, missing=start, duplicate=run[-1] + n))
    return result


def evaluate_compensated(outer, donor, labels, n, charge):
    """Check one literal strict-shell certificate and its exact moment."""
    m = outer["m"]
    charge(256 + 128 * (m + 1)**2)
    _require(donor in outer["at"] and type(n) is int and n > 0, "Invalid physical graft host or insertion size")
    coords = _check_labels(outer, labels)
    p = labels[donor] + 1
    rows, removed = [], []
    for i, j in outer["edges"]:
        x, y = sorted((coords[i], coords[j]))
        d = y - x
        crossing = x < p <= y
        delta = d if crossing else d - n
        e = outer["names"][i], outer["names"][j]
        rows.append(dict(edge=e, raw=d, crossing=crossing, compensated=delta))
        if not crossing:
            removed.append((e, delta))
    r = len(removed)
    raw = sorted(row["raw"] for row in rows)
    compensated = sorted(row["compensated"] for row in rows)
    total, target = sum(raw), m * (m + 1) // 2
    moment = dict(raw_sum=total, corrected_sum=sum(compensated), target_sum=target, excess=total-target,
                  noncrossing_count=r, required_excess=n*r)
    prefix = dict(status="REJECTED", donor=donor, cut=p, n=n, labels=dict(labels), rows=rows,
                  raw_spectrum=raw, compensated_spectrum=compensated, moment=moment)
    if not r:
        return prefix | dict(reason="NOT_STRICT")
    if total - target != n*r:
        return prefix | dict(reason="MOMENT")
    if compensated != list(range(1, m+1)):
        return prefix | dict(reason="COMPENSATED_PALETTE")
    chains = residue_chains([delta for _, delta in removed], n, m)
    terms = Counter(raw)
    _require(sorted(row["missing"] for row in chains) == [d for d in range(1,m+1) if not terms[d]] and
             sorted(row["duplicate"] for row in chains) ==
             [d for d in range(1,m+1) for _ in range(max(0, terms[d]-1))],
             "Defect-chain endpoints do not explain the literal raw inventory")
    return prefix | dict(status="POSITIVE", noncrossing=removed, residue_chains=chains)


def _finish_report(report, counts, requests, success, capped):
    report["counts"] = dict(counts)
    if success:
        report.update(status="ALL_FOUND", cursor=None)
    elif not capped:
        report.update(status="EXHAUSTED", cursor=None)
    for entry in requests:
        if entry["status"] == "UNRESOLVED":
            entry["status"] = "INCOMPLETE" if capped else "EXHAUSTED"
    return report


def alpha(outer, donors, charge, *, cap_type=(), progress=None):
    """Find the unpinned alpha witness and the requested actual facing witnesses."""
    donors = tuple(donors)
    _require(len(set(donors)) == len(donors) and set(donors) <= set(outer["names"]),
             "Wrong actual alpha donor roster")
    report = {} if progress is None else progress
    names, m = outer["names"], outer["m"]
    labels = [-1] * (m+1)
    counts = Counter()
    unpinned = dict(status="UNRESOLVED")
    requested = {name: dict(status="UNRESOLVED") for name in donors}
    outstanding = {outer["at"][name] for name in donors}
    report.clear()
    orientations = [dict(orientation=i, status="UNENTERED") for i in (0,1)]
    report.update(status="INCOMPLETE", unpinned=unpinned, donors=requested, orientations=orientations, cursor=None)
    success = capped = False
    orientation = None
    try:
        charge(256 + 80 * (m + 1))
        for phase in (0,1):
            low, high = outer["sides"][phase], outer["sides"][1-phase]
            p = len(low)
            scope = orientations[phase]
            scope.update(low=[names[v] for v in low], high=[names[v] for v in high],
                         cut=p, eligible=[names[v] for v in low if names[v] in requested], counts={})
            if not low or (unpinned["status"] == "POSITIVE" and not outstanding.intersection(low)):
                scope["status"] = "UNENTERED_NO_REMAINING_QUERY"
                continue
            orientation = scope
            scope["status"] = "ENTERED"
            local = Counter()
            low_set = set(low)
            domain = [(1 << p) - 1 if v in low_set else ((1 << (m+1)) - (1 << p))
                      for v in range(m+1)]
            rank_order = outer["order"]

            def visit(depth, available, weights, facing):
                if unpinned["status"] == "POSITIVE" and (
                        (facing is not None and facing not in outstanding) or
                        (facing is None and not outstanding.intersection(low))):
                    report["cursor"] = dict(action="resolved_facing_subtree", orientation=phase, depth=depth,
                                            facing=facing, used_weights=weights)
                    charge(42 + 10 * len(low))
                    local["resolved_facing_subtree"] += 1
                    return False
                if depth == len(rank_order):
                    report["cursor"] = dict(action="witness", orientation=phase, depth=depth, facing=facing,
                                            used_weights=weights)
                    charge(256 + 104 * (m+1),1)
                    local["witness"] += 1
                    witness = dict(labels=_named(outer, labels), cut=p, orientation=phase,
                                   low=scope["low"], high=scope["high"], donor=names[facing],
                                   rows=[dict(edge=(names[u], names[v]), raw=abs(labels[u]-labels[v]))
                                         for u,v in outer["edges"]])
                    if unpinned["status"] != "POSITIVE":
                        unpinned.update(status="POSITIVE", witness=witness)
                    if facing in outstanding:
                        requested[names[facing]].update(status="POSITIVE", witness=witness)
                        outstanding.remove(facing)
                    return not outstanding
                v = rank_order[depth]
                unused = available & domain[v]
                while unused:
                    bit = unused & -unused
                    unused -= bit
                    value = bit.bit_length()-1
                    report["cursor"] = dict(action="rank_attempt", orientation=phase, depth=depth, vertex=names[v],
                                            rank=value, facing=facing, used_weights=weights)
                    charge(62 + 26 * len(outer["links"][v]),1)
                    local["rank_attempt"] += 1
                    if value == p-1 and unpinned["status"] == "POSITIVE" and v not in outstanding:
                        local["irrelevant_facing_rank"] += 1
                        continue
                    new_weights = weights
                    for neighbor in outer["links"][v]:
                        if labels[neighbor] < 0:
                            continue
                        payment = 1 << (abs(value-labels[neighbor])-1)
                        if new_weights & payment:
                            local["repeated_difference"] += 1
                            break
                        new_weights |= payment
                    else:
                        labels[v] = value
                        if visit(depth+1, available ^ bit, new_weights, v if value == p-1 else facing):
                            return True
                        labels[v] = -1
                return False

            try:
                success = visit(0,(1 << (m+1))-1,0,None)
                scope["status"] = "STOPPED_ALL_FOUND" if success else "RELEVANT_REQUESTS_EXHAUSTED"
            finally:
                scope["counts"] = dict(local)
                counts.update(local)
            if success:
                break
    except cap_type as exc:
        capped = True
        report["reason"] = str(exc)
        if orientation is not None:
            orientation["status"] = "INCOMPLETE"
        report["cursor"] = (report["cursor"] or dict(action="initialization")) | dict(
            prefix={v:x for v,x in zip(names,labels) if x>=0})
    return _finish_report(report, counts, [unpinned, *requested.values()], success, capped)


def compensated(outer, donor, sizes, charge, *, cap_type=(), progress=None):
    """Joint strict selector with literal named cuts and exact per-size exposure masks."""
    sizes = tuple(sorted(sizes))
    _require(donor in outer["at"] and sizes and len(set(sizes)) == len(sizes) and
             all(type(n) is int and n>0 for n in sizes), "Wrong actual compensated donor or insertion-size roster")
    names, m = outer["names"], outer["m"]
    donor_id = outer["at"][donor]
    order = tuple(v for v in outer["order"] if v != donor_id)
    k = len(sizes)
    labels = [-1] * (m+1)
    bits = tuple(1 << i for i in range(k))
    full_masks = (0,) * k
    survivors = sum(bits)
    requested = {str(n):dict(status="UNRESOLVED") for n in sizes}
    scope = {p:dict(cut=p, status="UNENTERED", sizes={str(n):"UNENTERED" for n in sizes})
             for p in range(1,m+2)}
    report = {} if progress is None else progress
    report.clear()
    report.update(status="INCOMPLETE", donor=donor, sizes=requested, mask_size_order=list(sizes),
                  cuts=list(scope.values()), counts={}, adverse={}, cursor=None)
    counts = Counter()
    success = capped = False
    current = None
    pending_payments = full_masks
    try:
        charge(256 + 100 * (m+1) * k)
        for p, cut in scope.items():
            current = cut
            report["cursor"] = dict(action="cut_entry", cut=p, unresolved_mask=survivors)
            charge(160 + 92 * k,1)
            counts["cuts"] += 1
            cut["status"] = "ENTERED"
            caps = tuple(max(0,max(p-1,m-p)-n) for n in sizes)
            cut["capacities"] = caps
            start_mask = 0
            for i,(n,bit) in enumerate(zip(sizes,bits)):
                if not survivors & bit:
                    cut["sizes"][str(n)] = "UNENTERED_ALREADY_WITNESSED"
                elif caps[i] == 0 or p == m+1:
                    cut["sizes"][str(n)] = "CAPACITY_EXCLUDED"
                else:
                    cut["sizes"][str(n)] = "ENTERED"
                    start_mask |= bit
            if not start_mask:
                cut["status"] = "CAPACITY_OR_RESOLVED"
                continue
            labels[donor_id] = p-1
            local, entered, accepted, completions = Counter(), Counter(), Counter(), Counter()
            drops = defaultdict(Counter)
            cut["entered_mask"] = start_mask

            def visit(depth, available, active, used, raw_total, r):
                nonlocal survivors, pending_payments
                active &= survivors
                if not active:
                    return
                if depth == len(order):
                    pending_payments = used
                    report["cursor"] = dict(action="complete_moment", cut=p, depth=depth, active_mask=active,
                                            raw_sum=raw_total, noncrossing=r)
                    charge(128+42*k,1)
                    local["complete_moment"] += 1
                    completions[active] += 1
                    if r == 0:
                        drops["NOT_STRICT"][active] += 1
                        return
                    excess = raw_total - m*(m+1)//2
                    n, residue = divmod(excess,r)
                    _require(residue == 0 and n in sizes and active & bits[sizes.index(n)],
                             "Completed corrected palette violates exact insertion moment")
                    candidate = evaluate_compensated(outer, donor, _named(outer,labels), n, charge)
                    _require(candidate["status"] == "POSITIVE", "Strict selector disagrees with literal positive checker")
                    requested[str(n)].update(status="POSITIVE", witness=candidate)
                    cut["sizes"][str(n)] = "POSITIVE"
                    survivors &= ~bits[sizes.index(n)]
                    local["witness"] += 1
                    return

                v = order[depth]
                unused = available
                while unused and active & survivors:
                    bit = unused & -unused
                    unused -= bit
                    value = bit.bit_length()-1
                    mask = active & survivors
                    pending_payments = used
                    report["cursor"] = dict(action="rank_attempt", cut=p, depth=depth, vertex=names[v], rank=value,
                                            active_mask=mask, raw_sum=raw_total, noncrossing=r)
                    charge(86 + 24*k + (28 + 19*k)*len(outer["links"][v]),1)
                    local["rank_attempt"] += 1
                    entered[mask] += 1
                    closed = [(u,abs(value-labels[u]),(value<p)==(labels[u]<p))
                              for u in outer["links"][v] if labels[u]>=0]
                    count = r + sum(flag for _,_,flag in closed)
                    payments = list(used)
                    surviving = mask
                    for i,(n,key) in enumerate(zip(sizes,bits)):
                        if not mask & key:
                            continue
                        if count > caps[i]:
                            reason, bad = "NONCROSSING_CAPACITY", dict(actual=count, bound=caps[i])
                        else:
                            reason = None
                            for u,d,same in closed:
                                delta = d-n if same else d
                                if not 1 <= delta <= m:
                                    reason = "CORRECTED_RANGE"
                                elif payments[i] & (1 << (delta-1)):
                                    reason = "REPEATED_CORRECTED"
                                if reason is not None:
                                    bad = dict(edge=tuple(sorted((names[v],names[u]))), raw=d,
                                               crossing=not same, corrected=delta, used_mask=payments[i])
                                    break
                                payments[i] |= 1 << (delta-1)
                        if reason is not None:
                            surviving &= ~key
                            drops[reason][key] += 1
                            slot = f"{n}:{reason}"
                            if slot not in report["adverse"]:
                                report["adverse"][slot] = (report["cursor"] | bad |
                                    dict(n=n, prefix={name:x for name,x in zip(names,labels) if x>=0}))
                    if surviving:
                        accepted[surviving] += 1
                        labels[v] = value
                        # Earlier choices removed from the loop's iterator remain available in this branch.
                        visit(depth+1, available ^ bit, surviving, tuple(payments),
                              raw_total+sum(d for _,d,_ in closed), count)
                        labels[v] = -1

            try:
                visit(0, ((1 << (m+1))-1) ^ (1 << (p-1)), start_mask, full_masks, 0, 0)
                cut["status"] = "STOPPED_ALL_FOUND" if not survivors else "RELEVANT_REQUESTS_EXHAUSTED"
                for n in sizes:
                    if cut["sizes"][str(n)] == "ENTERED":
                        cut["sizes"][str(n)] = "EXHAUSTED"
            finally:
                cut.update(counts=dict(local), proposed_masks=dict(entered), accepted_masks=dict(accepted),
                           completed_masks=dict(completions), dropped_by_reason={q:dict(v) for q,v in drops.items()})
                counts.update(local)
            labels[donor_id] = -1
            if not survivors:
                success = True
                break
    except cap_type as exc:
        capped = True
        report["reason"] = str(exc)
        if current is not None and current["status"] == "ENTERED":
            current["status"] = "INCOMPLETE"
            for n in sizes:
                if current["sizes"][str(n)] == "ENTERED":
                    current["sizes"][str(n)] = "INCOMPLETE"
        report["cursor"] = (report["cursor"] or dict(action="initialization")) | dict(
            prefix={v:x for v,x in zip(names,labels) if x>=0}, used_compensated_masks=pending_payments,
            unresolved_mask=survivors)
    return _finish_report(report, counts, requested.values(), success, capped)
