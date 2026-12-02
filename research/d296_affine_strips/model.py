"""Exact affine strip arithmetic, typed reservations and fixed reconstruction."""

from collections import Counter

from research.d293_compact_spectrum.model import need


def registry():
    examples=(
        ("A",3,{"r":[0,0],"a":[1,0],"b":[2,2],"c":[3,0]},
         [["r","a"],["r","b"],["r","c"]],["a","b","c"],["r"]),
        ("B",5,{"r":[0,0],"t":[3,0],"a":[5,0],"b":[4,2],"c":[1,0],"e":[2,0]},
         [["r","t"],["r","a"],["r","b"],["t","c"],["t","e"]],["a","b","c","e"],["r","t"]),
    )
    return [dict(case=case,M=M,c=0,K=2,terms=terms,edges=edges,hosts=hosts,spine=spine,
                 reverse_map={u:f"reverse:{u}" for u in terms},
                 reflected_edges=[[f"reverse:{v}",f"reverse:{u}"] for u,v in reversed(edges)],
                 reverse_spine=[f"reverse:{u}" for u in reversed(spine)],
                 leaf_name="leaf:<actual-host>:<1..quota>",reverse_leaf_name="reverse:leaf:<actual-host>:<1..quota>",
                 minimum_scale=32,parity=0,side_extra=4,base_interior=[3,8],walk_lengths=[1,4])
            for case,M,terms,edges,hosts,spine in examples]


def folding(d,z):
    q,r=divmod(z,d)
    if 2*r<=d:
        return r,q,1
    return d-r,q+1,-1


def affine(spec,d,charge):
    charge(1+len(spec["terms"])+len(spec["edges"]))
    need(type(d) is int and d>=1 and type(spec["M"]) is int and spec["M"]>=1
         and type(spec["c"]) is int,"integral affine scale")
    for a,b in spec["terms"].values():
        need(type(a) is int and 0<=a<=spec["M"] and type(b) is int,"integral bounded slope and offset")
    m=spec["M"]*d+spec["c"]
    h={u:a*d+b for u,(a,b) in spec["terms"].items()}
    weights=[abs(h[u]-h[v]) for u,v in spec["edges"]]
    valid=(m>=0 and len(set(h.values()))==len(h) and all(0<=z<=m for z in h.values())
           and len(set(weights))==len(weights) and all(0<w<=m for w in weights))
    return m,h,weights,valid


def make_slots(M,c,d,removed,kind,charge):
    m=M*d+c
    if d<=4*max(1,abs(c)):
        return {folding(d,z):z for z in range(kind,m+1) if z not in removed}
    L=d//2
    slots={}
    for r in range(L+1):
        charge(2*M+3)
        if r==0:
            raw=[(q,1) for q in range(M+int(c>=0))]
        elif d%2==0 and r==L:
            raw=[(q,1) for q in range(M)]
        else:
            raw=[(q,1) for q in range(M+int(r<=c))]
            raw.extend((q,-1) for q in range(1,M+int(-r<=c)))
        for q,sign in raw:
            value=q*d+sign*r
            if value>=kind and value not in removed:
                slots[r,q,sign]=value
    return slots


def carried(d,K,cell,term):
    r,q,sign=cell
    a,b=term
    T=q-a
    w=sign*r-b
    if d<=4*K:
        return folding(d,abs(d*T+w))
    z=d*T+w
    eps=1 if z>=0 else -1
    Q=eps*T
    eta=eps*w
    L=d//2
    if eta>L:
        Q+=1
        eta-=d
    elif eta < -L or (d%2==0 and eta==-L):
        Q-=1
        eta+=d
    return abs(eta),Q,1 if eta>=0 else -1


def strip(spec,d,charge):
    m,h,w,valid=affine(spec,d,charge)
    need(valid and set(spec["hosts"])<=set(h),"admissible actual affine strip")
    K=max(1,abs(spec["c"]),*(abs(b) for a,b in spec["terms"].values()))
    labels=make_slots(spec["M"],spec["c"],d,set(h.values()),0,charge)
    weights=make_slots(spec["M"],spec["c"],d,set(w),1,charge)
    edges=[]
    for cell in sorted(labels):
        for host in spec["hosts"]:
            charge()
            target=carried(d,K,cell,spec["terms"][host])
            if target in weights:
                need(abs(cell[0]-target[0])<=K,"folded offset bandwidth")
                edges.append(((0,*cell),(1,*target),host))
    return labels,weights,edges,K


