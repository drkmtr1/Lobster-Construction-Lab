"""Raw physical word enumeration and canonical circulation statistics."""
from collections import Counter
from circulation375 import band_maps, components


def circulation(R,D,h,assignment,bands,meter):
    lb,db,ownslot=band_maps(bands)
    used=Counter()
    signed=Counter()
    net=Counter()
    permutation={}
    weights=[]
    for x,u in zip(R,assignment,strict=True):
        d=abs(x-h[u])
        a,b=lb[x],db[d]
        weights.append(d)
        used[a,b]+=1
        signed[u,1 if x>h[u] else -1]+=1
        if a!=b:
            net[u,a]-=1
            net[u,b]+=1
        permutation[x]=ownslot[d]
        meter.charge("ops",10)
    scc=components((b[0] for b in bands),used,meter)
    cycles=[]
    unvisited=set(R)
    for first in R:
        if first not in unvisited:
            continue
        cycle=[]
        x=first
        while x in unvisited:
            meter.charge("ops")
            unvisited.remove(x)
            cycle.append(x)
            x=permutation[x]
        assert x==first
        cycles.append(cycle)
    return {"crossing":sum(n for (a,b),n in used.items() if a!=b),
            "arcs":[[a,b,n] for (a,b),n in sorted(used.items())],
            "used_scc":scc,"cycles":cycles,
            "signed_loads":[[u,sign,n] for (u,sign),n in sorted(signed.items())],
            "net_cross_load":[[u,b,n] for (u,b),n in sorted(net.items()) if n],
            "literal_weights":weights}


def raw_words(R,D,raw,quota,meter,observe):
    options={x:[] for x in R}
    for x,d,u in raw:
        meter.charge("ops")
        options[x].append((d,u))
    need=sum(1<<d for d in D)
    remaining=list(quota)
    word=[]

    def dfs(i,used):
        meter.charge("prefixes")
        if i==len(R):
            assert used==need and not any(remaining)
            observe(tuple(word))
            return 1
        total=0
        for d,u in options[R[i]]:
            meter.charge("options")
            weight=1<<d
            if remaining[u] and not used&weight:
                remaining[u]-=1
                word.append(u)
                total+=dfs(i+1,used|weight)
                word.pop()
                remaining[u]+=1
        return total
    return dfs(0,0)


def reconstruct(record,layout,R,h,assignment):
    names=layout["hosts"]
    chosen=layout["v0"]
    pool={u:[] for u in names}
    labels={u:x for u,x in zip(names,h,strict=True)}
    labels[chosen]=0
    for x,u in zip(R,assignment,strict=True):
        pool[names[u]].append(x)
    for u,xs in pool.items():
        pendants=[v for v in record["leaves"][u] if v!=chosen]
        labels.update(zip(pendants,xs,strict=True))
    return labels


def count_frame(record,layout,frame,meter,check):
    R,D,h=frame["R"],frame["D"],frame["h"]
    bands=frame.get("bands")
    groups={}
    layer=Counter()

    def capture(assignment):
        meter.charge("ops",len(R)+1)
        if bands is not None:
            stats=circulation(R,D,h,assignment,bands,meter)
            crossing=stats["crossing"]
            layer[crossing]+=1
            sig=(crossing,tuple(map(tuple,stats["used_scc"])),tuple(sorted(map(len,stats["cycles"]))),
                 tuple(map(tuple,stats["signed_loads"])),tuple(map(tuple,stats["net_cross_load"])))
        else:
            stats=None
            sig=()
        group=groups.get(sig)
        if group:
            group["count"]+=1
            return
        meter.charge("ops",8*len(record["graph"]["vertices"]))
        labels=reconstruct(record,layout,R,h,assignment)
        checked=check(labels)
        assert checked["valid"], checked
        groups[sig]={"count":1,"host_word":assignment,"named_labels":labels,"statistics":stats}

    total=raw_words(R,D,frame["raw"],layout["q"],meter,capture)
    assert sum(g["count"] for g in groups.values())==total
    if bands is not None:
        assert sum(layer.values())==total and not layer[1]
        if not frame["own"]:
            assert layer[0]==0
    if any(word is not None for word in frame["extremes"]):
        assert total==1
    return {"N_h":total,"parity":total%2,"crossings":dict(sorted(layer.items())) if bands is not None else None,
            "representatives":list(groups.values())}
