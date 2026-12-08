"""Role-local exact integer coverage or explicit sufficient/separating certificates."""
from fractions import Fraction

from d415_chambers import interval, interval_union
from d403_signed import require


def integer_union(intervals,meter):
    n=len(intervals)
    meter.charge(ops=32*(n+1)*(1+n.bit_length()))
    return interval_union(intervals)


def ray(rows, axis, base, meter):
    meter.charge(rows=len(rows),ops=48*(len(rows)+1))
    return interval((a[axis],b-sum(x*y for x,y in zip(a,base,strict=True))) for a,b in rows)


def recession_gap_2d(domains,meter):
    allowed=[]
    for rows in domains:
        meter.charge(rows=len(rows),ops=100*(1+len(rows)))
        lo,hi=Fraction(0),Fraction(1)
        for (a,b),_ in rows:
            gradient=b-a
            if gradient>0:
                hi=min(hi,Fraction(-a,gradient))
            elif gradient<0:
                lo=max(lo,Fraction(-a,gradient))
            elif a>0:
                lo,hi=Fraction(1),Fraction(0)
                break
        if lo<=hi:
            allowed.append((lo,hi))
    meter.charge(ops=48*(1+len(allowed))*(1+len(allowed).bit_length()))
    covered=Fraction(0)
    for lo,hi in sorted(allowed):
        if lo>covered:
            return (lo+covered)/2
        covered=max(covered,hi)
    return (covered+1)/2 if covered<1 else None


def separating(domains,u,meter):
    rows=[]
    for domain in domains:
        meter.charge(rows=len(domain),ops=64*(1+len(domain)))
        bad=next((i for i,(a,b) in enumerate(domain)
                  if sum(x*y for x,y in zip(a,u,strict=True))>b),None)
        require(bad is not None,"Purported union falsifier remained covered")
        rows.append(bad)
    return dict(status="SEPARATED",z=list(u),failed_rows=rows)


def union_test(domains,t,meter,anchor=None):
    if not domains:
        return separating(domains,[0]*t,meter)
    if t==1:
        intervals=[ray(r,0,[0],meter) for r in domains]
        k=integer_union(intervals,meter)
        return (dict(status="COVERED_INTERVAL_UNION",intervals=intervals) if k is None else
                separating(domains,[k],meter)|dict(intervals=intervals))
    meter.charge(rows=sum(map(len,domains)),ops=128*(len(domains)+sum(map(len,domains))))
    if any(all(b>=0 and all(k<=0 for k in a) for a,b in r) for r in domains):
        return dict(status="COVERED_SINGLE_FRAME")
    if t==2 and anchor is not None:
        for domain in domains:
            meter.charge(rows=len(domain),ops=64*(1+len(domain)))
            require(all(sum(x*y for x,y in zip(a,anchor,strict=True))<=b for a,b in domain),
                    "Common retained anchor outside a domain")
        gap=recession_gap_2d(domains,meter)
        if gap is not None:
            u=[gap.denominator-gap.numerator,gap.numerator]
            k=0
            for domain in domains:
                meter.charge(rows=len(domain),ops=64*(1+len(domain)))
                value=next((b//s+1 for a,b in domain
                            if (s:=sum(x*y for x,y in zip(a,u,strict=True)))>0),None)
                require(value is not None,"Recession separation lost an actual row")
                k=max(k,value)
            return separating(domains,[k*x for x in u],meter)|dict(recession_direction=u)
        strips=[]
        for axis in range(2):
            for coordinate in range(anchor[1-axis]):
                fixed=[0,0]
                fixed[1-axis]=coordinate
                intervals=[ray(domain,axis,fixed,meter) for domain in domains]
                k=integer_union(intervals,meter)
                if k is not None:
                    fixed[axis]=k
                    return separating(domains,fixed,meter)|dict(strip=[axis,coordinate])
                strips.append([axis,coordinate,intervals])
        return dict(status="COVERED_RECESSION_AND_STRIPS",anchor=anchor,strips=strips)
    for i in range(t):
        intervals=[ray(r,i,[0]*t,meter) for r in domains]
        k=integer_union(intervals,meter)
        if k is not None:
            u=[0]*t
            u[i]=k
            return separating(domains,u,meter)
        sliced=[]
        for j,r in enumerate(domains):
            meter.charge(rows=len(r),ops=64*(1+len(r)))
            if all(all(k<=0 for v,k in enumerate(a) if v!=i) for a,_ in r):
                sliced.append(intervals[j])
        if integer_union(sliced,meter) is None:
            return dict(status="COVERED_SIGN_SLABS",axis=i,intervals=sliced)
    return dict(status="UNRESOLVED_UNION")
