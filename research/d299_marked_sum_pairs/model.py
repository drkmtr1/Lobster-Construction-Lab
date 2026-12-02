"""Literal marked parity bases and distributed even-quota restoration."""

from collections import Counter, deque

from lcl.model import graph_digest
from research.d293_compact_spectrum.model import graph_row, need
from research.d297_consistent_bases.model import consistent, spectra


CASES = (
    ("A","01234","01 12 23 34","0","4","13",215),
    ("B","012345","01 12 23 34 45","0","5","",126),
    ("C","0123456","01 12 23 14 25 36","4","6","025",318),
    ("D","rtabce","rt ra rb tc te","a","c","rtbe",298),
    ("E","01234567","01 12 23 14 15 26 37","4","7","01567",401),
)


def original(case, core, edges, root, mark, odd, quotas):
    need(set(quotas)==set(core) and root!=mark and quotas[root]>0 and quotas[mark]>0
         and all(type(q) is int and q>=0 for q in quotas.values()),"actual positive marked hosts")
    pools = {u:[f"leaf:{u}:{j+1}" for j in range(quotas[u])] for u in core}
    need(set(odd)=={u for u in core if u!=root and quotas[u]%2},"exact retained parity")
    retained = {u:pools[u][0] for u in odd}
    base = dict(vertices=list(core)+list(retained.values()),
                edges=list(edges)+[[u,v] for u,v in retained.items()])
    tree = dict(vertices=list(core)+[v for u in core for v in pools[u]],
                edges=list(edges)+[[u,v] for u in core for v in pools[u]])
    row = graph_row(case,tree)
    need(row["core"]==list(core) and row["order"]<=1200
         and {u:set(v) for u,v in row["leaf_pools"].items()}=={u:set(v) for u,v in pools.items()},
         "independent named original core")
    even = {u:quotas[u]-int(u in retained) for u in core if u!=root}
    return dict(row=row,base=base,digest=graph_digest(base),root=root,mark=mark,pools=pools,
                retained=retained,even=even,E=sum(q for u,q in even.items() if u!=mark),
                cap=len(edges)+len(base["edges"]))


def registry(charge):
    out = []
    for case,core,codes,root,mark,odd,order in CASES:
        edges = [list(code) for code in codes.split()]
        degree = Counter(v for edge in edges for v in edge)
        quotas = {v:1 if v in odd else 2 if degree[v]==1 else 0 for v in core if v not in (root,mark)}
        if case!="B":
            quotas[next(iter(quotas))] += 2
        E = sum(q-int(u in odd) for u,q in quotas.items())
        cap = 2*len(edges)+len(odd)
        e_mark = 2*cap*(E+2)
        quotas[root],quotas[mark] = e_mark+3*E+4*cap,e_mark+int(mark in odd)
        charge(order+len(edges)+len(odd))
        row = original(case,list(core),edges,root,mark,odd,quotas)
        need(row["row"]["order"]==order and row["cap"]==cap and row["E"]==E
             and len(row["base"]["vertices"])<=13 and cap<=19,"frozen registered bounds")
        out.append(row)
    return dict(rows=out)


def marked(spec, f, charge=lambda _: None):
    return (consistent(spec["base"],spec["root"],f,spec["cap"],charge)
            and 2*f[spec["mark"]]>=max(f.values()))


def screenings(L, p, demands, charge):
    need(type(L) is int and L>=1 and type(p) is int and p>=0
         and all(type(a) is type(k) is int and 1<=a<=L and k>=0 for a,k in demands.items()),
         "integral screening inputs")
    K, moment, prefix = 0,0,True
    for a,k in sorted(demands.items()):
        charge()
        K += k
        moment += k*(a-1)
        prefix = prefix and K<=p*a
    if p==0:
        return [K==0,K==0]
    v,w = divmod(K,p)
    return [prefix,moment>=p*v*(v-1)+2*w*v]


