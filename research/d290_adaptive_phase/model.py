"""Named tree generation, recursive phases and independent suppliers."""
from hashlib import sha256
from itertools import combinations
import json
from math import comb


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def adjacency(edges, n):
    out = [[] for _ in range(n)]
    for a,b in edges:
        out[a].append(b)
        out[b].append(a)
    return out


def rooted(adj, root, tick):
    parents, depths, order = {root:-1},{root:0},[root]
    for u in order:
        tick(1+len(adj[u]))
        for v in adj[u]:
            if v not in parents:
                parents[v]=u
                depths[v]=depths[u]+1
                order.append(v)
    return order,parents,depths


def rooted_code(adj, root, tick):
    def encode(u, parent):
        tick(1+len(adj[u]))
        branch = sorted(encode(v,u) for v in adj[u] if v!=parent)
        return "("+"".join(branch)+")"
    return encode(root,-1)


def canonical(adj, tick):
    return min(rooted_code(adj,i,tick) for i in range(len(adj)))


def decode(code, tick):
    edges, stack = [], []
    i = 0
    for c in code:
        tick(1)
        if c=="(":
            if stack:
                edges.append((stack[-1],i))
            stack.append(i)
            i+=1
        else:
            stack.pop()
    return edges,i


def leaf_codes(tick):
    levels = {1:{"()"}}
    for n in range(2,11):
        result = set()
        for c in sorted(levels[n-1]):
            edges,k=decode(c,tick)
            for u in range(k):
                tick(1)
                result.add(canonical(adjacency([*edges,(u,k)],n),tick))
        levels[n]=result
    return levels


def multiset_codes(tick):
    rooted_levels={1:{"()"}}
    for n in range(2,11):
        pool=sorted((code,k) for k,level in rooted_levels.items() for code in level)
        result=set()

        def grow(first, remaining, word):
            tick(1)
            if not remaining:
                result.add("("+word+")")
                return
            for j in range(first,len(pool)):
                tick(1)
                code,size=pool[j]
                if size<=remaining:
                    grow(j,remaining-size,word+code)

        grow(0,n-1,"")
        rooted_levels[n]=result
    result={}
    for n,level in rooted_levels.items():
        result[n]=set()
        for code in level:
            edges,k=decode(code,tick)
            result[n].add(canonical(adjacency(edges,k),tick))
    return result, [len(rooted_levels[i]) for i in range(1,11)]


def root_paths(adj, maximum, tick):
    distances = [rooted(adj,v,tick) for v in range(len(adj))]
    paths = []
    for r,(_,parents,dr) in enumerate(distances):
        for t,(_,_,dt) in enumerate(distances):
            tick(1+len(adj))
            if all(dr[v]+dt[v]-dr[t]<=2*maximum for v in range(len(adj))):
                path=[t]
                while path[-1]!=r:
                    tick(1)
                    path.append(parents[path[-1]])
                paths.append(path[::-1])
                break
    return paths


