"""D384 exact seed, guarded composition and nested reflection baseline."""
from collections import Counter
from frontier385 import window

def bind(f,nums,names):
    f.update(zip(names,nums,strict=True))


def local_seed(row,p):
    u,b,leaves=row["root"],row["branches"],row["leaves"]
    q=[len(leaves[x]) for x in b]
    T=sum(q)
    last=0
    f={u:0}
    delta=Counter()
    if p is None:
        for j,(v,t) in enumerate(zip(b,q,strict=True)):
            f[v]=T+len(b)-j
            bind(f,range(last+1,last+t+1),leaves[v])
            last+=t
        bind(f,range(T+len(b)+1,T+len(b)+1+len(leaves[u])),leaves[u])
        delta.update(range(T+1,T+len(b)))
        for v in b[:-1]:
            delta[f[v]-max(f[x] for x in leaves[v])-1]-=1
        return f,0,1,delta
    if not b:
        bind(f,range(p+2,p+2+len(leaves[u])),leaves[u])
        return f,p+1,-1,delta
    for j,(v,t) in enumerate(zip(b,q,strict=True)):
        f[v]=T+p+len(b)+1-j
        bind(f,range(last+1,last+t+1),leaves[v])
        last+=t
    bind(f,range(T+p+len(b)+2,T+p+len(b)+2+len(leaves[u])),leaves[u])
    delta[T+1]+=1
    delta[p+1]-=1
    delta.update(range(T+p+2,T+p+len(b)+1))
    for v in b[:-1]:
        delta[f[v]-max(f[x] for x in leaves[v])-1]-=1
    return f,T+1,1,delta


def section_quotas(row):
    return [len(row["leaves"][v]) for v in row["branches"]]


def single(row,p):
    qs=section_quotas(row)
    if not qs:
        return True
    if p is None:
        return len(qs)==1 or set(qs)=={1} or (len(qs)==2 and qs[0]==qs[1])
    if len(qs)!=1:
        return False
    t=qs[0]
    d=len(row["leaves"][row["root"]])
    return d>=(0 if t==p else 1 if t>p else p+1)


def pure_section(row,p):
    f,c,eps,_=local_seed(row,p)
    leaves=row["leaves"]
    u=row["root"]
    bs=row["branches"]
    if not bs:
        return f,c,eps
    q=section_quotas(row)
    if p is None:
        flipped=bs[1::2] if set(q)=={1} else bs[1:] if len(bs)==2 else []
        for v in flipped:
            names=[v,*leaves[v]]
            coords=[f[x] for x in names]
            axis=min(coords)+max(coords)
            for x in names:
                f[x]=axis-f[x]
        return f,c,eps
    v=bs[0]
    t=q[0]
    if t==p:
        return f,c,eps
    if t>p:
        for x,y in list(f.items()):
            if p+1<=y<=t+p+3:
                f[x]=p+1 if y==t+p+3 else y+1
        return f,t+2,1
    b=2*p+t+3
    f={u:0,v:b}
    bind(f,range(p+2,p+t+2),leaves[v])
    L=t+p+2+len(leaves[u])
    bind(f,[*range(p+t+2,b),*range(b+1,L+1)],leaves[u])
    return f,p+1,-1


def pair_section(A,B,n):
    u,w=A["root"],B["root"]
    v,z=A["branches"][0],B["branches"][0]
    la,lb=A["leaves"],B["leaves"]
    t=len(la[v])
    a=t+2+len(lb[w])+n
    f={u:0,w:a,v:a+t+1,z:t+1}
    bind(f,range(1,t+1),la[v])
    bind(f,range(a+1,a+t+1),lb[z])
    bind(f,range(a+t+2,a+t+2+len(la[u])),la[u])
    bind(f,range(t+2,t+2+len(lb[w])),lb[w])
    return f,t+2+len(lb[w]),1


def place_sections(view,steps,kind,meter):
    i=0
    base,sign=0,1
    f={}
    sections=view["sections"]
    for k in steps:
        j=i+k
        p=view["sizes"][j] if j<len(sections) else None
        for _ in sections[i:j]:
            meter.event("b",100+10*len(f))
        if kind=="seed":
            labels,c,eps,_=local_seed(sections[i],p)
        elif k==1:
            labels,c,eps=pure_section(sections[i],p)
        else:
            labels,c,eps=pair_section(sections[i],sections[i+1],0 if p is None else p+1)
        f.update({u:base+sign*x for u,x in labels.items()})
        base+=sign*c
        sign*=eps
        i=j
    return f