def pooled_layers(L, p, ranks, quotas, real, charge):
    """Fill degree deficits with distinct dummy edges, then match and delete."""
    need(type(L) is int and L>=1 and type(p) is int and p>=0 and set(ranks)==set(quotas)
         and all(type(a) is int and 1<=a<=L for a in ranks.values())
         and len(set(ranks.values()))==len(ranks)
         and all(type(k) is int and k>=0 for k in quotas.values()),"integral colored quotas")
    degrees_left, degrees_right = [0]*L,[0]*L
    degrees_color = Counter()
    adj = [[] for _ in range(L)]
    for host,i,k,count in real:
        charge()
        need(host in ranks and all(type(n) is int for n in (i,k,count))
             and 0<=i<L and 0<=k<L and i+k==ranks[host]-1 and count>=1,"actual pooled real edge")
        degrees_left[i] += count
        degrees_right[k] += count
        degrees_color[host] += count
        need(degrees_left[i]<=p and degrees_right[k]<=p,"exact pooled row capacity")
        charge(count)
        adj[i].extend((k,host) for _ in range(count))
    need(all(degrees_color[u]==k for u,k in quotas.items()),"exact pooled color multiplicity")
    left = [i for i,n in enumerate(degrees_left) for _ in range(p-n)]
    right = [k for k,n in enumerate(degrees_right) for _ in range(p-n)]
    charge(len(left)+len(right)+1)
    need(len(left)==len(right),"dummy deficit balance")
    for i,k in zip(left,right):
        charge()
        adj[i].append((k,None))

    layers = []
    for layer in range(1,p+1):
        matching = {}
        # Alternating BFS reconstructs one exact augmenting path. The matched
        # occurrence is (left index, list position), so parallel copies survive.
        for start in range(L):
            parent = {start:None}
            seen_right = set()
            todo = deque([start])
            augmented = False
            while todo and not augmented:
                i = todo.popleft()
                charge()
                for pos,(k,host) in enumerate(adj[i]):
                    charge()
                    if k in seen_right:
                        continue
                    seen_right.add(k)
                    if k not in matching:
                        matching[k] = (i,pos)
                        while parent[i] is not None:
                            charge()
                            predecessor,edge,previous_k = parent[i]
                            matching[previous_k] = (predecessor,edge)
                            i = predecessor
                        augmented = True
                        break
                    next_i,_ = matching[k]
                    if next_i not in parent:
                        parent[next_i] = (i,pos,k)
                        todo.append(next_i)
            need(augmented,"Hall augmentation on completed regular graph")
        for i,pos in matching.values():
            charge()
            k,host = adj[i].pop(pos)
            if host is not None:
                layers.append([host,layer,i,k])
    return layers


def greedy(spec, f, d, charge):
    """Use the proof's other-host prefix and marked batch on two rows."""
    p = d//2-1
    used_left,used_right = set(),set()
    plan = []
    q = spec["even"]
    mark = spec["mark"]
    hosts = [u for u,e in q.items() if e and u!=mark]+([mark] if q[mark] else [])
    for host in hosts:
        available = q[host]//2
        a = f[host]
        for layer in range(1,p+1):
            if not available:
                break
            for i in range(a):
                charge()
                k = a-1-i
                if (layer,i) not in used_left and (layer,k) not in used_right:
                    used_left.add((layer,i))
                    used_right.add((layer,k))
                    plan.append([host,layer,i,k])
                    available -= 1
                    if not available:
                        break
        need(not available,"selected proof capacity or supplied plan required")
    return plan


def restore(spec, f, d, plan, charge):
    root,row = spec["root"],spec["row"]
    need(consistent(spec["base"],root,f,charge=charge),"exact consistent base")
    L,m = max(f.values()),row["order"]-1
    need(type(d) is int and d>=2 and d%2==0 and d*L<=m,"exact even scale capacity")
    charge(len(f)+1)
    values = {u:d*a for u,a in f.items()}
    used = set(values.values())
    pools = {u:iter(v for v in ns if v not in f) for u,ns in spec["pools"].items()}
    actual = []
    counts = Counter()
    for host,j,i,k in plan:
        charge()
        need(host in spec["even"] and all(type(v) is int for v in (j,i,k))
             and 1<=j<d//2 and 0<=i<L and 0<=k<L and i+k==f[host]-1,"literal layer/rank indices")
        x,z = d*i+j,d*k+d-j
        need(x not in used and z not in used,"used residue row cell")
        need(counts[host]+2<=spec["even"][host],"actual nonroot quota exceeded")
        a,b = next(pools[host]),next(pools[host])
        values[a],values[b] = x,z
        used.update((x,z))
        actual.append([host,j,i,k,a,b,x,z])
        counts[host] += 2
    need(all(counts[u]==e for u,e in spec["even"].items()),"all exact actual nonroot quotas")
    charge(m)
    left = [x for x in range(1,m+1) if x not in used]
    root_names = list(pools[root])
    need(len(left)==len(root_names),"exact root quota")
    tail = [[u,x] for u,x in zip(root_names,left)]
    values.update(tail)
    reverse = {row["reverse_map"][u]:x for u,x in values.items()}
    return dict(base_labels=f,L=L,marked=f[spec["mark"]],scale=d,receipts=actual,root_receipts=tail,
                labels=values,weights=spectra(row["graph"],values,charge),reverse=reverse,
                reverse_weights=spectra(row["reversed"],reverse,charge))
