"""Literal and repeatable D258 core suppliers. No search."""

from collections import Counter

from research.d253_size_six_cap.named import exact_rows
from research.d255_side_selective import core
from research.d256_size_seven_cap import audit


G10=(("L1",4,6),("L2",7,8),("L3",9,9),("L4",2,1),("L6",8,5),("L7",6,2),
     ("H1",1,7),("H3",3,3),("H4",5,0),("H5",0,4))

D254={
    8:(("LL","L4",10,9),("LL","L4",6,5),("LL","L4",7,6),("LL","L1",5,7),
       ("LU","H4",4,-1),("LU","H4",1,2),("LU","H4",3,0),("LU","H1",0,6),
       ("UL","H4",0,3),("UL","H1",6,0),("UL","H1",2,4),("UL","H1",4,2),
       ("UU","L4",5,4),("UU","L1",-1,1),("UU","L1",1,3),("UU","L1",3,5)),
    12:(("LL","L4",14,13),("LL","L4",10,9),("LL","L4",11,10),("LL","L4",4,3),("LL","L4",6,5),("LL","L1",9,11),
        ("LU","H4",8,-1),("LU","H4",7,0),("LU","H4",0,7),("LU","H4",1,6),("LU","H4",3,4),("LU","H1",5,5),
        ("UL","H1",10,0),("UL","H1",6,4),("UL","H1",4,6),("UL","H1",3,7),("UL","H1",2,8),("UL","H4",5,2),
        ("UU","L4",9,8),("UU","L1",-1,1),("UU","L1",0,2),("UU","L1",1,3),("UU","L1",7,9),("UU","L1",8,10)),
}

PREFIX=(("LL","L4",2,1),("UU","L3",0,0),("LU","H4",0,4),("UL","H1",1,0),
        ("LL","L1",1,3),("LL","L2",3,4),("LL","L5",4,2),("UU","L2",2,1),
        ("UU","L2",3,2),("UU","L2",4,3))
TRIPLE=(("LL","L2",0,1),("LL","L2",1,2),("LL","L5",2,0),
        ("UU","L2",1,0),("UU","L2",2,1),("UU","L5",0,2))


def decoded(rows,total):
    maximum=total-1
    return [(h,maximum-x if tag[0]=="U" else x,maximum-y if tag[1]=="U" else y) for tag,h,x,y in rows]


def cut(rows,i,w):
    audit.require(w==i-2 and all(((x>=i)==(y>=w))==h.startswith("L") for h,x,y,*_ in rows),
                  "exact returning skew cut")


def expand_exterior(rows,i,w,delta):
    cut(rows,i,w)
    audit.require(type(delta) is int and delta%2==0 and delta>=0,"exact odd exterior increase")
    return [(h,x+delta*(x>=i),y+delta*(y>=w)) for h,x,y in rows]+[
        ("L5",i+x,w+x) for x in range(delta)]


def calibrated(q):
    """Exact D250 section 4 pair-three seeds in skew-reflected lanes."""
    audit.require(q in (5,7),"exact calibrated left quota")
    i=(q+11)//2
    common=[("LL","L4",2,1),("LL","L3",0,0),("LL","L2",1,2),("LL","L2",3,4),
            ("LU","H1",i-3,i-2),("LU","H3",i-4,i-1),("LU","H3",i-2,i+1),("LU","H5",i-1,i+4),
            ("UU","L3",0,0),("UU","L3",i+2,i+2),("UL","H4",7,3),("UL","H3",i,i-3),
            ("UU","L5",i+1,i+3),("UU","L2",2,1),("UU","L2",3,2)]
    if q==5:
        common.extend((("UU","L1",5,3),("UU","L2",6,5),("UU","L6",1,4),("UU","L7",4,8)))
    else:
        common.extend((("LL","L2",4,5),("UU","L1",8,6),("UU","L2",4,3),("UU","L2",5,4),
                       ("UU","L6",6,9),("UU","L7",1,5)))
    return common,i


def small(q,p,r,t,charge):
    """Independent odd P,Q >= 3 at L3,H3, for L2=5 or 7 and unit right singles."""
    source,i=calibrated(q)
    exact_rows(core.index(decoded(source,2*i+3)),charge,True)
    audit.require(min(p,r)>=3 and p%2==r%2==1,"positive calibrated pair thresholds")
    a,b=(p-3)//2,(r-3)//2
    d=a+b
    relocations={("UU","L5",i+1,i+3),("LU","H5",i-1,i+4)}
    audit.require(relocations<=set(source),"D250 literal boundary pair")
    tagged=[(tag,h,x+d*((tag,h,x,y) in relocations),y+d*((tag,h,x,y) in relocations))
            for tag,h,x,y in source if h not in {"L3","H3"}]
    tagged.extend((("LL","L3",0,0),("UU","L3",0,0),("UU","L3",i+d+2,i+d+2),
                   ("LU","H3",i-4,i-1),("LU","H3",i+d-2,i+d+1),("UL","H3",i,i-3)))
    for step,x in enumerate(range(i-2,i+d-2)):
        if step<b:
            tagged.extend((("LU","H3",x,x+3),("UL","H3",x+3,x)))
        else:
            tagged.extend((("LL","L3",x,x),("UU","L3",x+3,x+3)))
    new_i=i+d
    total=2*new_i+3
    audit.require(sorted((tag[0],x) for tag,_,x,_ in tagged)==
                  [(a,x) for a,end in (("L",new_i),("U",new_i+3)) for x in range(end)]
                  and sorted((tag[1],y) for tag,_,_,y in tagged)==
                  [(a,y) for a,end in (("L",new_i-2),("U",new_i+5)) for y in range(end)],
                  "exact calibrated residual palettes")
    raw=decoded(tagged,total)
    indexed=core.index(raw)
    exact_rows(indexed,charge,True)
    shifted=expand_exterior(raw,new_i,new_i-2,t-1)
    exterior_index=next(e for h,_,_,e in indexed if h=="L5")+1
    result=[(h,x+(t-1)*(x>=new_i),y+(t-1)*(y>=new_i-2),e) for h,x,y,e in indexed]
    result.extend((h,x,y,exterior_index+i) for i,(h,x,y) in enumerate(shifted[total:]))
    return result,(new_i,new_i-2)


