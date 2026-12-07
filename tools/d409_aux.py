"""Named auxiliary completion and exact fixed-slot connector allocation."""
from bisect import bisect_left
from collections import Counter
from functools import cache
from itertools import combinations
from math import comb, gcd

from d403_signed import graceful, graph_id, require
from d404_core import adjacency
from d408_select import numbers, slot_matching


class Limit(Exception):
    """A finite stop with a retained cursor."""


def normalized(u,v):
    return tuple(sorted((u,v)))


def saturating(graph, largest):
    """Lexically first size extremum, conditional on saturation of nonleaves."""
    adj = adjacency(graph)
    root = min(v for v in adj if len(adj[v])>1)

    @cache
    def solve(u,parent,matched_above):
        children = sorted(adj[u]-{parent})
        choices = [None] if matched_above else children
        if not matched_above and len(adj[u])<=1:
            choices = [None,*choices]
        options = []
        for selected in choices:
            picked = [] if selected is None else [normalized(u,selected)]
            for v in children:
                result = solve(v,u,v==selected)
                if result is None:
                    break
                picked.extend(result)
            else:
                options.append(tuple(sorted(picked)))
        return min(options,key=lambda edges:(-len(edges) if largest else len(edges),edges),default=None)

    result = solve(root,None,False)
    require(result is not None,'No nonleaf-saturating matching')
    return result


def model(graph, matching):
    adj = adjacency(graph)
    genuine = sorted(normalized(*e) for e in matching)
    seen = {v for e in genuine for v in e}
    require(len(seen)==2*len(genuine) and all(v in adj.get(u,()) for u,v in genuine)
            and all(len(adj[v])==1 for v in adj.keys()-seen),'Wrong genuine matching owners')
    auxiliary = sorted(adj.keys()-seen)
    temps = {v:f'~D409:temporary:{v}' for v in auxiliary}
    require(not set(temps.values()) & adj.keys(), 'Temporary name collision')
    pairs = [list(e) for e in genuine] + [[v,temps[v]] for v in auxiliary]
    group = {v:i for i,pair in enumerate(pairs) for v in pair}
    links = [[] for _ in pairs]
    edges = []
    for edge in graph['edges']:
        u,v = normalized(*edge)
        a,b = group[u],group[v]
        if a!=b:
            links[a].append((b,u,v))
            links[b].append((a,v,u))
            edges.append((a,b,u,v))
    even = {0:pairs[0][0]}
    work = [0]
    while work:
        i = work.pop()
        for j,u,v in links[i]:
            if j not in even:
                even[j] = v if even[i]==u else next(x for x in pairs[j] if x!=v)
                work.append(j)
    require(len(even)==len(pairs) and len(edges)==len(pairs)-1,'Invalid connected quotient')
    connectors = [[a,b,int(even[a]!=u),u,v] for a,b,u,v in edges]
    require(all(p==int(even[b]!=v) for a,b,p,u,v in connectors),'Incorrect physical phase')
    return dict(pairs=pairs,even=[even[i] for i in range(len(pairs))],auxiliary=auxiliary,
                m=len(genuine),h=len(auxiliary),connectors=connectors,temporary=temps)


def choose_at(n,k,ordinal):
    values = []
    low = 0
    for j in range(k):
        for v in range(low,n):
            block = comb(n-v-1,k-j-1)
            if ordinal < block:
                values.append(v)
                low = v+1
                break
            ordinal -= block
    require(len(values)==k and ordinal==0,'Invalid combination ordinal')
    return tuple(values)


