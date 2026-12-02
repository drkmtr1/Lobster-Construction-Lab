"""Compact exact spectra on named trees and component-isometry transitions."""

from itertools import combinations, permutations, product

from lcl.model import build_graph, graph_digest


def need(condition, message):
    if not condition:
        raise ValueError(message)


def normalized(values):
    values = tuple(values)
    minimum = min(values)
    return tuple(v - minimum for v in values)


class Tree:
    def __init__(self, graph):
        self.graph = graph
        self.names = tuple(graph["vertices"])
        self.n = len(self.names)
        index = {name: i for i, name in enumerate(self.names)}
        self.edges = tuple((index[u], index[v]) for u, v in graph["edges"])
        self.m = len(self.edges)
        need(self.n == len(index) == self.m + 1, "actual tree order")
        self.adj = [[] for _ in self.names]
        for e, (u, v) in enumerate(self.edges):
            self.adj[u].append((v, e))
            self.adj[v].append((u, e))
        self.walk = [(0, -1, -1)]
        seen = {0}
        for u, _, _ in self.walk:
            for v, e in self.adj[u]:
                if v not in seen:
                    seen.add(v)
                    self.walk.append((v, u, e))
        need(len(seen) == self.n, "actual connected tree")
        self.core = tuple(i for i in range(self.n) if len(self.adj[i]) > 1 or self.n <= 2)
        core = set(self.core)
        self.core_edges = tuple((u, v) for u, v in self.edges if u in core and v in core)
        self.leaves = tuple(tuple(sorted(v for v, _ in self.adj[u] if v not in core)) for u in self.core)
        self.s = self.m if self.n <= 2 else len(self.core) - 1
        self.cap = self.m + self.s

    def valid(self, state, cap):
        return (len(state) == self.n and all(type(x) is int for x in state)
                and min(state) == 0 and len(set(state)) == self.n and max(state) <= cap
                and sorted(abs(state[u] - state[v]) for u, v in self.edges) == list(range(1, self.n)))

    def key(self, state):
        ceiling = max(state)

        def canonical(values):
            result = list(values)
            for group in self.leaves:
                for v, x in zip(group, sorted(result[v] for v in group)):
                    result[v] = x
            return tuple(result)

        return min(canonical(state), canonical(ceiling - x for x in state))

    def sweep(self):
        core = set(self.core)
        neighbors = {u: [v for v, _ in self.adj[u] if v in core] for u in self.core}
        spine = {u for u in self.core if len(neighbors[u]) > 1}
        if not spine:
            spine = {self.core[0]}
        u = min(v for v in spine if sum(w in spine for w in neighbors[v]) <= 1)
        labels = {u: 0}
        unused = list(range(1, len(self.core)))
        high = True
        visited = set()
        while True:
            visited.add(u)
            for v in neighbors[u]:
                if v not in spine:
                    labels[v] = unused.pop(-1 if high else 0)
            upcoming = [v for v in neighbors[u] if v in spine and v not in visited]
            if not upcoming:
                break
            need(len(upcoming) == 1, "actual caterpillar spine")
            u = upcoming[0]
            labels[u] = unused.pop(-1 if high else 0)
            high = not high
        need(not unused and self.core_ok(labels), "independent graceful core sweep")
        return labels

    def core_ok(self, labels):
        return (set(labels) == set(self.core) and sorted(labels.values()) == list(range(len(self.core)))
                and sorted(abs(labels[u] - labels[v]) for u, v in self.core_edges) == list(range(1, self.s + 1)))

    def compact(self, labels):
        need(self.core_ok(labels), "exact graceful core")
        state = [None] * self.n
        weight = self.s + 1
        for u, group in sorted(zip(self.core, self.leaves), key=lambda row: labels[row[0]]):
            state[u] = labels[u]
            for v in group:
                state[v] = labels[u] + weight
                weight += 1
        result = tuple(state)
        need(weight == self.n and self.valid(result, self.cap), "exact compact source")
        return result

    def sources(self, charge):
        first = self.sweep()
        charge(self.n + 1)
        yield self.compact(first)
        initial = tuple(first[v] for v in self.core)
        for labels in permutations(range(len(self.core))):
            charge(self.n + 1)
            if labels == initial:
                continue
            assigned = dict(zip(self.core, labels))
            if self.core_ok(assigned):
                yield self.compact(assigned)

    def partition(self, cuts):
        component = [-1] * self.n
        groups = []
        for r in range(self.n):
            if component[r] >= 0:
                continue
            group = [r]
            component[r] = len(groups)
            for u in group:
                for v, e in self.adj[u]:
                    if e not in cuts and component[v] < 0:
                        component[v] = component[u]
                        group.append(v)
            groups.append(tuple(group))
        links = [[] for _ in groups]
        for e, cut in enumerate(cuts):
            u, v = self.edges[cut]
            links[component[u]].append((component[v], u, v, e, 1))
            links[component[v]].append((component[u], v, u, e, -1))
        order = [0]
        rows = []
        for i in order:
            for j, u, v, e, direction in links[i]:
                if j not in order:
                    order.append(j)
                    rows.append((i, j, u, v, e, direction))
        need(len(order) == len(groups) == len(cuts) + 1, "component tree")
        return tuple(groups), tuple(rows)

    def place(self, old, partition, orientations, signed, cap):
        groups, links = partition
        offsets = [0] * len(groups)
        for i, j, u, v, e, direction in links:
            offsets[j] = offsets[i] + orientations[i]*old[u] + direction*signed[e] - orientations[j]*old[v]
        result = [0]*self.n
        occupied = set()
        for group, sign, offset in zip(groups, orientations, offsets):
            values = {sign*old[v] + offset for v in group}
            if values & occupied:
                return None
            occupied.update(values)
            for v in group:
                result[v] = sign*old[v] + offset
        if max(occupied) - min(occupied) <= cap:
            return normalized(result)
        return None

    def integrate(self, old, cuts, signs, signed, cap):
        """Independent path-coordinate update, with orientation per cut subtree."""
        values = [0] * self.n
        phase = [1] * self.n
        occupied = {0}
        for v, u, e in self.walk[1:]:
            cut = cuts.get(e)
            if cut is None:
                phase[v] = phase[u]
                step = phase[v] * (old[v] - old[u])
            else:
                phase[v] = signs[cut]
                step = signed[cut] if (u, v) == self.edges[e] else -signed[cut]
            values[v] = values[u] + step
            if values[v] in occupied:
                return None
            occupied.add(values[v])
        if max(occupied) - min(occupied) <= cap:
            return normalized(values)
        return None

    def cuts(self, charge):
        result = []
        for size in (1, 2):
            for cuts in combinations(range(self.m), size):
                charge(self.n + self.m + 1)
                result.append((cuts, self.partition(cuts)))
        return result

    def transitions(self, state, plans, charge, independent=False):
        for cuts, parts in plans:
            charge(len(cuts) + 1)
            weight = tuple(abs(state[u] - state[v]) for u, v in (self.edges[e] for e in cuts))
            by_edge = {e: j for j, e in enumerate(cuts)}
            for magnitudes in permutations(weight):
                for directions in product((1, -1), repeat=len(cuts)):
                    signed = tuple(a*b for a,b in zip(magnitudes, directions))
                    for signs in product((1, -1), repeat=len(cuts)):
                        charge(2*self.n + self.m + 3)
                        if independent:
                            target = self.integrate(state, by_edge, signs, signed, self.cap)
                            move = None
                        else:
                            orientations = (1,) + signs
                            target = self.place(state, parts, orientations, signed, self.cap)
                            move = (cuts, orientations, signed)
                        if target is not None:
                            yield target, move


