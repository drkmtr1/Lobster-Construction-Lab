"""Size-seven terminal cap resource and exact named-side model."""

INTERIOR = ("L1","L2","L4","L5","L6","L7","H1","H2","H3","H4","H5","H6","H7")
HOSTS = INTERIOR + ("L3","L10","L11")
PAIRS = tuple((f"L{k}",f"H{k}") for k in (1,2,4,5,6,7))


def demands(vector):
    return dict(zip(INTERIOR,vector,strict=True)) | {"L3":1,"L10":1,"L11":1}


def size(quotas):
    return (sum(quotas.values())-2)//2


def palettes(n):
    return (tuple([(0,x) for x in (*range(n),n+2)]+[(1,x) for x in range(-6,n-5)]),
            tuple([(0,y) for y in (*range(n-7),n-6)]+[(1,y) for y in range(-6,n+2)]))


def offset(host):
    return (3 if host.startswith("L") else 6)-int(host[1:])


def destination(host,lane,x):
    b=lane ^ int(host.startswith("H"))
    return b,x+(offset(host) if b==0 else -offset(host))


def required(quotas):
    return {offset(h) for h in INTERIOR if quotas[h]==5}


def sides(mask):
    left,right=["H3"],[]
    for k,pair in enumerate(PAIRS):
        (left if mask>>k&1 else right).extend(pair)
    return left,right


def shape(quotas,mask):
    return tuple(tuple(sorted(quotas[h] for h in part)) for part in sides(mask))
