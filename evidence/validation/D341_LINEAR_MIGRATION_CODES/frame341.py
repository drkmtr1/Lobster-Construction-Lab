"""Host-sum migration code and independent literal comparisons."""
from collections import Counter
import time

from orbit341 import (apply,assemble,components,direct,endpoints,options,orientation,
                       physical,recover,reduce,solve)
from fiber import record, require, save

CAPS={"masks":16,"predicates":41,"subsets":5248,"events":6500000}
PHASE={"masks":416,"predicates":1066,"subsets":136448,"events":169000000}
MIB=1<<20


class Limit(Exception):
    pass


class Meter:
    def __init__(self,caps,out,fixture=False):
        self.caps=caps
        self.out=out
        self.count=dict.fromkeys(CAPS,0)
        self.parts=Counter()
        self.cursor={}
        self.per=None
        self.calls=self.written=0
        self.cpu=time.process_time()+(80 if fixture else 265)
        self.wall=time.monotonic()+(105 if fixture else 410)
        self.raw=(6 if fixture else 13)*MIB

    def check(self):
        if (self.out/"stop.request").exists():
            raise Limit("interruption")
        if time.process_time()>=self.cpu:
            raise Limit("worker_cpu")
        if time.monotonic()>=self.wall:
            raise Limit("worker_wall")

    def counter(self,k,amount=1):
        possible=self.count[k]+amount
        if possible>self.caps[k]:
            raise Limit(k)
        if self.per is not None and k in self.per:
            val=self.per[k]+amount
            if val>{"events":150000,"subsets":128}[k]:
                raise Limit("predicate_"+k)
            self.per[k]=val
        self.count[k]=possible

    def add(self,k,amount=1):
        self.calls+=1
        if self.calls % 256==0:
            self.check()
        self.counter("events",amount)
        self.parts[k]+=amount

    def begin(self,c,mask):
        self.cursor={"axis":c,"mask":mask,"stage":"predicate"}
        self.check()
        self.counter("predicates")
        self.per={"events":0,"subsets":0}

    def emit(self,stream,row):
        data=record(row)
        self.add("record",len(data))
        if self.written+len(data)>self.raw:
            raise Limit("raw")
        stream.write(data)
        stream.flush()
        self.written+=len(data)


def index(row,names,mt):
    mt.add("original_graph",16*len(names)**2)
    ids={name:i for i,name in enumerate(names)}
    require(tuple(row["original"]["vertices"])==names,"CHANGED_VERTEX_ORDER")
    return tuple((ids[u],ids[v]) for u,v in row["original"]["edges"])


def check_binding(geom,mt):
    names=tuple(geom["source"]["original"]["vertices"])
    edges=index(geom["source"],names,mt)
    eligible=tuple(geom["eligible_edges"])
    mt.add("migration",22*len(geom["targets"])*(len(names)+len(edges)+1))
    require(len(geom["targets"])==1<<len(eligible)
            and [x["mask"] for x in geom["targets"]]==list(range(1<<len(eligible))),
            "BAD_FROZEN_MASK_MENU")
    source=geom["source"]["original"]["edges"]
    for t in geom["targets"]:
        affected=[e for j,e in enumerate(eligible) if (t["mask"]>>j)&1]
        require([x["edge"] for x in t["moves"]]==affected,"BAD_MIGRATION_OBJECTS")
        listing=[list(e) for e in source]
        for log in t["moves"]:
            i=log["edge"]
            original=source[i]
            require(log["removed"]==original and geom["u"] in original and
                    log["pendant"] in geom["movable"] and log["pendant"] in original and
                    log["inserted"]==[geom["v"] if x==geom["u"] else x for x in original],
                    "BAD_PHYSICAL_LOG")
            listing[i]=log["inserted"]
        require(listing==t["graph"]["original"]["edges"],"CHANGED_TARGET_INCIDENCES")
    return names,edges,eligible


def signatures(H,L,edges,m,mt):
    return [apply(L,apply(H,1<<i,m,mt),len(H),mt) for i in edges]


def quota_intervals(cols,mt):
    classes=sorted(Counter(cols).items())
    intervals=[]
    sizes=set()
    for mask in range(1<<len(classes)):
        mt.add("quota",16*len(classes)+7)
        parity=[(mask>>i)&1 for i in range(len(classes))]
        s=0
        for (sig,n),b in zip(classes,parity,strict=True):
            if b:
                s^=sig
        if s==0:
            start=sum(parity)
            stop=sum(n-(n-b)%2 for (_,n),b in zip(classes,parity,strict=True))
            mt.add("quota",stop-start+3)
            intervals.append({"p":parity,"min":start,"max":stop})
            sizes.update(range(start,stop+1,2))
    return classes,intervals,sorted(sizes)


