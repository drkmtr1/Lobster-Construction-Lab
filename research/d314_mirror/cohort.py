"""Freeze the ten named inputs before any discovered label, and disjoint controls."""
from pathlib import Path

from research.d310_core_edge_split.cohort import graph, identity

OLD = Path("evidence/validation/D310_CORE_EDGE_SPLIT/ORIGINALS.json")
OLD_SHA = "deaf559ed3fc9a40745d57091274d3abd2a636ed2b06dd2598a8f420a1273e7b"
FIELDS = ("id", "original", "original_digest", "reverse", "reverse_digest",
          "reverse_map", "core", "core_edges", "spine", "pools", "quotas")
IDS = ("C3-1", "C3-2", "C4-1", "C4-2", "M2-1", "M2-2", "M3-1", "M3-2", "M4-1", "M4-2")
MS = (
    ("M2", 4, ((0,"a"),(1,"b"),(2,"c"),(3,"d")), ((0,0,0,0,2,1,2,1),(0,0,0,0,3,2,2,2))),
    ("M3", 5, ((1,"a"),(1,"b"),(3,"c")), ((1,0,0,0,1,2,2,1),(2,0,0,0,2,2,1,1))),
    ("M4", 6, ((0,"a"),(0,"b"),(5,"c")), ((0,0,0,0,0,0,3,2,2),(1,0,0,0,0,1,2,2,2))),
)


def with_reverse(case, original, core, edges, pools, spine):
    order = original["vertices"]
    backwards = {v: f"reverse:{len(order)-1-i}" for i,v in enumerate(order)}
    reverse = graph(reversed(list(backwards.values())),
                    ((backwards[v],backwards[u]) for u,v in reversed(original["edges"])))
    return dict(id=case, original=original, original_digest=identity(original),
                reverse=reverse, reverse_digest=identity(reverse), reverse_map=backwards,
                core=list(core), core_edges=[list(e) for e in edges], spine=list(spine),
                pools=pools, quotas=[len(pools[v]) for v in core])


def named(case, core, edges, quotas, spine):
    pools = {v: [f"leaf:{v}:{i+1}" for i in range(q)] for v,q in zip(core,quotas,strict=True)}
    original = graph([*core,*(x for p in pools.values() for x in p)],
                     [*edges,*((v,x) for v,p in pools.items() for x in p)])
    return with_reverse(case,original,core,edges,pools,spine)


def roster(meter):
    previous,seal,_ = meter.read(OLD,OLD_SHA)
    meter.charge(9000)
    rows = [{field:r[field] for field in FIELDS} for r in previous if r["id"] in IDS[:4]]
    for case,n,attachments,vectors in MS:
        path = tuple(f"p{i}" for i in range(n))
        core = path+tuple(v for _,v in attachments)
        edges = tuple(zip(path,path[1:]))+tuple((path[i],v) for i,v in attachments)
        for index,quotas in enumerate(vectors,1):
            rows.append(named(f"{case}-{index}",core,edges,quotas,path))
    if tuple(row["id"] for row in rows)!=IDS:
        raise ValueError("literal registered roster")
    return dict(source=seal, rows=rows)


def inspect(row,charge):
    original,reverse,mp = (row[key] for key in ("original","reverse","reverse_map"))
    vertices=original["vertices"]
    charge(90*len(vertices)**2)
    edges = {frozenset(e) for e in original["edges"]}
    core = {v for v in vertices if sum(v in edge for edge in edges)>1}
    core_edges = {e for e in edges if e<=core}
    leaves = {v: set().union(*(e-{v} for e in edges-core_edges if v in e)) for v in core}
    graph_good = (len(mp)==len(vertices)==len(reverse["vertices"]) and set(mp)==set(vertices)
                  and set(mp.values())==set(reverse["vertices"])
                  and {frozenset(mp[v] for v in e) for e in edges}=={frozenset(e) for e in reverse["edges"]})
    metadata_good = (core==set(row["core"]) and core_edges=={frozenset(e) for e in row["core_edges"]}
                     and leaves=={u:set(v) for u,v in row["pools"].items()}
                     and row["quotas"]==[len(leaves[v]) for v in row["core"]])
    if not (graph_good and metadata_good and identity(original)==row["original_digest"]
            and identity(reverse)==row["reverse_digest"] and len(vertices)<=17 and len(core_edges)<=8):
        raise ValueError("literal graph or graph identities")


def fixtures():
    mirror = named("Fmirror", ("a","p","q","b"), (("a","p"),("p","q"),("q","b")),
                   (2,0,2,1), ("a","p","q","b"))
    star = named("Fstar", ("p",), (), (4,), ("p",))
    zero = named("Fzero", ("p","q"), (("p","q"),), (3,1), ("p","q"))
    pair = named("Fpair", ("p","q"), (("p","q"),), (3,2), ("p","q"))
    perfect = named("Fperfect", ("p","q"), (("p","q"),), (1,1), ("p","q"))
    two=named("Ftwo",("u","v"),(("u","v"),),(2,2),("u","v"))
    non=named("Fnon",("v0","v1","v2","v3"),(("v0","v1"),("v1","v2"),("v2","v3")),
              (2,1,1,2),("v0","v1","v2","v3"))
    single=with_reverse("Fsingle",graph(["s"],[]),[],[],{},[])
    edge=with_reverse("Fedge",graph(["p","q"],[("p","q")]),[],[],{},[])
    return dict(rows=[mirror,star,zero,pair,perfect,two,non,single,edge])
