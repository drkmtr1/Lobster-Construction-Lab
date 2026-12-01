"""Exact D279 source rosters and anchored cut verification."""

from collections import Counter


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


LOW={
    "standard":("L1","L2","L3","L4","L5","L6","L7"),
    "alternate":("L1","L2","L3","L4","L5","L6","L8"),
}
HIGH={
    "standard":("H1","H3","H4","H5"),
    "alternate":("H1","H2","H4","H5"),
}
MARK={"standard":(3,2),"alternate":(2,1)}
UNIT={
    "standard":(("L3",10,10),("L4",2,1),("L6",3,0),("H3",5,2),("H1",4,5),
                ("H4",0,6),("H5",1,4),("L1",6,8),("L2",8,9),("L5",9,7),("L7",7,3)),
    "alternate":(("L1",4,6),("L2",7,8),("L3",10,10),("L4",2,1),("L5",5,3),("L6",8,5),
                 ("L8",9,4),("H1",0,9),("H2",1,7),("H4",6,0),("H5",3,2)),
}
SK={ "standard":(5,3), "alternate":(4,2) }


def counts(rows):
    return Counter(h for h,*_ in rows)


def demands(arm,t,raised):
    q=dict.fromkeys((*LOW[arm],*HIGH[arm]),1)
    q["L5"]=t
    if raised:
        require(raised in HIGH[arm],"registered raised host")
        q[raised]=3
    return q


def cut_state(F,cut):
    i,w=cut
    return w-i,i+w-F


def signs(rows,cut):
    i,w=cut
    f=len(rows)
    return 3<=i<f and 2<=w<f and all(((x>=i)==(y>=w))==(h[0]=="L") for h,x,y,_ in rows)


def check(rows,cut,charge,*,pins=True):
    f=len(rows)
    charge(8*f)
    require(all(type(x) is type(y) is type(j) is int for _,x,y,j in rows)
            and sorted(x for _,x,_,_ in rows)==sorted(y for _,_,y,_ in rows)==list(range(f)),
            "both raw resource permutations")
    require(all(y-x==3-int(h[1:]) if h[0]=="L" else x+y==f-1-int(h[1:]) for h,x,y,e in rows),
            "exact normalized row equation")
    require({(h,j) for h,x,y,j in rows}=={(h,j) for h,q in counts(rows).items() for j in range(q)},
            "exact same-parent terminal indices")
    if pins:
        require({("L4",2,1,0),("L3",f-1,f-1,0)}<=set(rows),"two designated source indices")
    require(signs(rows,cut),"actual skew signs and bounds")
    return cut_state(f,cut)


def insert(rows,cut,host,g,j,charge,*,pins=True,new_host=False):
    D,A=check(rows,cut,charge,pins=pins)
    i,w=cut
    c=counts(rows)
    low=host.startswith("L")
    k=int(host[1:])
    require((host in c or new_host) and type(g) is type(j) is int and 0<=j<=g
            and (D==3-k if low else A==-k),"legal axis, gap width and chosen cut")
    out=[(h,x+g*(x>=i),y+g*(y>=w),e) for h,x,y,e in rows]
    out.extend((host,i+x,w+(x if low else g-1-x),c[host]+x) for x in range(g))
    new=(i+j,w+(j if low else g-j))
    require(check(out,new,charge,pins=pins)==((D,A+2*j-g) if low else (D+g-2*j,A)),
            "exact two-axis change")
    require(counts(out)==c+Counter({host:g}),"exact gap indices and quota")
    return out,new


def indexed(raw):
    next_index=Counter()
    out=[]
    for h,x,y in raw:
        out.append((h,x,y,next_index[h]))
        next_index[h]+=1
    return out


def registered(q,arm):
    f=sum(q.values())
    h=sum(q[b] for b in HIGH[arm])
    x=MARK[arm][0]
    result=[]
    for i in range(3,f):
        for w in range(2,f):
            D,A=cut_state(f,(i,w))
            if 0<=D<=h and (D-h)%2==0 and (A>=0 or f"H{-A}" in HIGH[arm] or D in range(7-x,11-x)):
                result.append((i,w))
    return result
