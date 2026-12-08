"""Exact nested matched-star labels, quotient constraints and mate-position allocation."""
from itertools import product

from d403_signed import graph_id, named, require


def build(original, matching):
    literal = named(original)
    vertices, edges = literal["vertices"], literal["edges"]
    adjacent = {u: set() for u in vertices}
    for a, b in edges:
        adjacent[a].add(b)
        adjacent[b].add(a)
    pairs = sorted(tuple(sorted(edge)) for edge in matching)
    retained = {u for pair in pairs for u in pair}
    require(pairs and len(retained) == 2 * len(pairs)
            and all(b in adjacent.get(a, ()) for a, b in pairs), "Invalid physical matching")
    leaves = {u: [] for u in retained}
    for name in set(vertices) - retained:
        require(len(adjacent[name]) == 1 and next(iter(adjacent[name])) in retained,
                "An unmatched original name is not a pendant of the genuine base")
        leaves[next(iter(adjacent[name]))].append(name)
    groups, owner = [], {}
    for i, (a, b) in enumerate(pairs):
        require(not (leaves[a] and leaves[b]), "Two active hosts on one genuine pair")
        host, mate = (b, a) if leaves[b] else (a, b)
        groups.append(dict(host=host, mate=mate, leaves=sorted(leaves[host])))
        for name in (host, mate, *leaves[host]):
            owner[name] = i
    connectors = []
    for a, b in edges:
        i, j = owner[a], owner[b]
        if i != j:
            require(a in retained and b in retained, "Connector on an unmatched pendant")
            connectors.append((i, j, int(a == groups[i]["mate"]), int(b == groups[j]["mate"]), a, b))
    require(len(connectors) == len(groups) - 1, "Invalid quotient edge inventory")
    return dict(original=original, original_id=graph_id(original), matching=pairs,
                groups=groups, connectors=connectors)


def canonical(model, order, sides):
    group = model["groups"][order[0]]
    flip = sides[order[0]] ^ int(group["host"] > group["mate"])
    return tuple(sides) if not flip else tuple(1 - side for side in sides)


def source_frame(model, source):
    labels = {name: rank for rank, name in enumerate(source)}
    groups = model["groups"]
    require(len(labels) == len(source) == 2 * len(groups)
            and set(labels) == {g[k] for g in groups for k in ("host", "mate")},
            "Actual source names changed")
    order = tuple(sorted(range(len(groups)), key=lambda i: min(labels[groups[i][k]] for k in ("host", "mate"))))
    sides = tuple(int(labels[g["host"]] > labels[g["mate"]]) for g in groups)
    frame = Frame(model, order, canonical(model, order, sides))
    zero = (0,) * len(groups)
    compressed = frame.labels(zero, zero, literal=False)
    require(compressed == labels or compressed == {u: len(labels)-1-v for u, v in labels.items()},
            "Source order does not have the bound genuine matched pairs")
    weights = frame.compile(zero).payments(zero)
    require(tuple(sorted(weights)) == tuple(range(2, len(labels) - 1, 2)),
            "Frozen source is not strong graceful")
    return order, frame.sides


class Layout:
    def __init__(self, frame, quotas):
        self.quotas = quotas
        m = len(quotas)
        self.low, self.high = [0] * m, [0] * m
        lo, hi = 0, 2 * m + sum(quotas) - 1
        side = frame.sides
        for group in frame.order:
            self.low[group], self.high[group] = lo, hi
            lo += 1 + side[group] * quotas[group]
            hi -= 1 + (1 - side[group]) * quotas[group]
        self.separators = tuple(self.high[i] - self.low[i] + 1 for i in frame.order[1:])
        self.index = {weight: t for t, weight in enumerate(self.separators, 1)}
        terms = []
        for i, j, am, bm, _, _ in frame.model["connectors"]:
            # A genuine mate moves toward its group centre as x increases.
            sa, sb = side[i] ^ am, side[j] ^ bm
            a = self.high[i] if sa else self.low[i]
            b = self.high[j] if sb else self.low[j]
            sign = 1 if a > b else -1
            terms.append((abs(a - b), i, j, sign * am * (1 - 2 * sa), -sign * bm * (1 - 2 * sb)))
        self.terms = tuple(terms)

    def payments(self, x):
        return tuple(a + b * x[i] + c * x[j] for a, i, j, b, c in self.terms)


