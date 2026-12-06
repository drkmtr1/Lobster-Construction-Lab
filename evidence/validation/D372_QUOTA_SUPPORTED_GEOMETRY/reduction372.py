"""Count-preserving reduction of named spectral triples."""
from collections import deque
from math import gcd


def indices(triples, rows, columns, meter):
    xr = {x: [] for x in rows}
    dc = {d: [] for d in columns}
    hosts = {}
    for t in triples:
        meter.charge("ops")
        x, d, u = t
        xr[x].append(t)
        dc[d].append(t)
        hosts.setdefault(u, []).append(t)
    return xr, dc, hosts


def projected(rows, columns, xr, meter):
    """One deterministic matching, Hall certificate, and supported cells."""
    adjacency = {}
    for x in rows:
        meter.charge("ops", 1 + len(xr[x]) * 2)
        adjacency[x] = sorted({t[1] for t in xr[x]})
    owner = {}

    def augment(x):
        ss.add(x)
        for d in adjacency[x]:
            meter.charge("ops")
            if d not in tt:
                tt.add(d)
                if d not in owner or augment(owner[d]):
                    owner[d] = x
                    return True
        return False

    for x in rows:
        ss, tt = set(), set()
        if not augment(x):
            return {"hall": [sorted(ss), sorted(tt)]}
    index = {x: i for i, x in enumerate(rows)}
    reach = [1 << i for i in range(len(rows))]
    for x in rows:
        for d in adjacency[x]:
            meter.charge("ops")
            reach[index[x]] |= 1 << index[owner[d]]
    for i in range(len(rows)):
        for j in range(len(rows)):
            meter.charge("ops")
            if (reach[j] >> i) & 1:
                reach[j] |= reach[i]
    labels = {}
    for i, x in enumerate(rows):
        for j, y in enumerate(rows):
            meter.charge("ops")
            if (reach[i] >> j) & (reach[j] >> i) & 1:
                labels.setdefault(x, y)
    groups = {}
    for x in rows:
        groups.setdefault(labels[x], []).append(x)
    return {"matching": [[owner[d], d] for d in columns], "scc": list(groups.values()),
            "component": labels}


