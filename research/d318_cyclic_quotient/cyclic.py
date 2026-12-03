"""Literal paired-complement placement and exact modular inverse."""


def fold(s,c):
    return min(s,c-s)


def components(row,operand,g,budget):
    nodes = row["original"]["vertices"]
    phase = operand["phase"]
    budget.charge(110*len(nodes)**2)
    base = {v:g[operand["psi"][v]] for v in nodes}
    adj = {v:[] for v in nodes}
    for u,v in row["original"]["edges"]:
        if phase[u]==phase[v]:
            adj[u].append(v)
            adj[v].append(u)
    seen = set()
    result = []
    for root in sorted(nodes):
        if root in seen:
            continue
        group = [root]
        seen.add(root)
        for u in group:
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    group.append(v)
        names = sorted(group)
        edges = [(u,v,abs(base[u]-base[v])) for u in names for v in adj[u] if u<v]
        result.append(dict(names=names,edges=edges,lane=phase[root]))
    result.sort(key=lambda item:(-len(item["names"]),item["names"][0]))
    return base,result


def is_literal(names,base,slots):
    return any(len({slots[v]-sign*base[v] for v in names})==1 for sign in (1,-1))


def signature(n,sign,b,a,u,v):
    """Wrap relative to the oriented residues, then relative to the base d."""
    d = abs(a[v]-a[u])
    if 2*d == n:
        return False
    lo,hi = sorted(((sign*a[u])%n,(sign*a[v])%n))
    cut = (-b)%n
    return (hi-lo != d) ^ (lo<cut<=hi)


def options(n,eps,block,base,menu,report,budget):
    names = block["names"]
    lane = block["lane"]
    stop = n-eps*lane
    seen = set()
    valid = []
    for sign in (1,-1):
        for shift in range(n):
            budget.where.update(stage="component option",names=names,sign=sign,shift=shift)
            budget.charge(16+11*len(names),"trials")
            values = tuple((sign*base[u]+shift)%n for u in names)
            if values in seen:
                report["deduplicated"] += 1
                continue
            seen.add(values)
            if any(v>=stop for v in values):
                report["short_overflow"] += 1
                continue
            slots = dict(zip(names,values,strict=True))
            literal = is_literal(names,base,slots)
            if menu=="I" and not literal:
                continue
            swaps = {d:abs(slots[u]-slots[v])!=d for u,v,d in block["edges"] if 2*d!=n}
            if any(n-d in swaps and swaps[n-d]!=flip for d,flip in swaps.items()):
                report["paired_rejections"] += 1
                continue
            budget.charge(12+len(values),"generated")
            valid.append((dict(sign=sign,shift=shift,slots=slots,literal=literal),set(values),swaps))
    return valid


def draw(row,operand,g,menu,report,budget):
    n = len(g)
    eps = len(row["original"]["vertices"])%2
    base,blocks = components(row,operand,g,budget)
    report["component_names"] = [b["names"] for b in blocks]
    choices = []
    for block in blocks:
        budget.where = dict(stage="option roster",component=block["names"])
        choices.append(options(n,eps,block,base,menu,report,budget))
    placements = []
    swaps = {}

    def visit(i,lanes,extra):
        budget.where = dict(stage="packing node",prefix=[(p["sign"],p["shift"]) for p in placements])
        budget.charge(9+5*i,"expanded")
        if i==len(choices):
            if menu=="R" and not extra:
                report["excluded_I"] += 1
                return
            budget.charge(27+9*len(base),"trials")
            canvas = {u:h for p in placements for u,h in p["slots"].items()}
            report["even_geometries"] += 1
            yield dict(maps=[p.copy() for p in placements],indices=canvas,
                       exchanges=sorted(d for d,x in swaps.items() if x))
            return
        lane = blocks[i]["lane"]
        for option,occupied,change in choices[i]:
            budget.where = dict(stage="packing trial",prefix=[(p["sign"],p["shift"]) for p in placements],
                                next=(i,option["sign"],option["shift"]))
            budget.charge(16+7*len(occupied)+5*len(change),"trials")
            if lanes[lane]&occupied:
                report["occupancy_rejections"] += 1
                continue
            if any(n-d in swaps and swaps[n-d]!=x for d,x in change.items()):
                report["paired_rejections"] += 1
                continue
            budget.charge(9+len(change),"generated")
            next_lanes = list(lanes)
            next_lanes[lane] = lanes[lane]|occupied
            swaps.update(change)
            placements.append(option)
            yield from visit(i+1,next_lanes,extra or not option["literal"])
            placements.pop()
            for d in change:
                del swaps[d]
    budget.charge(8,"generated")
    yield from visit(0,[set(),set()],False)


def odd_receipt(row,operand,g,placement,budget):
    eps = len(row["original"]["vertices"])%2
    c = 2*(len(g)-eps)-1
    slots = placement["indices"]
    phase = operand["phase"]
    budget.charge(42*len(slots))
    labels = {v:(c-2*x if phase[v] else 2*x) for v,x in slots.items()}
    cross = [(u,v,slots[u]+slots[v],fold(slots[u]+slots[v],c))
             for u,v in row["original"]["edges"] if phase[u]!=phase[v]]
    return cross,labels


def inverse(n,phases,oriented,edges):
    """Enumerate the finite modular anchors, leaving literal sums for the caller."""
    if not phases or len(edges)!=len(phases)-1 or len(oriented)!=len(phases):
        raise ValueError("actual component input is not a tree")
    p = {0:0}
    adj = [[] for _ in phases]
    for i,j,u,v,s in edges:
        if (not 0<=i<len(phases) or not 0<=j<len(phases) or phases[i]==phases[j]
                or u not in oriented[i] or v not in oriented[j]):
            raise ValueError("invalid literal cross port")
        d = s-oriented[i][u]-oriented[j][v]
        adj[i].append((j,d))
        adj[j].append((i,d))
    queue = [0]
    for i in queue:
        for j,d in adj[i]:
            if j not in p:
                p[j] = (d-p[i])%n
                queue.append(j)
    if len(queue)!=len(phases):
        raise ValueError("actual component tree disconnected")
    return [tuple((p[i]+(z if phases[i]==phases[0] else -z))%n for i in range(len(phases)))
            for z in range(n)]
