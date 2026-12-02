"""An exact nonanchor-first colored allocator with a frozen seam window."""

from research.d293_compact_spectrum.model import need

from .strip import fold


def allocate(core, h, weights, anchor, B, cut, charge):
    charge(1, "allocations")
    m = core.m
    charge(4 * m + core.n)
    R = set(range(m + 1)).difference(h)
    D = set(range(1, m + 1)).difference(weights)
    need(len(R) == len(D) == sum(core.q), "actual residual palette cardinalities")
    fixed = []
    for r in range(cut - B + 1, cut + B + 1):
        for x in (r, m - r):
            charge()
            y = abs(x - h[anchor])
            if x not in R or y not in D:
                return None
            fixed.append((x, y, anchor))
            R.remove(x)
            D.remove(y)
    if len(fixed) > core.q[anchor]:
        return None
    quota = list(core.q)
    quota[anchor] = 0
    k = sum(quota)
    need(k <= 14 and m <= 240, "registered nonanchor depth and row width")

    H = max(h)
    root = h.index(0)
    label_rows = [[] for _ in range(m + 1)]
    diff_rows = [[] for _ in range(m + 1)]
    colors = [[] for _ in core.q]
    anchor_target = [-1] * (m + 1)
    anchor_rows = [[] for _ in range(m + 1)]
    charge(4 * (m + 1) + core.n)
    for x in sorted(R):
        for v, a in enumerate(h):
            charge()
            if not core.q[v]:
                continue
            y = abs(x - a)
            if y not in D or (max(x, y) > H and (v != root or x != y)):
                continue
            if v == anchor:
                anchor_target[x] = y
                anchor_rows[y].append(x)
            else:
                item = (x, y, v)
                label_rows[x].append(item)
                diff_rows[y].append(item)
                colors[v].append(item)

    order_x, order_y = sorted(R), sorted(D)
    charge(len(R) + len(D))
    left = sum(1 << x for x in R)
    right = sum(1 << y for y in D)
    chosen = []

    def descend(left, right, rem, k):
        charge(1, "expanded")
        best = None

        def available(items):
            out = []
            for x, y, v in items:
                charge()
                if rem[v] and left >> x & 1 and right >> y & 1:
                    out.append((x, y, v))
            return out

        def consider(row):
            nonlocal best
            if best is None or len(row) < len(best):
                best = row

        needed_x = 0
        for x in order_x:
            charge()
            if left >> x & 1:
                y = anchor_target[x]
                if y < 0 or not right >> y & 1:
                    needed_x += 1
                    if needed_x > k:
                        return None
                    consider(available(label_rows[x]))
        cover = 0
        duplicate = None
        for y in order_y:
            charge()
            if right >> y & 1:
                charge(len(anchor_rows[y]))
                options = [x for x in anchor_rows[y] if left >> x & 1]
                if options:
                    cover += 1
                    if len(options) == 2 and duplicate is None:
                        duplicate = options
                else:
                    consider(available(diff_rows[y]))
        if right.bit_count() - cover > k:
            return None
        if k == 0:
            need(best is None and duplicate is None and left.bit_count() == right.bit_count(),
                 "exact residual pure anchor bijection")
            charge(len(order_x))
            return [(x, anchor_target[x], anchor) for x in order_x if left >> x & 1]
        if duplicate is not None:
            # At least one of two sources with the same anchor target must be nonanchor.
            consider(available(label_rows[duplicate[0]]) + available(label_rows[duplicate[1]]))
        if best is None:
            for v, q in enumerate(rem):
                charge()
                if q:
                    live = available(colors[v])
                    if len(live) < q:
                        return None
                    consider(live)
        for x, y, v in best:
            charge(1 + core.n, "generated")
            smaller = list(rem)
            smaller[v] -= 1
            chosen.append((x, y, v))
            recovered = descend(left ^ (1 << x), right ^ (1 << y), tuple(smaller), k - 1)
            if recovered is not None:
                return recovered
            chosen.pop()
        return None

    charge(1, "generated")
    rest = descend(left, right, tuple(quota), k)
    if rest is None:
        return None
    charge(len(fixed) + len(chosen) + len(rest))
    arcs = sorted(fixed + chosen + rest)
    need(all(cut - B + 1 > fold(m, x)[1] or fold(m, x)[1] > cut + B or v == anchor
             for x, _, v in arcs), "literal source window remains pure")
    return arcs
