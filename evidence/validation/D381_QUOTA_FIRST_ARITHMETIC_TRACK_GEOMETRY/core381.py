"""D381 named topology, deterministic geometry and compressed exact quota tools."""
from bisect import bisect_right
from collections import Counter, deque
from itertools import combinations, product
import hashlib
import json

from lcl.verify import verify_certificate, verify_graph

SHAPES = {
    "A": (4,(1,2),(1,1,0,1,1,2)),
    "B": (5,(1,2,3),(1,0,1,1,1,2,2,1)),
    "C": (3,(1,1,1),(1,0,2,1,2,1)),
    "D": (6,(1,4),(1,0,0,2,0,1,2,1)),
    "E": (7,(1,3,5),(1,0,0,1,0,0,1,1,1,1)),
    "F": (5,(1,1,3,3),(1,0,1,0,1,1,2,1,1)),
}
TOPOLOGY = {
    "A":"c5eb4fb014006e6e3719ef816013f87938ccaf5ad201df0945dbca3fc4b88269",
    "B":"d90278073a6b78b07dd891ecd9748c5b25b07e0e2c0f73ff5da2dcb906e6571a",
    "C":"d47802e33c2b9abada802cc7c2690bc8bd2dc3912ecbac62839d9ffb3a6779db",
    "D":"a860bb872a61a3e44d205649e88b163dc53268e4e26953dd5e7ecbd2fc01e328",
    "E":"7f8685b8d60508ff34380cfd77fac2a667a2baa98b926c02e648e6c7320920b1",
    "F":"5208a89badc14fc38f4950a15c116701864bb5bdba8c857c91c090671434e58c",
}


