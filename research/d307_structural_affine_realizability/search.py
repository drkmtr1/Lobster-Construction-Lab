"""Round-robin named coefficient, orientation, and ownership search."""

from collections import Counter, deque
from itertools import product
import json

from research.d293_compact_spectrum.model import need
from research.d303_core_spectrum_exchange.model import CaseCap, Core, Count
from research.d306_sparse_preserving_growth.growth import plan
from research.d306_sparse_preserving_growth.search import named_certificate

from .linear import Budget, LocalCap, kernel, operand


SYSTEM = dict(events=2_000_000, rows=100_000, live=20_000, bits=4096)


def count_for(meter, bounds):
    count = Count(meter, bounds)
    count.totals.update(systems=0, rows=0)
    return count


class Retained:
    def __init__(self, branch, charge):
        self.branch = branch
        root = branch["root"]
        graph = branch["retained"]
        self.names = [root, *(u for u in graph["vertices"] if u != root)]
        self.index = {v: i for i, v in enumerate(self.names)}
        self.b = graph["b"]
        self.edges = [(self.index[u], self.index[v]) for u, v in graph["edges"]]
        self.G = tuple(self.index[u] for u in branch["growing"])
        self.core = tuple(self.index[u] for u in branch["core"])
        charge(len(self.names) + 2 * self.b)
        need(self.b + 1 == len(self.names) and len(self.edges) == self.b, "actual retained tree")


def types(instance, charge):
    core_free = tuple(v for v in instance.core if v)
    pendants = tuple(i for i in range(1, instance.b + 1) if i not in instance.core)
    for choices in product((0, 2), repeat=len(core_free)):
        for leaf_slopes in product((0, 1, 2), repeat=len(pendants)):
            charge(1, "proposals")
            charge(3 * instance.b + 1, "generated")
            slopes = [0] * (instance.b + 1)
            for i, k in zip((*core_free, *pendants), (*choices, *leaf_slopes), strict=True):
                slopes[i] = k
            marked = any(slopes[i] == 2 for i in instance.G)
            compatible = marked and Counter(slopes[1:]) == Counter(abs(slopes[u] - slopes[v])
                                                                     for u, v in instance.edges)
            yield tuple(slopes), compatible


def relation(n, u, v, owner):
    row = [0] * (n + 1)
    row[v] += 1
    row[u] -= 1
    row[owner] -= 1
    return tuple(row[1:])


def direct_collision(row, slopes, charge):
    charge(1 + len(row))
    support = [i for i, val in enumerate(row, 1) if val]
    return (len(support) == 1 and slopes[support[0]] == 0) or (
        len(support) == 2 and slopes[support[0]] == slopes[support[1]]
        and row[support[0] - 1] == -row[support[1] - 1])


def signatures(instance, slopes, charge):
    """Yield every attempted sign or unused ownership and complete signed systems."""
    assignment = [None] * instance.b
    used = 0
    others = []
    for edge, (u, v) in enumerate(instance.edges):
        charge()
        if u == 0 or v == 0:
            child = max(u, v)
            charge(1, "proposals")
            assignment[edge] = (0, child, child)
            used |= 1 << child
            yield "root ownership", None
        else:
            others.append(edge)
    by_slope = {k: tuple(v for v in range(1, instance.b + 1) if slopes[v] == k)
                for k in (0, 1, 2)}
    charge(5 * instance.b)
    others.sort(key=lambda edge: (len(by_slope[abs(slopes[instance.edges[edge][0]] -
                                                   slopes[instance.edges[edge][1]])]), edge))

    def visit(depth, used):
        charge(1, "expanded")
        if depth == len(others):
            charge(1 + instance.b, "systems")
            yield "system", tuple(assignment)
            return
        e = others[depth]
        x, y = instance.edges[e]
        if slopes[x] == slopes[y]:
            dirs = ((x, y), (y, x))
        else:
            dirs = ((x, y),) if slopes[x] < slopes[y] else ((y, x),)
        for u, v in dirs:
            charge(1, "proposals")
            yield "orientation", None
            for w in by_slope[slopes[v] - slopes[u]]:
                charge(1)
                if used & (1 << w):
                    continue
                charge(1, "proposals")
                charge(1, "generated")
                row = relation(instance.b, u, v, w)
                if direct_collision(row, slopes, charge):
                    yield "partial collision", None
                    continue
                assignment[e] = (u, v, w)
                yield "ownership", None
                yield from visit(depth + 1, used | (1 << w))
                assignment[e] = None

    yield from visit(0, used)


