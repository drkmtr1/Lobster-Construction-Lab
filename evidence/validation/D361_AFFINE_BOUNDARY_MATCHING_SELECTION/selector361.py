"""D361 exact normalized pruning, affine endpoints and residual parity."""
from coef357 import build_terms
from fiber import require

DP_LIMIT = 131072


def screen(row, h, meter):
    """Return exact R/E/D reason otherwise live core weights and high tail."""
    meter.tick("events", 200 + 48 * row["order"])
    low = min(h, key=h.__getitem__)
    high = max(h, key=h.__getitem__)
    require(h[low] == 0, "D361_CORE_ZERO_REQUIRED")
    weights = [abs(h[u] - h[v]) for u, v in row["core_edges"]]
    tail = row["order"] - 1 - h[high]
    if len(weights) != len(set(weights)):
        return "R", weights, tail
    quotas = dict(zip(row["hosts"], row["quotas"], strict=True))
    if tail > quotas.get(low, 0):
        return "E", weights, tail
    if [low, high] not in row["core_edges"] and [high, low] not in row["core_edges"]:
        return "D", weights, tail
    return None, weights, tail


def endpoint_partition(intervals, m, meter):
    """Exactly compare the entire multiset of integer interval endpoint events."""
    meter.tick("events", 80 + 48 * (len(intervals) + 1) ** 2)
    if any(not 1 <= left <= right <= m for left, right in intervals):
        return False
    starts = [m + 1]
    ends = [1]
    for left, right in intervals:
        starts.append(left)
        ends.append(right + 1)
    return sorted(starts) == sorted(ends)


def extremal_endpoints(row, h, weights, reverse, meter):
    """Intersect actual label gaps and actual ordered host blocks."""
    meter.tick("events", 170 + 85 * len(h) ** 2)
    m = row["order"] - 1
    core = sorted(h.values()) + [m + 1]
    slots = sorted(zip(row["hosts"], row["quotas"], strict=True),
                   key=lambda p: h[p[0]], reverse=reverse)
    blocks = []
    at = 0
    for name, q in slots:
        blocks.append((at, at + q, h[name]))
        at += q
    ordinal = 0
    intervals = [(d, d) for d in weights]
    previous_signed_end = None
    for j, (lower_core, upper_core) in enumerate(zip(core, core[1:]), 1):
        step = upper_core - lower_core - 1
        for block_lo, block_hi, host_rank in blocks:
            meter.tick("events", 90)
            p, q = max(ordinal, block_lo), min(ordinal + step, block_hi)
            if p >= q:
                continue
            lower_signed = p + j - host_rank
            upper_signed = q + j - 1 - host_rank
            require(upper_signed < 0 or lower_signed > 0, "D361_PHYSICAL_GAP_SIGN")
            if reverse:
                require(previous_signed_end is None or previous_signed_end < lower_signed,
                        "D361_SIGNED_INCREASE")
                previous_signed_end = upper_signed
            intervals.append((-upper_signed, -lower_signed) if upper_signed < 0
                             else (lower_signed, upper_signed))
        ordinal += step
    require(ordinal == at == row["pendants"], "D361_GAP_QUOTA_TOTAL")
    return endpoint_partition(intervals, m, meter)


def residual(row, h, weights, meter):
    meter.tick("events", 90 + 37 * row["order"])
    return (sorted(set(range(row["order"])) - set(h.values())),
            sorted(set(range(1, row["order"])) - set(weights)))


def parity361(rows, differences, hosts, quotas, meter):
    """Exact D357 GF(2) recurrence, requalified locally for up to eleven rows."""
    L, H = len(rows), len(hosts)
    require(L <= 11 and H <= 6 and len(differences) == L and len(quotas) == H
            and all(type(q) is int and q > 0 for q in quotas) and sum(quotas) == L,
            "D361_MALFORMED_COEFFICIENT")
    require(len(set(hosts)) == H and len(set(rows)) == L and len(set(differences)) == L,
            "D361_REPEATED_COEFFICIENT_OPERAND")
    meter.tick("attempts", L * H)
    terms = build_terms(rows, differences, hosts, meter.tick)
    current = {(0, (0,) * H)}
    peak = 1
    for row in terms:
        following = set()
        meter.tick("events", 39)
        for mask, used in current:
            meter.tick("events", 25)
            for col, host in row:
                meter.work(40)
                bit = 1 << col
                if mask & bit or used[host] == quotas[host]:
                    continue
                meter.tick("events", 76 + 10 * H)
                key = (mask | bit, used[:host] + (used[host] + 1,) + used[host+1:])
                if key in following:
                    following.remove(key)
                else:
                    require(len(current) + len(following) < DP_LIMIT, "D361_DP_LIVE_KEY_CAP")
                    following.add(key)
                    peak = max(peak, len(current) + len(following))
        current = following
    meter.peak = max(meter.peak, peak)
    return int(((1 << L) - 1, tuple(quotas)) in current)
