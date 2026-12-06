"""D370 deterministic core/gap geometry, exact scalar totals and necessary screens."""

from collections import deque

from entry368 import degree_extrema, interval_choice, original_frame, parity_near, ranked, sweep


LANES = ("G0", "G1", "G2")
RECIPES = ("D336_FIRST", "D336_OTHER", "D366_MIN", "D366_MAX", "D367_NEAR")


class _CoreMeter:
    def __init__(self, meter):
        self.meter = meter

    def charge(self, kind, amount=1):
        if kind != "edges":
            raise ValueError(f"unexpected prior scaffold meter kind: {kind}")
        self.meter.charge("screen", amount)


def _scope(record):
    names, edges, core, core_edges, neighbors, pendants, spine = original_frame(record["graph"])
    if "core" in record and tuple(record["core"]) != core:
        raise ArithmeticError("frozen named core does not match original")
    if "core_edges" in record and tuple(map(tuple, record["core_edges"])) != core_edges:
        raise ArithmeticError("frozen named core edge order does not match original")
    if "pendants" in record:
        original_pendants = {u: tuple(v) for u, v in record["pendants"].items()}
        if original_pendants != pendants:
            raise ArithmeticError("frozen pendant slots do not match original")
    if len(names) > 19 or len(core) > 11 or len(names) - len(core) > 8:
        raise ValueError("original exceeds the D370 envelope")
    return names, edges, core, core_edges, neighbors, pendants, spine


def _min_max(c, v, L, U, fixed, start, total_i):
    minimum_sum = c * (2 * start + c - 1) // 2
    minimum = fixed + 2 * minimum_sum - total_i - L + U
    return minimum, minimum + 2 * c * v


def _nearest(target, low, high):
    if target <= low:
        return low
    if target >= high:
        return high
    return target - (target - low) % 2


