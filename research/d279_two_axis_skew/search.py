"""Two exact bounded raw skew traversals."""

from time import perf_counter, process_time
from . import model as m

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
        m.require(self.visits<=500,"registered engine visit ceiling")

    def node(self):
        if self.used>=self.local or self.nodes>=self.total:
            raise Limit("exact branch node ceiling")
        self.used+=1
        self.nodes+=1
        self.scan(1)

    def scan(self,count=1):
        limits=self.meter.limits
        if (self.meter.events+count>=limits["events"]-250_000
                or process_time()-self.meter.start_cpu>=limits["cpu_seconds"]-10
                or perf_counter()-self.meter.start_wall>=limits["wall_seconds"]-10):
            raise Limit("closeout reserve floor")
        self.meter.charge(count)


def materialize(found,F):
    return m.indexed((*found,("L3",F-1,F-1),("L4",2,1)))


def primary(q,cut,work):
    f=sum(q.values())
    m.require(f<=14 and q["L3"]==q["L4"]==1,"exact source frame and unit pins")
    I,W=cut
    roles=tuple(h for h in q if h not in {"L3","L4"})
    quota=[q[h] for h in roles]
    table=[]
    inputs,outputs,hosts=[0]*f,[0]*f,[0]*len(roles)
    for i in range(f-1):
        if i==2:
            continue
        for j,h in enumerate(roles):
            k=int(h[1:])
            w=i+3-k if h[0]=="L" else f-1-k-i
            work.scan()
            if not (0<=w<f-1 and w!=1 and (((i>=I)==(w>=W))==(h[0]=="L"))):
                continue
            bit=1<<len(table)
            inputs[i]|=bit
            outputs[w]|=bit
            hosts[j]|=bit
            table.append((i,w,j,h))

    def solve(free_i,free_w,live):
        work.node()
        if not free_i:
            return ()
        choose,fewest=0,len(roles)+1
        work.scan(len(free_i)+len(free_w)+len(roles))
        for a,b in ((free_i,inputs),(free_w,outputs)):
            for e in a:
                use=b[e]&live
                n=use.bit_count()
                if not n:
                    return None
                if n<fewest:
                    choose,fewest=use,n
        if any((live&lane).bit_count()<v for lane,v in zip(hosts,quota,strict=True)):
            return None
        while choose:
            bit=choose&-choose
            choose^=bit
            i,w,j,h=table[bit.bit_length()-1]
            quota[j]-=1
            rest=live&~(inputs[i]|outputs[w])
            if quota[j]==0:
                rest&=~hosts[j]
            tail=solve(free_i-{i},free_w-{w},rest)
            quota[j]+=1
            if tail is not None:
                return ((h,i,w),*tail)
        return None

    f_i=set(range(f-1))-{2}
    f_w=set(range(f-1))-{1}
    found=solve(f_i,f_w,(1<<len(table))-1)
    return materialize(found,f) if found is not None else None


def independent(q,cut,work):
    f=sum(q.values())
    if f>14 or (q["L3"],q["L4"])!=(1,1):
        raise ValueError("independent anchored row scope")
    I,W=cut
    quota={h:v for h,v in q.items() if h not in ("L3","L4")}
    table=[]
    for w in range(f-1):
        if w==1:
            continue
        rows=[]
        for i in range(f-1):
            if i==2:
                continue
            work.scan()
            h=f"L{3+i-w}" if (i<I)==(w<W) else f"H{f-1-i-w}"
            if h in quota:
                rows.append((h,i,w))
        table.append(rows)
    table.sort(key=len)

    def cover(depth,used):
        work.node()
        if depth==len(table):
            return () if not any(quota.values()) else None
        work.scan(len(table[depth]))
        for h,i,w in table[depth]:
            if quota[h] and not (used>>i)&1:
                quota[h]-=1
                tail=cover(depth+1,used|1<<i)
                quota[h]+=1
                if tail is not None:
                    return ((h,i,w),*tail)
        return None

    found=cover(0,0)
    return materialize(found,f) if found is not None else None
