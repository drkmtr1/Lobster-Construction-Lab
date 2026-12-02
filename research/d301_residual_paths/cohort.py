"""Literal D301 registration, independent of placement and allocation."""
from research.d293_compact_spectrum.model import graph_row, need

A = (4, (("a","v1"),("b","v2")))
B = (3, (("a0","v0"),("a1","v0"),("b0","v1"),("c0","v2")))
C = (5, (("a0","v1"),("a1","v1"),("b0","v3"),("b1","v3")))


def make(key, stage, length, branches, counts, charge):
    spine = [f"v{i}" for i in range(length)]
    core = spine + [u for u, _ in branches]
    core_edges = [list(e) for e in zip(spine,spine[1:])] + [[v,u] for u,v in branches]
    quotas = dict(zip(core,counts,strict=True))
    pools = {u:[f"leaf:{u}:{i}" for i in range(1,1+q)] for u,q in quotas.items()}
    vertices = core + [v for group in pools.values() for v in group]
    edges = core_edges + [[u,v] for u,group in pools.items() for v in group]
    charge(len(vertices)+len(edges))
    row = graph_row(key,dict(vertices=vertices,edges=edges),spine)
    need(set(row["core"]) == set(core) and row["core_edges"] == core_edges, "literal nonleaf core")
    need(all(set(row["leaf_pools"][u]) == set(pools[u]) for u in core), "literal named leaf pools")
    return dict(stage=stage,row=row,quotas=quotas,pools=pools)


def freeze(charge):
    roster = []
    for a,b in ((2,2),(3,2),(2,3)):
        roster.append(make(f"A{a}{b}","discovery",*A,(2,0,0,1,a,b),charge))
        roster.append(make(f"B{a}{b}","discovery",*B,(0,1,0,2,a,2,b),charge))
    for a,b in ((3,3),(4,2)):
        roster.append(make(f"A{a}{b}","holdout",*A,(2,0,0,1,a,b),charge))
    for a,b in ((3,3),(2,4)):
        roster.append(make(f"B{a}{b}","holdout",*B,(0,1,0,2,a,2,b),charge))
    for q in (0,1):
        roster.append(make(f"C{q}","holdout",*C,(1,q,0,0,1,2,2,2,2),charge))
    for item in roster:
        row, qs = item["row"], list(item["quotas"].values())
        need(max(qs) < len(row["core_edges"]) and sum(q>=2 for q in qs)>=2 and row["order"]<=20,
             "exact cohort and canonical positive-K capacity test")
    need(len({item["row"]["digest"] for item in roster})==12,"distinct literal roster")
    return roster


def fixed(charge):
    return {
        "path":make("fixed-path","fixed",3,(),(3,0,8),charge),
        "path-source":make("fixed-path-source","fixed",3,(),(5,0,1),charge),
        "uniform":make("fixed-uniform","fixed",3,(),(2,2,2),charge),
        "zero-root":make("fixed-zero-root","fixed",3,(),(1,0,1),charge),
    }
