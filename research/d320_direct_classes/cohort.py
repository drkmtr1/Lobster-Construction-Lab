"""Graph-only custody and independent D290/D293 source maps."""
from pathlib import Path

from lcl.verify import verify_certificate
from research.d290_adaptive_phase.model import sweep
from research.d310_core_edge_split.cohort import graph
from research.d314_mirror.cohort import with_reverse
from research.d316_residual.cohort import inspect

SCHEDULE = {"H1": (16, 8), "H5": (17, 8), "H6": (19, 10)}
E = Path("evidence/validation")
SOURCES = {
    E/"D318_CYCLIC_QUOTIENT_GEOMETRY"/"ORIGINALS.json":
        "313ce24d097155380b24dff7a13156d80795741b02ce764f708cf5e21db0d9f1",
    E/"D319_EDGE_SIGN_INTEGRATION"/"ORIGINALS.json":
        "502707c6e936ed32e23974f62dedc61389e816b4e32b0a7a41607194c4ecf700",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def named_edges(row):
    return tuple(sorted(tuple(sorted(e)) for e in row["original"]["edges"]))


def fold(d, n):
    return min(d, n-d)


def roster(meter):
    tables = []
    for path, seal in SOURCES.items():
        payload, _, _ = meter.read(path, seal)
        tables.append({r["id"]: r for r in payload["rows"]})
    retained = []
    for key, shape in SCHEDULE.items():
        row = tables[0][key]
        need(row == tables[1][key], "literal D318/D319 graph-only continuity")
        inspect(row, meter.charge)
        need((len(row["original"]["vertices"]), len(row["core_edges"])) == shape,
             "actual original size and core edge cap")
        retained.append(row)
    return {"rows": retained}


def sources(row, charge):
    core = sorted(row["core"])
    at = {v:i for i,v in enumerate(core)}
    path = [at[v] for v in row["spine"] if v in at]
    adj = [[] for _ in core]
    for u,v in row["core_edges"]:
        i,j = at[u],at[v]
        adj[i].append(j)
        adj[j].append(i)
    adj = [sorted(xs) for xs in adj]
    need(path and len(path)==len(set(path)) and
         all(v in adj[u] for u,v in zip(path,path[1:])) and
         all(i in path or len(links)==1 and links[0] in path for i,links in enumerate(adj)),
         "actual witnessing caterpillar path")
    n = len(row["original"]["vertices"])
    edges = named_edges(row)
    result = []
    for direction, indexes in enumerate((path, path[::-1])):
        charge(15*n*n)
        labels = sweep(adj,indexes,charge)
        g = dict(zip(core,labels,strict=True))
        s = len(core)-1
        need(sorted(g.values())==list(range(s+1)) and
             sorted(abs(g[u]-g[v]) for u,v in row["core_edges"])==list(range(1,s+1)),
             "independent graceful D290 core")
        weights = {tuple(sorted((u,v))):abs(g[u]-g[v]) for u,v in row["core_edges"]}
        next_weight = s+1
        potentials = g.copy()
        for host in sorted(core,key=g.__getitem__):
            for leaf in sorted(row["pools"][host]):
                charge(12)
                weights[tuple(sorted((host,leaf)))] = next_weight
                potentials[leaf] = g[host]+next_weight
                next_weight += 1
        exact = [weights[e] for e in edges]
        need(next_weight==n and sorted(exact)==list(range(1,n)) and
             len(set(potentials.values()))==n and
             all(abs(potentials[u]-potentials[v])==d for (u,v),d in zip(edges,exact,strict=True)),
             "actual D293 compact source and exact named weights")
        result.append(dict(direction=direction,path=[core[i] for i in indexes],g=g,
                           literal_weights=exact,classes=[fold(d,n) for d in exact]))
    return {"id":row["id"],"edges":[list(e) for e in edges],"sources":result}


def small(key, core, pairs, pools, spine):
    nodes = list(core)+[v for names in pools.values() for v in names]
    edges = [*pairs,*((u,v) for u,names in pools.items() for v in names)]
    return with_reverse(key,graph(nodes,edges),list(core),[list(e) for e in pairs],pools,list(spine))


def fixtures():
    return {"rows":[
        small("FA",("u","v"),(("u","v"),),{"u":["a"],"v":["b","c"]},("u","v")),
        small("FB",("u","v"),(("u","v"),),{"u":["a"],"v":["b"]},("u","v")),
        small("FC",("u","v","w"),(("u","v"),("v","w")),{"u":["a"],"v":[],"w":["b"]},("u","v","w")),
        with_reverse("Fsingle",graph(["x"],[]),[],[],{},[]),
        with_reverse("Fedge",graph(["x","y"],[("x","y")]),[],[],{},[]),
    ]}


def verify_named(row, labels, charge, meter):
    n = len(labels)
    need(set(labels)==set(row["original"]["vertices"]),"exact actual label domain")
    reverse = {row["reverse_map"][u]:n-1-x for u,x in labels.items()}
    spectra = []
    for side, values in (("original",labels),("reverse",reverse)):
        charge(70*n*n)
        meter.named += 1
        need(verify_certificate(row[side],values,row[side+"_digest"])["valid"],
             "unchanged original/reversal checker")
        spectra.append([abs(values[u]-values[v]) for u,v in row[side]["edges"]])
    return {"labels":labels,"reversal":reverse,"differences":spectra}
