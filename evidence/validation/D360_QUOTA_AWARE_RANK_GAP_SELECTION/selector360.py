"""Exact D360 rank-gap consumers at supplied named operands."""
from coef357 import build_terms
from fiber import require


def adjacent(intervals, m, meter):
    meter.tick("events", 80 + 56 * len(intervals) ** 2)
    end = 0
    for low, high in sorted(intervals):
        if low != end + 1 or high < low:
            return False
        end = high
    return end == m


def reverse_gaps(row, ranks, meter):
    """Literal G1 and G2 on one supplied rank bijection."""
    k = len(row["core"])
    meter.tick("events", 180 + 125 * k * k)
    names = [name for _, name in sorted(zip(ranks, row["core"], strict=True))]
    quota = dict(zip(row["hosts"], row["quotas"], strict=True))
    widths = [quota.get(v, 0) + 1 for v in names[::-1]]
    prefix = [0]
    for width in widths:
        prefix.append(prefix[-1] + width)
    h = dict(zip(names, prefix[:-1], strict=True))
    position = dict(zip(names, range(k), strict=True))
    raw_weights = []
    intervals = []
    aligned = True
    for u, v in row["core_edges"]:
        rank_d = abs(position[u] - position[v])
        weight = abs(h[u] - h[v])
        raw_weights.append(rank_d)
        aligned = aligned and weight == prefix[rank_d]
        intervals.append((weight, weight))
    g1 = aligned and sorted(raw_weights) == list(range(1, k))
    for j, width in enumerate(widths, 1):
        i = k - j
        pivot = j - i if i < j else i - j + 1
        g1 = g1 and width == widths[pivot - 1]
        if width == 1:
            continue
        low, high = prefix[j-1] + 1, prefix[j] - 1
        center = h[names[i]]
        intervals.append((low - center, high - center) if i < j else (center - high, center - low))
    g2 = adjacent(intervals, row["order"] - 1, meter)
    require(not g1 or g2, "D360_G1_IMPLICATION_FAILED")
    return int(g1), int(g2), h


def inventory(row, h, meter):
    """Actual residual resources; an invalid core has no admissible inventory."""
    n = row["order"]
    meter.tick("events", 140 + 42 * n)
    weights = [abs(h[u] - h[v]) for u, v in row["core_edges"]]
    if len(set(weights)) != len(weights):
        return weights, None, None
    return weights, sorted(set(range(n)) - set(h.values())), sorted(set(range(1, n)) - set(weights))


def extremal_intervals(row, h, weights, reverse, meter):
    """Intersect the two increasing ordinal partitions at fixed actual host order."""
    n = row["order"]
    names = sorted(h, key=h.__getitem__)
    slots = sorted(zip(row["hosts"], row["quotas"], strict=True),
                   key=lambda item: h[item[0]], reverse=reverse)
    meter.tick("events", 160 + 92 * len(names) ** 2)
    boundaries = [h[v] for v in names] + [n]
    if boundaries[0] != 0:
        raise ValueError("D360_CORE_ZERO_REQUIRED")
    host_blocks = []
    finish = 0
    for v, q in slots:
        host_blocks.append((finish, finish + q, h[v]))
        finish += q
    intervals = [(d, d) for d in weights]
    gap_base = 0
    for j, (left, right) in enumerate(zip(boundaries, boundaries[1:]), 1):
        size = right - left - 1
        for lo, hi, center in host_blocks:
            meter.tick("events", 60)
            start, end = max(gap_base, lo), min(gap_base + size, hi)
            if end <= start:
                continue
            a, b = start + j, end + j - 1
            require(b < center or a > center, "D360_SPLIT_PHYSICAL_SIGN")
            intervals.append((center - b, center - a) if b < center else (a - center, b - center))
        gap_base += size
    require(gap_base == finish == row["pendants"], "D360_WRONG_GAP_TOTAL")
    return adjacent(intervals, n - 1, meter)


def literal_word(row, h, rows, reverse):
    indexes = sorted(range(len(row["hosts"])), key=lambda i: h[row["hosts"][i]], reverse=reverse)
    word = tuple(i for i in indexes for _ in range(row["quotas"][i]))
    require(len(word) == len(rows), "D360_LITERAL_POOL_ORDER")
    return word


def build_labels(row, h, rows, word):
    labels = h.copy()
    used = [0] * len(row["hosts"])
    for x, i in zip(rows, word, strict=True):
        labels[row["pools"][i][used[i]]] = x
        used[i] += 1
    require(used == row["quotas"], "D360_LITERAL_HOST_COUNTS")
    return labels


def parity360(rows, differences, hosts, quotas, meter):
    """D357 characteristic-two recurrence, independently rebound through seven rows."""
    L = len(rows)
    H = len(hosts)
    require(L <= 7 and H <= 7 and len(differences) == L and len(quotas) == H
            and all(type(q) is int and q > 0 for q in quotas) and sum(quotas) == L,
            "D360_MALFORMED_COEFFICIENT")
    require(len(set(hosts)) == H and len(set(rows)) == L and len(set(differences)) == L,
            "D360_REPEATED_COEFFICIENT_OPERAND")
    meter.tick("attempts", L * H)
    terms = build_terms(rows, differences, hosts, meter.tick)
    current = {(0, (0,) * H)}
    peak = 1
    for row in terms:
        following = set()
        meter.tick("events", 30)
        for mask, counts in current:
            meter.tick("events", 22)
            for col, host in row:
                meter.work(34)
                bit = 1 << col
                if mask & bit or counts[host] == quotas[host]:
                    continue
                meter.tick("events", 70 + 10 * H)
                key = (mask | bit, counts[:host] + (counts[host] + 1,) + counts[host+1:])
                if key in following:
                    following.remove(key)
                else:
                    require(len(current) + len(following) < 4096, "D360_DP_LIVE_KEY_CAP")
                    following.add(key)
                    peak = max(peak, len(current) + len(following))
        current = following
    meter.peak = max(meter.peak, peak)
    return int(((1 << L) - 1, tuple(quotas)) in current)
