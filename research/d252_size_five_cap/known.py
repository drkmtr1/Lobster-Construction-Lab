"""Hand operands and exact witnessed augmentations. No row-cover discovery here."""
from itertools import product
from . import audit, model

UNIT = """LL L4 2 1; LU H1 7 4; LU H2 0 -2; LU H3 1 0; LU H4 3 3; LU H5 4 5;
UU L1 -2 -4; UU L2 0 -1; UU L3 -3 -3; UU L5 -1 1; UU L8 1 6; UU L9 -4 2"""
LEFT = """LL L4 3 2; UU L5 -4 -2; UU L3 -3 -3; UU L1 -2 -4; UL H3 -1 0;
UU L9 0 6; UU L8 2 7; UU L2 1 0; LU H1 8 5; LU H3 0 -1; LU H3 5 4;
LU H4 1 1; LU H5 2 3; LU H2 4 2"""
RIGHT = """LL L5 2 0; LL L5 3 1; LL L4 4 3; LU H1 0 -3; LU H5 1 2;
LU H3 5 4; LU H4 6 6; LU H2 9 7; UU L8 -4 1; UU L5 -3 -1; UU L5 1 3;
UU L5 3 5; UU L1 -2 -4; UU L2 -1 -2; UU L3 0 0; UU L9 2 8"""
NEUTRAL = """LL L3 0 0; UU L5 -4 -2; UU L4 -2 -1; UU L1 -1 -3; UU L2 -3 -4;
UU L9 0 6; UU L8 2 7; UL H3 1 2; LU H1 8 5; LU H2 2 0; LU H2 4 2;
LU H2 5 3; LU H4 1 1; LU H5 3 4"""
NEUTRAL_H4 = """UU L5 -4 -2; UU L4 -2 -1; UU L1 -1 -3; UU L2 -3 -4;
LL L3 2 2; UL H5 1 0; UU L9 0 6; UU L8 2 7; LU H1 8 5; LU H2 4 2;
LU H3 5 4; LU H4 0 0; LU H4 1 1; LU H4 3 3"""
NEUTRAL_H3 = """UU L5 -4 -2; UU L4 -2 -1; UU L1 -1 -3; UU L2 -3 -4;
UU L9 1 7; UU L8 0 5; LL L3 0 0; UL H4 2 2; LU H2 8 6; LU H1 3 0;
LU H5 1 2; LU H3 2 1; LU H3 4 3; LU H3 5 4"""
SHELL = (("L1",6,8),("L2",5,6),("L4",8,7),("H2",4,2),("H3",1,4),("H4",3,1),("H5",0,3))


def rows(text):
    return tuple((h,int(tag[0]=="U"),int(x),int(tag[1]=="U"),int(y))
                 for tag,h,x,y in (piece.split() for piece in text.split(";")))


def quota(packet):
    from collections import Counter
    return dict(Counter(h for h,*_ in packet))


def vector(q):
    return tuple(q[h] for h in model.INTERIOR)


def splice(packet,c,block,length):
    return (tuple(row for row in packet if row[2]<c)+tuple(block)
            +tuple((h,a,x+length,b,y+length) for h,a,x,b,y in packet if x>=c))


def loop(packet,h,c,charge):
    charge(len(packet)+2)
    return splice(packet,c,((h,a,c,*model.destination(h,a,c)) for a in (0,1)),1)


