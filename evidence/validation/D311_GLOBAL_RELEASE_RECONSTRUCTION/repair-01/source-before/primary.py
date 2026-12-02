"""Exact label-first allocation and endpoint difference receipts."""
from itertools import permutations
from time import perf_counter, process_time

from lcl.verify import verify_certificate


class StopInput(Exception):
    pass


class Budget:
    def __init__(self, meter, limits):
        self.tally = dict(gaps=0, pairs=0, generated=0, expanded=0, allocations=0, events=0)
        self.where = {}
        self.meter = meter
        self.limits = limits
        self.time_check = 0

    def tick(self, count=1, k=None):
        if k and self.tally[k] >= self.limits[k]:
            raise StopInput(k, self)
        events = self.tally["events"]
        if events + count > self.limits["events"]:
            raise StopInput("events", self)
        if events >= self.time_check:
            self.time_check = events + 512
            if process_time() - self.meter.start_cpu >= self.limits["cpu_seconds"]:
                raise StopInput("cpu_seconds", self)
            if perf_counter() - self.meter.start_wall >= self.limits["wall_seconds"]:
                raise StopInput("wall_seconds", self)
        if k:
            self.tally[k] += 1
        self.tally["events"] += count
        self.meter.charge(count)


def intervals(edges, f, budget):
    old = {}
    for x, y in edges:
        budget.tick(7)
        lo, hi = sorted((f[x],f[y]))
        old[hi-lo] = ((1 << (hi-lo))-1) << (lo+1)
    blocked = 0
    for d, bits in old.items():
        budget.tick(4)
        if d+1 in old:
            blocked |= bits & ~old[d+1]
    return blocked


def allocate(R, D, core, quotas, old, budget):
    """Return maximum preferred host/label count and one exact colored allocation."""
    options = {}
    cover = set()
    for x in R:
        budget.tick(6*len(core)+3)
        options[x] = [(v,abs(x-y)) for v,y in core.items() if quotas[v] and abs(x-y) in D]
        if not options[x]:
            return None, None
        cover.update(d for _,d in options[x])
    if cover != D:
        return None, None
    rank = sorted(R, key=lambda x:(len(options[x]),x))
    room = dict(quotas)
    used = set()
    rows = []
    best, saved = -1, None

    def step(i, score):
        nonlocal best, saved
        budget.where["depth"] = i
        budget.where["rows"] = rows
        budget.tick(4, "expanded")
        if i == len(rank):
            budget.tick(4+len(rank), "allocations")
            if score > best:
                best, saved = score, list(rows)
                budget.where["incumbent"] = {"score":score,"rows":saved}
            return
        if score + len(rank)-i <= best:
            return
        x = rank[i]
        for v,d in options[x]:
            budget.where["next_row"] = (x,d,v)
            budget.tick(6)
            if d in used or not room[v]:
                continue
            budget.tick(5, "generated")
            used.add(d)
            rows.append((x,d,v))
            room[v] -= 1
            step(i+1,score+int((x,v) in old))
            room[v] += 1
            rows.pop()
            used.remove(d)
    budget.tick(1, "generated")
    step(0,0)
    return (None, None) if saved is None else (best, saved)


def delta(M, M0, budget):
    """Colored symmetric difference. Each signed edge keeps its host identity."""
    a,b = set(map(tuple,M)),set(map(tuple,M0))
    signed = [(1,row) for row in sorted(a-b)] + [(-1,row) for row in sorted(b-a)]
    at = {}
    for i,(_, (x,d,_)) in enumerate(signed):
        budget.tick(7)
        for key in ((0,x),(1,d)):
            at.setdefault(key,[]).append(i)
    unseen = set(range(len(signed)))
    parts = []
    while unseen:
        budget.tick(2*len(unseen))
        todo = [min(unseen)]
        indices = []
        vertices = set()
        while todo:
            budget.tick(10)
            i = todo.pop()
            if i not in unseen:
                continue
            unseen.remove(i)
            indices.append(i)
            _,(x,d,_) = signed[i]
            for key in ((0,x),(1,d)):
                vertices.add(key)
                todo.extend(at[key])
        ends = sorted(key for key in vertices if len(at[key]) == 1)
        vector = {}
        edges = []
        for i in sorted(indices):
            budget.tick(5)
            sign,(x,d,v) = signed[i]
            edges.append((sign,x,d,v))
            vector[v] = vector.get(v,0)+sign
        if (len(ends) not in (0,2) or
                sum(e[0] for e in edges) != int(bool(ends)) or
                (ends and [x[0] for x in ends] != [0,1])):
            raise ValueError("alternating component boundaries")
        parts.append(dict(kind="path" if ends else "cycle", ends=ends, edges=edges,
                          displacement={k:v for k,v in vector.items() if v}))
    return parts


