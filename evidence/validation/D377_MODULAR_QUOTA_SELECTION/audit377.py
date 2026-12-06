"""Independent D377 retained-evidence audit.

Reads one or more sealed cases under one native process, verifies recorded
framing and selected literal evidence, and never searches or counts anew.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT=Path.cwd()
D=ROOT/"evidence"/"validation"/"D377_MODULAR_QUOTA_SELECTION"
SUPPORT=D.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
sys.path[:0]=[str(ROOT),str(SUPPORT)]
from lcl.verify import verify_certificate, verify_graph
from support366 import Native

REGISTRY=json.loads("{\"A-Q7\":{\"sha\":\"5b64794cd1cafb6bcb83067893ed6158c263d10cbae5d7ca5f4f3621d587df1c\",\"k\":8,\"n\":15,\"N\":7,\"menu\":1716,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"caseSize\":324,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p2\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"b1\",\"b2\",\"b3\"],\"qu\":[1,0,0,0,1,2,2,1]},\"A-Q8a\":{\"sha\":\"6db5be741966fafea529c35a8149ce1a85875d0f3ccc210a133ca07b4a6f32f4\",\"k\":8,\"n\":16,\"N\":8,\"menu\":3432,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"caseSize\":349,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p2\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"b1\",\"b2\",\"b3\"],\"qu\":[1,0,1,0,1,2,2,1]},\"A-Q8b\":{\"sha\":\"91ec8a81f56a0985be72c5cbea9097990492b4a0503ed8fdcf5d41c73f57bbf0\",\"k\":8,\"n\":16,\"N\":8,\"menu\":3432,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"caseSize\":349,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"l:b1:2\"],[\"b1\",\"p2\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b1:2\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"b1\",\"b2\",\"b3\"],\"qu\":[1,0,0,0,1,3,2,1]},\"A-Q9\":{\"sha\":\"3405bcffe4a1419dbea0ac93990e95fe053d02ac21dcdb5164061c2b1840b867\",\"k\":8,\"n\":17,\"N\":9,\"menu\":6435,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"caseSize\":374,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"l:b1:2\"],[\"b1\",\"p2\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b1:2\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"b1\",\"b2\",\"b3\"],\"qu\":[1,0,1,0,1,3,2,1]},\"B-Q7\":{\"sha\":\"6b3c1cedb263a825d1a7408bf03bc90a37b54cc98d2e3298d00e2904ed5bd1ac\",\"k\":8,\"n\":15,\"N\":7,\"menu\":1716,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"caseSize\":324,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"b1\",\"b2\",\"b3\"],\"qu\":[1,0,0,0,1,2,2,1]},\"B-Q8a\":{\"sha\":\"d7a092e9734697bfffc9a1d96f24a43ad0b768113ea962860b2018ea8b106f0f\",\"k\":8,\"n\":16,\"N\":8,\"menu\":3432,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"caseSize\":349,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"b1\",\"b2\",\"b3\"],\"qu\":[1,0,1,0,1,2,2,1]},\"B-Q8b\":{\"sha\":\"9ece3f82aba0241c494099237cb4523f63b1db127989d31ab14bc8a1b07f04ad\",\"k\":8,\"n\":16,\"N\":8,\"menu\":3432,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"caseSize\":349,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"l:b1:2\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b1:2\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"b1\",\"b2\",\"b3\"],\"qu\":[1,0,0,0,1,3,2,1]},\"B-Q9\":{\"sha\":\"45c377583b1ba6f9b8822b01f973faaaf8cc3fc33fe7a46a3d8c7ba42baee12a\",\"k\":8,\"n\":17,\"N\":9,\"menu\":6435,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"caseSize\":374,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"l:b1:2\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b1:2\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"b1\",\"b2\",\"b3\"],\"qu\":[1,0,1,0,1,3,2,1]},\"C-Q10a\":{\"sha\":\"a2d0ee5139641eb102dd26313a5897bb95e554d64c257e1fd5d02b6bfa08a450\",\"k\":5,\"n\":15,\"N\":10,\"menu\":715,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\"],\"caseSize\":348,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"l:p0:0\",\"p0\"],[\"l:p0:1\",\"p0\"],[\"l:p1:0\",\"p1\"],[\"l:p1:1\",\"p1\"],[\"l:p2:0\",\"p2\"],[\"l:p2:1\",\"p2\"],[\"l:p3:0\",\"p3\"],[\"l:p3:1\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"vertices\":[\"b1\",\"l:b1:0\",\"l:b1:1\",\"l:p0:0\",\"l:p0:1\",\"l:p1:0\",\"l:p1:1\",\"l:p2:0\",\"l:p2:1\",\"l:p3:0\",\"l:p3:1\",\"p0\",\"p1\",\"p2\",\"p3\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"b1\"],\"qu\":[2,2,2,2,2]},\"C-Q10b\":{\"sha\":\"eb2f607f0a033e9f54de0c1752eb34bce97bdef13cb5383624d6a34238f58866\",\"k\":5,\"n\":15,\"N\":10,\"menu\":715,\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\"],\"caseSize\":348,\"expect\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"l:b1:2\"],[\"b1\",\"p1\"],[\"l:p0:0\",\"p0\"],[\"l:p0:1\",\"p0\"],[\"l:p1:0\",\"p1\"],[\"l:p2:0\",\"p2\"],[\"l:p2:1\",\"p2\"],[\"l:p3:0\",\"p3\"],[\"l:p3:1\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"vertices\":[\"b1\",\"l:b1:0\",\"l:b1:1\",\"l:b1:2\",\"l:p0:0\",\"l:p0:1\",\"l:p1:0\",\"l:p2:0\",\"l:p2:1\",\"l:p3:0\",\"l:p3:1\",\"p0\",\"p1\",\"p2\",\"p3\"]},\"hostOrder\":[\"p0\",\"p1\",\"p2\",\"p3\",\"b1\"],\"qu\":[2,1,2,2,3]}}")

MIB=1<<20
CAPS=dict(geometry=30_000,comparisons=600_000,ops=2_000_000_000,counted=24,
          prefixes=25_000_000,options=225_000_000,raw=256*MIB,cpu=1800,wall=2400,read=768*MIB,write=768*MIB)
CLOSURE={"read":2*MIB,"write":2*MIB,"cpu":0.75,"wall":0.75}

def need(value, detail):
    if not value:
        raise ValueError(detail)

def packed(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")

def check_original(record,c):
    spec=REGISTRY[c]
    P=record["physical"]
    G=record["graph"]
    need(P["case"]==c and P["spine"]==G["spine"]==spec["spine"]
         and G["vertices"]==spec["expect"]["vertices"]
         and P["edges"]==G["edges"]==spec["expect"]["edges"],"independent named original geometry")
    q=dict(zip(spec["hostOrder"],spec["qu"],strict=True))
    need(P["quotas"]==q and len(q)==spec["k"] and sum(q.values())==spec["N"],"independent actual quotas")
    need(record["leaves"]=={u:[f"l:{u}:{j}" for j in range(q[u])] for u in q},"actual named original pendants")
    ce=[e for e in G["edges"] if all(u in q for u in e)]
    need(ce==P["core_edges"] and len(ce)==spec["k"]-1,"actual induced core incidence sequence")
    literal=packed(spec["expect"])+b"\n"
    need(sha256(literal).hexdigest()==spec["sha"]==record["independent_graph_sha256"]
         and len(literal)==spec["caseSize"] and sha256(packed(P)).hexdigest()==record["digest"],
         "independent canonical graph and physical digest")
    checked=verify_graph(G)
    need(checked["valid"],"unchanged graph checker")
    return checked["graph_digest"]

def layout_from_original(P,endpoint,recipe):
    hosts=sorted(P["quotas"])
    spine=P["spine"]
    need(endpoint in (spine[0],spine[-1]),"actual endpoint")
    v0=f"l:{endpoint}:0"
    need(sorted((v0,endpoint)) in P["edges"],"actual maximum-debit incidence")
    k=len(hosts)
    base_edges=P["core_edges"]+[sorted((v0,endpoint))]
    neighbors={v:set() for v in hosts+[v0]}
    for u,v in base_edges:
        neighbors[u].add(v)
        neighbors[v].add(u)
    path=[v0]+(spine if endpoint==spine[0] else spine[::-1])
    if recipe=="D290":
        g={v0:0}
        available=list(range(1,k+1))
        for i,u in enumerate(path):
            children=sorted(neighbors[u]-set(path))+path[i+1:i+2]
            for v in children:
                g[v]=available.pop(-1 if i%2==0 else 0)
        need(not available and g[endpoint]==k,"independent alternating-end sweep")
    elif recipe=="comparison":
        dist={v0:0}
        stack=[v0]
        while stack:
            u=stack.pop()
            for v in neighbors[u]:
                if v not in dist:
                    dist[v]=dist[u]+1
                    stack.append(v)
        rest=sorted((u for u in hosts if u!=endpoint),key=lambda u:(dist[u]%2,P["quotas"][u],u))
        g={u:i for i,u in enumerate([v0,*rest,endpoint])}
    else:
        raise ValueError(("unknown rank recipe",recipe))
    Q=dict(P["quotas"])
    Q[endpoint]-=1
    need(sorted(g.values())==list(range(k+1)) and sum(Q.values())==sum(P["quotas"].values())-1,
         "raw rank or endpoint debit")
    if recipe=="D290":
        spans={abs(g[u]-g[v]):tuple(sorted((g[u],g[v]))) for u,v in base_edges}
        need(set(spans)==set(range(1,k+1)),"literal raw nested spectrum")
        thresholds=[]
        anchors={}
        by_rank={i:hosts.index(u) for u,i in g.items() if u!=v0}
        for r in range(1,k+1):
            cross=sorted(d for d,(lo,hi) in spans.items() if lo<r<=hi)
            need(cross and cross==list(range(cross[0],k+1)),"raw cut does not cross a suffix")
            d=cross[0]
            thresholds.append(d)
            lo,hi=spans[d]
            if d==1:
                a=g[path[-2]]
                need(a in (lo,hi) and hi==lo+1,"actual terminal active sweep vertex")
            else:
                low,high=spans[d-1]
                need((low==lo+1 and high==hi) or (low==lo and high==hi-1),"actual nested edge intervals")
                a=hi if lo<low else lo
            anchors[r]=by_rank[a]
    else:
        thresholds=anchors=None
    return {"g":g,"hosts":hosts,"v0":v0,"Q":Q,"thresholds":thresholds,"anchors":anchors,"base_edges":base_edges}

def derive_geometry(base,P,widths):
    k=len(base["hosts"])
    N=sum(P["quotas"].values())
    need(len(widths)==k and all(type(w) is int and w>=0 for w in widths) and sum(widths)==N-1,"literal width key")
    g,v0=base["g"],base["v0"]
    h={u:i+sum(widths[:i]) for u,i in g.items()}
    m=k+N-1
    need(h[v0]==0 and max(h.values())==m and len(set(h.values()))==k+1,"injected core coordinates and max debit")
    W=[abs(h[u]-h[v]) for u,v in base["base_edges"]]
    need(len(W)==k and all(1<=w<=m for w in W),"actual fixed edge weights")
    geom={**base,"h":h,"W":W,"m":m}
    if len(set(W))!=len(W):
        return geom
    R=sorted(set(range(m+1)).difference(h.values()))
    Df=sorted(set(range(1,m+1)).difference(W))
    q=[base["Q"][u] for u in base["hosts"]]
    triples={(x,d,i) for x in R for i,u in enumerate(base["hosts"]) if q[i]
             for d in [abs(x-h[u])] if d in Df}
    need(len(R)==len(Df)==sum(q)==N-1,"literal residual inventories")
    bands=[]
    ts=base["thresholds"]
    if ts is not None:
        bands=[[i,w,i+sum(widths[:i-1]),ts[i-1]+sum(v for t,v in zip(ts,widths,strict=True) if t<ts[i-1])]
               for i,w in enumerate(widths,1) if w]
        need(sorted(x for _,w,r,d in bands for x in range(r,r+w))==R and
             sorted(x for _,w,r,d in bands for x in range(d,d+w))==Df,"exact paired label/weight inventories")
    return {**geom,"R":R,"D":Df,"triples":triples,"q":q,"bands":bands}

def scc_groups(vertices,arcs):
    connectivity={i:{j for a,j in arcs if a==i} for i in vertices}
    reach={}
    for start in vertices:
        seen={start}
        stack=[start]
        while stack:
            add=connectivity[stack.pop()]-seen
            stack.extend(add)
            seen|=add
        reach[start]=seen
    groups={tuple(sorted(j for j in reach[i] if i in reach[j])) for i in vertices}
    return sorted(groups)

def key(raw):
    return raw[0],tuple(raw[1])

def project_receipt(projection,T,R,Df):
    possible={(x,d) for x,d,_ in T}
    if "hall" in projection:
        xs,ys=map(set,projection["hall"])
        need(bool(xs) and xs<=set(R) and ys=={d for x,d in possible if x in xs} and len(ys)<len(xs),
             "literal deficient Hall witness")
        return False, []
    m=[tuple(p) for p in projection["matching"]]
    need(len(m)==len(R) and set(x for x,_ in m)==set(R) and set(d for _,d in m)==set(Df)
         and set(m)<=possible,"literal projected matching")
    owner={d:x for x,d in m}
    components=scc_groups(R,[(x,owner[d]) for x,d in possible])
    need(components==sorted(map(tuple,projection["scc"])),"alternating projected SCC receipt")
    return True, components

def check_reduction(red,T,R,Df,q):
    T=set(T)
    R=set(R)
    Df=set(Df)
    q=list(q)
    forced=[]
    for kind,*parts in red["history"]:
        if kind=="forced":
            axis,value,receipt,drop=parts
            chosen=tuple(receipt)
            dim=("row","column").index(axis)
            need({v for v in T if v[dim]==value}=={chosen},"invalid recorded singleton")
            x,d,u=chosen
            need(q[u]>0,"spent recorded quota")
            forced.append(receipt)
            R.remove(x)
            Df.remove(d)
            q[u]-=1
            remove={a for a in T if a[0]==x or a[1]==d or not q[a[2]]}
        elif kind=="saturated":
            axis,u,values,drop=parts
            dim=("row","column").index(axis)
            available={t[dim] for t in T if t[2]==u}
            need(q[u]>0 and q[u]==len(available) and set(values)==available,"invalid recorded quota saturation")
            remove={v for v in T if v[dim] in available and v[2]!=u}
        elif kind=="unsupported-scc":
            matching,components,drop=parts
            ok,expected=project_receipt({"matching":matching,"scc":components},T,R,Df)
            need(ok,"missing SCC matching")
            c={x:i for i,group in enumerate(expected) for x in group}
            owner={d:x for x,d in matching}
            remove={t for t in T if c[t[0]]!=c[owner[t[1]]]}
        else:
            raise ValueError(("unknown typed reduction receipt",kind))
        need(bool(remove) and set(map(tuple,drop))==remove and len(drop)==len(remove),"typed removed inventory")
        T-=remove
    need(sorted(R)==red["labels"] and sorted(Df)==red["differences"] and red["quotas"]==q
         and red["forced"]==forced and set(map(tuple,red["triples"]))==T,
         "reduced exact state")
    if red.get("projection"):
        project_receipt(red["projection"],T,R,Df)



def band_indexes(bands):
    labels,differences,inverse={},{},{}
    for i,w,r,d in bands:
        for j in range(w):
            labels[r+j]=i
            differences[d+j]=i
            inverse[d+j]=r+j
    return labels,differences,inverse

def capacities(T,q):
    return [(len({x for x,d,h in T if h==u}),len({d for x,d,h in T if h==u}))
            for u in range(len(q))]

def pair_geometry(geom,i,j,u):
    by_index={band[0]:band for band in geom["bands"]}
    if not (i<j and i in by_index and j in by_index and u in range(len(geom["q"]))):
        return None
    _,w,r,d=by_index[i]
    _,v,s,e=by_index[j]
    a=geom["anchors"][i]
    hosts=geom["hosts"]
    ha,hu=geom["h"][hosts[a]],geom["h"][hosts[u]]
    orientation="upper-anchor" if hu<r and ha>=s+w else "lower-anchor" if ha<r and hu>=s+w else None
    if (w!=v or a!=geom["anchors"][j] or a==u or geom["q"][u]<2*w or orientation is None
            or ha+hu!=r+s+w-1):
        return None
    xs=set(range(r,r+w))
    ys=set(range(s,s+w))
    wd=set(range(d,d+w))
    we=set(range(e,e+w))
    if not ({abs(x-hu) for x in xs}==we and {abs(y-hu) for y in ys}==wd
            and all((x,abs(x-hu),u) in geom["triples"] for x in xs|ys)):
        return None
    return a,w,orientation,xs|ys,wd|we

def check_pair_choice(choice,geom,labels,diffs):
    i,j=choice["pair"]
    u=choice["host"]
    pair=pair_geometry(geom,i,j,u)
    need(pair is not None,"retained W pair is not physically eligible")
    a,w,orientation,reserved,weights=pair
    need((choice["anchor"],choice["width"],choice["orientation"])==(a,w,orientation),"literal pair host/width/orientation")
    q=list(geom["q"])
    q[u]-=2*w
    R=sorted(set(geom["R"])-reserved)
    Df=sorted(set(geom["D"])-weights)
    T={t for t in geom["triples"] if t[0] in R and t[1] in Df and q[t[2]] and labels[t[0]]==diffs[t[1]]}
    caps=capacities(T,q)
    anchors={geom["anchors"][b[0]] for b in geom["bands"] if b[0] not in (i,j)}
    stranded=[[h,n] for h,n in enumerate(q) if n>0 and h not in anchors]
    bad=[h for h,n in enumerate(q) if n>min(caps[h])]
    need(choice["q_debit"]==q and choice["stranded"]==stranded and choice["capacity_rejects"]==bad,
         "W auxiliary actual debit/capacity receipt")
    projected,_=project_receipt(choice["projection"],T,R,Df)
    need(choice["viable"] is (projected and not bad and choice["auxiliary_contradiction"] is None),
         "W screen receipt disagreement")
    return (i,j,u),w

def selected_frame(row,base,P):
    _,w=key(row["key"])
    geom=derive_geometry(base,P,w)
    hosts=geom["hosts"]
    need(row["h"]==[geom["h"][v] for v in hosts] and row["weights"]==geom["W"],"selected literal coordinates and fixed-edge weights")
    if len(set(geom["W"]))!=len(geom["W"]):
        # The panel has preselected reference keys. A genuine reference invalidity
        # is a recorded disposition, and cannot be turned into an allocation.
        need("R" not in row and row["reason"]=="duplicate-stretched-spectrum","inadmissible reference disposition")
        return geom
    need(row["R"]==geom["R"] and row["D"]==geom["D"],"selected literal residual alphabets")
    raw=geom["triples"]
    need(len(raw)==len(row["raw"]) and set(map(tuple,row["raw"]))==raw,"selected exact actual eligible triples")
    full,_=project_receipt(row["raw_projection"],raw,row["R"],row["D"])
    need(row["full"] is full,"full projected matching")
    check_reduction(row["reduction"],raw,row["R"],row["D"],geom["q"])
    notes=row["necessary"]
    original_note=(row["reduction"]["contradiction"] if full else ["raw-full-Hall",*row["raw_projection"]["hall"]])
    if original_note is not None or not notes:
        need(original_note==notes,"reduction or Hall disposition changed")
    else:
        need(geom["bands"] and notes[0]=="zero-cross-cut-and-internal-Hall","unexpected screened contradiction kind")
    slots=[hosts.index(u) for u in sorted(hosts,key=geom["h"].__getitem__) for _ in range(geom["Q"][u])]
    for j,word in enumerate(row["extremes"]):
        extremal=slots if j==0 else slots[::-1]
        fits=sorted(abs(x-row["h"][u]) for x,u in zip(row["R"],extremal,strict=True))==row["D"]
        need(word==(extremal if fits else None),"literal extremal frame check")
    if not geom["bands"]:
        need(not ({"bands","own","own_projection","band_arcs","band_scc","pair_choices","W_screen"}&row.keys()),
             "non-nested lane given fictitious bands")
        return geom
    need(row["bands"]==geom["bands"],"actual nested band inventory")
    lab,dif,_=band_indexes(geom["bands"])
    edges=Counter((lab[x],dif[d]) for x,d,_ in raw)
    need(row["band_arcs"]==[[i,j,n] for (i,j),n in sorted(edges.items())]
         and list(map(tuple,row["band_scc"]))==scc_groups(set(lab.values()),edges),"literal full band-support graph")
    T={t for t in raw if lab[t[0]]==dif[t[1]]}
    own,_=project_receipt(row["own_projection"],T,row["R"],row["D"])
    need(row["own"] is own,"own-band projected matching")
    q=geom["q"]
    active={geom["anchors"][i] for i in lab.values()}
    capown=capacities(T,q)
    nonanchor=[[u,n,*capown[u]] for u,n in enumerate(q) if n and u not in active]
    need(row["nonanchor"]==nonanchor and row["nonanchor_capacity"] is all(n<=min(a,b) for u,n,a,b in nonanchor),
         "actual non-anchor host capacity")
    caps={}
    for i,w,r,d in geom["bands"]:
        out={t for t in raw if lab[t[0]]==i and dif[t[1]]!=i}
        incoming={t for t in raw if lab[t[0]]!=i and dif[t[1]]==i}
        a,b=capacities(out,q),capacities(incoming,q)
        caps[i]=min(w,len(lab)-w,sum(min(n,*a[u]) for u,n in enumerate(q)),sum(min(n,*b[u]) for u,n in enumerate(q)),
                    sum(min(n,min(a[u])+min(b[u])) for u,n in enumerate(q))//2)
    need(row["cut_caps"]==[[i,c] for i,c in caps.items()],"exact shared-host crossing capacity bound")
    if notes and notes!=original_note:
        _,i,xs,ds=notes
        _,w,r,d=next(b for b in geom["bands"] if b[0]==i)
        need(not caps[i] and not own,"zero-cross support guard")
        project_receipt({"hall":[xs,ds]},{t for t in T if lab[t[0]]==i},list(range(r,r+w)),list(range(d,d+w)))
    pairs=dict(check_pair_choice(choice,geom,lab,dif) for choice in row["pair_choices"])
    need(len(pairs)==len(row["pair_choices"]) and row["W_screen"] is any(p["viable"] for p in row["pair_choices"]),
         "recorded unique W choices and screen")
    geom["pairs"]=pairs
    geom["cut_caps"]=caps
    return geom

def direct_word(record,geom,rep,graph_digest):
    P,G=record["physical"],record["graph"]
    names=rep["named_labels"]
    host=geom["hosts"]
    need(set(names)==set(G["vertices"]) and all(type(x) is int for x in names.values())
         and sorted(names.values())==list(range(geom["m"]+1)),"positive exact label alphabet")
    need(all(names[u]==x for u,x in geom["h"].items()),"positive changed selected core/debit")
    difference=[abs(names[u]-names[v]) for u,v in P["edges"]]
    need(sorted(difference)==list(range(1,geom["m"]+1))
         and verify_certificate(G,names,graph_digest)["valid"],"literal unchanged original certificate")
    chosen={}
    for u,leaves in record["leaves"].items():
        for v in leaves:
            if v==geom["v0"]:
                continue
            x=names[v]
            d=abs(x-names[u])
            chosen[x]=(d,host.index(u))
            need((x,d,host.index(u)) in geom["triples"],"positive actual residual host receipt")
    R=geom["R"]
    word=[chosen[x][1] for x in R]
    weights=[chosen[x][0] for x in R]
    need(set(chosen)==set(R) and sorted(weights)==geom["D"] and rep["host_word"]==word,
         "positive literal host word and actual weight inventory")
    if not geom["bands"]:
        need(rep["lane"]=="comparison" and rep["pair"]==rep["non_guaranteed_aux"]==[] and rep["statistics"] is None,
             "comparison representative has fictitious band receipt")
        return ("comparison",None),len(difference)
    xband,dband,inverse=band_indexes(geom["bands"])
    arcs=Counter((xband[x],dband[d]) for x,d in zip(R,weights,strict=True))
    outbound=Counter()
    cross=[]
    net=Counter()
    loads=Counter()
    for x in R:
        d,u=chosen[x]
        a,b=xband[x],dband[d]
        loads[u,1 if x>names[host[u]] else -1]+=1
        if a!=b:
            cross.append((x,a,b,u))
            outbound[a]+=1
            net[u,a]-=1
            net[u,b]+=1
    need(all(outbound[i]<=cap for i,cap in geom["cut_caps"].items()),"literal witness exceeds cut capacity")
    unseen=set(R)
    cycles=[]
    while unseen:
        start=min(unseen)
        current=start
        cycle=[]
        while current in unseen:
            unseen.remove(current)
            cycle.append(current)
            current=inverse[chosen[current][0]]
        need(current==start,"literal weight receipts did not induce a slot permutation")
        cycles.append(cycle)
    stats={"crossing":len(cross),"arcs":[[a,b,n] for (a,b),n in sorted(arcs.items())],
           "used_scc":[list(c) for c in scc_groups(set(xband.values()),arcs)],
           "cycles":cycles,"signed_loads":[[u,s,n] for (u,s),n in sorted(loads.items())],
           "net_cross_load":[[u,b,n] for (u,b),n in sorted(net.items()) if n],
           "literal_weights":weights}
    need(rep["statistics"]==stats,"literal positive circulation statistics")
    which,aux=[] ,[]
    if not cross:
        lane="O"
    else:
        lane="G-only"
        bands=sorted({i for x,a,b,u in cross for i in (a,b)})
        U={u for x,a,b,u in cross}
        if len(bands)==2 and len(U)==1:
            i,j=bands
            u,=U
            match=pair_geometry(geom,i,j,u)
            if match is not None:
                _,width,_,xs,_=match
                if len(cross)==2*width and {x for x,a,b,v in cross}==xs:
                    lane="W"
                    which=[i,j,u]
                    need(tuple(which) in geom["pairs"],"W realization omitted from retained pair choices")
                    aux=[[x,*chosen[x],geom["anchors"][xband[x]]] for x in R if x not in xs
                         and chosen[x][1]!=geom["anchors"][xband[x]]]
    need((lane,which,aux)==(rep["lane"],rep["pair"],rep["non_guaranteed_aux"]),
         "literal lane, reflected pair, or non-guaranteed auxiliary discrepancy")
    return (lane,len(cross)),len(difference)


def check_modular(payload,geom,record,frame):
    mod=payload["modular"]
    k=len(geom["hosts"])
    a,rem=divmod(sum(record["physical"]["quotas"].values()),k)
    expected=geom["bands"] and not rem and a>0 and tuple(frame["key"][1])==(a-1,)+(a,)*(k-1)
    if not expected:
        need(mod is None,"modular report on a non-reference geometry")
        return False
    rank=sorted(geom["hosts"],key=geom["g"].__getitem__)
    quotas=[record["physical"]["quotas"][u] for u in rank]
    scale=a&-a
    common={"original_quota_by_rank":quotas,"scale":scale,
            "forced_exterior_total":a,"parity":payload["parity"]}
    need(isinstance(mod,dict) and all(mod.get(k)==v for k,v in common.items()),"modular original quotas, scale, debit or parity")
    if any(q%scale for q in quotas):
        need(mod=={**common,"reason":"quota-divisibility"} and mod["parity"]==0,
             "exact power-of-two quota divisibility obstruction")
    else:
        visits=mod["state_visits"]
        c=a//scale
        limit=c*(1<<k)
        for q in quotas:
            limit*=q//scale+1
        need(mod=={**common,"average":c,"state_visits":visits} and type(visits) is int and 0<visits<=limit,
             "modular normalized average and recorded DP visit bound")
    return True

def check_result(payload,frame,geom,record,graph_digest):
    N=payload["N_h"]
    need(type(N) is int and N>=0 and type(payload["parity"]) is int and N%2==payload["parity"],
         "recorded integer count and parity")
    reps=payload["representatives"]
    if "R" not in geom:
        need(N==0 and not reps,"inadmissible reference claimed positive")
        raise ValueError("inadmissible reference entered the recorded coefficient comparison")
    if any(x is not None for x in frame["extremes"]):
        need(N==1,"extremality independently forces unique recorded count")
    if frame["necessary"] is not None:
        need(N==0,"proved necessary contradiction with recorded positive")
    counts=Counter()
    graded=Counter()
    pair_graded=Counter()
    minima={}
    witness_hashes=set()
    witnesses=0
    strata=set()
    for rep in reps:
        size=rep["count"]
        need(type(size) is int and size>0,"representative count")
        stratum,edges=direct_word(record,geom,rep,graph_digest)
        need(stratum not in strata,"duplicate recorded lane/grade stratum")
        strata.add(stratum)
        lane,grade=stratum
        counts[lane]+=size
        if grade is not None:
            graded[grade]+=size
            minima[lane]=min(minima.get(lane,grade),grade)
        witnesses+=edges
        witness_hashes.add(sha256(packed(rep["named_labels"])).hexdigest())
    need(sum(counts.values())==N and len(witness_hashes)==len(reps),"reported lane and unique representative reconciliation")
    if geom["bands"]:
        need({str(g):n for g,n in sorted(graded.items())}==payload["crossings"] and graded[1]==0
             and (frame["own"] or not counts["O"]) and payload["O"]==counts["O"]==graded[0]
             and payload["W"]==counts["W"] and counts["G-only"]==N-payload["W"]-payload["O"]
             and (not counts["W"] or frame["W_screen"]),"recorded N/W/O/G-only and grade counts")
        seen_pairs=set()
        for a,b,u,n in payload["pair_counts"]:
            p=(a,b,u)
            need(p in geom["pairs"] and p not in seen_pairs and type(n) is int and n>0,"recorded actual W pair count")
            seen_pairs.add(p)
            pair_graded[2*geom["pairs"][p]]+=n
        need(dict(pair_graded)=={g:n for (lane,g) in strata if lane=="W" for n in
             [next(rep["count"] for rep in reps if rep["lane"]=="W" and rep["statistics"]["crossing"]==g)]}
             and all(tuple(rep["pair"]) in seen_pairs for rep in reps if rep["lane"]=="W"),
             "reported actual pair counts aggregate to W at each grade")
        if graded:
            minima["G"]=min(g for g,n in graded.items() if n)
    else:
        need(payload["W"] is None and payload["O"] is None and payload["crossings"] is None
             and payload["pair_counts"]==[] and len(reps)<=1,"comparison report has fictitious lanes")
    modal=check_modular(payload,geom,record,frame)
    return {"outcome":"zero" if not N else "odd" if payload["parity"] else "positive-even",
            "representatives":len(reps),"witness_edges":witnesses,"modular":int(modal),
            "least_recorded_grade":minima,"lane_counts":dict(counts),"witness_hashes":sorted(witness_hashes)}

def reference_keys(spec):
    N,k=spec["N"],spec["k"]
    a,r=divmod(N,k)
    if r==0:
        uniform=(a-1,)+(a,)*(k-1)
        start=0 if a>1 else 1
        moves=[]
        for j in (start,start+1):
            q=list(uniform)
            q[j]-=1
            q[j+1]+=1
            moves.append(tuple(q))
        vectors=[uniform,*moves]
    elif N==k-1:
        unit=(0,)+(1,)*(k-1)
        vectors=[unit[:j]+(0,)+unit[j+1:] for j in (1,2)]
    elif N==k+1:
        unit=(0,)+(1,)*(k-1)
        vectors=[unit[:j]+(2,)+unit[j+1:] for j in (k-1,k-2)]
    else:
        raise ValueError("unregistered reference quota menu")
    return [(i,w) for i in (0,2) for w in vectors]

def flags(row):
    return tuple(x is not None for x in row["extremes"]),row["D"]

def check_contrast(x,y,cat):
    i,a=key(x["key"])
    j,b=key(y["key"])
    if cat=="B":
        need(i in (0,2) and j==i+1 and a==b and x["full"] and y["full"] and flags(x)!=flags(y),
             "B actual matched endpoint/rank/spectrum contrast")
        return
    changes=[t for t,(p,q) in enumerate(zip(a,b,strict=True)) if p!=q]
    need(i==j and i in (0,2) and len(changes)==2 and changes[1]==changes[0]+1
         and tuple(a[t]-b[t] for t in changes)==(-1,1),"actual adjacent unit matched contrast")
    if cat=="A":
        need(x["necessary"] is None and y["necessary"] is None and x["W_screen"]!=y["W_screen"],"A actual W-screen contrast")
    elif cat=="C":
        need(x["full"] and y["full"] and (x["own"],x["nonanchor_capacity"])!=(y["own"],y["nonanchor_capacity"]),
             "C actual own-band/nonanchor support contrast")
    else:
        raise ValueError(cat)

def check_panel(panel,selected,expected):
    reference=list(map(key,panel["reference"]))
    need(reference==reference_keys(expected),"issued selected reference identities")
    seen=set(reference)
    diff={}
    for cat in "ABC":
        receipt=panel["pairs"][cat]
        p=[tuple(map(key,one)) for one in receipt["selected"]]
        need(p==sorted(set(p)) and len(p)<=min(2,receipt["qualifying"]),"retained contrast ordering/cap")
        # Validate exact selected predicates, never regenerate candidate panels.
        for i,j in p:
            need(i in selected and j in selected and i!=j and not seen.intersection((i,j)),"preselected panel endpoint use")
            check_contrast(selected[i],selected[j],cat)
            seen.update((i,j))
        diff[cat]=len(p)
    extra={}
    for cat in ("W-screen","nonextremal-no-pair"):
        info=panel["additional"][cat]
        chosen=list(map(key,info["selected"]))
        need(chosen==sorted(set(chosen)) and len(chosen)<=min(2,info["qualifying"]),"retained supplemental ordering/cap")
        for k in chosen:
            need(k not in seen and k in selected,"supplemental panel overlap/scope")
            row=selected[k]
            need("bands" in row and row["necessary"] is None and
                 (row["W_screen"] if cat=="W-screen" else not row["pair_choices"] and all(x is None for x in row["extremes"])),
                 "actual supplemental category predicate")
            seen.add(k)
        extra[cat]=len(chosen)
    need(seen==set(selected),"reference, pair and supplemental identities do not partition frozen panel")
    return diff,extra

def receipt(path):
    if path.stat().st_size>4*MIB:
        raise ValueError(("oversized compact evidence",path))
    raw=path.read_bytes()
    return json.loads(raw),sha256(raw).hexdigest(),len(raw)

def account(terminal,seal,summary,sizes,total):
    s=seal["preseal"]
    need(s["memory_limit"]==1<<30 and s["active_process_limit"]==1 and 0 < s["peak_commit"]<=1<<30,
         "native committed limit or process containment")
    actual=dict(summary["counters"])
    need(all(type(v) is int for v in actual.values()),"scientific counter not integer")
    actual["raw"]=total
    actual.update({k:s[k]+v for k,v in CLOSURE.items()})
    actual["read"]+=total
    actual["wall"]=max(actual["wall"],terminal["controller_wall_s"])
    need(set(actual)==set(terminal["charged"])==set(CAPS) and
         all((actual[k]==terminal["charged"][k] if k not in ("cpu","wall") else
              abs(actual[k]-terminal["charged"][k])<1e-8) and 0<=actual[k]<=CAPS[k] for k in CAPS),
         "actual native/counter charge differs or exceeds individual envelope")
    return actual


RUN=ROOT/"runs"/"d377-initial-v2"
EXPECTED_FREEZE="ddaac10644b44be7980184295a4235e5b186b62adf165c629e845982a163ea86"
EXPECTED_RELEASE="a317c1264b6a19bb76c906276915612bc84f49abb25a8cececffdd4eba8a3123"

def check_layouts(registered,P):
    choices=[]
    for i,name in enumerate((P["spine"][0],P["spine"][-1])):
        for j,kind in enumerate(("D290","comparison")):
            row=registered[2*i+j]
            expect=layout_from_original(P,name,kind)
            hosts=expect["hosts"]
            q=[expect["Q"][u] for u in hosts]
            arcs=[[hosts.index(u),hosts.index(v)] for u,v in P["core_edges"]]
            anchors={str(r):u for r,u in expect["anchors"].items()} if kind=="D290" else None
            nonanchor=[[u,n] for u,n in enumerate(q) if n and u not in anchors.values()] if anchors is not None else None
            need(row=={"endpoint":i,"host":name,"recipe":kind,"hosts":hosts,"v0":expect["v0"],
                 "g":[expect["g"][u] for u in hosts],"q":q,"core_edges":arcs,
                 "threshold":expect["thresholds"],"anchors":anchors,"nonanchor_quotas":nonanchor},
                 ("independent exact named rank geometry",P["case"],name,kind))
            choices.append(expect)
    return choices

def frame_summary(rows,frame):
    if "R" not in frame:
        need(frame["reason"]=="duplicate-stretched-spectrum","unrecognized geometry rejection")
        rows["inadmissible"]+=1
        return
    rows["admissible"]+=1
    if frame["full"]:
        rows["full-projection"]+=1
    if frame["necessary"]:
        rows["necessary-rejection"]+=1
    if any(x is not None for x in frame["extremes"]):
        rows["extremal"]+=1
    if "bands" in frame:
        rows["nested"]+=1
        if frame["pair_choices"]:
            rows["W-eligible"]+=1
        if frame["W_screen"]:
            rows["W-necessary-viable"]+=1

def audit_case(record,terminal,freeze_sha,release_sha):
    P=record["physical"]
    c=P["case"]
    spec=REGISTRY[c]
    graph_digest=check_original(record,c)
    root=RUN/c
    start,startsha,startn=receipt(root/"START.json")
    summary,summarysha,summaryn=receipt(root/"SUMMARY.json")
    seal,sealsha,sealn=receipt(root/"SEAL.json")
    need(c==start["case"]==summary["case"]==seal["case"]==terminal["case"]
         and summary["status"]==terminal["status"] and terminal["worker_exit"]==0
         and summary["status"] in ("PROVISIONAL","INCOMPLETE") and not seal["excess"],"admitted final sealed status")
    need(seal["summary_sha256"]==summarysha and start["digest"]==summary["physical_digest"]==record["digest"]
         and start["graph_digest"]==summary["graph_digest"]==graph_digest
         and start["freeze"]==seal["freeze"]==freeze_sha and start["release"]==seal["release"]==release_sha,
         "case receipt identity/freeze/release")
    panel=summary["panel"]
    panelsha=None
    paneln=0
    if (root/"PANEL.json").is_file():
        saved,panelsha,paneln=receipt(root/"PANEL.json")
        need(saved==panel,"frozen panel summary")
    else:
        need(summary["status"]=="INCOMPLETE","completed case missing PANEL")
    keys=list(map(key,panel["keys"])) if panel else []
    wanted=set(keys)
    need(len(keys)<=CAPS["counted"] and keys==sorted(wanted),"panel key order and cap")
    selected,offsets={},{}
    retained_results=[]
    found_panel=None
    previous=None
    lastkey=None
    bases=None
    rows_count=Counter()
    summaries=Counter()
    pending=None
    trace_digest=sha256()
    trace_bytes=0
    with (root/"TRACE.jsonl").open("rb") as f:
        for blob in iter(lambda:f.readline(4*MIB+1),b""):
            n=len(blob)
            need(n<=4*MIB and blob.endswith(b"\n"),"trace row length or framing")
            at=trace_bytes
            trace_bytes+=n
            need(trace_bytes<=CAPS["raw"],"case trace exceeds retention cap")
            trace_digest.update(blob)
            row=json.loads(blob)
            event=row["event"]
            if event=="maps":
                need(previous is None and row["menu"]==spec["menu"] and len(row["layouts"])==4,
                     "layout header or combinatorial menu")
                bases=check_layouts(row["layouts"],P)
            elif event=="frame":
                need(previous in ("maps","frame"),"unexpected frame timeline")
                fkey=key(row["key"])
                i,w=fkey
                need(type(i) is int and 0<=i<4 and len(w)==spec["k"] and sum(w)==spec["N"]-1
                     and all(type(v) is int and v>=0 for v in w) and (lastkey is None or lastkey<fkey),
                     "ordered actual width-key identity or scope")
                rows_count[i]+=1
                lastkey=fkey
                frame_summary(summaries,row)
                if fkey in wanted:
                    need(n<=65536,"selected frame exceeded frozen parser limit")
                    selected[fkey]=row
                    offsets[fkey]=at
            elif event=="panel-freeze":
                need(previous=="frame" and found_panel is None and row["panel"]==panel and row["sha256"]==panelsha,
                     "panel freeze after geometry before counts")
                found_panel=row
            elif event=="count-begin":
                pending=key(row["key"])
                need(previous in ("panel-freeze","count-result") and len(retained_results)<len(keys)
                     and pending==keys[len(retained_results)],"unfrozen or out-of-order count attempt")
            elif event=="count-result":
                need(previous=="count-begin" and key(row["key"])==pending,"mismatched count return")
                retained_results.append(row)
                pending=None
            else:
                raise ValueError(("unknown trace event",event))
            previous=event
    raw_sha=trace_digest.hexdigest()
    need(raw_sha==seal["trace_sha256"],"exact sealed trace digest")
    sizes={"START.json":startn,"SUMMARY.json":summaryn,"TRACE.jsonl":trace_bytes}
    if panelsha is not None:
        sizes["PANEL.json"]=paneln
    need(sizes==seal["files"] and set(sizes)|{"SEAL.json"}=={p.name for p in root.iterdir()},"sealed retained file/byte inventory")
    used=summary["counters"]
    need(sum(rows_count.values())<=used["geometry"] and trace_bytes<=used["raw"]
         and len(retained_results)<=used["counted"],"recorded work exceeded accounting")
    if summary["status"]=="PROVISIONAL":
        need(summary["error"] is None and summary["stopped_at"] is None and found_panel
             and rows_count==Counter({i:spec["menu"] for i in range(4)})
             and sum(rows_count.values())==used["geometry"] and used["comparisons"]==2*spec["k"]*spec["menu"]
             and len(retained_results)==len(keys)==used["counted"] and pending is None
             and dict(summaries)==summary["statistics"] and trace_bytes==used["raw"],
             "complete unique registered recipe and recorded comparison/account scope")
    if panel is not None:
        need(set(selected)==wanted and [offsets[k] for k in keys]==panel["offsets"],"frozen trace offsets and scope")
        paircounts,extra=check_panel(panel,selected,spec)
        geo={k:selected_frame(selected[k],bases[k[0]],P) for k in keys}
    else:
        geo,paircounts,extra={},{},{}
    outcomes=Counter()
    lanes=Counter()
    witnesses=0
    reps=0
    modular=0
    hashes=set()
    audits=[]
    completed=[]
    for row in retained_results:
        k=key(row["key"])
        payload=row["result"]
        check=check_result(payload,selected[k],geo[k],record,graph_digest)
        witnesses+=check["witness_edges"]
        reps+=check["representatives"]
        modular+=check["modular"]
        hashes.update(check["witness_hashes"])
        outcomes[check["outcome"]]+=1
        lanes.update(check["lane_counts"])
        audits.append({"key":row["key"],"least_recorded_grade":check["least_recorded_grade"],"N_h":payload["N_h"],
                       "outcome":check["outcome"],"lane_counts":check["lane_counts"],"representatives":check["representatives"]})
        completed.append({"key":row["key"],"N_h":payload["N_h"],"parity":payload["parity"],
                          "crossings":payload["crossings"],"W":payload["W"],"O":payload["O"],"modular":payload["modular"],
                          "representatives":len(payload["representatives"])})
    need(completed==summary["completed"],"retained exact completed result linkage")
    total=sum(sizes.values())+sealn
    charged=account(terminal,seal,summary,sizes,total)
    return {"status":summary["status"],"geometry_rows":sum(rows_count.values()),"panel_size":len(keys),
            "count_records":len(retained_results),"registered_untested_count_complement":summaries["admissible"]-len(retained_results),
            "pair_selection":paircounts,"other_selection":extra,"outcomes":dict(outcomes),
            "word_lanes":dict(lanes),"witness_representatives":reps,"distinct_witnesses":len(hashes),"witness_edges":witnesses,
            "modular_reconciliations":modular,"selected_results":audits,"charged":charged,"raw_bytes":total,
            "raw_sha256":{"START.json":startsha,"SUMMARY.json":summarysha,"SEAL.json":sealsha,
                          "TRACE.jsonl":raw_sha,**({"PANEL.json":panelsha} if panelsha else {})}}

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)>=2,
         "bound isolated -I -S -B interpreter")
    output=Path(sys.argv[1]).resolve()
    location=(ROOT/"runs"/"d377-independent-audit").resolve()
    need(output.parent==location and not output.exists(),"fresh isolated audit output identity")
    requested=sys.argv[2:] or list(REGISTRY)
    need(len(requested)==len(set(requested)) and set(requested)<=set(REGISTRY),"actual retained original scope")
    native=Native()
    pre=native.sample()
    try:
        prior=sha256(Path(__file__).read_bytes()).hexdigest()
        roster,rhash,rn=receipt(D/"FROZEN_ROSTER.json")
        freeze,fsha,fn=receipt(D/"SOURCE_FREEZE.json")
        release,lsha,ln=receipt(D/"RELEASE.json")
        originals={c:x["sha"] for c,x in REGISTRY.items()}
        need(fsha==EXPECTED_FREEZE and lsha==EXPECTED_RELEASE and [p["physical"]["case"] for p in roster]==list(REGISTRY)
             and freeze["cases"]==release["cases"]==originals,"admitted actual roster and executed release/freeze")
        need(release["root"]==RUN.name and release["envelope"]=="I" and release["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED",
             "issued audited run identity")
        need(freeze["counts"]|freeze["limits"]==CAPS and freeze["closure"]==CLOSURE,"actual frozen individual authority")
        startmeta=rn+fn+ln
        checked_release={}
        for filename,expected in release["files"].items():
            need(Path(filename).name==filename,"release source path outside declared file")
            raw=(D/filename).read_bytes()
            startmeta+=len(raw)
            checked_release[filename]=sha256(raw).hexdigest()
            need(checked_release[filename]==expected,"exact changed release witness source")
        ledger_raw=(RUN/"CONTROLLER.jsonl").read_bytes()
        startmeta+=len(ledger_raw)
        events=[json.loads(line) for line in ledger_raw.splitlines()]
        drain=events.pop() if events and events[-1]["event"]=="stopped-and-drained" else None
        need(len(events)%2==0 and len(events)<=2*len(REGISTRY),"bounded serial controller ledger")
        report={}
        aggregate=dict.fromkeys(CAPS,0)
        by_original={p["physical"]["case"]:p for p in roster}
        sealed={}
        for i,c in enumerate(list(REGISTRY)[:len(events)//2]):
            booking,terminal=events[2*i:2*i+2]
            need(booking=={"event":"booked","case":c,"freeze":fsha,"release":lsha}
                 and terminal["case"]==c,"literal serial controller case booking")
            accounted=terminal["charged"]
            if terminal["event"]=="sealed":
                need(terminal["status"] in ("PROVISIONAL","INCOMPLETE") and terminal["worker_exit"]==0,
                     "invalid controller final seal")
                sealed[c]=terminal
            else:
                need(i==len(events)//2-1 and terminal["event"]=="uncertain-or-invalidated"
                     and accounted==CAPS and (drain is None or drain["case"]==c),"unsealed conservatively charged case")
            for k,v in accounted.items():
                need(k in CAPS and 0<=v<=CAPS[k],"controller individual cap")
                aggregate[k]+=v
            need(set(accounted)==set(aggregate)==set(terminal["used"])
                 and all(abs(v-terminal["used"][k])<1e-7 and v<=len(REGISTRY)*CAPS[k] for k,v in aggregate.items()),
                 "serial initial envelope accounting")
        for c in requested:
            need(c in sealed,("declared audited case has no valid actual seal",c))
            report[c]=audit_case(by_original[c],sealed[c],fsha,lsha)
        post=native.sample()
        disposition="PASS_RETAINED_ONLY" if len(report)==len(REGISTRY) and all(
            x["status"]=="PROVISIONAL" for x in report.values()) else "PASS_RETAINED_SCOPE_PARTIAL"
        payload={"status":disposition,"scope":"Recorded trace framing, seals, frozen panel, selected literal support and named witnesses, and report arithmetic. No regeneration of geometry or panels, fresh candidate evaluation, numeric coefficient count, or prior archive access.",
                 "source_sha256":prior,"freeze_sha256":fsha,"release_sha256":lsha,
                 "ledger_sha256":sha256(ledger_raw).hexdigest(),"roster_sha256":rhash,"checked_release_files":checked_release,
                 "outcomes":report,"controller_aggregate":aggregate,"unaudited":sorted(set(REGISTRY)-report.keys()),
                 "logical_read_bytes":startmeta+sum(v["raw_bytes"] for v in report.values()),
                 "native_start":pre,"native_prewrite":post}
        raw=packed(payload)+b"\n"
        need(len(raw)<16*MIB,"support raw evidence cap")
        with output.open("xb") as file:
            file.write(raw)
        print(disposition,len(raw),sha256(raw).hexdigest(),flush=True)
    except Exception:
        print("AUDIT_SUPPORT_FAILURE_NATIVE",pre,native.sample(),flush=True)
        raise

if __name__=="__main__":
    main()