def moment_test(rows, columns, quota, h, meter):
    if not rows:
        return {}, None
    meter.charge("ops", 18 * len(rows) + 9 * len(quota))
    slots = sorted(h[u] for u, q in enumerate(quota) for _ in range(q))
    X = sum(rows)
    T = sum(columns)
    Q2 = sum(x*x for x in rows) + sum(p*p for p in slots) - sum(d*d for d in columns)
    minimum = 2*sum(x*p for x,p in zip(rows, reversed(slots), strict=True))
    maximum = 2*sum(x*p for x,p in zip(rows, slots, strict=True))
    report = {"Q2": Q2, "extrema2": [minimum, maximum]}
    if Q2 % 2 or not minimum <= Q2 <= maximum:
        return report, "global-square-moment"
    if any(rows[0] <= p <= rows[-1] for p in slots):
        return report, None
    lower = [p for p in slots if p < rows[0]]
    upper = slots[len(lower):]
    c = len(lower)
    F2 = T + X + sum(lower) - sum(upper)
    report["exterior"] = {"F2": F2, "low_slots": c, "high_slots": len(upper)}
    low, high = sum(rows[:c]), sum(rows[len(rows)-c:])
    if F2 % 2 or not 2*low <= F2 <= 2*high:
        return report, "exterior-first-moment"
    lref = lower[0] if lower else 0
    uref = upper[0] if upper else 0
    G = gcd(*(p-lref for p in lower), *(p-uref for p in upper))
    want = lref*(F2//2) + uref*(X-F2//2)
    report["exterior"].update({"G": G, "reference": want})
    fail = (Q2//2-want) % G != 0 if G else Q2//2 != want
    if fail:
        return report, "exterior-joint-congruence"
    return report, None


def cycle_factors(rows, columns, triples, host_count, meter):
    """Derive each physical two-choice cycle, preserving parallel hosts."""
    xr, dc, _ = indices(triples, rows, columns, meter)
    assert all(len(ts) == 2 for ts in (*xr.values(), *dc.values()))
    seen = set()
    factors = []
    for x in rows:
        if x in seen:
            continue
        options = []
        for start in xr[x]:
            chosen = {x: start}
            next_triple = start
            while True:
                meter.charge("ops", 6)
                y, d, _ = next_triple
                a, b = dc[d]
                other = b if a == next_triple else a
                y2 = other[0]
                if y2 in chosen:
                    assert y2 == x and other != start
                    break
                a, b = xr[y2]
                next_triple = b if a == other else a
                chosen[y2] = next_triple
            options.append([chosen[u] for u in sorted(chosen)])
        assert {t[0] for t in options[0]} == {t[0] for t in options[1]}
        seen.update(t[0] for t in options[0])
        loads = []
        for al in options:
            load = [0]*host_count
            for _, _, u in al:
                meter.charge("ops")
                load[u] += 1
            loads.append(load)
        factors.append({"options": options, "loads": loads,
                        "switch": [b-a for a,b in zip(*loads, strict=True)]})
    return factors


def reduce_support(rows, columns, triples, quotas, h, meter, moments=True):
    rows, columns, triples, q = list(rows), list(columns), list(triples), list(quotas)
    history, forced = [], []
    report = {}
    final_proj = {}
    reason = None
    while rows:
        assert len(rows) == len(columns) == sum(q)
        meter.charge("ops", len(rows) + len(columns) + len(q))
        xr, dc, hosts = indices(triples, rows, columns, meter)
        axes = (("row", xr), ("column", dc))
        empty = next(((axis, i) for axis, table in axes for i, ts in table.items() if not ts), None)
        if empty is not None:
            reason = ["missing-option", *empty]
            break
        if moments:
            report, failure = moment_test(rows, columns, q, h, meter)
            if failure:
                reason = [failure]
                break
        single = next(((axis, i, ts[0]) for axis, table in axes for i, ts in table.items()
                       if len(ts) == 1), None)
        if single is not None:
            axis, i, t = single
            x, d, u = t
            rows.remove(x)
            columns.remove(d)
            q[u] -= 1
            meter.charge("ops", 2*len(triples))
            drop = [v for v in triples if v[0] == x or v[1] == d or q[v[2]] == 0]
            forced.append(t)
            history.append(["forced", axis, i, t, drop])
            gone = set(drop)
            triples = [t for t in triples if t not in gone]
            continue
        saturated = None
        # Check every host bound before picking the first effective saturation.
        for u, n in enumerate(q):
            if not n:
                continue
            options = hosts.get(u, [])
            for dim, axis in enumerate(("row", "column")):
                meter.charge("ops", 1 + len(options))
                cells = {t[dim] for t in options}
                if n > len(cells):
                    reason = ["quota-capacity", axis, u, n, sorted(cells)]
                    break
                if n == len(cells) and saturated is None:
                    meter.charge("ops", len(triples))
                    drop = [t for t in triples if t[dim] in cells and t[2] != u]
                    if drop:
                        saturated = (axis, u, sorted(cells), drop)
            if reason:
                break
        if reason:
            break
        if saturated:
            axis, u, cells, drop = saturated
            history.append(["saturated", axis, u, cells, drop])
            meter.charge("ops", len(triples))
            gone = set(drop)
            triples = [t for t in triples if t not in gone]
            continue
        final_proj = projected(rows, columns, xr, meter)
        if "hall" in final_proj:
            reason = ["hall", *final_proj["hall"]]
            break
        owners = {d: x for x, d in final_proj["matching"]}
        labels = final_proj["component"]
        meter.charge("ops", len(triples))
        drop = [t for t in triples if labels[t[0]] != labels[owners[t[1]]]]
        if drop:
            history.append(["unsupported-scc", final_proj["matching"], final_proj["scc"], drop])
            meter.charge("ops", len(triples))
            gone = set(drop)
            triples = [t for t in triples if t not in gone]
            final_proj = {}
            continue
        break
    valid = reason is None
    xr, dc, _ = indices(triples, rows, columns, meter)
    binary = valid and bool(rows) and all(len(ts) <= 2 for ts in xr.values())
    factors = cycle_factors(rows, columns, triples, len(q), meter) if binary else []
    return {"contradiction": reason, "forced": forced, "history": history, "quotas": q,
            "labels": rows, "differences": columns, "triples": triples,
            "degrees": [len(xs) for xs in xr.values()], "column_degrees": [len(ds) for ds in dc.values()],
            "projection": {key:v for key,v in final_proj.items() if key != "component"} if final_proj else None,
            "binary": binary, "factors": factors, "moment": report if rows else {},
            "active_hosts": sum(n > 0 for n in q)}


def binary_count(red, meter):
    """Convolve shared physical host loads after panel freeze."""
    ways = {tuple(red["quotas"]): 1}
    for factor in red["factors"]:
        follow = {}
        for remain, count in ways.items():
            for load in factor["loads"]:
                meter.charge("ops", 2*len(load))
                nxt = tuple(a-b for a,b in zip(remain, load, strict=True))
                if min(nxt) >= 0:
                    follow[nxt] = follow.get(nxt, 0) + count
        ways = follow
    return ways.get((0,)*len(red["quotas"]), 0)
