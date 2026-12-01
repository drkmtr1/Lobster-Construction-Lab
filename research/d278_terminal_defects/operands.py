"""Literal/parametric operands and deterministic odd-donor transformations."""

from collections import Counter
from . import model as m

NEUTRAL=(("L3",0,0),)
JOINT=(("L2",0,1),("L4",1,0))
ROTATION=(("L1",0,2),("L4",1,0),("L4",2,1))
COMMON=(("L1",4,6),("L2",3,4),("L4",6,5),("H1",5,0),("H2",1,3),("H3",2,1),("H4",0,2))

STANDARD="LL L3 0 0;LL L3 2 2;LU H1 7 5;LU H2 4 3;LU H3 1 1;LU H4 3 4;UU L7 -2 2;UU L8 1 6;UU L1 -1 -3;UU L1 2 0;UU L2 0 -1;UU L4 -3 -2"
ALT5="LL L3 0 0;LL L4 3 2;LU H1 7 5;LU H2 2 1;LU H3 4 4;LU H4 1 2;UU L7 -1 3;UU L8 1 6;UU L1 2 0;UU L2 -2 -3;UU L2 0 -1;UU L4 -3 -2"
ALT6="LL L3 0 0;LL L4 2 1;LL L4 4 3;LU H1 8 6;LU H2 5 4;LU H3 3 3;LU H4 1 2;UU L7 1 5;UU L8 2 7;UU L1 3 1;UU L4 -3 -2;UU L4 -1 0;UU L2 -2 -3;UU L2 0 -1"
PLUS_TWO="LL L2 0 1;LL L4 1 0;LL L3 3 3;LU H3 2 2;LU H4 4 5;LU H2 5 4;LU H1 8 6;UU L4 -3 -2;UU L2 -2 -3;UU L2 0 -1;UU L2 1 0;UU L7 -1 3;UU L8 2 7;UU L1 3 1"
PLUS_FOUR="LL L2 0 1;LL L2 3 4;LL L4 1 0;LL L3 2 2;LU H3 4 4;LU H4 5 6;LU H2 6 5;LU H1 9 7;UU L4 -3 -2;UU L2 -2 -3;UU L2 0 -1;UU L2 1 0;UU L2 2 1;UU L7 -1 3;UU L8 3 8;UU L1 4 2"
ALT_322="LL L1 1 3;LL L4 2 1;LL L3 0 0;LU H3 3 3;LU H4 4 5;LU H2 5 4;LU H1 8 6;UU L8 2 7;UU L7 -2 2;UU L4 -3 -2;UU L1 -1 -3;UU L1 3 1;UU L2 0 -1;UU L2 1 0"
ALT_324="LL L1 0 2;LL L4 1 0;LL L4 2 1;LL L3 4 4;LU H3 3 3;LU H4 5 6;LU H2 6 5;LU H1 9 7;UU L8 3 8;UU L7 0 4;UU L4 -3 -2;UU L4 -1 0;UU L2 -2 -3;UU L2 2 1;UU L1 1 -1;UU L1 4 2"


def parse(table):
    result=[]
    for item in table.split(";"):
        tag,h,x,y=item.split()
        result.append((h,"LU".index(tag[0]),int(x),"LU".index(tag[1]),int(y)))
    return result


def alternate_ray(n):
    if n in (5,6):
        return parse(ALT5 if n==5 else ALT6)
    m.require(n>=7,"alternate ray domain")
    rows=[("L3",0,0,0,0),*(("L4",0,i,0,i-1) for i in range(2,n-3)),
          ("L4",0,n-2,0,n-3),("H1",0,n+2,1,n),("H2",0,n-1,1,n-2),
          ("H3",0,n-3,1,n-3),("H4",0,1,1,2),("L7",1,n-5,1,n-1),
          ("L8",1,n-4,1,n+1),("L2",1,n-3,1,n-4),("L1",1,1,1,-1),("L2",1,-2,1,-3)]
    blocked={x for _,a,x,_,_ in rows if a}
    return rows+[("L4",1,i,1,i+1) for i in range(-3,n-2) if i not in blocked]


