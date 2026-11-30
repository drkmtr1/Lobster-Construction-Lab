"""Small fixed named originals without a terminal allocation dependency."""

from research.d242_binary_interior_kernel.originals import identity, original


def target(id_,h,ell,p,t,spec,right=None):
    j=2*h-3-ell
    profile=[[p],[1]*ell,[1]*j if right is None else right,[t]]
    if len(profile[2])!=j:
        raise ValueError("exact independent split")
    return {"id":id_,"profile":profile,"spec":spec,
            "digests":[identity(original(profile)),identity(original(profile[::-1]))]}


def join(cap,mark,left=(),*,g=6,packets=()):
    return {"kind":"exchange","cap":cap,"mark":list(mark),"g":g,
            "left_pairs":list(left),"packets":list(packets)}


def roster():
    return [
        target("h11-left-even",11,2,2,1,{"kind":"one"}),
        target("h11-two-even",11,2,2,2,{"kind":"two"}),
        target("h13-left-even",13,20,2,1,{"kind":"one"}),
        target("h13-two-even",13,20,2,2,{"kind":"two"}),
        target("h11-matched-odd",11,2,1,1,join(5,(2,1))),
        target("h13-matched-odd",13,20,1,1,join(7,(2,1),(1,3,4,5,6,7,8,9,11))),
        target("h10-endpoint-cap-odd-ray",10,6,1,7,join(4,(2,0),(1,3))),
        target("h12-middle-cap-odd-ray",12,10,1,5,join(6,(3,1),(1,2,4,5))),
        target("h10-standard-right-even",10,2,1,2,join(4,(3,2))),
        target("h11-alternate-right-even",11,2,1,4,join(5,(2,1))),
        target("h13-incoming-nine-even-return",13,2,1,1,join(4,(2,1),g=5,packets=(2,)),
               right=[1]*9+[2]*8+[1]*4),
        target("h13-small-source-even-return",13,2,1,2,join(4,(2,1),g=5,packets=(2,)),
               right=[1]*9+[2]*8+[1]*4),
    ]
