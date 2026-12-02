"""Width-block geometry and complete primary finite affine certificate."""
from research.d290_adaptive_phase import model as trees

require=trees.require


def mark(row,tick):
    n=row["n"]
    adj=trees.adjacency(row["edges"],n)
    core={v for v in range(n) if len(adj[v])>1}
    tick(n+2*len(row["edges"]))
    if all(sum(u in core for u in adj[v])<=2 for v in core):
        return None
    sizes=[sum(len(adj[u])==1 for u in adj[v]) for v in range(n)]
    hosts=[v for v in range(n) if sizes[v]]
    return hosts if len(hosts)>=2 and max(sizes)<=2 else None


def registry(source,tick):
    rows=[]
    for row in source["rows"]:
        if not row["paths"]:
            continue
        hosts=mark(row,tick)
        if hosts is None:
            continue
        adj=trees.adjacency(row["edges"],row["n"])
        parents={}
        for path in row["paths"]:
            root=path[0]
            _,parent,_=trees.rooted(adj,root,tick)
            parents[str(root)]=[parent[v] for v in range(row["n"])]
        core={v for v in range(row["n"]) if len(adj[v])>1}
        hub=next((v for v in core if len(set(adj[v])&core)==len(core)-1),None)
        proof=None
        if len(core)>=4 and hub is not None and all(len(adj[v])==2 for v in core-{hub}):
            if row["n"]==2*len(core)-1 and len(adj[hub])==len(core)-1:
                proof="SUBDIVIDED_STAR"
            if row["n"]==2*len(core) and len(adj[hub])==len(core):
                proof="CORONA_STAR"
        rows.append(row|dict(hosts=hosts,parents=parents,proof=proof,hub=hub if proof else None))
    return rows


def lanes(labels):
    n=len(labels)
    place=[[],[]]
    for v in sorted(range(n),key=labels.__getitem__):
        place[labels[v]%2].append(v)
    place[1].reverse()
    return place


def single(row,labels,host,gaps,tick):
    n=len(labels)
    require(len(gaps)==2 and all(type(v) is int and 0<=v<=(n+1-p)//2 for p,v in enumerate(gaps)),
            "exact single-axis gap types and bounds")
    c=2*(n//2)-1
    g0,g1=gaps
    z=[f//2 if f%2==0 else (c-f)//2 for f in labels]
    above=[int(x>=gaps[f%2]) for f,x in zip(labels,z)]
    p=labels[host]%2
    a=z[host]
    delta=c-2*(a+gaps[1-p])+2*(1-above[host])
    if delta*(1-2*above[host])<=0:
        return False
    weights={2*(gaps[p]-a if not above[host] else a+1-gaps[p]),abs(delta)}
    tick(n)
    for u,v in row["edges"]:
        tick(1)
        if labels[u]%2==labels[v]%2:
            weight=2*abs((z[u]+above[u])-(z[v]+above[v]))
        else:
            old=c-2*(z[u]+z[v])
            slope=1-above[u]-above[v]
            if old*slope<0:
                return False
            weight=abs(old+2*slope)
        if weight in weights:
            return False
        weights.add(weight)
    return len(weights)==n+1 and min(weights)==1 and max(weights)==n+1


def certificate(row,labels,layout,tick):
    """Exact constants and coefficients in the even-half and odd-rank spectra."""
    n,hosts=len(labels),row["hosts"]
    k=len(hosts)
    require(n==row["n"] and all(type(x) is int for x in labels) and sorted(labels)==list(range(n)),
            "exact seed label alphabet")
    tick(n+len(row["edges"]))
    require(sorted(abs(labels[a]-labels[b]) for a,b in row["edges"])==list(range(1,n)),
            "supplied graceful seed")
    place=lanes(labels)
    tick(n+2*k)
    if len(layout)!=2 or any(sorted(word)!=sorted(place[p]+list(range(n,n+k)))
                             or [v for v in word if v<n]!=place[p] for p,word in enumerate(layout)):
        return None
    pos=[{},{}]
    profiles=[{},{}]
    for p,word in enumerate(layout):
        vector=[0]*(k+1)
        for j,v in enumerate(word):
            tick(k+1)
            pos[p][v]=j
            profiles[p][v]=tuple(vector)
            vector[0 if v<n else v-n+1]+=1

    c=2*(n//2)-1
    stacks=[[],[]]

    def sub(x,y,sign=1):
        return [sign*(a-b) for a,b in zip(x,y)]

    def odd_sum(x,y):
        return [c-2*(x[0]+y[0]),*(2-2*(a+b) for a,b in zip(x[1:],y[1:]))]

    def record(p,key,minimum,i=None):
        tick(k+1)
        stacks[p].append((key,minimum,i))

    for j,(u,v) in enumerate(row["edges"]):
        p,q=labels[u]%2,labels[v]%2
        x,y=profiles[p][u],profiles[q][v]
        tick(k+1)
        if p==q:
            d=sub(x,y,1 if pos[p][u]>pos[q][v] else -1)
            record(0,f"E{j}",d)
        else:
            raw=odd_sum(x,y)
            s=1 if raw[0]>0 else -1
            if any(s*u<0 for u in raw[1:]):
                return None
            record(1,f"E{j}",[(s*raw[0]-1)//2,*(s*x//2 for x in raw[1:])])
    for i,h in enumerate(hosts):
        p=labels[h]%2
        block=n+i
        x=profiles[p][h]
        y=profiles[p][block]
        s=1 if pos[p][h]<pos[p][block] else -1
        even=sub(y,x,s)
        if s==-1:
            even[0]+=1
            even[i+1]-=1
        tick(2*(k+1))
        record(0,f"B{i}",even,i)
        raw=odd_sum(x,profiles[1-p][block])
        if s*(raw[0]+raw[i+1])<=0 or any(s*v<0 for j,v in enumerate(raw[1:]) if j!=i):
            return None
        odd=[(s*raw[0]+(2 if s==1 else 0)-1)//2,*(s*x//2 for x in raw[1:])]
        if s==1:
            odd[i+1]-=1
        record(1,f"B{i}",odd,i)
    report=[]
    for p,stack in enumerate(stacks):
        tick((k+1)*len(stack))
        stack.sort(key=lambda e:sum(e[1]))
        prefix=[1-p]+[0]*k
        rows=[]
        for key,coef,i in stack:
            tick(k+1)
            if coef!=prefix:
                return None
            rows.append(dict(key=key,minimum=coef,variable=i))
            prefix[0 if i is None else i+1]+=1
        if prefix!=[(n+1)//2 if p==0 else n//2]+[1]*k:
            return None
        report.append(rows)
    return report


def expanded(row,layout,widths,tick):
    n=row["n"]
    require(len(widths)==len(row["hosts"]) and all(type(w) is int and w>=0 for w in widths)
            and n+2*sum(widths)<=32,"explicit expansion order")
    graph={"vertices":row["graph"]["vertices"][:],"edges":[e[:] for e in row["graph"]["edges"]]}
    c=2*(n//2+sum(widths))-1
    labels={}
    for p,word in enumerate(layout):
        z=0
        for token in word:
            tick(1)
            if token<n:
                atoms=[graph["vertices"][token]]
            else:
                i=token-n
                host=graph["vertices"][row["hosts"][i]]
                atoms=[f"d292:{host}:{p}:{j}" for j in range(widths[i])]
                graph["vertices"].extend(atoms)
                graph["edges"].extend([host,a] for a in atoms)
            for a in atoms:
                tick(1)
                labels[a]=c-2*z if p else 2*z
                z+=1
    return graph,labels
