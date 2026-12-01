"""Fixed symbolic D277 operands. No solver or search."""

from collections import Counter

from research.d259_small_return import core
from research.d262_common_seven import construct as seven
from research.d266_bounded_free import construct as bounded
from research.d253_size_six_cap.named import exact_rows

# Each component names its inputs in path or cycle order and its outgoing hosts.
# A boundary terminal token denotes an actual weight rather than a successor.
PATHS = {
    (3, 2): (((11,9,8,"T0"), ("L3","L2","H3")), ((10,7,3,2,"T1"), ("L4","L5","H4","L4")),
             ((6,1,6), ("L6","H2"))),
    (9, 2): (((17,15,10,2,"T1"), ("L3","L6","H3","L4")), ((16,13,"T0"), ("L4","H4")),
             ((9,8,4,9), ("L2","L5","H2"))),
    (9, 4): (((19,17,"T0"), ("L3","H2")), ((18,15,12,2,"T1"), ("L4","L4","H3","L4")),
             ((13,9,4,3,0,13), ("L5","L6","L2","L4","H4"))),
    (11, 4): (((21,19,18,"T0"), ("L3","L2","H3")), ((20,15,2,"T1"), ("L6","H2","L4")),
              ((14,10,7,4,1,14), ("L5","L4","L4","L4","H4"))),
    (13, 4): (((23,21,16,2,"T1"), ("L3","L6","H3","L4")), ((22,19,"T0"), ("L4","H4")),
              ((15,14,10,7,4,15), ("L2","L5","L4","L4","H2"))),
}
TRIPLES_7 = (("H4",0,6),("H4",3,3),("L5",1,0),("L5",2,1),("L6",4,2),("L6",6,4),("L4",5,5))


def verify(rows, demand, charge):
    exact_rows(rows, charge, True)
    core.require(Counter(h for h,*_ in rows)==demand and
                 {(h,e) for h,_,_,e in rows} == {(h,e) for h,q in demand.items() for e in range(q)},
                 "exact raw host demand and indices")
    return rows


def widen(old, i, w, gap, charge, *, shared_host=None):
    """Apply one supplied local permutation, using literal actual threshold signs."""
    f, g = len(old), len(gap)
    exact_rows(old, charge, True)
    core.require(2<i<f and 1<w<f and all(((x>=i)==(y>=w))==(h[0]=="L") for h,x,y,_ in old),
                 "actual threshold sides")
    if shared_host is not None:
        core.require(i+w==f-int(shared_host[1:]), "actual shared sum")
    core.require(sorted(x for _,x,_ in gap)==sorted(y for _,_,y in gap)==list(range(g)),
                 "complete local gap permutations")
    counts = Counter(h for h,*_ in old)
    rows = [(h,x+g*(x>=i),y+g*(y>=w),e) for h,x,y,e in old]
    for h,x,y in gap:
        rows.append((h,i+x,w+y,counts[h]))
        counts[h] += 1
    return verify(rows, counts, charge)


def exterior(old, i, w, growth, charge):
    core.require(type(growth) is int and growth >= 0 and w-i == -1, "exact exterior gap")
    return widen(old,i,w,[("L4",x,x) for x in range(growth)],charge)


def exceptional(q,t,components,charge):
    f=q+t+7
    pinned=[("L4",2,1),("L3",f-1,f-1)]
    rows=[]
    for vertices, hosts in components:
        weights=(int(y[1]) if isinstance(y,str) else y+2 for y in vertices[1:])
        rows.extend((h,x,w) for h,x,w in zip(hosts,vertices[:-1],weights,strict=True))
    occupied={x for _,x,_ in rows}
    core.require(len(occupied)==len(rows) and {f-1,f-2}<=occupied and
                 {w for _,_,w in rows}=={0,1}|{x+2 for x in occupied if x<f-2},
                 "actual exceptional complement")
    other = [row for row in rows if row not in pinned]
    indexed=core.with_indices([*pinned,*other,*(("L1",x,x+2) for x in range(f) if x not in occupied)])
    return verify(indexed,seven.demand(q,t,1),charge)


def common_seven_fixed(q,t,charge):
    if q in (5,7):
        old,i,w,_=bounded.low(q,(0,0),charge)
        rows=exterior(old,i,w,t-1,charge)
    elif (q,t)==(3,4):
        rows=exterior(exceptional(3,2,PATHS[3,2],charge),4,3,2,charge)
    elif (q,t) in PATHS:
        rows=exceptional(q,t,PATHS[q,t],charge)
    else:
        m=q+t+6
        a=(m-5+3*t)//2
        cycle=(a,*(a-4-3*j for j in range(t)),a)
        rows=exceptional(q,t,(
            ((m,m-2,"T0"),("L3","H2")),
            ((m-1,m-6,m-7,2,"T1"),("L6","L2","H3","L4")),
            (cycle,("L5",*("L4",)*(t-1),"H4"))),charge)
    return verify(rows,seven.demand(q,t,1),charge)


def dominant_boundary(charge):
    """D247 closed prefix plus the fixed f=12 even midpoint."""
    f=22
    prefix=(("LL","L4",2,1),("UU","L3",0,0),("LU","H4",0,4),
            ("UL","H1",1,0),("LL","L1",1,3),("LL","L2",3,4),("LL","L5",4,2),
            ("UU","L2",2,1),("UU","L2",3,2),("UU","L2",4,3))
    special={11:("L7",7),6:("H5",0),0:("H3",8),7:("L5",5),4:("L6",1)}
    mid=[]
    for i in range(12):
        h,w=special.get(i,("L2",i+1))
        mid.append((h,i+5,w+5))
    raw=[(h, f-1-x if tag[0]=="U" else x, f-1-y if tag[1]=="U" else y)
         for tag,h,x,y in prefix]
    return verify(core.with_indices(raw+mid),dict.fromkeys(
        ("L1","L2","L3","L4","L5","L6","L7","H1","H3","H4","H5"),1)|{"L2":11,"L5":2},charge)


def triple_fixture(charge):
    old,i,w=core.seed("unit",charge)
    return widen(old,i,w,TRIPLES_7,charge,shared_host="H4")
