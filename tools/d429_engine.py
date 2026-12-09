"""D429 independent baseline banks and exact simultaneous color assembly."""
from collections import Counter
from hashlib import sha256
import json
from d427_engine import Meter, Cap
from d429_inputs import guard, known_certificate, prior_p
import d428_kernel as kernel
import d429_layers as layers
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
    source_id = guard(row,"S")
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
        scope = guard(row,"S",g)
        bank.append(dict(labels=g, digest=digest(g), method=method, scope=scope, lineage=lineage))
        signatures.add(key)
        return len(bank) >= cap

    try:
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



def selection_bank(row,meter):
    operand=dict(core=row["core"], original=row["base"], token_hosts=row["base_hosts"], max_seeds=4)
    return source_bank(row,operand,meter)


def vertex_plan(base,word,token,charge):
    old_names=sorted(base["labels"],key=base["labels"].get)
    gaps=[[] for _ in range(len(old_names)+1)]
    charge(24*(len(old_names)+len(word)+1)**2)
    for x in word:
        gaps[token[x]["gap"]].append(x)
    order=[]
    for rank,n in enumerate(old_names):
        order.extend(gaps[rank])
        order.append(n)
    order.extend(gaps[-1])
    return order


def derive_edge_order(base,word,token,colors,charge):
    """The full vertex order forces every color prefix in each tied edge gap."""
    order=vertex_plan(base,word,token,charge)
    positions={n:i for i,n in enumerate(order)}
    prefix=[dict.fromkeys(colors,0)]
    charge(32*(len(order)+1)*(len(colors)+1))
    for name in order:
        nxt=prefix[-1].copy()
        if name in token:
            nxt[token[name]["layer"]]+=1
        prefix.append(nxt)
    starts={}
    for x in word:
        starts.setdefault(token[x]["start"],[]).append(x)
    past=dict.fromkeys(colors,0)
    weights=[]
    for D,group in sorted(starts.items()):
        charge(48*(len(group)+1)*(len(colors)+1))
        records=[]
        for x in group:
            lo,hi=sorted((positions[x],positions[token[x]["host"]]))
            wanted=tuple(prefix[hi][c]-prefix[lo+1][c]-past[c] for c in colors)
            if min(wanted, default=0)<0:
                return None,dict(reason="FOREIGN_LOWER_START", token=x,start=D, wanted=wanted,colors=colors)
            records.append((sum(wanted),x,wanted))
        records.sort()
        running=dict.fromkeys(colors,0)
        for ix,(position,x,want) in enumerate(records):
            actual=tuple(running[c] for c in colors)
            if position!=ix or want!=actual:
                return None,dict(reason="COLOR_PREFIX", token=x, start=D, slot=ix, rank=position,
                                 wanted=want, actual=actual, colors=colors)
            weights.append(x)
            running[token[x]["layer"]]+=1
        for c in colors:
            past[c]+=running[c]
    return weights,None


def interleavings(left,right,tokens,meter,progress):
    """Merge the two fixed word projections in each independent label gap."""
    prefix=[]
    def visit(i,j):
        progress["merge"]=dict(old_prefix=i,new_prefix=j,vertex_prefix=list(prefix))
        meter.charge(28+len(prefix),1)
        if i==len(left) and j==len(right):
            yield tuple(prefix)
            return
        a=tokens[left[i]]["gap"] if i<len(left) else 1_000_000
        b=tokens[right[j]]["gap"] if j<len(right) else 1_000_000
        if a<=b:
            prefix.append(left[i])
            yield from visit(i+1,j)
            prefix.pop()
        if b<=a:
            prefix.append(right[j])
            yield from visit(i,j+1)
            prefix.pop()
    yield from visit(0,0)


def demands(row):
    return [{h:q for h,q in item.items() if q} for item in row["directions"]]