def named(row, host, rows, preferred, m, budget):
    labels = dict(host)
    used_labels = set()
    for x,d,v in rows:
        budget.tick(6)
        name = preferred.get((x,v))
        if name is not None:
            labels[name] = x
            used_labels.add(x)
    for v, leaves in row["pools"].items():
        budget.tick(3+4*len(rows))
        rest = sorted(x for x,_,h in rows if h == v and x not in used_labels)
        labels.update(zip((leaf for leaf in leaves if leaf not in labels), rest, strict=True))
    reverse = {row["reverse_map"][v]:m-x for v,x in labels.items()}
    budget.tick(100*(m+1))
    budget.meter.named += 2
    if not (verify_certificate(row["original"],labels,row["original_digest"])["valid"] and
            verify_certificate(row["reverse"],reverse,row["reverse_digest"])["valid"]):
        raise ValueError("actual original/reversal certificate")
    return labels,reverse


def run(row, stream, item, budget, out, retain):
    f = item["f"]
    u,v = stream["hosts"]
    w = stream["w"]
    m = len(f)
    active = row["core"]
    q = {h:len(row["pools"][h]) for h in active}
    c = {h:q[h]-1 for h in active}
    edges = row["core_edges"]
    for x,y in edges:
        budget.tick(3)
        c[x] += 1
        c[y] += 1
    cw = c[u]+c[v]-1
    outside = [h for h in active if h not in (u,v)]
    source = [(h,leaf) for h in outside for leaf in row["pools"][h]]
    untouched = [(x,y) for x,y in edges if {x,y}.isdisjoint((u,v))]
    forbidden = intervals(untouched,f,budget)
    out.update(forbidden=forbidden, merged_release=q[u]+q[v], outside=len(source), gaps=[], endpoint_witnesses=[])
    for p in [0,m,*range(1,m)]:
        budget.where = {"gap":p, "step":"gap"}
        budget.tick(12*m+12,"gaps")
        g = {"gap":p, "geometry": [], "best":None, "done":False}
        out["gaps"].append(g)
        if forbidden & (1<<p):
            g["done"] = True
            continue
        shift = {x:y+(y>=p) for x,y in f.items()}
        host = {h:shift[h] for h in outside}
        pref = {(shift[leaf],h):leaf for h,leaf in source}
        pool = sorted(set(range(m+1))-set(host.values()))
        const = sum(c[h]*(f[h]>=p) for h in outside)-cw*f[w]
        for a,b in permutations(pool,2):
            budget.where = {"gap":p,"pair":(a,b),"step":"core"}
            budget.tick(8+4*len(edges),"pairs")
            host[u], host[v] = a,b
            fixed = {abs(host[x]-host[y]) for x,y in edges}
            if len(fixed) != len(edges):
                continue
            R = tuple(x for x in pool if x not in (a,b))
            D = set(range(1,m+1))-fixed
            budget.tick(10+6*len(source))
            old = {(x,abs(x-host[h]),h) for x,h in pref if x in R and abs(x-host[h]) in D}
            blocked = len(source)-len(old)
            if (const+c[u]*a+c[v]*b) % 2:
                g["geometry"].append([a,b,"parity",blocked,None])
                continue
            budget.where["step"] = "allocation"
            budget.where["core"] = dict(host)
            score, rows = allocate(R,D,host,q,pref,budget)
            if rows is None:
                g["geometry"].append([a,b,"infeasible",blocked,None])
                continue
            endpoint = p in (0,m)
            if endpoint or g["best"] is None or score>g["best"]["retained"]:
                budget.where = {"gap":p,"pair":(a,b),"step":"certificate",
                                "core":dict(host),"incumbent":{"score":score,"rows":rows}}
                labels,reverse = named(row,host,rows,pref,m,budget)
                witness = dict(gap=p, pair=(a,b), core=dict(host), fixed=sorted(fixed),
                               R=R, D=sorted(D), rows=rows, retained=score, blocked=blocked,
                               outside_changed=len(source)-score, additional=len(source)-blocked-score,
                               labels=labels, reverse=reverse)
                if endpoint:
                    budget.tick(40+20*len(old))
                    if len({x for x,_,_ in old})!=len(old) or len({d for _,d,_ in old})!=len(old):
                        raise ValueError("old endpoint rows do not match")
                    defect = len(R)-len(old)
                    k = len(edges)-len(untouched)-1
                    if defect>q[u]+q[v]+k+3:
                        raise ValueError("exact endpoint defect")
                    parts = delta(rows,old,budget)
                    diff = {h:q[h]-sum(t==h for _,_,t in old) for h in active}
                    if (sum(z["kind"]=="path" for z in parts)!=defect or
                            any(sum(z["displacement"].get(h,0) for z in parts)!=x for h,x in diff.items())):
                        raise ValueError("exact path count or color displacement")
                    witness.update(M0=sorted(old), defect=defect, components=parts, displacement=diff)
                retain(witness)
                if endpoint:
                    out["endpoint_witnesses"].append(witness)
                if g["best"] is None or score>g["best"]["retained"]:
                    g["best"] = witness
            g["geometry"].append([a,b,"positive",blocked,score])
        g["done"] = True
