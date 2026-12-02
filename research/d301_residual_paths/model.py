"""Exact fixed-placement allocation and bounded explicit placement discovery."""
from random import Random
from time import perf_counter, process_time

from research.d293_compact_spectrum.model import need
from research.d293_compact_spectrum.search import check_final


class CaseCap(Exception):
    """Prospective resource refusal, never a mathematical exclusion."""


class Case:
    def __init__(self, meter, limits):
        self.meter, self.limits = meter, limits
        self.cpu, self.wall = process_time(), perf_counter()
        self.events = self.generated = self.expanded = self.placements = 0

    def charge(self, amount=1, kind=None):
        if (self.events+amount>self.limits["events"]
                or process_time()-self.cpu>=self.limits["cpu_seconds"]
                or perf_counter()-self.wall>=self.limits["wall_seconds"]):
            raise CaseCap("case events/time")
        if kind:
            old = getattr(self,kind)
            if old>=self.limits[kind]:
                raise CaseCap(kind)
            setattr(self,kind,old+1)
        self.meter.charge(amount)
        self.events += amount

    def totals(self):
        return {k:getattr(self,k) for k in ("events","generated","expanded","placements")} | {
            "cpu_seconds":process_time()-self.cpu, "wall_seconds":perf_counter()-self.wall}


def palettes(spec,h,charge):
    row = spec["row"]
    m = row["order"]-1
    charge(len(row["core"])+len(row["core_edges"]))
    need(set(h)==set(row["core"]) and all(type(x) is int and 0<=x<=m for x in h.values())
         and len(set(h.values()))==len(h) and 0 in h.values(), "injective core with actual zero")
    s = {abs(h[u]-h[v]) for u,v in row["core_edges"]}
    need(len(s)==len(row["core_edges"]), "distinct core differences")
    a = set(h.values())-{0}
    full = set(range(1,m+1))
    charge(m)
    return a,s,full-a,full-s


def components(arcs, R, D, charge):
    charge(len(arcs)+len(R)+len(D))
    by_x = {x:(y,u) for x,y,u in arcs}
    need(len(arcs)==len(by_x)==len(R) and set(by_x)==set(R)
         and {y for y,_ in by_x.values()}==set(D) and len(D)==len(R),"exact residual ports")
    seen, paths, cycles = set(), [], []
    for first in sorted(R-D)+sorted(R&D):
        charge()
        if first in seen:
            continue
        path = []
        x = first
        while x in by_x and x not in seen:
            charge()
            seen.add(x)
            y,u = by_x[x]
            path.append([x,y,u])
            x = y
        if first in R-D:
            need(x in D-R,"path terminal lacks correct residual distinction")
            paths.append(path)
        else:
            need(x == first and all(a in R&D for a,_,_ in path),"cycle must return to its first port")
            cycles.append(path)
    need(seen==R and len(paths)==len(R-D),"all active ports covered")
    return dict(paths=paths,cycles=cycles)


def pack(spec,h,arcs,meter,charge=None):
    if charge is None:
        charge=meter.charge
    a,s,R,D=palettes(spec,h,charge)
    m=spec["row"]["order"]-1
    labels=dict(h)
    by_host={u:[] for u in h}
    for x,y,u in arcs:
        charge()
        need(u in h and type(x) is type(y) is int and 1<=x<=m and 1<=y<=m
             and abs(x-h[u])==y,"physical colored arc")
        by_host[u].append(x)
    for u, xs in by_host.items():
        charge(len(xs)+1)
        need(len(xs)==spec["quotas"][u],"exact host quota")
        labels.update(zip(spec["pools"][u],sorted(xs),strict=True))
    receipt=components(arcs,R,D,charge)
    row=spec["row"]
    names=row["graph"]["vertices"]
    charge(1+4*m)
    check_final(row,[labels[v] for v in names],meter)
    reverse={row["reverse_map"][v]:n for v,n in labels.items()}
    return dict(core=h,A=sorted(a),S=sorted(s),R=sorted(R),D=sorted(D),**receipt,labels=labels,
                reverse=reverse,weights=[abs(labels[u]-labels[v]) for u,v in row["graph"]["edges"]],
                reverse_weights=[abs(reverse[u]-reverse[v]) for u,v in row["reversed"]["edges"]])


def allocate(spec,h,case):
    """Branch on the least supported unused numeric label or difference."""
    _,_,R,D=palettes(spec,h,case.charge)
    if not R:
        return []
    values, weights, hosts=sorted(R),sorted(D),list(h)
    jmap={y:j for j,y in enumerate(weights)}
    qs=[spec["quotas"][u] for u in hosts]
    rows=[[] for _ in values]
    cols=[[] for _ in weights]
    for i,x in enumerate(values):
        for k,u in enumerate(hosts):
            case.charge()
            y=abs(x-h[u])
            if qs[k] and y in jmap:
                j=jmap[y]
                item=(i,j,k)
                rows[i].append(item)
                cols[j].append(item)
    chosen=[]
    def rec(left,right):
        case.charge(1,"expanded")
        if not left:
            return True
        least=None
        for remaining, options in ((left,rows),(right,cols)):
            for index, available in enumerate(options):
                case.charge()
                if not (remaining>>index)&1:
                    continue
                live=[]
                for i,j,k in available:
                    case.charge()
                    if qs[k] and (left>>i)&1 and (right>>j)&1:
                        live.append((i,j,k))
                if not live:
                    return False
                if least is None or len(live)<len(least):
                    least=live
        need(least is not None,"unmet cell selection")
        for i,j,k in least:
            case.charge(1,"generated")
            qs[k] -= 1
            chosen.append((values[i],weights[j],hosts[k]))
            if rec(left^(1<<i),right^(1<<j)):
                return True
            chosen.pop()
            qs[k] += 1
        return False
    case.charge(1,"generated")
    mask=(1<<len(R))-1
    return chosen if rec(mask,mask) else None


def evaluate(spec,meter,limits,seed,placements=None):
    case=Case(meter,limits)
    row=spec["row"]
    m=row["order"]-1
    core=row["core"]
    edges=row["core_edges"]
    rng=Random(seed)
    hits=[]
    hit_keys=set()
    status="BOUNDED_OBSERVATION"
    try:
        remaining=iter(placements) if placements is not None else None
        # Draw at most the charged placement limit. Repeat proposals are charged.
        while len(hits)<(1 if remaining is not None else 4):
            if remaining is None:
                case.charge(1+len(core),"placements")
                root=rng.randrange(len(core))
                values=rng.sample(range(1,m+1),len(core)-1)
                values.insert(root,0)
                h=dict(zip(core,values,strict=True))
            else:
                h=next(remaining,None)
                if h is None:
                    break
                case.charge(1+len(core),"placements")
            case.charge(1,"generated")
            case.charge(1,"expanded")
            key=tuple(h[u] for u in core)
            case.charge(len(edges))
            s={abs(h[u]-h[v]) for u,v in edges}
            if len(s)!=len(edges) or key in hit_keys:
                continue
            root=next(u for u in core if h[u]==0)
            if m in h.values() and m not in s:
                continue
            if m-max(h.values())>spec["quotas"][root]:
                continue
            arcs=allocate(spec,h,case)
            if arcs is not None:
                hits.append(pack(spec,h,arcs,meter,case.charge))
                hit_keys.add(key)
    except CaseCap as stop:
        status="INCOMPLETE"
        reason=str(stop)
    else:
        reason="hit target" if hits else "selector list returned"
    return dict(case=row["case"],status=status,reason=reason,observations=hits,**case.totals())
