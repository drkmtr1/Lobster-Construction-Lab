"""Named originals, structural kernel supply and exact anchored source traversal."""
from itertools import permutations
from math import factorial

from lcl.verify import verify_certificate, verify_graph
from frontier385 import digest, pack

SHAPES = {
    "A": (3, (1,), (1,0,1,1)),
    "B": (3, (1,1), (1,0,1,2,1)),
    "C": (5, (1,3), (1,0,0,0,1,1,1)),
    "D": (5, (1,3), (1,0,0,0,1,1,2)),
    "E": (3, (1,1,1), (1,0,1,1,2,1)),
    "F": (6, (1,4), (1,0,0,0,0,1,1,1)),
}
CASES = tuple(SHAPES)
LANES = ("K0", "G")


def adjacency(names, edges):
    adj = {v: [] for v in names}
    for u,v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def peel(adj, names):
    return {v for v in names if sum(u in names for u in adj[v]) > 1}


def is_path_or_empty(adj, names):
    return all(sum(u in names for u in adj[v]) <= 2 for v in names)


def lobster(graph):
    adj = adjacency(graph["vertices"], graph["edges"])
    return is_path_or_empty(adj, peel(adj, peel(adj, set(adj))))


def graph_of(names, edges):
    return {"vertices": sorted(names), "edges": sorted(sorted(e) for e in edges)}


def original(case):
    length, attachments, quotas = SHAPES[case]
    spine = [f"p{i}" for i in range(length)]
    branches = [f"b{i+1}" for i in range(len(attachments))]
    parents = spine+branches
    nodes = parents[:]
    edges = list(zip(spine, spine[1:]))
    edges.extend((b,spine[i]) for b,i in zip(branches,attachments,strict=True))
    for parent, quota in zip(parents,quotas,strict=True):
        for i in range(quota):
            leaf = f"l:{parent}:{i}"
            nodes.append(leaf)
            edges.append((parent, leaf))
    q = graph_of(nodes,edges)
    if len(nodes)>12 or not lobster(q) or not verify_graph(q)["valid"]:
        raise ValueError("invalid frozen source topology")
    targets = {}
    excluded = []
    for host in q["vertices"]:
        new_name = "x:"+host
        t = graph_of(nodes+[new_name],edges+[(host,new_name)])
        keep = lobster(t)
        if keep != verify_graph(t)["valid"]:
            raise ValueError("independent original topology disagreement")
        if keep:
            targets[host] = {"graph": t, "digest": digest(t), "new_leaf": new_name}
        else:
            excluded.append(host)
    return {"Q": q, "digest": digest(q), "targets": targets, "excluded_hosts": excluded}


def kernel_path(graph, names):
    adj = adjacency(graph["vertices"], graph["edges"])
    core = peel(adj,names)
    if not is_path_or_empty(adj,core):
        return ()
    if not core:
        path = sorted(names)
    else:
        first = min(v for v in core if sum(u in core for u in adj[v])<=1)
        path = [first]
        while True:
            tail = [u for u in adj[path[-1]] if u in core and u not in path]
            if not tail:
                break
            assert len(tail)==1
            path.append(tail[0])
        assert set(path)==core
    return path


def kernel_sweeps(graph, names):
    path = kernel_path(graph,names)
    if not path:
        return ()
    adj = adjacency(graph["vertices"],graph["edges"])
    return tuple(independent_sweep(adj,names,order) for order in (path,list(reversed(path))))


def independent_sweep(adj,names,path):
    f = {path[0]:0}
    lo,hi,step = 1,len(names)-1,1
    final = (0,0)
    for i,u in enumerate(path):
        next_nodes = sorted(v for v in adj[u] if v in names and v not in path)
        if i+1<len(path):
            next_nodes.append(path[i+1])
        for v in next_nodes:
            if step==1:
                value=hi
                hi-=1
            else:
                value=lo
                lo+=1
            f[v]=value
            final=(f[u],value)
        step=-step
    assert set(f)==names and abs(final[0]-final[1])==int(len(names)>1)
    c=max(final) if len(names)>1 else 1
    return f,c,path


def offsets(f,c):
    return {v:c-1-x if x<c else x-c for v,x in f.items()}


def prefix_property(labels,c,edges,flow,leaves,host):
    removed = []
    for index in flow:
        u,v=edges[index]
        if (u in leaves)==(v in leaves):
            return False
        removed.append(u if u in leaves else v)
    if host in removed or len(set(removed))!=len(removed):
        return False
    lower=[c-1-labels[v] for v in removed if labels[v]<c]
    upper=[labels[v]-c for v in removed if labels[v]>=c]
    return sorted(lower)==list(range(len(lower))) and sorted(upper)==list(range(len(upper)))