def literal(edges,f,c,mt):
    """Determine pairing directly from old labels, apply swaps, read literal differences."""
    m=len(edges)
    mt.add("literal_pairs",6*(m+1)**2)
    pairs=[(u,v) for u in range(m+1) for v in range(u+1,m+1) if f[u]+f[v]==c]
    best=None
    zeros=0
    for mask in range(1<<len(pairs)):
        mt.cursor.update(stage="subset",subset=mask)
        mt.counter("subsets")
        mt.add("literal_subset",12*len(pairs)+10*(m+1)+8*m)
        g=list(f)
        for bit,(u,v) in enumerate(pairs):
            if (mask>>bit)&1:
                g[u],g[v]=g[v],g[u]
        w=tuple(abs(g[u]-g[v]) for u,v in edges)
        k=m-len(set(w))
        zeros+=k==0
        score=(k,mask)
        if best is None or score<best[0]:
            best=(score,tuple(g),w)
    (kappa,mask),g,w=best
    return {"kappa":kappa,"subset":mask,"pairs":pairs,"labels":g,"weights":w,"zeros":zeros}


def verify(row,names,g,check,mt):
    m=len(names)-1
    mt.add("checker",2*(24*(m+2)**2+100*(m+2)))
    f=dict(zip(names,g,strict=True))
    rf={row["reversal"][v]:x for v,x in f.items()}
    a=check.verify_certificate(row["original"],f,row["digest"])
    b=check.verify_certificate(row["reverse"],rf,row["reverse_digest"])
    require(a["valid"] and b["valid"] and sorted(a["edge_differences"])==sorted(b["edge_differences"]),
            "RETAINED_TARGET_CHECKER_REJECTED")
    return {"labels":f,"weights":a["edge_differences"],"reverse_labels":rf,"reverse_weights":b["edge_differences"]}


def deletion(opts,i,target_opt,mt):
    groups=components(opts,mt,i)
    trees=[r["weights"] for r in groups if r["kind"]=="tree"]
    a=opts[i][0]
    require(len(trees)==1 and a in trees[0] and all(x["kind"] in ("tree","unicyclic") for x in groups),
            "INVALID_DELETION_COMPONENTS")
    incoming=[[] for _ in range(len(opts)+1)]
    for j,opt in enumerate(opts):
        mt.add("deletion",9)
        if j!=i:
            x,y=endpoints(opt)
            incoming[y].append(x)
    reached={a}
    pending=[a]
    while pending:
        v=pending.pop()
        mt.add("deletion",4)
        for x in incoming[v]:
            mt.add("deletion",7)
            if x not in reached:
                reached.add(x)
                pending.append(x)
    mt.add("deletion",4*(len(opts)+1)**2)
    require(sorted(reached)==trees[0],"MISSING_DIRECTED_BASIN")
    e=endpoints(target_opt)
    return {"old_tail":a,"tree":trees[0],"components":groups,"target_endpoints":e,
            "relaxed_zero":any(x in reached for x in e)}


