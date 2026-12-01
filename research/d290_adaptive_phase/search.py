"""Exact traversals and bounded result custody for the registered predicates."""
from time import perf_counter,process_time

from lcl.verify import verify_certificate
from research.d290_adaptive_phase import model


class Limit(Exception):
    pass


class Charge:
    def __init__(self,meter,limit,reserve=0,soft=False):
        self.meter=meter
        self.limit=limit
        self.reserve=reserve
        self.soft=soft
        self.count=0
        self.pending=0

    def __call__(self,amount):
        if self.count+amount>self.limit or self.meter.events+self.pending+amount>self.meter.limits["events"]-self.reserve:
            raise Limit("case or science event allowance")
        self.count+=amount
        self.pending+=amount
        if self.pending>=128:
            if self.soft and (process_time()-self.meter.start_cpu>self.meter.limits["cpu_seconds"]-15
                              or perf_counter()-self.meter.start_wall>self.meter.limits["wall_seconds"]-20):
                raise Limit("science time reserve")
            self.meter.charge(self.pending)
            self.pending=0

    def finish(self):
        self.meter.charge(self.pending)
        self.pending=0


def primary(row,tick):
    n,edges=row["n"],row["edges"]
    adj=model.adjacency(edges,n)
    for path in row["paths"]:
        root=path[0]
        for phase in model.phase_masks(adj,root,tick):
            for edge in edges:
                for a,b in (edge,edge[::-1]):
                    tick(1)
                    if phase[a] or phase[b]!=(n-1)%2:
                        continue
                    labels=[-1]*n
                    labels[a],labels[b]=0,n-1
                    placed={a,b}
                    order=[]
                    while len(placed)<n:
                        tick(2*n+4*len(edges))
                        u=max((v for v in range(n) if v not in placed),
                              key=lambda v:(sum(x in placed for x in adj[v]),len(adj[v]),-v))
                        order.append((u,[v for v in adj[u] if v in placed]))
                        placed.add(u)

                    def fill(i,available,weights):
                        tick(1)
                        if i==len(order):
                            return True
                        u,neighbors=order[i]
                        for x in available:
                            tick(1)
                            if x%2!=phase[u]:
                                continue
                            new=[]
                            for v in neighbors:
                                tick(1)
                                d=abs(x-labels[v])
                                if d in weights or d in new:
                                    break
                                new.append(d)
                            else:
                                labels[u]=x
                                if fill(i+1,available-{x},weights|set(new)):
                                    return True
                        return False

                    if fill(0,set(range(1,n-1)),{n-1}):
                        return root,labels,"PRIMARY"
    return None


def independent(row,tick,ordinary=False):
    """Assign labels in descending value order; only then recognize literal peels."""
    n=row["n"]
    adj=model.adjacency(row["edges"],n)
    labels=[-1]*n

    def assign(x,vertices,weights):
        tick(1)
        if x<0:
            if ordinary:
                return None,labels[:],"ORDINARY"
            for path in row["paths"]:
                r=path[0]
                tick(1)
                if model.literal_peel(adj,r,labels,tick) is not None:
                    return r,labels[:],"INDEPENDENT"
            return None
        for v in vertices:
            tick(1)
            if x==0 and n>1:
                tick(len(adj[v]))
                if not any(labels[u]==n-1 for u in adj[v]):
                    continue
            new=set()
            for u in adj[v]:
                tick(1)
                a=labels[u]
                if a<0:
                    continue
                w=a-x
                if w in weights or w in new:
                    break
                new.add(w)
            else:
                labels[v]=x
                got=assign(x-1,vertices-{v},weights|new)
                labels[v]=-1
                if got is not None:
                    return got
        return None
    return assign(n-1,set(range(n)),set())


