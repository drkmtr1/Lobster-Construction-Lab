"""Literal inverse geometry, band support, and frozen matched panels."""
from collections import Counter
from entry368 import sweep
from reduction372 import indices, projected, reduce_support


def recipes(record, meter):
    p=record["physical"]
    vertices=sorted(p["quotas"])
    core=[[vertices.index(u),vertices.index(v)] for u,v in p["core_edges"]]
    path=p["spine"]
    maps=[]
    for endpoint,spine in enumerate((path,path[::-1])):
        u=spine[0]
        v0=record["leaves"][u][0]
        neighbors={v:set() for v in [*vertices,v0]}
        for l,r in [*p["core_edges"],(v0,u)]:
            meter.charge("ops",3)
            neighbors[l].add(r)
            neighbors[r].add(l)
        parity,stack={v0:0},[v0]
        while stack:
            v=stack.pop()
            for w in sorted(neighbors[v]):
                meter.charge("ops")
                if w not in parity:
                    parity[w]=1-parity[v]
                    stack.append(w)
                else:
                    assert parity[w]!=parity[v]
        meter.charge("ops",16*len(neighbors)**2)
        m=len(vertices)
        others=sorted((v for v in vertices if v!=u),
                      key=lambda v:(parity[v],p["quotas"][v],v))
        comparator={v:i for i,v in enumerate([v0,*others,u])}
        for description,g in (("D290",sweep([v0,*spine],neighbors)),("comparison",comparator)):
            assert g[v0]==0 and g[u]==m and set(g.values())==set(range(m+1))
            h0=[g[v] for v in vertices]
            q=[p["quotas"][v]-int(v==u) for v in vertices]
            threshold=chain_thresholds(h0,core,m,meter)
            if description=="D290":
                assert threshold is not None
            maps.append({"endpoint":endpoint,"host":u,"v0":v0,"recipe":description,"g":h0,
                         "q":q,"threshold":threshold,"core_edges":core,"hosts":vertices})
    return maps


def chain_thresholds(g, edges, m, meter):
    intervals=sorted([*(tuple(sorted((g[u],g[v]))) for u,v in edges),(0,m)],
                     key=lambda pair:pair[1]-pair[0])
    previous=set()
    table=[0]*m
    for d,(a,b) in enumerate(intervals,1):
        meter.charge("ops",3*m)
        current=set(range(a+1,b+1))
        if b-a!=d or not previous<=current:
            return None
        [new]=current-previous
        table[new-1]=d
        previous=current
    return table


def all_widths(total,size,meter):
    def walk(remaining,depth,prefix):
        meter.charge("ops")
        if depth==1:
            yield (*prefix,remaining)
        else:
            for w in range(remaining+1):
                yield from walk(remaining-w,depth-1,(*prefix,w))
    return list(walk(total,size,()))


def band_inventory(widths, thresholds):
    shift=0
    low={}
    for i,w in enumerate(widths,1):
        if w:
            low[i]=i+shift
        shift+=w
    shift=0
    answer=[]
    for j in sorted(range(len(widths)),key=thresholds.__getitem__):
        w=widths[j]
        if w:
            d=thresholds[j]+shift
            answer.append((j+1,w,low[j+1],d))
        shift+=w
    return sorted(answer)


def band_maps(bands):
    labels,weights,slot={}, {}, {}
    for i,w,r,d in bands:
        for o in range(w):
            labels[r+o]=i
            weights[d+o]=i
            slot[d+o]=r+o
    return labels,weights,slot


def components(nodes, arcs, meter):
    nodes=tuple(nodes)
    ix={b:i for i,b in enumerate(nodes)}
    reach=[1<<i for i in range(len(nodes))]
    for a,b in arcs:
        meter.charge("ops")
        reach[ix[a]]|=1<<ix[b]
    for j in range(len(nodes)):
        for i in range(len(nodes)):
            meter.charge("ops")
            if (reach[i]>>j)&1:
                reach[i]|=reach[j]
    rest=set(nodes)
    out=[]
    for a in nodes:
        if a in rest:
            s=[b for b in nodes if (reach[ix[a]]>>ix[b])&(reach[ix[b]]>>ix[a])&1]
            meter.charge("ops",len(nodes))
            out.append(s)
            rest.difference_update(s)
    return out


def extremes(R,D,h,q,meter):
    meter.charge("ops",6*(len(q)+len(R)))
    order=sorted(range(len(h)),key=h.__getitem__)
    slots=[u for u in order for _ in range(q[u])]
    ascending,descending=slots,slots[::-1]
    return [word if sorted(abs(x-h[u]) for x,u in zip(R,word,strict=True))==D else None
            for word in (ascending,descending)]


