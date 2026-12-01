"""Two independent complete enumerations of the registered interleavings."""
from itertools import combinations, permutations, product
from time import perf_counter, process_time

from . import model as m

INITIAL = [{"visits": 130, "local": 46_606, "total": 959_956},
           {"visits": 130, "local": 43_680, "total": 893_484, "generator": 2_000_000}]
FIXED = [{"visits": 4, "local": 50_000, "total": 200_000},
         {"visits": 4, "local": 50_000, "total": 200_000, "generator": 200_000}]


class Limit(Exception):
    pass


class Engine:
    def __init__(self, meter, limits):
        self.meter = meter
        self.limits = limits
        self.visits = self.total = self.local = self.generator = 0

    def tick(self, generating=False):
        caps = self.meter.limits
        if ((generating and self.generator >= self.limits["generator"])
                or (not generating and (self.local >= self.limits["local"] or self.total >= self.limits["total"]))
                or self.meter.events >= caps["events"] - 3_000_000
                or process_time() - self.meter.start_cpu >= caps["cpu_seconds"] - 16
                or perf_counter() - self.meter.start_wall >= caps["wall_seconds"] - 16):
            raise Limit()
        if generating:
            self.generator += 1
        else:
            self.local += 1
            self.total += 1
        self.meter.charge()

    def run(self, method, template, need):
        self.visits += 1
        m.require(self.visits <= self.limits["visits"], "exact layout visits")
        self.local = 0
        supplied = {}
        complete = True
        try:
            method(template, need, supplied, self)
        except Limit:
            complete = False
        return {"status": {q: "SUPPLIED" if q in supplied else "EXHAUSTED" if complete else "INCOMPLETE"
                           for q in need}, "witnesses": supplied, "nodes": self.local}

    def counts(self):
        return {"visits":self.visits,"nodes":self.total,"generator":self.generator}


def options(layout):
    if layout == (1,):
        return ("one", "odd")
    return ("even",) if sum(layout) == 2 else ("odd",)


def steps(x):
    return [(2,)] if len(x["terminals"]) == 1 else [(2,0),(1,1),(0,2)]


def affine_candidate(x, order, need, meter):
    """Coefficient form used by the insertion traversal."""
    w = x["widths"]
    prefix = [0]
    where = {}
    for j, v in enumerate(order):
        where[v] = j
        prefix.append(prefix[-1] + w[v])
    minimum = [prefix[max(where[a],where[b])] - prefix[min(where[a],where[b])+1] + 1
               for a,b in x["edges"]]
    eo = sorted(range(len(minimum)), key=minimum.__getitem__)
    meter.charge(len(w) + len(eo))
    old_len = len(x["old_edge_order"])
    if [e for e in eo if e < old_len] != x["old_edge_order"]:
        return {}
    if not m.equations(x, order, eo, w):
        return {}
    for vector in x["vectors"]:
        meter.charge(len(eo))
        if not m.equations(x, order, eo, vector, constant=0):
            return {}
    found = {}
    if "one" in need:
        found["one"] = {"order":list(order),"edge_order":eo,"direction":None}
    for q in need:
        if q == "one":
            continue
        for direction in steps(x):
            meter.charge(len(eo))
            if m.equations(x, order, eo, m.slope_vector(len(w),x["terminals"],direction), constant=0):
                found[q] = {"order":list(order),"edge_order":eo,"direction":list(direction)}
                break
    return found


def primary(x, need, supplied, engine):
    start = len(x["old_order"])
    word = x["old_order"].copy()

    def insert(identity):
        engine.tick()
        if identity == len(x["widths"]):
            supplied.update(affine_candidate(x,word,[q for q in need if q not in supplied],engine.meter))
            return len(supplied) == len(need)
        for gap in range(len(word)+1):
            word.insert(gap,identity)
            stop = insert(identity+1)
            word.pop(gap)
            if stop:
                return True
        return False

    insert(start)


def endpoint_intervals(x, order, widths):
    bands = {}
    current = 0
    for v in order:
        bands[v] = (current, current + widths[v] - 1)
        current += widths[v]
    rows = []
    for a,b in x["edges"]:
        u,v = sorted((bands[a],bands[b]))
        rows.append((v[0]-u[1],v[1]-u[0]))
    return rows


