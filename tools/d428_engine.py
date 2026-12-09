"""D428 source-only bank, structural insertion and matched role orchestration."""
from collections import Counter
from hashlib import sha256
import json
from d427_engine import Meter, Cap
from d428_inputs import assert_no_historical_overlap, r05_seeds
import d428_kernel as kernel
from lcl.verify import verify_certificate


def ensure(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def edge(a, b):
    return tuple(sorted((a, b)))


def spine(operand):
    core = operand["core"]
    adj = {name: [] for name in core["vertices"]}
    for a, b in core["edges"]:
        adj[a].append(b)
        adj[b].append(a)
    if len(adj) == 1:
        return list(adj)
    if any(len(links) > 2 for links in adj.values()):
        return None
    path = [min(name for name, links in adj.items() if len(links) == 1)]
    while True:
        options = [y for y in adj[path[-1]] if y not in path]
        if not options:
            return path
        path.append(options[0])


def host_groups(operand):
    groups = {v: [] for v in operand["core"]["vertices"]}
    for v, h in sorted(operand["token_hosts"].items()):
        groups[h].append(v)
    return groups


def sweep(operand, path, meter):
    graph = operand["original"]
    groups = host_groups(operand)
    meter.charge(40 * len(graph["vertices"]) ** 2)
    lo, hi, high = 1, len(graph["vertices"]) - 1, True
    f = {path[0]: 0}
    for i, host in enumerate(path):
        for name in groups[host] + path[i+1:i+2]:
            f[name] = hi if high else lo
            hi, lo = (hi-1,lo) if high else (hi,lo+1)
        high = not high
    return f


def source_bank(row, operand, meter):
    source_id = assert_no_historical_overlap(row, operand, "S")
    graph = operand["original"]
    names = sorted(graph["vertices"])
    cap = operand["max_seeds"]
    b = len(names) - 1
    groups = host_groups(operand)
    bank, signatures = [], set()
    measured = Counter()
    capped_anchors = []
    meter.charge(80 * (b+1)**2)

    def retain(labels, method, quota_meter, lineage=None):
        quota_meter.charge(80 * (b+1)**2)
        g = dict(labels)
        for siblings in groups.values():
            for v, x in zip(siblings, sorted(labels[v] for v in siblings)):
                g[v] = x
        key = tuple(g[v] for v in names)
        if key in signatures:
            measured["duplicate"] += 1
            return False
        ensure(verify_certificate(graph, g)["valid"], "Auxiliary source checker rejected exact map")
        scope = assert_no_historical_overlap(row, operand, "S", g)
        bank.append(dict(labels=g, digest=digest(g), method=method, scope=scope, lineage=lineage))
        signatures.add(key)
        return len(bank) >= cap

    try:
        for seed in r05_seeds(operand,meter.charge):
            if retain(seed["labels"],"R05_DOMAIN_TEMPLATE",meter,{k:v for k,v in seed.items() if k!="labels"}):
                return dict(status="SUPPLIED",maps=bank,scope=source_id,counts=dict(measured),**meter.report())
        p = spine(operand)
        if p:
            for ordered in (p, p[::-1]):
                if retain(sweep(operand, ordered, meter), "D290_MARKED_PATH", meter):
                    return dict(status="SUPPLIED", maps=bank, scope=source_id, counts=dict(measured), **meter.report())
    except Cap as exc:
        return dict(status="INCOMPLETE",maps=bank,scope=source_id,counts=dict(measured),
                    reason=str(exc),cursor="retained constructor bank",**meter.report())
    if b == 0:
        return dict(status="EXHAUSTED", maps=bank, scope=source_id, counts=dict(measured), **meter.report())

    index = {v: i for i, v in enumerate(names)}
    edges = sorted(edge(index[x], index[y]) for x,y in graph["edges"])
    adjacent = [[] for _ in names]
    group_at = {}
    for block in groups.values():
        for i, name in enumerate(block):
            group_at[index[name]] = (list(map(index.get,block[:i])),list(map(index.get,block[i+1:])))
    for u,v in edges:
        adjacent[u].append(v)
        adjacent[v].append(u)
    edges.sort(key=lambda item: (-(len(adjacent[item[0]])+len(adjacent[item[1]])),item))
    all_pay = (1 << (b+1)) - 2
    occupied, rank = [-1] * (b+1), [-1] * (b+1)
    anchors = [(a,z) for u,v in edges for a,z in ((u,v),(v,u))]
    # Give each actual maximum owner's two directions their own charged slice.
    # A slice cap leaves that anchor incomplete while preserving later exposure.
    slice_ops = max(1, (meter.op_limit - meter.ops)//len(anchors))
    slice_states = max(1, (meter.state_limit - meter.states)//len(anchors))
    for lower, upper in anchors:
        budget = meter.child(slice_ops, slice_states)
        anchor = (names[lower],names[upper])
        trace = []

        def check_order(w,x):
            predecessor, successor = group_at.get(w, ((),()))
            return all(rank[z]<0 or rank[z]<x for z in predecessor) and all(rank[z]<0 or rank[z]>x for z in successor)

        def visit(pay):
            d = (all_pay & ~pay).bit_length()-1
            budget.cursor = dict(anchor=anchor, owned=pay, difference=d, prefix=list(trace))
            budget.charge(48 + 4 * len(trace), 1)
            if d < 0:
                measured["complete"] += 1
                return retain(dict(zip(names,rank)), "SOURCE_ONLY_WEIGHT_DFS", budget)
            for x in range(b-d+1):
                y=x+d
                budget.charge(24)
                u,v=occupied[x],occupied[y]
                if u>=0 and v>=0:
                    continue
                if u>=0:
                    offer=((u,z) for z in adjacent[u])
                elif v>=0:
                    offer=((z,v) for z in adjacent[v])
                else:
                    offer=((a,z) for i,j in edges for a,z in ((i,j),(j,i)))
                for a,z in offer:
                    budget.cursor = dict(anchor=anchor, owned=pay, difference=d, prefix=list(trace), candidate=[x,y,names[a],names[z]])
                    budget.charge(48+8*(len(adjacent[a])+len(adjacent[z])+sum(len(k) for k in group_at.get(a, ()))+sum(len(k) for k in group_at.get(z, ()))))
                    if ((rank[a]>=0 and rank[a]!=x) or (rank[z]>=0 and rank[z]!=y) or
                            (u>=0 and u!=a) or (v>=0 and v!=z) or
                            not check_order(a,x) or not check_order(z,y)):
                        continue
                    new = [(w,r) for w,r in ((a,x),(z,y)) if rank[w]<0]
                    if not new:
                        continue
                    trace.append((d,x,names[a],names[z]))
                    for w,r in new:
                        rank[w]=r
                        occupied[r]=w
                    try:
                        new_pay=pay
                        clash=False
                        for w,r in new:
                            for k in adjacent[w]:
                                if rank[k]<0 or ((k,rank[k]) in new and k<w):
                                    continue
                                bit=1<<abs(r-rank[k])
                                if new_pay&bit:
                                    clash=True
                                    break
                                new_pay|=bit
                            if clash:
                                break
                        if not clash and visit(new_pay):
                            return True
                    finally:
                        for w,r in new:
                            rank[w]=occupied[r]=-1
                        trace.pop()
            return False

        try:
            budget.charge(32)
            measured["anchors"] += 1
            if not check_order(lower,0) or not check_order(upper,b):
                continue
            rank[lower],rank[upper]=0,b
            occupied[0],occupied[b]=lower,upper
            if visit(1<<b):
                return dict(status="SUPPLIED", maps=bank, scope=source_id, counts=dict(measured),
                            capped_anchors=capped_anchors, **meter.report())
        except Cap as exc:
            capped_anchors.append(dict(anchor=anchor,reason=str(exc),cursor=budget.cursor,**budget.report()))
            if str(exc)=="native interruption":
                break
        finally:
            rank[lower]=rank[upper]=occupied[0]=occupied[b]=-1
    return dict(status="INCOMPLETE" if capped_anchors else "EXHAUSTED", maps=bank, scope=source_id,
                counts=dict(measured),capped_anchors=capped_anchors,**meter.report())



def demands(operand):
    return [{h: n for h,n in layer.items() if n} for layer in operand["directions"]]


def instantiations(operand):
    count = len(operand["layers"])
    offer = [tuple([0]*count),tuple([1]*count),tuple(0 if i%2 else 2 for i in range(count))]
    return list(dict.fromkeys(offer))


def verify_symbolic(certificate, operand, meter):
    checked = []
    for params in instantiations(operand):
        meter.charge(50 * (len(operand["original"]["vertices"])+1)**2)
        want = {h: operand["constant"][h]+sum(t*d.get(h,0) for t,d in zip(params,demands(operand)))
                for h in operand["constant"]}
        leaves={h:[f"leaf:{h}:{i:02}" for i in range(1,q+1)] for h,q in want.items()}
        expected=dict(vertices=sorted(set(operand["core"]["vertices"])|{v for l in leaves.values() for v in l}),
                      edges=sorted([list(e) for e in operand["core"]["edges"]]+
                                   [list(edge(h,v)) for h,l in leaves.items() for v in l]))
        actual = kernel.materialize(certificate, params, meter.charge,
                                    actual_leaves=None if all(t==1 for t in params) else leaves)
        ensure(verify_certificate(expected, actual["labels"])["valid"], "Independent original-target materialization failed")
        ensure(set(map(tuple,actual["graph"]["edges"]))==set(map(tuple,expected["edges"])), "Incorrect physical incidence")
        checked.append(dict(parameters=params, graph=digest(actual["graph"]), labels=digest(actual["labels"])))
    return checked


def checked_candidate(operand, order, widths, old_edges=None, meter=None):
    graph = operand["original"]
    q = len(order)
    meter.charge(80*q*(len(operand["layers"])+1) + 256)
    ensure(set(order)==set(graph["vertices"]) and len(set(order))==q, "A child insertion changed actual names")
    label = {v:i for i,v in enumerate(order)}
    by_edge = {edge(u,v):abs(label[u]-label[v]) for u,v in graph["edges"]}
    if set(by_edge.values())!=set(range(1,q)):
        return None, "UNIT_POINT"
    weight_order = tuple(sorted(by_edge,key=by_edge.get))
    if old_edges is not None:
        old_set = set(old_edges)
        if tuple(e for e in weight_order if e in old_set)!=tuple(old_edges):
            return None, "OLD_EDGE_ORDER"
    result = kernel.check_affine(graph, operand["core"]["vertices"], operand["token_hosts"],
                                 order,weight_order,widths,operand["constant"],demands(operand),meter.charge)
    if not result["valid"]:
        return None, "AFFINE_COEFFICIENT"
    return dict(graph=graph,core=operand["core"]["vertices"],host_of=operand["token_hosts"],
                object_order=list(order),edge_order=weight_order,widths=widths,
                baseline=operand["constant"],directions=demands(operand),unit_labels=label,labels=label,
                checks=result), "POSITIVE"


def pullback(row,parent,child,meter):
    """Refine the exact old layout by the child-coordinate affine map at unit widths."""
    added = row["added"]
    mapping = child["parent_pullback"]["child_to_parent"]
    groups=host_groups(child)
    free={h:iter(v for v in siblings if v not in parent["widths"]) for h,siblings in groups.items()}
    named={}
    width={}
    meter.charge(96 * len(child["original"]["vertices"])**2)
    for v in parent["object_order"]:
        coeff=parent["widths"][v]
        const=coeff[0]+sum(child["a"][j]*coeff[i+1] for j,i in enumerate(mapping) if i is not None)
        slopes=[0 if i is None else child["p"][j]*coeff[i+1] for j,i in enumerate(mapping)]
        vectors=[[1]+[0]*len(mapping) for _ in range(const)]
        for j,a in enumerate(slopes):
            for _ in range(a):
                row_vector=[0]*(len(mapping)+1)
                row_vector[j+1]=1
                vectors.append(row_vector)
        h=child["token_hosts"].get(v)
        ensure(vectors and (h is not None or len(vectors)==1), "Refinement lost an actual old object")
        run=[v]+[next(free[h]) for _ in vectors[1:]]
        named[v]=run
        width.update(zip(run,vectors))
    old_order=[u for v in parent["object_order"] for u in named[v]]
    prior_index={v:i for i,v in enumerate(parent["object_order"])}
    old_edge_order=[]
    for u,v in parent["edge_order"]:
        z=u if u in child["token_hosts"] else v if v in child["token_hosts"] else None
        if z is None:
            old_edge_order.append(edge(u,v))
        else:
            h=child["token_hosts"][z]
            run=named[z] if prior_index[z]>prior_index[h] else reversed(named[z])
            old_edge_order.extend(edge(h,x) for x in run)
    rest=[v for v in child["original"]["vertices"] if v not in width]
    ensure(set(rest)=={added,*groups[added]}, "Pulled-back actual leaf populations changed")
    residual=[[1]+[0]*len(mapping) for _ in range(child["constant"][added])]
    for i,layer in enumerate(demands(child)):
        for _ in range(layer.get(added,0)):
            vec=[0]*(len(mapping)+1)
            vec[i+1]=1
            residual.append(vec)
    ensure(len(residual)==len(groups[added]),"New host quota mismatch")
    width[added]=[1]+[0]*len(mapping)
    width.update(zip(groups[added],residual))
    return old_order,old_edge_order,groups[added],width



def insertion(row,parent,child,meter):
    start_phase=dict(parent=digest({k:parent[k] for k in ("labels","object_order","edge_order","widths")}),sheet=child.get("sheet"))
    scope=assert_no_historical_overlap(row,child,"G",frame=start_phase)
    tried=Counter()
    trace=[]
    pending=None
    try:
        old, owed, leaves, widths = pullback(row,parent,child,meter)
        new=row["added"]
        host=row["attachment"]

        def try_order(order,kind):
            nonlocal pending
            pending=dict(order=list(order),kind=kind)
            result,status=checked_candidate(child,order,widths,owed,meter)
            tried[status]+=1
            if result:
                binding=assert_no_historical_overlap(row,child,"G",result["unit_labels"],start_phase)
                verification=verify_symbolic(result,child,meter)
                return dict(status="POSITIVE",mode=kind,certificate=result,verification=verification,scope=binding,
                            attempts=dict(tried),**meter.report())
            return None

        if host in (old[0],old[-1]):
            packed=leaves+old+[new] if host==old[0] else [new]+old+leaves
            direct=try_order(packed,"D283_EXTREME")
            if direct:
                return direct

        classes={}
        for v in leaves:
            classes.setdefault(tuple(widths[v]),[]).append(v)
        new_groups=[[new]]+[blk for _,blk in sorted(classes.items())]
        remaining=[0]*len(new_groups)
        skipped_extreme=packed if host in (old[0],old[-1]) else None
        total=len(old)+1+len(leaves)

        def visit(i):
            nonlocal pending
            pending=dict(prefix=list(trace),old_prefix=i,new_prefix=list(remaining),next_option=None)
            meter.charge(32+4*len(new_groups),1)
            if len(trace)==total:
                if trace==skipped_extreme:
                    return None
                return try_order(trace,"INTERLEAVING")
            if i<len(old):
                pending["next_option"]="old"
                meter.charge(16)
                trace.append(old[i])
                value=visit(i+1)
                trace.pop()
                if value:
                    return value
            for j,group in enumerate(new_groups):
                if remaining[j] < len(group):
                    pending=dict(prefix=list(trace),old_prefix=i,new_prefix=list(remaining),next_option=j)
                    meter.charge(24)
                    trace.append(group[remaining[j]])
                    remaining[j]+=1
                    value=visit(i)
                    remaining[j]-=1
                    trace.pop()
                    if value:
                        return value
            return None
        value=visit(0)
        if value:
            return value
        return dict(status="EXHAUSTED_INTERLEAVINGS",scope=scope,attempts=dict(tried),**meter.report())
    except Cap as ex:
        return dict(status="INCOMPLETE",reason=str(ex),cursor=pending,scope=scope,attempts=dict(tried),**meter.report())


def projection(row,child,certificate,meter):
    scope=assert_no_historical_overlap(row,child,"PROJECTION",certificate["labels"])
    try:
        removed={row["added"]} | {x for x,h in child["token_hosts"].items() if h==row["added"]}
        original=child["original"]
        order=[v for v in certificate["object_order"] if v not in removed]
        comparison=[tuple(e) for e in certificate["edge_order"] if not removed.intersection(e)]
        widths={v:w for v,w in certificate["widths"].items() if v not in removed}
        graph=dict(vertices=sorted(order),edges=[e for e in original["edges"] if not removed.intersection(e)])
        baseline={h:q for h,q in child["constant"].items() if h not in removed}
        need=[{h:q for h,q in item.items() if h not in removed} for item in demands(child)]
        core=[v for v in child["core"]["vertices"] if v not in removed]
        hosts={x:h for x,h in child["token_hosts"].items() if x not in removed}
        value=kernel.check_affine(graph,core,hosts,order,comparison,widths,baseline,need,meter.charge)
        return dict(status="POSITIVE" if value["valid"] else "FAILED_ROWS",result=value,scope=scope,
                    collapsed_layers=child["parent_pullback"],**meter.report())
    except Cap as ex:
        return dict(status="INCOMPLETE",reason=str(ex),scope=scope,**meter.report())


def seed_comparison(row,operand,seed,meter):
    progress={}
    scope={}
    try:
        for lane in ("P","N"):
            scope[lane]=assert_no_historical_overlap(row,operand,lane,seed["labels"])
        prepared=kernel.build(operand["original"],operand["core"]["vertices"],operand["token_hosts"],
                              seed["labels"],meter.charge)
        result=kernel.compare(prepared,operand["constant"],demands(operand),meter.charge,progress=progress)
        for lane in ("P","N"):
            cert=result.get(lane+"_certificate")
            if cert and (lane=="P" or result.get("N")!="INHERITED_P"):
                result[lane+"_verification"]=verify_symbolic(cert,operand,meter)
        return dict(seed=seed["digest"], result=result,scope=scope,**meter.report())
    except Cap as ex:
        # A certificate requires an executed check. Retain interrupted candidates separately.
        for lane in ("P","N"):
            if progress.get(lane) in (None,"PENDING","UNENTERED"):
                progress[lane]="INCOMPLETE"
            if progress.get(lane+"_certificate") and not progress.get(lane+"_verification"):
                if lane=="N" and progress.get("N")=="INHERITED_P" and progress.get("P_verification"):
                    continue
                progress[lane+"_unchecked_at_cap"]=progress.pop(lane+"_certificate")
                progress[lane]="INCOMPLETE"
        return dict(seed=seed["digest"],result=progress,reason=str(ex),scope=scope,**meter.report())



def choose_certificate(cell):
    result=cell["result"]
    if result.get("P")=="POSITIVE":
        return result["P_certificate"]
    if result.get("N")=="POSITIVE":
        return result["N_certificate"]
    return None


def run_role(row,meter,seal_source,seal_cell,fixture=None):
    fixtures=fixture or {}
    operands=[row["parent"],*row["children"]]
    child_sheets=len(row["children"])
    n=len(operands)
    source_ops=fixtures.get("bank_ops",100_000_000)
    seed_ops=fixtures.get("seed_ops",10_000_000)
    structural_ops=fixtures.get("structural_ops",20_000_000)
    banks=[]
    for i,op in enumerate(operands):
        piece=1 if i==0 else child_sheets
        budget=meter.child(source_ops//piece,2_000_000//piece)
        try:
            bank=source_bank(row,op,budget)
        except Cap as ex:
            bank=dict(status="INCOMPLETE",maps=[],reason=str(ex),**budget.report())
        banks.append(bank)
    ensure(sum(len(s["maps"]) for s in banks[:1])<=4 and sum(len(s["maps"]) for s in banks[1:])<=4,
           "Unsafe source bank numerical exposure")
    seal_source(banks)
    comparisons=[[] for _ in range(n)]
    for ordinal in range(4):
        for i,op in enumerate(operands):
            seeds=banks[i]["maps"]
            if ordinal<len(seeds):
                value=seed_comparison(row,op,seeds[ordinal],meter.child(seed_ops,500_000))
                comparisons[i].append(value)
                seal_cell("MATCHED",dict(operand=i,ordinal=ordinal,cell=value))
    parent_certificates = [v for i,r in enumerate(comparisons[0]) if (v:=choose_certificate(r)) is not None][:2]
    G, project = [], []
    structures=meter.child(structural_ops,1_000_000)
    projected = [(i,j,cert) for i in range(1,n) for j,cell in enumerate(comparisons[i])
                 if (cert:=choose_certificate(cell)) is not None]
    if projected:
        for i,j,cert in projected:
            check=projection(row,operands[i],cert,structures.child(max(1,structural_ops//(5*len(projected))),
                                                                   200_000//len(projected)))
            entry=dict(operand=i,ordinal=j, result=check)
            project.append(entry)
            seal_cell("PROJECTION",entry)
    pairs = [(i,j,old) for j,old in enumerate(parent_certificates) for i in range(1,n)]
    if pairs:
        allowance=max(1,(structural_ops-structures.ops)//len(pairs))
        state_allowance=(1_000_000-structures.states)//len(pairs)
        for i,j,old in pairs:
            value=insertion(row,old,operands[i],structures.child(allowance,state_allowance))
            entry=dict(operand=i,parent_certificate=j,result=value)
            G.append(entry)
            seal_cell("G",entry)
    return dict(key=row["key"],banks=banks,comparisons=comparisons,projection=project,G=G,
                G_unentered="NO_CHECKED_PARENT_CERTIFICATE" if not pairs else None,
                **meter.report())

