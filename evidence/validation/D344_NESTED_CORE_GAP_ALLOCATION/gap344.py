"""D344 named core geometry and lossless bounded allocation traversal."""
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from struct import Struct
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "D337_CORE_FIBER_REPAIR"
sys.path.insert(0, str(PRIOR))
from fiber import read, record, require, save, verifier

KEYS = ("cores", "maps", "states", "events")
CASE_CAP = dict(zip(KEYS, (20_000, 1_000_000, 7_000_000, 2_200_000_000)))
FIX_CAP = dict(zip(KEYS, (500, 2000, 20_000, 10_000_000)))
PHASE = dict(zip(KEYS, (38_000, 1_300_000, 10_000_000, 3_000_000_000)))
TRACE = Struct("<IHB")
U, N, B, Z = 1, 2, 4, 8


class Capped(Exception):
    pass


class Meter:
    def __init__(self, limits, out):
        self.limits = limits
        self.out = out
        self.counts = dict.fromkeys(KEYS, 0)

    def add(self, events, *, cores=0, maps=0, states=0):
        if (self.out / "stop.request").exists():
            raise Capped("native_stop")
        increment = dict(zip(KEYS, (cores, maps, states, events)))
        for key in KEYS:
            if self.counts[key] + increment[key] > self.limits[key]:
                raise Capped(key)
        for key in KEYS:
            self.counts[key] += increment[key]


def graph_data(row, checker):
    for side in ("original", "reverse"):
        graph = row[side]
        checked = checker.verify_graph(graph)
        require(checked["valid"] and 1 <= checked["n"] <= 10, "ORIGINAL_TREE")
        adj = {v:set() for v in graph["vertices"]}
        for u,v in graph["edges"]:
            adj[u].add(v)
            adj[v].add(u)
        spine = graph["spine"]
        require(spine and len(spine)==len(set(spine)) and all(v in adj for v in spine)
                and all(v in adj[u] for u,v in zip(spine,spine[1:])), "SPINE")
        radius=set(spine)
        for _ in range(2):
            radius |= {v for u in radius for v in adj[u]}
        require(radius==set(adj), "LOBSTER_RADIUS")
        if side=="original":
            old=adj
    names=row["core"]
    rev=row["reversal"]
    require(set(rev)==set(old) and set(rev.values())==set(row["reverse"]["vertices"])
            and {frozenset((rev[u],rev[v])) for u,v in row["original"]["edges"]}==
                {frozenset(edge) for edge in row["reverse"]["edges"]}
            and [rev[u] for u in reversed(row["original"]["spine"])]==row["reverse"]["spine"],
            "LITERAL_REVERSAL")
    require(len(names)<=5 and len(names)==len(set(names)) and
            set(names)=={v for v in old if len(old[v])>1}, "ACTUAL_CORE")
    pos={v:i for i,v in enumerate(names)}
    core_edges=[(pos[u],pos[v]) for u,v in row["core_edges"]]
    require({frozenset(e) for e in row["core_edges"]}==
            {frozenset((u,v)) for u in names for v in old[u] if v in pos}, "CORE_INCIDENCES")
    leaves=[sorted(old[u]-set(names)) for u in names]
    require(row["quota"]==list(map(len,leaves)), "ACTUAL_QUOTAS")
    return names,core_edges,leaves,len(old)-1


def optional_anchor(seen,target):
    require(target not in seen,"REPEATED_OPTIONAL_ANCHOR")
    seen.add(target)


def geometry(x, core_edges, m):
    intervals=sorted((tuple(sorted((x[u],x[v]))) for u,v in core_edges), key=lambda p:p[1]-p[0])
    weights=[b-a for a,b in intervals]
    if len(weights)!=len(set(weights)):
        return False,None
    if not intervals:
        return True,None
    if any(a1>a0 or b1<b0 for (a0,b0),(a1,b1) in zip(intervals,intervals[1:])):
        return True,None
    by_coord={a:i for i,a in enumerate(x)}
    bands=[]
    seen=set()
    previous=0
    for j,(a,b) in enumerate(intervals):
        if j==0:
            low,high=a,b
        else:
            lo,hi=intervals[j-1]
            require((a==lo) != (b==hi),"NESTED_ENDPOINT")
            low,high=(a,lo) if a<lo else (hi,b)
        require(not any(low<k<high for k in x),"CORE_GAP")
        w=high-low-1
        if w:
            anchors=[by_coord[h] for h in (low-previous,high+previous) if h in by_coord]
            require(len(anchors) in (1,2),"ANCHOR_MISSING")
            if len(anchors)==2:
                optional_anchor(seen,anchors[0 if j and a<lo else 1])
            bands.append((list(range(low+1,high)),previous+1,b-a-1,anchors))
        previous=b-a
    left,right=intervals[-1]
    outside=list(range(left))+list(range(right+1,m+1))
    both=bool(left and right<m)
    if outside:
        anchors=[] if both else [by_coord[right if left else left]]
        bands.append((outside,previous+1,m,anchors))
    free=sorted(set(range(m+1))-set(x))
    require(sorted(v for xs,*_ in bands for v in xs)==free,"BAND_LABEL_PARTITION")
    require([d for _,l,u,_ in bands for d in range(l,u+1)]==sorted(set(range(1,m+1))-set(weights)),
            "BAND_WEIGHT_PARTITION")
    return True,{"intervals":intervals,"bands":bands,"both":both}


