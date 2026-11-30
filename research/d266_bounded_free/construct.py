"""Literal and symbolic D266 bounded-free suppliers. No allocation search."""

from collections import Counter
from itertools import combinations_with_replacement

from research.d259_small_return import core
from research.d260_h2_bank import bank
from research.d264_small_right import construct as common
from research.d265_adjacent_five import construct as adjacent

require = core.require
FREE = ("L2","H2","L3","H3")
PATTERNS = tuple(combinations_with_replacement(range(3),2))
REGISTRY = tuple((q,base,pattern) for q in range(1,20,2) for base in (1,5,9,13)
                 for pattern in (PATTERNS if base!=13 else ((0,0),)))
MID = {
    1:(("LL","L2",0,1),("LL","L2",1,2),("LL","L2",2,3),
       ("LU","H2",3,5),("LU","H2",4,6),("LU","H2",5,7),("LU","H3",6,9),("LU","H3",7,10),
       ("UL","H3",3,0),("UL","H3",7,4),("UL","H3",8,5),("UL","H4",10,6),
       ("UU","L5",9,11),("UU","L6",5,8),("UU","L1",6,4),("UU","L2",4,3),
       ("UU","L3",0,0),("UU","L3",1,1),("UU","L3",2,2)),
    3:(("LL","L2",0,1),("LL","L2",1,2),("LL","L2",2,3),("LL","L1",4,6),
       ("LU","H3",3,6),("LU","H3",8,11),("LU","H2",5,7),("LU","H2",6,8),("LU","H2",7,9),
       ("UL","H4",4,0),("UL","H3",7,4),("UL","H3",8,5),("UL","H3",10,7),
       ("UU","L6",9,12),("UU","L2",11,10),("UU","L1",5,3),("UU","L1",6,4),("UU","L5",3,5),
       ("UU","L3",0,0),("UU","L3",1,1),("UU","L3",2,2)),
    7:(("LL","L2",0,1),("LL","L2",1,2),("LL","L2",2,3),("LL","L1",3,5),("LL","L1",4,6),("LL","L1",6,8),
       ("LU","H3",5,8),("LU","H3",10,13),("LU","H2",7,9),("LU","H2",8,10),("LU","H2",9,11),
       ("UL","H3",3,0),("UL","H3",7,4),("UL","H3",10,7),("UL","H4",13,9),
       ("UU","L6",11,14),("UU","L3",12,12),("UU","L3",0,0),("UU","L3",1,1),
       ("UU","L1",9,7),("UU","L1",8,6),("UU","L1",4,2),("UU","L1",5,3),("UU","L5",2,4),("UU","L2",6,5)),
    9:(*(("LL","L1",x,x+2) for x in range(4)),("UU","L3",0,0),("UU","L3",1,1),
       ("UL","H2",2,0),("UL","H2",3,1),*(("UU","L1",x,x-2) for x in range(4,8)),
       ("LL","L1",5,7),("LL","L2",9,10),("LL","L5",11,9),
       ("LU","H2",4,6),("LU","H3",6,9),("LU","H3",7,10),("LU","H3",8,11),("LU","H3",10,13),
       ("UL","H4",10,6),("UL","H3",11,8),("UU","L2",8,7),("UU","L2",9,8),("UU","L2",13,12),
       ("UU","L6",12,15),("UU","L3",14,14)),
}
LOW_AC = (
    ("LL","L4",2,1),("LL","L1",0,2),("LU","H2",1,3),("LU","H2",3,5),("LU","H3",4,7),
    ("UL","H4",4,0),("UL","H2",5,3),("UU","L3",0,0),("UU","L6",1,4),("UU","L5",6,8),
    ("UU","L2",2,1),("UU","L2",3,2),("UU","L2",7,6))
LOW_AB3 = (("LL","L4",2,1),("LL","L1",0,2),("LL","L3",3,3),
           ("LU","H2",1,3),("LU","H4",4,8),("UL","H3",3,0),
           ("UU","L3",0,0),("UU","L3",6,6),("UU","L1",4,2),("UU","L1",7,5),
           ("UU","L2",2,1),("UU","L5",5,7),("UU","L6",1,4))
