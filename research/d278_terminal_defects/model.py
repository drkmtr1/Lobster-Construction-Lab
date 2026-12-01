"""The exact D278 canonical tagged cap; no outgoing S2 pins."""

from collections import Counter
from itertools import product

H = tuple(f"{t}{k}" for k in range(1,5) for t in "LH")
ROLES = H + ("L7","L8")
# Zero-based positions of the two even entries in each recorded parity word.
ARMS = {"standard": (3, ((2,6),(3,7),(1,5),(0,4))),
        "alternate": (2, ((2,6),))}


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def palettes(n):
    return (tuple((0,x) for x in (*range(n),n+2))+tuple((1,x) for x in range(-3,n-2)),
            tuple((0,y) for y in (*range(n-4),n-3))+tuple((1,y) for y in range(-3,n+2)))


def vector(even, mask, flop=None):
    bits=[j for j in range(8) if j!=flop]
    high={j for i,j in enumerate(bits) if mask>>i&1}
    return tuple(1+(i in even)+2*(i in high) for i in range(8))


def physical(q,x):
    pair=tuple(q[2*x-2:2*x])
    return pair+tuple(v for p in sorted(tuple(sorted(q[i:i+2]))
                                     for i in range(0,8,2) if i!=2*x-2) for v in p)


def registry():
    out={}
    for arm,(x,evens) in ARMS.items():
        by={}
        for even in evens:
            for mask in range(127 if x==3 else 255):
                q=vector(even,mask,4 if x==3 else None)
                by.setdefault(physical(q,x),[]).append(q)
        out[arm]=dict(sorted(by.items()))
    require(tuple(sum(map(len,g.values())) for g in out.values())==(508,255) and
            tuple(map(len,out.values()))==(153,95),"exact two-arm registry")
    return out


def demand(q):
    return dict(zip(ROLES,(*q,1,1),strict=True))


def required(q,x):
    return tuple(sorted({2-j//2 for j,v in enumerate(q) if v>=3 and j!=4}))


def masks(n):
    ins,outs=map(set,palettes(n))
    out={}
    for s in (-1,0,1,2):
        a=0 if s>=0 else 1
        result={}
        for c in range(n-3):
            before={(b,y) for b,y in outs if y<c}
            free={(1-a,k) for k in range(c-abs(s),c)}
            used={(a,k) for k in range(c,c+abs(s))}
            if free<=before and used<=outs:
                prefix=frozenset((before-free)|used)
                require(len(prefix)==sum(x<c for _,x in ins),"same cardinality at a legal cut")
                result[c]=prefix
        out[s]=result
    return out


def nested(n,states):
    for t in product(*(tuple(masks(n)[s].items()) for s in states)):
        ordered=sorted(t)
        if all(c<d and left<=right for (c,left),(d,right) in zip(ordered,ordered[1:])):
            yield t


def marks(rows, charge):
    result={}
    for s, by in masks((len(rows)-2)//2).items():
        for c,p in by.items():
            charge(len(rows))
            if frozenset((b,y) for _,a,x,b,y in rows if x<c)==p:
                result.setdefault(s,[]).append(c)
    return result


def validate(rows,q,charge):
    ds=demand(q)
    n=sum(q)//2
    a,b=palettes(n)
    require(all(type(v) is int and v>0 for v in q) and sum(q)==2*n and
            Counter(row[0] for row in rows)==Counter(ds), "exact cap demands")
    require(Counter((t,x) for _,t,x,_,_ in rows)==Counter(a) and
            Counter((u,y) for _,_,_,u,y in rows)==Counter(b), "exact cap resource bijections")
    for h,t,x,u,y in rows:
        require(type(t) is type(u) is type(x) is type(y) is int and t in (0,1) and u in (0,1),
                "exact tag and coordinate integers")
        s=3-int(h[1:])
        require((t^u)==h.startswith("H") and y-x==(s if not u else -s),"exact tagged cap row")
    charge(8*len(rows))
    return marks(rows,charge)


def loop(rows,h,c):
    s=3-int(h[1:])
    high=int(h[0]=="H")
    return [(r,a,x+(x>=c),b,y+(x>=c)) for r,a,x,b,y in rows]+[
        (h,a,c,a^high,c+(-s if a^high else s)) for a in (0,1)]


def shell(rows,projected):
    g=len(projected)
    require(sorted(x for _,x,_ in projected)==sorted(y for _,_,y in projected)==list(range(g)),
            "exact projected permutations")
    out=[(h,a,x+g,b,y+g) for h,a,x,b,y in rows]
    for h,x,y in projected:
        hi=int(h[0]=="H")
        for a in (0,1):
            b=a^hi
            out.append((h,a,x if a==0 else g-4-x,b,y if b==0 else g-4-y))
    return out
