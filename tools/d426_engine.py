"""Exact named rank and spectral integration on a sealed source."""
from collections import deque
from itertools import combinations_with_replacement, permutations, product

from d424_engine import Cap, Meter as PriorMeter
from d426_inputs import base_graph, require
from lcl.verify import verify_certificate

ASSIGN_OPS, ASSIGN_STATES = 1_000_000, 200_000
SOURCE_OPS, SOURCE_STATES = 100_000_000, 10_000_000
GEN_OPS, GEN_STATES = 50_000_000, 2_000_000


class Meter(PriorMeter):
    def __init__(self, stop, ops, states):
        super().__init__(stop, ops)
        self.limit_states = states

    def state(self):
        if self.events["states"] >= self.limit_states:
            raise Cap("visited states")
        self.events["states"] += 1


class AssignmentCap(Exception):
    """The local assignment ended before exhaustion."""


class AssignmentMeter:
    def __init__(self, source):
        self.source = source
        self.start = source.count
        self.states = 0

    def tick(self, n):
        if self.source.count-self.start+n > ASSIGN_OPS:
            raise AssignmentCap("assignment transitions")
        self.source.tick(n)

    def state(self):
        if self.states >= ASSIGN_STATES:
            raise AssignmentCap("assignment states")
        self.source.state()
        self.states += 1


def rooted(adjacency, root):
    order = [(root,-1,-1)]
    for v,p,_ in order:
        order.extend((u,v,e) for u,e in adjacency[v] if u!=p)
    return order


def bits(mask):
    while mask:
        lowest = mask & -mask
        yield lowest.bit_length()-1
        mask ^= lowest


def edge_model(row,labels,meter):
    names=row["original"]["vertices"]
    n=len(names)
    meter.tick(40*n*n)
    ids={v:i for i,v in enumerate(names)}
    edges=[(ids[u],ids[v]) for u,v in row["original"]["edges"]]
    lookup={frozenset(edge):e for e,edge in enumerate(row["original"]["edges"])}
    restored=[lookup[frozenset(edge)] for edge in row["restored"]]
    d=[None if e in restored else abs(labels[u]-labels[v]) for e,(u,v) in enumerate(row["original"]["edges"])]
    adj=[[] for _ in names]
    for e,(u,v) in enumerate(edges):
        adj[u].append((v,e))
        adj[v].append((u,e))
    require(len(restored)==len(row["deleted"]) and sorted(x for x in d if x is not None)==list(range(1,len(labels))),
            "Incorrect literal old/restored edge partition")
    signs=[0 if i in restored else (1 if labels[names[v]]>labels[names[u]] else -1)
           for i,(u,v) in enumerate(edges)]
    return dict(names=names,ids=ids,edges=edges,adj=adj,old=d,restored=restored,old_orient=signs,
                arbitrary=rooted(adj,ids[min(labels)]))


def rank_menu(row):
    k=len(row["deleted"])
    return ((cuts,order) for cuts in combinations_with_replacement(range(len(row["Q"]["vertices"])+1),k)
            for order in permutations(row["deleted"]))


def spectral_menu(model):
    k=len(model["restored"])
    b=len(model["edges"])-k
    for cuts in combinations_with_replacement(range(1,b+2),k):
        for assignment in permutations(model["restored"]):
            yield cuts,assignment


def weights_for(model,cuts,assignment):
    w=[0 if d is None else d+sum(c<=d for c in cuts) for d in model["old"]]
    for i,(c,e) in enumerate(zip(cuts,assignment)):
        w[e]=c+i
    return w


def anchor(model,w,meter):
    """Sound parity and largest-owner tests at the canonical max endpoint."""
    m=len(w)
    meter.tick(28*(m+1))
    owner=w.index(m)
    r,z=sorted(model["edges"][owner])
    order=rooted(model["adj"],r)
    par=[0]*(m+1)
    for v,p,e in order[1:]:
        par[v]=par[p]^(w[e]&1)
    if sum(par)!=(m+1)//2:
        return "PARITY",r,z,order,par
    if m>1 and not ({r,z}&set(model["edges"][w.index(m-1)])):
        return "MAX_DISJOINT",r,z,order,par
    return None,r,z,order,par


