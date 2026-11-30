"""The duplicate-palette joins used by the D259 fixed roster."""

from collections import Counter

from research.d244_terminal_cap.model import palettes
from research.d253_size_six_cap import named
from .core import require


G9=(
    ("L1",12,14),("L2",11,12),("L3",15,15),("L4",2,1),
    ("L5",13,11),("L6",10,7),("L7",9,5),("L9",14,8),("L10",7,0),
    ("H1",1,13),("H2",3,10),("H3",6,6),("H4",8,3),("H6",0,9),("H7",4,4),("H8",5,2))


def reflected(rows,n):
    m=2*n-4
    return [(h,tag,m-x if tag[0]=="U" else x,m-y if tag[1]=="U" else y) for h,tag,x,y in rows]


def raw_packet(kind):
    if kind==1:
        return list(named.P1),4
    if kind==3:
        return list(named.P3),12
    require(kind=="mixed","registered fixed returning packet")
    old=reflected(named.P3,12)
    rows=[(h,tag,x+(x>=5),y+(x>=5)) for h,tag,x,y in old]
    rows.extend(("L3",tag,5,5) for tag in ("LL","UU"))
    return reflected(rows,13),13


def raw_cap(q):
    if q==1:
        return list(named.P1),4
    require(type(q) is int and q>=5 and q%2,"fixed isolated cap H3 quota")
    n=(q+7)//2
    reflecting=[("L1","UU",1,-1),("L2","UU",-1,-2),("L3","UU",-3,-3),
                ("L7","UU",-2,2),("L8","UU",n-4,n+1),("L4","LL",2,1),
                ("H1","LU",n+2,n),("H2","LU",4,3),("H4","LU",3,4)]
    used={("LU".index(tag[0]),x) for _,tag,x,_ in reflecting}
    inputs,_=palettes(n)
    reflecting.extend(("H3",("LU","UL")[tag],x,x) for tag,x in inputs if (tag,x) not in used)
    return reflected(reflecting,n),n


def checked_packet(rows,n,returns,charge):
    expected_i={("L",x) for x in (*range(n),n+2)}|{("U",x) for x in range(n-1,2*n)}
    expected_w={("L",y) for y in (*range(n-4),n-3)}|{("U",y) for y in range(n-5,2*n)}
    require(len(rows)==2*n+2 and {(tag[0],x) for _,tag,x,_ in rows}==expected_i and
            {(tag[1],y) for _,tag,_,y in rows}==expected_w,"exact tagged width-four palettes")
    counts=Counter(h for h,*_ in rows)
    require(set(counts)=={"L1","L2","L3","L4","H1","H2","H3","H4","L7","L8"}
            and counts["L7"]==counts["L8"]==1 and all(q%2 for q in counts.values()),
            "exact odd returning/cap roles")
    for h,tag,x,y in rows:
        k=int(h[1:])
        if h.startswith("L"):
            require(tag[0]==tag[1] and y-x==3-k,"exact tagged width-four low")
        else:
            require(tag[0]!=tag[1] and x+y==2*n-1-k,"exact tagged width-four high")
        charge(6)
    if returns:
        require(("L4","LL",2,1) in rows and ("L3","UU",2*n-1,2*n-1) in rows,
                "exact tagged width-four returns")
    return counts


def check_log(log,expected):
    require(len(log)==(2 if expected else 0) and
            {(h,e) for h,_,_,e in log}==({("L7",0),("L8",0)} if expected else set()),
            "exact width-four designated replacements")


def attach(old,tagged,n,returns,charge):
    counts=checked_packet(tagged,n,returns,charge)
    f=len(old)
    require(f>=9,"g5 minimum incoming width")
    named.exact_rows(old,charge,True)
    decoded=[(h,x+f*(tag[0]=="U"),y+f*(tag[1]=="U")) for h,tag,x,y in tagged]
    new,log=named.append_packet(old,decoded,n,4,returns)
    named.exact_rows(new,charge,returns)
    check_log(log,True)
    require(set(log)=={(h,x,y,0) for h,x,y in decoded if h in {"L7","L8"}},
            "literal designated replacement endpoints")
    certificate=set(new)
    carried={(named.shift(h,4),x+n,y+n-4,e) for h,x,y,e in old
             if (h,e) not in {("L3",0),("L4",0)}}
    require(carried<=certificate and set(log)<=certificate,"all literal width-four named rows carried")
    old_counts=Counter(named.shift(h,4) for h,*_ in old)
    for h in ("L7","L8"):
        del counts[h]
    require(Counter(h for h,*_ in new)==old_counts+counts,"exact width-four joined quotas")
    return new,log


def neutral(old,charge):
    width=16
    f=len(old)
    named.exact_rows(old,charge,True)
    require(sorted(x for _,x,_ in G9)==sorted(y for _,_,y in G9)==list(range(width)),
            "D243 g9 exact auxiliary permutations")
    counts=Counter(h for h,*_ in old)
    two={"L3","L4"}
    require({h for h,*_ in G9}==counts.keys()-{"L8"},"g9 neutral exterior role")
    moved=[(h,x+width,y+width,counts[h] if h in two and e==0 else e) for h,x,y,e in old]
    copies=[]
    for h,x,y in G9:
        k=int(h[1:])
        high=h.startswith("H")
        require(x+y==width-1-k if high else y-x==3-k,"D243 g9 exact auxiliary equation")
        for tag in (0,1):
            if (h,tag) in {("L3",1),("L4",0)}:
                e=0
            else:
                e=counts[h]+(1 if h in two else tag)
            copies.append((h,x+tag*(f+width),y+(tag^high)*(f+width),e))
        charge(8)
    rows=moved+copies
    named.exact_rows(rows,charge,True)
    require(Counter(h for h,*_ in rows)==counts+Counter({h:2 for h,*_ in G9}),
            "all 16 interior quotas and unchanged exterior")
    for host,count in Counter(h for h,*_ in rows).items():
        require(sorted(e for h,_,_,e in rows if h==host)==list(range(count)),
                "exact neutral same-parent terminal index sets")
    return rows
