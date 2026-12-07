"""Exact genuine-base ordered gap fibers and actual physical pool counts."""
from collections import Counter
from itertools import combinations
from math import comb, factorial, prod

from d403_signed import graceful, require


def bits(palette):
    while palette:
        bit=palette&-palette
        yield bit.bit_length()-1
        palette^=bit


def plan(row,order):
    quota=Counter(row['hosts'].values())
    yield dict(kind='interior',tail=0,host=None,quota=dict(sorted(quota.items())))
    for kind,host in (('upper',order[0]),('lower',order[-1])):
        for n in range(1,quota[host]+1):
            sub=quota.copy()
            sub[host]-=n
            yield dict(kind=kind,tail=n,host=host,quota=dict(sorted((+sub).items())))


def moments(holes,weights,host_coords):
    """Sound one- and two-moment intervals; all operands exact."""
    required=sum(weights)
    slots=sorted(holes)
    coords=sorted(host_coords)
    a=sum(abs(x-y) for x,y in zip(slots,coords,strict=True))
    b=sum(abs(x-y) for x,y in zip(slots,coords[::-1],strict=True))
    if not a<=required<=b:
        return 'first-moment', [required,a,b]
    required=sum(d*d for d in weights)
    a=sum((x-y)**2 for x,y in zip(slots,coords,strict=True))
    b=sum((x-y)**2 for x,y in zip(slots,coords[::-1],strict=True))
    if not a<=required<=b:
        return 'second-moment',[required,a,b]
    return None,None


class Fiber:
    def __init__(self,row,seed,meter,cursor):
        self.row,self.seed,self.meter,self.cursor=row,seed,meter,cursor
        self.n=row['order']
        self.source=seed['order']
        self.stems=list(plan(row,self.source))
        self.h=len(row['hosts'])
        self.s=len(self.source)
        index={v:i for i,v in enumerate(self.source)}
        require(set(index)==set(row['base']['vertices']) and len(index)==self.s,'Source order is not actual retained base')
        self.edges=[(index[u],index[v]) for u,v in row['base']['edges']]
        self.old=seed['weights']
        require(self.s+self.h==self.n,'Original and source inventories differ')
        self.index=index
        self.full_count=comb(self.n,self.h)
        self.registered=sum(comb(self.n-a['tail']-2,self.h-a['tail']) for a in self.stems)
        require(self.registered<=self.full_count,'Tail partition exceeds literal full gap menu')

    def frame(self,stem,holes):
        inner=self.n-stem['tail']
        self.meter.charge(frames=1,transitions=128*inner+32*self.h**2,
                          differences=self.s-1)
        self.cursor['charged']=True
        coords=tuple(x for x in range(inner) if x not in holes)
        weights=[abs(coords[i]-coords[j]) for i,j in self.edges]
        palette=0
        for d in weights:
            palette|=1<<d
        if palette.bit_count()!=len(self.edges):
            return 'old-collision',0,None,dict(weights=weights)
        missing=list(bits(((1<<inner)-2)^palette))
        require(len(missing)==len(holes),'Residual resources have unequal cardinalities')
        hosts=list(stem['quota'])
        quota=list(stem['quota'].values())
        places=[coords[self.index[u]] for u in hosts]
        self.meter.charge(differences=5*len(holes))
        reason,detail=moments(holes,missing,[a for a,q in zip(places,quota) for _ in range(q)])
        if reason:
            return reason,0,None,dict(bound=detail,missing=missing)
        available=set(missing)
        self.meter.charge(differences=len(holes)*len(hosts),transitions=64*self.h**2)
        options=[]
        for x in holes:
            offers=[]
            for i,a in enumerate(places):
                d=abs(x-a)
                if d in available:
                    offers.append((i,1<<d))
            options.append(offers)
        for i,q in enumerate(quota):
            support={w for options_x in options for j,w in options_x if j==i}
            if len(support)<q:
                return 'host-capacity',0,None,dict(host=hosts[i],demand=q,weight_support=len(support),missing=missing)
        assigned=[]
        representative=None
        count=0

        def visit(j,used):
            nonlocal count,representative
            self.cursor['pool_cursor']=list(assigned)
            self.cursor['pool_cursor_charged']=False
            self.meter.charge(states=1,transitions=32+16*self.h)
            self.cursor['pool_cursor_charged']=True
            if j==len(holes):
                count+=1
                if representative is None:
                    representative=list(assigned)
                return
            for i,bit in options[j]:
                if quota[i] and not used&bit:
                    quota[i]-=1
                    assigned.append(i)
                    visit(j+1,used|bit)
                    assigned.pop()
                    quota[i]+=1

        visit(0,0)
        if not count:
            return 'joint-zero',0,None,dict(missing=missing)
        buckets={}
        for old,new in zip(self.old,weights,strict=True):
            buckets.setdefault(old,[]).append(new)
        last=-1
        inverse=False
        for old in sorted(buckets):
            inverse |= min(buckets[old])<last
            last=max(last,max(buckets[old]))
        ordering=('inversion' if inverse else ('old-ties-split' if self.seed['defect'] else 'preserved'))
        payload=dict(coords=coords,holes=holes,inner_weights=weights,missing=missing,
                     slots=[[x,hosts[i]] for x,i in zip(holes,representative,strict=True)],
                     ordering=ordering,tail=stem['tail'],kind=stem['kind'],host=stem['host'])
        return 'positive',count,payload,None

    def events(self):
        self.meter.charge(transitions=128*self.s,differences=self.s-1)
        require(self.old==[abs(i-j) for i,j in self.edges],'Independent spectrum identity changed')
        if tuple(sorted((self.source[0],self.source[-1]))) not in {tuple(e) for e in self.row['base']['edges']}:
            yield None,None,'nonadjacent-base-extrema',0,None,None
            return
        for stage,stem in enumerate(self.stems):
            inn=self.n-stem['tail']
            for ordinal,holes in enumerate(combinations(range(1,inn-1),self.h-stem['tail'])):
                self.cursor.update(stem=stage,ordinal=ordinal,holes=holes,pool_cursor=[],charged=False)
                yield stage,ordinal,*self.frame(stem,holes)

    def witness(self,frame):
        self.meter.charge(checks=1,transitions=128*self.n,differences=2*(self.n-1))
        tail=frame['tail']
        lower=tail if frame['kind']=='lower' else 0
        labels={v:x+lower for v,x in zip(self.source,frame['coords'],strict=True)}
        pools={}
        for x,u in frame['slots']:
            pools.setdefault(u,[]).append(x+lower)
        if tail:
            exterior=range(tail) if lower else range(self.n-tail,self.n)
            pools.setdefault(frame['host'],[]).extend(exterior)
        for u,slots in pools.items():
            leaves=sorted(v for v,parent in self.row['hosts'].items() if parent==u)
            labels.update(zip(leaves,sorted(slots),strict=True))
        graceful(self.row['original'],labels,self.row['id'])
        actual=[abs(labels[u]-labels[v]) for u,v in self.row['original']['edges']]
        holes=sorted(labels[w] for w in self.row['hosts'])
        gaps=[0]*(self.s+1)
        for j,x in enumerate(holes):
            gaps[x-j]+=1
        return dict(frame,labels=labels,weights=actual,gaps=gaps,
                    named_factor=prod(factorial(x) for x in Counter(self.row['hosts'].values()).values()))
