"""Independently frozen actual scientific and fixed originals."""

from research.d242_binary_interior_kernel.originals import identity, original

from . import construct as c


def entry(key,profile,spec):
    return {"id":key,"profile":profile,"spec":spec,
            "digests":[identity(original(profile)),identity(original(profile[::-1]))]}


def sided(key,h,x,y,left,lows,highs,split,quotas):
    order=c.interleave(lows,highs)
    spec={"kind":"transfer","mark":[x,y],"left":left,"order":order,
          "switch":order.index(split) if split else len(order)}
    return entry(key,[[quotas(r) for r in side] for side in c.slots(h,x,y,left)],spec)


def transfer_control(key,h,flip):
    order,switch=c.suffix_plan(h,flip)
    spec={"kind":"transfer","mark":[2,3],"left":[1,7],"order":order,"switch":switch}
    def quota(r):
        if r=="L7":
            return 4
        if r=="H3":
            return 6
        return 2 if order.index(r)>=switch else 1+2*(r in {"L2","L1","L8"})
    return entry(key,[[quota(r) for r in side] for side in c.slots(h,2,3,spec["left"])],spec)


def roster():
    h=13
    hard=[
        entry("A1",[[2],[1]*4,[2]*15,[1]],{"kind":"A1"}),
        entry("A2",[[2],[1]*20,[2]*3,[1]],{"kind":"A2"}),
        entry("B1",[[1],[2]*2,[1]*15,[2]],{"kind":"B1"}),
        entry("B2",[[1],[2]*18,[1]*3,[2]],{"kind":"allocation","mark":[1,4],
                                            "left":[3,5,6,7,9,10,11,12]}),
    ]
    guards={"H4":3,"H3":3,"H1":4,"L7":6}
    fixed=[
        entry("A2-odd-height-extension",[[2],[1]*24,[2]*3,[1]],{"kind":"A2"}),
        entry("B1-even-height-and-zero-host",[[1],[8,2],[1]*23,[2]],{"kind":"B1"}),
        transfer_control("mixed-split",10,"H7"),
        transfer_control("larger-mixed-split",15,"L12"),
        sided("A1-guard-and-even-append",h,2,3,[5], [1,2,5,6,3,*range(7,h+2)],
              [2,4,5,3,1,*range(7,h+1)],"H7",
              lambda r:guards.get(r,1 if r in {"L5","H2","H5"} else 2)),
        sided("B1-odd-threshold-domain",12,1,4,[],[1,3,5,4,*range(6,14)],
              [j+2 if j>=8 and j%2==0 else j for j in range(1,12)],None,
              lambda r:2 if r in {"H1","H2","H4"} else 3 if r in {"L9","L11"} else 1),
    ]
    return {"schema":"lcl.d269.originals.v1","hard":hard,"fixed":fixed}
