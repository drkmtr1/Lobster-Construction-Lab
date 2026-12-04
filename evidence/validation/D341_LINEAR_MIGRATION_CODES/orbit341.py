"""D340 option and physical cut-space consumer for the D341 exact comparisons."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/"D337_CORE_FIBER_REPAIR"))
from fiber import require


def options(edges,f,c,mt):
    m=len(edges)
    mt.add("options",21*m+8)
    return [(abs(f[u]-f[v]),abs(c-f[u]-f[v]),not 1<=abs(c-f[u]-f[v])<=m) for u,v in edges]


def endpoints(opt):
    a,b,forced=opt
    return a,a if forced else b


def components(opts,mt,omit=-1):
    m=len(opts)
    adj=[[] for _ in range(m+1)]
    for i,opt in enumerate(opts):
        mt.add("graph",11)
        if i!=omit:
            a,b=endpoints(opt)
            adj[a].append(i)
            if a!=b:
                adj[b].append(i)
    seen=set()
    out=[]
    for k in range(1,m+1):
        mt.add("graph",4)
        if k in seen:
            continue
        seen.add(k)
        todo=[k]
        weights=[]
        es=set()
        while todo:
            v=todo.pop()
            weights.append(v)
            mt.add("graph",5)
            for i in adj[v]:
                mt.add("graph",13)
                es.add(i)
                a,b=endpoints(opts[i])
                w=b if a==v else a
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        mt.add("graph",3*(len(weights)+len(es))**2+8)
        require(len(es)>=len(weights)-1,"DISCONNECTED_COMPONENT")
        kind="tree" if len(es)<len(weights) else ("unicyclic" if len(es)==len(weights) else "surplus")
        out.append({"weights":sorted(weights),"edges":sorted(es),"kind":kind})
    return out


def orientation(opts,cs,mt):
    m=len(opts)
    t0=0
    basis=[]
    for component in cs:
        require(component["kind"]=="unicyclic","NOT_UNICYCLIC")
        vs=component["weights"]
        remaining=set(component["edges"])
        inc={v:set() for v in vs}
        mt.add("orientation",12*len(remaining)+8*len(vs))
        for i in remaining:
            for v in endpoints(opts[i]):
                inc[v].add(i)
        heads=[]
        while True:
            leaf=None
            for v in vs:
                mt.add("orientation",7)
                if len(inc[v])==1:
                    edge=next(iter(inc[v]))
                    a,b=endpoints(opts[edge])
                    if a!=b:
                        leaf=(v,edge,a,b)
                        break
            if leaf is None:
                break
            v,i,a,b=leaf
            mt.add("orientation",m+13)
            if v!=a:
                t0|=1<<i
            remaining.remove(i)
            inc[a].remove(i)
            inc[b].remove(i)
            heads.append((i,v))
        require(remaining,"MISSING_CYCLE")
        mt.add("orientation",5*len(remaining)+5)
        i=min(remaining)
        a,b=endpoints(opts[i])
        cycle=[]
        vector=0
        if a==b:
            require(len(remaining)==1,"INVALID_LOOP_CYCLE")
            cycle=[i]
            if not opts[i][2]:
                vector=1<<i
        else:
            start=v=a
            while remaining:
                a,b=endpoints(opts[i])
                require(v in (a,b),"DISCONNECTED_CYCLE")
                v=b if v==a else a
                mt.add("orientation",2*m+len(inc[v])+16)
                if v!=a:
                    t0|=1<<i
                cycle.append(i)
                vector|=1<<i
                remaining.remove(i)
                if remaining:
                    other=inc[v]&remaining
                    require(len(other)==1,"BRANCHED_CYCLE")
                    i=next(iter(other))
            require(v==start,"OPEN_CYCLE")
        if vector:
            basis.append(vector)
        component.update(cycle=cycle,heads_off_cycle=heads)
    return t0,basis


def physical(edges,f,c,mt):
    m=len(edges)
    mt.add("paths",29*(m+1)+9*m)
    by_label={x:i for i,x in enumerate(f)}
    pairs=[(by_label[x],by_label[c-x]) for x in range(m+1) if x<c-x<=m]
    fixed=[by_label[x] for x in range(m+1) if c-x==x or not 0<=c-x<=m]
    graph=[[] for _ in f]
    for i,(u,v) in enumerate(edges):
        graph[u].append((v,i))
        graph[v].append((u,i))
    pref=[None]*(m+1)
    pref[0]=0
    todo=[0]
    while todo:
        u=todo.pop()
        for v,i in graph[u]:
            mt.add("paths",7)
            if pref[v] is None:
                mt.add("paths",m+4)
                pref[v]=pref[u]^(1<<i)
                todo.append(v)
    require(all(x is not None for x in pref),"DISCONNECTED_TREE")
    ports=[("pair",u,v) for u,v in pairs]+[("fixed",fixed[0],v) for v in fixed[1:]]
    mt.add("paths",(m+7)*len(ports))
    return {"H":[pref[u]^pref[v] for _,u,v in ports],"ports":ports,
            "fixed":fixed,"pairs":pairs,"prefix":pref}


def apply(rows,vector,width,mt):
    mt.add("matrix",(2*width+6)*len(rows)+2)
    return sum(((r&vector).bit_count()%2)<<i for i,r in enumerate(rows))


def reduce(H,C,m,mt):
    k,n=len(C),len(H)
    mt.add("matrix",(2*m+6)*(k+1)*(n+1))
    M=[sum(((h&c).bit_count()%2)<<j for j,c in enumerate(C)) for h in H]
    R=M.copy()
    U=[1<<i for i in range(n)]
    pivots=[]
    r=0
    for col in range(k):
        pivot=None
        for i in range(r,n):
            mt.add("matrix",4)
            if (R[i]>>col)&1:
                pivot=i
                break
        if pivot is None:
            continue
        mt.add("matrix",9)
        R[r],R[pivot]=R[pivot],R[r]
        U[r],U[pivot]=U[pivot],U[r]
        for i in range(n):
            mt.add("matrix",4)
            if i!=r and (R[i]>>col)&1:
                mt.add("matrix",k+n+4)
                R[i]^=R[r]
                U[i]^=U[r]
        pivots.append(col)
        r+=1
    return {"M":M,"R":R,"U":U,"pivots":pivots,"L":U[r:]}


def solve(s,rhs,mt):
    rank=len(s["pivots"])
    n=len(s["U"])
    z=apply(s["U"],rhs,n,mt)
    mt.add("matrix",8*n+6)
    if z>>rank:
        low=((z>>rank)&-(z>>rank)).bit_length()-1
        return None,s["L"][low]
    return sum(((z>>i)&1)<<p for i,p in enumerate(s["pivots"])),None


def recover(o,t,f,c,mt):
    m=len(f)-1
    mt.add("reconstruction",(2*m+16)*(m+1))
    fixed=o["fixed"]
    base=(o["prefix"][fixed[0]]&t).bit_count()%2 if fixed else 0
    bits=tuple(base^((p&t).bit_count()%2) for p in o["prefix"])
    require(all(bits[u]==bits[v] for u,v in o["pairs"]) and all(bits[i]==0 for i in fixed),
            "INCOMPATIBLE_PHYSICAL_SWITCH")
    return tuple(c-x if z else x for x,z in zip(f,bits,strict=True))


def assemble(C,y,t,m,mt):
    for i,col in enumerate(C):
        mt.add("matrix",m+5)
        if (y>>i)&1:
            t^=col
    return t


def direct(edges,f,c,mt):
    opts=options(edges,f,c,mt)
    cs=components(opts,mt)
    p=physical(edges,f,c,mt)
    deficit=sum(x["kind"]=="tree" for x in cs)
    rec={"options":opts,"components":cs,"deficit":deficit,"H":p["H"],"ports":p["ports"]}
    if deficit:
        return rec|{"state":"RELAXED_TREE_DEFICIT","tuple":None}
    t0,C=orientation(opts,cs,mt)
    S=reduce(p["H"],C,len(edges),mt)
    rhs=apply(p["H"],t0,len(edges),mt)
    y,against=solve(S,rhs,mt)
    rec.update(t0=t0,C=C,system=S,rhs=rhs,y=y,contradiction=against)
    if y is None:
        return rec|{"state":"PARITY_INCONSISTENT","tuple":None}
    t=assemble(C,y,t0,len(edges),mt)
    return rec|{"state":"ZERO","t":t,"tuple":recover(p,t,f,c,mt)}
