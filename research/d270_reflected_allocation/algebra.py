"""Literal reflected allocation audit and deterministic outer-shell recipes."""

from collections import Counter


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def shift(role, delta):
    return (delta if role.startswith("L") else 0) - int(role[1:])


def fold(z, width):
    midpoint = (width + 1) // 2
    return ("L", z) if z < midpoint else ("U", width - 1 - z)


def coordinates(rows, width):
    return [(role, *fold(i, width), *fold(w, width)) for role, i, w, *_ in rows]


def decode(rows, width):
    def raw(tag, x):
        return x if tag == "L" else width - 1 - x
    return [(role, raw(a, x), raw(b, y)) for role, a, x, b, y in rows]


def ordinary(role, a, x, b, y, delta):
    is_low = role.startswith("L")
    return ((a == b) == is_low
            and y - x == shift(role, delta) * (1 if b == "L" else -1))


def expected_state(s):
    left, right = ("U", "L") if s > 0 else ("L", "U")
    return ({(left, j) for j in range(-abs(s), 0)},
            {(right, j) for j in range(abs(s))})


def audit(rows, width, delta, demand, charge):
    require(len(rows) == width and Counter(r[0] for r in rows) == demand, "exact multiplicities")
    require(all(type(i) is int and type(w) is int for _, i, w in rows), "integer coordinates")
    require(all(sorted(r[k] for r in rows) == list(range(width)) for k in (1, 2)),
            "exact two raw palettes")
    n, parity = divmod(width, 2)
    bound = max(abs(shift(role, delta)) for role in demand)
    columns = [[] for _ in range(n + parity)]
    exceptions = []
    for role, a, x, b, y in coordinates(rows, width):
        require(abs(x - y) <= bound, "folded bandwidth")
        if not ordinary(role, a, x, b, y, delta):
            k = int(role[1:])
            d = delta - k
            if role.startswith("L"):
                good = a != b and x + y == width - 1 + (d if b == "L" else -d)
            else:
                good = a == b and x + y == width - 1 + (k if b == "U" else -k)
            require(good and min(x, y) >= n - bound, "exact central exception")
            exceptions.append((role, a, x, b, y))
        columns[x].append((a, b, y))

    free, scheduled, states = set(), set(), []
    for c, column in enumerate(columns):
        charge(1 + len(column))
        states.append(({(tag, j-c) for tag, j in free}, {(tag, j-c) for tag, j in scheduled}))
        tags = {"L", "U"} if c < n else {"L"}
        require({a for a, _, _ in column} == tags and len(column) == len(tags), "actual input mask")
        due = {slot for slot in scheduled if slot[1] == c}
        require(due <= {(tag, c) for tag in tags}, "due scheduled claims")
        scheduled -= due
        free.update({(tag, c) for tag in tags} - due)
        for _, tag, y in column:
            slot = (tag, y)
            if y <= c:
                require(slot in free, "available unclaimed past/current output")
                free.remove(slot)
            else:
                require(y < n or (parity and y == n and tag == "L"), "future actual mask")
                require(slot not in scheduled, "unique future output reservation")
                scheduled.add(slot)
        require(all(j > c-bound for _, j in free), "no expired free output")
    require(not free and not scheduled, "empty genuine termination")
    states.append((set(), set()))
    return states, exceptions