def scalar_progressions(h, quota, R, z, core_total, target, meter):
    """Whole exact scalar residue/radius union; no spectrum-based restrictions."""
    I = tuple(x for x in R if x != z)
    if z is not None and (z not in R or len(I) != len(R) - 1):
        raise ValueError("exceptional label is not a single actual free label")
    if sum(quota.values()) != len(R):
        raise ValueError("slot capacity does not match free alphabet")
    if I and I != tuple(range(I[0], I[0] + len(I))):
        raise ValueError("remaining label set is not consecutive")
    start = I[0] if I else 0
    total_i = sum(I)
    # For I empty the bounds and host coordinates drop out after the only debit.
    left = {}
    c = v = L = U = 0
    for u, q in quota.items():
        meter.charge("screen")
        if not q:
            continue
        if I and I[0] <= h[u] <= I[-1]:
            raise ValueError("core coordinate is inside the unused interval")
        left[u] = bool(I and h[u] < start)
        if left[u]:
            c += q
            L += q * h[u]
        else:
            v += q
            U += q * h[u]

    progressions = []
    for u in (None,) if z is None else tuple(left):
        meter.charge("screen")
        difference = None if u is None else abs(z - h[u])
        cl, vu, lc, ur = c, v, L, U
        if u is not None:
            if left[u]:
                cl -= 1
                lc -= h[u]
            else:
                vu -= 1
                ur -= h[u]
        low, high = _min_max(cl, vu, lc, ur, core_total + (difference or 0), start, total_i)
        progressions.append({"host": u, "difference": difference, "c": cl, "v": vu,
                             "L": lc, "U": ur, "low": low, "high": high, "step": 2})
    if not progressions:
        raise ArithmeticError("exceptional label has no quota slot for scalar totals")
    mates = [_nearest(target, p["low"], p["high"]) for p in progressions]
    nearest = min(mates, key=lambda v: (abs(v - target), v))
    parities = sorted({p["low"] % 2 for p in progressions})
    if len(parities) != 1:
        raise ArithmeticError("actual arrangement changed invariant total parity")
    canonical = None
    if z is None and nearest == target:
        p = progressions[0]
        canonical = list(interval_choice(start, len(I), p["c"], (target - p["low"]) // 2))
    return {"I": list(I), "K": target, "parity": parities[0], "residue": (target - parities[0]) % 2,
            "nearest": nearest, "deficit": target - nearest, "exact": nearest == target,
            "min_total": min(p["low"] for p in progressions),
            "max_total": max(p["high"] for p in progressions),
            "progressions": progressions, "canonical_lower": canonical}


def parity_capacity(h, quota, R, D, meter):
    """Exact two-parity relaxation, separate from actual differences."""
    meter.charge("screen", len(quota) + len(R) + len(D) + 1)
    a = sum(x % 2 for x in R)
    b = sum(d % 2 for d in D)
    q_1 = sum(q for u, q in quota.items() if h[u] % 2)
    q_0 = sum(quota.values()) - q_1
    numerator = b + a - q_1
    low, high = max(0, a - q_1), min(a, q_0)
    t = numerator // 2 if numerator % 2 == 0 else None
    ok = len(R) == len(D) == q_0 + q_1 and t is not None and low <= t <= high
    return {"a": a, "b": b, "q0": q_0, "q1": q_1, "numerator": numerator,
            "t": t, "low": low, "high": high, "pass": ok}


def _matching(R, neighbors, meter):
    """Deterministic augmenting paths and a literal Hall-deficient set."""
    matched = {}

    def augment(x, seen):
        for d in neighbors[x]:
            meter.charge("screen")
            if d in seen:
                continue
            seen.add(d)
            if d not in matched or augment(matched[d], seen):
                matched[d] = x
                return True
        return False

    for x in R:
        meter.charge("screen")
        augment(x, set())
    rows = sorted(set(R) - set(matched.values()))
    result = {"pass": not rows, "matching": sorted([x, d] for d, x in matched.items()),
              "rows": [], "neighbors": []}
    if rows:
        reached_r = set(rows)
        reached_d = set()
        waiting = deque(rows)
        while waiting:
            x = waiting.popleft()
            for d in neighbors[x]:
                meter.charge("screen")
                if d in reached_d:
                    continue
                reached_d.add(d)
                if d not in matched:
                    raise ArithmeticError("retained matching is not maximum")
                owner = matched[d]
                if owner not in reached_r:
                    reached_r.add(owner)
                    waiting.append(owner)
        if len(reached_r) <= len(reached_d):
            raise ArithmeticError("deficient Hall receipt is not deficient")
        result.update(rows=sorted(reached_r), neighbors=sorted(reached_d))
    return result


def _screens(h, quota, R, D, z, meter):
    hosts = tuple(u for u, q in quota.items() if q > 0)
    required = set(D)
    row_hosts = {x: set() for x in R}
    diff_hosts = {d: set() for d in D}
    host_rows = {u: set() for u in hosts}
    host_diffs = {u: set() for u in hosts}
    links = {x: set() for x in R}
    triples = []
    for x in R:
        meter.charge("screen", len(hosts))
        for u in hosts:
            d = abs(x - h[u])
            if d not in required:
                continue
            meter.charge("screen")
            triples.append([x, d, u])
            row_hosts[x].add(u)
            diff_hosts[d].add(u)
            host_rows[u].add(x)
            host_diffs[u].add(d)
            links[x].add(d)
    unsupported = {"labels": [x for x in R if not row_hosts[x]],
                   "differences": [d for d in D if not diff_hosts[d]]}
    capacity = {}
    singleton_rows = dict.fromkeys(hosts, 0)
    singleton_diffs = dict.fromkeys(hosts, 0)
    for supports, counts in ((row_hosts, singleton_rows), (diff_hosts, singleton_diffs)):
        meter.charge("screen", len(supports))
        for owners in supports.values():
            if len(owners) == 1:
                counts[next(iter(owners))] += 1
    for u in hosts:
        meter.charge("screen")
        low = max(singleton_rows[u], singleton_diffs[u])
        high = min(len(host_rows[u]), len(host_diffs[u]))
        capacity[u] = {"quota": quota[u], "labels": len(host_rows[u]),
                       "differences": len(host_diffs[u]), "mandatory_labels": singleton_rows[u],
                       "mandatory_differences": singleton_diffs[u], "low": low, "high": high,
                       "pass": low <= quota[u] <= high}
    parity = parity_capacity(h, quota, R, D, meter)
    matching = _matching(R, {x: sorted(y) for x, y in links.items()}, meter)
    conditioned = []
    if z is not None:
        small_R = tuple(x for x in R if x != z)
        for u in hosts:
            meter.charge("screen")
            d = abs(z - h[u])
            if d not in required:
                conditioned.append({"host": u, "difference": d, "eligible": False})
                continue
            small_D = tuple(y for y in D if y != d)
            small_q = {**quota, u: quota[u] - 1}
            conditioned.append({"host": u, "difference": d, "eligible": True,
                                "quota": small_q, "R": list(small_R), "D": list(small_D),
                                "parity": parity_capacity(h, small_q, small_R, small_D, meter)})
    passes = parity["pass"] and matching["pass"] and not any(unsupported.values()) and all(
        row["pass"] for row in capacity.values())
    return {"triples": triples, "unsupported": unsupported, "parity": parity, "matching": matching,
            "capacity": capacity, "conditioned": conditioned, "pass": passes}


def _evaluate(names, edges, core, core_edges, quota, h, z, meter):
    if set(core) != set(h) or len(set(h.values())) != len(core) or any(
            type(x) is not int or not 0 <= x < len(names) for x in h.values()):
        raise ValueError("not an actual distinct core coordinate map")
    h = {u: h[u] for u in core}
    occupied = set(h.values())
    R = tuple(x for x in range(len(names)) if x not in occupied)
    meter.charge("screen", len(core_edges))
    weights = [abs(h[u] - h[v]) for u, v in core_edges]
    core_total = sum(weights)
    used = set(weights)
    D = tuple(d for d in range(1, len(names)) if d not in used)
    target = len(edges) * len(names) // 2
    admissible = len(used) == len(weights)
    scalar = scalar_progressions(h, quota, R, z, core_total, target, meter)
    screens = _screens(h, quota, R, D, z, meter) if admissible else None
    return {"h": h, "quota": quota, "weights": weights, "core_total": core_total,
            "R": list(R), "D": list(D), "z": z, "admissible": admissible,
            "scalar": scalar, "screens": screens}


def evaluate_frame(record, h, z, meter):
    """Evaluate one literal fixed frame for declared arithmetic qualification."""
    names, edges, core, core_edges, _, pendants, _ = _scope(record)
    quota = {u: len(pendants[u]) for u in core}
    return _evaluate(names, edges, core, core_edges, quota, h, z, meter)


def _recipe_maps(core, core_edges, neighbors, spine, meter):
    low, high, banks, degree = degree_extrema(core, neighbors)
    maps = (sweep(spine, neighbors), sweep(spine[::-1], neighbors), ranked(low), ranked(high),
            parity_near(low, high, banks, degree, core_edges, _CoreMeter(meter)))
    grouped = {}
    for i, (name, g) in enumerate(zip(RECIPES, maps, strict=True)):
        key = tuple(g[u] for u in core)
        if key in grouped:
            grouped[key]["aliases"].append(name)
        else:
            grouped[key] = {"ordinal": i, "name": name, "g": {u: g[u] for u in core}, "aliases": []}
    return tuple(grouped.values())


def _insertion(r, zcut, g, N, meter):
    meter.charge("screen", len(g))
    if zcut is None:
        return {u: old + N * (r <= old) for u, old in g.items()}, None
    return ({u: old + (N - 1) * (r <= old) + (zcut <= old) for u, old in g.items()},
            zcut + (N - 1) * (r < zcut))


def _select(frames, recipe_order, screen, exclude):
    queues = {i: deque() for i in recipe_order}
    for f in frames:
        if (f["id"] not in exclude and f["admissible"] and f["scalar"]["exact"]
                and (not screen or f["screens"]["pass"])):
            queues[f["recipe_ordinal"]].append(f)
    selection = []
    while any(queues.values()) and len(selection) < 6:
        for i in recipe_order:
            if queues[i]:
                selection.append(queues[i].popleft())
                if len(selection) == 6:
                    break
    return selection


def geometry(record, meter, emit):
    """Compute the exact finite geometry menu, then lock both panels before DFS."""
    names, edges, core, core_edges, neighbors, pendants, spine = _scope(record)
    quota = {u: len(pendants[u]) for u in core}
    N = sum(quota.values())
    cuts = tuple(range(len(core_edges) + 2))
    if N < 2:
        raise ValueError("D370 geometry requires at least two actual pendant slots")
    recipes = _recipe_maps(core, core_edges, neighbors, spine, meter)
    order = [e["ordinal"] for e in recipes]
    emit({"kind": "scaffolds", "recipes": recipes, "lanes": list(LANES),
          "core": list(core), "core_edges": [list(e) for e in core_edges], "quota": quota,
          "spine": list(spine), "cuts": list(cuts)})
    specifications = {lane: {} for lane in LANES}
    for recipe in recipes:
        for r in cuts:
            for zcut in (None,) + cuts:
                if r == zcut:
                    continue
                lane = "G0" if zcut is None else ("G1" if abs(r - zcut) == 1 else "G2")
                h, z = _insertion(r, zcut, recipe["g"], N, meter)
                key = tuple(h[u] for u in core)
                source = {"recipe_ordinal": recipe["ordinal"], "recipe": recipe["name"],
                          "primary": r, "secondary": zcut, "z": z}
                if key not in specifications[lane]:
                    specifications[lane][key] = (h, z, [])
                specifications[lane][key][2].append(source)
    frames = {lane: [] for lane in LANES}
    for lane in LANES:
        for index, (h, z, provenance) in enumerate(specifications[lane].values()):
            meter.charge("geometry")
            first = provenance[0]
            frame = {"id": f"{lane}:{index:03}", "lane": lane, **first,
                     "provenance": provenance, **_evaluate(names, edges, core, core_edges, quota, h, z, meter)}
            frames[lane].append(frame)
            emit({"kind": "frame", **frame})
    selected = []
    order_receipt = {}
    for lane in LANES:
        a = _select(frames[lane], order, False, ())
        b = _select(frames[lane], order, True, {f["id"] for f in a})
        order_receipt[lane] = {"A": [f["id"] for f in a], "B": [f["id"] for f in b],
                               "geometry_count": len(frames[lane])}
        for panel, fs in (("A", a), ("B", b)):
            for rank, f in enumerate(fs):
                selected.append({**f, "panel": panel, "panel_rank": rank})
    emit({"kind": "panels", "panels": order_receipt,
          "order": "round robin eligible recipe queues; inside recipe ascending primary then secondary",
          "duplicate_owner": "first original recipe and cut pair",
          "B_screens": ["global parity", "full projected matching", "both support inventories",
                        "per-actual-host quota bounds"]})
    return selected
