"""Exact hand operands and finite compositions of proved marked transports."""
from itertools import product
from collections import Counter

from . import audit, model


UNIT="""LL L4 2 1; LU H1 4 0; LU H2 1 -2; LU H3 8 6; LU H4 0 -1; LU H5 5 5; LU H6 3 4;
UU L1 -3 -5; UU L2 -2 -3; UU L3 -4 -4; UU L5 -1 1; UU L6 0 3; UU L9 1 7; UU L10 -5 2"""
LEFT="""UU L5 -5 -3; UU L3 -4 -4; UU L1 -3 -5; UL H3 -2 0; UL H3 -1 1; LL L4 4 3;
UU L10 0 7; UU L2 1 0; UU L6 2 5; UU L9 3 9; LU H1 10 6; LU H3 0 -2; LU H3 1 -1;
LU H4 2 1; LU H5 3 3; LU H2 5 2; LU H3 6 4; LU H6 7 8"""
RIGHT="""LL L5 2 0; LL L5 3 1; LL L4 4 3; LU H1 0 -4; LU H4 1 0; LU H5 5 5; LU H3 6 4;
LU H6 7 8; LU H2 10 7; UU L9 -5 1; UU L5 -4 -2; UU L5 0 2; UU L5 1 3; UU L1 -3 -5;
UU L2 -2 -3; UU L3 -1 -1; UU L10 2 9; UU L6 3 6"""
ONE="""UU L3 -5 -5; UU L4 -4 -3; UU L1 -2 -4; UU L2 -1 -2; UU L10 0 7;
UU L5 1 3; UU L9 2 8; UL H2 -3 0; LL L6 5 2; LU H4 0 -1; LU H4 1 0;
LU H4 2 1; LU H6 3 4; LU H3 4 2; LU H5 6 6; LU H1 9 5"""
THREE="""LL L4 3 2; UL H3 -2 0; UU L5 -5 -3; UU L3 -4 -4; UU L1 -3 -5; UU L10 -1 6;
UU L2 0 -1; UU L6 1 4; UU L9 2 8; LU H1 9 5; LU H3 0 -2; LU H4 1 0; LU H5 2 2;
LU H2 4 1; LU H3 5 3; LU H6 6 7"""
ZERO="""UU L5 -5 -3; UU L3 -4 -4; UU L1 -3 -5; UU L4 -2 -1; UU L2 -1 -2;
LL L6 3 0; UL H4 1 2; UU L9 2 8; UU L10 0 7; LU H1 9 5; LU H2 4 1;
LU H3 6 4; LU H5 0 0; LU H6 1 2; LU H6 2 3; LU H6 5 6"""
ZERO_ALT="""UU L3 -5 -5; UU L5 -4 -2; UU L2 -3 -4; UU L4 -2 -1; UU L1 -1 -3;
LL L4 1 0; LL L4 4 3; UL H4 0 1; UU L10 1 8; UU L6 2 5; UU L9 3 9;
LU H5 0 0; LU H4 2 1; LU H4 3 2; LU H6 5 6; LU H3 6 4; LU H1 7 3; LU H2 10 7"""
TWO="""UU L5 -5 -3; UU L3 -4 -4; UU L1 -3 -5; UL H2 -2 1; UL H4 -1 0;
LU H3 0 -2; UU L2 0 -1; LL L6 6 3; UU L10 1 8; UU L4 2 3; UU L9 3 9;
LU H4 1 0; LU H4 2 1; LU H4 3 2; LU H4 5 4; LU H6 4 5; LU H5 7 7; LU H1 10 6"""
OPEN="""UL H1 -4 0; UL H2 -2 1; UU L3 -5 -5; UU L2 -3 -4; UU L1 -1 -3; LL L1 0 2;
UL H2 0 3; LU H2 1 -2; UL H1 1 5; LL L1 2 4; UL H1 2 6; UU L1 3 1; LU H1 3 -1;
UU L1 4 2; LU H1 4 0; UU L2 5 4; LU H3 5 3; UU L2 6 5; LU H5 6 6; UU L4 7 8;
LU H5 7 7; UU L6 8 11; LU H6 8 9; UU L6 9 12; LU H6 9 10; LL L6 10 7; UL H6 10 9;
LL L6 11 8; UL H6 11 10; UU L5 12 14; LU H6 12 13; LL L5 13 11; LL L5 14 12;
LL L5 15 13; LL L5 16 14; LL L4 17 16; UU L4 14 15; UU L6 16 19; UU L10 13 20;
UU L9 15 21; LU H5 18 18; LU H2 19 16; LU H2 20 17; LU H4 23 22"""
SHELL=(("L1",7,9),("L2",9,10),("L4",3,2),("L5",8,6),("L6",10,7),
       ("H1",6,3),("H2",0,8),("H3",2,5),("H4",5,1),("H5",1,4),("H6",4,0))