def sealed(edges,n):
    graph={"vertices":[f"v:{i}" for i in range(n)],
           "edges":[[f"v:{a}",f"v:{b}"] for a,b in edges]}
    body={"vertices":sorted(graph["vertices"]),"edges":sorted(sorted(e) for e in graph["edges"])}
    return graph,sha256(json.dumps(body,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def registry(tick):
    a=leaf_codes(tick)
    b,rooted_counts=multiset_codes(tick)
    require(a==b,"independent exact unrooted registries")
    rows=[]
    for n in range(7,11):
        for code in sorted(a[n]):
            pairs,k=decode(code,tick)
            paths=root_paths(adjacency(pairs,k),2,tick)
            graph,digest=sealed(pairs,k)
            rows.append(dict(code=code,n=n,edges=[list(e) for e in pairs],paths=paths,graph=graph,digest=digest))
    return dict(rows=rows,unrestricted=[len(a[n]) for n in range(7,11)],
                lobster=[sum(r["n"]==n and bool(r["paths"]) for r in rows) for n in range(7,11)],
                rooted=rooted_counts)


def specifications(adj, root, tick):
    order,parent,_=rooted(adj,root,tick)
    sizes={}
    children={}
    for u in reversed(order):
        tick(1+len(adj[u]))
        kids=[v for v in adj[u] if v!=parent[u]]
        sizes[u]=1+sum(sizes[v] for v in kids)
        children[u]=([v for v in kids if not sizes[v]%2],[v for v in kids if sizes[v]%2])
    return order,children


def phase_test(adj, root, values, tick):
    order,children=specifications(adj,root,tick)
    if values[root]%2:
        return False
    for u in order:
        even,odd=children[u]
        tick(1+len(even)+len(odd))
        if any((values[u]^values[v])%2 for v in even):
            return False
        if sum((values[u]^values[v])%2 for v in odd)!=(len(odd)+1)//2:
            return False
    return True


def phase_masks(adj, root, tick):
    order,children=specifications(adj,root,tick)
    offset=[0]*len(adj)

    def descend(i):
        tick(1)
        if i==len(order):
            yield tuple(offset)
            return
        u=order[i]
        even,odd=children[u]
        for flips in combinations(odd,(len(odd)+1)//2):
            tick(1+len(even)+len(odd))
            for v in even+odd:
                offset[v]=offset[u]^int(v in flips)
            yield from descend(i+1)

    yield from descend(0)


def literal_peel(adj, root, labels, tick):
    """Independent recognition from live rooted leaves, searching actual operations."""
    if labels[root]%2:
        return None
    order,parents,depth=rooted(adj,root,tick)

    def visit(alive):
        tick(1+len(alive))
        if len(alive)==1:
            return [] if alive=={root} else None
        if len(alive)==2:
            u=next(iter(alive-{root}))
            return [["base",root,u]] if parents[u]==root and labels[u]%2 else None
        deepest=max(depth[x] for x in alive)
        parents_seen=set()
        for v in order:
            tick(1)
            if v not in alive or depth[v]!=deepest:
                continue
            u=parents[v]
            if u in parents_seen:
                continue
            parents_seen.add(u)
            tick(1+len(adj[u]))
            leaves=[x for x in adj[u] if x in alive and parents[x]==u]
            if len(leaves)==1:
                h=parents[u]
                if h>=0 and (labels[h]^labels[u])%2==0 and (labels[u]^labels[v])%2:
                    tail=visit(alive-{u,v})
                    if tail is not None:
                        return [["path",h,u,v],*tail]
            else:
                for a,b in combinations(leaves,2):
                    tick(1)
                    if (labels[a]^labels[b])%2:
                        tail=visit(alive-{a,b})
                        if tail is not None:
                            return [["siblings",u,a,b],*tail]
        return None

    return visit(set(order))


def sweep(adj, path, tick):
    labels=[-1]*len(adj)
    labels[path[0]]=0
    low,high=1,len(adj)-1
    for i,u in enumerate(path):
        tick(1+len(adj[u]))
        targets=[v for v in adj[u] if v not in path]+path[i+1:i+2]
        for v in targets:
            tick(1)
            if i%2:
                labels[v]=low
                low+=1
            else:
                labels[v]=high
                high-=1
    return labels


def named_order(adj, root, tick):
    order=[]
    def visit(u, parent):
        order.append(u)
        tick(1+len(adj[u]))
        for v in sorted((v for v in adj[u] if v!=parent),key=lambda v:(rooted_code_branch(adj,v,u,tick),v)):
            visit(v,u)
    visit(root,-1)
    return order


def rooted_code_branch(adj,u,parent,tick):
    tick(1+len(adj[u]))
    return "("+"".join(sorted(rooted_code_branch(adj,v,u,tick) for v in adj[u] if v!=parent))+")"


def previous(originals, certificates, tick):
    out={}
    for row in originals["cases"]:
        profile=row["profile"]
        names=[f"s:{i}" for i in range(len(profile))]
        pairs=list(zip(names,names[1:]))
        for i,section in enumerate(profile):
            for j,q in enumerate(section):
                host=f"b:{i}:{j}"
                names.append(host)
                pairs.append((f"s:{i}",host))
                for k in range(q):
                    v=f"l:{i}:{j}:{k}"
                    names.append(v)
                    pairs.append((host,v))
        n=len(names)
        if 7<=n<=10:
            adj=adjacency([(names.index(a),names.index(b)) for a,b in pairs],n)
            code=canonical(adj,tick)
            base=next(u for u in range(n) if rooted_code(adj,u,tick)==code)
            placement=named_order(adj,base,tick)
            cert=certificates[row["id"]]["labels"]
            root=placement.index(names.index(row["root"]))
            out.setdefault(code,(root,[cert[names[u]] for u in placement],"D289:"+row["id"]))
    return out


def supply(row, prior, tick):
    n,edges = row["n"],row["edges"]
    adj=adjacency(edges,n)
    if row["code"] in prior:
        return prior[row["code"]]
    path=next(iter(root_paths(adj,1,tick)),None)
    if path:
        return path[0],sweep(adj,path,tick),"CATERPILLAR_SWEEP"
    for p in row["paths"]:
        r=p[0]
        order,parent,depth=rooted(adj,r,tick)
        if max(depth.values())<=2 and all(len(adj[v])<=2 for v in adj[r]):
            arms=[(v,next(x for x in adj[v] if x!=r)) for v in adj[r] if len(adj[v])==2]
            directs=[v for v in adj[r] if len(adj[v])==1]
            values=[-1]*n
            values[r]=0
            m=len(arms)*2
            for i in range(1,len(arms)//2+1):
                low,leaf1=arms[2*i-2]
                high,leaf2=arms[2*i-1]
                values[low],values[leaf1],values[high],values[leaf2]=2*i,m-2*i+1,m-2*i+2,2*i-1
            if len(arms)%2:
                u,v=arms[-1]
                values[u],values[v]=len(arms)+1,len(arms)
            for i,v in enumerate(directs,m+1):
                values[v]=i
            return r,values,"UNIT_ARM_HUB"
        _,kids=specifications(adj,r,tick)
        if any(len(odd)>1 for _,odd in kids.values()):
            continue
        phase=next(phase_masks(adj,r,tick))
        log=literal_peel(adj,r,phase,tick)
        require(log is not None and all(row[0]!="siblings" for row in log),"genuine-only log")
        base=log[-1] if n%2==0 else ["singleton",r]
        group={v:0 for v in base[1:]}
        qedges=[]
        for kind,h,u,v in reversed(log[:-1] if n%2==0 else log):
            tick(1)
            j=len(qedges)+1
            group[u]=group[v]=j
            qedges.append((group[h],j))
        spine=list(dict.fromkeys(group[v] for v in p))
        qadj=adjacency(qedges,len(qedges)+1)
        g=sweep(qadj,spine,tick)
        if n%2:
            g=[len(g)-1-x for x in g]
        c=2*(n//2)-1
        return r,[c-2*g[group[u]] if phase[u] else 2*g[group[u]] for u in range(n)],"GENUINE_ONLY_SWEEP"
    return None
