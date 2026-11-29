"""Exact pre-anchor reflected cap, tagged slots, and coverage registry."""
from collections import Counter
from itertools import product

HOSTS = ("L1","L2","L3","L4","H1","H2","H3","H4","L7","L8")
INTERIOR = ("L1","L2","L4","H1","H2","H3","H4")
PAIRS = (("L1","H1"),("L2","H2"),("L4","H4"))


def demands(vector):
    return dict(zip(INTERIOR,vector,strict=True)) | {"L3":1,"L7":1,"L8":1}


def size(quotas):
    return (sum(quotas.values())-2)//2


def palettes(n):
    return (tuple([(0,x) for x in range(n)]+[(0,n+2)]+[(1,x) for x in range(-3,n-2)]),
            tuple([(0,y) for y in range(n-4)]+[(0,n-3)]+[(1,y) for y in range(-3,n+2)]))


def destination(host,a,x):
    s=3-int(host[1:])
    b=a ^ host.startswith("H")
    return b,x+(s if b==0 else -s)


def required(quotas):
    return {3-int(host[1:]) for host in INTERIOR if quotas[host]==5}


def shape(quotas, mask):
    left,right = [quotas["H3"]],[]
    for i,(a,b) in enumerate(PAIRS):
        (left if mask & 1<<i else right).extend((quotas[a],quotas[b]))
    return tuple(sorted(left)),tuple(sorted(right))


def registry(targets,charge):
    ids = {tuple(map(tuple,t["cap"])):t["id"] for t in targets}
    if len(ids)!=336 or Counter(len(a) for a,_ in ids)!={1:70,3:130,5:108,7:28}:
        raise ValueError("physical registry census")
    coverage={}
    for v in product((1,3,5),repeat=7):
        charge(1)
        if 1 not in v:
            continue
        q=demands(v)
        relations={}
        for mask in range(8):
            charge(1)
            ident=ids[shape(q,mask)]
            relations.setdefault(ident,mask)
        coverage[v]=relations
    if len(coverage)!=2059 or set().union(*(set(r) for r in coverage.values()))!=set(ids.values()):
        raise ValueError("ordered placement census")
    return coverage
