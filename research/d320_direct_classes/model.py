"""Typed original, exact circular inputs and prospective per-predicate counters."""
from itertools import combinations
from time import perf_counter, process_time

from research.d320_direct_classes.cohort import named_edges, need

LIMITS = {
    "A": dict(maps=2,trials=50_000,generated=50_000,expanded=50_000,
              events=500_000_000,cpu_seconds=180,wall_seconds=300,input_mib=64,output_mib=16),
    "B": dict(maps=306,trials=6_000_000,generated=6_000_000,expanded=6_000_000,
              events=15_000_000_000,cpu_seconds=1200,wall_seconds=1800,input_mib=128,output_mib=32),
}
RAILS = {
    "A": dict(events=495_000_000,cpu_seconds=153,wall_seconds=255),
    "B": dict(events=14_995_000_000,cpu_seconds=1130,wall_seconds=1690),
}


class Capped(Exception):
    pass


class Budget:
    def __init__(self,meter,predicate):
        self.meter = meter
        self.limit = LIMITS[predicate]
        self.rail = RAILS[predicate]
        self.counts = dict(maps=0,trials=0,generated=0,expanded=0)
        self.events = 0
        self.cpu = process_time()
        self.wall = perf_counter()
        self.where = {}
        self.calls = 0

    def charge(self,n=1,key=None):
        if key is not None and self.counts[key]>=self.limit[key]:
            raise Capped(key)
        fixed = getattr(self.meter,"fixed_counters",None)
        if key is not None and fixed is not None and fixed[key]>=1_000_000:
            raise Capped("fixed aggregate "+key)
        if self.events+n>self.rail["events"]:
            raise Capped("prospective science event rail")
        if self.calls%128==0 and (process_time()-self.cpu>=self.rail["cpu_seconds"] or
                                  perf_counter()-self.wall>=self.rail["wall_seconds"]):
            raise Capped("prospective science soft clock")
        self.meter.charge(n)
        self.calls += 1
        self.events += n
        if key is not None:
            self.counts[key] += 1
            if fixed is not None:
                fixed[key] += 1

    def marks(self):
        return dict(counts=self.counts.copy(),events=self.events,
                    cpu_seconds=process_time()-self.cpu,wall_seconds=perf_counter()-self.wall)


def exact_classes(n, classes):
    demand = [0]+[1 if 2*k==n else 2 for k in range(1,n//2+1)]
    need(len(classes)==n-1,"circular class roster size")
    counts = [0]*len(demand)
    for k in classes:
        need(type(k) is int and 1<=k<n//2+1,"literal integer circular class")
        counts[k] += 1
    need(counts==demand,"exact circular class multiplicities")


class Tree:
    def __init__(self,row,charge):
        nodes = row["original"]["vertices"]
        self.names = tuple(sorted(nodes))
        self.n = n = len(nodes)
        self.edges = named_edges(row)
        self.ids = {u:i for i,u in enumerate(self.names)}
        charge(10+12*n)
        need(n>=1 and len(self.ids)==n and len(self.edges)==n-1
             and len(set(self.edges))==len(self.edges),"literal tree vertices and edges")
        self.adj = [[] for _ in nodes]
        self.physical = []
        for j,(u,v) in enumerate(self.edges):
            a,b = self.ids[u],self.ids[v]
            need(a!=b,"no actual loops")
            self.adj[a].append((b,j))
            self.adj[b].append((a,j))
            self.physical.append((a,b))
        todo,seen = [0],{0}
        for u in todo:
            for v,_ in self.adj[u]:
                if v not in seen:
                    todo.append(v)
                    seen.add(v)
        need(len(seen)==n,"connected actual tree")
        self.core = tuple(i for i,adj in enumerate(self.adj) if len(adj)>1)
        if n<=2:
            need(not self.core,"elementary tree boundary")
            return
        cs = set(self.core)
        self.root = self.core[0]
        self.core_edges = [i for i,(u,v) in enumerate(self.physical) if u in cs and v in cs]
        self.bit = {e:i for i,e in enumerate(self.core_edges)}
        self.tour = []
        todo,seen = [self.root],{self.root}
        for u in todo:
            for v,e in self.adj[u]:
                if v in cs and v not in seen:
                    self.tour.append((u,v,e))
                    todo.append(v)
                    seen.add(v)
        need(seen==cs and len(self.tour)==len(self.core_edges),"actual connected nonleaf core")
        self.leaves = [(i,*self.adj[i][0]) for i in range(n) if i not in cs]
        need(all(host in cs for _,host,_ in self.leaves),"exact pendant incidence")


def maps(operand,predicate,budget,stats):
    seen = set()
    sources = operand["sources"]
    for source in sources:
        c = tuple(source["classes"])
        budget.charge(4+len(c))
        if c in seen:
            stats["duplicate_base"] += 1
            continue
        seen.add(c)
        if predicate=="A":
            yield c,dict(orientation=source["direction"],swap=None)
    if predicate!="B":
        return
    for source in sources:
        c = tuple(source["classes"])
        for i,j in combinations(range(len(c)),2):
            budget.where = dict(orientation=source["direction"],edge_positions=[i,j],
                                stage="trade proposal")
            budget.charge(5)
            stats["trade_pairs"] += 1
            if c[i]==c[j]:
                stats["equal_class_pairs"] += 1
                continue
            budget.charge(8+4*len(c))
            swapped = list(c)
            swapped[i],swapped[j] = swapped[j],swapped[i]
            swapped = tuple(swapped)
            if swapped in seen:
                stats["duplicate_trade"] += 1
                continue
            seen.add(swapped)
            yield swapped,dict(orientation=source["direction"],swap=[i,j])
