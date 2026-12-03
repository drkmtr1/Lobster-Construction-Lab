"""Actual child-edge ownership, separator travel and D324 minimum-width tests."""
from collections import Counter, deque

from research.d320_direct_classes.cohort import need
from research.d323_leaf_augmentation.model import signature


def all_paths(adjacency, charge):
    paths = {}
    for source in adjacency:
        queue = deque([(source, (source,))])
        while queue:
            last, path = queue.popleft()
            charge(8 + len(adjacency[last]) + len(path))
            paths[source, last] = path
            for nxt in adjacency[last]:
                if len(path) == 1 or nxt != path[-2]:
                    queue.append((nxt, (*path, nxt)))
    return paths


def geometry(adj, root, paths):
    parents = {v: paths[root,v][-2] for v in adj if v != root}
    descendants = {child: frozenset(v for v in adj if child in paths[root,v])
                   for child in parents}
    return parents, descendants


def validate_routes(adj, root, parents, owners, routes, cut, charge):
    names = set(adj) - {root}
    charge(34*len(adj)**2)
    need(set(owners)==set(owners.values())==set(routes)==set(cut)==names,
         "actual ownership permutation and complete separator data")
    need(all(owners[v]==v for v in adj[root]), "root neighbor fixed owner")
    passes = Counter()
    for v, path in routes.items():
        need(path and path[0]==v and path[-1]==owners[v],
             "literal route origin and sink")
        need(all(a != c for a,_,c in zip(path,path[1:],path[2:])) and len(path)==len(set(path)),
             "no immediate backtracking or repeat")
        for a,b in zip(path,path[1:]):
            need(b in adj[a], "route has actual incidence")
            passes[a,b] += 1
    for child, parent in parents.items():
        need(passes[child,parent]==passes[parent,child]==cut[child],
             "balanced strands match exact directional cut counts")


def ownership(adj, root, values, paths, pairs, charge):
    parents, descendant = pairs
    charge(24*len(adj)**2)
    need(set(values)==set(adj) and all(type(x) is int for x in values.values())
         and values[root]==0 and sorted(values.values())==list(range(len(adj))),
         "exact compact alphabet at the actual host")
    inverse = {label:name for name,label in values.items()}
    owners = {v:inverse[abs(values[v]-values[p])] for v,p in parents.items()}
    need(set(owners.values())==set(parents), "actual differences give the full owner permutation")
    routes = {v:paths[v,w] for v,w in owners.items()}
    cut = {v:sum(owners[x] not in side for x in side) for v,side in descendant.items()}
    validate_routes(adj, root, parents, owners, routes, cut, charge)
    return {"max":max(cut.values(),default=0),"parent":parents,"ownership":owners,
            "flows":cut,"routes":routes,
            "retained_local_maximum":{
                v:max(side,key=values.__getitem__) in {owners[x] for x in side}
                for v,side in descendant.items()}}


def normalizations(values, root):
    m = len(values)-1
    a = values[root]
    reflected = {v:m-x for v,x in values.items()} if 2*a >= m else None
    if 2*a < m:
        return (values,)
    if 2*a > m:
        return (reflected,)
    return values,reflected


def retained_inputs(row, root, leaf, values):
    names = tuple(v for v in row["original"]["vertices"] if v != leaf)
    keys = {v:i for i,v in enumerate(names)}
    edges = tuple((keys[u],keys[v]) for u,v in row["original"]["edges"] if leaf not in (u,v))
    return names,keys[root],edges,tuple(values[v] for v in names)


def columns(h, sig, edges):
    a,order,lows,codes = sig
    hi = order[len(lows):]
    position = {v:j+1 for j,v in enumerate(hi)}
    b = len(edges)
    result=[]
    for j in range(1,len(hi)+2):
        column=[]
        for (u,v),code in zip(edges,codes,strict=True):
            high,low=(u,v) if h[u]>h[v] else (v,u)
            left = int(position.get(high,0)>=j)-int(position.get(low,0)>=j)
            if code<0:
                left-=1
            elif code>b:
                left-=int(position[code-b-1]>=j)
            column.append(left)
        result.append(tuple(column))
    return tuple(result)


def gap_vector(h, sig, m):
    a, order, lows, _ = sig
    boundaries = [2*a,*(h[v] for v in order[len(lows):]),m+1]
    return tuple(y-x-1 for x,y in zip(boundaries,boundaries[1:]))


def min_width(row, root, leaf, values, charge):
    n=len(values)
    m=n-1
    need(root in row["hosts"] and leaf in row["hosts"][root]["leaves"], "actual selected pendant")
    names,r,edges,h=retained_inputs(row,root,leaf,values)
    charge(50*n*n)
    sig=signature(h,m,r,edges)
    need(sig is not None,"graceful original gives its structurally admissible retained signature")
    a=sig[0]
    p=a-sum(1<=code<=len(edges) for code in sig[3])
    old=gap_vector(h,sig,m)
    matrix=columns(h,sig,edges)
    zeros=[j for j,col in enumerate(matrix) if not any(col)]
    need(p in (0,1) and sum(old)==1-p and all(g>=0 for g in old),
         "exact q1 gap occupancy")
    first={}
    if p==1:
        if zeros:
            first = dict.fromkeys(("I","Z","S"),(zeros[0],))
    else:
        i=old.index(1)
        if zeros:
            first["I"]=tuple(sorted((i,zeros[0])))
        for j,col_j in enumerate(matrix):
            for l in range(j,len(matrix)):
                charge(5+3*len(edges))
                if tuple(x+y for x,y in zip(col_j,matrix[l],strict=True))!=matrix[i]:
                    continue
                first.setdefault("S",(j,l))
                if j<=i<=l:
                    first.setdefault("Z",(j,l))
    need(("I" not in first or "Z" in first) and ("Z" not in first or "S" in first),
         "exact I Z S hierarchy")
    return {"a":a,"p":p,"signature":sig,"gaps":old,"columns":matrix,"pairs":first,
            "names":names,"retained":h,"root_index":r,"edges":edges}


def augment(row, root, leaf, values, entry, move, charge):
    a,order,lows,_=entry["signature"]
    charge(30*(len(values)+1)**2)
    h=list(entry["retained"])
    n=len(values)
    for i,v in enumerate(order[len(lows):]):
        h[v]=2*a+i+1+sum(j<=i for j in move)
    need(signature(h,n,entry["root_index"],entry["edges"])==entry["signature"],
         "exact augmented placement retains its actual signature")
    result=dict(zip(entry["names"],h,strict=True))
    new=row["hosts"][root]["fresh"]
    unused=[x for x in range(n+1) if x not in h]
    need(len(unused)==2,"exact named two-leaf complement")
    result.update({leaf:unused[0],new:unused[1]})
    return result

