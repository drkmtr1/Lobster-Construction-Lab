"""Fixed residue-layer arithmetic, Hall extraction and exact named lifting."""

from collections import Counter

from lcl.model import build_graph
from research.d293_compact_spectrum.model import Tree, graph_row, need


def registry(previous):
    by_name={r["case"]:r for r in previous["rows"]}
    rows=[graph_row("boundary-first",build_graph([[0,0],[1],[],[0]])),
          graph_row("boundary-second",build_graph([[0],[2],[],[],[0,0]]))]
    rows.extend(by_name[name] for name in ("corona-8+two-arms","dense-direct","empty-middle","empty-tail"))
    need(len({r["digest"] for r in rows})==6 and max(r["order"] for r in rows)<=19,"exact six frozen originals")
    return rows


def arcs(M, hosts, paired, charge):
    """Use integer cell indices r*M+a. Keep color identity on ordered pairs."""
    result=[]
    for source in range(M*(2 if paired else 1)):
        row,a=divmod(source,M)
        current=[]
        for color in sorted(hosts):
            charge()
            if a>=color:
                current.append((row*M+a-color,color))
            else:
                target_row=1-row if paired else 0
                current.append((target_row*M+color-a-1,color))
        result.append(tuple(current))
    return tuple(result)


def covers(available, charge):
    def visit(source, used, record):
        charge()
        if source==len(available):
            yield tuple(record)
            return
        for target,color in available[source]:
            charge()
            if target not in used:
                yield from visit(source+1,used|{target},record+[(target,color)])
    yield from visit(0,set(),[])


def extract(available, multiplicities, degree, charge):
    remaining=Counter(multiplicities)
    in_degree=Counter()
    out_degree=Counter()
    for (source,target,color),k in remaining.items():
        charge()
        need(type(k) is int and k>0 and 0<=source<len(available) and (target,color) in available[source],"actual pooled colored arc")
        in_degree[target]+=k
        out_degree[source]+=k
    need(all(in_degree[i]==out_degree[i]==degree for i in range(len(available))),"pooled exact degree")
    for _ in range(degree):
        owners={}
        def augment(source, seen):
            charge()
            for target,color in available[source]:
                charge()
                if target in seen or not remaining[source,target,color]:
                    continue
                seen.add(target)
                if target not in owners or augment(owners[target][0],seen):
                    owners[target]=(source,color)
                    return True
            return False
        for source in range(len(available)):
            need(augment(source,set()),"matching extraction from positive-degree regular graph")
        ordered=[None]*len(available)
        for target,(source,color) in owners.items():
            charge()
            ordered[source]=(target,color)
            remaining[source,target,color]-=1
        yield tuple(ordered)
    need(not any(remaining.values()),"complete pooled extraction")


def direct_small(M, d, counts, charge):
    """Independent literal fixed-fixture check on exact unnamed palettes and quotas."""
    m=M+sum(counts.values())
    hi=d*M
    if m<hi:
        return False
    residual=set(range(1,m+1))-set(range(d,hi+1,d))
    labels=sorted(residual,reverse=True)
    def visit(n, unused, remaining):
        charge()
        if n==len(labels):
            return not unused and not any(remaining.values())
        x=labels[n]
        for rank,count in remaining.items():
            charge()
            weight=abs(x-d*rank)
            if count and weight in unused:
                new=remaining.copy()
                new[rank]-=1
                if visit(n+1,unused-{weight},new):
                    return True
        return False
    return visit(0,residual,dict(counts))


def literal_layers(row, base, d, designated, labels, charge):
    tree=Tree(row["graph"])
    charge(2*tree.n)
    M=len(base)-1
    need(d>=2 and M>=1 and d*M<=tree.m and sorted(base.values())==list(range(M+1)),"proper actual base dilation")
    rank={name:i for i,name in enumerate(tree.names)}
    retained={rank[name] for name in base}
    need(set(tree.core)<=retained and set(designated)<=set(base) and all(rank[u] in tree.core for u in designated),"actual designated core hosts")
    old_differences=[abs(base[tree.names[u]]-base[tree.names[v]]) for u,v in tree.edges if u in retained and v in retained]
    need(sorted(old_differences)==list(range(1,M+1)),"independently graceful retained base")
    need(tree.valid(tuple(labels),tree.m) and all(labels[rank[u]]==d*i for u,i in base.items()),"complete scaled named endpoint")
    hosts={base[u]:u for u in designated}
    p=(d-1)//2
    middle=d%2==0
    pair_options=arcs(M,hosts,True,charge)
    self_options=arcs(M,hosts,False,charge) if middle else ()
    layers=[[None]*(2*M) for _ in range(p)]
    central=[None]*M if middle else []
    tail=[]
    physical=[]
    for v in range(tree.n):
        charge()
        if v in retained:
            continue
        need(len(tree.adj[v])==1,"added name belongs to an actual pendant edge")
        u,e=tree.adj[v][0]
        host=tree.names[u]
        x=labels[v]
        w=abs(x-labels[u])
        need(host in designated,"actual new leaf host")
        color=base[host]
        physical.append(dict(leaf=tree.names[v],host=host,label=x,weight=w,edge=e))
        if x>d*M:
            need(color==0 and w==x,"forced actual zero-host tail")
            tail.append(x)
            continue
        a,j=divmod(x,d)
        b,k=divmod(w,d)
        need(j>0 and min(j,d-j)==min(k,d-k),"actual paired residues")
        same=(j==d-j)
        if same:
            need(middle and (b,color) in self_options[a] and central[a] is None,"actual self-row arc")
            central[a]=(b,color)
        else:
            pair=min(j,d-j)
            source=a if j==pair else M+a
            target=b if k==pair else M+b
            need((target,color) in pair_options[source] and layers[pair-1][source] is None,"actual paired arc")
            layers[pair-1][source]=(target,color)
    need(sorted(tail)==list(range(d*M+1,tree.n)),"actual complete high tail")
    multiplicities=Counter()
    for layer in layers:
        for source,(target,color) in enumerate(layer):
            charge()
            multiplicities[source,target,color]+=1
    decomposed=list(extract(pair_options,multiplicities,p,charge))
    need(not central or sorted(t for t,_ in central)==list(range(M)),"exact self-row cover")
    return dict(labels=labels,base=base,stride=d,hosts=designated,tail=sorted(tail),
                pair_layers=layers,central=central,physical=physical,pooled_matchings=decomposed)