def joint(base,menus,meter):
    counts=Counter()
    adverse=[]
    progress={}
    if any(not a["programs"] and a["status"]=="EXHAUSTED" for a in menus):
        return dict(status="EXCLUDED_BY_COMPLETE_LOCAL",counts=dict(counts),**meter.report())
    if any(not a["programs"] for a in menus):
        return dict(status="UNENTERED_LOCAL_INCOMPLETE",counts=dict(counts),**meter.report())
    schedule=sorted(range(len(menus)),key=lambda i:(len(menus[i]["programs"]),i))
    chosen=[]
    found=None

    def visit(index,old_word,occupied,edge_word,exterior):
        nonlocal found
        progress["node"]=dict(index=index,selected=list(chosen))
        meter.charge(64+4*len(old_word),1)
        if index==len(schedule):
            found=dict(tokens=occupied,vertex_word=old_word,edge_word=edge_word,chosen=list(chosen))
            return True
        color=schedule[index]
        active=schedule[:index+1]
        for ordinal,program in enumerate(menus[color]["programs"]):
            progress["program"]=dict(layer=color,ordinal=ordinal)
            meter.charge(80+12*len(program["tokens"]))
            counts["program_visits"]+=1
            words=program["vertex_order"]
            info=occupied | {x["id"]:dict(x,layer=color) for x in program["tokens"]}
            active_exterior=exterior | {info[x]["gap"] for x in words if info[x]["gap"] in (0,base["m"]+1)}
            if len(active_exterior)>1:
                counts["OPPOSED_EXTERIOR"]+=1
                continue
            for vertex_word in interleavings(old_word,words,info,meter,progress):
                counts["interleavings"]+=1
                weight_word,fail=derive_edge_order(base,vertex_word,info,active,meter.charge)
                if fail:
                    counts[fail["reason"]]+=1
                    if len(adverse)<12:
                        adverse.append(dict(program=ordinal,layer=color,chosen=list(chosen),vertex_word=vertex_word,result=fail))
                    continue
                ensure(list(x for x in weight_word if info[x]["layer"]==color)==list(program["edge_order"]),
                       "Valid projection changed supplied local spectral order")
                ensure(list(x for x in weight_word if info[x]["layer"]!=color)==list(edge_word),
                       "Valid projection changed accumulated spectral order")
                chosen.append(dict(layer=color,ordinal=ordinal))
                if visit(index+1,vertex_word,info,weight_word,active_exterior):
                    return True
                chosen.pop()
        return False

    try:
        if visit(0,(),{},[],set()):
            return dict(status="POSITIVE",candidate=found,counts=dict(counts),adverse=adverse,**meter.report())
        complete=all(a["status"]=="EXHAUSTED" for a in menus)
        return dict(status="EXHAUSTED" if complete else "EXHAUSTED_RETAINED_MENUS",
                    counts=dict(counts),adverse=adverse,**meter.report())
    except Cap as ex:
        return dict(status="INCOMPLETE",reason=str(ex),cursor=progress,counts=dict(counts),adverse=adverse,**meter.report())



def certificate(row,base,proof,charge):
    token=proof["tokens"]
    colors=range(len(row["directions"]))
    order=vertex_plan(base,proof["vertex_word"],token,charge)
    charge(100*(len(order)+1)**2)
    supply={h:iter(sorted(v for v,u in row["token_hosts"].items() if u==h and v not in row["base_hosts"]))
            for h in row["core"]["vertices"]}
    rename={x:next(supply[token[x]["host"]]) for x in proof["vertex_word"]}
    names=[rename.get(v,v) for v in order]
    widths={v:[1]+[0]*len(colors) for v in base["labels"]}
    for ident,v in rename.items():
        widths[v]=[0]+[int(i==token[ident]["layer"]) for i in colors]
    new_edge={}
    for x in proof["edge_word"]:
        new_edge.setdefault(token[x]["start"],[]).append(edge(token[x]["host"],rename[x]))
    spectral=[]
    for e in base["edge_order"]:
        u,v,_,_,d=e
        spectral.extend(new_edge.get(d,[]))
        spectral.append(edge(u,v))
    spectral.extend(new_edge.get(base["m"]+1,[]))
    graph=row["original"]
    core=row["core"]["vertices"]
    result=kernel.check_affine(graph,core,row["token_hosts"],names,spectral,widths,
                               row["constant"],demands(row),charge)
    ensure(result["valid"],"Certificate failed independent full-width rows")
    aux_labels={v:i for i,v in enumerate(names)}
    ensure(verify_certificate(graph,aux_labels)["valid"],"Actual auxiliary checker rejected exact affine unit point")
    return dict(graph=graph,core=core,host_of=row["token_hosts"],labels=aux_labels,object_order=names,
                edge_order=spectral,widths=widths,baseline=row["constant"],directions=demands(row),
                checks=result,token_layers={v:token[x]["layer"] for x,v in rename.items()})


