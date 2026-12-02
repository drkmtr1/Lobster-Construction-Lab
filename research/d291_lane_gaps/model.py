"""Actual terminal operations, exact geometry and quantified supply recognition."""
from itertools import combinations

from research.d290_adaptive_phase import model as prior


require=prior.require


def lanes(n):
    return ((n+1)//2,n//2)


def index(label,c):
    return (c-label)//2 if label%2 else label//2


def live_size(mask):
    return mask.bit_count()


def actual_vertices(mask,n):
    return [v for v in range(n) if (mask>>v)&1]


def deletions(adj, parent, root, mask, tick):
    """Full terminal deletion menu using original parents on the live tree."""
    alive=actual_vertices(mask,len(adj))
    children={u:[] for u in alive}
    for v in alive:
        tick(1)
        if v!=root:
            children[parent[v]].append(v)
    for u,vs in children.items():
        tick(1+len(vs))
        leaves=[v for v in vs if not children[v]]
        for a,b in combinations(leaves,2):
            tick(1)
            yield ("siblings",u,a,b)
        if u!=root and len(vs)==len(leaves)==1:
            tick(1)
            yield ("path",parent[u],u,leaves[0])


def current_edges(edges,mask,tick):
    result=[]
    for a,b in edges:
        tick(1)
        if (mask>>a)&(mask>>b)&1:
            result.append((a,b))
    return result


def shifted(labels,menu,n,tick):
    g0,g1,f0,f1=menu
    lengths=lanes(n)
    c=2*lengths[1]-1
    mapped=[-1]*len(labels)
    for v,f in enumerate(labels):
        tick(1)
        if f<0:
            continue
        p=f%2
        z=index(f,c)
        a=lengths[p]-1-z if (f1 if p else f0) else z
        a+=a>=(g1 if p else g0)
        mapped[v]=c+2-2*a if p else 2*a
    return mapped


def vacant(mapped,edges,n,tick):
    """Check disjoint transported even-half and odd-rank inventories."""
    old=0
    for u,v in edges:
        tick(1)
        b=1<<abs(mapped[u]-mapped[v])
        if old&b:
            return None
        old|=b
    missing=((1<<(n+2))-2)^old
    # Each literal old edge keeps its physical difference parity. For a
    # graceful predecessor there is exactly one missing even and one odd.
    return missing


def restorations(labels,operation,edges,n,menu,tick):
    kind,host,a,b=operation
    mapped=shifted(labels,menu,n,tick)
    missing=vacant(mapped,edges,n,tick)
    if missing is None:
        return
    g0,g1,_,_=menu
    lo,hi=2*g0,2*lanes(n)[1]+1-2*g1
    phase=mapped[host]%2
    assignments=((hi,lo),(lo,hi)) if kind=="siblings" else (((hi,lo) if phase else (lo,hi)),)
    for x,y in assignments:
        tick(3)
        w1=abs(mapped[host]-x)
        w2=abs((mapped[host] if kind=="siblings" else x)-y)
        if w1!=w2 and ((1<<w1)|(1<<w2))==missing:
            mapped[a],mapped[b]=x,y
            yield tuple(mapped)


def matching(adj, alive, tick):
    live=set(alive)
    while live:
        tick(1+len(live)+sum(len(adj[v]) for v in live))
        u=min(live,key=lambda x:(sum(v in live for v in adj[x]),x))
        partners=[v for v in adj[u] if v in live]
        if len(partners)!=1:
            return False
        live.remove(u)
        live.remove(partners[0])
    return True


def crosswalk(registry,tick):
    result=[]
    scores={}
    for row in registry["rows"]:
        if not row["paths"]:
            continue
        n=row["n"]
        adj=prior.adjacency(row["edges"],n)
        tick(n+2*len(row["edges"]))
        core={v for v in range(n) if len(adj[v])>1}
        cat=all(sum(u in core for u in adj[v])<=2 for v in core)
        if cat:
            status="CATERPILLAR"
        elif any(matching(adj,set(range(n))-({p[0]} if n%2 else set()),tick) for p in row["paths"]):
            status="GENUINE_ONLY"
        else:
            status="RESIDUAL"
        scores.setdefault(status,{}).setdefault(str(n),0)
        scores[status][str(n)]+=1
        result.append(dict(digest=row["digest"],status=status,n=n))
    return dict(counts=scores,rows=result)


def hub(row,tick):
    """Fixed-zero unit arms first, followed by literal direct sibling pairs."""
    n=row["n"]
    adj=prior.adjacency(row["edges"],n)
    for path in row["paths"]:
        root=path[0]
        order,parent,depth=prior.rooted(adj,root,tick)
        if max(depth.values())>2 or any(len(adj[v])>2 for v in adj[root]):
            continue
        directs=sorted(v for v in adj[root] if len(adj[v])==1)
        arms=sorted((v,next(u for u in adj[v] if u!=root)) for v in adj[root] if len(adj[v])==2)
        values=[-1]*n
        values[root]=0
        extra=n%2==0
        if extra:
            values[directs.pop(0)]=1
        history=[dict(labels=values)]
        size=1+extra
        for u,v in arms:
            menu=(*lanes(size),False,False)
            op=("path",root,u,v)
            values=shifted(values,menu,size,tick)
            values[u]=2*menu[0]
            values[v]=2*lanes(size)[1]+1-2*menu[1]
            history.append(dict(labels=values,operation=op,menu=menu))
            size+=2
        for u,v in zip(directs[::2],directs[1::2],strict=True):
            menu=(lanes(size)[0],0,False,False)
            op=("siblings",root,u,v)
            values=shifted(values,menu,size,tick)
            values[u]=2*menu[0]
            values[v]=2*lanes(size)[1]+1
            history.append(dict(labels=values,operation=op,menu=menu))
            size+=2
        require(size==n,"actual hub order")
        return dict(root=root,history=history,method="UNIT_ARM_HUB")
    return None
