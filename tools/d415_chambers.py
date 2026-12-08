"""Exact affine domains and integer quota-chamber tests for D415."""
from collections import defaultdict
from itertools import combinations

from d403_signed import require


def chambers(quotas):
    by_level = defaultdict(list)
    for i,r in enumerate(quotas):
        require(type(r) is int and r>=0, "Invalid physical quota")
        if r:
            by_level[r].append(i)
    blocks = tuple(tuple(by_level[r]) for r in sorted(by_level,reverse=True))
    yield blocks
    for j,b in enumerate(blocks):
        for n in range(1,len(b)):
            for high in combinations(b,n):
                yield blocks[:j]+(high,tuple(i for i in b if i not in high))+blocks[j+1:]


def projection(frame, active, pi):
    """Domain on active quotas. Row records preserve constant/pivot physical owners."""
    m=len(frame.order)
    require(all(type(i) is int and 0<=i<m for i in active)
            and len(set(active))==len(active),"Invalid active host projection")
    zero=(0,)*m
    base=frame.compile(zero)
    require(len(pi)==m-1 and all(type(p) is int for p in pi)
            and set(pi)==set(range(1,m)), "Invalid actual separator permutation")
    unit=[frame.compile(zero[:i]+(1,)+zero[i+1:]) for i in active]
    pos={i:k for k,i in enumerate(active)}
    rows=[]
    pins={}
    def add(a,b,kind,owners):
        rows.append([list(a),b,kind,list(owners)])
    def equal(a,b,kind,owners):
        a=tuple(a)
        add(a,b,kind,owners)
        add((-k for k in a),-b,kind,owners)
    for e,(term,t) in enumerate(zip(base.terms,pi,strict=True)):
        a,i,j,sg_i,sg_j=term
        old=base.separators[t-1]-a
        coeff=tuple(u.separators[t-1]-u.terms[e][0]-old for u in unit)
        terms=[(k,s) for k,s in ((i,sg_i),(j,sg_j)) if s and k in pos]
        require(len(terms)<=1, "An actual maximum-support row has two moving mates")
        if not terms:
            equal(coeff,-old,"constant",(e,))
            continue
        k,sign=terms[0]
        v=tuple(sign*c for c in coeff)
        c=sign*old
        if k in pins:
            p,d,owner=pins[k]
            equal((j-h for j,h in zip(v,p,strict=True)),d-c,"pin agreement",(e,owner))
        else:
            pins[k]=(v,c,e)
            add((-h for h in v),c,"mate nonnegative",(e,))
            add((h-int(k==j) for h,j in zip(v,active,strict=True)),-c,"mate within quota",(e,))
    return rows


def chamber_rows(rows, active, blocks):
    idx={u:i for i,u in enumerate(active)}
    require(all(b and all(type(u) is int and u in idx for u in b) for b in blocks),
            "Invalid positive tie block")
    rank={idx[u]:k for k,b in enumerate(blocks) for u in b}
    require(len(rank)==len(active) and sum(map(len,blocks))==len(active),"Partition changed support")
    result=[]
    for a, rhs, _, _ in rows:
        levels=[0]*len(blocks)
        for i,val in enumerate(a):
            levels[rank[i]]+=val
        running=0
        slopes=[]
        for g in levels:
            running+=g
            slopes.append(running)
        result.append([slopes,rhs-sum(slopes)])
    return result


def interval(values):
    lo,hi=0,None
    for a,b in values:
        if a>0:
            endpoint=b//a
            hi=endpoint if hi is None else min(hi,endpoint)
        elif a<0:
            lo=max(lo,-((-b)//a))
        elif b<0:
            return None
    return None if hi is not None and lo>hi else (lo,hi)


def interval_union(intervals):
    """Exact first nonnegative uncovered integer, or None for a complete union."""
    cursor=0
    for lo,hi in sorted((i for i in intervals if i is not None),key=lambda x:x[0]):
        if lo>cursor:
            break
        if hi is None:
            return None
        cursor=max(cursor,hi+1)
    return cursor


def failure(rows):
    return [[i,-1,b] for i,(_,b) in enumerate(rows) if b<0]+[
        [i,j,a] for i,(v,_) in enumerate(rows) for j,a in enumerate(v) if a>0
    ]