LOW_AB5 = (("LL","L4",2,1),("LL","L1",0,2),("LL","L2",3,4),("UL","H2",2,0),("UL","H2",5,3),
           ("LU","H3",1,4),("LU","H4",4,8),("LU","H2",5,7),("UU","L3",0,0),
           ("UU","L5",1,3),("UU","L6",6,9),*(("UU","L1",x,x-2) for x in (3,4,7,8)))
LOW_PURE = {
    5:(("LL","L1",0,2),("LL","L1",1,3),("LL","L4",2,1),("LU","H4",3,7),("LU","H2",4,6),
       ("UL","H3",3,0),("UU","L3",0,0),("UU","L5",1,3),("UU","L2",2,1),("UU","L6",5,8),
       ("UU","L1",4,2),("UU","L1",6,4),("UU","L1",7,5)),
    7:(("LL","L1",0,2),("LL","L1",1,3),("LL","L4",2,1),("LL","L2",3,4),
       ("LU","H3",4,7),("LU","H4",5,9),("UL","H2",2,0),("UU","L3",0,0),
       ("UU","L5",1,3),("UU","L6",5,8),*(("UU","L1",x,x-2) for x in (3,4,6,7,8))),
}
MARK12 = (
    *(("LL","L1",x,x+2) for x in range(4)),("UU","L3",0,0),("UU","L3",1,1),
    ("UL","H2",2,0),("UL","H2",3,1),*(("UU","L1",x,x-2) for x in range(4,8)),
    ("LL","L2",7,8),("LL","L2",8,9),("LL","L3",10,10),("LL","L3",11,11),
    ("UU","L2",8,7),("UU","L2",11,10),("LU","H2",4,6),("LU","H2",9,11),
    ("LU","H3",5,8),("LU","H3",6,9),("UL","H3",9,6),("UL","H3",10,7))


def counts(rows):
    return Counter(h for h,*_ in rows)


def shape(rows,base):
    c = counts(rows)
    require(all(c[h] in ({13} if base==13 else {base,base+2}) for h in FREE),"exact free-bin quotas")
    return tuple(sorted(sum(c[h]==base+2 for h in pair) for pair in (FREE[:2],FREE[2:])))


def at_mark(rows,i,w,c,charge):
    core.verify(rows,i,w,charge,shared=True)
    f = len(rows)
    require(type(c) is int and 3<=c<=w-2,"invalid shared uniform boundary")
    m = f-1
    used = {(int(y>=w),m-y if y>=w else y) for h,x,y,e in rows if (m-x if x>=i else x)<c}
    prefix = {(a,x) for a in (0,1) for x in range(c)}
    target = prefix-{(1,c-2),(1,c-1)} | {(0,c),(0,c+1)}
    require(used==target,"false selective L1 mark")


def pump(rows,i,w,c,charge):
    at_mark(rows,i,w,c,charge)
    f = len(rows)
    grew = []
    for h,x,y,e in rows:
        a,b = x>=i,y>=w
        p,r = (f-1-x if a else x),(f-1-y if b else y)
        step = int(p>=c)
        grew.append((h,f+1-p-step if a else p+step,f+1-r-step if b else r+step,e))
    n = counts(rows)["L1"]
    grew.extend((("L1",c,c+2,n),("L1",f+1-c,f+3-c,n+1)))
    at_mark(grew,i+1,w+1,c,charge)
    return grew,i+1,w+1


def closed(seed,projected,charge):
    rows,i,w,c = seed
    grew,i,w = common.closed(rows,i,w,projected,charge)
    c = c+len(projected) if c is not None else None
    if c is not None:
        at_mark(grew,i,w,c,charge)
    return grew,i,w,c


