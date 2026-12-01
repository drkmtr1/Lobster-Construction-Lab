"""Exact short-width operands for three excluded joint-mark physical patterns."""

from research.d275_mixed_packets.literals import BOUNDARY
from research.d276_adaptive_mixed_packets import catalog as c

PSEUDO_HOM = (
    ("L8","UU",-2,3), ("H3","UL",0,0), ("H1","LU",0,-2), ("H4","LU",1,2),
    ("L4","UU",-1,0), ("L1","UU",1,-1), ("L2","UU",2,1), ("L3","LL",3,3),
    ("H4","LU",4,5), ("H2","LU",5,4), ("H1","LU",8,6), ("L7","UU",3,7))

ODD_MIN = (
    ("H1","UL",-2,0), ("H2","UL",1,2), ("H3","LU",0,0), ("L1","LL",1,3),
    ("L2","UU",-1,-2), ("L2","UU",0,-1), ("L2","UU",2,1),
    ("L8","LL",10,5), ("L7","UU",5,9), ("H4","LU",5,6), ("H4","LU",6,7),
    ("H4","LU",7,8), ("L4","UU",4,5), ("H2","LU",3,2), ("H3","LU",4,4), ("L3","UU",3,3))

HOM_MIN = (
    ("H1","UL",-2,0), ("H1","LU",0,-2), ("L1","LL",1,3), ("H2","UL",1,2),
    ("L4","UU",-1,0), ("L2","UU",0,-1), ("L2","UU",2,1),
    ("L8","LL",10,5), ("L7","UU",5,9), ("H4","LU",4,5), ("H4","LU",5,6),
    ("H4","LU",6,7), ("H4","LU",7,8), ("H3","LU",3,3), ("L2","UU",3,2), ("L3","UU",4,4))

MIX_ODD = (
    ("L1","LL",0,2), ("L4","LL",1,0), ("L7","UU",-2,2), ("L2","UU",-1,-2),
    ("L2","UU",0,-1), ("L2","UU",1,0), ("L2","UU",2,1), ("H4","LU",3,4),
    ("L3","UU",3,3), ("L4","LL",4,3), ("H3","UL",5,5), ("H3","LU",5,5),
    ("H4","LU",6,7), ("H2","LU",7,6), ("H1","LU",10,8), ("L8","UU",4,9))
MIX_EVEN = (
    ("L1","LL",0,2), ("H2","LU",1,0), ("H4","UL",1,0), ("L7","UU",-2,2),
    ("L2","UU",-1,-2), ("L2","UU",0,-1), ("L2","UU",2,1), ("H3","LU",3,3),
    ("L4","UU",3,4), ("L4","LL",4,3), ("L3","LL",5,5), ("H2","LU",6,5),
    ("H3","LU",7,7), ("H1","LU",10,8), ("L8","UU",4,9), ("L4","UU",5,6))


def even_minimum():
    block = tuple((h,tag,x+3+j,y+3+j) for j in (0,1)
                  for h,tag,x,y in c.packet.loop("L4"))
    remove = {("L4","UU",1,2), ("L4","LL",3,2)}
    rows = c.packet.translated(BOUNDARY,3,2)+block
    c.require(remove <= set(rows),"exact opposite tagged swap source")
    return tuple(r for r in rows if r not in remove)+(("H2","UL",1,2), ("H2","LU",3,2))


def fixed():
    return (
        ("11,14,14,22", "11142241",even_minimum(),()),
        ("11,22,23,23", "11322223",ODD_MIN,(1,)),
        ("12,12,13,24", "12312124",HOM_MIN,(1,)),
        ("11,14,22,23", "11412232",MIX_ODD,(-1,0)),
        ("11,14,22,23", "11322241",MIX_EVEN,(-1,0)),
    )
