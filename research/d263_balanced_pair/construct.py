"""Exact balanced gap allocations for the two accepted shared skew banks."""

from collections import Counter

from research.d259_small_return import core
from research.d260_h2_bank import bank
from research.d261_exceptional_basis import basis
from research.d262_common_seven.construct import BLOCK, supplied


require = core.require
TWO = (1,0)
FOUR_TWO = (2,3,0,1)
FOUR_ONE = (1,2,3,0)


def gap(old, cut, goal, high, blocks, charge):
    counts = basis.width_check(old, charge)
    lows = {h:r for r,h in core.SHIFT_TO_HOST.items()}
    i,w = cut
    core.verify(old,i,w,charge)
    require(high in {"H2","H4"} and i+w == len(old)-int(high[1:]), "exact shared reservoir")
    changes = set(lows) | {high}
    require(goal.keys()==counts.keys() and all(type(q) is int and q>0 and q%2 for q in goal.values())
            and all(goal[h]>=counts[h] for h in changes)
            and all(goal[h]==counts[h] for h in counts.keys()-changes), "exact reservoir goal roles")
    requested = Counter({r:(goal[h]-counts[h])//2 for h,r in lows.items()})
    reserve = (goal[high]-counts[high])//2
    n = sum(requested.values())+reserve
    converted = []
    base = 0
    for block in blocks:
        require(block in (TWO,FOUR_TWO,FOUR_ONE,BLOCK), "registered exact permutation block")
        for f,e in enumerate(block):
            requested[e-f] -= 1
            converted.append((base+e,base+f))
        base += len(block)
    require(min(requested.values())>=0, "balanced block overdraw")
    shifts = [r for r in sorted(requested) for _ in range(requested[r])]
    c,p = max(0,-min(shifts,default=0)),max(0,max(shifts,default=0))
    require(reserve>=c+p, "insufficient sorted reserve")
    converted.extend((base+c+j+r,base+c+j) for j,r in enumerate(shifts))
    require(len({e for e,_ in converted})==len({f for _,f in converted})==len(converted)
            and all(0<=e<n and 0<=f<n for e,f in converted), "exact disjoint gap pairs")
    g = 2*n
    rows = [(h,x+g*(x>=i),y+g*(y>=w),k) for h,x,y,k in old]
    hosts = [high]*g
    weights = list(range(g-1,-1,-1))
    for e,f in converted:
        mate = g-1-f
        hosts[e] = hosts[mate] = core.SHIFT_TO_HOST[e-f]
        weights[e],weights[mate] = weights[mate],weights[e]
    for x,(h,y) in enumerate(zip(hosts,weights,strict=True)):
        rows.append((h,i+x,w+y,counts[h]))
        counts[h] += 1
    renewed = i+n,w+n
    core.verify(rows,*renewed,charge)
    require(sum(renewed)==len(rows)-int(high[1:]) and counts==goal, "exact renewed shared skew and demand")
    charge(10*len(rows))
    return rows,renewed,{"blocks":blocks,"matching":converted,"remaining":shifts,"reserve":reserve}


def balanced(goal, charge):
    u = goal["H2"]
    q,x,y,v,t = (goal[h] for h in ("L1","L2","L3","H4","L4"))
    require(goal["H3"]==u and goal["L6"]==x and goal["L5"]==y and min(q,x,y)>=u and v>=u+6,
            "balanced pair domain")
    a,b = (x-u)//2,(y-u)//2
    mixed = a%2
    require(not mixed or b>=1, "mixed block requires a unit of both balances")
    blocks = [BLOCK]*mixed+[FOUR_TWO]*((a-mixed)//2)+[TWO]*(b-mixed)
    old,i,w = core.seed("unit",charge)
    normalized = {h:value-u+1 for h,value in goal.items()} | {"L4":1}
    banked,cut,log = gap(old,(i,w),normalized,"H4",blocks,charge)
    exterior = core.exterior(banked,*cut,t,charge)
    rows = exterior
    common = []
    for _ in range((u-1)//2):
        rows = core.neutral_small(rows,charge)
        common.append(rows)
    require(basis.width_check(rows,charge)==goal, "exact balanced final demands")
    return rows,{"source":old,"source_cut":[i,w],"banked":banked,"cut":cut,
                 "exterior":exterior,"common":common}|log


def holes(goal, dense, charge):
    b,d,a = (goal["H3"]-1)//2,(goal["H4"]-1)//2,(goal["L3"]-3)//2
    old,cut = bank.assemble(4+b+2*d,a,b,d,"holes",charge)
    if dense:
        require(goal["L2"]==goal["L6"]==9 and goal["L5"] in (7,13), "dense fixture shape")
        blocks = [FOUR_TWO]*2+[FOUR_ONE]*((goal["L5"]-1)//6)
    else:
        blocks = []
    banked,renewed,log = gap(old,cut,goal|{"L4":1},"H2",blocks,charge)
    rows = core.exterior(banked,*renewed,goal["L4"],charge)
    require(basis.width_check(rows,charge)==goal, "exact high-hole final demands")
    return rows,{"source":old,"source_cut":cut,"banked":banked,"cut":renewed,"exterior":rows,"common":[]}|log


def build(entry, charge):
    goal = entry["demands"]
    method = entry["method"]
    if method == "balance":
        return balanced(goal,charge)
    if method in ("dense","holes"):
        return holes(goal,method=="dense",charge)
    require(method=="common", "registered fixed core supplier")
    cols = [goal[h] for h in ("L2","L3","L5","L6","H2","H3","H4")]
    require(len(set(cols))==1, "common seven exact demands")
    return supplied(goal["L1"],goal["L4"],cols[0],charge)