def marked_block(seed,charge):
    rows,i,w,_ = seed
    f,g = len(rows),12
    check = [(tag,x) for tag in "LU" for x in range(g)]
    bank.tagged_check(MARK12,check,check)
    def shift(x):
        return x if x<3 else x+g if x<f-3 else x+2*g
    require(all((x<3 or x>=f-3)==(y<3 or y>=f-3) for h,x,y,e in rows),"closed prefix for marked block")
    grew = [(h,shift(x),shift(y),e) for h,x,y,e in rows]
    c = counts(rows)
    for tag,h,x,y in MARK12:
        a = f+2*g-4-x if tag[0]=="U" else x+3
        b = f+2*g-4-y if tag[1]=="U" else y+3
        grew.append((h,a,b,c[h]))
        c[h] += 1
    at_mark(grew,i+g,w+g,7,charge)
    return grew,i+g,w+g,7


def promote_q(seed,q,charge):
    rows,i,w,c = seed
    require(c is not None,"actual L1 mark required")
    for _ in range((q-counts(rows)["L1"])//2):
        rows,i,w = pump(rows,i,w,c,charge)
    require(counts(rows)["L1"]==q,"exact selective q")
    return rows,i,w,c


def pure_three(charge,q=1):
    if q==3:
        return (*adjacent.unit_right(3,0,charge),None)
    if q>=5:
        r = (q-1)//2
        mid = (
            *(("LL","L1",x,x+2) for x in range(r)),("LL","L3",r+2,r+2),
            ("LU","H2",r,r+2),("LU","H4",r+1,r+5),("LU","H3",r+3,r+6),
            ("UL","H3",3,0),("UL","H3",4,1),("UU","L2",1,0),("UU","L2",2,1),("UU","L5",0,2),
            ("UU","L6",r+4,r+7),*(("UU","L1",x,x-2) for x in range(5,r+7) if x!=r+4))
        rows = (*bank.PREFIX,*((a,h,x+3,y+3) for a,h,x,y in mid))
        return (*common.literal(rows,r+7,r+6,charge),None)
    pairs = list(adjacent.MIDPOINTS[4])
    pairs.remove(("LL","L1",0,2))
    pairs.remove(("UU","L1",5,3))
    pairs.extend((("LU","H3",0,3),("UL","H3",5,2)))
    return (*common.literal((*bank.PREFIX,*((a,h,x+3,y+3) for a,h,x,y in pairs)),7,6,charge),None)


def pure_five(q,charge):
    if q==5:
        return (*adjacent.unit_right(5,0,charge),None)
    value = min(q,9)
    mid = tuple((a,h,x+3,y+3) for a,h,x,y in MID[value])
    i = (q+21)//2 if q<=9 else 15
    result = (*common.literal((*bank.PREFIX,*mid),i,i-1,charge),7 if value==9 else None)
    return promote_q(result,q,charge) if value==9 else result


def pure_seven(q,charge):
    if q in (1,3):
        start = pure_three(charge) if q==1 else (*adjacent.unit_right(3,0,charge),None)
        return closed(start,adjacent.FREE4,charge)
    if q==5:
        return closed(pure_three(charge),common.COMMON4,charge)
    if q==7:
        return (*adjacent.unit_right(7,0,charge),None)
    return promote_q(marked_block(pure_three(charge),charge),q,charge)


def exchange(seed,k,width,charge):
    """Insert identities, then assign two exact L3 endpoints to Hk."""
    old,_,_,_ = seed
    rows,i,w,c = closed(seed,tuple(("L3",x,x) for x in range(width)),charge)
    old_count = counts(old)
    m = len(rows)-1
    a = next(r for r in rows if r[:3]==("L3",3,3) and r[3]>=old_count["L3"])
    b = next(r for r in rows if r[:3]==("L3",m-3-k,m-3-k))
    require(0<b[3]<old_count["L3"],"swap touches an ordinary retained L3 row")
    fixed = [r for r in rows if r not in (a,b) and (r[0]!="L3" or r[3]<old_count["L3"])]
    fresh = [r for r in rows if r not in (a,b) and r[0]=="L3" and r[3]>=old_count["L3"]]
    fixed.extend((*r[:3],e) for r,e in zip(fresh,(b[3],*range(old_count["L3"],old_count["L3"]+2*width-2)),strict=True))
    fixed.extend(((f"H{k}",a[1],b[2],old_count[f"H{k}"]),(f"H{k}",b[1],a[2],old_count[f"H{k}"]+1)))
    core.verify(fixed,i,w,charge,shared=True)
    if c is not None:
        at_mark(fixed,i,w,c,charge)
    return fixed,i,w,c


def upper(q,base,pattern,charge):
    if pattern==(2,2):
        result = pure_seven(q,charge)
    else:
        result = pure_five(q,charge)
        if pattern==(0,1):
            result = closed(result,(("L3",0,0),),charge)
        elif pattern in ((0,2),(1,1),(1,2)):
            result = exchange(result,2 if pattern==(1,1) else 3,2,charge)
            if pattern==(1,2):
                result = exchange(result,2,1,charge)
    for _ in range((base-5)//4):
        result = closed(result,adjacent.FREE4,charge)
    return result


def low(q,pattern,charge):
    if q==1:
        if pattern==(0,2):
            return (*common.literal(LOW_AC,5,4,charge),None)
        if pattern==(2,2):
            return pure_three(charge)
        return (*adjacent.unit_right(1,{(0,0):0,(0,1):1,(1,1):2,(1,2):3}[pattern],charge),None)
    if pattern==(2,2):
        return pure_three(charge,q)
    if pattern==(0,0) and q in LOW_PURE:
        i = (q+5)//2
        return (*common.literal(LOW_PURE[q],i,i-1,charge),None)
    if q==3 and pattern==(0,1):
        return (*common.literal(LOW_AB3,5,4,charge),None)
    if q==5 and pattern==(0,1):
        return (*common.literal(LOW_AB5,6,5,charge),None)
    if q>=7 and pattern==(0,1):
        i = (q+7)//2
        rows = (
            ("LL","L4",2,1),("LL","L2",i-3,i-2),
            *(("LL","L1",x,x+2) for x in range(i-4) if x!=2),
            ("LU","H3",i-4,i-1),("LU","H4",i-2,i+2),("LU","H2",i-1,i+1),
            ("UL","H2",2,0),("UL","H2",6,4),("UU","L3",0,0),("UU","L6",1,4),("UU","L5",i+1,i+3),
            *(("UU","L1",x,x-2) for x in range(2,i+3) if x not in (2,6,i+1)))
        return (*common.literal(rows,i,i-1,charge),None)
    if q==3 and pattern==(1,2):
        return (*adjacent.unit_right(1,4,charge),None)
    return None


def base_seed(q,base,pattern,charge):
    require(type(q) is type(base) is int and type(pattern) is tuple and all(type(v) is int for v in pattern)
            and (q,base,pattern) in REGISTRY,"registered finite key")
    result = low(q,pattern,charge) if base==1 else upper(q,base,pattern,charge)
    if result:
        rows,i,w,c = result
        core.verify(rows,i,w,charge,shared=True)
        demand = counts(rows)
        require(demand["L1"]==q and all(demand[h]==1 for h in (*common.RIGHT,"L4"))
                and shape(rows,base)==pattern and len(rows)<=75,"exact independently supplied registry key")
    return result


def expand(seed,right,t,charge):
    rows,i,w,_ = seed
    want = dict(counts(rows)) | dict(zip(common.RIGHT,adjacent.right_order(right),strict=True))
    if tuple(sorted(right))==(3,3,3):
        delta = (t-1)//2
        grown = core.exterior(rows,i,w,t,charge)
        result = adjacent.terminal333(grown,i+delta,w+delta,charge)
    else:
        rows,i,w = core.reservoir(rows,i,w,want,(),charge)
        result = core.exterior(rows,i,w,t,charge)
    want["L4"] = t
    require(counts(result)==want,"exact arbitrary-right and exterior continuation")
    return result


def raised_hosts(q,base,pattern):
    """Frozen numerical port view of the independently proved constructor."""
    if base==1:
        if q>=5 and pattern==(0,1):
            return ("H2",)
        if pattern==(0,2):
            return ("L2","H2")
        if pattern==(1,2):
            return ("L2","H2","L3")
    return {(0,0):(),(0,1):("L3",),(0,2):("L3","H3"),(1,1):("H2","L3"),
            (1,2):("H2","L3","H3"),(2,2):FREE}[pattern]
