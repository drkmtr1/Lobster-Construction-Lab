"""Exact restricted palettes and a compressed physical relation."""
from itertools import product

INTERIOR = ("L1","L2","L4","L5","L6","H1","H2","H3","H4","H5","H6")
HOSTS = INTERIOR + ("L3","L9","L10")
PAIRS = (("L1","H1"),("L2","H2"),("L4","H4"),("L5","H5"),("L6","H6"))


def demands(vector):
    return dict(zip(INTERIOR, vector, strict=True)) | {"L3":1,"L9":1,"L10":1}


def enumeration():
    return (v for v in product((1,3,5), repeat=11) if 1 in v)


def size(q):
    return (sum(q.values())-2)//2


def palettes(n):
    return (tuple([(0,x) for x in (*range(n),n+2)]+[(1,x) for x in range(-5,n-4)]),
            tuple([(0,y) for y in (*range(n-6),n-5)]+[(1,y) for y in range(-5,n+2)]))


def offset(host):
    return (3 if host.startswith("L") else 5)-int(host[1:])


def destination(host,lane,x):
    b=lane ^ host.startswith("H")
    return b,x+(offset(host) if b==0 else -offset(host))


def required(q):
    return {offset(host) for host in INTERIOR if q[host]==5}


def cap_roles(mask):
    sides=(["H3"],[])
    for k,pair in enumerate(PAIRS):
        sides[0 if mask & (1<<k) else 1].extend(pair)
    return sides


def shape(q,mask):
    return tuple(tuple(sorted(q[h] for h in side)) for side in cap_roles(mask))


def signature(v):
    # H3 plus five within-pair unoriented multiset slots. Pair side masks
    # range over every subset, so this quotients only the side-count image.
    l1,l2,l4,l5,l6,h1,h2,h3,h4,h5,h6=v
    pairs=((l1,h1),(l2,h2),(l4,h4),(l5,h5),(l6,h6))
    return h3,tuple(sorted(tuple(sorted(pair)) for pair in pairs))


class Relation:
    def __init__(self, targets, charge):
        self.by_key={tuple(map(tuple,t["cap"])):t["id"] for t in targets}
        self.cache={}
        self.charge=charge

    def ids(self,v):
        key=signature(v)
        if key not in self.cache:
            self.charge(33)
            self.cache[key]=frozenset(self.masks(v))
        return self.cache[key]

    def masks(self,v):
        self.charge(32)
        q=demands(v)
        result={}
        for mask in range(32):
            result.setdefault(self.by_key[shape(q,mask)],mask)
        return result
