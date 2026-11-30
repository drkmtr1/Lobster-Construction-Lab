"""Exact fresh tagged block operands and cap composition."""

from collections import Counter

from research.d253_size_six_cap import known, model
from research.d254_archived_donor.crosswalk import recover, require


PROJECTED={
    "617-24": (("L1",3,5),("L2",2,3),("L4",5,4),("H1",4,0),("H2",1,2),("H4",0,1)),
    "1626-7": (("L1",4,6),("L2",3,4),("L4",6,5),("H1",5,0),("H2",1,3),("H3",2,1),("H4",0,2)),
    "220-16": (("L1",2,4),("L2",6,7),("L4",7,6),("L5",5,3),("H1",4,2),("H2",0,5),("H4",3,0),("H5",1,1)),
}


def doubled(rows):
    return [(host,a,x,a ^ int(host.startswith("H")),y) for host,x,y in rows for a in (0,1)]


def validate(hosts, width, rows):
    require(bool(hosts) and len(set(hosts))==len(hosts) and width%len(hosts)==0, "exact shell support")
    slots=Counter((a,i) for a in (0,1) for i in range(width))
    require(Counter((a,x) for _,a,x,_,_ in rows)==Counter((b,y) for _,_,_,b,y in rows)==slots,
            "exact fresh outer blocks")
    require(Counter(h for h,*_ in rows)==Counter({h:2*width//len(hosts) for h in hosts}), "equal selective gains")
    for h,a,x,b,y in rows:
        k=int(h[1:])
        if h.startswith("L"):
            require(a==b and y-x==3-k,"actual low shell equation")
        else:
            require(a!=b and x+y==width-1-k,"actual high shell equation")


def apply(rows, hosts, width, shell, charge):
    validate(hosts,width,shell)
    n,before,old_marks=recover(rows,charge)
    carried=[(h,a,x+width,b,y+width) for h,a,x,b,y in rows]
    carried.extend((h,a, width-6-x if a else x,b,width-6-y if b else y) for h,a,x,b,y in shell)
    size,after,marks=recover(carried,charge)
    gains=Counter({h:2*width//len(hosts) for h in hosts})
    require(size==n+width and after==before+gains and
            all({c+width for c in cuts}<=set(marks[s]) for s,cuts in old_marks.items()),"selective transport and translated marks")
    return carried


def symbolic(support_plan):
    result={}
    for item in support_plan:
        support=item["id"]
        if support in PROJECTED:
            rows=PROJECTED[support]
            shell=doubled(rows)
            validate(item["hosts"],len(rows),shell)
            result[support]={1:shell}
    return result


def eligible(shells,support):
    levels=shells.get(support,{})
    return 1 in levels or {2,3}<=levels.keys()


def shift(rows,item,levels,even,charge):
    require(type(even) is int and even>=0 and even%2==0,"exact selective shift")
    half=even//2
    if half==0:
        return rows
    if 1 in levels:
        steps=[1]*half
    else:
        require(half>=2 and {2,3}<=levels.keys(),"support lacks compatible +4/+6 operands")
        steps=[3]*(half%2)+[2]*((half-3*(half%2))//2)
    for step in steps:
        rows=apply(rows,item["hosts"],step*len(item["hosts"]),levels[step],charge)
    return rows


def lift(rows, item, levels, charge):
    _,q,_=recover(rows,charge)
    new={h:v+2*(h in model.INTERIOR and v==5) for h,v in q.items()}
    enlarged=known.grow_to(rows,new,charge)
    selective=shift(enlarged,item,levels,4,charge)
    return known.shell(selective,charge)
