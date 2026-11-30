"""Exact row cover with independent per-mark cut domains. No memoized states."""
from .model import HOSTS, destination, palettes, size


def bits(mask):
    while mask:
        bit=mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def target_outputs(writes,s,c):
    lane=0 if s>=0 else 1
    free={(1-lane,c+j) for j in range(-abs(s),0)}
    claims={(lane,c+j) for j in range(abs(s))}
    if not (free|claims) <= writes:
        return None
    return ({(a,y) for a,y in writes if y<c}-free)|claims


def solve(quotas,charge,*,goal,order=0):
    n=size(quotas)
    inputs,weights=palettes(n)
    goal=tuple(sorted(goal,reverse=True))
    writes=set(weights)
    tests=[]
    for s in goal:
        choices=[]
        for c in range(n-6):
            charge(len(weights))
            target=target_outputs(writes,s,c)
            if target is not None:
                choices.append((c,target))
        if not choices:
            return None
        tests.append(choices)
    host_order=HOSTS[order:]+HOSTS[:order]
    pending_demand=[quotas[h] for h in host_order]
    ii={x:j for j,x in enumerate(inputs)}
    ww={w:j for j,w in enumerate(weights)}
    mi,mw,mh=[0]*len(ii),[0]*len(ww),[0]*len(HOSTS)
    masks=[[0]*len(choices) for choices in tests]
    model=[]
    for host,h in enumerate(host_order):
        for a,x in inputs:
            charge(1)
            target=destination(h,a,x)
            if target not in ww:
                continue
            w,i=ww[target],ii[a,x]
            supports=[]
            for choices in tests:
                charge(len(choices))
                supports.append(sum(1<<j for j,(c,marked) in enumerate(choices)
                                   if (x<c)==(target in marked)))
            if any(z==0 for z in supports):
                continue
            r=len(model)
            bit=1<<r
            mi[i]|=bit
            mw[w]|=bit
            mh[host]|=bit
            for track,z in zip(masks,supports,strict=True):
                for k in bits(z):
                    track[k]|=bit
            model.append((host,i,w,(h,a,x,*target),tuple(supports)))
    if len(model)>4096 or len(inputs)+1>80:
        raise ValueError("row pool or frame limit")
    chosen=[]

    def visit(iw,ww_,eligible,allowed):
        charge(1)
        if not iw:
            if not ww_ and not any(pending_demand):
                return tuple(model[r][3] for r in chosen)
            return None
        active=eligible
        for track,options in zip(masks,allowed,strict=True):
            union=0
            for k in bits(options):
                charge(1)
                union|=track[k]
            active&=union
        charge(len(HOSTS))
        if any(q>(mh[k]&active).bit_count() for k,q in enumerate(pending_demand) if q):
            return None
        best,bound=0,len(model)+1
        for subset,lookup in ((iw,mi),(ww_,mw)):
            for k in bits(subset):
                charge(1)
                group=active&lookup[k]
                c=group.bit_count()
                if c<bound:
                    best,bound=group,c
                    if not bound:
                        return None
        for rank in bits(best):
            charge(1+len(allowed))
            h,i,w,_,new=model[rank]
            a=tuple(u&v for u,v in zip(allowed,new,strict=True))
            if any(x==0 for x in a):
                continue
            pending_demand[h]-=1
            excluded=mi[i]|mw[w]|(0 if pending_demand[h] else mh[h])
            chosen.append(rank)
            found=visit(iw^(1<<i),ww_^(1<<w),active&~excluded,a)
            if found is not None:
                return found
            chosen.pop()
            pending_demand[h]+=1
        return None

    return visit((1<<len(ii))-1,(1<<len(ww))-1,(1<<len(model))-1,
                 tuple((1<<len(c))-1 for c in tests))
