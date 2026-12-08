"""Exact normalized D355 menus and independent/guarded physical allocation."""
from collections import Counter
from itertools import combinations_with_replacement, pairwise, permutations

from d418_inputs import CELL_CAP, CHARGE, TOTAL, edge, induced, put, require
from lcl.model import graph_digest
from lcl.verify import verify_certificate


class Limit(Exception):
    pass


class Meter:
    def __init__(self, caps, pause):
        self.caps,self.pause = caps,pause
        self.count = dict.fromkeys(TOTAL,0)
        self.ticks = 0

    def touch(self,key):
        amount = self.count[key]+1
        operations = self.count["operations"]+CHARGE[key]
        if amount>self.caps[key] or operations>self.caps["operations"]:
            raise Limit(f"job_{key}_or_operations")
        if not self.ticks%128 and self.pause.exists():
            raise Limit("native_pause")
        self.ticks+=1
        self.count[key],self.count["operations"]=amount,operations


def checked(graph, labels, identity, meter, *, required=True):
    meter.touch("checks")
    ok=verify_certificate(graph,labels,identity)["valid"]
    if required:
        require(ok,"Unchanged verifier rejected required certificate")
    return ok


def bank_maps(core,meter,winners):
    k=core["k"]
    want=set(range(1,k))
    for ranks in permutations(range(k)):
        meter.touch("permutations")
        if {abs(ranks[u]-ranks[v]) for u,v in core["edges"]}==want:
            winners.append(ranks)
            if len(winners)==432:
                return "PREFIX_432"
    return "COMPLETE"


def embedding(n,cuts,order):
    shifted=tuple(x+sum(c<=x for c in cuts) for x in range(n))
    hires=dict(zip(order,(c+j for j,c in enumerate(cuts)),strict=True))
    return shifted,hires


def widen(labels, F, holes):
    return {u:F[x] for u,x in labels.items()}|holes


def compress(labels, removed):
    y=labels[removed]
    return {u:x-(x>y) for u,x in labels.items() if u!=removed}


def specs(T,Q,removed):
    return [edge(*e) for e in T["edges"] if set(e).intersection(removed)]


def direct_lift(Q, labels, new_edges, cuts, order):
    """Literal retained and restored spectra, with exact D355 collision classes."""
    n=len(labels)
    F,holes=embedding(n,cuts,order)
    new=widen(labels,F,holes)
    retained=sorted((abs(labels[u]-labels[v]),abs(new[u]-new[v])) for u,v in Q["edges"])
    weights={d for _,d in retained}
    if len(weights)!=n-1:
        return "C",None,None
    paid=[abs(new[u]-new[v]) for u,v in new_edges]
    if sorted([*weights,*paid])!=list(range(1,n+len(cuts))):
        return "P",None,None
    return "+",new,[d for (d,a),(_,b) in pairwise(retained) if a>b]


def factors(original,labels,removed,meter,old=None,marked=None):
    out=[]
    for x in removed:
        graph=induced(original,(x,))
        clipped=compress(labels,x)
        ok=checked(graph,clipped,graph_digest(graph),meter,required=False)
        out.append(dict(last=x,graceful=ok,connected=len(graph["edges"])==len(graph["vertices"])-1,
                        supplied_map=clipped==old if old is not None else None,
                        supplied_marks=(all(clipped.get(u)==old[u] for u in marked)
                                        if old is not None and set(old)==set(clipped) else None)))
    return out


def pair_menu(n,deleted):
    for cuts in combinations_with_replacement(range(n+1),2):
        for order in (tuple(deleted),tuple(reversed(deleted))):
            yield cuts,order


