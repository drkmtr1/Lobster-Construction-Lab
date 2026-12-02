"""Exact anchored core exchanges and cut-parity screens."""

from itertools import combinations, permutations, product
from time import perf_counter, process_time

from research.d293_compact_spectrum.model import need


class CaseCap(Exception):
    """Prospective stop before the next unit of charged work."""


class Count:
    def __init__(self, meter, bounds):
        self.meter = meter
        self.bounds = bounds
        self.wall, self.cpu = perf_counter(), process_time()
        self.totals = dict(events=0, proposals=0, allocations=0, generated=0, expanded=0)

    def __call__(self, amount=1, kind=None):
        if self.totals["events"] + amount > self.bounds["events"]:
            raise CaseCap("events")
        if process_time() - self.cpu >= self.bounds["cpu_seconds"]:
            raise CaseCap("worker CPU")
        if perf_counter() - self.wall >= self.bounds["wall_seconds"]:
            raise CaseCap("worker wall")
        if kind is not None and self.totals[kind] == self.bounds[kind]:
            raise CaseCap(kind)
        self.meter.charge(amount)
        self.totals["events"] += amount
        if kind is not None:
            self.totals[kind] += 1

    def record(self):
        return self.totals | dict(cpu_seconds=process_time() - self.cpu, wall_seconds=perf_counter() - self.wall)