def sparse(rows, delta, requests, charge):
    """Insert only at independently verified canonical uniform boundaries."""
    result = rows
    previous = 0
    last = 0
    demand = Counter(row[0] for row in result)
    for cut, role, count in requests:
        require(type(cut) is int and cut >= last and type(count) is int and count >= 0 and role in demand,
                "ordered actual splice requests")
        last = cut
        width = len(result)
        states, _ = audit(result, width, delta, demand, charge)
        c = cut + previous
        s = shift(role, delta)
        bound = max(abs(shift(h, delta)) for h in demand)
        require(c <= width//2-bound and states[c] == expected_state(s), "actual sparse splice mark")
        tagged = [(r, a, x+count*(x >= c), b, y+count*(x >= c))
                  for r, a, x, b, y in coordinates(result, width)]
        for x in range(c, c+count):
            tagged.extend(loop(role, delta, x))
        result = decode(tagged, width + 2*count)
        demand[role] += 2*count
        previous += count
    audit(result, len(result), delta, demand, charge)
    return result


def loop(role, delta, x):
    s = shift(role, delta)
    a, b = "LU" if role.startswith("L") else "UL"
    return [(role, a, x, "L", x+s), (role, b, x, "U", x-s)]


def bridge_roles(roster, delta, r, t):
    if f"L{delta+r}" in roster and f"H{t}" in roster:
        return f"L{delta+r}", f"H{t}"
    require(f"L{delta+t}" in roster and f"H{r}" in roster and r > 0,
            "adjacent endpoints have opposite host types")
    return f"L{delta+t}", f"H{r}"


def plan(roster, delta, limit, family, increases=None, anchors=False):
    """Prescribed walk and frozen counts; no allocation search."""
    increments = {} if increases is None else increases
    require(set(increments) <= set(roster) and all(type(n) is int and n >= 0 for n in increments.values()),
            "only actual active hosts may grow by nonnegative integer steps")
    operations = []
    counts = Counter()
    def op(kind, parameters, additions):
        operations.append((kind, parameters))
        counts.update(additions)
    def step(r, t, down):
        low, high = bridge_roles(roster, delta, r, t)
        op("negative", (r, t, down, low, high), {low: t-r, high: t-r})
    def growth(s):
        for h in roster:
            if shift(h, delta) == s and increments.get(h):
                op("loop", (h, increments[h]), {h: 2*increments[h]})

    if anchors:
        require(delta == 3 and {"L2", "L3", "L4"} <= set(roster), "active exact S2 prefix hosts")
        op("anchors", (), {"L2": 2, "L3": 2, "L4": 2})
    growth(0)
    if delta == 3:
        k = 1 if "H1" in roster else 2
        for d in (1, 2):
            role = f"L{3-d}"
            require({role, "L3", f"H{k}"} <= set(roster), "positive exchange excursion hosts")
            op("positive", (k, d, True), {role: k+d, "L3": k, f"H{k}": d})
            growth(d)
            op("positive", (k, d, False), {role: k+d, "L3": k, f"H{k}": d})

    if family == "cap":
        floor = limit - 3
        for r in range(floor):
            step(r, r+1, True)
            growth(-r-1)
        for t in range(floor+1, limit+1):
            step(floor, t, True)
            growth(-t)
            step(floor, t, False)
        for r in reversed(range(floor)):
            step(r, r+1, False)
    else:
        low = 0
        if "H1" not in roster:
            step(0, 2, True)
            step(1, 2, False)
            growth(-1)
            step(1, 2, True)
            growth(-2)
            low = 2
        for r in range(low, limit):
            step(r, r+1, True)
            growth(-r-1)
        for r in reversed(range(low, limit)):
            step(r, r+1, False)
        if low:
            step(0, 2, False)
    return operations, counts


def emit(operations, delta):
    c, rows = 0, []
    for kind, args in operations:
        if kind == "anchors":
            rows.extend([("L3", "L", c, "L", c), ("L2", "L", c+1, "L", c+2),
                         ("L4", "L", c+2, "L", c+1), ("L3", "U", c, "U", c),
                         ("L4", "U", c+1, "U", c+2), ("L2", "U", c+2, "U", c+1)])
            c += 3
        elif kind == "loop":
            role, count = args
            for _ in range(count):
                rows.extend(loop(role, delta, c))
                c += 1
        elif kind == "positive":
            k, d, down = args
            for j in range(k+d):
                x = c+j
                if down:
                    rows.append((f"L{3-d}", "L", x, "L", x+d))
                    rows.append(("L3", "U", x, "U", x) if j < k else (f"H{k}", "U", x, "L", x-k))
                else:
                    rows.append((f"L{3-d}", "U", x, "U", x-d))
                    rows.append((f"H{k}", "L", x, "U", x+k) if j < d else ("L3", "L", x, "L", x))
            c += k+d
        else:
            r, t, down, low, high = args
            for _ in range(t-r):
                rows.append((low, "U" if down else "L", c, "U" if down else "L",
                             c+shift(low, delta)*(-1 if down else 1)))
                rows.append((high, "L" if down else "U", c, "U" if down else "L",
                             c+shift(high, delta)*(-1 if down else 1)))
                c += 1
    return rows, c


def outside(rows, tagged, size):
    width = len(rows) + 2*size
    shifted = [(role, i+size, w+size) for role, i, w, *_ in rows]
    return shifted + decode(tagged, width)
