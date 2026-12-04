"""Independent rational and geometry validation of a retained D348 branch."""
from fractions import Fraction as F
from collections import Counter
from math import lcm
from regions350 import PORTFOLIO,QUOTAS,SECTORS

def need(test):
    if not test: raise ValueError("BRANCH_RATIONAL_OR_GEOMETRY_AUDIT")

def plus(a,b): return tuple(x+y for x,y in zip(a,b,strict=True))
def times(k,a): return tuple(k*x for x in a)
def sub(a,b): return plus(a,times(-1,b))

def unpack(row):
    d,a,b=row
    need(type(d) is int and d>0)
    return (F(b,d),*(F(x,d) for x in a))

def evaluate(a,z):
    return a[0]+sum(x*y for x,y in zip(a[1:],z,strict=True))

def pack(a):
    d=lcm(*(x.denominator for x in a))
    return d,tuple(int(x*d) for x in a[1:]),int(a[0]*d)

def gauss(rows,n,dim):
    chosen={}
    for u,v,k,c in rows:
        if u not in chosen:
            chosen[u]=[F(int(i==u)-k*int(i==v)) for i in range(n)]+list(c)
    a=[chosen[i] for i in reversed(range(n))]
    for x in range(n):
        pick=next((j for j in range(x,n) if a[j][x]),None)
        need(pick is not None)
        a[x],a[pick]=a[pick],a[x]
        bottom=a[x][x]
        for j in range(x+1,n):
            ratio=a[j][x]/bottom
            a[j]=[u-ratio*v for u,v in zip(a[j],a[x],strict=True)]
    out=[None]*n
    for j in reversed(range(n)):
        rhs=tuple(a[j][n:])
        need(len(rhs)==dim+1)
        for k in range(j+1,n):
            rhs=sub(rhs,times(a[j][k],out[k]))
        out[j]=times(1/a[j][j],rhs)
    return tuple(out)