def pack(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode()+b"\n"


def original(kspine, attach, q):
    spine = [f"p{i}" for i in range(kspine)]
    names = spine+[f"b{i+1}" for i in range(len(attach))]
    core = [(i,i+1) for i in range(kspine-1)]+[(kspine+i,v) for i,v in enumerate(attach)]
    leaves = [[f"l:{u}:{j}" for j in range(a)] for u,a in zip(names,q,strict=True)]
    edges = sorted(sorted((names[i],names[j])) for i,j in core)
    edges.extend(sorted((u,x)) for u,ls in zip(names,leaves,strict=True) for x in ls)
    vertices = sorted([*names,*(x for ls in leaves for x in ls)])
    graph = {"spine":spine,"vertices":vertices,"edges":sorted(edges)}
    check = verify_graph(graph)
    degree = Counter(x for edge in edges for x in edge)
    if not check["valid"] or set(names)!={u for u,d in degree.items() if d>=2}:
        raise ValueError("actual named original or nonleaf core invalid")
    return {"graph":graph,"digest":check["graph_digest"],"core":core,"names":names,
            "spine_size":kspine,"attach":attach,"q":q,"leaves":leaves,"Q":sum(q),"m":len(edges),
            "topology":hashlib.sha256(pack({"vertices":vertices,"edges":sorted(edges)})).hexdigest()}


def originals():
    frames = {case:original(*shape) for case,shape in SHAPES.items()}
    if {case:r["topology"] for case,r in frames.items()}!=TOPOLOGY:
        raise ValueError("original identity does not match independent roster")
    return frames


def recipes(o):
    q,names,k = o["q"],o["names"],len(o["names"])
    for direction,spine in enumerate((list(range(o["spine_size"])),list(range(o["spine_size"]-1,-1,-1)))):
        for ordered in (0,1,2):
            sections = [[u for u,p in enumerate(o["attach"],o["spine_size"]) if p==v] for v in spine]
            for ls in sections:
                ls.sort(key=lambda u:((-q[u] if ordered==1 else q[u]),names[u]))
            if ordered==2:
                ranks = spine+[u for ls in sections for u in ls]
            else:
                coords = {spine[0]:0}
                lo,hi = 1,k-1
                for i,v in enumerate(spine):
                    for u in sections[i]+spine[i+1:i+2]:
                        if coords[v]==lo-1:
                            coords[u]=hi
                            hi-=1
                        elif coords[v]==hi+1:
                            coords[u]=lo
                            lo+=1
                        else:
                            raise ValueError("sweep lost its active extreme")
                if lo!=hi+1 or len(coords)!=k:
                    raise ValueError("bad rank sweep")
                ranks=sorted(coords,key=coords.get)
            yield (3*direction+ordered, "nonnested" if ordered==2 else "nested", ranks)


def widths(k,Q,q,order):
    for p in range(1,min(3,Q)+1):
        for indices in combinations(range(k),p):
            for cuts in combinations(range(1,Q),p-1):
                w=[0]*k
                for pos,a,b in zip(indices,(0,*cuts),(*cuts,Q),strict=True):
                    w[pos]=b-a
                yield ("sparse",w)
    yield ("direct",[q[u] for u in reversed(order)])


def placement(order,w):
    values=[0]*len(order)
    current=0
    for u,gap in zip(order,w,strict=True):
        values[u]=current
        current+=gap+1
    return values


def inventory(o,h):
    if (len(h)!=len(o["q"]) or len(set(h))!=len(h) or
            any(type(v) is not int or not 0<=v<=o["m"] for v in h)):
        return {"reject":"invalid-core-placement"}
    edges=[abs(h[u]-h[v]) for u,v in o["core"]]
    w=sorted(edges)
    if not all(w) or len(set(w))!=len(w):
        return {"reject":"duplicate-core-weight","core_weights":edges}
    R=sorted(set(range(o["m"]+1))-set(h))
    D=sorted(set(range(1,o["m"]+1))-set(w))
    return {"R":R,"D":D,"core_weights":edges,
            "lh":[a-i for i,a in enumerate(sorted(h))],
            "dh":[a-1-i for i,a in enumerate(w)]}


def track_permutation(tracks,Q):
    result=[None]*Q
    seen=set()
    for a,r,b,s,n in tracks:
        if any(type(v) is not int for v in (a,r,b,s,n)) or r<=0 or s==0 or n<0:
            raise ValueError("invalid arithmetic track")
        for t in range(n):
            i,j=a+r*t,b+s*t
            if not 0<=i<Q or not 0<=j<Q or result[i] is not None or j in seen:
                raise ValueError("tracks fail literal partition")
            result[i]=j
            seen.add(j)
    if len(seen)!=Q:
        raise ValueError("incomplete arithmetic partitions")
    return tuple(result)


def menus(Q,meter):
    C2,P={},{}
    def add(target,tracks):
        meter.ops(6*Q+2)
        pi=track_permutation(tracks,Q)
        target.setdefault(pi,tracks)
    for sign in (1,-1):
        add(C2,[(0,1,0 if sign==1 else Q-1,sign,Q)])
    for split in range(1,Q):
        for order in (0,1):
            for s,t in product((1,-1),repeat=2):
                a,b=(0,split) if not order else (Q-split,0)
                add(C2,[(0,1,a if s==1 else a+split-1,s,split),
                        (split,1,b if t==1 else b+Q-split-1,t,Q-split)])
    for a in range(Q):
        for sign in (1,-1):
            tracks=[]
            for parity in (0,1):
                start,n=0,Q//2
                step=2*sign
                while start<n:
                    value=(a+sign*(2*start+1-parity))%Q
                    run=min(n-start,(Q-1-value)//2+1 if step>0 else value//2+1)
                    tracks.append((2*start+parity,2,value,step,run))
                    start+=run
            if Q%2:
                tracks.append((Q-1,1,(a+sign*(Q-1))%Q,1,1))
            real=tuple((a+sign*(i^1 if i<2*(Q//2) else i))%Q for i in range(Q))
            if track_permutation(tracks,Q)!=real:
                raise ValueError("odd singleton or wrap lost")
            add(P,tracks)
    return {"C2":[{"pi":pi,"tracks":ts} for pi,ts in C2.items()],
            "P":[{"pi":pi,"tracks":ts} for pi,ts in P.items()]}


def ceil_div(a,b):
    return -((-a)//b)


def compressed(h,inv,tracks,meter,want_cells=False):
    """Exact class masks. Report cells with actual affine starts on request."""
    lookup={u:1<<j for j,u in enumerate(h)}
    if len(lookup)!=len(h) or "reject" in inv:
        raise ValueError("compression requires an admissible injection")
    lh,dh=inv["lh"],inv["dh"]
    classes=Counter()
    cells=[]
    for a,r,b,s,n in tracks:
        meter.ops(3*(len(lh)+len(dh))+6)
        boundaries={0,n}
        boundaries.update(max(0,min(n,ceil_div(e-a,r))) for e in lh)
        boundaries.update(max(0,min(n,ceil_div(e-b,s) if s>0 else 1+(b-e)//(-s))) for e in dh)
        cut=sorted(boundaries)
        meter.ops(len(cut)**2)
        for l,u in zip(cut,cut[1:]):
            A=bisect_right(lh,a+r*l)
            B=bisect_right(dh,b+s*l)
            terms=((r-s,a-b+A-B-1),(r+s,a+b+A+B+1))
            common=0
            hits={}
            meter.ops(len(lh)+len(dh)+10)
            for slope,offset in terms:
                if slope==0:
                    common |= lookup.get(offset,0)
                    continue
                meter.ops(6*len(lookup))
                for value,mask in lookup.items():
                    t,rest=divmod(value-offset,slope)
                    if rest==0 and l<=t<u:
                        hits[t]=hits.get(t,0)|mask
            if u-l>len(hits):
                classes[common]+=u-l-len(hits)
            for mask in hits.values():
                classes[mask|common]+=1
            meter.ops(3*len(hits)+5)
            if want_cells:
                cells.append({"track":[a,r,b,s,n],"lo":l,"hi":u,"A":A,"B":B,"terms":terms,
                              "ordinary_mask":common,"hits":[[t,mask|common] for t,mask in sorted(hits.items())]})
    return classes,cells


def flow(classes,q,meter):
    if sum(classes.values())!=sum(q):
        raise ValueError("actual quotas do not exhaust the proposed rows")
    if classes.get(0,0):
        return None,0
    keys=list(sorted(classes))
    k=len(q)
    sink=len(keys)+k+1
    graph=[{} for _ in range(sink+1)]
    def arc(u,v,n):
        graph[u][v]=n
        graph[v][u]=0
        meter.ops(2)
    for j,mask in enumerate(keys,1):
        arc(0,j,classes[mask])
        for u in range(k):
            meter.ops()
            if mask&(1<<u):
                arc(j,len(keys)+1+u,sum(q)+1)
    for u,n in enumerate(q):
        arc(len(keys)+1+u,sink,n)
    total=0
    while total<sum(q):
        parent={0:-1}
        queue=deque([0])
        while queue and sink not in parent:
            u=queue.popleft()
            for v,c in graph[u].items():
                meter.ops()
                if c and v not in parent:
                    parent[v]=u
                    queue.append(v)
        if sink not in parent:
            H=sum(1<<u for u in range(k) if len(keys)+1+u in parent)
            return None,H
        v=sink
        delta=sum(q)-total
        while v:
            u=parent[v]
            delta=min(delta,graph[u][v])
            v=u
            meter.ops()
        v=sink
        while v:
            u=parent[v]
            graph[u][v]-=delta
            graph[v][u]+=delta
            v=u
            meter.ops(2)
        total+=delta
    return {mask:{u:graph[len(keys)+1+u].get(j,0) for u in range(k)
                  if graph[len(keys)+1+u].get(j,0)} for j,mask in enumerate(keys,1)},None


def raw_options(o,h,inv,meter):
    ix={d:i for i,d in enumerate(inv["D"])}
    result=[]
    for x in inv["R"]:
        row=[]
        for u,coord in enumerate(h):
            meter.ops(2)
            d=ix.get(abs(x-coord))
            if d is not None and o["q"][u]>0:
                row.append((u,d))
        result.append(row)
    return result


def screens(o,h,inv,meter):
    options=raw_options(o,h,inv,meter)
    rows=[set() for _ in h]
    weights=[set() for _ in h]
    for i,rs in enumerate(options):
        for u,d in rs:
            meter.ops(2)
            rows[u].add(i)
            weights[u].add(d)
    capacity=all(q<=min(len(rows[u]),len(weights[u])) for u,q in enumerate(o["q"]))
    matching={}
    def visit(i,seen):
        for _,d in options[i]:
            meter.ops()
            if d not in seen:
                seen.add(d)
                if d not in matching or visit(matching[d],seen):
                    matching[d]=i
                    return True
        return False
    projected=all(visit(i,set()) for i in range(len(options)))
    return {"projected_matching":projected,"individual_capacity":capacity}


def certificate(o,h,inv,host_by_rank,meter):
    pools=[[] for _ in h]
    for x,u in zip(inv["R"],host_by_rank,strict=True):
        pools[u].append(x)
    labels=dict(zip(o["names"],h,strict=True))
    for names,xs in zip(o["leaves"],pools,strict=True):
        labels.update(zip(names,sorted(xs),strict=True))
    meter.ops(8*o["m"]+10)
    if not verify_certificate(o["graph"],labels,o["digest"])["valid"]:
        raise ValueError("unchanged named checker denied the candidate")
    return labels


def allocate(o,h,inv,pi,quotas,meter):
    pending={mask:deque(u for u,n in sorted(by.items()) for _ in range(n))
             for mask,by in quotas.items()}
    lookup={p:1<<u for u,p in enumerate(h)}
    assignment=[]
    for i,j in enumerate(pi):
        x,d=inv["R"][i],inv["D"][j]
        mask=lookup.get(x-d,0)|lookup.get(x+d,0)
        assignment.append(pending[mask].popleft())
        meter.ops(6)
    if any(pending.values()):
        raise ValueError("unconsumed literal host flow")
    return certificate(o,h,inv,assignment,meter)


def unrestricted(o,h,inv,meter,frame_caps=(100_000,1_000_000)):
    options=raw_options(o,h,inv,meter)
    row_order=sorted(range(len(options)),key=lambda i:(len(options[i]),i))
    assign=[None]*len(options)
    q=list(o["q"])
    prefixes=choices=0
    def visit(depth,used):
        nonlocal prefixes,choices
        if prefixes>=frame_caps[0]:
            raise ComparatorLimit("frame-prefixes")
        meter.charge("prefixes")
        prefixes+=1
        if depth==len(row_order):
            return True
        i=row_order[depth]
        for u,j in options[i]:
            if choices>=frame_caps[1]:
                raise ComparatorLimit("frame-options")
            meter.charge("options")
            meter.ops(3)
            choices+=1
            if q[u] and not used&(1<<j):
                q[u]-=1
                assign[i]=u
                if visit(depth+1,used|(1<<j)):
                    return True
                q[u]+=1
        return False
    try:
        success=visit(0,0)
    except ComparatorLimit as error:
        return {"status":"INCOMPLETE","reason":str(error),"prefixes":prefixes,"options":choices}
    out={"status":"POSITIVE" if success else "EXHAUSTED","prefixes":prefixes,"options":choices}
    if success:
        out["labels"]=certificate(o,h,inv,assign,meter)
        d_index={d:j for j,d in enumerate(inv["D"])}
        out["pairing"]=[d_index[abs(x-h[u])] for x,u in zip(inv["R"],assign,strict=True)]
    return out


class ComparatorLimit(Exception):
    """The fixed unrestricted comparator budget stopped its current frame."""