def certificate(row,witness,meter,tick):
    root,values,method=witness
    n=row["n"]
    adj=model.adjacency(row["edges"],n)
    tick(n+len(row["edges"]))
    weights=[abs(values[a]-values[b]) for a,b in row["edges"]]
    model.require(sorted(values)==list(range(n)) and sorted(weights)==list(range(1,n)),
                  "direct exact vertex and edge spectra")
    log=None
    if root is not None:
        model.require(root in {path[0] for path in row["paths"]} and
                model.phase_test(adj,root,values,tick),"exact eligible phase witness")
        log=model.literal_peel(adj,root,values,tick)
        model.require(log is not None,"independent literal log")
    else:
        model.require(method=="ORDINARY","explicit ordinary witness only")
    meter.named+=1
    model.require(meter.named<=meter.limits["named_evaluations"],"protected checker allowance")
    named=dict(zip(row["graph"]["vertices"],values,strict=True))
    audit=verify_certificate(row["graph"],named,expected_graph_digest=row["digest"])
    model.require(audit["valid"] and audit["edge_differences"]==weights,"protected exact named checker")
    return dict(root=root,labels=values,method=method,log=log,weights=weights,digest=row["digest"])


def scientific(registry,prior,path,meter):
    results,certs={},{}
    starts=0
    terminal="COMPLETE"
    for row in registry["rows"]:
        key=row["digest"]
        if not row["paths"]:
            results[key]={"status":"NONLOBSTER"}
            continue
        tick=Charge(meter,2_000_000,1_000_000,True)
        first=starts
        try:
            got=model.supply(row,prior,tick)
            if got is None:
                starts+=1
                got=primary(row,tick)
            if got is not None:
                meter.write(path/("candidate-"+key+".json"),list(got))
                certs[key]=certificate(row,got,meter,tick)
                results[key]={"status":"SUPPORTED","method":got[2],"events":tick.count,"starts":starts-first}
        except Limit as exc:
            results[key]={"status":"INCOMPLETE","reason":str(exc),"events":tick.count,"starts":starts-first}
            terminal="INCOMPLETE"
            break
        finally:
            tick.finish()
        if got is not None:
            continue
        primary_events=tick.count
        check=Charge(meter,12_000_000,1_000_000,True)
        starts+=1
        exhausted=False
        witness_check=None
        try:
            conflict=independent(row,check)
            if conflict is not None:
                meter.write(path/("contradiction-"+key+".json"),list(conflict))
                certs[key]=certificate(row,conflict,meter,check)
                results[key]={"status":"CONTRADICTION","primary_events":primary_events,
                              "adverse_events":check.count,"starts":starts-first}
                terminal="CONTRADICTION"
                break
            exhausted=True
            witness_check=Charge(meter,12_000_000,1_000_000,True)
            check.finish()
            starts+=1
            try:
                witness=independent(row,witness_check,ordinary=True)
                if witness is None:
                    results[key]={"status":"UNRESTRICTED_EXHAUSTION","primary_events":primary_events,
                                  "adverse_events":check.count,"ordinary_events":witness_check.count,
                                  "starts":starts-first}
                    terminal="UNRESTRICTED_EXHAUSTION"
                    break
                meter.write(path/("candidate-"+key+".json"),list(witness))
                certs[key]=certificate(row,witness,meter,witness_check)
            finally:
                witness_check.finish()
            results[key]={"status":"OBSTRUCTED","primary_events":primary_events,
                         "adverse_events":check.count,"ordinary_events":witness_check.count,"starts":3}
            terminal="OBSTRUCTED"
        except Limit as exc:
            results[key]={"status":"INCOMPLETE","reason":str(exc),"primary_events":primary_events,
                          "adverse_events":check.count,"adverse_exhausted":exhausted,
                          "ordinary_events":witness_check.count if witness_check else 0,
                          "starts":starts-first}
            terminal="INCOMPLETE"
        finally:
            check.finish()
        break
    for row in registry["rows"]:
        results.setdefault(row["digest"],{"status":"UNVISITED" if row["paths"] else "NONLOBSTER"})
    model.require(starts<=189,"registered traversal-start ceiling")
    meter.write(path/"RAW_DISPOSITIONS.json",{"terminal":terminal,"starts":starts,"rows":results})
    meter.write(path/"CERTIFICATES.json",certs)
    return {"terminal":terminal,"starts":starts,"certificates":len(certs)}