def literal_tiling(rows, order, size):
    at = 1
    for e in order:
        left,right = rows[e]
        if left != at or right < left:
            return False
        at = right+1
    return at == size


def literal_candidate(x, order, need, meter):
    w = x["widths"]
    intervals = endpoint_intervals(x,order,w)
    eo = sorted(range(len(intervals)),key=intervals.__getitem__)
    old_count = len(x["old"]["edges"])
    meter.charge(len(w)+len(intervals))
    if [e for e in eo if e < old_count] != x["old_edge_order"] or not literal_tiling(intervals,eo,sum(w)):
        return {}
    for delta in x["vectors"]:
        updated = [a+b for a,b in zip(w,delta,strict=True)]
        meter.charge(len(w)+len(intervals))
        if not literal_tiling(endpoint_intervals(x,order,updated),eo,sum(updated)):
            return {}
    found = {}
    if "one" in need:
        found["one"] = {"order":list(order),"edge_order":eo,"direction":None}
    for q in need:
        if q == "one":
            continue
        size = len(x["terminals"])
        for delta in product(range(3), repeat=size):
            if sum(delta) != 2:
                continue
            updated = w.copy()
            for v, amount in zip(x["terminals"],delta,strict=True):
                updated[v] += amount
            meter.charge(len(w)+len(intervals))
            if literal_tiling(endpoint_intervals(x,order,updated),eo,sum(updated)):
                found[q] = {"order":list(order),"edge_order":eo,"direction":list(delta)}
                break
    return found


def independent(x, need, supplied, engine):
    n = len(x["widths"])
    inherited = x["old_order"]
    new = range(len(inherited),n)
    for chosen in combinations(range(n),len(new)):
        engine.tick(generating=True)
        occupied = set(chosen)
        for ordered in permutations(new):
            engine.tick()
            old_it, new_it = iter(inherited), iter(ordered)
            word = [next(new_it) if j in occupied else next(old_it) for j in range(n)]
            supplied.update(literal_candidate(x,word,[q for q in need if q not in supplied],engine.meter))
            if len(supplied) == len(need):
                return


def exterior_end_order(x, growing):
    """Preserved translated old band and fixed boundary distance at actual endpoint."""
    if x["operation"] != "B":
        return None
    old = x["old_order"]
    index = old.index(x["host"])
    widths = x["widths"]
    q = sum(widths[v] for v in x["terminals"])
    for complement, tail in ((False,old[index+1:]),(True,old[:index])):
        if any(sum(v[i] for i in tail) for v in x["vectors"]):
            continue
        deficit = sum(widths[i] for i in tail)
        if deficit > q or (growing and deficit == q):
            continue
        sizes = [w for w in (q-deficit,deficit) if w]
        for leaves in permutations(x["terminals"]):
            if [widths[i] for i in leaves] != sizes:
                continue
            below = list(leaves[:1]) if q > deficit else []
            above = list(leaves[len(below):])
            s,c = x["frontier"],x["center"]
            order = ([c,*old,*above,s,*below] if complement else [*below,s,*above,*old,c])
            direction = [2 * (i in below) for i in x["terminals"]] if growing else None
            return order,direction
    return None


def symbolic(position, meter):
    t = position["representative"]
    p = position["program"]
    result = {}
    for chamber in m.CHAMBERS:
        q = m.BASE[chamber]
        layouts = [(q,)] if position["extreme"] else [v for v in m.LAYOUTS if sum(v) == q]
        for layout in layouts:
            x = m.add_slots(t,p,position["operation"],position["host"],layout)
            if position["extreme"]:
                candidate = (m.extreme_order(x), [2] if chamber != "one" else None)
            else:
                candidate = exterior_end_order(x, chamber != "one")
            if candidate is None:
                continue
            order,direction = candidate
            data = endpoint_intervals(x,order,x["widths"])
            eo = sorted(range(len(data)),key=data.__getitem__)
            meter.charge(len(data)+len(order))
            m.require(literal_tiling(data,eo,sum(x["widths"])), "derived symbolic spectrum")
            result[chamber] = {"order":order,"edge_order":eo,"direction":direction,
                               "layout":list(layout),"source":"EXTREME" if position["extreme"] else "FIXED_END_DEFICIT"}
            break
    return result
