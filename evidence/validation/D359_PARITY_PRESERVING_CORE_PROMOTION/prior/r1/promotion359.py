"""Coefficient and separate literal pool consumers at supplied coordinates."""
from itertools import combinations

from coef357 import build_terms, parity_coefficient
from fiber import record, require, save


def inventory(row, values, meter):
    meter.tick("events", 210 + 52 * row["order"])
    h = dict(zip(row["core"], values, strict=True))
    weights = {abs(h[u] - h[v]) for u, v in row["core_edges"]}
    if len(weights) != len(row["core_edges"]):
        return h, None, None
    return h, sorted(set(range(row["order"])) - set(values)), sorted(set(range(1, row["order"])) - weights)


def values_for(row, h):
    return [h[v] for v in row["hosts"]]


def coefficient(rows, weights, host_values, quotas, meter):
    meter.work(60)
    meter.tick("attempts", len(rows) * len(host_values))
    terms = build_terms(rows, weights, host_values, meter.tick)
    value, peak = parity_coefficient(terms, quotas, meter.tick)
    meter.peak = max(meter.peak, peak)
    return value


def reconstruct(row, h, rows, word, meter):
    labels = h.copy()
    used = [0] * len(row["pools"])
    meter.tick("events", 85 + 46 * len(rows))
    for x, host in zip(rows, word, strict=True):
        labels[row["pools"][host][used[host]]] = x
        used[host] += 1
    require(used == row["quotas"], "NAMED_QUOTA_MISMATCH")
    meter.check(row, labels)
    return labels


def promote(target, log, h, rows, differences, b, meter):
    """Exact full target coefficient and separately summed local minors."""
    v, u = log["v"], log["u"]
    a = h[u]
    d = abs(b - a)
    require(b in rows and d in differences and v not in h, "INADMISSIBLE_PIVOT")
    meter.tick("events", 110 + 45 * len(rows))
    live = [x for x in rows if x != b]
    weights = [weight for weight in differences if weight != d]
    full = h | {v: b}
    ranks = values_for(target, full)
    at = coefficient(live, weights, ranks, target["quotas"], meter)
    t = len(log["moved"])
    surviving = [(r, q) for host, r, q in zip(target["hosts"], ranks, target["quotas"], strict=True)
                 if host != v]
    local = 0
    for part in combinations(live, t):
        meter.work(130 + 32 * len(live) + 20 * len(part))
        w = {abs(x - b) for x in part}
        if len(w) != len(part) or not w.issubset(weights) or w != {abs(x - a) for x in part}:
            continue
        left = [x for x in live if x not in part]
        remaining = [weight for weight in weights if weight not in w]
        local ^= coefficient(left, remaining, [r for r, _ in surviving], [q for _, q in surviving], meter)
    return full, live, weights, local, at ^ local


def direct_classes(target, log, h, rows, weights, meter):
    """Count supplied target fibers by host DFS. Partition on literal flattened edges."""
    names = target["hosts"]
    counts = [0, 0]
    first = [None, None]
    remaining = target["quotas"].copy()
    available = set(weights)
    word = []
    v, u = log["v"], log["u"]
    n = target["order"]

    def visit(i):
        meter.tick("events", 30)
        if i == len(rows):
            meter.work(120 + 26 * n)
            merged = [abs(h[left] - h[right]) for left, right in target["core_edges"]]
            for x, index in zip(rows, word, strict=True):
                name = names[index]
                merged.append(abs(x - h[u if name == v else name]))
            is_local = len(merged) == n - 1 and set(merged) == set(range(1, n))
            j = 0 if is_local else 1
            counts[j] += 1
            if first[j] is None:
                first[j] = tuple(word)
            return
        x = rows[i]
        for index, name in enumerate(names):
            meter.tick("events", 18)
            if not remaining[index]:
                continue
            meter.work(57)
            w = abs(x - h[name])
            if w not in available:
                continue
            available.remove(w)
            remaining[index] -= 1
            word.append(index)
            visit(i + 1)
            word.pop()
            remaining[index] += 1
            available.add(w)

    visit(0)
    return counts, first


def check_class(target, log, h, rows, weights, local, nonlocal_, meter):
    counts, words = direct_classes(target, log, h, rows, weights, meter)
    if [x % 2 for x in counts] != [local, nonlocal_]:
        failure = {"h": h, "rows": rows, "weights": weights, "log": log["v"],
                   "counts": counts, "claimed": [local, nonlocal_]}
        meter.tick("events", 1000 + 30 * len(record(failure)))
        save(meter.out / "COUNTS_MISMATCH.json", failure)
        raise ValueError("PARITY_CLASS_MISMATCH")
    result = [reconstruct(target, h, rows, w, meter) if w is not None else None for w in words]
    if result[0] is not None:
        # At the same named labeling, exactly the moved physical incidences
        # change. A local allocation must therefore also pass on F_v.
        meter.check(log["source"], result[0])
    return counts, result