def evaluate(geom,frame,names,edges,eligible,srcopts,p,C,S,cols,axis,tc,host,check,mt):
    mask=tc["mask"]
    mt.begin(axis,mask)
    target=tc["graph"]
    g_edges=index(target,names,mt)
    f=tuple(frame["labels"][n] for n in names)
    out={"kind":"predicate","axis":axis,"mask":mask,"target_digest":target["digest"],
         "host_sum":host}
    direct_row=direct(g_edges,f,axis,mt)
    li=literal(g_edges,f,axis,mt)
    zero=direct_row["state"]=="ZERO"
    require(zero==(li["kappa"]==0) and direct_row["deficit"]<=li["kappa"],
            "DIRECT_LITERAL_DISAGREEMENT")
    if host:
        mt.add("migration",12*len(edges)+8)
        chi=sum(1<<i for j,i in enumerate(eligible) if (mask>>j)&1)
        for i,(old,new) in enumerate(zip(srcopts,direct_row["options"],strict=True)):
            require(new==((old[1],old[0],False) if (chi>>i)&1 else old),"HOST_SUM_OPTIONS_MISMATCH")
        rhs=apply(p["H"],chi,len(edges),mt)
        syndrome=apply(S["L"],rhs,len(p["H"]),mt)
        mt.add("matrix",(len(S["L"])+6)*(len(cols)+1))
        test=0
        for j,s in enumerate(cols):
            if (mask>>j)&1:
                test^=s
        y,against=solve(S,rhs,mt)
        require(test==syndrome and (y is not None)==(syndrome==0)==zero,"MIGRATION_CODE_DISAGREEMENT")
        code={"chi":chi,"rhs":rhs,"syndrome":syndrome,"y":y,"contradiction":against}
        if y is not None:
            t=assemble(C,y,chi,len(edges),mt)
            f_code=recover(p,t,f,axis,mt)
            code.update(t=t,certificate=verify(target,names,f_code,check,mt))
        out["code"]=code
    else:
        old=options(edges,f,axis,mt)
        edge=eligible[0]
        detail=deletion(old,edge,direct_row["options"][edge],mt)
        require(detail["relaxed_zero"]==(direct_row["deficit"]==0),"DELETION_SCREEN_DISAGREEMENT")
        out["deletion"]=detail
    if zero:
        direct_row["certificate"]=verify(target,names,direct_row["tuple"],check,mt)
        li["certificate"]=verify(target,names,li["labels"],check,mt)
    return out|{"actual_zero":zero,"direct":direct_row,"literal":li}


def run(geom,frame,out,check,mt):
    done=0
    masks=[]
    host_positive=[]
    other_positive=[]
    supports=None
    cursor=None
    status="INCOMPLETE"
    with (out/"trace.jsonl").open("xb") as trace:
        try:
            names,edges,eligible=check_binding(geom,mt)
            src=geom["source"]
            require(src["digest"]==frame["source_digest"],"BAD_SOURCE_ID")
            f=tuple(frame["labels"][n] for n in names)
            certificate=verify(src,names,f,check,mt)
            require(certificate["weights"]==frame["source_weights"],"STALE_SOURCE_WEIGHTS")
            c=frame["labels"][geom["u"]]+frame["labels"][geom["v"]]
            old=options(edges,f,c,mt)
            pc=physical(edges,f,c,mt)
            source=components(old,mt)
            _,C=orientation(old,source,mt)
            S=reduce(pc["H"],C,len(edges),mt)
            cols=signatures(pc["H"],S["L"],eligible,len(edges),mt)
            classes,intervals,supports=quota_intervals(cols,mt)
            mt.emit(trace,{"kind":"source","axis":c,"certificate":certificate,"options":old,
                           "components":source,"H":pc["H"],"ports":pc["ports"],"C":C,"system":S,
                           "columns":cols,"classes":classes,"intervals":intervals,"support":supports})
            done+=1
            for target in geom["targets"]:
                mt.counter("masks")
                mask=target["mask"]
                row=evaluate(geom,frame,names,edges,eligible,old,pc,C,S,cols,c,target,True,check,mt)
                mt.emit(trace,row|{"subsets":mt.per["subsets"],"events_before_serialization":mt.per["events"]})
                mt.per=None
                done+=1
                masks.append((mask,row["actual_zero"],row["literal"]["kappa"]))
                if row["actual_zero"]:
                    host_positive.append(mask)
            require(sorted({mask.bit_count() for mask in host_positive})==supports,"QUOTA_INTERVAL_DISAGREEMENT")
            if eligible:
                target=geom["targets"][1]
                for axis in range(1,2*len(edges)):
                    if axis==c:
                        continue
                    row=evaluate(geom,frame,names,edges,eligible,old,pc,C,S,cols,axis,target,False,check,mt)
                    mt.emit(trace,row|{"subsets":mt.per["subsets"],"events_before_serialization":mt.per["events"]})
                    mt.per=None
                    done+=1
                    if row["actual_zero"]:
                        other_positive.append(axis)
            status="PROVISIONAL_COMPLETE"
        except Limit as e:
            cursor={"cap":str(e),**mt.cursor}
    row={"id":frame["id"],"key":frame["key"],"status":status,"cursor":cursor,"support":supports,
         "mask_results":masks,"host_positive":host_positive,"unit_other_positive":other_positive,
         "counts":mt.count,"events_by_kind":dict(mt.parts),"trace_records":done,"trace_bytes":mt.written}
    save(out/"result.json",row)
    return row
