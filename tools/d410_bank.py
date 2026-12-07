"""Exact fixed-bank spectra and constrained free-bank placement."""
from bisect import bisect_left
from math import comb

from d403_signed import graceful, require
from d409_aux import choose_at


def rotations(n):
    yield (0,n-1,0), tuple(range(n))
    for size in range(2,n+1):
        for start in range(n-size+1):
            end = start+size-1
            for shift in range(1,size):
                yield (start,end,shift), tuple(
                    start+(i-start+shift)%size if start<=i<=end else i for i in range(n))


def structured(n, assignment):
    """Test interval rotations on surviving slots only."""
    moved = next(((i,j) for i,j in assignment.items() if i!=j),None)
    if moved is None:
        return True
    x,y = moved
    for a in range(min(x,y)+1):
        for b in range(max(x,y),n):
            size = b-a+1
            shift = (y-x)%size
            if all(j==(a+(i-a+shift)%size if a<=i<=b else i) for i,j in assignment.items()):
                return True
    return False


class Bank:
    def __init__(self,row,ranks,fixed,meter,scope):
        self.row,self.q,self.fixed,self.ranks = row,row['model'],fixed,ranks
        self.r = len(ranks)
        self.c = 2*self.r-1
        self.n = row['order']
        self.meter,self.scope = meter,scope
        require(sorted(ranks)==list(range(self.r)) and fixed in (0,1),'Invalid fixed bank')
        self.group = {}
        for g,pair in enumerate(self.q['pairs']):
            for v in pair:
                self.group[v] = (g,int(v!=self.q['even'][g]))
        self.fixed_temp,self.free_temp = [],[]
        for name in self.q['temporary'].values():
            g,phase = self.group[name]
            if phase==fixed:
                self.fixed_temp.append(ranks[g])
            else:
                self.free_temp.append(g)
        self.free_temp.sort(key=ranks.__getitem__)
        self.free_names = [g for g in range(self.r) if g not in self.free_temp]
        self.owners = [[] for _ in ranks]
        self.fixed_connectors = []
        for g,j,p,_,_ in self.q['connectors']:
            if p==fixed:
                self.fixed_connectors.append((g,j))
            else:
                self.owners[g].append(j)
                self.owners[j].append(g)
        self.full = (1<<self.n)-2

    def raw(self,p,i):
        return self.c-2*i if p else 2*i

    def literal(self,perm):
        lifted = {v:self.raw(p,self.ranks[g] if p==self.fixed else perm[self.ranks[g]])
                  for v,(g,p) in self.group.items()}
        deleted = sorted(lifted[t] for t in self.q['temporary'].values())
        final = {v:lifted[v]-bisect_left(deleted,lifted[v])
                 for v in self.row['original']['vertices']}
        weights = [abs(final[u]-final[v]) for u,v in self.row['original']['edges']]
        return lifted,deleted,final,weights

    def check(self,perm,literal=None):
        self.meter.charge(checks=1,transitions=2048+2*self.r**3,differences=2*(self.n-1))
        lifted,deleted,final,weights = self.literal(perm) if literal is None else literal
        require(sorted(weights)==list(range(1,self.n)), 'Allocated palette differs from literal spectrum')
        graceful(self.row['original'],final,self.row['id'])
        relative = list(perm) if self.fixed==0 else [perm.index(i) for i in range(self.r)]
        survivors = {self.ranks[g]:perm[self.ranks[g]] for g in self.free_names}
        return dict(permutation=list(perm),even_to_odd=relative,temporary=deleted,
                    lifted=lifted,labels=final,weights=weights,
                    nonidentity=any(x!=y for x,y in survivors.items()),
                    structured=structured(self.r,survivors))

    def s_stream(self):
        seen = set()
        for cursor,(rotation,perm) in enumerate(rotations(self.r)):
            self.scope.update(rotation=rotation,next_ordinal=cursor)
            self.meter.charge(frames=1,states=1,transitions=2048)
            key = tuple(perm[self.ranks[g]] for g in self.free_names)
            if key in seen:
                yield 'temporary-equivalent',None
                continue
            seen.add(key)
            self.meter.charge(differences=self.n-1)
            literal = self.literal(perm)
            weights = literal[-1]
            if len(set(weights))!=self.n-1:
                yield 'literal-weight-collision',dict(ordinal=cursor,permutation=perm,weights=weights)
            else:
                yield 'positive',self.check(perm,literal)
        self.scope['next_ordinal'] = 1+comb(self.r+1,3)

    def f_stream(self,reuse_s):
        total = comb(self.r,len(self.free_temp))
        for i in range(total):
            self.scope.update(next_ordinal=i)
            self.meter.charge(frames=1,transitions=2048)
            slots = choose_at(self.r,len(self.free_temp),i)
            self.scope.update(temporary_slots=slots,stack=[])
            yield from self.frame(slots,reuse_s)
        self.scope.update(next_ordinal=total,temporary_slots=None,stack=[])

    def frame(self,slots,reuse_s):
        fixed_raw = [self.raw(self.fixed,self.ranks[g]) for g in range(self.r)]
        free_raw = [self.raw(1-self.fixed,i) for i in range(self.r)]
        removed = sorted([self.raw(self.fixed,i) for i in self.fixed_temp]+[free_raw[i] for i in slots])
        fixed = [x-bisect_left(removed,x) for x in fixed_raw]
        free = [x-bisect_left(removed,x) for x in free_raw]
        palette = 0
        available = set(range(self.r))-set(slots)
        self.meter.charge(transitions=2048,differences=len(self.fixed_connectors))
        for g,j in self.fixed_connectors:
            d = abs(fixed[g]-fixed[j])
            if palette>>d&1:
                yield 'fixed-weight-collision',dict(owner=[g,j],weight=d)
                return
            palette |= 1<<d

        self.meter.charge(transitions=2*self.r*self.r,differences=self.q['m']*len(available))
        unary = [{i:1<<abs(fixed[g]-free[i]) for i in available}
                 if g<self.q['m'] else dict.fromkeys(available,0)
                 for g in range(self.r)]
        assigned = {}

        def visit(pending,usable,pay,depth):
            self.meter.charge(states=1,transitions=64)
            if not pending:
                require(pay==self.full,'Complete assignment has incorrect palette')
                perm = [None]*self.r
                for g,i in [*assigned.items(),*zip(self.free_temp,slots,strict=True)]:
                    perm[self.ranks[g]] = i
                yield 'positive',self.check(perm)
                return

            # Earlier partial checks may overlap the S scope. Before the last
            # physical choice is scored, exclude any already resolved S map.
            if reuse_s and len(pending)==1:
                self.meter.charge(transitions=2*self.r**3)
                last, = pending
                slot, = usable
                survivors = {self.ranks[g]:i for g,i in assigned.items()}
                survivors[self.ranks[last]] = slot
                if structured(self.r,survivors):
                    yield 'reused-complete-S-scope',None
                    return

            # Find the fewest currently eligible slots. Every contribution
            # retains its actual matched or connector edge owner.
            self.meter.charge(transitions=16*self.r*(self.r+1),differences=2*self.r*len(usable))
            choice,candidates = None,None
            ordered = sorted(usable)
            for g in pending:
                prior = [assigned[j] for j in self.owners[g] if j in assigned]
                options = []
                for i in ordered:
                    add = unary[g][i]
                    if add&pay:
                        continue
                    for j in prior:
                        bit = 1<<abs(free[i]-free[j])
                        if (add|pay)&bit:
                            break
                        add |= bit
                    else:
                        options.append((i,add))
                if not options:
                    yield 'empty-physical-domain',dict(group=g,used=pay,usable=ordered,
                                                       placed=sorted(assigned.items()))
                    return
                if candidates is None or len(options)<len(candidates):
                    choice,candidates = g,options
            branch = [g for g in pending if g!=choice]
            stack = self.scope['stack']
            stack.append(dict(group=choice,options=[i for i,_ in candidates],next=0))
            for pos,(i,add) in enumerate(candidates):
                stack[depth]['next'] = pos
                assigned[choice] = i
                yield 'entered-slot',None
                yield from visit(branch,usable-{i},pay|add,depth+1)
                del assigned[choice]
                stack[depth]['next'] = pos+1
            stack.pop()

        yield 'entered-temporary-frame',None
        yield from visit(self.free_names,available,palette,0)
