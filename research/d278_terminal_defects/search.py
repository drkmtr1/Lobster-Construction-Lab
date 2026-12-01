"""Two complete bounded traversals of the same registered tagged row predicate."""

from . import model as m

from collections import Counter
from itertools import product
from time import perf_counter, process_time


class Limit(Exception):
    pass


class Work:
    def __init__(self,meter,total,local):
        self.meter=meter
        self.total=total
        self.local=local
        self.nodes=0
        self.visits=0
        self.used=0

    def start(self):
        self.visits+=1
        self.used=0
        m.require(self.visits<=763,"exact engine visit ceiling")

    def node(self):
        if self.used>=self.local or self.nodes>=self.total:
            raise Limit("node ceiling")
        self.used+=1
        self.nodes+=1
        self.scan()

    def scan(self,count=1):
        limits=self.meter.limits
        if (self.meter.events+count>=limits["events"]-250_000
                or process_time()-self.meter.start_cpu>=limits["cpu_seconds"]-10
                or perf_counter()-self.meter.start_wall>=limits["wall_seconds"]-10):
            raise Limit("search reserve floor")
        self.meter.charge(count)


def bits(mask):
    while mask:
        b=mask&-mask
        yield b.bit_length()-1
        mask^=b


def primary(q,states,work):
    n=sum(q)//2
    ins,outs=m.palettes(n)
    size=len(ins)
    m.require(size==len(outs)==2*n+2<=26,"fixed row/frame bounds")
    statespace=m.masks(n)
    domains=[tuple(statespace[s].items()) for s in states]
    if any(not d for d in domains):
        return None
    quota=list(m.demand(q).values())
    values={slot:j for j,slot in enumerate(outs)}
    im,wm,hm=[0]*size,[0]*size,[0]*len(m.ROLES)
    pool=[]
    for i,(a,x) in enumerate(ins):
        for h,role in enumerate(m.ROLES):
            b=a^int(role[0]=="H")
            s=3-int(role[1:])
            y=x+(s if not b else -s)
            weight=(b,y)
            work.scan()
            if weight not in values:
                continue
            live=tuple(sum(1<<k for k,(c,p) in enumerate(at) if (x<c)==(weight in p))
                       for at in domains)
            work.scan(sum(map(len,domains)))
            if not all(live):
                continue
            w=values[weight]
            bit=1<<len(pool)
            im[i]|=bit
            wm[w]|=bit
            hm[h]|=bit
            pool.append((i,w,h,live,(role,a,x,b,y)))

    def allocation(remaining_i,remaining_w,live,cuts):
        work.node()
        if not remaining_i:
            return ()
        work.scan(remaining_i.bit_count()+remaining_w.bit_count()+len(quota))
        if any((live&c).bit_count()<q for c,q in zip(hm,quota,strict=True)):
            return None
        chosen=0
        best=len(m.ROLES)+1
        for roster,remaining in ((im,remaining_i),(wm,remaining_w)):
            for j in bits(remaining):
                options=roster[j]&live
                if not options:
                    return None
                if options.bit_count()<best:
                    chosen,best=options,options.bit_count()
        for j in bits(chosen):
            i,w,h,local,row=pool[j]
            next_cuts=tuple(a&b for a,b in zip(cuts,local,strict=True))
            work.scan(1+len(next_cuts))
            if not all(next_cuts):
                continue
            following=live&~(im[i]|wm[w])
            quota[h]-=1
            if not quota[h]:
                following&=~hm[h]
            got=allocation(remaining_i^(1<<i),remaining_w^(1<<w),following,next_cuts)
            quota[h]+=1
            if got is not None:
                return (row,*got)
        return None

    all_slots=(1<<size)-1
    return allocation(all_slots,all_slots,(1<<len(pool))-1,tuple((1<<len(d))-1 for d in domains))


def independent(q,states,work):
    # Derive actual complementary coordinates by removing the carried intervals from F=11.
    n=sum(q)//2
    F=11
    M=F+2*n-1
    ref=M-3
    oldi=set(range(n,n+F))-{n+2,n+F-1}
    oldw=set(range(n-4,n+F-4))-{n-3,n+F-5}
    ins=[(int(i>=F+n-1),ref-i if i>=F+n-1 else i,i) for i in range(M+1) if i not in oldi]
    outs=[(int(w>=F+n-5),ref-w if w>=F+n-5 else w,w) for w in range(M+1) if w not in oldw]
    m.require(len(ins)==len(outs)<=26,"independent actual resource frame bound")
    left=set((a,y) for a,y,w in outs)
    domains=[]
    for s in states:
        options=[]
        lane=int(s<0)
        for c in range(n-3):
            earlier={(a,y) for a,y,w in outs if y<c}
            holes={(1-lane,y) for y in range(c-abs(s),c)}
            reservations={(lane,y) for y in range(c,c+abs(s))}
            work.scan(len(outs))
            if holes<=earlier and reservations<=left:
                options.append((c,(earlier-holes)|reservations))
        domains.append(options)
    want=m.demand(q)
    raw=[]
    for b,y,w in outs:
        options=[]
        for i,(a,x,z) in enumerate(ins):
            work.scan()
            h=f"L{3+z-w}" if a==b else f"H{M-z-w}"
            if h in want:
                options.append((i,h,(h,a,x,b,y)))
        raw.append(options)
    for spec in product(*domains):
        work.scan(1+len(spec))
        seq=sorted(spec)
        if any(e>=f or not a<=b for (e,a),(f,b) in zip(seq,seq[1:])):
            continue
        table=[]
        for (a,y,_), options in zip(outs,raw,strict=True):
            work.scan(1+len(options)*(1+len(spec)))
            table.append([r for r in options if all((r[2][2]<c)==((a,y) in p) for c,p in spec)])
        table.sort(key=len)
        if any(not r for r in table):
            continue

        def cover(pos,used):
            work.node()
            if pos==len(table):
                return () if not any(want.values()) else None
            work.scan(len(table[pos]))
            for i,h,row in table[pos]:
                if want[h] and not (used>>i)&1:
                    want[h]-=1
                    tail=cover(pos+1,used|1<<i)
                    want[h]+=1
                    if tail is not None:
                        return (row,*tail)
            return None

        found=cover(0,0)
        if found is not None:
            return found
    return None
