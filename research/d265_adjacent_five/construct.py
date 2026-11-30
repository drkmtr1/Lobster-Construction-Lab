"""D265 explicit shared seeds and terminal transports."""

from collections import Counter

from research.d259_small_return import core
from research.d260_h2_bank import bank
from research.d264_small_right import construct as common

FIVE_ROLES = ("L1","L2","H2","L3","H3")
RIGHT = common.RIGHT
BINARY = common.MULTISETS
HARDEST = tuple((5,e,m) for e in (2,3) for m in range(4))
BASE_KEYS = HARDEST + tuple((u,e,m) for u in (1,5) for e in range(1,5)
                            for m in range(4) if (u,e,m) not in HARDEST)

E1 = (
    ("LL","L4",2,1),("LL","L2",1,2),("LU","H2",0,2),("LU","H3",3,6),
    ("UL","H4",4,0),("UU","L6",2,5),("UU","L1",6,4),("UU","L5",5,7),
    ("UU","L3",0,0),("UU","L3",1,1),("UU","L3",3,3))

MIDPOINTS = {
    2:(("LU","H2",0,2),("LU","H3",1,4),("UL","H4",4,0),
       ("UU","L6",0,3),("UU","L3",1,1),("UU","L1",2,0),("UU","L5",3,5)),
    3:(("LL","L2",0,1),("LU","H2",1,3),("LU","H3",2,5),("UL","H4",4,0),
       ("UU","L5",0,2),("UU","L3",1,1),("UU","L1",2,0),("UU","L6",3,6),("UU","L2",5,4)),
    4:(("LL","L1",0,2),("LL","L3",1,1),("LU","H4",2,6),("LU","H2",3,5),("UL","H3",3,0),
       ("UU","L5",0,2),("UU","L2",1,0),("UU","L2",2,1),("UU","L6",4,7),("UU","L1",5,3),
       ("UU","L1",6,4)),
}
RAISED = {0:(), 1:("L3",), 2:("H2","L3"), 3:("L2","H2","L3"), 4:("L1","L2","H2","L3")}
FREE4 = (("H3",0,4),("L2",1,2),("H2",2,3),("H3",3,1),("L2",4,5),("H2",5,0),
         ("L3",6,6),("L3",7,7))
END333 = (("H4",0,5),("H4",2,3),("L5",1,0),("L5",5,4),("L6",3,1),("L6",4,2))
require = core.require


def right_order(right):
    a, b, v = sorted(right)
    return v,b,a


def demand(u,e,right,t):
    return common.quotas(u,t,right_order(right)) | {h:u+2 for h in RAISED[e]}


def check_domain(u,e,t,right):
    require(type(u) is type(t) is int and u>0 and t>0 and u%2 and t%2
            and type(e) is int and e in RAISED
            and len(right)==3 and all(type(q) is int and q>0 and q%2 for q in right)
            and (e==0 or u%4==1),"exact adjacent-five domain")


def unit_right(u,e,charge):
    check_domain(u,e,1,(1,1,1))
    if e==0:
        rows,i,w = common.seeded(u,0,charge)
    elif e==1:
        if u==1:
            rows,i,w = common.literal(E1,4,3,charge)
        else:
            rows,i,w = common.closed(*common.seeded(u,0,charge),(("L3",0,0),),charge)
    else:
        mid = tuple((tag,h,x+3,y+3) for tag,h,x,y in MIDPOINTS[e])
        rows,i,w = common.literal((*bank.PREFIX,*mid),e+3,e+2,charge)
        for _ in range((u-1)//4):
            rows,i,w = common.closed(rows,i,w,common.COMMON4,charge)
    core.verify(rows,i,w,charge,shared=True)
    require(Counter(h for h,*_ in rows)==demand(u,e,(1,1,1),1),"exact unit-right mixed quotas")
    return rows,i,w


def terminal333(old,i,w,charge):
    core.verify(old,i,w,charge,shared=True)
    f = len(old)
    counts = Counter(h for h,*_ in old)
    require(all(counts[h]==1 for h in RIGHT),"terminal block needs unit rights")
    require(sorted(x for _,x,y in END333)==sorted(y for _,x,y in END333)==list(range(6)),
            "terminal width-six permutations")
    result = [(h,x+6*(x>=i),y+6*(y>=w),e) for h,x,y,e in old]
    for h,x,y in END333:
        require(x+y==5 if h=="H4" else w-i+y-x==3-int(h[1:]),"terminal width-six equation")
        result.append((h,i+x,w+y,counts[h]))
        counts[h] += 1
    core.exact_rows(result,charge,True)
    require(len(result)==f+6 and all(counts[h]==3 for h in RIGHT),"exact terminal width-six quotas")
    return result


def closed_projection(rows,projected,charge):
    """Exact closed-prefix augmentation without requiring a skew."""
    f,g = len(rows),len(projected)
    core.exact_rows(rows,charge,True)
    require(sorted(x for h,x,y in projected)==sorted(y for h,x,y in projected)==list(range(g)),
            "exact projected resources")
    def shift(x):
        if x<3:
            return x
        return x+g if x<f-3 else x+2*g
    def prefix(x):
        return x<3 or x>=f-3
    require(all(prefix(x)==prefix(y) for h,x,y,e in rows),"actual closed three-column prefix")
    moved = [(h,shift(x),shift(y),e) for h,x,y,e in rows]
    counts = Counter(h for h,*_ in rows)
    for h,x,y in projected:
        high = h.startswith("H")
        k = int(h[1:])
        require(x+y==g-1-k if high else y-x==3-k,"projected closed equation")
        for upper in (False,True):
            weight_upper = upper ^ high
            moved.append((h,(f+g-3 if upper else 3)+x,(f+g-3 if weight_upper else 3)+y,counts[h]))
            counts[h] += 1
    core.exact_rows(moved,charge,True)
    return moved


def supply(u,e,right,t,charge):
    check_domain(u,e,t,right)
    rows,i,w = unit_right(u,e,charge)
    actual = demand(u,e,right,1)
    if right_order(right)==(3,3,3):
        grown = core.exterior(rows,i,w,t,charge)
        delta = (t-1)//2
        result = terminal333(grown,i+delta,w+delta,charge)
        cut = {"terminal_at":[i+delta,w+delta], "after_exterior":t}
    else:
        rows,i,w = core.reservoir(rows,i,w,actual,(),charge)
        result = core.exterior(rows,i,w,t,charge)
        cut = {"returning":[i+(t-1)//2,w+(t-1)//2]}
    require(Counter(h for h,*_ in result)==demand(u,e,right,t),"exact D265 final demands")
    return result,cut
