"""Frozen actual named profiles independent of candidate row assignments."""

from collections import Counter
from research.d242_binary_interior_kernel.originals import identity, original
from . import model as m

# Every step has a predetermined amount and cut placement. Cap/return rows
# are supplied independently, so the target specification uses counts only.
FIXED={
    "matched-d278": ("alternate","extra",((4,"cap"),("H9",5,0),("L2",11,0)),(),True),
    "standard-even-left": ("standard","usual",((4,"cap"),("H7",6,0),("L3",3,3)),(),False),
    "standard-direct-singleton": ("standard","extra",((4,"cap"),("H9",4,0),("L3",2,1)),(),False),
    "standard-even-right-extra": ("standard","extra-even",((4,"cap"),("H8",4,0),("L3",1,0)),(),False),
    "alternate-even-right-extra": ("alternate","extra-even",((4,"cap"),("H8",5,0),("L2",3,3)),(),False),
    "raised-high-independent-reservoir": ("standard","raised",((4,"cap"),("H7",2,0),("L3",3,3)),(),False),
    "raised-high-even-right-reservoir": ("alternate","raised-even",((4,"cap"),("H6",3,0),("L2",3,0)),(),False),
    "standard-width-five": ("standard","usual",(("L5",1,0),(5,"cap"),("H9",7,0),("L3",2,1)),(),False),
    "alternate-width-six-left-pair": ("alternate","usual",(("L5",1,1),(6,"cap"),("H10",9,0),("L2",5,5)),(10,),False),
    "alternate-width-seven": ("alternate","usual",(("L5",2,1),(7,"cap"),("H12",10,0),("L2",3,0)),(),False),
    "odd-total-return": ("standard","usual",(("L5",3,3),(4,"P1"),("H4",1,1),(4,"cap")),(),False),
    "odd-total-cap": ("standard","usual",(("L5",3,3),(4,"cap"),("H4",1,0)),(),False),
    "even-packet-then-steer": ("standard","usual",(("L5",1,0),(4,"P2"),(4,"cap"),("H12",10,0),("L3",1,1)),(),False),
    "three-axis-steps": ("alternate","extra",((4,"cap"),("H9",4,0),("L3",1,1),("H8",1,0),("L2",9,4)),(),False),
    "independent-left-interior": ("alternate","extra",(("L3",1,1),(4,"cap"),("H8",5,0),("L2",5,0)),(),False),
}


def shifted(name,a):
    return name[0]+str(int(name[1:])+a)


def record(arm,h,quota,left=(),matched=False):
    x,z=m.MARK[arm]
    b=h+z
    y=b-x
    d=y-x
    capacities=(tuple(sorted(left)),tuple(k for k in range(1,h) if k not in {x,d,y,*left}))
    m.require(len(set(left))==len(left) and not set(left)&{x,d,y},"exact selected left pairs")
    groups=((f"L{x}",),(f"H{x}",f"L{d}",*(f"{t}{k}" for k in capacities[0] for t in "LH")),
            (f"H{y}",*(f"L{k}" for k in (h,h+1,h+2) if k!=b),
             *(f"{t}{k}" for k in capacities[1] for t in "LH")),(f"L{y}",))
    if matched:
        m.require((h,arm,left)==(10,"alternate",()),"exact matched D278 control domain")
        right=list(groups[2])
        right[0],right[3]=right[3],right[0]
        groups=(groups[0],groups[1],tuple(right),groups[3])
    ports={host:f"b:{s}:{j}" for s,side in enumerate(groups) for j,host in enumerate(side)}
    m.require(ports.keys()==quota.keys(),"complete independently frozen active roster")
    profile=[[quota[k] for k in side] for side in groups]
    return {"arm":arm,"h":h,"profile":profile,"ports":ports,"left_pairs":list(left),"matched":matched,
            "graphs":[identity(original(p)) for p in (profile,profile[::-1])],
            "spec":{"kind":"exchange","mark":[x,z]}}


def controls():
    result={}
    for name,(arm,path,steps,left,matched) in FIXED.items():
        q=m.demands(arm,2 if path in {"extra-even","raised-even"} else 1,"H1" if path in {"raised","raised-even"} else None)
        h=6
        for step in steps:
            if type(step[0]) is int:
                a,mode=step
                q={shifted(k,a):v for k,v in q.items()}|{
                    f"{tag}{k}":2 if mode=="P2" else 1 for k in range(1,a+1) for tag in "LH"}
                h+=a
            else:
                host,g,j=step
                q[host]+=g
        t=record(arm,h,q,left,matched)
        m.require(len(original(t["profile"])["vertices"])<=256,"fixed original order ceiling")
        if matched:
            m.require(t["profile"]==[[12],[1,1],[1,1,1,6]+[1]*11,[1]],"same physical graph as D278 sparse test at p12,Q6")
        result[name]=t|{"path":path,"steps":[list(s) for s in steps]}
    return result


def freeze(charge):
    result=[]
    census=Counter()
    for arm in m.MARK:
        for t in (1,2):
            for raised in (None,*m.HIGH[arm]):
                q=m.demands(arm,t,raised)
                actual={shifted(h,4):v for h,v in q.items()}|{f"{tag}{k}":1 for k in range(1,5) for tag in "LH"}
                cuts=m.registered(q,arm)
                census[arm]+=len(cuts)
                entry=record(arm,10,actual)
                m.require(len(original(entry["profile"])["vertices"])<=45,"frozen discovery original order")
                result.append(entry|{"id":f"{arm}-{t}-{raised or 'unit'}","q":q,
                                     "t":t,"raised":raised,"cuts":[list(c) for c in cuts]})
                charge(1)
    m.require(len(result)==20 and census=={"standard":252,"alternate":248},"independently audited source registry")
    return {"cases":result,"fixed":controls(),"census":census}
