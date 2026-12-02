"""Frozen named D302 cases and deterministic supplied-spine source construction."""
from research.d293_compact_spectrum.model import graph_row, need

SKELETONS=(
    ("A",4,(("v1","a"),("v2","b"))),
    ("B",3,(("v0","a0"),("v0","a1"),("v1","b0"),("v2","c0"))),
    ("C",5,(("v1","a0"),("v1","a1"),("v3","b0"),("v3","b1"))),
)
PAIRS=((1,4),(2,3),(3,2),(4,1))


def core_data(key,length,branches,q,goals,require_nonleaf=True):
    spine=[f"v{i}" for i in range(length)]
    core=spine+[v for _,v in branches]
    edges=[list(pair) for pair in zip(spine,spine[1:])]+[list(e) for e in branches]
    tokens=[f"l{i}" for i in range(1,q+1)]
    rows=[]
    for suffix,counts in goals:
        need(len(counts)==len(core) and sum(counts)==q,"literal goal counts")
        pools={u:[f"leaf:{u}:{i}" for i in range(1,c+1)] for u,c in zip(core,counts)}
        vertices=core+[v for u in core for v in pools[u]]
        actual=edges+[[u,v] for u in core for v in pools[u]]
        row=graph_row(key+suffix,dict(vertices=vertices,edges=actual),spine)
        need(not require_nonleaf or (row["core"]==core and row["core_edges"]==edges),
             "actual target nonleaf core")
        rows.append(dict(quota=list(counts),pools=pools,row=row))
    return dict(key=key,spine=spine,core=core,edges=edges,tokens=tokens,goals=rows)


def freeze(charge):
    goals_a=[(f"{a}{b}",(2,0,0,1,a,b)) for a,b in PAIRS]
    goals_b=[(f"{a}{b}",(0,1,0,2,a,2,b)) for a,b in PAIRS]
    goals_c=[(f"{a}{b}",(a,1,b,1,1,1,1,1,1)) for a,b in ((1,2),(2,1),(3,0))]
    out=[core_data(*s,q,g) for s,q,g in zip(SKELETONS,(8,10,10),(goals_a,goals_b,goals_c),strict=True)]
    for case in out:
        for goal in case["goals"]:
            charge(1+2*goal["row"]["order"])
    return out


def fixed_fixture():
    return core_data("P",4,(),2,[("02",(0,0,0,2))],require_nonleaf=False)


def sweep(vertices,edges,spine,charge):
    order={v:i for i,v in enumerate(vertices)}
    on_spine=set(spine)
    adj={v:[] for v in vertices}
    charge(len(vertices)+len(edges))
    for u,v in edges:
        adj[u].append(v)
        adj[v].append(u)
    lab={spine[0]:0}
    lo,hi=1,len(vertices)-1
    high=True
    expected=hi
    for index,u in enumerate(spine):
        off=sorted((v for v in adj[u] if v not in on_spine),key=order.get)
        if index+1<len(spine):
            v=spine[index+1]
            need(v in adj[u],"declared spine actual edge")
            off.append(v)
        charge(len(adj[u])+len(off)+1)
        for v in off:
            need(v not in lab and lo<=hi,"supplied spine covers actual tree")
            if high:
                lab[v]=hi
                hi-=1
            else:
                lab[v]=lo
                lo+=1
            need(abs(lab[u]-lab[v])==expected,"descending exact sweep")
            expected-=1
        high=not high
    need(len(lab)==len(vertices) and expected==0,"full actual source sweep")
    return lab


def seeds(case,charge):
    c,t,edges,P=map(case.get,("core","tokens","edges","spine"))
    all_at=[0]*len(t)
    L=sweep(c,edges,P,charge)
    L.update({leaf:len(edges)+i for i,leaf in enumerate(t,1)})
    source=edges+[[P[0],l] for l in t]
    S=sweep(c+t,source,list(reversed(P)),charge)
    out={}
    for key,lab in (("L",L),("S",S)):
        state=dict(hosts=all_at,coords=[lab[u] for u in c+t])
        charge(len(c)+2*len(t)+len(edges))
        need(set(lab.values())==set(range(len(source)+1)) and len(lab)==len(c)+len(t)
             and sorted(abs(lab[u]-lab[v]) for u,v in source)==list(range(1,len(source)+1)),
             "exact independently supplied graceful source")
        if state not in out.values():
            out[key]=state
    return out