def formal(instance, slopes, assignment, offsets, charge):
    b = instance.b
    charge(10 * b + len(instance.G))
    need(len(offsets) == len(slopes) == b + 1 and slopes[0] == offsets[0] == 0
         and all(type(k) is int and k in (0, 1, 2) for k in slopes)
         and all(slopes[v] in (0, 2) for v in instance.core)
         and any(slopes[v] == 2 for v in instance.G)
         and all(type(z) is int and (k != 0 or not v or z > 0) and (k != 2 or z <= 0)
                 for v, (k, z) in enumerate(zip(slopes, offsets, strict=True)))
         and len(set(zip(slopes, offsets, strict=True))) == b + 1,
         "exact affine types, normalization and physical marked injectivity")
    need(all(type(i) is int and 0 <= i <= b for row in assignment for i in row), "literal signed indices")
    need(len(assignment) == b and {w for _, _, w in assignment} == set(range(1, b + 1)),
         "exact actual edge ownership bijection")
    for (x, y), (u, v, w) in zip(instance.edges, assignment, strict=True):
        charge()
        need({x, y} == {u, v} and (u != 0 or w == v) and v != 0
             and slopes[v] - slopes[u] == slopes[w] and offsets[v] - offsets[u] == offsets[w],
             "exact signed edge equation at the actual endpoints")


def finish(instance, slopes, assignment, offsets, diagnostics, meter, count):
    formal(instance, slopes, assignment, offsets, count)
    branch = instance.branch
    names = instance.names
    source = branch["goals"][0]
    m = source["row"]["order"] - 1
    width = 1 + max(map(abs, offsets))
    mu = branch["listed"][branch["core"].index(branch["root"])]
    parity = (instance.b + mu) % 2
    minimum = max(16 * width, instance.b + mu)
    minimum += (parity - minimum) % 2
    q = [source["quota"][i] if v != branch["root"] else minimum - instance.b
         for i, v in enumerate(branch["core"])]
    # Compute at the registered literal alphabet if admitted; otherwise use the formal minimum only.
    base_size = m if width <= 64 else minimum
    root_i = branch["core"].index(branch["root"])
    q[root_i] = base_size - instance.b
    need(m % 2 == parity and base_size >= 16 * width, "original root parity and separated affine scale")
    roles = [(int(slopes[j] == 2), (parity - offsets[j]) if slopes[j] == 2 else offsets[j])
             for j in instance.core]
    core = Core(branch, count)
    g = {core.names.index(v) for v in branch["growing"]}
    w, overhead, _, _ = plan(core, roles, root_i, width, g, [0] * core.n, count)
    seal = None
    if width <= 64:
        T = m // 2
        labels = {name: k * T + z for name, k, z in zip(names, slopes, offsets, strict=True)}
        h = tuple(labels[v] for v in branch["core"])
        arcs = []
        for i, u in enumerate(core.names):
            if i != root_i:
                for leaf in source["pools"][u]:
                    count()
                    x = labels[leaf]
                    arcs.append((x, abs(x - h[i]), i))
        count(m + 1)
        used = set(labels.values())
        arcs.extend((x, x, root_i) for x in range(1, m + 1) if x not in used)
        adapted = branch | {"B": width, "seam": 4 * width}
        seal = named_certificate(adapted, core, h, core.magnitudes(h, count), arcs, meter, count)
        count(len(labels))
        need(all(seal["labels"][v] == x for v, x in labels.items()), "literal affine retention of named vertices")
    count(4 * instance.b + len(names) * len(names))
    return dict(branch=branch["key"], retained_names=names, slopes=slopes, offsets=offsets,
                assignment=assignment, linear=diagnostics, B=width, eta=parity, minimum_m=minimum,
                threshold_m=base_size, threshold=[v + 2 * c for v, c in zip(q, overhead, strict=True)],
                buffer=core.names[w], overhead=overhead, literal=seal)


