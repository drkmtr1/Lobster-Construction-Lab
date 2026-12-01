"""Freeze target profile, ports and both graph identities independently of allocation."""

from research.d242_binary_interior_kernel.originals import identity, original
from . import model as m

FIXED = {
    "standard-min":("standard",(2,1,1,1,2,1,1,1),1),
    "standard-even-in":("standard",(2,1,1,1,2,1,1,1),2),
    "standard-neutral":("standard",(2,1,1,1,8,1,1,1),1),
    "alternate-5":("alternate",(1,1,2,1,1,1,2,1),1),
    "alternate-6":("alternate",(1,1,2,1,1,1,4,1),1),
    "alternate-7":("alternate",(1,1,2,1,1,1,6,1),2),
    "alternate-8":("alternate",(1,1,2,1,1,1,8,1),1),
    "alternate-plus-two":("alternate",(1,1,4,1,1,1,2,1),1),
    "alternate-plus-four":("alternate",(1,1,6,1,1,1,2,1),2),
    "alternate-joint":("alternate",(1,1,8,1,1,1,4,1),1),
}


def entry(arm,q,t=1,*,match_right=False):
    x=m.ARMS[arm][0]
    y=9
    b=x+y
    d=y-x
    left=(f"H{x}",f"L{d}")
    free=[k for k in range(1,10) if k not in {x,y,d}]
    if match_right and arm=="alternate":
        index=free.index(4)
        free[0],free[index]=4,free[0]
    right=(f"H{y}",*(f"L{k}" for k in (10,11,12) if k!=b),*(
        f"{tag}{k}" for k in free for tag in "LH"))
    roles=((f"L{x}",),left,right,("L9",))
    quota=dict(zip(m.H,q,strict=True))|{"L9":t}
    profile=[[quota.get(h,1) for h in side] for side in roles]
    ports={h:f"b:{s}:{j}" for s,side in enumerate(roles) for j,h in enumerate(side)}
    return {"arm":arm,"q":list(q),"t":t,"x":x,"required":list(m.required(q,x)),
            "profile":profile,"ports":ports,"graphs":[identity(original(p)) for p in (profile,profile[::-1])],
            "spec":{"kind":"exchange","mark":[x,b-10]}}


def key(q):
    return "".join(str(v) for v in q)


def roster(charge):
    cases={}
    for arm,registry in m.registry().items():
        cases[arm]={key(p):[entry(arm,q) for q in placements] for p,placements in registry.items()}
        for entries in cases[arm].values():
            for value in entries:
                charge(1)
                assert 4+sum(map(len,value["profile"]))+sum(map(sum,value["profile"]))<=58
    fixed={name:entry(*data) for name,data in FIXED.items()}
    obstruction={arm:entry(arm,q,match_right=True) for arm,q in (
        ("standard",(4,1,1,1,10,1,1,1)), ("alternate",(1,1,10,1,1,1,4,1)))}
    assert obstruction["standard"]["graphs"]==obstruction["alternate"]["graphs"]
    tables={}
    for n in range(5,13):
        tables[str(n)]={"palettes":[[list(s) for s in lane] for lane in m.palettes(n)],
                        "prefix":{str(s):{str(c):sorted(map(list,p)) for c,p in at.items()}
                                  for s,at in m.masks(n).items()}}
    return {"cases":cases,"fixed":fixed,"matched_adverse":obstruction,"masks":tables}
