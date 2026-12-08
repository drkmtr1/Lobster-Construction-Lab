"""Independent exact maximum donor matchings and quota-ranked source orders."""
from collections import Counter
from functools import cache

from d403_signed import digest, graph_id, named, require
from d406_slots import sweep
from d409_aux import model
from d411_freeze import adjacency, paths_from, witness
from d412_freeze import source


def topology(original):
    adj=adjacency(original['vertices'],original['edges'])
    require(len(adj)>=3,'Use the elementary matching for singleton and edge')
    core={u for u in adj if len(adj[u])>1}
    ca={u:adj[u]&core for u in core}
    leaves={u:sorted(adj[u]-core) for u in core}
    positive={u for u in core if leaves[u]}
    spine=witness(ca,1)
    require(spine and spine[0] in positive and spine[-1] in positive,'Core witness requires positive ends')
    require(all(u in positive for u in core-set(spine)),'Zero-quota core vertex off witness')
    runs=[]
    open_run=[]
    flank=None
    for v in spine:
        if v in positive:
            if open_run:
                runs.append(dict(path=open_run,left=flank))
                open_run=[]
            flank=v
        else:
            open_run.append(v)
    for r in runs:
        a=r['path']
        eligible=[(u,v) for v in a[::2] for u in sorted(ca[v]&positive)] if len(a)%2 else []
        r['eligible']=sorted(eligible)
    return ca,leaves,list(spine),runs


def optimal(runs,leaves):
    """Exact lexicographic mate selection on the contracted donor forest."""
    graph={}
    edge={}
    for i,r in enumerate(runs):
        if len(r['path'])%2==0:
            continue
        x=(0,i)
        graph[x]=set()
        for u,v in r['eligible']:
            y=(1,u)
            require((x,y) not in edge,'Repeated actual donor/run incidence in a tree')
            graph[x].add(y)
            graph.setdefault(y,set()).add(x)
            left=(u,v)==(r['left'],r['path'][0])
            edge[x,y]=edge[y,x]=(int(len(leaves[u])==1),int(left),(i,u,v))

    @cache
    def solve(x,parent,above):
        children=sorted(graph[x]-{parent})
        targets=[None] if above else children+([None] if x[0]==1 else [])
        results=[]
        for y in targets:
            sub=[solve(z,x,z==y) for z in children]
            if any(v is None for v in sub):
                continue
            c,e,rows=(0,0,[]) if y is None else (*edge[x,y][:2],[edge[x,y][2]])
            results.append((c+sum(q[0] for q in sub),e+sum(q[1] for q in sub),
                            tuple(sorted(rows+[a for q in sub for a in q[2]]))))
        return min(results,default=None)

    remain=set(graph)
    donors=[]
    while remain:
        root=min(remain)
        seen={root}
        todo=[root]
        while todo:
            u=todo.pop()
            for v in graph[u]-seen:
                todo.append(v)
                seen.add(v)
        require(sum(len(graph[u]) for u in seen)==2*(len(seen)-1),'Contracted donor graph is not a forest')
        answer=solve(root,None,False)
        require(answer is not None,'Left-flank matching is available')
        donors.extend(answer[2])
        remain-=seen
    return sorted(donors)


def match(leaves,runs,donors):
    chosen={i:(u,v) for i,u,v in donors}
    used={u for _,u,_ in donors}
    require(len(used)==len(donors)==len(chosen),'Donors must be distinct')
    edges=[]
    for i,row in enumerate(runs):
        run=row['path']
        if i in chosen:
            owner,zero=chosen[i]
            require((owner,zero) in row['eligible'],'Ineligible actual donor')
            q=run.index(zero)
            edges.append((owner,zero))
            chunks=(run[:q],run[q+1:])
        else:
            require(len(run)%2==0,'Odd zero run lacks a donor')
            chunks=(run,)
        for p in chunks:
            edges.extend(zip(p[::2],p[1::2],strict=True))
    edges.extend((u,leaves[u][0]) for u in sorted(leaves) if leaves[u] and u not in used)
    return sorted(sorted(e) for e in edges)


