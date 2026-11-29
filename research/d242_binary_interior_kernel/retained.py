"""Hand operands. Exact rows are checked through the independent consumer."""
STIPULATED = {
    6: ((1,4),(4,0),(5,1)),
    7: ((1,5),(2,0),(5,3),(6,1)),
    8: ((1,6),(2,4),(3,0),(6,3),(7,1)),
    9: ((1,7),(2,4),(3,0),(4,1),(7,3),(8,5)),
}
DECLINES = {
    6: ((1,4),(2,2),(5,1),(7,3)),
    7: ((1,3),(2,5),(5,1),(6,2),(8,4)),
    8: ((1,4),(2,2),(5,3),(6,1),(7,6),(9,5)),
    9: ((1,4),(2,2),(5,7),(6,1),(7,3),(8,6),(10,5)),
}
D229_CAPS = {0:"0001", 1:"0003", 2:"0009", 3:"0011",
             4:"0049", 5:"0051", 6:"0057", 7:"0059"}


def unit_core(g):
    m = 2*g-2
    rows = (("L",3,m,m),("L",4,2,1),("L",g,g-3,0),("H",g-3,g-1,2))
    rows += tuple(("H",k,j,m-k-j) for k,j in STIPULATED[g])
    rows += tuple(("L",k,m-d,m-d+3-k) for k,d in DECLINES[g])
    return tuple(((side,k),("C",i),("C",w)) for side,k,i,w in rows)


def core(key):
    g = key[0]
    if key[1:] == (0,0,0,0,0):
        return (), (g-1,3), unit_core(g)
    if key[1:] == (0,0,0,1,0):
        # Local two-row Lg growth at the inherited right cut.
        i, w = g-1, 3
        rows = tuple((host,("C",x+2*(x>=i)),("C",y+2*(y>=w)))
                     for host,(_,x),(_,y) in unit_core(g)
                     if (host,x,y) != (("H",g-3),i,w-1))
        rows += ((("H",g-3),("C",i+1),("C",w)),
                 (("L",g),("C",i),("C",w-1)),(("L",g),("C",i+2),("C",w+1)))
        return (), (g,4), rows
    return None


def parse(text):
    rows = []
    for line in text.splitlines():
        row = line.split()
        if row:
            host,tags,i,w = row
            rows.append(((host[0],int(host[1:])),(tags[0],int(i)),(tags[1],int(w))))
    return tuple(rows)


TRIPLE_H3 = """L4 LL 1 0
H3 UL 4 2
H1 LU 7 1
H2 LU 3 4
H3 LU 0 6
H3 LU 4 2
H4 LU 2 3
L1 UU 7 9
L2 UU 6 7
L3 UU 8 8
L7 UU 9 5
L8 UU 5 0
"""

RETAINED_X = """L1 LL 0 2
L1 UU 4 6
L1 UU 5 7
L2 UU 7 8
L7 UU 6 2
L8 UU 8 3
H1 LU 3 5
H2 LU 7 0
H3 LU 2 4
H4 LU 4 1
L3 UU 9 9
L4 LL 1 0
"""

UNIT_CAP = """L1 UU 3 5
L2 UU 5 6
L7 UU 6 2
L8 UU 4 -1
H1 LU 6 0
H2 LU 1 4
H3 LU 3 1
H4 LU 0 3
L4 LL 2 1
L3 UU 7 7
"""