def clean_mask(weight_order, b, label_tuple):
    all_cuts=(1 << (b+2))-1
    crossed=invalid=0
    for u,v in weight_order:
        x,y=sorted((label_tuple[u],label_tuple[v]))
        mask=(1 << (y+1))-(1 << (x+1))
        invalid |= crossed & ~mask
        crossed |= mask
    return all_cuts & ~invalid


def direct_gap(labels,c,host,new_name):
    out={v:x+(x>=c) for v,x in labels.items()}
    out[new_name]=c
    if host not in labels:
        raise ValueError("false actual attachment")
    return out


def retain(rec,lane,meter,emit,seen,label,cut,indices,eligible,context):
    b=len(rec["Q"]["edges"])
    edges=rec["Q"]["edges"]
    names=rec["Q"]["vertices"]
    degrees=context["leaves"]
    ell=len(indices)
    meter.event("receipt_features",256+32*b,cut)
    face=offsets(label,cut)
    F=[edges[i] for i in indices]
    adj=adjacency(names,F)
    remaining=set(names)
    components=[]
    while remaining:
        v=min(remaining)
        waiting=[v]
        remaining.remove(v)
        part=[]
        while waiting:
            u=waiting.pop()
            part.append(u)
            for w in adj[u]:
                if w in remaining:
                    remaining.remove(w)
                    waiting.append(w)
        components.append(sorted(part))
    core=sum(u not in degrees and v not in degrees for u,v in F)
    available=sorted(v for v in names if face[v]==ell)
    eligible=sorted(eligible)
    for host in eligible or [None]:
        meter.event("retention_probe",512+64*b,(cut,host))
        prefix=prefix_property(label,cut,edges,indices,degrees,host)
        key=(lane,tuple(indices),cut,host,prefix)
        if lane=="K0":
            key=(lane,tuple(context["removed"]),context["direction"],host)
            if host is None or not prefix:
                raise ValueError("K0 exact prefix and retained host")
        if key in seen:
            continue
        meter.event("checker",4096+96*(b+2)**2,(ell,host))
        if not verify_certificate(rec["Q"],label,rec["digest"])["valid"]:
            raise ValueError("frozen source checker rejection")
        complete=None
        if host is not None:
            variant=rec["targets"][host]
            out=direct_gap(label,cut,host,variant["new_leaf"])
            if not verify_certificate(variant["graph"],out,variant["digest"])["valid"]:
                raise ValueError("frozen lifted target checker rejection")
            complete={"digest":variant["digest"],"labels":out}
        row={"event":"witness","lane":lane,"f":label,"c":cut,"F":F,
             "components":components,"bank_sizes":[cut,b+1-cut],
             "ell":ell,"offsets":face,"facing":available,"host":host,
             "prefix":prefix,"pendant_only":core==0,"core_edges":core,"complete":complete}
        if lane=="K0":
            row["kernel"]={k:context[k] for k in ("removed","direction","alpha","alpha_cut","spine")}
        meter.event("retain_write",4096,(lane,host))
        emit(row)
        seen.add(key)
        if host is not None:
            stats=context["stats"].setdefault(host,{})
            predicates=["unrestricted"]
            if lane=="K0":
                predicates.append("K0")
            if core==0:
                predicates.append("pendant")
            if prefix:
                predicates.append("prefix")
            for predicate in predicates:
                old=stats.get(predicate,{"min_ell":b,"min_core":b,"representatives":0})
                stats[predicate]={"min_ell":min(old["min_ell"],ell),
                                  "min_core":min(old["min_core"],core),
                                  "representatives":old["representatives"]+1}


