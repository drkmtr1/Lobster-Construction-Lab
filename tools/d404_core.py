"""Named topology, maximum matching and constructive perfect-matching base for D404."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d403_signed import graph_id, named, require


def graph(vertices, edges):
    return named(dict(vertices=list(vertices), edges=list(edges)))


def adjacency(g):
    a = {v: set() for v in g["vertices"]}
    for u, v in g["edges"]:
        a[u].add(v)
        a[v].add(u)
    return a


def path(adj, vertices):
    pool = set(vertices)
    if not pool:
        return []
    if len(pool) == 1:
        return list(pool)
    ends = sorted(v for v in pool if len(adj[v] & pool) == 1)
    require(len(ends) == 2, "Core spine does not have two path endpoints")
    result = [ends[0]]
    while (next_ := (adj[result[-1]] & pool) - set(result)):
        require(len(next_) == 1, "Core spine branches")
        result.append(next_.pop())
    require(set(result) == pool, "Disconnected core spine")
    return result


def data(g, reverse=False):
    a = adjacency(g)
    c = {v for v in a if len(a[v]) > 1}
    core_inner = {v for v in c if len(a[v] & c) >= 2}
    spine = path(a, core_inner or c)
    if reverse:
        spine.reverse()
    q = {v: sorted(a[v] - c, reverse=reverse) for v in c}
    runs = []
    current = []
    for v in spine:
        if q[v]:
            if current:
                runs.append(current)
                current = []
        else:
            current.append(v)
    if current:
        runs.append(current)
    require({v for v in q if not q[v]} == {v for run in runs for v in run}, "Zero host off spine")
    sigma = sum(max(0, len(pool)-1) for pool in q.values())
    odd = sum(len(run)%2 for run in runs)
    n = len(a)
    mu = sigma + odd if n >= 3 else int(n == 1)
    return a, c, q, spine, runs, dict(n=n, sigma=sigma, odd=odd, mu=mu,
              run_lengths=sorted(map(len, runs)), caterpillar=all(len(a[v]&c) <= 2 for v in c),
              degree_variety=len({len(a[v]&c) for v in c}),
              quota_variety=len({len(q[v]) for v in c}))


def descend(g, direction):
    rev = direction == 1
    a, c, q, _, runs, metrics = data(g, rev)
    require(metrics["mu"] > 0 and metrics["n"] >= 3, "No applicable descent")
    if metrics["sigma"]:
        host = next(v for v in sorted(q, reverse=rev) if len(q[v]) >= 2)
        log = dict(kind="pendant", removed=q[host][0], neighbors=[host], merge=[])
    else:
        odd = next(r for r in runs if len(r) % 2)
        choices = list(range(0,len(odd),2))
        if rev and len(choices) > 2:
            choices.sort(key=lambda i: (abs(2*i-(len(odd)-1)),i))
        v = odd[choices[0]]
        # Off-spine core leaves are precisely the core-leaf neighbors outside the chosen path.
        spine_set = set(data(g,rev)[3])
        off = sorted((a[v] & c)-spine_set, reverse=rev)
        if off:
            h = off[0]
            require(len(a[h] & c) == 1 and len(q[h]) == 1, "Illegal off-spine arm")
            log = dict(kind="terminal", removed=h, neighbors=[v,q[h][0]], merge=[v])
        else:
            require(len(a[v]) == 2 and a[v] <= c, "Illegal internal suppression")
            ends = sorted(a[v], reverse=rev)
            log = dict(kind="internal", removed=v, neighbors=ends, merge=ends)
    x = log["removed"]
    edges = [e for e in g["edges"] if x not in e]
    if log["kind"] != "pendant":
        edges.append(log["neighbors"])
    result = graph(set(a)-{x},edges)
    require(data(result)[5]["mu"] == metrics["mu"]-1, "Deficiency did not decrease")
    return result, log


def freeze_chain(g, direction):
    current = g
    steps = []
    initial = data(g)[5]["mu"]
    for _ in range(initial):
        after, log = descend(current, direction)
        steps.append(dict(target=current, log=log, facts=data(current)[5]))
        current = after
    require(data(current)[5]["mu"] == 0, "Chain did not reach a perfect base")
    return dict(direction=direction, base=current, steps=steps)


def matching(g, reverse):
    _, _, q, _, runs, m = data(g, reverse)
    require(m["mu"] == 0, "Base does not have a perfect matching")
    if m["n"] == 2:
        return [tuple(g["vertices"])]
    pairs = [(r, pool[0]) for r,pool in q.items() if pool]
    for run in runs:
        pairs.extend(zip(run[::2],run[1::2],strict=True))
    require(len(pairs)*2 == m["n"] and set(g["vertices"]) == {v for p in pairs for v in p},
            "Matching does not use each actual name")
    return sorted(tuple(sorted(p)) for p in pairs)


def base_labels(g, direction):
    rev = direction == 1
    pairs = matching(g, rev)
    group = {v: i for i,p in enumerate(pairs) for v in p}
    adj = {i: set() for i in range(len(pairs))}
    owner = {}
    for u,v in g["edges"]:
        x,y = group[u],group[v]
        if x == y:
            continue
        require(y not in adj[x], "Quotient connector collision")
        adj[x].add(y); adj[y].add(x)
        owner[x,y] = (u,v)
        owner[y,x] = (v,u)
    require(len(owner) == 2*(len(pairs)-1), "Invalid contree")
    spine = path(adj, [i for i,a in adj.items() if len(a)>1] or list(adj))
    if rev:
        spine.reverse()
    rank = {spine[0]:0}
    lo,hi,from_high = 1,len(pairs)-1,True
    on_spine=set(spine)
    for i,u in enumerate(spine):
        assign=sorted(adj[u]-on_spine, reverse=rev)
        if i+1 < len(spine):
            assign.append(spine[i+1])
        for w in assign:
            require(w not in rank, "Off-path quotient name not a true leaf")
            if from_high:
                rank[w]=hi
                hi-=1
            else:
                rank[w]=lo
                lo+=1
        from_high=not from_high
    require(set(rank)==set(adj) and lo==hi+1, "Contree sweep incomplete")
    maximum=2*len(pairs)-1
    labels={}
    stack=[(spine[0],None,pairs[spine[0]][direction])]
    while stack:
        u,prev,even=stack.pop()
        p0,p1=pairs[u]
        labels[even]=2*rank[u]
        labels[p1 if even==p0 else p0]=maximum-2*rank[u]
        for w in sorted(adj[u]-{prev},reverse=rev):
            here,there=owner[u,w]
            other=next(name for name in pairs[w] if name!=there)
            stack.append((w,u,there if labels[here]%2==0 else other))
    return labels,dict(pairs=[list(p) for p in pairs],
                       quot_rank={str(i):r for i,r in rank.items()},
                       connectors=[list(owner[a,b]) for a,b in sorted(owner) if a<b],
                       quotient_spine=spine)

