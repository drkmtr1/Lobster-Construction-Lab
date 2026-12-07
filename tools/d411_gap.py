"""Exact original-sized geometry and physical free-bank allocation."""
from collections import defaultdict

from d403_signed import graceful, require


def gaps(n, x):
    k = len(x)
    require(k and sorted(set(x))==list(x) and 0<=x[0]<=x[-1]<n,'Invalid fixed coordinates')
    return (x[0],*(b-a-1 for a,b in zip(x,x[1:])),n-1-x[-1])


def occupied(g):
    return sum(v>0 for v in g[1:-1])+int(g[0]+g[-1]>0)


def raw_lift(q,labels):
    """Canonical alternating lift with the first remaining endpoint even."""
    phase = {v:int(v!=q['even'][i]) for i,p in enumerate(q['pairs']) for v in p}
    names = sorted(labels,key=labels.__getitem__)
    flip = phase[names[0]]
    r = len(q['pairs'])
    lifted = {}
    j = 0
    for v in names:
        j += (phase[v]^flip) ^ (j%2)
        lifted[v] = j
        j += 1
    require(j<=2*r,'Gap support cannot lift the phase word')
    empty = set(range(2*r))-set(lifted.values())
    for p in (0,1):
        slots = sorted(i for i in empty if i%2==p)
        names = sorted(v for v in q['temporary'].values() if (phase[v]^flip)==p)
        lifted.update(zip(names,slots,strict=True))
    return lifted,flip


def eligible(bank):
    return [s for s in bank['schedules'] if s['duplicate_of'] is None and s['weight_status']=='ELIGIBLE']


def families(row,lane):
    """Disjoint C schedules or G order/weight families, with complete ancestry."""
    for bank in row['banks']:
        grouped = {}
        for s in eligible(bank):
            key = s['index'] if lane=='C' else (tuple(s['order']),tuple(s['weights']))
            grouped.setdefault(key,[]).append(s)
        for group in grouped.values():
            yield bank,group