def audit_region(skeleton,lengths,w,meter):
    meter("events",220_000)
    edges,quota=PORTFOLIO[skeleton],QUOTAS[skeleton]
    z=tuple(x-1 for x in lengths)
    dim=len(z)
    const=lambda k:(F(k),)+(F(0),)*dim
    ell=[(F(1),*(F(i==j) for j in range(dim))) for i in range(dim)]
    total=(F(dim),)+(F(1),)*dim
    zero,one=const(0),const(1)
    need(w["skeleton"]==skeleton and tuple(w["lengths"])==tuple(lengths))
    sector=tuple(w["sector"])
    need((not sector or sector in SECTORS[skeleton]) and
         all(lengths[i]==1 for i in sector))
    pinned={i for i,x in enumerate(lengths) if x<=2}|set(sector)
    def specialize(form):
        return (form[0]+sum(form[i+1]*z[i] for i in pinned),
                *(F(0) if i in pinned else x for i,x in enumerate(form[1:])))
    degrees=Counter(v for edge in edges for v in edge)
    link={}
    for i,(u,v) in enumerate(edges):
        if lengths[i]>1 and min(degrees[u],degrees[v])==1:
            leaf=u if degrees[u]==1 else v
            neighbor=v if leaf==u else u
            inside=f"@{i}:{'L' if leaf==u else 'R'}"
            link[frozenset((leaf,inside))]=one
            link[frozenset((inside,neighbor))]=sub(ell[i],one)
        else:
            link[frozenset((u,v))]=ell[i]
    path=tuple(w["spine"])
    leaf_rows=tuple(map(tuple,w["leaves"]))
    need(len(path)==len(set(path))==len(leaf_rows))
    supplied={}
    for v,ls in zip(path,leaf_rows,strict=True):
        for leaf in ls:
            need(leaf not in supplied and leaf not in path and degrees[leaf]==1)
            supplied[leaf]=v
    expected={frozenset(e) for e in zip(path,path[1:])}|{
        frozenset((v,owner)) for v,owner in supplied.items()}
    # A unit-edge form is constant one on its mandatory literal-length guard.
    need(expected==set(link) and all(specialize(link[frozenset((x,y))])==one
                                    for x,y in supplied.items()))
    lo,hi,before,low=zero,total,zero,True
    pieces=[]
    rank={}
    removal={}
    def consume(k,side,owner=None):
        nonlocal lo,hi,before
        value=evaluate(k,z)
        need(value.denominator==1 and value>=1)
        if owner is not None:
            need(k==one)
            removal[owner]=(len(pieces),side)
        pieces.append((before,k,lo,hi,side,owner))
        r=int(value)%2
        half=times(F(1,2),sub(k,const(r)))
        lo=plus(lo,plus(half,const(r if side else 0)))
        hi=sub(hi,plus(half,const(0 if side else r)))
        before=plus(before,k)
    for i,(v,local) in enumerate(zip(path,leaf_rows)):
        if v in quota: rank[v]=lo if low else hi
        for x in local:
            rank[x]=hi if low else lo
            consume(one,not low,x)
        if i+1==len(path): continue
        k=link[frozenset((v,path[i+1]))]
        if v in quota:
            consume(one,low,v)
            k=sub(k,one)
            low=not low
        if evaluate(k,z):
            consume(k,low)
            low^=bool(int(evaluate(k,z))%2)
        else:
            need(k==zero or any(lengths[t]<=2 for t,x in enumerate(k[1:]) if x))
    need(specialize(lo)==specialize(hi) and specialize(before)==specialize(total)
         and set(rank)==set(quota))
    need(tuple((unpack(x["before"]),unpack(x["count"]),unpack(x["lower"]),
                unpack(x["upper"]),x["low"],x["removed_host"]) for x in w["pieces"])==tuple(pieces))
    need({host:unpack(x) for host,x in w["host_ranks"].items()}==rank)
    need({host:tuple(x) for host,x in w["removed_events"].items()}==removal)
    blocks=tuple(map(tuple,w["blocks"]))
    widths=tuple(w["widths"])
    n=len(widths)
    need(n==len(blocks)>0 and all(type(i) is int and i>0 for i in widths))
    counts=Counter(w["colors"])
    need(type(w["exterior"]) is int and 0<=w["exterior"]<=quota.get(path[0],0)
         and sum(widths)==len(w["colors"])==len(w["assignment"])
         ==sum(quota.values())-w["exterior"])
    if w["exterior"]:
        counts[path[0]]+=w["exterior"]
    need(dict(counts)==quota)
    signs=[]; based=[]; beta=[]
    guards=[]
    def ge(a):
        _,coeff,b=pack(a);guards.append(("ge",coeff,b))
    def eq(a):
        ge(a);ge(times(-1,a))
    for i,(p,parity) in enumerate(blocks):
        need(type(p) is int and 0<=p<len(pieces) and type(parity) is int and parity in (0,1))
        t,k,l,u,side,_=pieces[p]
        if i: need(blocks[i-1][0]<=p)
        is_low=(side != bool(parity))
        sign=-1 if is_low else 1
        g0=plus(l,one) if is_low else u
        signs.append(sign);based.append(g0)
        beta.append(sub(sub(total,plus(t,const(parity))),times(2*sign,g0)))
    numeric=sorted(range(n), key=lambda i:(signs[i]>0, i if signs[i]<0 else -i))
    tokens=tuple((i, sum(widths[i+1:])+c) for i in numeric for c in range(1,widths[i]+1))
    ass=tuple(w["assignment"])
    need(tuple(map(tuple,w["tokens"]))==tokens and sorted(ass)==list(range(len(tokens))))
    for host in quota:
        need(host in rank)
    def on_left(host,g):
        if host not in removal: return signs[g]<0
        p,is_low=removal[host]
        return signs[g]<0 and blocks[g][0]<p if is_low else signs[g]<0 or blocks[g][0]>=p
    shift={v:sum(widths[i] for i in range(n) if on_left(v,i)) for v in rank}
    need(w["host_shifts"]==shift)
    rows=[]
    for i,(host,target) in enumerate(zip(w["colors"],ass,strict=True),1):
        j=tokens[i-1][0]
        k,rho=tokens[target]
        sgn=-1 if on_left(host,j) else 1
        c=plus(plus(rank[host],const(shift[host]+1-i)),
               times(sgn,plus(beta[k],const(rho-1))))
        rows.append((j,k,sgn*2*signs[k],c))
    need(tuple(rows)==tuple((j,k,a,unpack(c)) for j,k,a,c in w["rows"]))
    need(tuple(w["retained_rows"])==tuple(next(k for k,row in enumerate(rows) if row[0]==i)
                                        for i in range(n)))
    sol=gauss(rows,n,dim)
    need(sol==tuple(unpack(g) for g in w["gap_forms"]))
    offsets=[]
    for i,(piece,parity) in enumerate(blocks):
        form=plus(times(2 if signs[i]<0 else -2,sub(sol[i],based[i])),const(parity))
        offsets.append(form)
        ge(form);ge(sub(sub(pieces[piece][1],one),form))
        den,coef,b=pack(sol[i])
        if den>1: guards.append(("div",den,coef,b))
        den,coef,b=pack(sub(form,const(parity)))
        guards.append(("div",2*den,coef,b))
        if i and blocks[i-1][0]==piece: ge(sub(sub(form,offsets[i-1]),one))
    for j,k,a,c in rows:
        eq(sub(sub(sol[j],times(a,sol[k])),c))
    for k,rho in tokens:
        ge(plus(plus(times(2*signs[k],sol[k]),beta[k]),const(rho-2)))
    for i,form in enumerate(ell):
        normalized=sub(form,one)
        ge(normalized)
        if lengths[i]<=2 or i in sector: eq(sub(normalized,const(z[i])))
        else: ge(sub(normalized,const(2)))
        _,a,b=pack(sub(normalized,const(z[i]%2)))
        guards.append(("div",2,a,b))
    need(tuple(offsets)==tuple(unpack(f) for f in w["offset_forms"]))
    need(tuple(evaluate(x,z) for x in offsets)==tuple(w["actual_offsets"]))
    need(all(evaluate(x,z)==y for x,y in zip(sol,w["gaps"],strict=True)))
    def key(atom): return (atom[0],*atom[1:-2],tuple(atom[-2]),atom[-1])
    need(w["region"][0]=="and")
    supplied={key(x) for x in w["region"][1]}
    need({key(g) for g in guards}<=supplied)
    return True
