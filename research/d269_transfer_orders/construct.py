"""Exact interval transfers and independently supplied named ordinary operands."""

from itertools import chain

from research.d259_small_return.core import require
from research.d268_parity_skeleton.construct import branch_names, height, quota


def slots(h, x, y, left_pairs):
    forced = {x, 2*x, y, 2*y}
    require(len(forced)==4 and min(forced)>0 and max(forced)<=h,"lawful distinct paired marks")
    free=set(range(1,h+1))-forced
    left=set(left_pairs)
    require(left<=free and len(left)==len(left_pairs),"actual whole free pairs")
    return (
        (f"L{x}",),
        (f"H{x}",f"H{2*x}",*(f"{s}{k}" for k in sorted(left) for s in "LH")),
        (f"L{y}",f"L{2*y}",f"L{h+1}",*(f"{s}{k}" for k in sorted(free-left) for s in "LH")),
        (f"H{y}",),
    )


def names(profile, spec):
    h=height(profile)
    require(len(profile[1])>=2 and len(profile[2])>=3 and len(profile[1])%2==0
            and len(profile[2])%2==1,"exact registered original")
    sides=slots(h,*spec["mark"],spec["left"])
    require(tuple(map(len,sides))==tuple(map(len,profile)),"actual named pair capacities")
    return {role:f"b:{i}:{j}" for i,s in enumerate(sides) for j,role in enumerate(s)}


def interleave(low, high):
    return [r for a,b in zip(low,high) for r in (f"L{a}",f"H{b}")]+[f"L{low[-1]}"]


def suffix_plan(h,split_offset):
    lows=[k for k in range(1,h+2) if k!=4]
    highs=[k for k in range(1,h+1) if k!=6]
    order=interleave(lows,highs)
    label=split_offset
    return order,order.index(label) if label else len(order)


def cut(interval, below, above):
    lo,hi=interval
    require(below>=0 and above>=0 and below+above<=hi-lo,"exact nonempty continuation")
    kept=(*range(lo,lo+below),*range(hi-above+1,hi+1))
    return (lo+below,hi-above),kept


def value(role,m):
    k=int(role[1:])
    return k if role[0]=="L" else m-k


def labels_from(profile,spec,leaves):
    h=height(profile)
    m=2*h+2+sum(map(sum,profile))
    x,y=spec["mark"]
    assigned=names(profile,spec)
    require(leaves.keys()==assigned.keys(),"exact all active hosts")
    labels={"s:0":2*x,"s:1":0,"s:2":m,"s:3":m-2*y}
    for role,branch in assigned.items():
        labels[branch]=value(role,m)
        require(len(leaves[role])==quota(profile,branch),"exact actual quota")
        for j,k in enumerate(sorted(leaves[role])):
            labels[f"l:{branch[2:]}:{j}"]=k
    return labels


