"""Exact forward histories, independently inverse decision and certificates."""
from itertools import combinations, product

from lcl.verify import verify_certificate
from research.d290_adaptive_phase.search import Charge,Limit
from research.d291_lane_gaps import model


def spectrum(labels,edges,tick):
    size=sum(v>=0 for v in labels)
    tick(len(labels))
    seen=set()
    for a,b in edges:
        tick(1)
        if labels[a]<0 or labels[b]<0:
            continue
        w=abs(labels[a]-labels[b])
        if w in seen or not 1<=w<size:
            return False
        seen.add(w)
    return len(seen)==size-1


def forward(row,tick,limit=95_000,stats=None):
    n,edges=row["n"],row["edges"]
    adj=model.prior.adjacency(edges,n)
    stats={} if stats is None else stats
    stats.update(states=0,peak=0)
    for path in row["paths"]:
        root=path[0]
        _,parent,_=model.prior.rooted(adj,root,tick)
        if "parents" in row:
            tick(n)
            model.require(row["parents"][str(root)]==[parent[v] for v in range(n)],
                          "frozen actual parent incidence")
        cache={}
        base_size=1 if n%2 else 2
        live_states=0

        def generate(mask):
            size=mask.bit_count()
            if size==base_size:
                result=tuple(0 if v==root else 1 if (mask>>v)&1 else -1
                             for v in range(n))
                tick(n)
                yield result,None,None,None
                return
            for op in model.deletions(adj,parent,root,mask,tick):
                _,_,a,b=op
                smaller=mask^((1<<a)|(1<<b))
                old_edges=model.current_edges(edges,smaller,tick)
                l0,l1=model.lanes(size-2)
                for j,old in states(smaller):
                    for menu in product(range(l0+1),range(l1+1),(False,True),(False,True)):
                        tick(1)
                        for values in model.restorations(old,op,old_edges,size-2,menu,tick):
                            yield values,smaller,j,(op,menu)

        def states(mask):
            nonlocal live_states
            if mask not in cache:
                tick(1)
                cache[mask]=([],set(),generate(mask))
            table,seen,iterator=cache[mask]
            j=0
            while True:
                tick(1)
                if j==len(table):
                    for entry in iterator:
                        values=entry[0]
                        tick(1)
                        if values in seen:
                            continue
                        tick(1)
                        if live_states>=limit:
                            raise Limit("retained exact state allowance")
                        seen.add(values)
                        table.append(entry)
                        live_states+=1
                        stats["states"]+=1
                        stats["peak"]=max(live_states,stats["peak"])
                        break
                    else:
                        return
                yield j,table[j][0]
                j+=1

        mask=(1<<n)-1
        try:
            for j,_ in states(mask):
                history=[]
                while True:
                    tick(1)
                    labels,smaller,parent_index,step=cache[mask][0][j]
                    record=dict(labels=labels)
                    if step is not None:
                        record.update(operation=step[0],menu=step[1])
                    history.append(record)
                    if smaller is None:
                        break
                    mask,j=smaller,parent_index
                return dict(root=root,history=history[::-1],method="PRIMARY"),stats
        finally:
            cache.clear()
    return None,stats


def literal_pairs(adj,live,root,tick):
    """Enumerate deletions by live undirected degrees, without forward parents."""
    for a,b in combinations(sorted(live-{root}),2):
        tick(1+len(adj[a])+len(adj[b]))
        aa=set(adj[a])&live
        bb=set(adj[b])&live
        if len(aa)==len(bb)==1 and aa==bb:
            yield ("siblings",next(iter(aa)),a,b)
        elif aa=={b} and len(bb)==2:
            yield ("path",next(iter(bb-{a})),b,a)
        elif bb=={a} and len(aa)==2:
            yield ("path",next(iter(aa-{b})),a,b)