def cone(arm,q):
    # The first branch can be used at either marking, including odd L3 at x=3.
    if all(v==1 for v in q[1::2]) and q[0]%2 and not(q[2]%2 or q[6]%2) and q[4]%2:
        u,p,v,Q=q[0],q[2],q[4],q[6]
        reserve=Q-2*(u-1)-(p-2)
        if reserve < -2:
            return None
        if reserve>=2:
            rows,base_u,base_p=alternate_ray((reserve+8)//2),1,2
        elif p>=4-reserve:
            rows,base_u,base_p=parse(PLUS_TWO if reserve==0 else PLUS_FOUR),1,4-reserve
        else:
            rows,base_u,base_p=parse(ALT_324 if reserve==0 else ALT_322),3,2
        for auxiliary,k in ((ROTATION,(u-base_u)//2),(JOINT,(p-base_p)//2),(NEUTRAL,(v-1)//2)):
            for _ in range(k):
                rows=m.shell(rows,auxiliary)
        return rows
    if arm=="standard":
        if q[0]==2 and all(v==1 for j,v in enumerate(q) if j not in (0,4)):
            rows=parse(STANDARD)
            for _ in range((q[4]-2)//2):
                rows=m.shell(rows,NEUTRAL)
            return rows
    return None


def obstruction(q,states):
    n=sum(q)//2
    if all(x==1 for x in q[1::2]) and 2*q[0]+q[2]-q[6]>6:
        return "LL_CLIPPED_MOMENT"
    if sum(q[1::2])<4+2*max((0,*states)):
        return "HIGH_MARK_INVENTORY"
    if not next(m.nested(n,states),None) and states:
        return "ABSENT_JOINT_CUT"
    return None


def midpoint_swaps(rows,charge):
    # The donor row set is independently supplied. Never solve missing donor rows.
    pools={}
    for j,(h,a,x,b,y) in enumerate(rows):
        if h in m.H:
            pools[h,a,x]=j
    for (h,a,x),j in pools.items():
        charge(1)
        k=int(h[1:])
        peer=pools.get((h,a,x+1))
        if peer is None or k not in (2,3):
            continue
        hh,aa,xx,b,yy=rows[peer]
        delta=1 if b else -1
        # Reflected low and high both change their offset by delta for the first input.
        shifted=rows.copy()
        shifted[j]=(f"{h[0]}{k+delta}",a,x,b,yy)
        shifted[peer]=(f"{h[0]}{k-delta}",aa,xx,b,rows[j][-1])
        yield shifted


def counts(rows):
    quota=Counter(h for h,*_ in rows)
    return tuple(quota[h] for h in m.H)


def match(target,states,rows,q,marks,charge):
    if any(a>b or (b-a)%2 for a,b in zip(q,target,strict=True)):
        return None
    need=set(states)|{2-j//2 for j,(a,b) in enumerate(zip(q,target,strict=True)) if a<b and j!=4}
    if not need<=marks.keys():
        return None
    out=rows
    for j,(a,b) in enumerate(zip(q,target,strict=True)):
        for _ in range((b-a)//2):
            if j==4:
                out=m.shell(out,NEUTRAL)
            else:
                available=m.marks(out,charge)
                out=m.loop(out,m.H[j],available[2-j//2][0])
    return out


def donor_index(meter,archive):
    index={}
    def add(rows,source):
        q=counts(rows)
        if not all(q) or any(x>4 for x in q):
            return
        places=m.validate(rows,q,meter.charge)
        parity=tuple(x%2 for x in q)
        if parity.count(0)==2:
            index.setdefault(parity,[]).append((rows,q,places,source))
    for path in sorted(archive.glob("candidate-*.json")):
        doc,_,_=meter.read(path)
        rows=[tuple(row) for row in doc["rows"]]
        q=counts(rows)
        m.validate(rows,q,meter.charge)
        if any(q[j]>5 for j in range(8)) or sum(q)>24:
            continue
        # Recompute all grades and actual marks after every deterministic swap.
        places=m.marks(rows,meter.charge)
        seeds=[rows,m.shell(rows,NEUTRAL),m.shell(rows,JOINT)]
        for midpoint in ("L2","L3","H2","H3"):
            s=3-int(midpoint[1:])
            if s in places:
                seeds.append(m.loop(rows,midpoint,places[s][0]))
        for seed in seeds:
            for result in midpoint_swaps(seed,meter.charge):
                add(result,path.name)
    return index