class Frame:
    def __init__(self, model, order, sides):
        m = len(model["groups"])
        require(all(type(x) is int for x in order) and set(order) == set(range(m)) and len(order) == m
                and len(sides) == m and all(type(x) is int and x in (0, 1) for x in sides),
                "Invalid group order or physical bank")
        self.model, self.order, self.sides = model, tuple(order), tuple(sides)

    def compile(self, quotas):
        require(len(quotas) == len(self.order) and all(type(r) is int and r >= 0 for r in quotas),
                "Invalid quota vector")
        return Layout(self, tuple(quotas))

    def solve(self, quotas, pi):
        """Return one literal vector and the exact number at the pinned owner assignment."""
        layout = self.compile(quotas)
        m = len(quotas)
        require(all(type(x) is int for x in pi) and len(pi) == m - 1 and set(pi) == set(range(1, m)),
                "Invalid separator bijection")
        forest, pins = [[] for _ in quotas], [[] for _ in quotas]
        for (a,i,j,b,c), t in zip(layout.terms, pi, strict=True):
            d = layout.separators[t-1] - a
            if b and c:
                forest[i].append((j, -b*c, c*d))
                forest[j].append((i, -b*c, b*d))
            elif b:
                pins[i].append(b*d)
            elif c:
                pins[j].append(c*d)
            elif d:
                return None, 0
        vector = [None] * m
        seen, count = set(), 1
        for root in range(m):
            if root in seen:
                continue
            seen.add(root)
            lo, hi = 0, quotas[root]
            stack, component = [(root, 1, 0)], []
            while stack:
                i, sign, offset = stack.pop()
                component.append((i, sign, offset))
                a, b = -offset, quotas[i]-offset
                if sign == -1:
                    a, b = -b, -a
                lo, hi = max(lo, a), min(hi, b)
                for value in pins[i]:
                    fixed = sign * (value-offset)
                    lo, hi = max(lo, fixed), min(hi, fixed)
                for j, relation, constant in forest[i]:
                    if j not in seen:
                        seen.add(j)
                        stack.append((j, relation*sign, relation*offset+constant))
            if lo > hi:
                return None, 0
            count *= hi-lo+1
            for i, sign, offset in component:
                vector[i] = sign*lo+offset
        return tuple(vector), count

    def labels(self, quotas, x, *, literal=True):
        layout = self.compile(quotas)
        require(len(x) == len(quotas)
                and all(type(v) is int and 0 <= v <= r for v,r in zip(x, quotas, strict=True)),
                "Mate position outside its quota")
        labels = {}
        for i, group in enumerate(self.model["groups"]):
            lo, hi = layout.low[i], layout.high[i]
            upper = self.sides[i]
            host, mate = (hi, lo+x[i]) if upper else (lo, hi-x[i])
            labels[group["host"]] = host
            labels[group["mate"]] = mate
            if literal:
                other = range(lo, lo+quotas[i]+1) if upper else range(hi-quotas[i], hi+1)
                for name, label in zip(group["leaves"], (v for v in other if v != mate), strict=True):
                    labels[name] = label
        return labels


def vectors(quotas):
    return product(*(range(r+1) for r in quotas))


def recognition(model, labels):
    """Recover the forced nested blocks of one already retained literal witness."""
    owner = {name: i for i, g in enumerate(model["groups"])
             for name in (g["host"], g["mate"], *g["leaves"])}
    by_rank = {rank: name for name, rank in labels.items()}
    require(all(type(x) is int for x in labels.values())
            and set(owner) == set(labels) and set(by_rank) == set(range(len(labels))),
            "Changed retained label inventory")
    order, sides, x = [], [None] * len(model["groups"]), [None] * len(model["groups"])
    lo, hi = 0, len(labels)-1
    while lo < hi:
        i = owner[by_rank[lo]]
        if i != owner[by_rank[hi]] or sides[i] is not None:
            return None
        g = model["groups"][i]
        r = len(g["leaves"])
        host, mate = labels[g["host"]], labels[g["mate"]]
        if host == lo and hi-r <= mate <= hi:
            side, offset = 0, hi-mate
            remaining = set(range(hi-r, hi+1)) - {mate}
        elif host == hi and lo <= mate <= lo+r:
            side, offset = 1, mate-lo
            remaining = set(range(lo, lo+r+1)) - {mate}
        else:
            return None
        if {labels[u] for u in g["leaves"]} != remaining:
            return None
        order.append(i)
        sides[i], x[i] = side, offset
        lo += 1+side*r
        hi -= 1+(1-side)*r
    return tuple(order), tuple(sides), tuple(x)