def fill(rows,width):
    used={x for _,x,_ in rows}
    return list(rows)+[("L2",x,x+1) for x in range(width) if x not in used]


def middle(q,t):
    """D246/D247, with H5 fixed at one."""
    if q==9:
        axis=fill((("L6",3,0),("L7",8,4),("H3",2,3),("H5",1,2)),9)
        return expand_exterior(axis,4,2,t-1),0
    q0=11 if q%4==3 else 13
    repeat=(q-q0)//4
    audit.require(repeat>=0 and t>=1 and t%2==1,"exact D247 midpoint domain")
    if t>=3+2*repeat:
        if q0==11:
            seed=fill((("H3",2,7),("H5",4,3),("L6",3,0),("L7",12,8),("L5",6,4),("L5",7,5)),13)
            i,w=5,3
        else:
            seed=fill((("L6",3,0),("H5",4,5),("H3",5,6),("L7",14,10),("L5",6,4),("L5",9,7)),15)
            i,w=6,4
        return expand_exterior(seed,i,w,t-2*repeat-3),repeat
    axis=q-2*(t-1)
    if axis==11:
        rows=(("L6",3,0),("L7",10,6),("H3",5,2),("H5",1,4))
    else:
        z=(axis-1)//2
        rows=(("L7",axis-1,axis-5),("H5",axis-6,0),("L6",z,z-3),("H3",z-4,z+1))
    return fill(rows,axis),(t-1)//2


def closed_band(p,r):
    a,b=(p-1)//2,(r-1)//2
    width=a+b
    audit.require(a>=3 or b==0,"closed block crossing range")
    rows=[]
    for x in range(width):
        rows.append(("LU","H3",x,x+3) if x<b else ("LL","L3",x,x))
        rows.append(("UL","H3",x,x-3) if 3<=x<b+3 else ("UU","L3",x,x))
    return rows,width


def large(q,p,r,t,charge):
    central,repeat=middle(q,t)
    band,width=closed_band(p,r)
    tagged=list(PREFIX)
    start=5
    for part,span in [(TRIPLE,3)]*repeat+[(band,width)]:
        tagged.extend((tag,h,x+start,y+start) for tag,h,x,y in part)
        start+=span
    total=2*start+len(central)
    rows=core.index(decoded(tagged,total)+[(h,x+start,y+start) for h,x,y in central])
    exact_rows(rows,charge,True)
    return rows


def neutral(rows,repetitions,charge):
    for _ in range(repetitions):
        total=len(rows)
        # Reassign only old designated indices at their same parents.
        counts=Counter(h for h,*_ in rows)
        result=[(h,x+10,y+10,counts[h] if (h,e) in {("L3",0),("L4",0)} else e)
                for h,x,y,e in rows]
        for h,x,y in G10:
            high=h.startswith("H")
            for tag in (0,1):
                i=x+tag*(total+10)
                w=y+(tag^high)*(total+10)
                if (h,tag) in {("L4",0),("L3",1)}:
                    index=0
                else:
                    if h in {"L3","L4"}:
                        counts[h]+=1
                        index=counts[h]
                    else:
                        index=counts[h]
                        counts[h]+=1
                result.append((h,i,w,index))
        rows=result
        exact_rows(rows,charge,True)
    return rows


def supply(entry,charge):
    """Instantiate the frozen roster; theorem-wide unit-free supply is D248."""
    u,v=entry["u"],entry["v"]
    r=v-u+1
    stage=entry["selection"]["stage"]
    actual=entry["core_quotas"]
    q,h5,l6,l7=(actual[h]-u+1 for h in ("L2","H5","L6","L7"))
    t=actual["L5"]
    if stage==5:
        if r in (5,7):
            rows,_=small(r,r,r,t,charge)
        else:
            rows=large(r,r,r,t,charge)
    else:
        if (h5,l6,l7)==(1,1,1) and q!=1:
            audit.require(stage in (1,2),"nine-corner guard is required")
            if q>=9:
                rows=large(q,1,1,t,charge)
            else:
                from research.d256_size_seven_cap.named import quota_core
                rows=quota_core(q,t)
        else:
            rows=core.nine_corner(q,h5,l6,l7,t)
        if stage in (3,4):
            rows=core.corners(rows,r,r)
        elif stage==2:
            units=(r-1)//2
            widths=[12]*(units%2)+[8]*((units-3*(units%2))//2)
            for width in widths:
                rows=core.relocate(rows,D254[width],width)
        elif sum(entry["selection"]["core_raised_pairs"])==3:
            for _ in range((r-1)//2):
                rows=core.relocate(rows,core.ALL_SHELL,6)
    rows=neutral(rows,(u-1)//2,charge)
    exact_rows(rows,charge,True)
    audit.require(Counter(h for h,*_ in rows)==Counter(actual),"exact physical core quota")
    audit.require(all(sorted(e for host,_,_,e in rows if host==h)==list(range(count))
                      for h,count in actual.items()),"exact old-core terminal index sets")
    return rows