def run_k0(rec,meter,emit):
    graph=rec["Q"]
    names=set(graph["vertices"])
    adj=adjacency(graph["vertices"],graph["edges"])
    leaves=sorted(v for v in names if len(adj[v])==1)
    edge_ids={tuple(edge):i for i,edge in enumerate(graph["edges"])}
    stats={}
    seen=set()
    meter.event("K0_setup",1_024)
    for mask in range(1 << len(leaves)):
        meter.frontier.pending={"leaf_subset":mask}
        meter.state("K0_subset",mask)
        meter.ops(512+64*len(names))
        removed=tuple(v for i,v in enumerate(leaves) if mask & (1<<i))
        kept=names-set(removed)
        if not kept or any(adj[v][0] not in kept for v in removed):
            continue
        path=kernel_path(graph,kept)
        if not path:
            continue
        flow=sorted(edge_ids[tuple(sorted((leaf,adj[leaf][0])))] for leaf in removed)
        for direction,order in enumerate((path,list(reversed(path)))):
            meter.event("K0_kernel",768+64*len(names),(mask,direction))
            f,c,spine=independent_sweep(adj,kept,order)
            y=offsets(f,c)
            lower=[v for v in removed if f[adj[v][0]]<c]
            upper=[v for v in removed if f[adj[v][0]]>=c]
            a,t=len(lower),len(upper)
            eligible=[r for r in rec["targets"] if r in kept and y[r]==(t if f[r]<c else a)]
            if not eligible or sum(y[adj[v][0]] for v in removed)!=a*t:
                continue
            context={"leaves":set(leaves),"stats":stats,"removed":removed,
                     "direction":direction,"alpha":f,"alpha_cut":c,"spine":spine}
            expanded={v:y[v]+(a if f[v]<c else t) for v in kept}
            bank=set(v for v in kept if f[v]<c)|set(lower)
            cut=c+a
            left=permutations(range(a))
            for i in range(factorial(a)):
                meter.event("K0_lower_prefix",96,i)
                left_offsets=next(left)
                right=permutations(range(t))
                for j in range(factorial(t)):
                    meter.state("K0_allocate",(i,j))
                    meter.ops(512+64*len(names))
                    right_offsets=next(right)
                    steps=dict(zip(lower+upper,left_offsets+right_offsets,strict=True))
                    weights={expanded[adj[v][0]]-steps[v] for v in removed}
                    if weights != set(range(1,len(removed)+1)):
                        continue
                    x=expanded|steps
                    label={v:cut-1-z if v in bank else cut+z for v,z in x.items()}
                    retain(rec,"K0",meter,emit,seen,label,cut,flow,eligible,context)
    meter.frontier.pending=None
    return stats,len(seen)


def anchored_order(adj,a,b):
    assigned={a,b}
    order=[]
    while len(assigned)<len(adj):
        v=min(x for x in adj if x not in assigned and any(u in assigned for u in adj[x]))
        neighbor,=[u for u in adj[v] if u in assigned]
        order.append((v,neighbor))
        assigned.add(v)
    return order


def run_g(rec,meter,emit):
    graph=rec["Q"]
    names=graph["vertices"]
    n=len(names)
    b=n-1
    indexed={v:i for i,v in enumerate(names)}
    actual=[tuple(indexed[v] for v in e) for e in graph["edges"]]
    adj=adjacency(range(n),actual)
    ranks=[-1]*n
    by_weight=[None]*b
    index_by_edge={tuple(e):i for i,e in enumerate(actual)}
    seen=set()
    stats={}
    context={"leaves":{names[i] for i in adj if len(adj[i])==1},"stats":stats}
    mask=(1<<n)-1
    meter.event("G_setup",2048)

    def examine():
        meter.events("G_all_cut_predicates",b+2,256+48*b)
        cuts=clean_mask(by_weight,b,ranks)
        # The reciprocal rank order is recovered once, only when a clean cut exists.
        if not cuts:
            return
        meter.event("G_clean_source",256+20*b)
        label=dict(zip(names,ranks,strict=True))
        at={x:v for v,x in label.items()}
        while cuts:
            meter.event("G_clean_cut",256+32*b)
            bit=cuts & -cuts
            cuts ^= bit
            c=bit.bit_length()-1
            flow=sorted(index_by_edge[tuple(sorted((u,v)))] for u,v in by_weight
                        if (ranks[u]<c)==(ranks[v]<c))
            ell=len(flow)
            eligible=[]
            for x in (c-ell-1,c+ell):
                host=at.get(x)
                if host in rec["targets"]:
                    eligible.append(host)
            retain(rec,"G",meter,emit,seen,label,c,flow,eligible,context)

    def dfs(depth,free,used,order):
        if depth==len(order):
            examine()
            return
        v,u=order[depth]
        choices=free
        while choices:
            meter.state("G_rank",depth)
            meter.ops(144)
            bit=choices & -choices
            choices ^= bit
            x=bit.bit_length()-1
            d=abs(x-ranks[u])
            wbit=1 << d
            if used & wbit:
                continue
            ranks[v]=x
            by_weight[d-1]=(v,u)
            dfs(depth+1,free^bit,used|wbit,order)
            ranks[v]=-1

    for a,z in actual:
        meter.frontier.pending={"anchor":[names[a],names[z]]}
        meter.state("G_anchor",(a,z))
        meter.ops(1024+64*n*n)
        order=anchored_order(adj,a,z)
        ranks[a],ranks[z]=0,b
        by_weight[b-1]=(a,z)
        dfs(0,mask^1^(1<<b),1<<b,order)
        ranks[a],ranks[z]=-1,-1
    meter.frontier.pending=None
    return stats,len(seen)