def fixed_integration(model,w,released):
    plan=model["arbitrary"]
    signs=model["old_orient"].copy()
    for e,sign in zip(model["restored"],released):
        signs[e]=sign
    labels=[0]*len(plan)
    for v,p,e in plan[1:]:
        forward=model["edges"][e]==(p,v)
        labels[v]=labels[p]+w[e]*(signs[e] if forward else -signs[e])
    lo=min(labels)
    if max(labels)-lo!=len(w) or len(set(labels))!=len(labels):
        return None
    return [x-lo for x in labels]


def leaf_finish(leaves,candidates,positions,meter):
    """Exact degree-two leaf/slot matching, with no search tree."""
    order=list(bits(positions))
    meter.tick(36*len(order)+32)
    adjacent={i:set() for i in order}
    pending={}
    for v,possible in zip(leaves,candidates):
        if not possible:
            return None
        options=tuple(bits(possible))
        pending[v]=options
        for x in options:
            adjacent[x].add(v)
    queue=deque(x for x in order if len(adjacent[x])<=1)
    result={}
    while adjacent:
        if queue:
            x=queue.popleft()
            if x not in adjacent:
                continue
            if not adjacent[x]:
                return None
        else:
            x=next(iter(adjacent))
        v=min(adjacent.pop(x))
        result[v]=x
        for other in pending.pop(v):
            if other in adjacent:
                adjacent[other].discard(v)
                if len(adjacent[other])<=1:
                    queue.append(other)
    return result


def signed_release(model,w,anchored,meter):
    """Canonical maximum anchor, core sign search, exact pendant finish."""
    fail,r,z,order,par=anchored
    if fail:
        return fail,None
    n=len(order)
    m=n-1
    meter.tick(40*n*n)
    all_bits=(1<<n)-1
    even=sum(1<<x for x in range(0,n,2))
    possible=[all_bits^even if p else even for p in par]
    possible[r],possible[z]=1,1<<m
    for v,p,e in reversed(order[1:]):
        possible[p]&=(possible[v]<<w[e])|(possible[v]>>w[e])
    if any(not x for x in possible):
        return "RANGE",None
    core=[(v,p,e) for v,p,e in order if v not in (r,z) and len(model["adj"][v])>1]
    leaves=[(v,p,e) for v,p,e in order if v not in (r,z) and len(model["adj"][v])==1]
    leaf_names=[v for v,_,_ in leaves]
    ranks=[-1]*n
    ranks[r],ranks[z]=0,m

    def options(v,p,e,used):
        old=ranks[p]
        a,b=old-w[e],old+w[e]
        candidates=(1<<a if a>=0 else 0)|(1<<b if b<=m else 0)
        return candidates&possible[v]&~used

    def visit(remaining,used):
        meter.tick(28*n+24)
        meter.state()
        available=[(v,p,e,options(v,p,e,used)) for v,p,e in remaining if ranks[p]>=0]
        if any(not x[-1] for x in available):
            return None
        for v,p,e in leaves:
            if ranks[p]>=0 and not options(v,p,e,used):
                return None
        if not remaining:
            leaf_ranks=leaf_finish(leaf_names,[options(v,p,e,used) for v,p,e in leaves],all_bits^used,meter)
            if leaf_ranks is None:
                return None
            ans=ranks.copy()
            for v,x in leaf_ranks.items():
                ans[v]=x
            return ans
        require(available,"Anchored actual core parent order violated")
        v,p,e,choices=min(available,key=lambda x:(x[-1].bit_count(),-len(model["adj"][x[0]]),x[0]))
        rest=[item for item in remaining if item[0]!=v]
        for rank in bits(choices):
            meter.tick(14)
            ranks[v]=rank
            result=visit(rest,used|(1<<rank))
            if result is not None:
                return result
            ranks[v]=-1
        return None

    answer=visit(core,1|(1<<m))
    return ("POSITIVE",answer) if answer is not None else ("EXHAUSTED",None)