def forest_solution(bands, quota, both):
    if both:
        return None
    residual=list(quota)
    result={}
    adjacency=[set() for _ in quota]
    edges={}
    for j,(labels,_,_,hosts) in enumerate(bands):
        if len(hosts)==1:
            residual[hosts[0]]-=len(labels)
            result[j]=(len(labels),)
        else:
            require(len(hosts)==2 and hosts[0]!=hosts[1],"BAD_ANCHOR_RELATION")
            a,b=hosts
            edges[j]=(a,b,len(labels))
            adjacency[a].add(j)
            adjacency[b].add(j)
    # Prove forest applicability at runtime even when a negative quota would stop peeling.
    seen=set()
    for root in range(len(adjacency)):
        if root in seen:
            continue
        pending=[(root,None)]
        while pending:
            u,parent=pending.pop()
            require(u not in seen,"ANCHOR_CYCLE")
            seen.add(u)
            for j in adjacency[u]:
                if j!=parent:
                    a,b,_=edges[j]
                    pending.append((b if u==a else a,j))
    while edges:
        u=next(i for i,a in enumerate(adjacency) if len(a)==1)
        j=next(iter(adjacency[u]))
        a,b,w=edges.pop(j)
        v=b if u==a else a
        r=residual[u]
        if not 0<=r<=w or (w%2==0 and r%2):
            return None
        residual[u]=0
        residual[v]-=w-r
        result[j]=(r,w-r) if u==a else (w-r,r)
        adjacency[u].remove(j)
        adjacency[v].remove(j)
    return result if not any(residual) else None


