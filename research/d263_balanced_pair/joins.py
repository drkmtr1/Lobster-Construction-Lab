"""Fixed, source-bound packet and cap transport, with no discovery."""

from pathlib import Path

from research.d244_terminal_cap import audit as cap_audit
from research.d259_small_return import packets
from research.d262_common_seven.joins import ARCHIVE, NEUTRAL, PUMP, loop
from .construct import require
from .targets import CAP_ORDER


DONOR = Path("evidence/validation/D235_FINITE_GROWTH_MARKED_PAIR_COVERAGE/CONTROL_CERTIFICATE.json")


def reflected(raw, n):
    return [(h,"LU".index(tag[0]),x,"LU".index(tag[1]),y) for h,tag,x,y in packets.reflected(raw,n)]


def decode(rows, n):
    return packets.reflected([(h,"LU"[a]+"LU"[b],x,y) for h,a,x,b,y in rows],n)


def insert(rows,c,relative,columns,charge):
    n=(len(rows)-2)//2
    cap_audit.at_mark(rows,cap_audit.coordinates(n)[1],n,c,0,charge)
    out = [(h,a,x+columns*(x>=c),b,y+columns*(x>=c)) for h,a,x,b,y in rows]
    out.extend((h,"LU".index(tag[0]),x+c,"LU".index(tag[1]),y+c) for h,tag,x,y in relative)
    packets.checked_packet(decode(out,n+columns),n+columns,True,charge)
    return out


def raise_packet(rows,n,charge):
    top = ("L3","UU",2*n-1,2*n-1)
    lower = ("L4","LL",2,1)
    require(top in rows and lower in rows, "exact returning pump anchors")
    shifted = [(h,tag,x+8,y+8) for h,tag,x,y in rows if (h,tag,x,y) not in (top,lower)]
    base = 2*n+8
    shifted.extend((h,tag,x+base*(tag[0]=="U"),y+base*(tag[1]=="U")) for h,tag,x,y in PUMP)
    n += 8
    out = [*shifted,lower,("L3","UU",2*n-1,2*n-1)]
    packets.checked_packet(out,n,True,charge)
    return out,n


def returning(spec, reg, meter):
    charge=meter.charge
    low,high=spec["low"],spec["high"]
    kind=spec["kind"]
    stages=[]
    if kind=="unit":
        rows,n=packets.raw_packet(1)
        rises=0
    elif kind=="spread":
        rows,n=packets.raw_packet(3)
        typed=reflected(rows,n)
        add=(("L3","LL",0,0),("H2","UL",0,1),("L2","LL",1,2),("L2","UU",1,0),
             ("L3","UU",2,2),("H2","LU",2,1),("H3","LU",3,3),("H3","UL",3,3))
        typed=insert(typed,5,add,4,charge)
        n += 4
        rows=decode(typed,n)
        rises=(min(low)-3)//2
    else:
        require(kind=="wide", "registered returning operand")
        donor,_,_=meter.read(DONOR,reg["packet_donor_sha256"])
        typed=[(h,"LU".index(tag[0]),x,"LU".index(tag[1]),y) for h,tag,x,y in donor["rows"]]
        typed.extend((("L4",0,2,0,1),("L3",1,-3,1,-3)))
        n=9
        packets.checked_packet(decode(typed,n),n,True,charge)
        add=(("L3","UU",0,0),("H4","LU",0,1),("L3","LL",1,1),("H4","UL",1,0))
        typed=insert(typed,5,add,2,charge)
        n+=2
        stages.append({"n":n,"rows":decode(typed,n)})
        for h in ("L4","H4"):
            typed=loop(typed,h,6,charge)
            n+=1
            packets.checked_packet(decode(typed,n),n,True,charge)
        rows=decode(typed,n)
        rises=1
    stages.append({"n":n,"rows":rows})
    for _ in range(rises):
        rows,n=raise_packet(rows,n,charge)
        stages.append({"n":n,"rows":rows})
    expected={f"{s}{k}":column[k-1] for k in range(1,5) for s,column in (("L",low),("H",high))}
    require(packets.checked_packet(rows,n,True,charge)==expected|{"L7":1,"L8":1},
            "exact packet actual selected quotas")
    return rows,n,stages


def actual_quota(profile, name):
    _,s,b=name.split(":")
    return profile[int(s)][int(b)]


def cap(entry, reg, meter):
    ident=entry["cap"]["type"]
    charge=meter.charge
    profile=entry["profile"]
    target={h:actual_quota(profile,name) for h,name in entry["cap"]["ports"].items()}|{"L3":1,"L7":1,"L8":1}
    if not ident:
        raw,n=packets.raw_packet(1)
        require(packets.checked_packet(raw,n,False,charge)==target,"exact unit cap assignment")
        return raw,n,[]
    cand,c_sha,t_sha=reg["cap_donors"][str(ident)]
    donor,_,_=meter.read(ARCHIVE/cand,c_sha)
    type_doc,_,_=meter.read(ARCHIVE/f"type-{ident:03d}.json",t_sha)
    require(type_doc["type"]==ident and type_doc["candidate"]==cand and type_doc["side_mask"]==0,
            "frozen D244 source and mask")
    floor=min(target[h] for h in CAP_ORDER)
    relative={h:target[h]-floor+1 for h in CAP_ORDER}
    expected={h:min(relative[h],5) for h in CAP_ORDER}|{"L3":1,"L7":1,"L8":1}
    require(donor["vector"]==[expected[h] for h in CAP_ORDER],"exact cap normalization")
    rows=donor["rows"]
    n,marks=cap_audit.verify(rows,expected,charge)
    require(all(marks[int(s)]==c for s,c in type_doc["marks"].items()),"exact retained cap marks")
    stages=[{"n":n,"rows":decode(rows,n)}]
    for h in CAP_ORDER:
        while expected[h]<relative[h]:
            rows=loop(rows,h,marks[3-int(h[1:])],charge)
            expected[h]+=2
            n,marks=cap_audit.verify(rows,expected,charge,need=False)
    raw=decode(rows,n)
    stages.append({"n":n,"rows":raw})
    for _ in range((floor-1)//2):
        base=2*n+7
        fresh=[(h,tag,x+7,y+7) for h,tag,x,y in raw]
        for h,x,y in NEUTRAL:
            for a in (0,1):
                b=a ^ h.startswith("H")
                fresh.append((h,"LU"[a]+"LU"[b],x+a*base,y+b*base))
        n+=7
        raw=fresh
        packets.checked_packet(raw,n,False,charge)
        stages.append({"n":n,"rows":raw})
    require(packets.checked_packet(raw,n,False,charge)==target,"exact absolute cap quotas")
    return raw,n,stages
