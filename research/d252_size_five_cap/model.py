"""Exact resource and physical type definitions for the widened movable cap."""
from itertools import product


INTERIOR = ("L1","L2","L4","L5","H1","H2","H3","H4","H5")
HOSTS = INTERIOR + ("L3","L8","L9")
PAIRS = (("L1","H1"),("L2","H2"),("L4","H4"),("L5","H5"))


def demands(vector):
    return dict(zip(INTERIOR,vector,strict=True)) | {"L3":1,"L8":1,"L9":1}


def size(quotas):
    return (sum(quotas.values())-2)//2


def palettes(n):
    return (tuple([(0,x) for x in (*range(n),n+2)]+[(1,x) for x in range(-4,n-3)]),
            tuple([(0,y) for y in (*range(n-5),n-4)]+[(1,y) for y in range(-4,n+2)]))


def offset(host):
    return (3 if host.startswith("L") else 4)-int(host[1:])


def destination(host,a,x):
    b=a ^ host.startswith("H")
    return b,x+(offset(host) if b==0 else -offset(host))


def required(quotas):
    return {offset(h) for h in INTERIOR if quotas[h]==5}


def cap_roles(mask):
    sides = (["H3"], [])
    for k,pair in enumerate(PAIRS):
        sides[0 if mask & 1<<k else 1].extend(pair)
    return sides


def shape(quotas,mask):
    return tuple(tuple(sorted(quotas[h] for h in side)) for side in cap_roles(mask))


def registry(targets,charge):
    by_key = {tuple(map(tuple,t["cap"])):t["id"] for t in targets}
    relations = {}
    for vector in product((1,3,5),repeat=9):
        if 1 not in vector:
            continue
        quotas=demands(vector)
        charge(17)
        options = {}
        for mask in range(16):
            options.setdefault(by_key[shape(quotas,mask)],mask)
        relations[vector] = options
    return relations
