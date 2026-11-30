"""Explicit D264 common-five constructions, with no allocation search."""

from collections import Counter
from itertools import permutations

from research.d259_small_return import core
from research.d260_h2_bank import bank

HOSTS = ("L1", "L2", "L3", "L4", "L5", "L6", "H2", "H3", "H4")
RIGHT = ("H4","L5","L6")
MULTISETS = ((1,1,1),(1,1,3),(1,3,3),(3,3,3))
KEYS = tuple((u,m) for u in (5,7,1,3,9,11,13) for m in range(4))

THREE_MID = (
    ("LL","L1",0,2),("LL","L2",2,3),
    ("LU","H2",1,3),("LU","H3",3,6),("LU","H3",4,7),
    ("UL","H3",3,0),("UL","H4",5,1),
    ("UU","L3",0,0),("UU","L6",1,4),("UU","L2",2,1),("UU","L1",4,2),
    ("UU","L1",7,5),("UU","L5",6,8))
FIVE = (
    ("LL","L4",2,1),("LL","L2",1,2),("LL","L2",4,5),
    ("LL","L1",5,7),("LL","L1",6,8),("LL","L1",8,10),("LL","L6",12,9),
    ("LU","H2",0,2),("LU","H2",10,12),
    ("LU","H3",3,6),("LU","H3",7,10),("LU","H3",11,14),("LU","H4",9,13),
    ("UL","H2",2,0),("UL","H2",5,3),("UL","H2",13,11),
    ("UL","H3",7,4),("UL","H3",9,6),
    ("UU","L3",0,0),("UU","L3",1,1),("UU","L3",3,3),("UU","L3",4,4),("UU","L3",15,15),
    ("UU","L1",10,8),("UU","L1",11,9),("UU","L2",6,5),("UU","L2",8,7),
    ("UU","L2",12,11),("UU","L5",14,16))
UNIT_333 = (
    ("LL","L4",2,1),("LL","L5",4,2),("LL","L5",5,3),
    ("LU","H2",0,2),("LU","H3",1,4),("LU","H4",3,7),
    ("UL","H4",4,0),("UL","H4",8,4),
    ("UU","L3",0,0),("UU","L5",1,3),("UU","L2",2,1),("UU","L6",3,6),
    ("UU","L6",5,8),("UU","L6",6,9),("UU","L1",7,5))
COMMON4 = (
    ("L1",2,4),("L1",3,5),("L2",1,2),("L2",6,7),("L3",8,8),("L3",9,9),
    ("H2",7,0),("H2",4,3),("H3",0,6),("H3",5,1))
SELECT113 = (("H2",1,2),("H3",2,0),("L2",0,1),("L1",3,5),("L3",4,4),("L5",5,3))
SELECT133 = (("H4",2,0),("H3",0,3),("H2",3,1),("L2",1,2),("L1",4,6),("L3",5,5),("L5",6,4))
MARK_BLOCK = (("LU","H2",0,2),("UU","L4",0,1),("LL","L4",1,0),("UU","L2",1,0),
              ("LL","L2",2,3),("UU","L4",2,3),("LL","L4",3,2),("UL","H2",3,1))
MARK_AUX = (("H2",5,0),("H3",3,1),("H3",1,3),("L1",0,2),("L1",2,4),("L2",4,5),
            ("L3",6,6),("L3",7,7))


def orientations(key):
    return sorted(set(permutations(MULTISETS[key[1]])))


def quotas(u,t,right):
    return dict.fromkeys(HOSTS,u) | {"L4":t} | dict(zip(RIGHT,right,strict=True))


def literal(tagged,i,w,charge):
    f = len(tagged)
    bank.tagged_check(tagged,[(tag,x) for tag,size in zip("LU",(i,f-i)) for x in range(size)],
                      [(tag,x) for tag,size in zip("LU",(w,f-w)) for x in range(size)])
    raw = core.decode(tagged)
    anchors = (("L4",2,1),("L3",f-1,f-1))
    core.require(all(row in raw for row in anchors),"literal designated returning anchors")
    rows = core.with_indices([*anchors,*(r for r in raw if r not in anchors)])
    core.verify(rows,i,w,charge)
    return rows,i,w


