"""Exact g=5 returning seeds and independent skew-gap transports."""

from collections import Counter

from research.d253_size_six_cap.named import exact_rows


UNIT=(("L1",3,5),("L2",6,7),("L3",8,8),("L4",2,1),("L5",4,2),("L6",7,4),
      ("H2",0,6),("H3",5,0),("H4",1,3))
A=(("LL","L4",2,1),("LL","L1",1,3),("LL","L1",3,5),("LL","L5",4,2),
   ("LU","H2",0,2),("LU","H4",5,9),("LU","H4",6,10),
   ("UL","H3",3,0),("UL","H4",8,4),("UU","L2",2,1),("UU","L3",0,0),
   ("UU","L6",1,4),("UU","L5",4,6),("UU","L5",6,8),("UU","L1",5,3),
   ("UU","L1",7,5),("UU","L1",9,7))

B=(("LL","L4",2,1),("LU","H2",0,2),("LU","H4",1,5),
   *(("LU","H3",x,x+3) for x in range(3,7)),
   *(("LU","H4",x,x+4) for x in range(7,11)),
   ("UL","H2",2,0),("UL","H2",4,2),("UL","H3",6,3),
   *(("UL","H4",x,x-4) for x in range(8,14)),
   ("UU","L3",0,0),("UU","L1",3,1),("UU","L2",5,4),("UU","L5",1,3),("UU","L6",7,10))

LOW_ROLES=("L1","L2","L3","L5","L6")
SHIFT_TO_HOST={int(h[1:])-4:h for h in LOW_ROLES}
CYCLES=((2,1),(3,1),(3,2),(4,1),(4,2),(5,2))
G8=(("LL","L6",10,7),("LL","L1",7,9),("LL","L2",4,5),("LL","L5",5,3),("LL","L3",6,6),
    ("LU","H2",0,5),("LU","H3",1,3),("LU","H4",3,0),
    ("UL","H4",3,0),("UL","H2",1,4),("UL","H3",2,2),
    ("UU","L3",-1,-1),("UU","L2",0,1),("UU","L1",4,6),("UU","L6",5,2),("UU","L5",6,4))


def require(condition,message):
    if not condition:
        raise ValueError(message)


def decode(tagged):
    m=len(tagged)-1
    return [(h,m-x if tag[0]=="U" else x,m-y if tag[1]=="U" else y) for tag,h,x,y in tagged]


def with_indices(raw):
    counts=Counter()
    output=[]
    for h,x,y in raw:
        output.append((h,x,y,counts[h]))
        counts[h]+=1
    return output


def seed(case,charge):
    if case=="unit":
        rows,i=with_indices(UNIT),3
    elif case=="A":
        rows,i=with_indices(decode(A)),7
    elif case=="B":
        rows,i=with_indices(decode(B)),11
    else:
        raise ValueError("unknown literal g5 seed")
    verify(rows,i,i-1,charge,shared=True)
    return rows,i,i-1


def verify(rows,i,w,charge,*,shared=False):
    exact_rows(rows,charge,True)
    require(i>=3 and w==i-1 and i<len(rows) and
            all(((x>=i)==(y>=w))==h.startswith("L") for h,x,y,_ in rows),
            "exact g5 skew cut")
    require(not shared or i+w==len(rows)-4,"exact g5 shared sum")


def reservoir(rows,i,w,desired,cycles,charge):
    """Construct one specified guarded/packed increase. No search for a packing."""
    verify(rows,i,w,charge,shared=True)
    count=Counter(h for h,*_ in rows)
    additions={h:desired[h]-count[h] for h in (*LOW_ROLES,"H4")}
    require(set(count)==set(desired) and all(type(q) is int and q>0 and q%2 for q in desired.values())
            and all(additions[h]>=0 and additions[h]%2==0 for h in additions)
            and all(desired[h]==count[h] for h in ("L4","H2","H3")),"exact reservoir target scope")
    remainder={int(h[1:])-4:additions[h]//2 for h in LOW_ROLES}
    d=additions["H4"]//2
    base=0
    assignments=[]
    for width,rotation in cycles:
        require((width,rotation) in CYCLES,"registered packed permutation")
        for f in range(width):
            e=(f+rotation)%width
            remainder[e-f]-=1
            assignments.append((base+e,base+f))
        base+=width
    require(min(remainder.values())>=0,"packed permutation overdraw")
    rs=sorted(r for r,count in remainder.items() for _ in range(count))
    c,p=max(0,-min(rs,default=0)),max(0,max(rs,default=0))
    require(d>=c+p,"exact sorted reservoir guard")
    assignments.extend((base+c+j+r,base+c+j) for j,r in enumerate(rs))
    n=base+len(rs)+d
    require(all(0<=e<n and 0<=f<n for e,f in assignments) and
            len({e for e,_ in assignments})==len(assignments)==len({f for _,f in assignments}),
            "disjoint admissible reservoir exchanges")
    length=2*n
    shifted=[(h,x+length*(x>=i),y+length*(y>=w),idx) for h,x,y,idx in rows]
    hosts=["H4"]*length
    weights=list(range(length-1,-1,-1))
    for e,f in assignments:
        mate=length-1-f
        hosts[e]=hosts[mate]=SHIFT_TO_HOST[e-f]
        weights[e],weights[mate]=weights[mate],weights[e]
    for x,(h,y) in enumerate(zip(hosts,weights,strict=True)):
        shifted.append((h,i+x,w+y,count[h]))
        count[h]+=1
    verify(shifted,i+n,w+n,charge,shared=True)
    require(count==desired,"exact g5 reservoir multiplicities")
    return shifted,i+n,w+n


def exterior(rows,i,w,t,charge):
    verify(rows,i,w,charge)
    old=sum(h=="L4" for h,*_ in rows)
    delta=t-old
    require(delta>=0 and delta%2==0,"exact positive odd exterior increase")
    out=[(h,x+delta*(x>=i),y+delta*(y>=w),k) for h,x,y,k in rows]
    out.extend(("L4",i+j,w+j,old+j) for j in range(delta))
    verify(out,i+delta//2,w+delta//2,charge,shared=i+w==len(rows)-4)
    return out


def neutral_small(old,charge):
    f=len(old)
    exact_rows(old,charge,True)
    require({(tag[0],x) for tag,_,x,_ in G8}==
            {("L",x) for x in (0,1,3,4,5,6,7,10)}|{("U",x) for x in range(-1,7)}
            and {(tag[1],y) for tag,_,_,y in G8}==
            {("L",y) for y in (0,2,3,4,5,6,7,9)}|{("U",y) for y in range(-1,7)},
            "exact g5 relocation shell palettes")
    rows=[]
    counts=Counter(h for h,*_ in old)
    required=counts+Counter({h:2 for h in counts if h!="L4"})
    for h,x,y,e in old:
        if (h,e)==("L4",0):
            rows.append((h,2,1,e))
        elif (h,e)==("L3",0):
            rows.append((h,f+15,f+15,e))
        else:
            rows.append((h,x+8,y+8,e))
    for tag,h,x,y in G8:
        k=int(h[1:])
        require((tag[0]!=tag[1] and x+y==7-k) if h.startswith("H") else
                (tag[0]==tag[1] and y-x==3-k),"exact g5 relocation shell equations")
        rows.append((h,x+(f+8)*(tag[0]=="U"),y+(f+8)*(tag[1]=="U"),counts[h]))
        counts[h]+=1
        charge(8)
    exact_rows(rows,charge,True)
    require(counts==required,"grow exactly eight interiors")
    return rows