class Geometry:
    def __init__(self,row,bank,group,lane,meter,scope,parent=None):
        self.row,self.bank,self.group,self.lane = row,bank,group,lane
        self.seed = group[0]
        self.order = self.seed['order']
        self.n,self.k = row['order'],len(self.order)
        self.ell,self.m = self.n-self.k,row['model']['m']
        self.meter,self.scope = meter,scope
        self.reference = {tuple(s['relative']):s['index'] for s in group}
        self.parent = parent
        self.order_index = {v:i for i,v in enumerate(self.order)}

    def screen(self):
        for (u,v),w in zip(self.bank['fixed_edges'],self.seed['weights'],strict=True):
            distance = abs(self.order_index[u]-self.order_index[v])
            q = w-distance
            if not 0<=q<=self.ell or min(distance,q)+min(self.k-distance,self.ell-q)<self.m:
                return dict(edge=[u,v],weight=w,distance=distance,gap_sum=q,free=self.ell)
        return None

    def canonical(self):
        p = self.seed['relative']
        stop = self.n-p[-1]
        if stop<=0:
            yield 'canonical-span',dict(span=p[-1],order=self.n)
        for t in range(stop):
            self.meter.charge(frames=1,transitions=128*self.k)
            self.scope['translation'] = t
            yield 'geometry',tuple(v+t for v in p)

    def released(self):
        k = self.k
        self.meter.charge(transitions=8*(k+1)**3)
        adj = [[] for _ in range(k)]
        for u,v in self.bank['fixed_edges']:
            i,j = self.order_index[u],self.order_index[v]
            adj[i].append(j)
            adj[j].append(i)
        group = [-1]*k
        local = [0]*k
        members = []
        for i in range(k):
            if group[i]>=0:
                continue
            g = len(members)
            members.append([])
            todo = [i]
            group[i] = g
            while todo:
                j = todo.pop()
                members[g].append(j)
                local[j] = self.seed['relative'][j]-self.seed['relative'][i]
                for z in adj[j]:
                    if group[z]<0:
                        group[z] = g
                        todo.append(z)
        count = len(members)
        # D[i][j] bounds t_i - t_j. The last variable is the zero anchor.
        d = [[0 if i==j else 4*self.n for j in range(count+1)] for i in range(count+1)]
        for i,g in enumerate(group):
            d[g][count] = min(d[g][count],self.ell+i-local[i])
            d[count][g] = min(d[count][g],local[i]-i)
        run_min = 2 if k==self.m else 1
        for i in range(k-1):
            a,b = group[i:i+2]
            d[a][b] = min(d[a][b],local[i+1]-local[i]-run_min)
        if k==self.m:
            d[group[-1]][group[0]] = min(d[group[-1]][group[0]],
                                        self.n-2-local[-1]+local[0])
        for s in range(count+1):
            for i in range(count+1):
                for j in range(count+1):
                    d[i][j] = min(d[i][j],d[i][s]+d[s][j])
        if any(d[i][i]<0 for i in range(count+1)):
            yield 'translation-infeasible',dict(components=members)
            return
        self.scope['components'] = members
        translation = []

        def visit(g):
            self.meter.charge(states=1,transitions=128*k)
            if g==count:
                self.meter.charge(frames=1,transitions=128*k)
                yield 'geometry',tuple(translation[group[i]]+local[i] for i in range(k))
                return
            lo,hi = -d[count][g],d[g][count]
            for j,t in enumerate(translation):
                lo,hi = max(lo,t-d[j][g]), min(hi,t+d[g][j])
            self.scope['ranges'] = [*self.scope.get('ranges',[])[:g],[lo,hi]]
            for t in range(lo,hi+1):
                self.meter.charge(transitions=128)
                translation.append(t)
                self.scope['translations'] = list(translation)
                yield 'translation-state',None
                yield from visit(g+1)
                translation.pop()
            self.scope['translations'] = list(translation)
        yield from visit(0)

    def events(self):
        self.meter.charge(transitions=128*self.k)
        reason = self.screen()
        if reason is not None:
            yield 'edge-gap-capacity',reason
            return
        menu = self.canonical() if self.lane=='C' else self.released()
        for kind,x in menu:
            if kind!='geometry':
                yield kind,x
                continue
            if self.lane=='G' and self.parent is not None:
                s = self.reference.get(tuple(v-x[0] for v in x))
                if s is not None:
                    record = self.parent[self.bank['phase'],s]
                    if record['status']=='COMPLETE' or x[0]<=record.get('completed_through',-1):
                        yield 'reused-C-geometry',None
                        continue
                    if x[0]==record.get('translation'):
                        yield 'unresolved-C-geometry',dict(coordinates=x,canonical_schedule=s)
                        continue
            g = gaps(self.n,x)
            self.scope['coordinates'] = x
            if occupied(g)<self.m:
                yield 'insufficient-phase-gaps',dict(coordinates=x,gaps=g)
            else:
                allocation = Allocation(self.row,self.order,x,self.meter,self.scope)
                yield from allocation.events()
            if self.lane=='C':
                self.scope['completed_through'] = x[0]