def inverse(row,tick):
    n,edges=row["n"],row["edges"]
    adj=model.prior.adjacency(edges,n)
    values=[-1]*n
    count=0

    def retract(labels,live,root):
        nonlocal count
        tick(1)
        count+=1
        size=len(live)
        if size<=2:
            if labels[root]==0 and (size==1 or any(v!=root and labels[v]==1 and v in adj[root] for v in live)):
                return [dict(labels=labels)]
            return None
        m=size-2
        old_l=((m+1)//2,m//2)
        old_c=2*old_l[1]-1
        for op in literal_pairs(adj,live,root,tick):
            kind,h,a,b=op
            x,y=labels[a],labels[b]
            if x%2==y%2 or (kind=="path" and x%2!=labels[h]%2):
                continue
            even,odd=(y,x) if x%2 else (x,y)
            gaps=(even//2,(old_c+2-odd)//2)
            remaining=live-{a,b}
            for flips in product((False,True),repeat=2):
                tick(1)
                old=[-1]*n
                for u in remaining:
                    tick(1)
                    f=labels[u]
                    p=f%2
                    z=(old_c+2-f)//2 if p else f//2
                    z-=z>gaps[p]
                    if flips[p]:
                        z=old_l[p]-1-z
                    old[u]=old_c-2*z if p else 2*z
                if spectrum(old,edges,tick):
                    hist=retract(old,remaining,root)
                    if hist is not None:
                        hist.append(dict(labels=labels,operation=op,menu=(*gaps,*flips)))
                        return hist
        return None

    def assign(x,remaining,used):
        tick(1)
        if x<0:
            for path in row["paths"]:
                root=path[0]
                tick(1)
                if values[root]%2==0:
                    hist=retract(values[:],set(range(n)),root)
                    if hist is not None:
                        return dict(root=root,history=hist,method="INDEPENDENT")
            return None
        for v in remaining:
            tick(1+len(adj[v]))
            if x==0 and n>1:
                tick(len(adj[v]))
                if not any(values[u]==n-1 for u in adj[v]):
                    continue
            weights=[values[u]-x for u in adj[v] if values[u]>=0]
            if len(weights)!=len(set(weights)) or any(d in used for d in weights):
                continue
            values[v]=x
            got=assign(x-1,remaining-{v},used|set(weights))
            values[v]=-1
            if got is not None:
                return got
        return None

    return assign(n-1,set(range(n)),set()),count


def audit(row,rec,meter,tick):
    n,edges=row["n"],row["edges"]
    adj=model.prior.adjacency(edges,n)
    root=rec["root"]
    model.require(root in {p[0] for p in row["paths"]},"eligible actual root")
    previous=None
    views=0
    for entry in rec["history"]:
        labels=entry["labels"]
        live={v for v in range(n) if labels[v]>=0}
        size=len(live)
        tick(n+len(edges))
        model.require(len(labels)==n and all(type(f) is int and f>=-1 for f in labels)
                      and sorted(labels[v] for v in live)==list(range(size)) and root in live
                      and labels[root]%2==0 and spectrum(labels,edges,tick),"exact literal stage spectrum")
        if previous is None:
            model.require(size==(1 if n%2 else 2) and labels[root]==0
                          and (size==1 or next(iter(live-{root})) in adj[root]),"exact actual base")
        else:
            kind,h,a,b=entry["operation"]
            lp={v for v,f in enumerate(previous) if f>=0}
            valid=set(literal_pairs(adj,live,root,tick))
            model.require(live-lp=={a,b} and lp<=live and
                          ((kind,h,a,b) in valid or (kind=="siblings" and (kind,h,b,a) in valid)),
                          "actual restored incidence")
            g0,g1,r0,r1=entry["menu"]
            l0,l1=model.lanes(size-2)
            c=2*l1-1
            model.require(type(g0) is type(g1) is int and 0<=g0<=l0 and 0<=g1<=l1
                          and type(r0) is bool and type(r1) is bool,
                          "declared lane menu")
            fresh={2*g0,c+2-2*g1}
            model.require({labels[a],labels[b]}==fresh and
                          (kind=="siblings" or labels[a]%2==labels[h]%2),"actual restored phases")
            for u in lp:
                tick(1)
                old=previous[u]
                p=old%2
                z=(c-old)//2 if p else old//2
                stop=g1 if p else g0
                moved=(c+2-labels[u])//2 if p else labels[u]//2
                moved-=moved>stop
                expected=(l1-1-z if r1 else z) if p else (l0-1-z if r0 else z)
                model.require(labels[u]%2==p and moved==expected,"literal inverse stage binding")
        previous=labels
        views+=1
    model.require(previous is not None and all(f>=0 for f in previous),"complete original history")
    meter.named+=1
    model.require(meter.named<=meter.limits["named_evaluations"],"protected checker allowance")
    labels=dict(zip(row["graph"]["vertices"],previous,strict=True))
    audit=verify_certificate(row["graph"],labels,expected_graph_digest=row["digest"])
    model.require(audit["valid"],"unchanged original-target checker")
    return views


def run_science(registry,prior_certs,path,meter):
    dispositions={}
    terminal="COMPLETE"
    starts=0
    for row in registry:
        key=row["digest"]
        tick=Charge(meter,2_000_000,1_000_000,True)
        stats={}
        launch=0
        try:
            got=model.hub(row,tick)
            if got is None:
                starts+=1
                launch=1
                got,stats=forward(row,tick,stats=stats)
            if got is not None:
                meter.write(path/("history-"+key+".json"),got)
                views=audit(row,got,meter,tick)
                dispositions[key]=dict(status="SUPPORTED",method=got["method"],events=tick.count,
                                       starts=launch,views=views,**stats)
        except Limit as err:
            dispositions[key]=dict(status="INCOMPLETE",reason=str(err),events=tick.count,starts=launch,**stats)
            terminal="INCOMPLETE"
            break
        finally:
            tick.finish()
        if got is not None:
            continue
        adverse=Charge(meter,12_000_000,1_000_000,True)
        starts+=1
        meter.write(path/("primary-exhausted-"+key+".json"),dict(events=tick.count,**stats))
        meter.write(path/("ordinary-"+key+".json"),prior_certs[key])
        try:
            surprise,checks=inverse(row,adverse)
            if surprise is None:
                terminal="OBSTRUCTED"
            else:
                meter.write(path/("contradiction-"+key+".json"),surprise)
                audit(row,surprise,meter,adverse)
                terminal="CONTRADICTION"
            dispositions[key]=dict(status=terminal,primary_events=tick.count,inverse_events=adverse.count,
                                   inverse_calls=checks,starts=2,**stats)
        except Limit as err:
            dispositions[key]=dict(status="INCOMPLETE",reason=str(err),primary_events=tick.count,
                                   inverse_events=adverse.count,starts=2,**stats)
            terminal="INCOMPLETE"
        finally:
            adverse.finish()
        break
    for row in registry:
        dispositions.setdefault(row["digest"],dict(status="UNVISITED",starts=0))
    model.require(starts<=28,"exact traversal-start allowance")
    meter.write(path/"RAW_DISPOSITIONS.json",dict(terminal=terminal,starts=starts,rows=dispositions))
    return dict(terminal=terminal,starts=starts,supported=sum(r["status"]=="SUPPORTED" for r in dispositions.values()))