def transfer(profile,spec,charge):
    h=height(profile)
    F=sum(map(sum,profile))
    m=2*h+2+F
    ports=names(profile,spec)
    order=spec["order"]
    switch=spec["switch"]
    require(len(order)==len(ports) and set(order)==ports.keys() and order[0]=="L1"
            and all(r[0]=="LH"[i%2] for i,r in enumerate(order)),"once-only exact alternating order")
    demands=[quota(profile,ports[r]) for r in order]
    require(0<=switch<=len(order) and all(q%2==0 for q in demands[switch:]),"even suffix and final retention")
    active=[(h+2,m-h-1)]
    cross=m+1
    leaves={}
    trace=[]
    for index,(role,q) in enumerate(zip(order,demands,strict=True)):
        if index==switch:
            lo,hi=active[0]
            require((hi-lo+1)%2==0,"even splitting length")
            mid=(lo+hi+1)//2
            active=[(lo,mid-1),(mid,hi)]
        old=active.copy()
        if index==len(order)-1:
            leaves[role]=tuple(chain.from_iterable(range(a,b+1) for a,b in active))
            trace.append({"host":role,"old":old,"kept":leaves[role],"new":[],"jump":None})
            break
        nxt=value(role,m)+value(order[index+1],m)
        jump=nxt-cross
        if len(active)==1:
            require(q>=abs(jump) and (q+jump)%2==0,"single interval end counts")
            nw,keep=cut(active[0],(q+jump)//2,(q-jump)//2)
            active=[nw]
        else:
            a=q//2
            require(q%2==0 and a>=abs(jump),"equal reflected trims")
            lam,nu=max(0,jump),a+min(0,jump)
            first,k1=cut(active[0],lam,a-lam)
            second,k2=cut(active[1],nu,a-nu)
            active=[first,second]
            keep=(*k1,*k2)
        require(active[0][0]+active[-1][1]==active[0][1]+active[-1][0]==nxt,
                "actual moving reflection")
        leaves[role]=keep
        trace.append({"host":role,"old":old,"kept":keep,"new":active,"jump":jump})
        charge(q+1)
        cross=nxt
    return labels_from(profile,spec,leaves),{"transfers":trace}


def paired(hubs, branches, m, flipped, spine_ends_even):
    labels={}
    for side,(hub,numbers) in enumerate(zip(hubs,branches,strict=True),1):
        end=0 if side==1 else 3
        labels[f"s:{end}"]=2*hub if spine_ends_even else m-2*hub
        labels[f"s:{side}"]=m-labels[f"s:{end}"]
        for index,k in enumerate(numbers):
            name=f"b:{end}:0" if index==0 else f"b:{side}:{index-1}"
            even=(index==0)==spine_ends_even
            if k in flipped:
                even=not even
            lab=2*k if even else m-2*k
            labels[name]=lab
            labels[f"l:{name[2:]}:0"]=m-lab
    return labels


def ordinary(profile, kind):
    h=height(profile)
    if kind=="A1":
        m=61
        odd=[(19,7),(18,1),(17,6),(15,5),(9,27),(10,29),(11,26),(12,21)]
        other=[(9,30),(10,28),(11,25),(12,22),(17,20),(18,23),(19,24)]
        right=[4,*(y for _,y in odd+other)]
        labels=paired((16,0),([13,2,3,8,14],right),m,{14},True)
        labels["l:0:0:1"]=30
        for j,(i,_) in enumerate(odd+other):
            labels[f"l:2:{j}:1"]=m-2*i if j<len(odd) else 2*i
        trace={"hubs":[16,0],"omitted":sorted(i for i,_ in odd),"odd_labeled_extras":odd,
               "even_labeled_extras":other,"flipped":14}
    elif kind=="A2":
        m=4*h+5
        require(h>=10 and h!=12 and len(profile[2])==3,"distinct A2 paired seed")
        right=[1,9,h-3,h+5]
        left=[h+3,*sorted(set(range(2*h+3))-set(right)-{0,h+6,3,h,h+3})]
        labels=paired((0,h+6),(left,right),m,{6},True)
        labels.update({"l:0:0:1":6,"l:2:0:1":m-6,"l:2:1:1":m-2*h,"l:2:2:1":2*h})
        trace={"hubs":[0,h+6],"omitted":[3,h],"flipped":6}
    else:
        require(kind=="B1" and h>=10 and h%2==0 and len(profile[1])==2,"B1 matched ray")
        m=4*h+3
        q=(3*h+2)//2
        r=(h+2)//2
        c=h//2+2
        right=[c,*sorted(set(range(2,2*h+1))-{q,r,h+1,c})]
        labels=paired((2*h+1,1),([r,0,h+1],right),m,{h},False)
        labels["l:1:1:1"]=2*q
        labels["l:3:0:1"]=m-2*q
        for i in range(1,profile[1][0]):
            labels[f"l:1:0:{i}"]=m+i
        trace={"hubs":[2*h+1,1],"omitted":[q],"flipped":h}
    return labels,trace
