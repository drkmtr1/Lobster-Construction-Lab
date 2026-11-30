"""Literal and repeatable constructive cap operands."""

from . import audit, model


def decode(tag,*items):
    a,b=(int(q=="U") for q in tag)
    return [(h,a,x,b,y) for h,x,y in items]


UNIT=decode("LL",("L4",2,1))+decode("LU",("H1",3,-2),("H2",5,1),("H3",0,-3),("H4",1,-1),("H5",9,8),("H6",6,6),("H7",4,5))+decode("UU",("L1",-4,-6),("L2",-3,-4),("L3",-5,-5),("L5",-2,0),("L6",1,4),("L7",-1,3),("L10",0,7),("L11",-6,2))

LEFT_PREFIX=decode("UU",("L5",-6,-4),("L3",-5,-5),("L1",-4,-6))
LEFT_START=decode("UL",("H3",-3,0),("H3",-2,1),("H3",-1,2))
LEFT_SUFFIX=decode("LL",("L4",5,4))+decode("UU",("L7",0,4),("L10",1,8),("L11",2,10),("L2",3,2),("L6",4,7))+decode("LU",("H3",0,-3),("H3",1,-2),("H3",2,-1),("H3",3,0),("H7",4,5),("H1",6,1),("H2",7,3),("H4",8,6),("H6",9,9),("H5",12,11))

PAIR_FIVE=decode("UU",("L6",-6,-3),("L2",-5,-6),("L3",-4,-4),("L1",-3,-5))+decode("UL",("H4",-2,0),("H4",-1,1))+decode("LL",("L4",4,3))+decode("UU",("L7",0,4),("L10",1,8),("L11",2,10),("L5",3,5))+decode("LU",("H4",11,9),("H4",0,-2),("H4",1,-1),("H6",7,7),("H7",5,6),("H1",8,3),("H2",6,2),("H5",2,1),("H3",3,0))

COMMON_PROJECTED=(("L1",9,11),("L2",11,12),("L4",10,9),("L5",12,10),("L6",7,4),("H1",6,5),("H2",8,2),("H3",2,7),("H4",0,8),("H5",1,6),("H6",3,3))
PAIR_PROJECTED=(("L1",9,11),("L2",6,7),("L4",5,4),("L5",11,9),("L6",8,5),("L7",10,6),("H1",0,10),("H2",1,8),("H4",7,0),("H5",3,3),("H6",4,1),("H7",2,2))


def doubled(p):
    return [(h,a,x,a^int(h.startswith("H")),y) for h,x,y in p for a in (0,1)]


COMMON=doubled(COMMON_PROJECTED)+decode("LL",("L7",4,0))+decode("UU",("L7",5,1))+decode("LU",("H7",5,0))+decode("UL",("H7",4,1))


def pump(rows,h,c):
    return ([row for row in rows if row[2]<c]+[(h,a,c,*model.destination(h,a,c)) for a in (0,1)]+
            [(h,a,i+1,b,w+1) for h,a,i,b,w in rows if i>=c])


def row_counts(rows):
    from collections import Counter
    return Counter(row[0] for row in rows)


def grow(rows,desired,charge):
    quotas=row_counts(rows)
    _,marks=audit.verify(rows,quotas,charge)
    for h in model.INTERIOR:
        delta=desired[h]-quotas[h]
        audit.require(delta>=0 and delta%2==0,"exact positive even independent increase")
        for _ in range(delta//2):
            s=model.offset(h)
            audit.require(s in marks,"no inherited cut for requested growth")
            c=marks[s][0]
            rows=pump(rows,h,c)
            quotas[h]+=2
            _,marks=audit.verify(rows,quotas,charge,required=marks.keys())
    audit.require(quotas==desired,"exact final growth vector")
    return rows


def left(v,charge):
    audit.require(v>0 and v%2,"odd exceptional-left quota")
    d=max(0,(7-v)//2)
    rows=list(LEFT_PREFIX)+list(LEFT_START[:3-d])+[(h,a,i-d,b,w-d) for h,a,i,b,w in LEFT_SUFFIX
              if not (h=="H3" and a==0 and i<d)]
    quota=model.demands((1,)*13)
    quota["H3"]=min(7,v)
    audit.verify(rows,quota,charge,required=(3,) if v>=7 else ())
    quota["H3"]=v
    return grow(rows,quota,charge) if v>7 else rows


def shell(rows,charge,*,selective=False):
    G=12 if selective else 13
    fresh=doubled(PAIR_PROJECTED) if selective else COMMON
    quotas=row_counts(rows)
    n,marks=audit.verify(rows,quotas,charge)
    out=[(h,a,x+G,b,y+G) for h,a,x,b,y in rows]
    out.extend((h,a,G-7-x if a else x,b,G-7-y if b else y) for h,a,x,b,y in fresh)
    plus={h:q+2*(h in model.INTERIOR and (not selective or h!="H3")) for h,q in quotas.items()}
    nn,after=audit.verify(out,plus,charge)
    audit.require(nn==n+G and all({c+G for c in old}<=set(after.get(s,[])) for s,old in marks.items()),"exact outer transported marks")
    return out