def verify_materializations(row,cert,base_labels,meter):
    count=len(row["directions"])
    controls=list(dict.fromkeys([tuple(0 for _ in range(count)),tuple(1 for _ in range(count)),
                                  tuple(2 if j%2==0 else 0 for j in range(count))]))
    verified=[]
    for prm in controls:
        meter.charge(500*(len(cert["labels"])+1)**2)
        actual=kernel.materialize(cert,prm,meter.charge)
        old=set(row["base"]["vertices"])
        if not any(prm):
            ensure(actual["labels"]==base_labels,"Constant projection changed literal supplied baseline")
            expected=row["base"]
        elif all(t==1 for t in prm):
            ensure(actual["labels"]==cert["labels"],"Unit projection changed actual named map")
            expected=row["original"]
        else:
            core=row["core"]
            pendants={}
            for ordinal,slot in enumerate(cert["object_order"]):
                if slot not in row["token_hosts"]:
                    continue
                w=cert["widths"][slot]
                size=w[0]+sum(a*t for a,t in zip(w[1:],prm))
                fresh=[] if size==0 else [slot]+[f"@D428:{ordinal}:{j}" for j in range(1,size)]
                for v in fresh:
                    ensure(v not in pendants,"Mixed reconstruction duplicated a physical leaf")
                    pendants[v]=row["token_hosts"][slot]
            expected=dict(vertices=sorted(set(core["vertices"])|set(pendants)),
                          edges=sorted([edge(u,v) for u,v in core["edges"]]+[edge(h,v) for v,h in pendants.items()]))
            ensure(old<=set(actual["labels"]),"Mixed reconstruction changed a supplied baseline name")
        ensure(set(map(tuple,actual["graph"]["edges"]))==set(map(tuple,expected["edges"])),
               "Materialization misassigned literal physical owner")
        ensure(verify_certificate(expected,actual["labels"])["valid"],"Independent original-target checker rejected materialization")
        verified.append(dict(parameters=prm,graph=digest(expected),labels=digest(actual["labels"])))
    return verified


def exact_p(row,cert,meter):
    meter.charge(40*(len(cert["labels"])+1)**2)
    scope=guard(row,"P",cert["labels"])
    known=prior_p(row,cert["labels"])
    if known is not None:
        return dict(result=known,scope=scope,provenance="EXACT_D428")
    model=kernel.build(row["original"],row["core"]["vertices"],row["token_hosts"],cert["labels"],meter.charge)
    const,need=kernel._domain(model["core"],row["constant"],demands(row))
    pairs,profile=kernel._pure(model,need,meter.charge)
    return dict(result=dict(status="POSITIVE" if pairs is not None else "EXHAUSTED",profile=profile),
                scope=scope,provenance="NEW_EXACT_P")


