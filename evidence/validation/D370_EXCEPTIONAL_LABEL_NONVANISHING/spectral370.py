"""Exact D370 retained host-pool counts and D358 forcing/moment classification."""

from collections import Counter
from math import prod

from support366 import LimitReached


def parity_inventory(labels, differences, quota, h):
    """Exact parity-capacity relaxation on supplied literal inventories."""
    a = sum(x & 1 for x in labels)
    b = sum(d & 1 for d in differences)
    q0 = sum(q for u, q in quota.items() if not h[u] & 1)
    q1 = sum(q for u, q in quota.items() if h[u] & 1)
    numerator = b + a - q1
    lower = max(0, a - q1)
    upper = min(a, q0)
    return {"a": a, "b": b, "q0": q0, "q1": q1, "twice_t": numerator,
            "t": None if numerator & 1 else numerator // 2, "lower": lower, "upper": upper,
            "passes": numerator % 2 == 0 and 2*lower <= numerator <= 2*upper}


def _canonical_lower(R, h, quota, weights):
    """D369 canonical subset computed from the total alone."""
    if not R:
        return ()
    r = R[0]
    if R != tuple(range(r, r + len(R))):
        raise ValueError("G0 reserve is not consecutive")
    lower = tuple(u for u in quota if h[u] < r)
    c = sum(quota[u] for u in lower)
    v = len(R) - c
    L = sum(quota[u] * h[u] for u in lower)
    U = sum(quota[u] * h[u] for u in quota if u not in lower)
    m = len(R) + len(h) - 1
    required = m*(m+1)//2 - sum(weights)
    # W = 2*sum(X) - sum(R) - L + U.  Y removes the least size-c subset.
    twice_y = required + sum(R) + L - U - 2*sum(R[:c])
    if twice_y & 1 or not 0 <= twice_y <= 2*c*v:
        raise ValueError("selected G0 frame has no exact scalar balance")
    if not c:
        return ()
    level, high = divmod(twice_y // 2, c)
    return tuple(r + i + level + (i >= c-high) for i in range(c))


def _components(rows, columns, quota, triples, meter):
    # Tag the three vertex sorts so label 3 and difference 3 stay distinct.
    nodes = [(0,x) for x in rows] + [(1,d) for d in columns] + [(2,u) for u in quota]
    edges = {node: set() for node in nodes}
    for x, d, u in triples:
        a, b, c = (0,x), (1,d), (2,u)
        meter.charge("screen", 4)
        edges[a].update((b,c))
        edges[b].add(a)
        edges[c].add(a)
    unseen = set(nodes)
    components = []
    for node in nodes:
        meter.charge("screen")
        if node not in unseen:
            continue
        stack = [node]
        unseen.remove(node)
        component = [[], [], []]
        while stack:
            node = stack.pop()
            component[node[0]].append(node[1])
            for next_node in edges[node]:
                meter.charge("screen")
                if next_node in unseen:
                    unseen.remove(next_node)
                    stack.append(next_node)
        components.append(tuple(tuple(sorted(part)) for part in component))
    return components


def _moment(rows, columns, hosts, quota, h, meter):
    meter.charge("screen", len(rows) + len(columns) + len(hosts))
    if len(rows) != len(columns) or len(rows) != sum(quota[u] for u in hosts):
        return {"status": "UNBALANCED_COMPONENT"}
    slots = tuple(u for u in sorted(hosts, key=h.__getitem__) for _ in range(quota[u]))
    twice_required = sum(x*x for x in rows) + sum(h[u]*h[u] for u in slots) - sum(d*d for d in columns)
    min_slots, max_slots = slots[::-1], slots
    meter.charge("screen", 5*len(rows))
    twice_minimum = 2*sum(x*h[u] for x,u in zip(rows, min_slots, strict=True))
    twice_maximum = 2*sum(x*h[u] for x,u in zip(rows, max_slots, strict=True))
    report = {"twice_required": twice_required, "twice_minimum": twice_minimum,
              "twice_maximum": twice_maximum}
    if twice_required & 1 or not twice_minimum <= twice_required <= twice_maximum:
        return report | {"status": "IMPOSSIBLE_MOMENT"}
    if twice_minimum < twice_required < twice_maximum:
        return report | {"status": "INTERIOR_MOMENT"}
    extremum = "MINIMUM" if twice_required == twice_minimum else "MAXIMUM"
    choice = min_slots if extremum == "MINIMUM" else max_slots
    meter.charge("screen", len(rows))
    literal = tuple(abs(x-h[u]) for x,u in zip(rows, choice, strict=True))
    return report | {"status": "EXTREMAL_EXACT" if tuple(sorted(literal)) == columns else "EXTREMAL_WRONG_WEIGHTS",
                     "extremum": extremum, "extremal_host_word": dict(zip(rows,choice,strict=True)),
                     "extremal_weights": literal}


def _forcing(R, D, quota, h, meter):
    """Actual triple peeling and quota-connected second moments, independent of DFS order."""
    rows = set(R)
    columns = set(D)
    remaining = dict(quota)
    forced = []
    while rows:
        by_label = {x: [] for x in sorted(rows)}
        by_difference = {d: [] for d in sorted(columns)}
        by_host = {u: (set(), set()) for u in remaining}
        triples = []
        for x in by_label:
            for u in remaining:
                meter.charge("screen")
                d = abs(x-h[u])
                if d not in columns:
                    continue
                t = (x,d,u)
                triples.append(t)
                by_label[x].append(t)
                by_difference[d].append(t)
                by_host[u][0].add(x)
                by_host[u][1].add(d)
                meter.charge("screen", 5)
        meter.charge("screen", len(by_label) + len(by_difference) + len(by_host))
        for kind, incidence in (("labels",by_label),("differences",by_difference)):
            missing = tuple(k for k,v in incidence.items() if not v)
            if missing:
                return {"status": "FORCING_CONTRADICTION", "forced": forced, "components": [],
                        "failure": {"unsupported": kind, "values": missing}}
        shortages = {u: [remaining[u],len(xs),len(ds)] for u,(xs,ds) in by_host.items()
                     if remaining[u] > min(len(xs),len(ds))}
        if shortages:
            return {"status": "FORCING_CONTRADICTION", "forced": forced, "components": [],
                    "failure": {"remaining_host_capacities": shortages}}
        unique = next((ts[0] for incidence in (by_label,by_difference) for ts in incidence.values()
                       if len(ts) == 1), None)
        if unique is None:
            components = []
            for rs,ds,hs in _components(by_label, by_difference, remaining, triples, meter):
                components.append({"labels": rs, "differences": ds, "hosts": hs,
                                   "quota": {u:remaining[u] for u in hs},
                                   **_moment(rs, ds, hs, remaining, h, meter)})
            states = {item["status"] for item in components}
            if states - {"INTERIOR_MOMENT","EXTREMAL_EXACT"}:
                status = "COMPONENT_CONTRADICTION"
            elif "INTERIOR_MOMENT" in states:
                status = "INTERIOR_COMPONENT"
            else:
                status = "EXTREMAL_CERTIFICATE"
            return {"status": status, "forced": forced, "components": components}
        x,d,u = unique
        forced.append(unique)
        rows.remove(x)
        columns.remove(d)
        remaining[u] -= 1
        if not remaining[u]:
            del remaining[u]
    if columns or remaining:
        raise ArithmeticError("forcing failed to exhaust the physical inventories")
    return {"status": "FORCED_WORD", "forced": forced, "components": []}


def _literal_witness(h, pendants, pools, check_witness):
    labels = dict(h)
    for u, values in pools.items():
        labels.update(zip(sorted(pendants[u]), values, strict=True))
    check = check_witness(labels)
    if check is False or isinstance(check, dict) and check.get("valid") is False:
        raise ArithmeticError("unchanged original checker rejected counted pool witness")
    return {"pools": pools, "labels": labels, "checker": check}


def _conditioned(R, D, quota, h, z, meter):
    if z is None:
        return {}
    remaining_R = tuple(x for x in R if x != z)
    result = {}
    for u in quota:
        meter.charge("screen", 1 + len(R) + len(D) + len(quota))
        d = abs(z - h[u])
        debit = dict(quota)
        debit[u] -= 1
        eligible = d in D
        if eligible:
            residual_D = tuple(y for y in D if y != d)
            parity = parity_inventory(remaining_R,residual_D,debit,h)
        else:
            residual_D = None
            parity = None
        result[u] = {"eligible": eligible, "d_z": d, "residual_R": remaining_R,
                     "residual_D": residual_D, "debited_quota": debit, "parity": parity}
    return result


def count(record, frame, meter, check_witness):
    """Prescribed quota DFS, with one visit per host-pool word and no parity/screen pruning.

    A positive witness is separately checked on the independently frozen original graph.
    Every entered prefix and positive-remaining-host attempt is charged, including failed
    host tests. D358 compares independently on the same selected frame.
    """
    h = frame["h"]
    R, D = tuple(sorted(frame["R"])), tuple(sorted(frame["D"]))
    z, lane = frame.get("z"), frame["lane"]
    pendants = record["pendants"]
    quota = {u:len(pendants[u]) for u in sorted(pendants) if pendants[u]}
    if (set(h) != set(record["core"]) or len(R) != len(D) or len(R) > 8
            or len(R) != sum(quota.values()) or lane not in {"G0","G1","G2"}
            or (lane == "G0") != (z is None)
            or (z is not None and (type(z) is not int or z not in R))
            or any(type(x) is not int for x in (*h.values(),*R,*D))):
        raise ValueError("selected frame differs from the exact physical scope")
    m = len(record["graph"]["edges"])
    meter.charge("screen", len(record["core_edges"]))
    core_weights = tuple(abs(h[u]-h[v]) for u,v in record["core_edges"])
    if (tuple(sorted((*R,*h.values()))) != tuple(range(m+1))
            or tuple(sorted((*D,*core_weights))) != tuple(range(1,m+1))):
        raise ValueError("inadmissible core or incorrect residual inventory")
    canonical = _canonical_lower(R,h,quota,core_weights) if lane == "G0" else None
    mechanisms = _forcing(R,D,quota,h,meter)
    conditioned = _conditioned(R,D,quota,h,z,meter)
    contribution = dict.fromkeys(conditioned,0)
    sequence = R if z is None else (z, *(x for x in R if x != z))
    hosts = tuple(quota)
    capacities = list(quota.values())
    left = [h[u] < R[0] for u in hosts] if R else []
    meter.charge("screen", len(hosts)*len(R))
    differences = tuple(tuple(abs(x-h[u]) for u in hosts) for x in sequence)
    masks = {d:1 << i for i,d in enumerate(D)}
    sequence_index = {x:i for i,x in enumerate(sequence)}
    projections = [set() for _ in mechanisms["components"]]
    projection_indices = [tuple(sequence_index[x] for x in part["labels"])
                          for part in mechanisms["components"]]
    assignment = []
    first_word = None
    first_canonical = None
    first_for_host = {}
    prefixes = options = total = canonical_count = 0

    def visit(depth, used):
        nonlocal prefixes, options, total, canonical_count, first_word, first_canonical
        if prefixes == 110_000:
            raise LimitReached("frame prefix envelope")
        meter.charge("prefixes")
        prefixes += 1
        if depth == len(sequence):
            total += 1
            word = tuple(assignment)
            if first_word is None:
                first_word = word
            if conditioned:
                u = hosts[word[0]]
                contribution[u] += 1
                first_for_host.setdefault(u,word)
            if canonical is not None:
                actual_lower = tuple(x for x,i in zip(sequence,word,strict=True) if left[i])
                if actual_lower == canonical:
                    canonical_count += 1
                    if first_canonical is None:
                        first_canonical = word
            for indices, words in zip(projection_indices,projections,strict=True):
                words.add(tuple(word[i] for i in indices))
            return
        for i,q in enumerate(capacities):
            if not q:
                continue
            if options == 880_000:
                raise LimitReached("frame host-option envelope")
            meter.charge("options")
            options += 1
            flag = masks.get(differences[depth][i],0)
            if not flag or used & flag:
                continue
            capacities[i] -= 1
            assignment.append(i)
            visit(depth+1,used | flag)
            assignment.pop()
            capacities[i] += 1

    visit(0,0)
    if conditioned and sum(contribution.values()) != total:
        raise ArithmeticError("conditioned integer contributions do not sum to the whole fiber")
    if any(n and (not conditioned[u]["eligible"] or not conditioned[u]["parity"]["passes"])
           for u,n in contribution.items()):
        raise ArithmeticError("a counted positive contradicts its conditioned inventories")

    checked = {}

    def witness(word):
        if word is None:
            return None
        if word not in checked:
            pools = {u: [] for u in hosts}
            for x,i in zip(sequence,word,strict=True):
                pools[hosts[i]].append(x)
            checked[word] = _literal_witness(h,pendants,{u:sorted(xs) for u,xs in pools.items()},
                                              check_witness)
        return checked[word]

    full_witness = witness(first_word)
    canonical_witness = witness(first_canonical)
    branch_witnesses = {u:witness(word) for u,word in first_for_host.items()}
    for component, words in zip(mechanisms["components"],projections,strict=True):
        component["count_from_full_pool_projections"] = len(words) if total else None
    if total and prod(map(len,projections)) != total:
        raise ArithmeticError("quota-connected independent components do not reconstruct the count")
    fe_status = mechanisms["status"]
    if ((fe_status in {"FORCED_WORD","EXTREMAL_CERTIFICATE"} and total != 1)
            or (fe_status in {"FORCING_CONTRADICTION","COMPONENT_CONTRADICTION"} and total)):
        raise ArithmeticError("independent forcing/moment result disagrees with exact count")
    return {"complete": True, "N_h": total, "A_h": total % 2, "parity": total % 2,
            "status": "ZERO" if not total else ("ODD" if total % 2 else "POSITIVE_EVEN"),
            "prefixes": prefixes, "options": options, "canonical_subset": canonical,
            "canonical_count": canonical_count if canonical is not None else None,
            "B_u": contribution, "conditioned": conditioned, "mechanisms": mechanisms,
            "witnesses": {"first": full_witness, "canonical": canonical_witness,
                          "by_exceptional_host": branch_witnesses}}