def matchings(original):
    ca,leaves,path,runs=topology(original)
    left=[(i,r['left'],r['path'][0]) for i,r in enumerate(runs) if len(r['path'])%2]
    chosen=optimal(runs,leaves)
    nu=sum(bool(x) for x in leaves.values())+sum(len(r['path'])//2 for r in runs)
    output=[]
    for kind,donors in (('L',left),('Q',chosen)):
        matching=match(leaves,runs,donors)
        q=model(original,matching)
        require(q['m']==nu,'Maximum cardinality verification')
        quota=Counter(next(u if v==a else a for u,a in original['edges'] if v in (u,a))
                      for v in q['auxiliary'])
        expect={u:len(lvs)-1+int(u in {v for _,v,_ in donors}) for u,lvs in leaves.items() if lvs}
        require(quota==+Counter(expect),'Physical residual quotas differ')
        require(all(sum(quota[v]>0 for v in pair)<=1 for pair in matching),'Two active hosts in one genuine group')
        output.append(dict(policy=kind,donors=donors,matching=matching,matching_sha=digest(matching),
                           model=q,quota=dict(sorted(quota.items())),active=len(quota)))
    return dict(spine=path,runs=runs,nu=nu,quotas={u:len(x) for u,x in sorted(leaves.items())},choices=output)


def geometry(row):
    base,hosts=source(row)
    q=row['model']
    m=q['m']
    conn=[[a,b,u,v] for a,b,p,u,v in q['connectors'] if a<m and b<m]
    adj=adjacency(range(m),[(a,b) for a,b,u,v in conn])
    path=witness(adj,1)
    require(path,'Genuine contree must be a caterpillar')
    qsum=[sum(row['quota'].get(v,0) for v in pair) for pair in q['pairs'][:m]]
    def offset(i):
        return m-1-min(2*i,2*m-1-2*i)
    results=[]
    seen={}
    for direction,d in enumerate((path,path[::-1])):
        normal,_=sweep(dict(pairs=q['pairs'][:m],connectors=conn),list(d))
        weighted=normal.copy()
        for u in d:
            group=adj[u]-set(d)
            nodes=sorted(group,key=lambda i:(-qsum[i],tuple(q['pairs'][i])))
            slots=sorted((normal[i] for i in group),key=lambda i:(offset(i),i))
            weighted.update(zip(nodes,slots,strict=True))
        for policy,ranks in (('C',normal),('W',weighted)):
            labels={v:2*ranks[i] if q['even'][i]==v else 2*m-1-2*ranks[i]
                    for i,pair in enumerate(q['pairs'][:m]) for v in pair}
            token=tuple(sorted(labels,key=labels.__getitem__))
            order=min(token,token[::-1])
            f={v:i for i,v in enumerate(order)}
            weights=[abs(f[u]-f[v]) for u,v in base['edges']]
            require(sorted(weights)==list(range(1,2*m)),'Independent strong palette failed')
            i=len(results)
            dup=seen.get(order)
            if dup is None:
                seen[order]=i
            cost=sum(qsum[g]*offset(j) for g,j in ranks.items())
            upper=sum(v for u,v in row['quota'].items() if f[u]>=m)
            results.append(dict(index=i,policy=policy,direction=direction,path=list(d),
              ranks=[ranks[g] for g in range(m)],order=list(order),reflected=order!=token,
              weights=weights,defect=0,category='strong',charge_offset=cost,upper_quota=upper,
              center_cross=all((f[u]<m)!=(f[v]<m) for u,v in base['edges']),
              central_bound=upper*(q['h']-upper),duplicate_of=dup))
    return dict(base=base,base_id=graph_id(base),hosts=hosts,attempts=results)
