"""Exact suffix supports for named physical host colors and bounded counters."""
from time import perf_counter, process_time

from research.d322_adaptive_promotion.cohort import need

LIMIT = dict(frames=60_000,promotions=350_000,generated=60_000_000,expanded=60_000_000,
             events=12_000_000_000,cpu_seconds=2400,wall_seconds=3600,input_mib=384,output_mib=100)
RAILS = {"J1": (3_000_000_000,420,680), "J2": (11_500_000_000,2240,3350),
         "J3": (10_500_000_000,1900,2800)}
FRAME_LIMITS = {k: LIMIT[k] for k in ("frames","promotions","generated","expanded")}


class Capped(Exception):
    pass


class Budget:
    def __init__(self,meter,case=None,limits=None):
        self.meter = meter
        self.ceiling = limits if limits is not None else FRAME_LIMITS
        self.counts = dict(frames=0,promotions=0,generated=0,expanded=0)
        self.events = 0
        self.cpu, self.wall = process_time(), perf_counter()
        self.calls = 0
        self.where = {}
        if case is None:
            self.event_cap,self.cpu_cap,self.wall_cap = (19_000_000,56,110)
        else:
            events,cpu,wall=RAILS[case]
            self.event_cap,self.cpu_cap,self.wall_cap = (events-5_000_000,cpu-65,wall-105)

    def charge(self,n=1):
        if self.events+n>self.event_cap:
            raise Capped("prospective event reserve")
        if self.calls%128==0 and (process_time()-self.cpu>=self.cpu_cap
                                  or perf_counter()-self.wall>=self.wall_cap):
            raise Capped("prospective combined-time reserve")
        self.meter.charge(n)
        self.events += n
        self.calls += 1

    def state(self,kind=None):
        keys=("generated","expanded") if kind is None else (kind,"generated","expanded")
        if any(self.counts[k]>=self.ceiling[k] for k in keys):
            raise Capped("prospective "+(kind or "memo") +" state limit")
        fixed=getattr(self.meter,"fixed_counters",None)
        if fixed is not None and any(fixed[k]>=1_500_000 for k in keys):
            raise Capped("fixed aggregate state limit")
        self.charge()
        for k in keys:
            self.counts[k]+=1
            if fixed is not None:
                fixed[k]+=1


class Supports:
    """One fixed pair of resource palettes. Other-host quotas are the only explicit quotas."""
    def __init__(self,labels,differences,coords,fixed,donor,terminal,budget):
        self.labels=tuple(labels)
        self.all_weights=sum(1<<d for d in differences)
        self.fixed_hosts=tuple(sorted(fixed))
        self.demand=tuple(fixed[w] for w in self.fixed_hosts)
        self.budget=budget
        self.memo={}
        self.rows=[]
        indexed=[(host,i,0) for i,host in enumerate(self.fixed_hosts)]
        indexed.append((donor,-1,0))
        if terminal is not None:
            indexed.append((terminal,-1,1))
        budget.charge(2+len(labels)+len(differences))
        need(len(labels)==len(differences)==self.all_weights.bit_count()
             and len(labels)==len(set(labels)) and all(type(v) is int for v in (*labels,*differences))
             and tuple(sorted(labels))==self.labels
             and all(type(q) is int and q>=0 for q in self.demand)
             and all(d>0 for d in differences) and all(l>=0 for l in labels)
             and len(coords)==len(set(coords.values())) and set(coords.values()).isdisjoint(labels)
             and set(coords)=={w for w,_,_ in indexed}
             and all(type(x) is int and x>=0 for x in coords.values())
             and len(indexed)==len(coords) and sum(self.demand)<=len(labels),
             "exact residual palettes and host identities")
        for x in labels:
            row=[]
            for host,index,shift in indexed:
                budget.charge(4)
                weight=abs(x-coords[host])
                bit=1<<weight
                if self.all_weights&bit:
                    row.append((host,index,shift,bit))
            self.rows.append(row)

    def steps(self,used,quotas,depth):
        combined=len(self.labels)-depth-sum(quotas)
        for host,index,shift,bit in self.rows[depth]:
            self.budget.charge(4+len(quotas))
            if used&bit:
                continue
            if index>=0:
                if not quotas[index]:
                    continue
                next_quotas=quotas[:index]+(quotas[index]-1,)+quotas[index+1:]
            else:
                if combined<=0:
                    continue
                next_quotas=quotas
            yield host,shift,(used|bit,next_quotas)

    def visit(self,used,quotas):
        self.budget.charge(2)
        key=(used,quotas)
        if key in self.memo:
            return self.memo[key]
        self.budget.state()
        depth=used.bit_count()
        if depth==len(self.labels):
            mask=int(used==self.all_weights and not any(quotas))
        else:
            mask=0
            for _,shift,child in self.steps(used,quotas,depth):
                self.budget.charge(2)
                mask|=self.visit(*child)<<shift
        self.memo[key]=mask
        return mask

    def support(self):
        return self.visit(0,self.demand)

    def witness(self,count):
        self.budget.charge(2)
        key=(0,self.demand)
        need(type(count) is int and count>=0 and self.memo[key]>>count&1,
             "requested witnessed support bit")
        chosen={}
        for depth,x in enumerate(self.labels):
            for host,shift,child in self.steps(*key,depth):
                self.budget.charge(2)
                rest=count-shift
                if rest>=0 and self.memo[child]>>rest&1:
                    chosen.setdefault(host,[]).append(x)
                    key,count=child,rest
                    break
            else:
                raise ValueError("lost memo traceback")
        need(count==0 and self.memo[key]==1,"exact memo witness exhausted")
        return chosen