def forest_labels(bands, receipts):
    owners={}
    for j,(labels,_,_,hosts) in enumerate(bands):
        if len(hosts)==1:
            owners.update((v,hosts[0]) for v in labels)
        else:
            w=len(labels)
            r=receipts[j][0]
            left=set(labels[:r//2]+(labels[w-r//2:] if r//2 else []))
            if r%2:
                left.add(labels[w//2])
            owners.update((v,hosts[0] if v in left else hosts[1]) for v in labels)
    return owners


def route_bits(x, layout, free):
    if layout is None:
        return None
    table={}
    targets={}
    for j,(labels,lo,hi,hosts) in enumerate(layout["bands"]):
        targets.update((d,j) for d in range(lo,hi+1))
        for label in labels:
            table[label]=tuple((2 if lo<=abs(label-h)<=hi else 0)|
                (4 if i in hosts else 0) for i,h in enumerate(x))
    require(set(table)==set(free),"MISSING_SOURCE_BAND")
    return table,targets


def assignment(names,leaves,x,free,hosts):
    complete=dict(zip(names,x))
    positions=[0]*len(names)
    for v,u in zip(free,hosts):
        complete[leaves[u][positions[u]]]=v
        positions[u]+=1
    return complete


def checked_witness(row,labels,checker):
    first=checker.verify_certificate(row["original"],labels)
    reverse={row["reversal"][u]:v for u,v in labels.items()}
    second=checker.verify_certificate(row["reverse"],reverse)
    require(first["valid"] and second["valid"],"NAMED_WITNESS_REJECTION")
    return {"labels":labels,"reverse":reverse}


def run_case(row,out,checker,meter,*,mode="science",fixture_prefix=None):
    require(mode in ("science","fixture") and (fixture_prefix is None or mode=="fixture"),
            "FIXTURE_PREFIX_SCIENCE")
    digest=sha256()
    witnesses={}
    classifications=dict.fromkeys(range(16),0)
    nesting=dict.fromkeys(("repeated","distinct","nested","forest","complete_rows"),0)
    cursor={"core":0,"map":0}
    trace_bytes=0
    reason=None
    with (out/"primary.bin").open("xb") as trace:
        try:
            meter.add(4500)
            names,edges,leaves,m=graph_data(row,checker)
            require(len(names)>=2,"ELEMENTARY_DIRECT")
            quota=row["quota"]
            for ordinal,x in enumerate(permutations(range(m+1),len(names))):
                cursor={"core":ordinal,"map":0}
                if fixture_prefix is not None and ordinal>=fixture_prefix:
                    break
                meter.add(1900,cores=1)
                distinct,layout=geometry(x,edges,m)
                flags=int(distinct)|(2 if layout is not None else 0)
                maps=bytearray()
                def emit(record_flags):
                    nonlocal trace_bytes
                    # Header and copy reserved by the core charge, map bytes by map charges.
                    payload=TRACE.pack(ordinal,len(maps),record_flags)+maps
                    trace.write(payload)
                    digest.update(payload)
                    trace_bytes+=len(payload)
                if not distinct:
                    nesting["repeated"]+=1
                    emit(flags)
                    nesting["complete_rows"]+=1
                    continue
                nesting["distinct"]+=1
                used=sum(1<<abs(x[u]-x[v]) for u,v in edges)
                free=sorted(set(range(m+1))-set(x))
                routes=route_bits(x,layout,free)
                if routes is not None:
                    nesting["nested"]+=1
                    receipts=forest_solution(layout["bands"],quota,layout["both"])
                    if receipts is not None:
                        nesting["forest"]+=1
                        flags|=4
                else:
                    receipts=None
                mutable=list(quota)
                found_z=False
                hosts=[]
                def visit(depth):
                    nonlocal found_z
                    meter.add(64,states=1)
                    if depth<len(free):
                        for u in range(len(mutable)):
                            if mutable[u]:
                                mutable[u]-=1
                                hosts.append(u)
                                visit(depth+1)
                                hosts.pop()
                                mutable[u]+=1
                        return
                    cursor["map"]=len(maps)
                    meter.add(600,maps=1)
                    mask=used
                    success=True
                    for v,u in zip(free,hosts):
                        bit=1<<abs(v-x[u])
                        if bit & mask:
                            success=False
                            break
                        mask|=bit
                    kind=0
                    if success:
                        require(mask==(1<<(m+1))-2,"DIFFERENCE_INVENTORY")
                        kind=U
                        if routes is not None:
                            table,targets=routes
                            option=6
                            for v,u in zip(free,hosts):
                                option &= table[v][u]
                            kind|=N
                            if option&2:
                                kind|=B
                                if option&4:
                                    kind|=Z
                                    found_z=True
                        if kind not in witnesses:
                            meter.add(4200)
                            labels=assignment(names,leaves,x,free,hosts)
                            cert=checked_witness(row,labels,checker)
                            cert.update({"ordinal":ordinal,"map":len(maps),"coordinates":x,
                                         "free":free,"actual_hosts":[names[u] for u in hosts],
                                         "weights":[abs(labels[u]-labels[v]) for u,v in row["original"]["edges"]]})
                            if routes is not None:
                                sources={v:j for j,(vs,*_) in enumerate(layout["bands"]) for v in vs}
                                cert["band_routes"]=[
                                    [v,names[u],abs(v-x[u]),sources[v],targets[abs(v-x[u])]]
                                    for v,u in zip(free,hosts)]
                            starts=[0]+[i for i in range(1,len(free)) if hosts[i]!=hosts[i-1] or free[i]!=free[i-1]+1]
                            cert["runs"]=[[free[a],free[b-1],names[hosts[a]]]
                                for a,b in zip(starts,starts[1:]+[len(free)])]
                            witnesses[kind]=cert
                    maps.append(kind)
                    classifications[kind]+=1
                try:
                    visit(0)
                    require(found_z==(receipts is not None),"FOREST_LITERAL_DISAGREEMENT")
                    if receipts is not None:
                        meter.add(800)
                        own=forest_labels(layout["bands"],receipts)
                        weights=[abs(z-x[own[z]]) for z in free]+[abs(x[u]-x[v]) for u,v in edges]
                        require(sorted(weights)==list(range(1,m+1)) and
                                [list(own.values()).count(i) for i in range(len(names))]==quota,
                                "FOREST_WITNESS_REJECTION")
                except Capped:
                    cursor["map"]=len(maps)
                    emit(flags|128)
                    raise
                emit(flags)
                nesting["complete_rows"]+=1
            if fixture_prefix is None:
                cursor=None
        except Capped as error:
            reason=str(error)
    finished = ("PROVISIONAL_COMPLETE" if mode=="science" else
                ("FIXTURE_PREFIX" if fixture_prefix is not None else "FIXTURE_COMPLETE"))
    result={"id":row["id"],"status":("INCOMPLETE" if reason else finished),
            "counts":meter.counts,"classification":classifications,"nesting":nesting,"cursor":cursor,
            "reason":reason,"trace_bytes":trace_bytes,"trace_sha256":digest.hexdigest(),
            "witnesses":witnesses}
    save(out/"result.json",result)