def grow_to(packet, target, charge):
    q = quota(packet)
    n,marks = audit.verify(packet,q,charge,need=False)
    for h in model.INTERIOR:
        plus=target[h]-q[h]
        s=model.offset(h)
        if plus<0 or plus%2:
            raise ValueError("invalid independent lift")
        for _ in range(plus//2):
            c=marks[s]
            audit.at_mark(packet,audit.coordinates(n)[1],n,c,s,charge)
            packet=loop(packet,h,c,charge)
            n+=1
            marks={offset:x+(x>c) for offset,x in marks.items()}
    return packet


def shell(packet,charge):
    # In reflected coordinates old upper slots also move by +9.
    # The new outer upper raw base 2n+9 reflects to 4.
    out=[(h,a,x+9,b,y+9) for h,a,x,b,y in packet]
    for h,x,y in SHELL:
        if h.startswith("L"):
            out.extend(((h,0,x,0,y),(h,1,4-x,1,4-y)))
        else:
            out.extend(((h,0,x,1,4-y),(h,1,4-x,0,y)))
    out.extend((("L5",0,2,0,0),("L5",1,-3,1,-1),("H1",1,2,0,5),("H1",0,7,1,4)))
    charge(len(out))
    return tuple(out)


def lifted(packet,q,charge):
    local={h:v+2*(h in model.INTERIOR and v==5) for h,v in q.items()}
    out=shell(grow_to(packet,local,charge),charge)
    adjusted={h:v+2*(h in model.INTERIOR) for h,v in local.items()}
    audit.verify(out,adjusted,charge,need=False)
    return out,adjusted


def excursion(packet, start, low, high, choices, cut, charge):
    path=tuple(range(start,low-1,-1))+tuple(range(low+1,high+1))+tuple(range(high-1,start-1,-1))
    block=[]
    for j,(first,second) in enumerate(zip(path,path[1:])):
        low_host,high_host=choices[min(first,second)]
        output_tag=int(second<first)
        x=cut+j
        block.extend((h,output_tag ^ int(h.startswith("H")),x,output_tag,
                      x+(model.offset(h) if output_tag==0 else -model.offset(h))) for h in (low_host,high_host))
    charge(len(packet)+len(block))
    return splice(packet,cut,block,len(path)-1)


EDGE_OPTIONS = {
    -2:(("L5","H5"),), -1:(("L4","H4"),), 0:(("L2","H4"),),
    1:(("L2","H2"),("L1","H3")), 2:(("L1","H1"),),
}


def hard(charge):
    yield rows(UNIT),"unit"
    left=rows(LEFT)
    yield loop(left,"H3",0,charge),"isolated-five-left"
    yield rows(RIGHT),"isolated-five-right"
    neutral=rows(NEUTRAL)
    choices={k:v[0] for k,v in EDGE_OPTIONS.items()}
    for role,edge,kind in (("H3",-2,"left"),("L5",-1,"right")):
        tour=excursion(neutral,0,edge,3,choices,0,charge)
        desired=model.demands(tuple(1 if h==role else 5 for h in model.INTERIOR))
        yield grow_to(tour,desired,charge),f"isolated-unit-{kind}"


def prepass(charge, interesting):
    seen=set()
    bases=[(rows(text),label) for text,label in ((UNIT,"unit"),(LEFT,"left"),(RIGHT,"right"),
       (NEUTRAL,"neutral"),(NEUTRAL_H4,"neutral-H4"),(NEUTRAL_H3,"neutral-H3"))]
    bases.extend((r,label) for r,label in hard(charge))
    for seed,label in tuple(bases):
        _,marks=audit.verify(seed,quota(seed),charge,need=False)
        for start,c in marks.items():
            for lo in range(-2,start+1):
                for hi in range(start,4):
                    for choices in product(*(EDGE_OPTIONS[k] for k in range(lo,hi))):
                        if hi==lo:
                            continue
                        packet=excursion(seed,start,lo,hi,dict(zip(range(lo,hi),choices,strict=True)),c,charge)
                        q=quota(packet)
                        if max(q.values())<=5 and 1 in vector(q):
                            bases.append((packet,label+"-tour"))
    for seed,label in bases:
        q=quota(seed)
        _,marks=audit.verify(seed,q,charge,need=False)
        for values in product(*(range(q[h],6,2) if model.offset(h) in marks else (q[h],)
                                for h in model.INTERIOR)):
            charge()
            if 1 not in values or values in seen or not interesting(values):
                continue
            target=model.demands(values)
            if model.required(target)<=marks.keys():
                seen.add(values)
                yield values,grow_to(seed,target,charge),label