def rows(text):
    return tuple((h,int(tag[0]=="U"),int(x),int(tag[1]=="U"),int(y))
                 for tag,h,x,y in (piece.split() for piece in text.split(";")))


def quota(packet):
    return dict(Counter(h for h,*_ in packet))


def vector(q):
    return tuple(q[h] for h in model.INTERIOR)


def splice(packet,c,block,length):
    return (tuple(row for row in packet if row[2]<c)+tuple(block)
            +tuple((h,a,x+length,b,y+length) for h,a,x,b,y in packet if x>=c))


def loop(packet,h,c,charge):
    charge(len(packet)+2)
    return splice(packet,c,((h,a,c,*model.destination(h,a,c)) for a in (0,1)),1)


def grow_to(packet,target,charge):
    q=quota(packet)
    n,cuts=audit.verify(packet,q,charge,need=False)
    for host in model.INTERIOR:
        inc=target[host]-q[host]
        if inc<0 or inc%2:
            raise ValueError("invalid marked growth quota")
        s=model.offset(host)
        for _ in range(inc//2):
            c=cuts[s]
            audit.at_mark(packet,audit.coordinates(n)[1],n,c,s,charge)
            packet=loop(packet,host,c,charge)
            n+=1
            cuts={offset:x+(x>c) for offset,x in cuts.items()}
    return packet


def shell(packet,charge):
    # The fresh upper base 2n+11 reflects to 5.
    out=[(h,a,x+11,b,y+11) for h,a,x,b,y in packet]
    for h,x,y in SHELL:
        if h.startswith("L"):
            out.extend(((h,0,x,0,y),(h,1,5-x,1,5-y)))
        else:
            out.extend(((h,0,x,1,5-y),(h,1,5-x,0,y)))
    charge(len(out))
    return tuple(out)


def lifted(packet,q,charge):
    local={h:v+2*(h in model.INTERIOR and v==5) for h,v in q.items()}
    out=shell(grow_to(packet,local,charge),charge)
    adjusted={h:v+2*(h in model.INTERIOR) for h,v in local.items()}
    audit.verify(out,adjusted,charge,need=False)
    return out,adjusted


def lane_block(start,end,pair):
    tag=int(end<start)
    return tuple((h,tag ^ int(h.startswith("H")),x,tag,
                  x+(model.offset(h) if tag==0 else -model.offset(h)))
                 for x in range(abs(end-start)) for h in pair)


ADJ = {-2:(("L5","H6"),), -1:(("L4","H5"),), 0:(("L2","H5"),),
       1:(("L2","H3"),("L1","H4")), 2:(("L1","H2"),)}
WIDE = {frozenset((-3,-1)):("L6","H6"),frozenset((2,4)):("L1","H1")}
PULSE = {
    (-2,-3):rows("LL L5 0 -2; UU L6 0 3; LU H6 1 2; UU L6 1 4"),
    (-3,-2):rows("LL L6 0 -3; UL H6 0 -1; LL L6 1 -2; UU L5 1 3"),
    (3,4):rows("LU H2 0 -3; UL H1 0 4; LL L1 1 3; UL H1 1 5"),
    (4,3):rows("LU H1 0 -4; UU L1 0 -2; LU H1 1 -3; UL H2 1 4"),
    (0,2):rows("LL L2 0 1; UL H2 0 3; LL L4 1 0; UL H4 1 2"),
    (2,0):rows("LU H4 0 -1; UU L4 0 1; LU H2 1 -2; UU L2 1 0"),
}


def tour(packet,path,choices,c,charge):
    if path[0]!=path[-1]:
        raise ValueError("only closed tours splice")
    block=[]
    start=c
    for a,b in zip(path,path[1:]):
        key=frozenset((a,b))
        if (a,b) in PULSE:
            inserted=PULSE[a,b]
        elif key in WIDE:
            inserted=lane_block(a,b,WIDE[key])
        else:
            inserted=lane_block(a,b,choices[min(a,b)])
        block.extend((h,u,x+start,v,y+start) for h,u,x,v,y in inserted)
        start+=len(inserted)//2
    charge(len(packet)+len(block))
    return splice(packet,c,block,start-c)


HARD_PATHS={
    "H1": (1,2,3,2,1,0,-1,-2,-3,-2,-1,0,1),
    "H3": (1,0,2,3,4,2,0,-1,-2,-3,-2,-1,0,1),
}


def hard(charge):
    yield rows(UNIT),"unit"
    yield rows(LEFT),"isolated-five-left"
    yield rows(RIGHT),"isolated-five-right"
    choices={k:v[0] for k,v in ADJ.items()}
    for unit,path in HARD_PATHS.items():
        seed=tour(rows(ONE),path,choices,0,charge)
        desired=model.demands(tuple(1 if h==unit else 5 for h in model.INTERIOR))
        yield grow_to(seed,desired,charge),f"isolated-unit-{unit}"


def prepass(charge,interesting):
    bases=[(rows(text),label) for text,label in
           ((UNIT,"unit"),(LEFT,"left"),(RIGHT,"right"),(ONE,"one"),(THREE,"left-triple"),
            (ZERO,"zero"),(ZERO_ALT,"zero-alt"),(TWO,"two"),(OPEN,"open-dense"))]
    choices={k:v[0] for k,v in ADJ.items()}
    bases.extend((tour(rows(ONE),path,choices,0,charge),f"hard-tour-{unit}") for unit,path in HARD_PATHS.items())
    positive=tour(rows(TWO),(2,3,4,3,2),choices,0,charge)
    bases.append((tour(positive,(1,0,-1,-2,-3,-2,-1,0,1),choices,7,charge),"split-cut-dense"))
    expanded=list(bases)
    for seed,label in bases:
        _,cuts=audit.verify(seed,quota(seed),charge,need=False)
        for s,c in cuts.items():
            for lo in range(-3,s+1):
                for hi in range(s,5):
                    if hi==lo:
                        continue
                    path=(tuple(range(s,lo-1,-1))+tuple(range(lo+1,hi+1))+tuple(range(hi-1,s-1,-1)))
                    for mode in ADJ[1]:
                        expanded.append((tour(seed,path,choices|{1:mode},c,charge),label+"-tour"))
            for a,b in ((-3,-1),(2,4),(0,2)):
                if s in (a,b):
                    t=b if s==a else a
                    expanded.append((tour(seed,(s,t,s),choices,c,charge),label+"-wide"))
    seen=set()
    for seed,label in expanded:
        q=quota(seed)
        if 1 not in vector(q) or max(q.values())>5:
            continue
        _,cuts=audit.verify(seed,q,charge,need=False)
        for v in product(*(range(q[h],6,2) if model.offset(h) in cuts else (q[h],) for h in model.INTERIOR)):
            charge()
            if 1 not in v or v in seen or not interesting(v):
                continue
            target=model.demands(v)
            if model.required(target)<=cuts.keys():
                seen.add(v)
                yield v,grow_to(seed,target,charge),label
