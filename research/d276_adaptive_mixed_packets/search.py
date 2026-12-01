"""Complete row search with simultaneous mark domains and independent exhaustion."""

from itertools import product

from research.d276_adaptive_mixed_packets import catalog as c

ROLES = c.HOSTS + ("L7", "L8")


def counts(q):
    values = list(q) + [1, 1]
    values[4] -= 1
    values[6] -= 1
    return values


def obstruction(q):
    n, states = sum(q)//2, c.required(q)
    if states and n < 7 + max(states) - min(min(states),0):
        return "ABSENT_JOINT_CUT"
    if states and sum(q[1::2]) < 4+2*max(0,max(states)):
        return "HIGH_COUNT"
    return None


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def primary(q, states, work):
    """Keep every surviving cut for each mark, then branch on a scarce slot."""
    n = sum(q)//2
    i_slots, w_slots = map(sorted, c.packet.palettes(n))
    slots = len(i_slots)
    c.require(slots == len(w_slots) == 2*n <= 28, "exact residual size")
    past = [tuple(c.mask_table(n)[s].items()) for s in states]
    if any(not domain for domain in past):
        return None
    quota = counts(q)
    index = {j:k for k,j in enumerate(w_slots)}
    table = []
    i_masks, w_masks, h_masks = [0]*slots,[0]*slots,[0]*len(ROLES)
    cut_rows = [[0]*len(domain) for domain in past]
    for i,(a,x) in enumerate(i_slots):
        for h,role in enumerate(ROLES):
            work.scan()
            if quota[h] == 0:
                continue
            b = a if role[0]=="L" else ("U" if a=="L" else "L")
            s = 3-int(role[1:])
            y = x+(s if b=="L" else -s)
            weight = (b,y)
            if weight not in index:
                continue
            allowed = tuple(sum(1<<j for j,(cut,mask) in enumerate(domain) if (x<cut)==(weight in mask))
                            for domain in past)
            work.scan(1+sum(map(len,past)))
            if not all(allowed):
                continue
            w = index[weight]
            bit = 1<<len(table)
            table.append((i,w,h,allowed,(role,a+b,x,y)))
            i_masks[i] |= bit
            w_masks[w] |= bit
            h_masks[h] |= bit
            for mask, rows in zip(allowed,cut_rows,strict=True):
                for j in bits(mask):
                    rows[j] |= bit

    all_slots = (1<<slots)-1

    def solve(i_left, w_left, live, allowed):
        work.node()
        if not i_left:
            return ()
        selected = 0
        best = len(ROLES)+1
        work.scan(i_left.bit_count()+w_left.bit_count()+len(ROLES))
        for slot_mask, left in ((i_masks,i_left),(w_masks,w_left)):
            for j in bits(left):
                options = slot_mask[j] & live
                number = options.bit_count()
                if not number:
                    return None
                if number < best:
                    best,selected = number,options
        if any((live & rows).bit_count() < demand for rows,demand in zip(h_masks,quota,strict=True)):
            return None
        for j in bits(selected):
            i,w,h,local,row = table[j]
            next_domains = tuple(a & b for a,b in zip(allowed,local,strict=True))
            work.scan(1+len(next_domains))
            if not all(next_domains):
                continue
            next_live = live & ~(i_masks[i] | w_masks[w])
            for previous, current, rows in zip(allowed, next_domains, cut_rows, strict=True):
                if previous != current:
                    union = 0
                    for k in bits(current):
                        union |= rows[k]
                    next_live &= union
                    work.scan(current.bit_count())
            quota[h] -= 1
            if quota[h] == 0:
                next_live &= ~h_masks[h]
            found = solve(i_left ^ (1<<i),w_left ^ (1<<w),next_live,next_domains)
            quota[h] += 1
            if found is not None:
                return (row, *found)
        return None

    return solve(all_slots, all_slots, (1<<len(table))-1, tuple((1<<len(a))-1 for a in past))


def corroborate(q, states, work):
    """Different raw row generation, explicit nested tuples, fixed output order."""
    n = sum(q)//2
    ins = [(0,x) for x in range(n) if x!=2]+[(0,n+2)]+[(1,x) for x in range(-2,n-2)]
    outs = [(0,y) for y in range(n-4) if y!=1]+[(0,n-3)]+[(1,y) for y in range(-2,n+2)]
    c.require(len(ins)==len(outs)==2*n<=28,"independently bounded rows")
    quota = list(q)+[1,1]
    quota[4]-=1
    quota[6]-=1
    domains=[]
    for state in states:
        candidate=[]
        for cut in range(3,n-3):
            old={j for j in outs if j[1]<cut}
            a=0 if state>=0 else 1
            pending={(1-a,y) for y in range(cut-abs(state),cut)}
            future={(a,y) for y in range(cut,cut+abs(state))}
            if pending<=old and future<=set(outs):
                candidate.append((cut,(old-pending)|future))
        domains.append(candidate)
    top=8+2*n
    ref=top-3
    raw = []
    for b,y in outs:
        choices=[]
        w=ref-y if b else y
        for j,(a,x) in enumerate(ins):
            work.scan()
            i=ref-x if a else x
            role= "L"+str(i+3-w) if a==b else "H"+str(top-i-w)
            if role in ROLES and quota[ROLES.index(role)]>0:
                choices.append((j,ROLES.index(role),(role,"LU"[a]+"LU"[b],x,y)))
        raw.append(choices)
    for spec in product(*domains):
        work.scan(1+len(spec))
        ordered=sorted(spec,key=lambda item:item[0])
        if any(a>=b or not one<=two for (a,one),(b,two) in zip(ordered,ordered[1:])):
            continue
        table=[]
        for out,options in zip(outs,raw,strict=True):
            filtered=[]
            for i,h,row in options:
                work.scan(1+len(spec))
                if all((row[2]<cut)==(out in past) for cut,past in spec):
                    filtered.append((i,h,row))
            table.append(filtered)
        ordered=sorted(table,key=len)
        if any(not choices for choices in ordered):
            continue

        def solve(level, used):
            work.node()
            if level==len(ordered):
                return () if not any(quota) else None
            work.scan(1+len(ordered[level]))
            for j,h,row in ordered[level]:
                bit=1<<j
                if quota[h] and not used&bit:
                    quota[h]-=1
                    tail=solve(level+1,used|bit)
                    quota[h]+=1
                    if tail is not None:
                        return (row,*tail)
            return None

        result=solve(0,0)
        if result is not None:
            return result
    return None
