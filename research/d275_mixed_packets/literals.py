"""Hand operands frozen separately from the scientific key traversal."""

from research.d275_mixed_packets.construct import packet

MINIMUM = (("H1","LU",0,-2), ("H1","LU",1,-1), ("H2","LU",8,7), ("H2","UL",2,3),
           ("H3","LU",3,3), ("H3","UL",0,0), ("H4","LU",4,5), ("H4","LU",5,6),
           ("L2","UU",1,0), ("L1","UU",3,1), ("L7","UU",-2,2), ("L8","UU",-1,4))

MARKED = (("L3","LL",0,0), ("L2","LL",1,2), ("L7","UU",-2,2), ("L4","UU",-1,0),
          ("L1","UU",0,-2), ("L1","UU",1,-1), ("L2","UU",2,1), ("L8","UU",3,8),
          ("H3","UL",4,4), ("H4","LU",3,4), ("H4","LU",5,6), ("H2","LU",4,3),
          ("H2","LU",6,5), ("H1","LU",9,7))

MARKED2 = (("L1","LL",0,2), ("H2","LU",1,0), ("L7","UU",-2,2), ("L2","UU",-1,-2),
           ("H3","UL",0,0), ("L1","UU",1,-1), ("L2","UU",2,1), ("L3","LL",4,4),
           ("L8","UU",3,8), ("L4","UU",4,5), ("H3","LU",3,3), ("H4","LU",5,6),
           ("H1","LU",6,4), ("H1","LU",9,7))

EVEN_HIGH_SUFFIX = (("L8","UU",3,8), ("H3","UL",4,4), ("H4","LU",3,4), ("H4","LU",5,6),
                    ("H2","LU",4,3), ("H2","LU",6,5), ("H1","LU",9,7))
EVEN_HIGH_FIRST = (("L4","LL",1,0), ("H3","LU",0,0), ("H1","UL",0,2), ("L7","UU",-2,2),
                   ("L2","UU",-1,-2), ("L2","UU",2,1), ("L1","UU",1,-1)) + EVEN_HIGH_SUFFIX
EVEN_HIGH_SECOND = (("L3","LL",0,0), ("H3","LU",1,1), ("H1","UL",0,2), ("L7","UU",-2,2),
                    ("L2","UU",-1,-2), ("L1","UU",1,-1), ("L1","UU",2,0)) + EVEN_HIGH_SUFFIX

BOUNDARY = (("H2","LU",0,-1), ("H3","LU",1,1), ("H4","LU",4,5), ("H2","LU",5,4),
            ("H1","LU",8,6), ("L8","UU",-2,3), ("L2","UU",-1,-2), ("L4","UU",1,2),
            ("L1","UU",2,0), ("L7","UU",3,7), ("H3","UL",0,0), ("L3","LL",3,3))
BOUNDARY2 = (("H2","LU",0,-1), ("H4","LU",1,2), ("L8","UU",-2,3), ("L1","UU",0,-2),
             ("L2","UU",1,0), ("L2","UU",2,1), ("H2","UL",-1,0), ("L3","LL",3,3),
             ("H3","LU",4,4), ("H3","LU",5,5), ("H1","LU",8,6), ("L7","UU",3,7))
EDGE_FRAME = (("L3","LL",3,3), ("H4","LU",4,5), ("H2","LU",5,4), ("H1","LU",8,6),
              ("L7","UU",3,7), ("H3","LU",0,0), ("H4","LU",1,2), ("L8","UU",-2,3))
BOUNDARY3 = EDGE_FRAME + (("H3","UL",0,0), ("L2","UU",-1,-2),
                          ("L2","UU",2,1), ("L1","UU",1,-1))
BOUNDARY4 = EDGE_FRAME + (("H2","UL",-1,0), ("L1","UU",0,-2),
                          ("L1","UU",1,-1), ("L2","UU",2,1))


def replace(base, removed, fresh):
    return tuple(row for row in base if row not in removed) + fresh


BASIS = {
    "12121212": MINIMUM,
    "11221122": replace(MINIMUM, {("H1","LU",1,-1), ("H3","UL",0,0)},
                        (("L4","LL",1,0), ("L2","UU",0,-1))),
    "12112122": replace(MINIMUM, {("H3","LU",3,3), ("H2","UL",2,3)},
                        (("L3","LL",3,3), ("L4","UU",2,3))),
    "21222122": MARKED,
    "22212221": MARKED2,
    "12221222": EVEN_HIGH_FIRST,
    "22122212": EVEN_HIGH_SECOND,
    "11122221": BOUNDARY,
    "11222211": BOUNDARY2,
    "11212212": BOUNDARY3,
    "21122112": BOUNDARY4,
}
LIFTS = {key+"-"+role for key in ("21222122", "22212221", "12221222", "22122212") for role in ("L3", "H3")}
BOUNDARY_LIFTS = {key+"-"+role for key in ("11122221", "11222211", "11212212", "21122112")
                  for role in ("L4", "H4")}
KNOWN = BASIS.keys() | LIFTS | BOUNDARY_LIFTS


def supply(key, charge):
    if key in BASIS:
        return BASIS[key]
    if key in LIFTS:
        base, role = key.split("-")
        return packet.splice(BASIS[base], 3, packet.loop(role), charge)
    if key in BOUNDARY_LIFTS:
        base, role = key.split("-")
        rows = packet.translated(BASIS[base], 3, 1)
        return rows + tuple((h, tag, x+3, y+3) for h, tag, x, y in packet.loop(role))
    return None
