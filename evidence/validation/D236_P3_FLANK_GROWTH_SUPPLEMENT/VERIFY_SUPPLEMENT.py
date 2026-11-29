"""Only reconstruct the Director's fixed cap certificate and one specified loop."""
from collections import Counter
import json
from runpy import run_path


fixed = run_path("evidence/validation/D236_ARBITRARY_ODD_PHYSICAL_KERNEL/VERIFY_CONTROLS.py")
ROWS = [
    ("L1","L","L",0,2), ("L1","L","L",5,7),
    ("L1","U","U",-1,-3), ("L1","U","U",1,-1), ("L1","U","U",2,0),
    ("L1","U","U",3,1), ("L1","U","U",4,2), ("L1","U","U",5,3), ("L1","U","U",11,9),
    ("L2","U","U",9,8), ("L3","L","L",4,4), ("L4","U","U",-3,-2),
    ("L7","L","L",7,3), ("L8","L","L",10,5), ("H1","U","L",-2,0), ("H2","U","L",0,1),
    ("H3","L","U",6,6), ("H4","L","U",3,4), ("H7","L","U",1,5), ("H8","L","U",2,7),
]
ROLES = (
    ("L1",), ("H1","L13"),
    ("L5","H5","L6","H6","L7","H7","L8","H8","L2","H2","L3","H3","L4","H4","L9","H9","L10","H10","L11","H11","L12","H12","L16"),
    ("L14",),
)


def verify(t):
    n = 8+t
    rows = [(host,a,b,x+t*(x>=1),y+t*(x>=1)) for host,a,b,x,y in ROWS]
    for x in range(1,1+t):
        rows += [("L1","L","L",x,x+2),("L1","U","U",x,x-2)]
    lower_i = set(range(n))|{n+2}
    lower_w = set(range(n-4))|{n-3,n-1,n-4}
    upper_i = set(range(-3,n-2))|{n+3,n+1}
    upper_w = set(range(-3,n+2))
    ins, outs = {"L":lower_i,"U":upper_i}, {"L":lower_w,"U":upper_w}
    for host,a,b,x,y in rows:
        ins[a].remove(x)
        outs[b].remove(y)
        s = 3-int(host[1:])
        assert (a == b) == host.startswith("L")
        assert y-x == (s if a == b == "L" or (a,b)==("U","L") else -s)
    assert not any(ins.values()) and not any(outs.values())
    assert Counter(host for host,*_ in rows) == Counter({
        "L1":9+2*t, "L2":1,"L3":1,"L4":1,"L7":1,"L8":1,
        "H1":1,"H2":1,"H3":1,"H4":1,"H7":1,"H8":1,
    })
    cut = 1+t
    assert {(b,y) for _,_,b,x,y in rows if x<cut<=y} == {("L",cut),("L",cut+1)}
    assert {(b,y) for _,_,b,x,y in rows if y<cut<=x} == {("U",cut-2),("U",cut-1)}
    core = fixed["triple_spacer_source"]()
    assert len(core) == 35 and ("H3",28,3) in core and ("H4",30,0) in core
    lifted = fixed["transport"](core,n,2)
    lifted.remove(("H7",28+n,n-1))
    lifted.remove(("H8",30+n,n-4))
    lifted += fixed["unreflect"](rows,35,n)
    profile = [[9+2*t],[1,1],[3]*8+[1]*15,[1]]
    result = fixed["name"](lifted,profile,ROLES,14)
    result["sigma2_cut"] = cut
    result["rows"] = rows
    return result


if __name__ == "__main__":
    print(json.dumps({"registered_81_edges":verify(0),"one_L1_loop_83_edges":verify(1)},
                     sort_keys=True,indent=2))
