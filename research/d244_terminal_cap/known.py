"""Constructive seeds from retained audited operands and fixed hand templates."""
import json
from hashlib import sha256
from itertools import product

from . import audit
from .model import INTERIOR, demands, destination, size

# Each entry is (host, tags, reflected input, reflected weight).
EXPLICIT = (
    """
L4 LL 1 0
H3 LU 0 0
H3 UL 1 1
L7 UU -3 1
L1 UU 0 -2
L2 UU -2 -3
L3 UU -1 -1
H4 LU 2 3
H2 LU 3 2
H3 LU 4 4
H3 LU 5 5
H1 LU 8 6
H3 UL 3 3
L8 UU 2 7
""",
    """
L3 UU -3 -3
H1 UL -2 0
H1 UL -1 1
L4 LL 4 3
L2 UU 0 -1
L7 UU 1 5
L8 UU 2 7
L1 UU 3 1
H1 LU 0 -2
H1 LU 8 6
H1 LU 5 3
H2 LU 1 0
H3 LU 2 2
H4 LU 3 4
""",
    """
L3 UU -3 -3
L4 UU -2 -1
L4 UU -1 0
L1 UU 0 -2
L7 UU 1 5
L8 UU 2 7
L2 UU 3 2
L4 LL 1 0
L4 LL 2 1
L4 LL 4 3
H4 LU 0 1
H3 LU 3 3
H2 LU 5 4
H1 LU 8 6
""",
    """
L3 UU -3 -3
L7 UU -2 2
L2 UU -1 -2
L4 UU 0 1
L8 UU 1 6
L1 UU 2 0
L4 LL 1 0
L4 LL 3 2
H1 LU 7 5
H2 LU 0 -1
H3 LU 4 4
H4 LU 2 3
""",
)
ARCHIVE = "evidence/runs/d242-binary-interior-kernel-001"


def table(text):
    return tuple((h,int(tags[0]=="U"),int(x),int(tags[1]=="U"),int(y))
                 for h,tags,x,y in (line.split() for line in text.strip().splitlines()))


def retained_cap(root,index):
    p=root/ARCHIVE/f"candidate-{index:03d}.json"
    data=json.loads(p.read_bytes())
    n=(len(data["rows"])-2)//2
    def reflect(pair):
        tag,x=pair
        return (1,2*n-4-x) if tag=="U" else (0,x)
    return tuple((h+str(k),*reflect(i),*reflect(w)) for (h,k),i,w in data["rows"])


def at(rows,c,inserted,delta):
    return (tuple(r for r in rows if r[2]<c)+tuple(inserted)
            +tuple((h,a,x+delta,b,y+delta) for h,a,x,b,y in rows if x>=c))


def loop(rows,host,c):
    return at(rows,c,((host,a,c,*destination(host,a,c)) for a in range(2)),1)


def excursion(rows,c):
    return at(rows,c,(("L4",0,c,0,c-1),("H3",1,c,0,c),
                      ("L4",1,c+1,1,c+2),("H3",0,c+1,1,c+1)),2)


def quotas(rows):
    from collections import Counter
    return dict(Counter(h for h,*_ in rows))


def seeds(root):
    for i in range(16):
        yield f"D242-{i:03d}",retained_cap(root,i)
    for i,words in enumerate(EXPLICIT):
        yield f"hand-{i+1}",table(words)
    yield "D242-008-neutral-bridge",excursion(retained_cap(root,8),1)
    for i in (33,35,41,43):
        path=root/"evidence/runs/d229-homogeneous-pair-finite-kernel-001/records"/f"key-{i:04d}.json"
        data=json.loads(path.read_bytes())
        n=(len(data["rows"])-2)//2
        def reflected(pair):
            tag,x=pair
            return (1,2*n-4-x) if tag=="U" else (0,x)
        yield f"D229-{i:04d}",tuple((h+str(k),*reflected(a),*reflected(b))
                                    for (h,k),a,b in data["rows"])
    # H3 triple and exactly one mixed pair, with zero, one or two triple free pairs.
    focused=table(EXPLICIT[0])
    removed={("H3",0,0,1,0),("H3",1,1,0,1)}
    yield "hand-H3-mixed-0",tuple(r for r in focused if r not in removed)+(
        ("L2",0,0,0,1),("L2",1,1,1,0))
    bridge=table("""
L2 LL 1 2
L2 UU 3 2
L4 LL 2 1
L4 UU 2 3
H4 LU 3 4
H4 UL 1 0
""")
    yield "hand-H3-mixed-1",at(retained_cap(root,8),1,bridge,3)
    yield "hand-H3-mixed-2",table("""
L1 UU 1 -1
L2 UU -1 -2
L3 UU -3 -3
L7 UU -2 2
L8 UU 6 11
L4 LL 2 1
H1 LU 12 10
H2 LU 1 0
H4 LU 0 1
L1 LL 5 7
L1 UU 7 5
L2 LL 3 4
L2 UU 4 3
L4 LL 4 3
L4 UU 3 4
H2 LU 7 6
H2 LU 9 8
H4 LU 6 7
H4 LU 8 9
H3 UL 0 0
H3 UL 2 2
H3 UL 5 5
""")


def symbolic(root,charge,covered):
    for proof,seed in seeds(root):
        qs=quotas(seed)
        _,marks=audit.verify(seed,qs,charge,need=False)
        choices=[range(q,6,2) if 3-int(h[1:]) in marks else (q,)
                 for h,q in ((h,qs[h]) for h in INTERIOR)]
        for v in product(*choices):
            charge(1)
            if 1 not in v or covered(v):
                continue
            rows=seed
            cuts=dict(marks)
            for h,target in zip(INTERIOR,v,strict=True):
                s=3-int(h[1:])
                for _ in range((target-qs[h])//2):
                    c=cuts[s]
                    charge(len(rows))
                    rows=loop(rows,h,c)
                    cuts={t:(x+1 if x>c else x) for t,x in cuts.items()}
            q=demands(v)
            if any(q[h]==5 and 3-int(h[1:]) not in cuts for h in INTERIOR):
                continue
            yield v,rows,proof


def lifted(rows,q,auxiliary,charge):
    _,cuts=audit.verify(rows,q,charge)
    for h in INTERIOR:
        if q[h]==5:
            s=3-int(h[1:])
            c=cuts[s]
            charge(len(rows))
            rows=loop(rows,h,c)
            cuts={t:(x+1 if x>c else x) for t,x in cuts.items()}
    middle={h:value+2*(h in INTERIOR and value==5) for h,value in q.items()}
    audit.verify(rows,middle,charge,need=False)
    charge(len(rows)+2*len(auxiliary))
    result=[(h,a,x+7,b,y+7) for h,a,x,b,y in rows]
    for h,x,y in auxiliary:
        if h.startswith("L"):
            result.extend(((h,0,x,0,y),(h,1,3-x,1,3-y)))
        else:
            result.extend(((h,0,x,1,3-y),(h,1,3-x,0,y)))
    new={h:value+2*(h in INTERIOR) for h,value in middle.items()}
    audit.verify(result,new,charge,need=False)
    return tuple(result),new