def borrow(task,T,meter,*,prune=True):
    z,y=task["z"],task["y"]
    deleted=(z,y)
    old=task["labels"]
    Q=induced(task["Q1"],(y,))
    labels=compress(old,y)
    q_digest=graph_digest(Q)
    checked(Q,labels,q_digest,meter)
    new_edges=specs(T,Q,deleted)
    parents={v:next(x for e in new_edges if v in e for x in e if x!=v) for v in deleted}
    require(len(new_edges)==2 and all(u in task["marked"] for u in parents.values()),
            "Borrowed sources require two actual leaves at retained marked hosts")
    require(old[y]==len(old)-1 and parents[y]==task["zero"] and
            (task["prior_lift"]["positive_cuts"] or parents[z]!=task["zero"]),
            "Inconsistent sealed earlier unit scope")
    blocked=not task["prior_lift"]["positive_cuts"]
    tape=[]
    positive=[]
    status,reason="COMPLETE",None
    try:
        for cuts,order in pair_menu(len(labels),deleted):
            meter.touch("cuts")
            if prune and task["tail"]>1 and cuts[0]==0:
                tape.append("Z")
                continue
            if prune and cuts[0]>0:
                outside=[v for c,v in zip(cuts,order,strict=True) if c>task["M"]]
                if any(parents[v]!=task["zero"] for v in outside):
                    tape.append("E")
                    continue
                if blocked and outside:
                    tape.append("B")
                    continue
            code,target,inversions=direct_lift(Q,labels,new_edges,cuts,order)
            if target is not None:
                checked(T,target,task["original_digest"],meter)
                positive.append(dict(cuts=cuts,order=order,labels=target,inversions=inversions,
                                     factors=factors(T,target,deleted,meter,old,task["marked"])))
            tape.append(code)
    except Limit as error:
        status,reason="INCOMPLETE",str(error)
    return dict(status=status,reason=reason,borrowed=y,actual_port=parents[z],Q2_digest=q_digest,
                Q2_labels=labels,tail=task["tail"],marked_max=task["M"],blocked=blocked,
                old_role=task["occurrences"],tape="".join(tape),positives=positive)


def diffs(edges,marks):
    return [abs(marks[u]-marks[v]) for u,v in edges]


def parity(graph,partial):
    degree=dict.fromkeys(partial,0)
    for u,v in graph["edges"]:
        if u in degree: degree[u]+=1
        if v in degree: degree[v]+=1
    return sum((degree[u]-1)*x for u,x in partial.items())%2