def menu(q,charge):
    h,m = q['h'],q['m']
    n = m+h
    even = sum(q['even'][g]==q['pairs'][g][0] for g in range(m,n))
    size = comb(n,h)
    step = max(1,size*618//1000)
    while gcd(step,size)!=1:
        step += 1
    ordinal = 0
    for j in range(size):
        charge(transitions=2*n*n)
        slots = choose_at(n,h,j*step%size)
        for a in combinations(slots,even):
            charge(transitions=2*n)
            yield (ordinal,slots,a)
            ordinal += 1


def band(B,h):
    """Exact extendible old-even bins, as masks keyed by the new payment."""
    A = tuple(range(2,2*len(B)+1,2))
    require(all(b<=a<=b+h for a,b in zip(A,B,strict=True)),'Inconsistent radial target palette')
    answer = {}
    for i,b in enumerate(B):
        mask = 1 << (i+1)
        for j in range(i+1,len(B)):
            if A[j]>b+h or A[j-1]<B[j]:
                break
            mask |= 1 << (j+1)
        for j in range(i-1,-1,-1):
            if A[j]<b or A[j+1]>B[j]+h:
                break
            mask |= 1 << (j+1)
        answer[b] = mask
    return answer


class SlotFrame:
    def __init__(self,q,frame,lane,charge,note):
        self.q = q
        self.frame = frame
        self.lane = lane
        self.charge = charge
        self.note = note
        self.n = q['m']+q['h']
        self.ranks = [-1]*self.n
        self.scope = dict(frame=frame,stack=[],states=0)
        self.neighbors = [[] for _ in self.ranks]
        for a,b,p,u,v in q['connectors']:
            self.neighbors[a].append((b,p))
            self.neighbors[b].append((a,p))
        self.siblings = {}
        classes = {}
        for g in range(q['m'],self.n):
            require(len(self.neighbors[g])==1,'Auxiliary group must be a quotient leaf')
            key = tuple(self.neighbors[g][0])
            classes.setdefault(key,[]).append(g)
        for roots in classes.values():
            for g in roots:
                self.siblings[g] = roots

    def setup(self):
        _,X,X0 = self.frame
        n,h,m = self.n,self.q['h'],self.q['m']
        self.scope['next'] = ['compile-slot-frame']
        self.charge(transitions=16*n*n, differences=3*n*n)
        c = 2*n-1
        low = set(X0)
        high = set(X)-low
        L = sorted([c-2*x for x in low]+[2*x for x in high])
        W = sorted(abs(c-4*x) for x in X)
        self.B = tuple(2*j-bisect_left(W,2*j) for j in range(1,n))
        self.required = sum(1<<w for w in self.B)
        self.scope.update(B=self.B,L=L,W=W)
        if self.lane=='D' and all((a+h)//2 < (b+1)//2 for a,b in zip(self.B,self.B[1:])):
            self.note('no-even-bin-reuse',self.scope)
            return False
        xsets = [sum(1<<x for x in s) for s in (low,high)]
        core = ((1<<n)-1) ^ xsets[0] ^ xsets[1]
        self.domains = [core]*m + [xsets[int(self.q['even'][g]!=self.q['pairs'][g][0])]
                                  for g in range(m,n)]
        phases = [[2*i for i in range(n)],[c-2*i for i in range(n)]]
        compressed = [[z-bisect_left(L,z) for z in row] for row in phases]
        self.table = [[[abs(a-b) for b in row] for a in row] for row in compressed]
        self.band = band(self.B,h) if self.lane=='G' else None
        return True

    def option(self,g,i,target,old,repeat):
        new_target,new_old = target,old
        for v,p in self.neighbors[g]:
            j = self.ranks[v]
            if j<0:
                continue
            weight = self.table[p][i][j]
            final = 1<<weight
            d = abs(i-j)
            before = 1<<d
            if (not self.required & final or new_target & final or
                (self.lane=='G' and (new_old & before or not self.band[weight] & before))):
                return None
            repeat |= bool(new_old & before)
            new_target |= final
            new_old |= before
        return new_target,new_old,repeat

    def domains_at(self,pending,used,target,old,repeat):
        masks={}
        choice=None
        best=None
        for g in pending:
            available = self.domains[g] & ~used
            siblings = self.siblings.get(g,())
            self.charge(transitions=2+2*len(siblings))
            for s in siblings:
                j=self.ranks[s]
                if j>=0:
                    available &= ((1<<j)-1 if g<s else ~((1<<(j+1))-1))
            projected = 0
            admissible = []
            for i in numbers(available):
                self.scope['next'] = ['rank-domain',g,i]
                self.charge(transitions=6+4*len(self.neighbors[g]),differences=len(self.neighbors[g]))
                row = self.option(g,i,target,old,repeat)
                if row is not None:
                    admissible.append((i,row))
                    projected |= 1<<i
            masks[g]=projected
            if not admissible:
                self.note('empty-group-domain',self.scope,dict(group=g,available=available))
                return None
            priority=(len(admissible),-len(self.neighbors[g]),g)
            if best is None or priority<best:
                best=priority
                choice=(g,admissible)
        return choice,masks

    def host_capacity(self,pending,masks):
        self.charge(transitions=4*self.n*self.n)
        for g in range(self.n):
            if self.ranks[g]<0:
                continue
            pay=0
            qty=0
            relevant=[(v,p) for v,p in self.neighbors[g] if v in pending and v>=self.q['m']]
            for v,p in relevant:
                qty+=1
                self.scope['next']=['host-capacity',g,v]
                self.charge(transitions=self.n+1)
                for x in numbers(masks[v]):
                    pay |= 1 << self.table[p][self.ranks[g]][x]
            if pay.bit_count()<qty:
                self.note('actual-host-capacity',self.scope,dict(host=g,demand=qty,payments=pay))
                return False
        return True

    def dfs(self,pending,used,target,old,repeat):
        self.scope['next']=['allocation-state',len(pending)]
        self.charge(states=1,transitions=12*self.n)
        self.scope['states']+=1
        yield None
        if not pending:
            require(target==self.required,'Full-rank connector inventory did not close')
            if self.lane=='G' or repeat:
                yield tuple(self.ranks)
            else:
                self.note('graceful-quotient-excluded-from-D',self.scope)
            return
        candidates = self.domains_at(pending,used,target,old,repeat)
        if candidates is None:
            return
        (g,rows),masks=candidates
        depth=self.n-len(pending)
        if depth and depth%3==1:
            if not self.host_capacity(pending,masks):
                return
            union=0
            for v in masks.values():
                union |= v
            if union.bit_count()<len(masks):
                self.note('rank-Hall-union',self.scope,dict(domains=masks))
                return
            if len(masks)<=8:
                self.scope['next']=['rank-Hall']
                self.charge(transitions=len(masks)**2*self.n)
                if not slot_matching(masks):
                    self.note('rank-Hall',self.scope,dict(domains=masks))
                    return
        tail=[v for v in pending if v!=g]
        for i,values in rows:
            self.ranks[g]=i
            self.scope['stack'].append(('rank',g,i))
            yield from self.dfs(tail,used|(1<<i),*values)
            self.scope['stack'].pop()
            self.ranks[g]=-1

    def solve(self):
        if self.setup():
            yield from self.dfs(list(range(self.n)),0,0,0,False)


def certificate(row,q,frame,ranks,lane,charge):
    n = len(q['pairs'])
    c = 2*n-1
    original = row['original']
    charge(checks=1,transitions=20*n*n,differences=4*len(original['edges'])+n)
    require(sorted(ranks)==list(range(n)), 'Bad quotient alphabet')
    f = {v:2*ranks[i] if v==q['even'][i] else c-2*ranks[i]
         for i,pair in enumerate(q['pairs']) for v in pair}
    temps = q['temporary']
    require(all(t in f and v in original['vertices'] and t not in original['vertices']
                for v,t in temps.items()),'Bad temporary identity')
    L = sorted(f[t] for t in temps.values())
    X = tuple(sorted(ranks[g] for g in range(q['m'],n)))
    X0 = tuple(sorted(ranks[g] for g in range(q['m'],n) if q['even'][g]==q['pairs'][g][0]))
    require((X,X0)==(tuple(frame[1]),tuple(frame[2])),'False phase-slot receipt')
    W = sorted(abs(f[v]-f[t]) for v,t in temps.items())
    g = {v:f[v]-bisect_left(L,f[v]) for v in original['vertices']}
    charge(differences=len(original['edges']))
    graceful(original,g,row['id'])
    connector=[]
    bins=Counter()
    for a,b,p,u,v in q['connectors']:
        d=abs(ranks[a]-ranks[b])
        crossings=[t for t in L if min(f[u],f[v])<t<max(f[u],f[v])]
        new=abs(g[u]-g[v])
        require(2*d-len(crossings)==new,'Bad actual connector interval')
        bins[d]+=1
        connector.append(dict(owner=[u,v],old=2*d,half=d,crossings=crossings,payment=new,phase=p))
    missing=[d for d in range(1,n) if not bins[d]]
    repeated={d:k for d,k in bins.items() if k>1}
    require((lane=='D')==bool(repeated)==bool(missing),'Bad auxiliary quotient lane')
    genuine=[dict(owner=[u,v],old=abs(f[u]-f[v]),payment=abs(g[u]-g[v])) for u,v in q['pairs'][:q['m']]]
    return dict(frame=frame,ranks=ranks,old_labeling=f,temporary=L,removed_weights=W,
                B=[2*j-bisect_left(W,2*j) for j in range(1,n)],original_labeling=g,connectors=connector,
                genuine=genuine,missing_half=missing,repeated_half=repeated,
                original_weights=[(u,v,abs(g[u]-g[v])) for u,v in original['edges']],
                provenance='joint labeled auxiliary quotient and physical compression')
