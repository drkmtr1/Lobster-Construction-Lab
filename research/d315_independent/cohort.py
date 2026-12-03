"""Bind the exact named profiles, literal reversals and duplicate disposition."""
from pathlib import Path

from lcl.model import build_graph
from research.d310_core_edge_split.cohort import graph, identity
from research.d314_mirror import cohort as inherited

OLD=Path("evidence/validation/D314_MIRRORED_ODD_COMPONENTS/ORIGINALS.json")
OLD_SHA="8b10856387069b823cde9fc091bca00f0d81d0c0b96535b8509cab3bc8a3e5aa"
PROFILES=(
    [[1],[0,2],[],[1]],
    [[2],[],[1,0],[1],[]],
    [[1,1],[],[2],[0],[1]],
    [[0,2],[1],[],[1,1],[0]],
    [[1],[0,1],[2],[],[1]],
    [[1,2],[],[0,1],[1],[]],
    [[1],[0],[],[2],[1],[]],
    [[2],[],[1],[0,1],[],[1]],
)


def profile_row(key,profile):
    g=build_graph(profile)
    rev=build_graph(list(reversed(profile)))
    mapping={}
    for v in g["vertices"]:
        kind,where,*rest=v.split(":")
        mapping[v]=":".join((kind,str(len(profile)-1-int(where)),*rest))
    adj={v:[] for v in g["vertices"]}
    for v,w in g["edges"]:
        adj[v].append(w)
        adj[w].append(v)
    core=sorted(v for v in adj if len(adj[v])>1)
    pool={v:sorted(w for w in adj[v] if w not in core) for v in core}
    edges=sorted(sorted((v,w)) for v,w in g["edges"] if v in core and w in core)
    return dict(id=key,original=g,original_digest=identity(g),reverse=rev,reverse_digest=identity(rev),
                reverse_map=mapping,core=core,core_edges=edges,spine=g["spine"],
                pools=pool,quotas=[len(pool[v]) for v in core])


def identity_code(g,charge):
    # Induction on a rooted tree: equality of sorted child codes gives exact isomorphism.
    n=len(g["vertices"])
    charge(80*n*n)
    adj={v:[] for v in g["vertices"]}
    for u,v in g["edges"]:
        adj[u].append(v)
        adj[v].append(u)
    def code(v,parent):
        return "("+"".join(sorted(code(w,v) for w in adj[v] if w!=parent))+")"
    return min(code(v,None) for v in adj)


def roster(meter):
    old,seal,_=meter.read(OLD,OLD_SHA)
    prior={}
    for row in old["rows"]:
        code=identity_code(row["original"],meter.charge)
        prior.setdefault(code,[]).append(dict(id=row["id"],digest=row["original_digest"]))
    rows=[]
    scheduled=[]
    skipped=[]
    seen={}
    for i,p in enumerate(PROFILES,1):
        meter.charge(1500)
        row=profile_row(f"G{i}",p)
        inspect(row,meter.charge)
        if len(row["original"]["vertices"])>16:
            raise ValueError("issued original order cap")
        code=identity_code(row["original"],meter.charge)
        scheduled.append(row|{"unrooted_code":code})
        if code in prior or code in seen:
            skipped.append(dict(id=row["id"],code=code,reason="exact unrooted tree equality",
                                same=prior.get(code,seen.get(code))))
        else:
            rows.append(row)
        seen.setdefault(code,[dict(id=row["id"],digest=row["original_digest"])])
    return dict(rows=rows,scheduled=scheduled,skipped=skipped,comparison_sha=seal)


def inspect(row,charge):
    g,rev,mp=(row[x] for x in ("original","reverse","reverse_map"))
    vertices=g["vertices"]
    charge(90*len(vertices)**2)
    edges={frozenset(e) for e in g["edges"]}
    core={v for v in vertices if sum(v in e for e in edges)>1}
    ce={e for e in edges if e<=core}
    pools={v:set().union(*(e-{v} for e in edges-ce if v in e)) for v in core}
    if not (len(vertices)<=16 and len(ce)<=12 and core==set(row["core"])
            and ce=={frozenset(e) for e in row["core_edges"]}
            and pools=={u:set(xs) for u,xs in row["pools"].items()}
            and row["quotas"]==[len(pools[v]) for v in row["core"]]
            and len(mp)==len(vertices)==len(rev["vertices"])
            and set(mp)==set(vertices) and set(mp.values())==set(rev["vertices"])
            and {frozenset(mp[v] for v in e) for e in edges}=={frozenset(e) for e in rev["edges"]}
            and identity(g)==row["original_digest"] and identity(rev)==row["reverse_digest"]):
        raise ValueError("exact D315 named graph, core, quotas, and reversal")
    if "profile" in g:
        charge(40*len(g["vertices"])**2)
        if profile_row(row["id"],g["profile"])!=row:
            raise ValueError("exact profile and independently reconstructed physical reversal")


def fixtures():
    r=inherited.named
    single=inherited.with_reverse("Fsingle",graph(["s"],[]),[],[],{},[])
    edge=inherited.with_reverse("Fedge",graph(["u","v"],[("u","v")]),[],[],{},[])
    cover=r("Fperfect",("p","q"),(("p","q"),),(1,1),("p","q"))
    odd=r("Fodd",("u",),(),(2,),("u",))
    star=r("Fstar",("u0","u1","u2"),(("u0","u2"),("u2","u1")),(1,1,2),("u0","u2","u1"))
    strict=r("Fstrict",("u1","v1","u2","u3","u4","v4"),
                 (("u1","v1"),("u1","u2"),("u2","u3"),("u3","u4"),("u4","v4")),
                 (0,2,3,1,0,2),("u1","u2","u3","u4"))
    reflected=r("Freflect",("u",),(),(6,),("u",))
    return dict(rows=[single,edge,cover,odd,star,strict,reflected])
