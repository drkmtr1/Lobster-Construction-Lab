"""Named retained trees, augmentation levels, literal reversals and certificate custody."""
from collections import Counter

from research.d310_core_edge_split.cohort import graph
from research.d314_mirror.cohort import with_reverse
from research.d320_direct_classes.cohort import need, verify_named


SCHEDULE={"K1":122_160,"K2":1_330_560,"K3":1_330_560}
EDGES={
    "K1":("ru","uv","vw","vx","xy"),
    "K2":("ru","uv","vw","wx","vy","yz"),
    "K3":("ru","rv","rw","ua","vb","wc"),
}


def row(case,edges,levels):
    pairs=[list(e) for e in edges]
    names=sorted({x for edge in edges for x in edge}|{"r"})
    n=len(names)
    need(len(pairs)==n-1 and len({frozenset(e) for e in edges})==n-1
         and all(u!=v for u,v in edges),"actual retained edge roster")
    seen={"r"}
    for _ in names:
        seen.update(v for edge in edges if seen.intersection(edge) for v in edge)
    need(seen==set(names),"actual connected retained named tree")
    variants=[]
    for q in levels:
        leaves=[f"leaf:r:{i+1}" for i in range(q)]
        nodes=names+leaves
        actual=[*pairs,*[["r",p] for p in leaves]]
        counts=Counter(w for e in actual for w in e)
        core=[w for w in names if counts[w]>1]
        core_edges=[e for e in actual if all(w in core for w in e)]
        core_degrees=Counter(w for e in core_edges for w in e)
        inner={w for w in core if core_degrees[w]>1}
        inner_degrees=Counter(w for e in core_edges if all(v in inner for v in e) for w in e)
        need(len(core_edges)==max(0,len(core)-1)
             and all(d<=2 for d in inner_degrees.values()),"actual augmented caterpillar core")
        if inner:
            ends=sorted(w for w in inner if inner_degrees[w]<=1)
            need(bool(ends),"actual witnessing core path endpoint")
            path=[ends[0]]
            while len(path)<len(inner):
                next_vertices=[v for edge in core_edges if path[-1] in edge
                               for v in edge if v in inner and v not in path]
                need(len(next_vertices)==1,"actual witnessing core path")
                path.append(next_vertices[0])
        else:
            path=core
        pools={w:[v for e in actual if w in e for v in e if v!=w and counts[v]==1] for w in core}
        variants.append(with_reverse(f"{case}-q{q}",graph(nodes,actual),core,core_edges,pools,path))
    return dict(id=case,names=names,root=names.index("r"),edges=pairs,levels=list(levels),variants=variants)


def roster():
    return {"rows":[row(case,edges,(1,2,3,4)) for case,edges in EDGES.items()]}


def fixtures():
    return {"rows":[row("path2",("ru","uv"),(1,2)),row("half",("ru","uv","vw"),(1,)),
                    row("fold",("ru","uv","uw","ux"),(1,2)),row("star",(),(1,2)),row("edge",("ru",),(1,2))]}


def named_labeling(record,q,h):
    variant=record["variants"][record["levels"].index(q)]
    names=variant["original"]["vertices"]
    m=len(names)-1
    unused=[x for x in range(m+1) if x not in h]
    need(len(unused)==q,"exact retained label domain before complement")
    return dict(zip(names,[*h,*unused],strict=True))


def check_witness(record,q,h,budget):
    variant=record["variants"][record["levels"].index(q)]
    labels=named_labeling(record,q,h)
    return verify_named(variant,labels,budget.charge,budget.meter)