def literal_rank(labels,cuts,order):
    return {v:x+sum(c<=x for c in cuts) for v,x in labels.items()} | {v:c+i for i,(v,c) in enumerate(zip(order,cuts))}


def target_certificate(row,model,labels,array,meter):
    n=len(array)
    meter.tick(46*n*n)
    target=dict(zip(model["names"],array))
    require(verify_certificate(row["original"],target)["valid"],"Unchanged original verifier rejects a candidate")
    seq=[target[v] for v in sorted(labels,key=labels.__getitem__)]
    flips=[i for i,(u,v) in enumerate(model["edges"])
           if model["old"][i] is not None and (array[v]>array[u])!=(model["old_orient"][i]>0)]
    weights=[abs(array[u]-array[v]) for u,v in model["edges"]]
    owner=weights.index(n-1)
    newweights=[weights[i] for i in model["restored"]]
    proper=[]
    if len(row["deleted"])==2:
        for gone in row["deleted"]:
            kept=set(target)-{gone}
            graph=base_graph(kept,[e for e in row["original"]["edges"] if gone not in e])
            reduced={v:target[v]-(target[v]>target[gone]) for v in kept}
            proper.append(verify_certificate(graph,reduced)["valid"])
    old_order=sum(x>y for i,x in enumerate(seq) for y in seq[i+1:])
    old_weighted=sorted((d,w) for d,w in zip(model["old"],weights) if d is not None)
    return dict(labels=target,flips=flips,complement_flip_count=len(labels)-1-len(flips),rank_inversions=old_order,
                edge_maximum=owner,maximum_old_alignment=None if model["old"][owner] is None else owner not in flips,
                old_weight_inversions=[x[0] for x,y in zip(old_weighted,old_weighted[1:]) if x[1]>y[1]],
                restored_weights=newweights,proper=proper)


