"""Independent actual raw endpoint and marked-cut audit."""

from collections import Counter

from .model import HOSTS, INTERIOR


def require(condition,message):
    if not condition:
        raise ValueError(message)


def resources(n,F=11):
    retained_i=set(range(n,n+F))-{n+2,n+F-1}
    retained_w=set(range(n-7,n-7+F))-{n-6,n+F-8}
    turn=F+2*n-7

    def remaining(taken, border):
        return {(0,index) if index<border else (1,turn-index):index
                for index in range(F+2*n) if index not in taken}

    return remaining(retained_i,F+n-1),remaining(retained_w,F+n-8)


def verify(rows,quota,charge,required=(),F=11):
    require(F>=11 and len(rows)>=16 and len(rows)%2==0 and set(quota)==set(HOSTS)
            and all(type(q) is int and q>0 for q in quota.values()),"exact audited dimensions")
    n=(len(rows)-2)//2
    actual_i,actual_w=resources(n,F)
    demand=Counter()
    inp,out=set(),set()
    for h,a,i,b,w in rows:
        require(h in HOSTS and all(type(x) is int for x in (a,i,b,w)) and (a,i) in actual_i and (b,w) in actual_w
                and (a,i) not in inp and (b,w) not in out,"actual canonical tagged endpoint and uniqueness")
        inp.add((a,i))
        out.add((b,w))
        demand[h]+=1
        x,y=actual_i[a,i],actual_w[b,w]
        k=int(h[1:])
        h_low=h.startswith("L")
        require((a==b)==h_low and (y-x==3-k if h_low else x+y==F+2*n-1-k),"actual raw cap row equation")
        charge(8)
    require(inp==actual_i.keys() and out==actual_w.keys() and demand==Counter(quota),"exact complete size-seven resources")
    marks={}
    for c in range(n-6):
        used={(b,w) for _,_,i,b,w in rows if i<c}
        behind={(b,w) for b,w in actual_w if w<c}
        free,claimed=behind-used,used-behind
        charge(2*len(rows)+10)
        for s in range(-4,6):
            lane=int(s<0)
            if free=={(1-lane,x) for x in range(c-abs(s),c)} and claimed=={(lane,x) for x in range(c,c+abs(s))}:
                marks.setdefault(s,[]).append(c)
    require(set(required)<=marks.keys(),"missing actual marked growth boundary")
    return n,marks
