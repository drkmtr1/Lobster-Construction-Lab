"""Named complement-pair restoration on two actual adjacent extreme hosts."""

from lcl.model import graph_digest
from research.d293_compact_spectrum.model import graph_row, need
from research.d297_consistent_bases.model import consistent, spectra


def original(case, core, core_edges, quotas, root, top, retained):
    need(set(core) == set(quotas) and all(type(q) is int and q >= 0 for q in quotas.values()),
         "actual nonnegative quotas")
    pools = {u:[f"leaf:{u}:{j+1}" for j in range(quotas[u])] for u in core}
    expected = {u:pools[u][0] for u in core if u != root and quotas[u] % 2}
    need(retained == expected, "actual retained odd names")
    base = dict(vertices=list(core)+list(retained.values()),
                edges=list(core_edges)+[[u,v] for u,v in retained.items()])
    graph = dict(vertices=list(core)+[v for u in core for v in pools[u]],
                 edges=list(core_edges)+[[u,v] for u in core for v in pools[u]])
    row = graph_row(case,graph)
    need(row["core"] == core and row["order"] <= 1200
         and {u:set(vs) for u,vs in row["leaf_pools"].items()} == {u:set(vs) for u,vs in pools.items()},
         "retain actual original core and leaf identities")
    return dict(row=row,base=base,base_digest=graph_digest(base),pools=pools,retained=retained,root=root,top=top)


def paths(L, ell, charge):
    need(type(L) is int and type(ell) is int and 1 <= ell < L,"exact distance")
    for start in range(ell):
        charge()
        yield range(start,L,ell)


def distance_reserve(L, ell, charge):
    return sum(len(path)//2 for path in paths(L,ell,charge))


def restore(spec, f, d, packets, charge):
    root, top, row = spec["root"], spec["top"], spec["row"]
    base = spec["base"]
    need(frozenset((root,top)) in {frozenset(e) for e in row["core_edges"]}, "actual adjacent reservoirs")
    need(spec["pools"][root] and spec["pools"][top], "both reservoir quotas positive")
    need(consistent(base,root,f,charge=charge) and f[top] == max(f.values()), "exact two extremes")
    need(type(d) is int and d >= 2 and d % 2 == 0, "even scale")
    L, m = f[top],row["order"]-1
    N = d*L
    need(N <= m,"scaled base capacity")
    charge(2*len(f)+m+1)
    labels = {u:d*x for u,x in f.items()}
    occupied = set(labels.values())
    residual = set(range(1,N))-occupied
    fixed = sorted(x for x in residual if N-x == x or N-x not in residual)
    available = {u:[v for v in pool if v not in f] for u,pool in spec["pools"].items()}
    charge(sum(map(len,spec["pools"].values())))
    used_slots = set()
    counts = {u:0 for u in available}
    packet_values = []
    for host,mode,j,i,h in packets:
        charge()
        need(host in f and host in available and host not in (root,top) and mode in ("ROOT","MAX"),
             "actual packet host and mode")
        need(all(type(v) is int for v in (j,i,h)) and 1 <= j < d//2 and 0 <= i < h < L,
             "actual packet slots")
        need(h-i == (L-f[host] if mode == "ROOT" else f[host]), "prescribed actual mode distance")
        slots = {(j,i),(j,h)}
        need(not used_slots & slots, "same-column slot collision")
        used_slots.update(slots)
        x, X = d*i+j,d*h+j
        y, Y = N-x,N-X
        if mode == "ROOT":
            reservoir, at_host, at_reservoir = root,(x,Y),(y,X)
        else:
            reservoir, at_host, at_reservoir = top,(X,y),(x,Y)
        values = {x,X,y,Y}
        need(len(values)==4 and values <= residual
             and values == ({abs(v-labels[host]) for v in at_host} | {abs(v-labels[reservoir]) for v in at_reservoir}),
             "exact packet palettes")
        residual -= values
        counts[host] += 2
        counts[reservoir] += 2
        packet_values.append((host,reservoir,at_host,at_reservoir))
    need(all(counts[u] == len(pool) for u,pool in available.items() if u not in (root,top)),
         "all actual nonreservoir quotas")
    tails = list(range(N+1,m+1))
    forced = tails+fixed
    need(counts[root]+len(forced) <= len(available[root]),"root reservoir budget")
    need(counts[top] <= len(available[top]),"maximum reservoir budget")
    offsets = dict.fromkeys(available,0)

    def give(host, values):
        charge(len(values)+1)
        offset = offsets[host]
        names = available[host][offset:offset+len(values)]
        need(len(values)==len(names),"exact named assignment capacity")
        offsets[host] += len(values)
        labels.update(zip(names,values))
        return [[name,x] for name,x in zip(names,values)]

    reservations = give(root,forced)
    receipts = []
    for host,reservoir,nonreservoir_values,reservoir_values in packet_values:
        receipts.append([give(host,nonreservoir_values),give(reservoir,reservoir_values)])
    residual.difference_update(fixed)
    pairs = [(x,N-x) for x in sorted(residual) if x<N-x]
    charge(len(residual)+1)
    need(2*len(pairs)==len(residual) and {v for pair in pairs for v in pair}==residual,
         "exact residual complement pairs")
    partitions = []
    for host in (root,top):
        outstanding = len(available[host])-offsets[host]
        need(outstanding % 2==0,"actual even reservoir remainder")
        for _ in range(outstanding//2):
            need(bool(pairs),"remaining pair capacity")
            partitions.append([host,give(host,pairs.pop())])
    need(not pairs and all(offsets[u]==len(pool) for u,pool in available.items()),"exact actual quotas")
    reverse = {row["reverse_map"][u]:v for u,v in labels.items()}
    return dict(base_labels=f,scale=d,N=N,tail=tails,singletons=fixed,packets=packets,
                reserved=reservations,packet_receipts=receipts,pairs=partitions,labels=labels,
                weights=spectra(row["graph"],labels,charge),reverse=reverse,
                reverse_weights=spectra(row["reversed"],reverse,charge))
