"""Independently named original, flattened source, and all quota redistributions."""
from research.d310_core_edge_split.cohort import graph
from research.d314_mirror.cohort import with_reverse
from research.d320_direct_classes.cohort import need, verify_named

SCHEDULE = {"J1": (10, 7, 4, 720), "J2": (11, 6, 4, 55_440), "J3": (11, 7, 8, 7_920)}


def register(key, spine, branches, quotas, terminal, donor):
    skeleton = (*spine, *(leaf for _, leaf in branches))
    pairs = (*zip(spine, spine[1:]), *branches)
    pools = {host: [f"leaf:{host}:{i+1}" for i in range(q)]
             for host, q in zip(skeleton, quotas, strict=True)}
    nodes = [*skeleton, *(leaf for host in skeleton for leaf in pools[host])]
    movable = [*pools[terminal], *pools[donor]]
    original_quota = len(pools[terminal])
    need(sum(set(edge)=={donor,terminal} for edge in pairs)==1
         and sum(terminal in e for e in pairs) == 1 and original_quota>0,
         "designated actual terminal and donor")
    variants = []
    for t in range(len(movable)+1):
        assigned = pools | {terminal: movable[:t], donor: movable[t:]}
        edges = [*pairs, *((host, leaf) for host in skeleton for leaf in assigned[host])]
        degrees = {host: sum(host in e for e in edges) for host in skeleton}
        core = [host for host in skeleton if degrees[host]>1]
        core_edges = [e for e in edges if all(x in core for x in e)]
        actual_pools = {host:[e[1] if e[0]==host else e[0] for e in edges
                            if host in e and not all(x in core for x in e)]
                        for host in core}
        variants.append(with_reverse(f"{key}-t{t}",graph(nodes,edges),core,
                                     core_edges,actual_pools,[x for x in spine if x in core]))
    need(variants[original_quota]["original"] ==
         graph(nodes,[*pairs, *((h,leaf) for h in skeleton for leaf in pools[h])]),
         "t=q_v is the exact named original")
    return dict(id=key, skeleton=list(skeleton), skeleton_edges=[list(e) for e in pairs],
                donor=donor, terminal=terminal, target=original_quota,
                movable=movable, fixed={h:len(pools[h]) for h in skeleton if h not in (donor,terminal)},
                variants=variants)


def roster():
    return {"rows":[
        register("J1",("p0","p1","p2"),(("p1","v"),),(1,1,1,3),"v","p1"),
        register("J2",("p0","p1","p2","p3","p4"),(("p2","v"),),(1,0,0,0,1,3),"v","p2"),
        register("J3",("p0","p1","p2"),(("p1","b1"),("p1","v")),(1,1,1,1,2),"v","p1"),
    ]}


def fixtures():
    return {"rows":[
        register("A",("u",),(("u","v"),),(0,5),"v","u"),
        register("B",("w","u"),(("u","v"),),(3,0,1),"v","u"),
        register("C",("p0","p1","p2","p3","p4"),(("p2","v"),),(1,0,0,0,1,1),"v","p2"),
        register("C0",("p0","p1","p2","p3","p4"),(("p2","v"),),(1,0,0,0,1,1),"p0","p1"),
        register("C4",("p0","p1","p2","p3","p4"),(("p2","v"),),(1,0,0,0,1,1),"p4","p3"),
        register("P",("w","u"),(("u","v"),),(1,0,1),"v","u"),
    ]}


def certify(row,t,h,colored,budget):
    variant = row["variants"][t]
    labels = dict(h)
    pools = variant["pools"]
    for host in sorted(set(colored)|set(pools)):
        slots = [leaf for leaf in pools.get(host,[]) if leaf not in labels]
        values = sorted(colored.get(host,[]))
        budget.charge(4+len(slots)+len(values))
        need(len(slots)==len(values),"exact actual host demand in named extraction")
        for leaf,value in zip(slots,values,strict=True):
            need(leaf not in labels,"unique named receipt")
            labels[leaf]=value
    return {"t":t, "graph":variant["original_digest"], **verify_named(variant,labels,budget.charge,budget.meter)}