class Source:
    def __init__(self,role,core,marks):
        self.role,self.core,self.marks=role,core,tuple(marks)
        self.names=core["graph"]["vertices"]
        self.q=role["q"]
        self.n=len(self.q["vertices"])
        self.named=dict(zip(self.names,marks,strict=True))
        self.M=max(marks)
        self.zero=marks.index(0)
        self.q0=tuple(map(len,role["pools"]))
        self.tail=self.n-1-self.M
        self.weights=diffs(core["edges"],marks)
        self.status="ELIGIBLE"
        if len(set(marks))!=len(marks) or not 0<=min(marks)<=max(marks)<self.n:
            self.status="BAD_MARKS"
        elif len(set(self.weights))!=len(self.weights):
            self.status="CORE_COLLISION"
        elif parity(self.q,self.named):
            self.status="SOURCE_PARITY"
        elif self.q0[self.zero]<self.tail:
            self.status="TAIL_HOST_CAPACITY"
        # Independent prefilled forced tail. All assigned old weights are x.
        self.need=tuple(x-self.tail if i==self.zero else x for i,x in enumerate(self.q0))
        self.x=tuple(sorted(set(range(self.M+1))-set(marks)))
        self.old=set(range(1,self.M+1))-set(self.weights)

    def prep(self, original=None, cuts=None, order=None):
        if self.status!="ELIGIBLE":
            return self.status,None
        F,holes=None,None
        new=None
        if cuts is not None:
            F,holes=embedding(self.n,cuts,order)
            marked={u:F[x] for u,x in self.named.items()}|holes
            if self.role["kind"]!="arm":
                if cuts[0]==0 and (self.tail or cuts[-1]==self.n):
                    return "TARGET_PREPEND",None
                if cuts[0]>0:
                    high={v for c,v in zip(cuts,order,strict=True) if c>self.M}
                    if any(v in high and self.names[self.zero] not in (u,w)
                           for u,w in self.role["new_edges"] for v in (u,w)):
                        return "TARGET_TAIL_OWNER",None
            if parity(original,marked):
                return "TARGET_PARITY",None
            core_paid=diffs(self.core["edges"],tuple(F[x] for x in self.marks))
            if len(set(core_paid))!=len(core_paid):
                return "STRETCHED_CORE_COLLISION",None
            restored=[abs(marked[u]-marked[v]) for u,v in self.role["new_edges"]]
            if len(set(restored))!=len(restored) or any(d==0 for d in restored) or set(restored).intersection(core_paid):
                return "RESTORED_RESOURCES",None
            spent=core_paid+restored+[F[x]-F[0] for x in range(self.M+1,self.n)]
            if len(set(spent))!=len(spent):
                return "STRETCHED_TAIL_COLLISION",None
            new=set(range(1,self.n+2))-set(spent)
            require(len(new)==len(self.old),"Dual-spectrum residual cardinality")
        old_count=Counter()
        new_count=Counter()
        host_count=Counter()
        label_count=[]
        rows=[]
        for x in self.x:
            opts=[]
            for i,h in enumerate(self.marks):
                if not self.need[i]:
                    continue
                od=abs(x-h)
                if od not in self.old:
                    continue
                nd=abs(F[x]-F[h]) if F is not None else 0
                if new is not None and nd not in new:
                    continue
                old_count[od]+=1
                new_count[nd]+=1
                host_count[i]+=1
                opts.append((i,1<<od,(1<<nd) if new is not None else 0))
            rows.append((x,tuple(opts)))
            label_count.append(len(opts))
        if any(host_count[i]<q for i,q in enumerate(self.need)):
            return "HOST_CAPACITY",None
        support=label_count+[old_count[v] for v in self.old]
        if new is not None: support.extend(new_count[v] for v in new)
        if support and min(support)==0:
            return "EMPTY_RESOURCE",None
        rows.sort(key=lambda t:(len(t[1]),t[0]))
        return "ELIGIBLE",dict(rows=rows,score=(min(support,default=0),sum(label_count)),F=F,holes=holes)

    def solve(self, plan, meter, *, cap=CELL_CAP):
        meter.touch("cells")
        rows=plan["rows"]
        n=len(rows)
        k=len(self.names)
        dual=plan["F"] is not None
        suffix=[[0]*k for _ in range(n+1)]
        old=[0]*(n+1)
        new=[0]*(n+1)
        for i in range(n-1,-1,-1):
            suffix[i]=suffix[i+1].copy()
            old[i],new[i]=old[i+1],new[i+1]
            for h,a,b in rows[i][1]:
                suffix[i][h]+=1
                old[i]|=a
                new[i]|=b
        dead=set()
        path=[]
        trials=0

        def spend():
            nonlocal trials
            if trials>=cap:
                raise Limit("placement_transition_guard")
            meter.touch("transitions")
            trials+=1

        def choose(i,om,nm,need):
            spend()
            if i==n: return not any(need)
            state=(om,nm,need)
            if (state in dead or (old[i]&~om).bit_count()<n-i or (dual and (new[i]&~nm).bit_count()<n-i)
                    or any(a>b for a,b in zip(need,suffix[i],strict=True))):
                return False
            x,opts=rows[i]
            for h,a,b in opts:
                spend()
                if not need[h] or a&om or b&nm: continue
                path.append((x,h))
                if choose(i+1,om|a,nm|b,need[:h]+(need[h]-1,)+need[h+1:]):
                    return True
                path.pop()
            if len(dead)>=cap:
                raise Limit("placement_memo_guard")
            dead.add(state)
            return False

        try:
            success=choose(0,0,0,self.need)
        except Limit as error:
            return dict(status="INCOMPLETE",reason=str(error),transitions=trials,memo=len(dead))
        result=dict(status="POSITIVE" if success else "SCOPED_NONFINDING",transitions=trials,memo=len(dead))
        if success:
            pools=[[] for _ in self.need]
            pools[self.zero].extend(range(self.M+1,self.n))
            for x,h in path: pools[h].append(x)
            label=dict(self.named)
            for names,values in zip(self.role["pools"],pools,strict=True):
                label.update(zip(names,sorted(values),strict=True))
            result["labels"]=label
        return result


def prefix(widths,ranks):
    starts=[]
    i=0
    for w in widths:
        starts.append(i); i+=w
    return tuple(starts[r] for r in ranks)


def proposals(ranks,pools,direct):
    ids=sorted(range(len(ranks)),key=ranks.__getitem__,reverse=True)
    widths=[1+len(pools[i]) for i in ids]
    k=len(ids)
    if not direct:
        yield "R",-1,prefix(widths,ranks)
        for i in range(k-2):
            w=widths.copy()
            w[i],w[i+1]=w[i+1],w[i]
            yield "S",i,prefix(w,ranks)
    if widths[-1]>1:
        for i in range(k-1):
            w=widths.copy()
            w[-1]-=1; w[i]+=1
            yield "T",i,prefix(w,ranks)


def quality(score,tie):
    return (-score[0],-score[1],*tie)