class Core:
    def __init__(self, case, charge):
        self.names = case["core"]
        self.goal, = case["goals"]
        self.q = tuple(self.goal["quota"])
        self.n = len(self.names)
        self.s = len(case["edges"])
        self.m = self.s + sum(self.q)
        charge(self.n + self.s + 1)
        index = {v: i for i, v in enumerate(self.names)}
        self.edges = [(index[u], index[v]) for u, v in case["edges"]]
        self.adj = [[] for _ in self.names]
        for e, (u, v) in enumerate(self.edges):
            self.adj[u].append((v, e))
            self.adj[v].append((u, e))
        self.p = [len(adj) + q - 1 for adj, q in zip(self.adj, self.q, strict=True)]
        need(self.s == self.n - 1 and len(self.q) == self.n and self.m + 1 == self.goal["row"]["order"],
             "actual core and original size")

    def magnitudes(self, h, charge):
        charge(self.n + self.s)
        return tuple(abs(h[u] - h[v]) for u, v in self.edges)

    def parity(self, h, charge):
        charge(self.n)
        return sum(p * x for p, x in zip(self.p, h, strict=True)) % 2

    def marked(self, root, charge):
        """Physical full-original order away from the indicated core root."""
        order = [root]
        origin = {root: (None, None)}
        for u in order:
            charge(1 + len(self.adj[u]))
            for v, e in self.adj[u]:
                if v not in origin:
                    origin[v] = (u, e)
                    order.append(v)
        need(len(order) == self.n, "connected actual core")
        sizes = [q + 1 for q in self.q]
        marked = set()
        for v in reversed(order[1:]):
            charge()
            u, e = origin[v]
            if sizes[v] % 2 == 0:
                marked.add(e)
            sizes[u] += sizes[v]
        return marked

    def check(self, h, root, charge):
        charge(self.n)
        if (len(h) != self.n or len(set(h)) != self.n or type(root) is not int or
                not 0 <= root < self.n or h[root] != 0 or any(type(x) is not int or not 0 <= x <= self.m for x in h)):
            return "coordinates", ()
        w = self.magnitudes(h, charge)
        if len(set(w)) != self.s or any(not 1 <= x <= self.m for x in w):
            return "spectrum", ()
        if self.parity(h, charge):
            return "parity", w
        if self.m - max(h) > self.q[root]:
            return "tail", w
        if self.m > 0 and max(h) == self.m and self.m not in w:
            return "extreme", w
        return "retained", w

    def frame(self, cuts, root, charge):
        need(len(cuts) in (1, 2) and tuple(sorted(set(cuts))) == cuts and
             all(type(e) is int and 0 <= e < self.s for e in cuts), "actual ordered core cuts")
        group = [-1] * self.n
        members = []
        starts = (root, *range(self.n))
        for start in starts:
            charge()
            if group[start] != -1:
                continue
            group[start] = len(members)
            queue = [start]
            for u in queue:
                charge(1 + len(self.adj[u]))
                for v, e in self.adj[u]:
                    if e not in cuts and group[v] == -1:
                        group[v] = group[u]
                        queue.append(v)
            members.append(tuple(sorted(queue)))
        need(len(members) == len(cuts) + 1, "contracted core components")
        links = [[] for _ in members]
        for k, e in enumerate(cuts):
            charge()
            u, v = self.edges[e]
            links[group[u]].append((group[v], u, v, k, 1))
            links[group[v]].append((group[u], v, u, k, -1))
        return tuple(group), tuple(members), links

    def integrate(self, h, frame, eps, signed, charge):
        group, members, links = frame
        need(len(eps) == len(members) and eps[0] == 1 and
             all(type(e) is int and e in (-1, 1) for e in eps) and
             len(signed) == len(members) - 1 and all(type(d) is int and 1 <= abs(d) <= self.m for d in signed),
             "typed isometry descriptors")
        offsets = [0] + [None] * (len(members) - 1)
        order = [0]
        for i in order:
            charge(1 + len(links[i]))
            for j, u, v, k, sign in links[i]:
                if offsets[j] is None:
                    offsets[j] = offsets[i] + eps[i] * h[u] + sign * signed[k] - eps[j] * h[v]
                    order.append(j)
        need(len(order) == len(members), "full core integration")
        charge(self.n)
        return tuple(eps[j] * x + offsets[j] for j, x in zip(group, h, strict=True)), tuple(offsets)

    def checked_edit(self, h, frame, cuts, eps, signed, old, charge):
        charge(self.s + len(signed))
        uncut = {w for e, w in enumerate(old) if e not in cuts}
        chosen = tuple(map(abs, signed))
        need(len(set(chosen)) == len(chosen) and not uncut.intersection(chosen), "distinct core replacement weights")
        placement, offsets = self.integrate(h, frame, eps, signed, charge)
        w = list(old)
        for e, d in zip(cuts, signed, strict=True):
            u, v = self.edges[e]
            need(placement[v] - placement[u] == d, "literal restored cut orientation")
            w[e] = abs(d)
        need(tuple(w) == self.magnitudes(placement, charge), "literal direct core difference check")
        return placement, offsets

    def proposals(self, source, h, radius, charge):
        root = h.index(0)
        weights = self.magnitudes(h, charge)
        marked = self.marked(root, charge)
        seed_parity = sum(weights[e] for e in marked) % 2
        need(seed_parity == self.parity(h, charge), "cut parity and vertex parity agree")
        if radius == 0:
            charge(1, "proposals")
            yield source, h, root, (), (1,), (), None, seed_parity
            return
        cut_sets = list(combinations(range(self.s), radius))
        charge(len(cut_sets) * (1 + radius))
        if seed_parity:
            cut_sets.sort(key=lambda c: not any(e in marked for e in c))
        for cuts in cut_sets:
            charge(self.s + self.m)
            frame = self.frame(cuts, root, charge)
            fixed = sum(w for e, w in enumerate(weights) if e in marked and e not in cuts)
            uncut = {w for e, w in enumerate(weights) if e not in cuts}
            preferred = [weights[e] for e in cuts]
            used = set(weights)
            available = preferred + [w for w in range(1, self.m + 1) if w not in used]
            need(not uncut.intersection(available), "available cut magnitudes")
            for chosen in permutations(available, radius):
                charge(1 + radius)
                bad = (fixed + sum(d for e, d in zip(cuts, chosen, strict=True) if e in marked)) % 2
                for tail in product((1, -1), repeat=radius):
                    eps = (1,) + tail
                    for signs in product((1, -1), repeat=radius):
                        charge(1 + radius, "proposals")
                        signed = tuple(d * sign for d, sign in zip(chosen, signs, strict=True))
                        # Yield each signed proposal, even a known parity rejection, before considering the peer.
                        yield source, h, root, cuts, eps, signed, frame, bad
