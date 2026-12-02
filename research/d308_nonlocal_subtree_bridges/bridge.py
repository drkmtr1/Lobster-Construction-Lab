"""Independent rational labels for the physical nonlocal subtree bridge."""

from collections import deque
from fractions import Fraction
from math import lcm

from research.d293_compact_spectrum.model import need
from research.d305_consistent_band_supply.symbolic import dyadic
from research.d306_sparse_preserving_growth.symbolic import marked


def root_path(core, r, t, charge):
    parent = {r: None}
    pending = deque([r])
    while pending:
        v = pending.popleft()
        charge(1 + len(core.adj[v]))
        if v == t:
            break
        for u, _ in core.adj[v]:
            if u not in parent:
                parent[u] = v
                pending.append(u)
    path = [t]
    while path[-1] != r:
        charge()
        path.append(parent[path[-1]])
    return list(reversed(path))


def dyadic_grid(lo, hi, charge):
    """All dyadic rationals in an open interval, by increasing precision."""
    denom = 1
    while True:
        charge()
        for j in range(int(lo * denom) + 1, -int(-hi * denom // 1)):
            charge()
            q = Fraction(j, denom)
            if lo < q < hi:
                yield q
        denom *= 2


def pair_values(a, used, charge):
    for x in dyadic_grid(a/3, a/2, charge):
        pair = x, a-x
        charge(1 + 2*len(used))
        if not any(dyadic(v, y) for v in pair for y in used):
            return pair
    raise AssertionError("finite class exclusions")


def missing_maximum(vertices, edges, y, charge):
    """D297 leaf-root construction, with its auxiliary zero already omitted."""
    adj = {v: [] for v in vertices}
    for u, v in edges:
        charge()
        adj[u].append(v)
        adj[v].append(u)
    a = {y: Fraction(1)}
    parent = {y: None}
    order = [y]
    for v in order:
        kids = [u for u in adj[v] if u != parent[v]]
        charge(1 + len(kids))
        for u in kids:
            need(u not in parent, "actual middle subtree is a tree")
            parent[u] = v
            order.append(u)
        for j in range(0, len(kids)-1, 2):
            a[kids[j]], a[kids[j+1]] = pair_values(a[v], list(a.values()), charge)
        if len(kids) % 2:
            a[kids[-1]] = a[v] / 2
    weights = {abs(a[u]-a[v]) for u,v in edges}
    charge(2*len(vertices) + len(edges))
    need(len(a) == len(vertices) and len(set(a.values())) == len(vertices) and max(a.values()) == a[y] == 1
         and weights == set(a.values())-{a[y]}, "exact physical missing-maximum palette")
    return a


def construct(core, instance, r, t, growing, charge):
    """Select actual ports and assemble one exact affine operand for a frozen bridge fixture."""
    need(r != t and {r,t} <= growing, "actual marked bridge endpoints")
    path = root_path(core,r,t,charge)
    need(len(path) >= 4, "marked endpoints at distance at least three")
    barrier = lambda v: core.q[v] == 0 and len(core.adj[v]) % 2 == 0
    hits = [i for i,v in enumerate(path) if barrier(v)]
    need(hits, "this fixture uses a real barrier")
    if len(path)-1-hits[0] == 1:
        path.reverse()
        r,t = t,r
        hits = [i for i,v in enumerate(path) if barrier(v)]
    p_i = hits[0]
    p,x,y = path[p_i],path[p_i+1],path[-2]
    need(p_i >= 1 and len(path)-1-p_i >= 2 and core.names[r] == instance.names[0],
         "actual oriented root and disjoint bridge cuts")
    children, E, _, highq, _ = marked(core,r,growing,charge)
    start = path[1]
    follow = dict(zip(path[1:p_i],path[2:p_i+1],strict=True))
    middle = [x]
    for v in middle:
        charge(1+len(children[v]))
        middle.extend(u for u in children[v] if u != t)
    in_subtree = set(middle)
    q_low = lambda v: (1 if core.q[v] % 2 else 2) if v in growing else core.q[v]
    leafs = core.goal["pools"]
    mids = [core.names[v] for v in middle]
    edges = [(core.names[u],core.names[v]) for u,v in core.edges if u in in_subtree and v in in_subtree]
    for v in middle:
        u = core.names[v]
        charge(1+q_low(v))
        need(len(leafs[u]) == q_low(v), "exact frozen low middle quotas")
        mids.extend(leafs[u])
        edges.extend((u,w) for w in leafs[u])
    a = missing_maximum(mids, edges, core.names[y], charge)
    xy = {core.names[r]:(0,Fraction(0)), core.names[start]:(2,Fraction(0))}
    low, high, frozen = {}, {core.names[start]:Fraction(0)}, {}
    p_name,x_name,y_name,t_name = (core.names[i] for i in (p,x,y,t))
    special = leafs[t_name][0]
    lam = None

    def add_low(w,f):
        low[w] = f
        xy[w] = 0,f

    def add_high(w,b):
        high[w] = b
        xy[w] = 2,-b

    def fresh(b=None):
        for z in dyadic_grid(Fraction(1),Fraction(2),charge):
            charge(1+len(low)+len(frozen)+len(high))
            if not any(dyadic(z,g) for g in (*low.values(),*frozen.values())) and (
                    b is None or b+z not in high.values()):
                return z
        raise AssertionError("finite low and offset exclusions")

    for v in children[r]:
        if v != start:
            add_low(core.names[v],fresh())
    visit = list(children[r])
    selected = {}
    for v in visit:
        if v in in_subtree:
            visit.extend(children[v])
            continue
        u = core.names[v]
        kids = children[v]
        visit.extend(kids)
        retained = leafs[u].copy()
        need(len(retained) == (highq[v] if u in high else q_low(v)), "literal frozen branch quota")
        if u not in high:
            names = [*(core.names[w] for w in kids),*retained]
            for j in range(0,len(names)-1,2):
                f,g = pair_values(low[u], [*low.values(),*frozen.values()], charge)
                add_low(names[j],f)
                add_low(names[j+1],g)
            if len(names)%2:
                add_low(names[-1],low[u]/2)
            continue
        b = high[u]
        if v == p:
            for lam in dyadic_grid(Fraction(1),Fraction(2),charge):
                charge(1+len(a)*len(low)+2*len(high))
                if (not any(dyadic(lam*q,z) for q in a.values() for z in low.values())
                        and b+lam*a[x_name] not in high.values()
                        and b+lam*(a[x_name]+a[y_name]) not in high.values()):
                    break
            frozen.update({w:lam*q for w,q in a.items()})
            xy.update({w:(0,q) for w,q in frozen.items()})
            add_high(t_name,b+frozen[x_name])
            add_high(special,b+frozen[x_name]+frozen[y_name])
            kids = [w for w in kids if w != x]
            high_kids = [w for w in kids if E[w] is not None][:len(kids)//2]
            need(len(kids)%2 == 0 and len(high_kids)*2 == len(kids) and not retained,
                 "actual inactive barrier off-path pairing")
        elif v == t:
            retained.remove(special)
            high_kids = []
            need(len(retained) >= len(kids)+1, "special leaf reserved before terminal pairing")
        elif v in follow:
            required = follow[v]
            d,e = divmod(len(kids)+len(retained),2)
            h = max(1,d-len(retained)+e)
            others = [w for w in kids if w!=required and E[w] is not None]
            high_kids = [required,*others[:h-1]]
            need(e <= len(retained) and len(high_kids)==h and h<=min(len(kids),d),
                 "actual eligible high prefix continuation")
        else:
            need(E[v] is not None, "ordinary high side witness")
            high_kids = list(E[v])
        d,e = divmod(len(kids)+len(retained),2)
        if e:
            need(bool(retained), "actual remaining pendant midpoint")
            xy[retained.pop()] = 1,-b/2
        extra = d-len(high_kids)
        need(0 <= extra <= len(retained), "exact high child count after reserved leaf")
        plus = [core.names[w] for w in high_kids]+retained[:extra]
        minus = [core.names[w] for w in kids if w not in high_kids]+retained[extra:]
        selected[u] = dict(low=minus,high=plus)
        for low_child,high_child in zip(minus,plus,strict=True):
            z = fresh(b)
            add_low(low_child,z)
            add_high(high_child,b+z)
    need(lam is not None and set(xy)==set(instance.names), "exact complete actual bridge tree")
    charge(3*len(xy))
    scale = lcm(*(z.denominator for _,z in xy.values()))
    expressions = [(k,int(scale*z)) for k,z in (xy[u] for u in instance.names)]
    owners = {expr:i for i,expr in enumerate(expressions) if i}
    need(len(owners)==instance.b, "distinct affine coordinates")
    signed = []
    for u,v in instance.edges:
        charge()
        if expressions[u]>expressions[v]:
            u,v=v,u
        k,z = expressions[v]
        a0,b0 = expressions[u]
        w = owners.get((k-a0,z-b0))
        need(w is not None,"equal actual bridge palettes")
        signed.append((u,v,w))
    return ([a for a,_ in expressions],[b for _,b in expressions],signed,
            dict(bridge=[p_name,x_name,y_name,t_name], subtree=mids, edges=edges,
                 lambda_pair=[lam.numerator,lam.denominator], scale=scale, chosen=selected,
                 frozen={name:[a.numerator,a.denominator] for name,a in frozen.items()},
                 ordinary_low={name:[a.numerator,a.denominator] for name,a in low.items()}))