def select_geometries(role,core,ranks,meter,raw):
    direct=role["kind"]=="direct"
    used={tuple(x) for x in role.get("prior_marks",[])}
    eligible={c:[] for c in "RST"}
    for i,g in enumerate(ranks):
        for cls,op,marks in proposals(g,role["pools"],direct):
            meter.touch("geometries")
            generator=(cls,i,op)
            if marks in used:
                raw.append([generator,marks,"ALIAS_OR_PRIOR",None])
                continue
            used.add(marks)
            source=Source(role,core,marks)
            status,plan=source.prep()
            score=plan["score"] if plan else None
            raw.append([generator,marks,status,score])
            if plan: eligible[cls].append((generator,marks,score))
    return [row for cls in "RST" for row in sorted(
        eligible[cls],key=lambda p:quality(p[2],(p[1],p[0])))[:12 if direct else 4]]


def select_cuts(role,source,T,meter,raw):
    eligible={c:[] for c in ("exterior","coincident","interior")}
    for cuts,order in pair_menu(source.n,role["deleted"]):
        meter.touch("cuts")
        cls="exterior" if cuts[0]==0 or cuts[1]>source.M else ("coincident" if cuts[0]==cuts[1] else "interior")
        status,plan=source.prep(T,cuts,order)
        score=plan["score"] if plan else None
        raw.append([cuts,order,cls,status,score])
        if plan:
            eligible[cls].append((cuts,order,score,plan))
    return [r for cls in eligible for r in sorted(eligible[cls],key=lambda p:quality(p[2],(p[0],p[1])))[:4]]


def solve_geometry(role,core,original,ranks,meter,out):
    g_raw,c_raw=[],[]
    T=original["graph"]
    selected,selected_cuts,results=[],[],[]
    status,reason="COMPLETE",None
    try:
        selected=select_geometries(role,core,ranks,meter,g_raw)
        for generator,marks,_ in selected:
            source=Source(role,core,marks)
            trial=[]
            chosen=[] if role["kind"]=="direct" else select_cuts(role,source,T,meter,trial)
            c_raw.append(trial)
            selected_cuts.append(chosen)
        put(out/"SELECTION.json",dict(geometry=g_raw,guard=c_raw,selected=selected,
                                      guard_selected=[[r[:3] for r in group] for group in selected_cuts]))
        for (gen,marks,score),guards in zip(selected,selected_cuts,strict=True):
            source=Source(role,core,marks)
            _,plan=source.prep()
            first=source.solve(plan,meter)
            result=dict(generator=gen,marks=marks,score=score,source_only=first,guard=[])
            results.append(result)
            labels=first.get("labels")
            if labels is not None:
                checked(source.q,labels,role["q_digest"],meter)
            if first.get("reason","").startswith(("job_","native_")):
                raise Limit(first["reason"])
            for cuts,order,score,plan in guards:
                match=None
                target=None
                if labels is not None:
                    meter.touch("cuts")
                    match,target,_=direct_lift(source.q,labels,role["new_edges"],cuts,order)
                    if target is not None:
                        checked(T,target,original["digest"],meter)
                joint=source.solve(plan,meter)
                row=dict(cuts=cuts,order=order,score=score,first_status=match,joint=joint)
                if target is not None:
                    row["first_target_labels"]=target
                result["guard"].append(row)
                if joint.get("reason","").startswith(("job_","native_")):
                    raise Limit(joint["reason"])
                if joint["status"]=="POSITIVE":
                    require(first["status"]!="SCOPED_NONFINDING","Contradictory nested fibers")
                    qlabels=joint["labels"]
                    checked(source.q,qlabels,role["q_digest"],meter)
                    target=widen(qlabels,plan["F"],plan["holes"])
                    checked(T,target,original["digest"],meter)
                    row["target_labels"]=target
                    row["factors"]=factors(T,target,role["deleted"],meter)
                elif match=="+" and joint["status"]=="SCOPED_NONFINDING":
                    raise ValueError("Checked source-compatible target contradicts joint nonfinding")
    except Limit as error:
        status,reason="INCOMPLETE",str(error)
        if not (out/"SELECTION.json").exists():
            put(out/"SELECTION.json",dict(geometry=g_raw,guard=c_raw,selected=selected,
                                          guard_selected=[[r[:3] for r in group] for group in selected_cuts]))
    if any(r["source_only"]["status"]=="INCOMPLETE" or any(
            g["joint"]["status"]=="INCOMPLETE" for g in r["guard"]) for r in results):
        status,reason="INCOMPLETE",reason or "placement_cap"
    return dict(status=status,reason=reason,dispositions=results,q_digest=role["q_digest"])
