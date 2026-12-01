"""One late proof-only operand, committed before any discovery."""

from research.d276_adaptive_mixed_packets.crosswalk import four_closure

ROWS = (
    ("L1","LL",0,2), ("L1","LL",1,3), ("H4","UL",1,0), ("L2","UU",2,1),
    ("L2","UU",0,-1), ("L3","UU",-2,-2), ("L4","UU",-1,0),
    ("L1","LL",3,5), ("H2","UL",3,4), ("L1","UU",4,2), ("H2","LU",4,3),
    ("L2","UU",5,4), ("H3","LU",5,5), ("L3","UU",6,6), ("H4","LU",6,7),
    ("L2","LL",7,8), ("H4","LU",8,9), ("H4","LU",9,10), ("L7","LL",10,6),
    ("H1","LU",13,11), ("L8","UU",7,12), ("L3","UU",8,8))

NEW = ("14,14,24,24","14,14,24,44","14,14,44,44")


def amendment(meter):
    all_proved = four_closure([(ROWS,("D276-hand-six-even-both-even-endpoints",))],meter)
    return {key:all_proved["physical"][key] for key in NEW}