def tiles(view,meter):
    rows=view["sections"]
    paths={len(rows):[]}
    for i in reversed(range(len(rows))):
        meter.event("b",100)
        p=view["sizes"][i+1] if i+1<len(rows) else None
        if i+1 in paths and single(rows[i],p):
            paths[i]=[1,*paths[i+1]]
            continue
        if i+2 in paths:
            a,b=map(section_quotas,rows[i:i+2])
            if len(a)==1 and a==b:
                paths[i]=[2,*paths[i+2]]
    return paths.get(0)


def reflection(graph,root,original,meter):
    adj={u:[] for u in graph["vertices"]}
    for u,v in graph["edges"]:
        adj[u].append(v)
        adj[v].append(u)
    order=[root]
    parent={root:None}
    for u in order:
        for v in sorted(adj[u]):
            if v not in parent:
                parent[v]=u
                order.append(v)
    sub={u:[u] for u in order}
    for u in reversed(order[1:]):
        sub[parent[u]].extend(sub[u])
    m=len(order)-1
    remaining={d:1 for d in range(1,m+1)}
    options={}
    incident={d:[] for d in remaining}
    for v in order[1:]:
        meter.event("b",50+14*len(sub[v]))
        actual={original[u] for u in sub[v]}
        mid=min(actual)+max(actual)
        d0=abs(original[v]-original[parent[v]])
        d1=abs(mid-original[v]-original[parent[v]])
        if d0==d1 or {mid-x for x in actual}!=actual:
            remaining[d0]-=1
        else:
            options[v]=(d0,d1)
            incident[d0].append(v)
            incident[d1].append(v)
    if min(remaining.values(),default=0)<0:
        return None,[]
    variables=set(options)
    choices={}
    def assign(v,d):
        variables.remove(v)
        choices[v]=d
        remaining[d]-=1
    while True:
        progress=False
        for d in remaining:
            meter.event("b",18+4*len(incident[d]))
            edges=[v for v in incident[d] if v in variables]
            if not 0<=remaining[d]<=len(edges):
                return None,[]
            if len(edges)==1:
                v=edges[0]
                a,b=options[v]
                assign(v,d if remaining[d] else a if b==d else b)
                progress=True
        if not progress:
            break
    # Any still viable all-one component can only be a cycle.
    for d in remaining:
        meter.event("b",10+4*len(incident[d]))
        degree=sum(v in variables for v in incident[d])
        if degree not in (0,2) or degree!=2*remaining[d]:
            return None,[]
    while variables:
        v=min(variables)
        target=options[v][0]
        while v in variables:
            meter.event("b",30)
            assign(v,target)
            left=[w for w in incident[target] if w in variables]
            if not left:
                break
            v=left[0]
            x,y=options[v]
            target=x if y==target else y
    if any(remaining.values()):
        return None,[]
    f=original.copy()
    switches=[]
    for u in order[1:]:
        meter.event("b",10+8*len(sub[u]))
        if u in choices and choices[u]==options[u][1]:
            switches.append(u)
            axis=min(f[x] for x in sub[u])+max(f[x] for x in sub[u])
            for x in sub[u]:
                f[x]=axis-f[x]
    return f,switches


def raw_seed(view,graph,meter):
    m=len(graph["edges"])
    f=place_sections(view,[1]*len(view["spine"]),"seed",meter)
    sections=[]
    total=Counter()
    for i,row in enumerate(view["sections"]):
        meter.event("b",120)
        p=view["sizes"][i+1] if i+1<len(view["spine"]) else None
        delta=local_seed(row,p)[3]
        total.update(delta)
        sections.append([row["root"],sorted([d,n] for d,n in delta.items() if n)])
    weights=Counter(abs(f[u]-f[v]) for u,v in graph["edges"])
    assert sorted(f.values())==list(range(m+1))
    assert {d:n for d,n in total.items() if n}=={d:weights[d]-1 for d in range(1,m+1) if weights[d]!=1}
    cores={u for row in view["sections"] for u in row["leaves"]}
    core=Counter(abs(f[u]-f[v]) for u,v in graph["edges"] if u in cores and v in cores)
    return {"labels":f,"local_defects":sections,"delta":m-len(weights),
            "repeated_core":sorted([d,n] for d,n in core.items() if n>1)}


def corrections(view,graph,seed,meter):
    plan=tiles(view,meter)
    comp=place_sections(view,plan,"corrected",meter) if plan is not None else None
    reflected,switches=reflection(graph,view["spine"][0],seed["labels"],meter)
    return {"composition":comp,"tile_lengths":plan,"reflection":reflected,"switches":switches}
