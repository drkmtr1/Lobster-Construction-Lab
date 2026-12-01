"""Exact bounded core and dormant-bank traversals."""
from collections import defaultdict, deque
from itertools import combinations_with_replacement, permutations
from time import perf_counter, process_time


class Limited(Exception):
    pass


class Engine:
    def __init__(self, meter, limits, totals):
        self.meter, self.limits = meter, limits
        self.totals = totals
        self.count = {"core":0,"bank":0}

    def spend(self, kind, general=1):
        configured = self.meter.limits
        if (self.count[kind] >= self.limits[kind] or self.totals[kind] >= self.limits[kind+"_total"]
                or self.meter.events + general >= configured["events"] - min(8_000_000, configured["events"]//4)
                or process_time()-self.meter.start_cpu >= configured["cpu_seconds"]-24
                or perf_counter()-self.meter.start_wall >= configured["wall_seconds"]-24):
            raise Limited()
        self.count[kind] += 1
        self.totals[kind] += 1
        self.meter.charge(general)


SCIENCE = ({"core":2_000_000,"core_total":24_000_000,"bank":500_000,"bank_total":12_000_000},
           {"core":2_000_000,"core_total":24_000_000,"bank":1_000_000,"bank_total":24_000_000})
FIXED = ({"core":50_000,"core_total":200_000,"bank":50_000,"bank_total":200_000},)*2


def adjacency(n, edges):
    adj = [[] for _ in range(n)]
    for a,b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def pendant_start(h, p):
    return h-p+1 if p<=h else p-h


def layout_data(v, labels, banks):
    n = len(labels)
    slots = []
    for j,bank in enumerate(banks):
        h = labels[v["hosts"][j]]
        slots.extend((j,p,pendant_start(h,p),h) for p in bank)
    old = [(min(labels[a],labels[b]),max(labels[a],labels[b]))
           for a,b in v["edges"]]
    return n, slots, old


def orders_for(v, labels, banks, word, spend):
    """Derive the unique positive unit edge order, then test all affine rows."""
    n, slots, old = layout_data(v,labels,banks)
    if len(word)!=len(slots) or len(set(word))!=len(word):
        return None
    vertex = [[] for _ in range(n+1)]
    for z in word:
        vertex[slots[z][1]].append(z)
    if word != [z for grp in vertex for z in grp]:
        return None
    start = [0]*len(slots)
    where = [0]*n
    at = 0
    for p, tokens in enumerate(vertex):
        for z in tokens:
            start[z]=at
            at+=1
        if p<n:
            where[p]=at
            at+=1
    original = [(where[b]-where[a],0,b-a,i) for i,(a,b) in enumerate(old)]
    fresh = [(abs(start[z]-where[h]),1,d,z) for z,(_,_,d,h) in enumerate(slots)]
    seq = sorted(original+fresh)
    if any(s[0]!=j for j,s in enumerate(seq,1)):
        return None
    edge = [[] for _ in range(n+1)]
    retained=0
    for _,is_new,orig,key in seq:
        if is_new:
            if orig!=retained+1:
                return None
            edge[retained].append(key)
        else:
            retained+=1
            if orig!=retained:
                return None
    witness={"labels":list(labels),"banks":[list(b) for b in banks],"vertex":vertex,"edge":edge}
    return witness if affine_rows(v,witness,spend) else None


def affine_rows(v,w,spend):
    """Zero constants plus one coefficient per bank via actual strict spans."""
    n,slots,old=layout_data(v,w["labels"],w["banks"])
    bank_count=len(w["banks"])
    ipos={}
    for p, group in enumerate(w["vertex"]):
        for j,z in enumerate(group):
            if slots[z][1]!=p:
                return False
            ipos[z]=(p,j)
    for d,group in enumerate(w["edge"]):
        if any(slots[z][2]!=d+1 for z in group):
            return False
    if set(ipos)!=set(range(len(slots))) or sorted(z for g in w["edge"] for z in g)!=list(range(len(slots))):
        return False
    old_by_diff={b-a:(a,b) for a,b in old}
    if set(old_by_diff)!=set(range(1,n)):
        return False
    used=[0]*bank_count
    for d in range(1,n+1):
        for z in w["edge"][d-1]:
            _,p,_,h=slots[z]
            a,b=sorted((ipos[z],(h,n+1)))
            counts=[0]*bank_count
            for k,point in ipos.items():
                if a<point<b:
                    counts[slots[k][0]]+=1
            spend(len(slots)+bank_count)
            if counts!=used:
                return False
            used[slots[z][0]]+=1
        if d<n:
            a,b=old_by_diff[d]
            counts=[0]*bank_count
            for j,p,_,_ in slots:
                if a<p<=b:
                    counts[j]+=1
            spend(len(slots)+bank_count)
            if counts!=used:
                return False
    return not w["edge"][-1]


def local_menu(h,n,allow_pair):
    for p in range(n+1):
        yield (p,)
    if allow_pair:
        for side in (range(h+1), range(h+1,n+1)):
            yield from combinations_with_replacement(side,2)


def analytic_candidates(v,labels,eng):
    n=len(labels)
    span=[0]*(n+1)
    all_weights=(1<<(n-1))-1
    for a,b in v["edges"]:
        x,y=sorted((labels[a],labels[b]))
        for p in range(x+1,y+1):
            span[p]|=1<<(y-x-1)
        eng.meter.charge(y-x+1)
    for index,host in enumerate(v["hosts"]):
        h=labels[host]
        opts=[]
        for p in local_menu(h,n,v["qbase"][index]%2==0):
            eng.spend("bank",len(p)+1)
            cuts=[span[j] for j in p]
            bounds=[all_weights & (-1<<(pendant_start(h,j)-1)) for j in p]
            if len(p)==1:
                ok=cuts==bounds
            else:
                ok=(cuts[0]|cuts[1])==(bounds[0]|bounds[1]) and (cuts[0]&cuts[1])==(bounds[0]&bounds[1])
            if ok:
                opts.append(p)
        yield opts


def interleavings(a,b):
    if not a or not b:
        yield (*a,*b)
    else:
        for rest in interleavings(a[1:],b):
            yield (a[0],*rest)
        for rest in interleavings(a,b[1:]):
            yield (b[0],*rest)


def restrictions(vertex,edge,lift):
    return tuple(tuple((lift[a],lift[b]) for group in platter for a,b in zip(group,group[1:]))
                 for platter in (vertex,edge))


def toposort(slots, arcs):
    available=set(slots)
    children=defaultdict(set)
    indegree=dict.fromkeys(available,0)
    for a,b in arcs:
        if b not in children[a]:
            children[a].add(b)
            indegree[b]+=1
    roots=deque(sorted(z for z,d in indegree.items() if d==0))
    result=[]
    while roots:
        a=roots.popleft()
        result.append(a)
        for b in sorted(children[a]):
            indegree[b]-=1
            if not indegree[b]:
                roots.append(b)
    return result if len(result)==len(available) else None


def primary_banks(v,labels,eng):
    n=len(labels)
    local=[]
    for opts in analytic_candidates(v,labels,eng):
        if not opts:
            return None
        local.append(opts)
    choices=[None]*len(local)
    visit_order=sorted(range(len(choices)),key=lambda i:(len(local[i]),i))
    cache={}

    def pair_options(a,ap,b,bp):
        key=(a,ap,b,bp)
        if key in cache:
            eng.spend("bank")
            return cache[key]
        inside={"edges":v["edges"],"hosts":[v["hosts"][a],v["hosts"][b]]}
        count=len(ap)+len(bp)
        lift=[(a,j) for j in range(len(ap))]+[(b,j) for j in range(len(bp))]
        result=[]
        for order in interleavings(tuple(range(len(ap))),tuple(range(len(ap),count))):
            eng.spend("bank",n+count)
            w=orders_for(inside,labels,[ap,bp],list(order),eng.meter.charge)
            if w:
                result.append(restrictions(w["vertex"],w["edge"],lift))
        if len(cache)<2048:
            cache[key]=result
        return result

    def groups_at():
        return [(i,j) for i,p in enumerate(choices) if p is not None for j in range(len(p))]

    def complete(ae):
        lift=groups_at()
        ids={t:i for i,t in enumerate(lift)}
        constraints, _=ae
        by=toposort(lift,constraints)
        word=sorted(by,key=lambda z:choices[z[0]][z[1]])
        return orders_for(v,labels,choices,[ids[z] for z in word],eng.meter.charge)

    def choose(stage, arcs):
        eng.spend("bank")
        if stage==len(visit_order):
            return complete(arcs)
        i=visit_order[stage]
        for p in local[i]:
            eng.spend("bank")
            choices[i]=p
            prior=visit_order[:stage]
            within=(((i,0),(i,1)),) if len(p)==2 and p[0]==p[1] else ()
            own_edge=within if not within or p[0]>labels[v["hosts"][i]] else tuple((b,a) for a,b in within)
            available=[pair_options(j,choices[j],i,p) for j in prior]
            if all(available):
                def merge(k, vs, es):
                    eng.spend("bank",len(vs)+len(es)+1)
                    if toposort(groups_at(),vs) is None or toposort(groups_at(),es) is None:
                        return None
                    if k==len(available):
                        return choose(stage+1,(vs,es))
                    for rv,re in available[k]:
                        found=merge(k+1,vs+rv,es+re)
                        if found:
                            return found
                    return None
                found=merge(0,arcs[0]+within,arcs[1]+own_edge)
                if found:
                    return found
            choices[i]=None
        return None

    return choose(0,((),()))


def literal_layout(v,labels,banks,word,eng):
    """Independent interval arithmetic, evaluating all isolated parameter steps."""
    n=len(labels)
    parent=[]
    cut=[]
    fresh_group=[]
    for j,bank in enumerate(banks):
        for gap in bank:
            parent.append(v["hosts"][j])
            cut.append(gap)
            fresh_group.append(j)
    grouped=[[] for _ in range(n+1)]
    for i in word:
        grouped[cut[i]].append(i)

    def bands(changed):
        pos=[0]*n
        tokens=[(0,0)]*len(word)
        size=0
        for k,line in enumerate(grouped):
            for token in line:
                width=0 if changed==-2 else 1+(changed==fresh_group[token])
                tokens[token]=size,width
                size+=width
            if k<n:
                pos[k]=size
                size+=1
        old=[(abs(pos[labels[a]]-pos[labels[b]]),1) for a,b in v["edges"]]
        new=[]
        for i,(first,width) in enumerate(tokens):
            h=pos[labels[parent[i]]]
            low= h-first-width+1 if cut[i]<=labels[parent[i]] else first-h
            new.append((low,width))
        eng.meter.charge(n+len(word)+len(old))
        return old+new,size

    def tiles(data,size,order):
        at=1
        for e in order:
            lo,w=data[e]
            if lo!=at:
                return False
            at+=w
        return at==size

    baseline,size=bands(-1)
    order=sorted(range(len(baseline)),key=baseline.__getitem__)
    if not tiles(baseline,size,order):
        return None
    zero,zero_size=bands(-2)
    if not tiles(zero,zero_size,order):
        return None
    for j in range(len(banks)):
        isolated,expanded=bands(j)
        if not tiles(isolated,expanded,order):
            return None
    edge=[[] for _ in range(n+1)]
    after=0
    for e in order:
        if e<n-1:
            after+=1
            if zero[e][0]!=after:
                return None
        else:
            edge[after].append(e-(n-1))
    return {"labels":list(labels),"banks":[list(b) for b in banks],"vertex":grouped,"edge":edge}


def independent_banks(v,labels,eng):
    n=len(labels)
    options=[]
    for j,h in enumerate(v["hosts"]):
        local=[]
        each={"edges":v["edges"],"hosts":[h]}
        for bank in local_menu(labels[h],n,v["qbase"][j]%2==0):
            eng.spend("bank")
            if literal_layout(each,labels,[bank],list(range(len(bank))),eng):
                local.append(bank)
        if not local:
            return None
        options.append(local)
    chosen=[]

    def layout():
        by=[[] for _ in range(n+1)]
        group={}
        at=0
        for j,bank in enumerate(chosen):
            for p in bank:
                by[p].append(at)
                group[at]=j
                at+=1
        present=[g for g in by if g]
        order=[]
        def merge(i):
            eng.spend("bank")
            if i==len(present):
                return literal_layout(v,labels,chosen,order,eng)
            for item in permutations(present[i]):
                eng.spend("bank",len(item)+1)
                if any(group[a]==group[b] and a>b for j,a in enumerate(item) for b in item[j+1:]):
                    continue
                order.extend(item)
                ret=merge(i+1)
                del order[-len(item):]
                if ret:
                    return ret
            return None
        return merge(0)

    def choose(i):
        eng.spend("bank")
        if i==len(options):
            return layout()
        for bank in options[i]:
            chosen.append(bank)
            ret=choose(i+1)
            chosen.pop()
            if ret:
                return ret
        return None
    return choose(0)


def primary_cores(v,eng):
    n=len(v["names"])
    adj=adjacency(n,v["edges"])
    order=sorted(range(n),key=lambda i:(-len(adj[i]),i))
    assigned=[-1]*n
    prior=[[k for k in adj[i] if order.index(k)<j] for j,i in enumerate(order)]

    def visit(j,left,used):
        eng.spend("core")
        if j==n:
            return primary_banks(v,assigned,eng)
        i=order[j]
        available=left
        while available:
            bit=available&-available
            available-=bit
            val=bit.bit_length()-1
            charge=used
            eng.meter.charge(len(prior[j])+1)
            for p in prior[j]:
                diff=1<<(abs(val-assigned[p])-1)
                if charge&diff:
                    break
                charge|=diff
            else:
                assigned[i]=val
                ret=visit(j+1,left^bit,charge)
                if ret:
                    return ret
        return None
    return visit(0,(1<<n)-1,0)


def independent_cores(v,eng):
    n=len(v["names"])
    adj=adjacency(n,v["edges"])
    root=max(range(n),key=lambda i:(len(adj[i]),i))
    tree=[(root,-1)]
    for i,p in tree:
        tree.extend((u,i) for u in adj[i] if u!=p)
    assigned=[-1]*n

    def visit(j,used,diffs):
        eng.spend("core")
        if j==n:
            return independent_banks(v,assigned,eng)
        i,p=tree[j]
        choices=diffs
        while choices:
            d=choices&-choices
            choices-=d
            k=d.bit_length()
            for val in (assigned[p]+k,assigned[p]-k):
                eng.meter.charge()
                if 0<=val<n and not used&(1<<val):
                    assigned[i]=val
                    ret=visit(j+1,used|(1<<val),diffs^d)
                    if ret:
                        return ret
        return None
    eng.spend("core")
    for val in range(n):
        assigned[root]=val
        ret=visit(1,1<<val,(1<<(n-1))-1)
        if ret:
            return ret
    return None


def attempt(v,method,eng):
    try:
        w=method(v,eng)
    except Limited:
        return {"status":"INCOMPLETE","counts":eng.count}
    return {"status":"SUPPLIED" if w else "EXHAUSTED","counts":eng.count,"witness":w}


def sweep(v,charge):
    n=len(v["names"])
    adj=adjacency(n,v["edges"])
    needed={i for i,k in enumerate(adj) if len(k)>1}|set(v["hosts"])

    def paths(a):
        tree={a:(a,)}
        work=[a]
        for i in work:
            for j in adj[i]:
                if j not in tree:
                    work.append(j)
                    tree[j]=(*tree[i],j)
                    charge()
        return tree
    if not needed:
        return None
    ways=paths(min(needed))
    end=max(sorted(needed),key=lambda i:len(ways[i]))
    ways=paths(end)
    path=ways[max(sorted(needed),key=lambda i:len(ways[i]))]
    on=set(path)
    if not needed<=on:
        return None
    host={a:j for j,a in enumerate(v["hosts"])}
    lo,hi=1,n+len(host)-1
    values={path[0]:0}
    for j,a in enumerate(path):
        targets=[i for i in adj[a] if i not in on]
        if a in host:
            targets.append(n+host[a])
        if j+1<len(path):
            targets.append(path[j+1])
        for b in targets:
            if j%2:
                values[b]=lo
                lo+=1
            else:
                values[b]=hi
                hi-=1
            charge()
    rank=sorted(values,key=values.__getitem__)
    labels=[0]*n
    new=[]
    banks=[None]*len(host)
    old=0
    for i in rank:
        if i<n:
            labels[i]=old
            old+=1
        else:
            banks[i-n]=(old,)
            new.append(i-n)
    w=orders_for(v,labels,banks,new,charge)
    if w is None:
        raise ValueError("sweep exact formal banks")
    return w