def solve_system(instance, slopes, assignment, local):
    rows = []
    for u, v, w in assignment:
        local.live(len(rows) + 1)
        local(instance.b + 1)
        rows.append(relation(instance.b, u, v, w))
    forms = kernel(rows, instance.b, local)
    d = len(forms[0])
    need(d > 0, "admitted nonzero slope vector in kernel")
    local.fixed_rows = len(rows) + len(forms) + 1
    return operand([(0,) * d, *forms], slopes, local)


def reconstruct(face, meter, bounds, system=SYSTEM):
    count = count_for(meter, bounds)
    status = {}
    per_root = {}
    capped = []
    capped_bytes = 0
    terminal_capped = None
    active = None
    result = None
    face_cap = None
    try:
        prep = deque()
        work = deque()
        for branch in face["branches"]:
            spec = Retained(branch, count)
            root = branch["root"]
            per_root[root] = Counter()
            prep.append((spec, root, types(spec, count)))
        while prep:
            count()
            spec, root, it = prep.popleft()
            item = next(it, None)
            if item is None:
                continue
            prep.append((spec, root, it))
            slopes, compatible = item
            per_root[root]["patterns"] += 1
            if compatible:
                key = root + ":" + "".join(map(str, slopes))
                status[key] = [0, False]
                work.append((key, spec, root, slopes, signatures(spec, slopes, count)))
                per_root[root]["admitted_patterns"] += 1
        while work:
            count()
            key, spec, root, slopes, stream = work.popleft()
            item = next(stream, None)
            if item is None:
                status[key][1] = True
                per_root[root]["returned_streams"] += 1
                continue
            work.append((key, spec, root, slopes, stream))
            status[key][0] += 1
            why, assignment = item
            per_root[root][why] += 1
            if assignment is None:
                continue
            local = Budget(count, system)
            active = key, assignment, local
            try:
                offsets, info = solve_system(spec, slopes, assignment, local)
                if offsets is not None:
                    result = finish(spec, slopes, assignment, offsets, info | local.stamp(), meter, count)
                    break
            except LocalCap as stop:
                count(1 + len(assignment))
                entry = json.dumps(dict(pattern=key, system=assignment, reason=str(stop), **local.stamp()),
                                   separators=(",", ":"))
                count(len(entry) + 1)
                if capped_bytes + 2 * len(entry) + 4 > 48 * 1024**2:
                    terminal_capped = entry
                    raise CaseCap("capped-system receipt capacity")
                capped.append(entry)
                capped_bytes += 2 * len(entry) + 4
                per_root[root]["local cap"] += 1
            else:
                per_root[root][info] += 1
            active = None
    except CaseCap as stop:
        face_cap = str(stop)
        if active is not None and terminal_capped is None:
            key, assignment, meter_tail = active
            terminal_capped = json.dumps(dict(pattern=key, system=assignment, reason=face_cap,
                                              **meter_tail.stamp()), separators=(",", ":"))
    return dict(case=face["key"], status="PROVISIONAL_SUPPLIED" if result else "INCOMPLETE",
                scope="first formal witness" if result else "shared cap" if face_cap else "finite restricted traversal",
                shared_cap=face_cap, counters=count.record(), roots=per_root, streams=status,
                capped_systems=capped, terminal_capped=terminal_capped, certificate=result)