def compare(row,source,meter):
    labels=source["labels"]
    prior=source.get("prior_R")
    record=dict(digest=source["digest"],R="UNENTERED",W0="UNENTERED",W1="UNENTERED",
                witnesses={"R":[],"W0":[],"W1":[]},w1_caps=[],w1_charges=[],R_prior=None)
    status={"R":[],"W0":[],"W1":[]}
    r_count=w_count=0
    stage="R"
    cursor=None
    try:
        model=edge_model(row,labels,meter)
        n=len(model["names"])
        if prior:
            meter.tick(80*len(prior["status"])+64)
            prefix=prior["status"]
            require(len(prefix)==prior["checked"] and set(prefix)<={"+","-"},"Bad exact prior rank prefix")
            status["R"].extend(prefix)
            record["R_prior"]={k:v for k,v in prior.items() if k not in ("positive","status")}
            if prior["positive"] is not None:
                positive=prior["positive"]
                literal=literal_rank(labels,positive["cuts"],positive["hole_names"])
                require(literal==positive["target"],"Retained rank witness changed its actual insertion")
                check=target_certificate(row,model,labels,[literal[v] for v in model["names"]],meter)
                record["witnesses"]["R"].append(check|dict(cuts=positive["cuts"],order=positive["hole_names"],
                                                           ordinal=prefix.index("+")+1,prior=True))
        for r_count,(cuts,order) in enumerate(rank_menu(row),1):
            if r_count<=len(status["R"]):
                continue
            cursor=dict(ordinal=r_count,cuts=cuts,order=order,entered=False)
            meter.tick(22*n+24)
            meter.state()
            cursor["entered"]=True
            meter.events["R_cells"]+=1
            f=literal_rank(labels,cuts,order)
            payments={abs(f[u]-f[v]) for u,v in row["original"]["edges"]}
            passed=payments==set(range(1,n))
            if passed:
                check=target_certificate(row,model,labels,[f[v] for v in model["names"]],meter)
                record["witnesses"]["R"].append(check|dict(cuts=cuts,order=order,ordinal=r_count))
            status["R"].append("+" if passed else "-")
        record["R"]="POSITIVE" if record["witnesses"]["R"] else "EXHAUSTED"
        record["R_menu"]=r_count

        stage="W0"
        for w_count,(cuts,assignment) in enumerate(spectral_menu(model),1):
            cursor=dict(ordinal=w_count,cuts=cuts,assignment=assignment,entered=False,trial=0)
            meter.tick(20*n)
            meter.events["W0_cells"]+=1
            cursor["entered"]=True
            w=weights_for(model,cuts,assignment)
            fail,r,_,_,par=anchor(model,w,meter)
            if fail:
                status["W0"].append("P" if fail=="PARITY" else "M")
                continue
            success=0
            for i,sgn in enumerate(product((-1,1),repeat=len(cuts))):
                cursor["trial"]=i+1
                cursor["trial_entered"]=False
                meter.tick(18*n+24)
                meter.state()
                meter.events["W0_trials"]+=1
                cursor["trial_entered"]=True
                answer=fixed_integration(model,w,sgn)
                if answer is None:
                    continue
                success|=1<<i
                check=target_certificate(row,model,labels,answer,meter)
                require(not check["flips"] and [abs(answer[u]-answer[v]) for u,v in model["edges"]]==w,
                        "W0 changed an actual old direction or prescribed weight")
                record["witnesses"]["W0"].append(check|dict(ordinal=w_count,cuts=cuts,assignment=assignment,
                            weights=w,signs=sgn,anchor=r,parity=par))
            status["W0"].append(format(success,"x"))
        record["W0"]="POSITIVE" if record["witnesses"]["W0"] else "EXHAUSTED"
        record["W_menu"]=w_count
        if record["witnesses"]["W0"]:
            record["W1"]="INHERITED_W0"
        else:
            stage="W1"
            for ordinal,(cuts,assignment) in enumerate(spectral_menu(model),1):
                cursor=dict(ordinal=ordinal,cuts=cuts,assignment=assignment,entered=False)
                local=AssignmentMeter(meter)
                try:
                    local.tick(20*n)
                    meter.events["W1_cells"]+=1
                    cursor["entered"]=True
                    w=weights_for(model,cuts,assignment)
                    anchored=anchor(model,w,local)
                    disposition,answer=signed_release(model,w,anchored,local)
                    if answer is not None:
                        check=target_certificate(row,model,labels,answer,local)
                        require([abs(answer[u]-answer[v]) for u,v in model["edges"]]==w,
                                "W1 changed the literal prescribed owner array")
                        record["witnesses"]["W1"].append(check|dict(ordinal=ordinal,cuts=cuts,assignment=assignment,
                                    weights=w,anchor=anchored[1],parity=anchored[4]))
                    status["W1"].append(dict(POSITIVE="+",EXHAUSTED="-",PARITY="P",MAX_DISJOINT="M",RANGE="G")[disposition])
                except AssignmentCap as exc:
                    record["w1_caps"].append(cursor|dict(reason=str(exc),ops=meter.count-local.start,states=local.states))
                    status["W1"].append("?")
                record["w1_charges"].append([meter.count-local.start,local.states])
            if record["w1_caps"]:
                record["W1"]="POSITIVE_INCOMPLETE" if record["witnesses"]["W1"] else "INCOMPLETE"
            else:
                record["W1"]="POSITIVE" if record["witnesses"]["W1"] else "EXHAUSTED"
        if record["R"]=="POSITIVE":
            ordered=[x for x in record["witnesses"]["R"] if not x["old_weight_inversions"]]
            require(not ordered or record["W0"]=="POSITIVE","A valid old-order rank lift was absent from W0")
    except Cap as exc:
        record[stage]="POSITIVE_INCOMPLETE" if record["witnesses"][stage] else "INCOMPLETE"
        record["cap"]=dict(stage=stage,reason=str(exc),cursor=cursor)
        if stage=="W1" and cursor and cursor["entered"]:
            record["cap"]["assignment_spent"]=[meter.count-local.start,local.states]
    record["tapes"]={k:"".join(v) for k,v in status.items()}
    record["ops"]=meter.count
    record["counts"]=dict(meter.events)
    return record