class Allocation:
    def __init__(self,row,order,x,meter,scope):
        self.row,self.n = row,row['order']
        self.fixed = dict(zip(order,x,strict=True))
        self.order,self.x = order,x
        self.meter,self.scope = meter,scope
        self.free = sorted(set(row['original']['vertices'])-self.fixed.keys())
        self.slots = set(range(self.n))-set(x)
        self.mate = {v:u for a,b in row['matching'] for v,u in ((a,b),(b,a))}
        self.edges = [tuple(e) for e in row['original']['edges']]
        self.free_adj = defaultdict(list)
        self.fixed_edges = []
        self.free_edges = []
        for u,v in self.edges:
            if u in self.fixed and v in self.fixed:
                self.fixed_edges.append((u,v))
            elif u not in self.fixed and v not in self.fixed:
                self.free_edges.append((u,v))
                self.free_adj[u].append(v)
                self.free_adj[v].append(u)
        meter.charge(transitions=128*self.n,differences=len(self.fixed_edges))
        self.fixed_paid = 0
        for u,v in self.fixed_edges:
            p = 1<<abs(self.fixed[u]-self.fixed[v])
            self.fixed_paid |= p

    def anchors(self):
        low,high = self.x[0]==0,self.x[-1]==self.n-1
        a,b = self.order[0],self.order[-1]
        if low and high:
            if (a,b) in self.fixed_edges or (b,a) in self.fixed_edges:
                yield (a,b),{}
        elif low:
            if a in self.mate:
                yield (a,self.mate[a]),{self.mate[a]:self.n-1}
        elif high:
            if b in self.mate:
                yield (self.mate[b],b),{self.mate[b]:0}
        else:
            for u,v in self.free_edges:
                yield (u,v),{u:0,v:self.n-1}
                yield (v,u),{v:0,u:self.n-1}

    def events(self):
        if self.fixed_paid.bit_count()!=len(self.fixed_edges):
            yield 'fixed-spectrum-collision',dict(coordinates=self.x)
            return
        anchors = list(self.anchors())
        if not anchors:
            yield 'no-actual-maximum-owner',dict(coordinates=self.x)
            return
        self.scope['anchor_count'] = len(anchors)
        for ordinal,(edge,pin) in enumerate(anchors):
            self.scope.update(anchor=edge,anchor_ordinal=ordinal,free_stack=[])
            yield from self.assign(edge,pin)

    def assign(self,edge,pin):
        fixed_paid = self.fixed_paid
        self.meter.charge(transitions=4*self.n*self.n,differences=len(self.free)*len(self.slots))
        unary = {v:{i:1<<abs(self.fixed[self.mate[v]]-i) if v in self.mate else 0
                     for i in self.slots} for v in self.free}
        fill = {}
        available = self.slots-set(pin.values())
        pending = [v for v in self.free if v not in pin]
        self.meter.charge(differences=4,transitions=128*self.n)
        for v,i in pin.items():
            delta = unary[v][i]
            if delta&fixed_paid:
                yield 'pinned-owner-collision',dict(anchor=edge,name=v,slot=i,paid=fixed_paid)
                return
            fixed_paid |= delta
            for u in self.free_adj[v]:
                if u in fill:
                    p = 1<<abs(i-fill[u])
                    if p&fixed_paid:
                        yield 'pinned-owner-collision',dict(anchor=edge,name=v,slot=i,paid=fixed_paid)
                        return
                    fixed_paid |= p
            fill[v] = i

        def visit(names,slots,paid,depth):
            self.meter.charge(states=1,transitions=64)
            if not names:
                require(paid==(1<<self.n)-2,'Exhausted exact slots without the full target palette')
                yield 'positive',self.certificate(self.fixed|fill,edge)
                return
            self.meter.charge(transitions=16*self.n*(len(names)+1),differences=2*self.n*len(slots))
            selected,candidates = None,None
            ordered = sorted(slots)
            support = set()
            for v in names:
                near = [fill[u] for u in self.free_adj[v] if u in fill]
                domain = []
                for i in ordered:
                    if self.row['model']['h']==0 and i+self.fixed[self.mate[v]]!=self.n-1:
                        continue
                    mask = unary[v][i]
                    if mask&paid:
                        continue
                    for j in near:
                        bit = 1<<abs(i-j)
                        if (mask|paid)&bit:
                            break
                        mask |= bit
                    else:
                        domain.append((i,mask))
                if not domain:
                    yield 'empty-free-domain',dict(anchor=edge,at=v,slots=ordered,paid=paid,placed=dict(fill))
                    return
                support.update(i for i,_ in domain)
                if candidates is None or len(domain)<len(candidates):
                    selected,candidates = v,domain
            if len(support)<len(names):
                yield 'slot-support-shortage',dict(anchor=edge,slots=sorted(support),pending=names,
                                                  paid=paid,placed=dict(fill))
                return
            others = [v for v in names if v!=selected]
            stack = self.scope['free_stack']
            stack.append(dict(name=selected,options=[i for i,_ in candidates],choice=0))
            for j,(i,mask) in enumerate(candidates):
                self.meter.charge(transitions=128)
                stack[depth]['choice'] = j
                fill[selected] = i
                yield 'free-placement',None
                yield from visit(others,slots-{i},paid|mask,depth+1)
                del fill[selected]
                stack[depth]['choice'] = j+1
            stack.pop()

        yield 'entered-anchor',None
        yield from visit(pending,available,fixed_paid,0)

    def certificate(self,labels,edge):
        self.meter.charge(checks=1,transitions=2048+8*self.n**2,differences=3*(self.n-1))
        graceful(self.row['original'],labels,self.row['id'])
        require((labels[edge[0]],labels[edge[1]])==(0,self.n-1),'Incorrect oriented maximum edge')
        weights = [abs(labels[u]-labels[v]) for u,v in self.edges]
        lifted,flip = raw_lift(self.row['model'],labels)
        temp = {v:lifted[v] for v in self.row['model']['temporary'].values()}
        require(all(lifted[v]-sum(t<lifted[v] for t in temp.values())==x for v,x in labels.items()),
                'Canonical raw lift did not recover the checked map')
        g = gaps(self.n,self.x)
        return dict(labels=labels,weights=weights,maximum_edge=edge,fixed=self.fixed,gaps=g,
                    occupied=occupied(g),raw=lifted,phase_flip=flip,temporary=temp)