def check_frame(layout,widths,key,meter):
    q=layout["q"]
    g=layout["g"]
    size=len(widths)
    prefixes=[0]
    for w in widths:
        prefixes.append(prefixes[-1]+w)
    meter.charge("ops",size*3+len(g)*4)
    h=[rank+prefixes[rank] for rank in g]
    m=size+prefixes[-1]
    old=[abs(h[u]-h[v]) for u,v in layout["core_edges"]]
    b_weights=[*old,m]
    res={"event":"frame","key":key,"h":h,"weights":b_weights}
    if len(set(b_weights))!=len(b_weights):
        res["reason"]="duplicate-stretched-spectrum"
        return res
    R=sorted(set(range(1,m+1))-set(h))
    D=sorted(set(range(1,m+1))-set(b_weights))
    assert len(R)==len(D)==sum(q)
    ds=set(D)
    meter.charge("ops",len(R)*len(h)+5*m)
    raw=[(x,d,u) for x in R for u,p in enumerate(h) if q[u] and (d:=abs(x-p)) in ds]
    xr,_,_=indices(raw,R,D,meter)
    proj=projected(R,D,xr,meter)
    full="hall" not in proj
    raw_projection={k:v for k,v in proj.items() if k!="component"}
    reduced=reduce_support(R,D,raw,q,h,meter)
    ext=extremes(R,D,h,q,meter)
    necessary=reduced["contradiction"] if full else ["raw-full-Hall",*proj["hall"]]
    res.update({"R":R,"D":D,"raw":raw,"raw_projection":raw_projection,"full":full,
                "reduction":reduced,"extremes":ext,"necessary":necessary})
    if layout["threshold"] is not None:
        bands=band_inventory(widths,layout["threshold"])
        la,db,_=band_maps(bands)
        assert sorted(la)==R and sorted(db)==D
        same=[triple for triple in raw if la[triple[0]]==db[triple[1]]]
        xr,_,_=indices(same,R,D,meter)
        own=projected(R,D,xr,meter)
        arc=Counter((la[x],db[d]) for x,d,_ in raw)
        meter.charge("ops",3*len(raw)+len(R)+len(D))
        res.update({"bands":bands,"own":"hall" not in own,
                    "own_projection":{k:v for k,v in own.items() if k!="component"},
                    "band_arcs":[[l,r,n] for (l,r),n in sorted(arc.items())],
                    "band_scc":components((b[0] for b in bands),arc,meter)})
    return res


def geometry(record,meter,emit):
    maps=recipes(record,meter)
    shapes=all_widths(sum(maps[0]["q"]),len(maps[0]["g"]),meter)
    emit({"event":"maps","layouts":maps,"menu":len(shapes)})
    facts={}
    offsets={}
    categories=Counter()
    for i,layout in enumerate(maps):
        for widths in shapes:
            meter.charge("geometry")
            key=(i,widths)
            row=check_frame(layout,widths,key,meter)
            offset=emit(row)
            if "R" not in row:
                categories["inadmissible"]+=1
                continue
            categories["admissible"]+=1
            categories[layout["recipe"]+"-admissible"]+=1
            if row["necessary"]:
                categories["necessary-rejection"]+=1
            if row["full"]:
                categories["full-projected"]+=1
            if "bands" in row:
                categories["nested"]+=1
                categories["own-projected" if row["own"] else "own-projected-negative"]+=1
            ext=tuple(word is not None for word in row["extremes"])
            if any(ext):
                categories["extremal-success"]+=1
            facts[key]={"full":row["full"],"necessary":row["necessary"] is not None,
                        "ext":ext,"D":tuple(row["D"]),"own":row.get("own"),
                        "scc":max(map(len,row["band_scc"]),default=0) if "band_scc" in row else None}
            offsets[key]=offset
    panel=select_panels(facts,maps,shapes,meter,emit)
    panel["offsets"]=[offsets[k] for k in panel["keys"]]
    return maps,panel,dict(categories)


def select_panels(facts,maps,shapes,meter,emit):
    qualified={c:[] for c in "ABC"}
    for i,layout in enumerate(maps):
        if layout["threshold"] is None:
            continue
        for a in shapes:
            for j,n in enumerate(a[:-1]):
                meter.charge("comparisons")
                if not n:
                    continue
                meter.charge("ops",len(a)*2)
                b=list(a)
                b[j]-=1
                b[j+1]+=1
                left,right=(i,tuple(b)),(i,a)
                fa,fb=facts.get(left),facts.get(right)
                if fa is None or fb is None:
                    continue
                if fa["full"] and fb["full"] and fa["own"]!=fb["own"]:
                    qualified["A"].append((left,right))
                if not fa["necessary"] and not fb["necessary"] and (fa["ext"],fa["scc"])!=(fb["ext"],fb["scc"]):
                    qualified["B"].append((left,right))
    for i in (0,2):
        for width in shapes:
            meter.charge("comparisons")
            left,right=(i,width),(i+1,width)
            fa,fb=facts.get(left),facts.get(right)
            if fa is not None and fb is not None and fa["full"] and fb["full"] and (fa["ext"],fa["D"])!=(fb["ext"],fb["D"]):
                qualified["C"].append((left,right))
    used=set()
    pairs={}
    for cat,menu in qualified.items():
        meter.charge("ops",1+len(menu)*max(1,len(menu).bit_length()))
        selected=[]
        blocked=0
        for a,b in sorted(menu):
            meter.charge("ops")
            if a in used or b in used:
                blocked+=1
            elif len(selected)<2:
                selected.append((a,b))
                used.update((a,b))
        pairs[cat]={"qualifying":len(menu),"selected":selected,"visited_blocked":blocked}
    singles={}
    for cat in ("extremal","cross-required"):
        selected=[]
        total=0
        for key,f in facts.items():
            meter.charge("ops")
            if f["own"] is None:
                continue
            ext=any(f["ext"])
            if (cat=="extremal" and ext) or (cat=="cross-required" and not ext and f["full"] and not f["own"]):
                total+=1
                if len(selected)<2 and key not in used:
                    selected.append(key)
                    used.add(key)
        singles[cat]={"qualifying":total,"selected":selected}
    assert len(used)<=16
    return {"pairs":pairs,"additional":singles,"keys":sorted(used)}
