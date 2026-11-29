"""Quota-compatible uniform-column excursions from retained exact cuts."""

from itertools import product

from research.d253_size_six_cap import known, model
from .crosswalk import OFFSETS, offset, recover, require


HOSTS=model.INTERIOR
PLACE={h:i for i,h in enumerate(HOSTS)}
SHIFTS=tuple(offset(h) for h in HOSTS)


def bit(lane, column):
    return 1 << (2*(column+4)+lane)


PAST=bit(0,0)-1
CURRENT=bit(0,0)|bit(1,0)
EARLIEST=bit(0,-4)|bit(1,-4)


def sigma(s):
    lane=int(s<0)
    return (sum(bit(1-lane,x) for x in range(-abs(s),0)),
            sum(bit(lane,x) for x in range(abs(s))))


SIGMA={sigma(s):1<<(s+3) for s in OFFSETS}
OPTIONS=tuple(tuple((i,lane ^ host.startswith("H"),
                     s if lane==host.startswith("H") else -s)
                    for i,(host,s) in enumerate(zip(HOSTS,SHIFTS,strict=True))) for lane in (0,1))


def advance(free, claimed, x, y):
    if x==y:
        return None
    targets=x|y
    if targets&claimed or (targets&PAST)&~free:
        return None
    available=(free|(CURRENT&~claimed))&~targets
    if available&EARLIEST:
        return None
    return available>>2, ((claimed|targets)&~(PAST|CURRENT))>>2


def can_finish(remaining, observed, required):
    return required&~observed==0 and all(q%2==0 and (not q or observed&(1<<(s+3)))
                                         for q,s in zip(remaining,SHIFTS,strict=True))


def find_block(demands, target, marks, starting, charge, node_limit):
    left=tuple(b-a for a,b in zip(demands,target,strict=True))
    required=sum(1<<(s+3) for s in set(SHIFTS[i] for i,q in enumerate(target) if q==5))
    observed=sum(1<<(s+3) for s in marks)
    start=sigma(starting)
    failures=set()
    path=[]
    nodes=0

    def visit(frontier, remaining, observed):
        nonlocal nodes
        charge()
        nodes+=1
        if nodes>node_limit:
            raise StopIteration
        if frontier==start and can_finish(remaining,observed,required):
            return tuple(path)
        key=(frontier,remaining,observed)
        if key in failures or not any(remaining):
            return None
        free,claimed=frontier
        charge(2*len(HOSTS))
        choices=tuple(tuple(row for row in lane if remaining[row[0]]) for lane in OPTIONS)
        for low, high in product(*choices):
            charge()
            i,b,x=low
            j,d,y=high
            if not remaining[i] or remaining[j] <= (i==j):
                continue
            following=advance(free,claimed,bit(b,x),bit(d,y))
            if following is None:
                continue
            after=list(remaining)
            after[i]-=1
            after[j]-=1
            depth=len(path)//2
            path.extend(((HOSTS[i],0,depth,b,depth+x),(HOSTS[j],1,depth,d,depth+y)))
            found=visit(following,tuple(after),observed|SIGMA.get(following,0))
            if found is not None:
                return found
            del path[-2:]
        if len(failures)<3000:
            failures.add(key)
        return None

    try:
        return visit(start,left,observed)
    except StopIteration:
        return None


def side_vectors(values, supply, charge):
    def extend(index, counts, current):
        charge()
        if index==len(supply):
            yield tuple(current)
            return
        for j,q in enumerate((1,3,5)):
            if counts[j] and q>=supply[index]:
                counts[j]-=1
                current.append(q)
                yield from extend(index+1,counts,current)
                current.pop()
                counts[j]+=1
    counts=[values.count(q) for q in (1,3,5)]
    return extend(0,counts,[])


def options(donors,target,charge):
    left,right=target["cap"]
    sides=[(mask,tuple(map(PLACE.__getitem__,a)),tuple(map(PLACE.__getitem__,b)))
           for mask in range(32) for a,b in (model.cap_roles(mask),) if len(a)==len(left)]
    target_sum=sum(left+right)
    for donor in donors:
        marks={int(s):cuts for s,cuts in donor["marks"].items()}
        supply=donor["vector"]
        extra=target_sum-sum(supply)
        if extra<=0 or not marks:
            continue
        for mask,a,b in sides:
            charge()
            sides_d=((left,a),(right,b))
            if any(any(d>q for d,q in zip(sorted(supply[i] for i in indices),values)) for values,indices in sides_d):
                continue
            lefts=tuple(side_vectors(left,[supply[i] for i in a],charge))
            rights=tuple(side_vectors(right,[supply[i] for i in b],charge))
            for l,r in product(lefts,rights):
                charge()
                v=[0]*11
                for index,q in zip(a+b,l+r,strict=True):
                    v[index]=q
                missing={SHIFTS[i] for i,q in enumerate(v) if q==5}-marks.keys()
                unavailable={SHIFTS[i] for i,q in enumerate(v) if q>supply[i]}-marks.keys()
                needed=missing|unavailable
                if not needed:
                    continue
                active=[i for i,q in enumerate(v) if q>supply[i]]
                if missing and not any(i>=5 for i in active):
                    # Only opposite-tag rows can change the tagged balance s.
                    continue
                for s,cuts in marks.items():
                    charge()
                    distance=max(abs(s-t) for t in needed)
                    yield (len(needed),extra,distance,donor["file"],mask,tuple(v),s,cuts[0])


def splice(rows, block, cut):
    inserted=[(host,a,i+cut,b,w+cut) for host,a,i,b,w in block]
    return known.splice(rows,cut,inserted,len(block)//2)


def application(donor, target, marks, starting, cut, charge, limit):
    _,q,actual= recover(donor,charge)
    require(marks==actual and cut in actual.get(starting,()), "exact donor starting cut")
    block=find_block(tuple(q[h] for h in HOSTS),target,marks,starting,charge,limit)
    if block is None:
        return None
    inserted=splice(donor,block,cut)
    _,_,new_marks=recover(inserted,charge)
    required=model.required(model.demands(target))
    require(required<=new_marks.keys(),"actual excursion marks after physical splice")
    return known.grow_to(inserted,model.demands(target),charge),block