def base_comparison(row,seed,prepared_local,prepared_joint,extra,fixture=None):
    fixtures=fixture or {}
    local_cursor=[]
    allocations=len(row["layers"])
    try:
        baseline=layers.prepare(row["base"],seed["labels"],prepared_local.charge)
    except Cap as ex:
        return dict(seed=seed["digest"], local=[],joint=dict(status="UNENTERED_BASE_PREPARATION",reason=str(ex)),
                    local_account=prepared_local.report(),joint_account=prepared_joint.report())
    room=(prepared_local.op_limit-prepared_local.ops)//max(1,allocations)
    per=prepared_local.state_limit//max(1,allocations)
    for j,need in enumerate(demands(row)):
        scope=guard(row,"LOCAL",seed["labels"],dict(layer=j))
        meter=prepared_local.child(room,per)
        answer=layers.local_programs(baseline,need,j,meter.charge,cap_type=Cap,
                                     limit=fixtures.get("local_programs",24),progress={})
        local_cursor.append(dict(answer,scope=scope,**meter.report()))
    reserved=min(2_000_000,prepared_joint.op_limit//4)
    pack=joint(baseline,local_cursor,prepared_joint.child(prepared_joint.op_limit-reserved,prepared_joint.state_limit))
    if pack["status"]=="POSITIVE":
        try:
            found=certificate(row,baseline,pack["candidate"],prepared_joint.charge)
            check=verify_materializations(row,found,seed["labels"],prepared_joint)
            pack.update(certificate=found,materializations=check,scope=guard(row,"JOINT",seed["labels"],
                        dict(auxiliary=digest(found["labels"]),local_choices=pack["candidate"]["chosen"])))
        except Cap as ex:
            pack.update(status="INCOMPLETE_VALIDATION", reason=str(ex))
        if pack["status"]=="POSITIVE":
            try:
                pack["comparison_P"]=exact_p(row,pack["certificate"],prepared_joint)
            except Cap as ex:
                pack["comparison_P"]=dict(status="INCOMPLETE",reason=str(ex))
            try:
                extra.charge(48*(len(found["labels"])+1)**2)
                extremes=[name for name in (found["object_order"][0],found["object_order"][-1])
                          if name in row["core"]["vertices"]]
                offered=[name for name in extremes if name in (row["spine"][0],row["spine"][-1])]
                pack["structural"]=dict(marked_extremes=extremes,spine_endpoint_frontiers=offered,
                                      opposing_exterior_gap=any(a["gap"] in (0,baseline["m"]+1)
                                                               for a in pack["candidate"]["tokens"].values()))
            except Cap:
                pack["structural"]=dict(status="UNENTERED_STRUCTURAL_CAP")
    return dict(seed=seed["digest"],local=local_cursor,joint=pack,
                local_account=prepared_local.report(),joint_account=prepared_joint.report())



def run_role(row,meter,seal_source,seal_cell,fixture=None):
    controls=fixture or {}
    gen=meter.child(controls.get("bank_ops",100_000_000),2_000_000)
    extra=meter.child(controls.get("extra_ops",50_000_000),1_000_000)
    scope=guard(row,"S")
    known=known_certificate(row,extra.charge)
    if known:
        affine=known["certificate"]
        value=kernel.check_affine(row["original"],row["core"]["vertices"],row["token_hosts"],
                                  affine["object_order"],affine["edge_order"],affine["widths"],
                                  row["constant"],demands(row),extra.charge)
        ensure(value["valid"],"Accepted supplier's exact affine transport failed")
        check=verify_materializations(row,affine,known["base_labels"],extra)
        card=dict(status="KNOWN_WHOLE_SHEET",maps=[],scope=scope,ops=0,states=0)
        seal_source(card)
        result=dict(known,materializations=check,structural="RETAINED_SUPPLIER",**extra.report())
        seal_cell("INHERITED",result)
        return dict(key=row["key"],bank=card,known=result,comparisons=[],support_state="KNOWN_WHOLE_SHEET",**meter.report())
    try:
        bank=selection_bank(row,gen)
    except Cap as ex:
        bank=dict(status="INCOMPLETE",maps=[],reason=str(ex),scope=scope,**gen.report())
    seal_source(bank)
    result=[]
    for seed in bank["maps"]:
        local=meter.child(controls.get("local_ops",100_000_000),2_000_000)
        joint_meter=meter.child(controls.get("joint_ops",100_000_000),2_000_000)
        value=base_comparison(row,seed,local,joint_meter,extra,controls)
        result.append(value)
        seal_cell("BASE",value)
    return dict(key=row["key"],bank=bank,comparisons=result,known=None,extra=extra.report(),
                support_state="ENTERED" if result else "UNENTERED_BASE_EMPTY",**meter.report())

