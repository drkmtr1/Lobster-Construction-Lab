"""Exact separate label, difference and named-host quota allocation."""

from research.d293_compact_spectrum.model import need


def options(core, h, weights, root, charge):
    charge(2 * core.m + core.n + core.s)
    R = sorted(set(range(1, core.m + 1)).difference(h))
    D = sorted(set(range(1, core.m + 1)).difference(weights))
    need(len(R) == len(D) == sum(core.q), "exact residual cardinalities")
    direct = {x: [] for x in R}
    reverse = {d: [] for d in D}
    H = max(h)
    for x in R:
        for v, a in enumerate(h):
            charge()
            d = abs(x - a)
            if core.q[v] and d in reverse and (max(x, d) <= H or (v == root and x == d)):
                item = (x, d, v)
                direct[x].append(item)
                reverse[d].append(item)
    return direct, reverse


def allocate(core, h, weights, root, charge):
    charge(1, "allocations")
    forward, reverse = options(core, h, weights, root, charge)
    R = sum(1 << x for x in forward)
    D = sum(1 << d for d in reverse)
    chosen = []

    def descend(labels, differences, quota):
        charge(1, "expanded")
        if not labels:
            need(not differences and not any(quota), "actual exact quota and palette termination")
            return True
        candidates = None
        label_cap = [set() for _ in quota]
        diff_cap = [set() for _ in quota]
        for mapping, active, other, pick in ((forward, labels, differences, 1),
                                              (reverse, differences, labels, 0)):
            for index, row in mapping.items():
                charge()
                if not active >> index & 1:
                    continue
                choices = []
                for item in row:
                    charge()
                    x, d, v = item
                    if quota[v] and (other >> item[pick]) & 1:
                        choices.append(item)
                        if pick == 1:
                            label_cap[v].add(x)
                            diff_cap[v].add(d)
                if not choices:
                    return False
                if candidates is None or len(choices) < len(candidates):
                    candidates = choices
        charge(core.n)
        if any(q > min(len(xs), len(ds)) for q, xs, ds in zip(quota, label_cap, diff_cap, strict=True)):
            return False
        for x, d, v in candidates:
            charge(1 + core.n, "generated")
            smaller = list(quota)
            smaller[v] -= 1
            chosen.append((x, d, v))
            if descend(labels ^ (1 << x), differences ^ (1 << d), tuple(smaller)):
                return True
            chosen.pop()
        return False

    charge(1 + len(forward) + len(reverse), "generated")
    if descend(R, D, core.q):
        return sorted(chosen)
    return None