def graph_row(case, graph, original_spine=(), origins=None):
    tree = Tree(graph)
    if "profile" in graph:
        profile = graph["profile"]
        reversed_graph = build_graph(list(reversed(profile)))
        count = len(profile) - 1
        mapping = {}
        for name in tree.names:
            kind, i, *suffix = name.split(":")
            mapping[name] = ":".join((kind, str(count-int(i)), *suffix))
        original_spine = graph["spine"]
    else:
        mapping = {name: f"reverse:{tree.n - 1 - i}" for i, name in enumerate(tree.names)}
        reversed_graph = dict(vertices=[mapping[v] for v in reversed(tree.names)],
                              edges=[[mapping[v], mapping[u]] for u, v in reversed(graph["edges"])])
    need({frozenset((mapping[u], mapping[v])) for u, v in graph["edges"]} ==
         {frozenset(e) for e in reversed_graph["edges"]}, "actual reversal incidences")
    return dict(case=case, graph=graph, digest=graph_digest(graph), order=tree.n, core=[tree.names[v] for v in tree.core],
                core_edges=[[tree.names[u], tree.names[v]] for u, v in tree.core_edges],
                leaf_pools={tree.names[u]: [tree.names[v] for v in group] for u, group in zip(tree.core, tree.leaves)},
                cap=tree.cap, spine=list(original_spine), reverse_spine=[mapping[v] for v in reversed(original_spine)],
                reversed=reversed_graph, reverse_digest=graph_digest(reversed_graph), reverse_map=mapping, origins=origins)


def registry(prior, charge):
    def grow(row, suffix, hosts):
        original = row["graph"]
        vertices = original["vertices"][:]
        edges = original["edges"][:]
        for host in hosts:
            for k in (0, 1):
                leaf = f"growth:{host}:{k}"
                vertices.append(leaf)
                edges.append([host, leaf])
        tag = ("subdivided" if row["proof"] == "SUBDIVIDED_STAR" else "corona") + f"-{row['n']}"
        return graph_row(tag+suffix, dict(vertices=vertices, edges=edges),
                         [f"v:{i}" for i in row["paths"][0]], dict(seed=row["digest"], hosts=hosts))

    rows = []
    source = [r for r in prior if r["proof"]]
    for row in source:
        charge(row["n"] + 1)
        hub = f"v:{row['hub']}"
        eligible = {f"v:{i}" for i in row["hosts"] if i != row["hub"]}
        arms = [name for name in row["graph"]["vertices"] if name in eligible]
        rows.append(grow(row, "", []))
        need(rows[-1]["digest"] == row["digest"], "exact D292 original retained")
        rows.append(grow(row, "+arm", arms[:1]))
        if row["proof"] == "CORONA_STAR":
            rows.append(grow(row, "+hub", [hub]))
        if row["n"] in (7, 8):
            rows.append(grow(row, "+two-arms", arms[:2]))
    for index, profile in enumerate(([[2,2,0],[],[],[]], [[2],[0],[],[2],[]], [[3],[3]]), 1):
        rows.append(graph_row(f"profile-{index}", build_graph(profile)))
    need(len(rows) == len({row["digest"] for row in rows}) == 15 and max(r["order"] for r in rows) == 12,
         "exact named scientific roster")
    return rows
