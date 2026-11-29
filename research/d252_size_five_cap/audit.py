"""Independent endpoint and cut reconstruction from exact complete rows."""
from collections import Counter

from .model import HOSTS, INTERIOR


def coordinates(n):
    # Complements of the actual unreflected transported F=11 source palettes.
    width=11+2*n
    old_i=set(range(n,n+11))-{n+2,n+10}
    old_w=set(range(n-5,n+6))-{n-4,n+5}
    def tagged(value, threshold):
        if value<threshold:
            return 0,value
        return 1,11+2*n-5-value
    inputs={tagged(x,11+n-1):x for x in range(width) if x not in old_i}
    output={tagged(x,11+n-6):x for x in range(width) if x not in old_w}
    return inputs,output


def pending(rows,outputs,c):
    used={(b,y) for _,a,x,b,y in rows if x<c}
    p={(b,y-c) for b,y in outputs if y<c and (b,y) not in used}
    s={(b,y-c) for b,y in used if y>=c}
    return p,s


def sigma(s):
    a=0 if s>=0 else 1
    return ({(1-a,x) for x in range(-abs(s),0)},
            {(a,x) for x in range(abs(s))})


def at_mark(rows,outputs,n,c,s,charge):
    charge(len(rows)+len(outputs))
    if (type(c) is not int or not 0<=c<=n-5
            or any((tag,c+y) not in outputs for side in sigma(s) for tag,y in side)):
        raise ValueError("absent output or invalid pre-anchor splice boundary")
    if pending(rows,outputs,c)!=sigma(s):
        raise ValueError("false mark")


def verify(rows,quota,charge,need=True):
    if (set(quota)!=set(HOSTS) or any(type(v) is not int or v<=0 for v in quota.values())
            or any(type(v) is not int or v not in (0,1) for _,a,x,b,y in rows for v in (a,b))
            or any(type(v) is not int for _,a,x,b,y in rows for v in (x,y))):
        raise ValueError("exact row integer or host domain")
    n=(sum(quota.values())-2)//2
    inputs,outputs=coordinates(n)
    charge(6*len(rows))
    if (Counter(h for h,*_ in rows)!=Counter(quota)
            or Counter((a,x) for h,a,x,b,y in rows)!=Counter(inputs.keys())
            or Counter((b,y) for h,a,x,b,y in rows)!=Counter(outputs.keys())):
        raise ValueError("actual demands or tagged inventories")
    m=35+2*n
    for h,a,x,b,y in rows:
        k=int(h[1:])
        center=k if h.startswith("L") else m-k
        if abs(14+inputs[a,x]-center)-11!=outputs[b,y]:
            raise ValueError("actual endpoint equation")
    marks={}
    for c in range(n-4):
        charge(len(rows)+len(outputs))
        state=pending(rows,outputs,c)
        for s in (-2,-1,0,1,2,3):
            if s not in marks and state==sigma(s):
                marks[s]=c
    demanded={(3 if h.startswith("L") else 4)-int(h[1:]) for h in INTERIOR if quota[h]==5}
    if need and not demanded<=marks.keys():
        raise ValueError("required marked offsets absent")
    return n,marks