def transition(c, state, chosen, available, legal, K, charge):
    """Cells are (palette,column,q,sign). Return absolute future reservations."""
    charge(1+len(available)+len(state)+len(chosen))
    used=set(state)
    need(len(used)==len(state) and all(cell in available and c<=cell[1]<c+K for cell in used),
         "invalid incoming reservation")
    for edge in chosen:
        a,b,host=edge
        charge()
        need(edge in legal and min(a[1],b[1])==c and a!=b and a not in used and b not in used
             and max(a[1],b[1])<=c+K,"invalid edge at departing column")
        used.update((a,b))
    need(all(cell in used for cell in available if cell[1]==c),"unmatched departing cell")
    return frozenset(cell for cell in used if cell[1]>c)


def frontier_certificate(spec,d,choices,charge):
    left,right,edges,K=strip(spec,d,charge)
    legal=set(edges)
    cells={(0,*x) for x in left}|{(1,*y) for y in right}
    code=[]
    for x,y,host in choices:
        charge()
        code.append(((0,*folding(d,x)),(1,*folding(d,y)),host))
    used=frozenset()
    history=[]
    for c in range(d//2+1):
        charge(1+len(code))
        local=[e for e in code if min(e[0][1],e[1][1])==c]
        used=transition(c,used,local,cells,legal,K,charge)
        history.append(dict(column=c,selected=len(local),future=sorted(used)))
    need(not used and len(code)==len(left),"exact complete strip certificate")
    return dict(columns=history,counts=dict(Counter(u for _,_,u in choices)))


def frontier_counts(spec,d,charge):
    """Complete frontier enumeration, invoked only on small fixed fixtures."""
    left,right,edges,K=strip(spec,d,charge)
    cells={(0,*x) for x in left}|{(1,*y) for y in right}
    legal=set(edges)
    bins={i:[] for i in range(d//2+1)}
    for edge in edges:
        charge()
        bins[min(edge[0][1],edge[1][1])].append(edge)
    result=Counter()
    def visit(c,state,counts):
        charge()
        if c==len(bins):
            need(not state,"complete empty frontier")
            result[tuple(counts[u] for u in spec["hosts"])]+=1
            return
        departing=sorted(cell for cell in cells if cell[1]==c)
        def local(available,selected):
            charge()
            remaining=[cell for cell in departing if cell not in available]
            if not remaining:
                new=transition(c,state,selected,cells,legal,K,charge)
                visit(c+1,new,counts+Counter(u for _,_,u in selected))
                return
            pivot=remaining[0]
            for edge in bins[c]:
                charge()
                a,b,_=edge
                if pivot in (a,b) and a not in available and b not in available:
                    local(available|{a,b},selected+[edge])
        local(set(state),[])
    visit(0,frozenset(),Counter())
    return result


def table_profile(spec,d,charge):
    """Closed-form table evaluation, with no matching or frontier-state search."""
    labels,weights,edges,K=strip(spec,d,charge)
    H=3*K+1
    L=d//2
    need(L>=2*H,"stable table has nonempty interior")
    records=[]
    for c in range(L+1):
        charge(len(labels)+len(weights)+len(edges)+1)
        left=sorted((q,sign) for r,q,sign in labels if r==c)
        right=sorted((q,sign) for r,q,sign in weights if r==c)
        arcs_here=sorted((a[1]-c,a[2],a[3],b[1]-c,b[2],b[3],u)
                         for a,b,u in edges if min(a[1],b[1])==c)
        records.append(dict(labels=left,weights=right,arcs=arcs_here))
    interior=records[H]
    need(all(x==interior for x in records[H:L-H+1]),"exact homogeneous table")
    return dict(prefix=records[:H],interior=interior,suffix=records[L-H+1:])