def closed(rows,i,w,projected,charge):
    """Insert a complete reflected interval after the closed three-column prefix."""
    g = len(projected)
    f = len(rows)
    m = f-1
    core.require(sorted(x for _,x,y in projected)==sorted(y for _,x,y in projected)==list(range(g)),
                 "exact projected permutations")
    def reflect(raw):
        return (raw,False) if raw<=m//2 else (m-raw,True)
    def encode(x,upper):
        return m+2*g-x if upper else x
    moved = []
    counts = Counter(h for h,*_ in rows)
    for h,x,y,e in rows:
        x,a = reflect(x)
        y,b = reflect(y)
        core.require((x<3)==(y<3),"exact closed prefix")
        moved.append((h,encode(x+g*(x>=3),a),encode(y+g*(y>=3),b),e))
    for h,x,y in projected:
        high = h.startswith("H")
        k = int(h[1:])
        core.require(x+y==g-1-k if high else y-x==3-k,"exact projected row equation")
        for upper in (False,True):
            weight_upper = upper ^ high
            a = g+2-x if upper else 3+x
            b = g+2-y if weight_upper else 3+y
            moved.append((h,encode(a,upper),encode(b,weight_upper),counts[h]))
            counts[h] += 1
    core.verify(moved,i+g,w+g,charge)
    return moved,i+g,w+g


def third_seed(charge):
    midpoint = tuple((tag,h,x+3,y+3) for tag,h,x,y in THREE_MID)
    return literal((*bank.PREFIX,*midpoint),8,7,charge)


def orientation(multiset,u=1):
    if multiset==1 and u>=5 and u%4==1:
        return (1,3,1)
    return ((1,1,1),(3,1,1),(3,3,1),(3,3,3))[multiset]


def bank_rights(seed,u,m,charge):
    rows,i,w = seed
    return core.reservoir(rows,i,w,quotas(u,1,orientation(m)),(),charge)


def seeded(u,m,charge):
    if u==1:
        if m==3:
            return literal(UNIT_333,6,5,charge)
        return bank_rights(core.seed("unit",charge),1,m,charge)
    if u%4==3:
        rows,i,w = bank_rights(third_seed(charge),3,m,charge)
        base = 3
    else:
        if m==0:
            rows,i,w = literal(FIVE,13,12,charge)
        else:
            rows,i,w = closed(*third_seed(charge),SELECT113 if m==1 else SELECT133,charge)
        base = 5
    for _ in range((u-base)//4):
        rows,i,w = closed(rows,i,w,COMMON4,charge)
    return rows,i,w


def supply(u,m,t,charge):
    core.require(type(u) is type(t) is int and u>=1 and t>=1 and u%2 and t%2
                 and type(m) is int and 0<=m<=3,"exact common-five supplier domain")
    if m==3 and u>=3:
        old,i,w = seeded(u-2,0,charge)
        rows = core.neutral_small(old,charge)
        i,w = i+8,w+8
    else:
        rows,i,w = seeded(u,m,charge)
    core.require(Counter(h for h,*_ in rows)==quotas(u,1,orientation(m,u)),"literal target demands")
    rows = core.exterior(rows,i,w,t,charge)
    core.require(Counter(h for h,*_ in rows)==quotas(u,t,orientation(m,u)),"literal expanded target demands")
    return rows,(i+(t-1)//2,w+(t-1)//2)


def marked_control(charge):
    """Literal common-five 7, binary rights 111, exterior 5, local cut 5."""
    g = len(MARK_AUX)
    typed = []
    for h,x,y in MARK_AUX:
        for a in (0,1):
            b = a ^ h.startswith("H")
            typed.append(("LU"[a]+"LU"[b],h,4+(g-1-x if a else x),4+(g-1-y if b else y)))
    block = (*MARK_BLOCK,*typed)
    slots = [(tag,x) for tag in "LU" for x in range(12)]
    bank.tagged_check(block,slots,slots)
    all_rows = (*bank.PREFIX,*((tag,h,x+3,y+3) for tag,h,x,y in block),
                *((tag,h,x+15,y+15) for tag,h,x,y in THREE_MID))
    raw = core.decode(all_rows)
    charge(len(raw))
    return raw,5
