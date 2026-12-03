"""Exact edge-local modular integration and strict pivot packing."""


def layout(record,budget):
    graph = record["row"]["original"]
    base = record["base"]
    phase = record["operand"]["phase"]
    n = len(record["g"])
    budget.charge(65*len(base)**2)
    adj = {v:set() for v in graph["vertices"]}
    for u,v in graph["edges"]:
        if phase[u]==phase[v]:
            adj[u].add(v)
            adj[v].add(u)
    seen = set()
    blocks = []
    for root in sorted(adj):
        if root in seen:
            continue
        tree = [root]
        seen.add(root)
        edges = []
        for u in tree:
            for v in sorted(adj[u]-seen):
                seen.add(v)
                tree.append(v)
                edges.append((u,v,(base[v]-base[u])%n,abs(base[v]-base[u])))
        blocks.append(dict(root=root,names=tree,edges=edges,lane=phase[root]))
    return sorted(blocks,key=lambda b:(-len(b["names"]),b["root"]))


def modular_inverse(n,phases,offsets,edges):
    """Exact inverse modulo n. The caller checks literal sums and occupied sets."""
    if not phases or len(phases)!=len(offsets) or len(edges)!=len(phases)-1:
        raise ValueError("actual component tree size")
    adj = [[] for _ in phases]
    for i,j,u,v,s in edges:
        if (not 0<=i<len(phases) or not 0<=j<len(phases) or phases[i]==phases[j]
                or u not in offsets[i] or v not in offsets[j]):
            raise ValueError("actual quotient cross ports")
        rhs = s-offsets[i][u]-offsets[j][v]
        adj[i].append((j,rhs))
        adj[j].append((i,rhs))
    p = {0:0}
    queue = [0]
    for i in queue:
        for j,rhs in adj[i]:
            if j not in p:
                p[j] = (rhs-p[i])%n
                queue.append(j)
    if len(p)!=len(phases):
        raise ValueError("actual component tree disconnected")
    return [tuple((p[i]+(z if phases[i]==phases[0] else -z))%n for i in range(len(phases)))
            for z in range(n)]


def extreme_exclusion(record):
    n = len(record["g"])
    graph = record["row"]["original"]
    if len(graph["vertices"])%2==0 or n<=2:
        return []
    owners = [edge for edge in record["classes"] if edge[3] in (1,n-1)]
    return owners if len(owners)==2 and all(edge[2]==1 for edge in owners) else []


def options(block,n,eps,budget,report):
    edges = block["edges"]
    lane = block["lane"]
    p = {block["root"]:0}
    used = {0}
    picked = []
    literal,strict = [],[]
    root = block["root"]

    def place(k):
        budget.where = dict(stage="signed partial component",root=root,prefix=picked.copy())
        budget.charge(9+3*k,"expanded")
        if k<len(edges):
            u,v,delta,d = edges[k]
            for sign in ((1,) if 2*d==n else (1,-1)):
                budget.where = dict(stage="component sign",root=root,prefix=picked.copy(),edge=[u,v],sign=sign)
                budget.charge(12+2*k,"trials")
                x = (p[u]+sign*delta)%n
                if x in used:
                    report["internal_collisions"] += 1
                    continue
                budget.charge(8,"generated")
                used.add(x)
                p[v] = x
                picked.append(sign)
                place(k+1)
                picked.pop()
                del p[v]
                used.remove(x)
            return
        mixed = len({s for s,e in zip(picked,edges,strict=True) if 2*e[3]!=n})>1
        into = strict if mixed else literal
        for anchor in range(n-eps*lane):
            budget.where = dict(stage="component anchor",root=root,signs=picked.copy(),anchor=anchor)
            budget.charge(17+11*len(p),"trials")
            indices = {v:(x+anchor)%n for v,x in p.items()}
            if any(x>=n-eps*lane for x in indices.values()):
                report["short_overflow"] += 1
                continue
            changes = {d:abs(indices[u]-indices[v])!=d for u,v,_,d in edges if 2*d!=n}
            if any(n-d in changes and changes[n-d]!=switch for d,switch in changes.items()):
                report["pair_rejections"] += 1
                continue
            budget.charge(11+len(p),"generated")
            mask = sum(1<<x for x in indices.values())
            into.append((dict(root=root,anchor=anchor,indices=indices,signs=picked.copy(),strict=mixed),
                         mask,changes))
    budget.charge(7,"generated")
    place(0)
    return literal,strict


def exact_h(record,budget,report):
    row = record["row"]
    phase = record["operand"]["phase"]
    N = len(phase)
    eps = N%2
    n = len(record["g"])
    c = 2*(n-eps)-1
    blocks = layout(record,budget)
    menus = [options(block,n,eps,budget,report) for block in blocks]
    report["component_options"] = [[len(a),len(b)] for a,b in menus]
    cross = [(u,v) for u,v in row["original"]["edges"] if phase[u]!=phase[v]]
    selected = []
    flips = {}
    occupied = [0,0]

    def visit(k,pivot):
        prefix = [(opt["root"],opt["anchor"],opt["signs"]) for opt in selected]
        budget.where = dict(stage="packing node",pivot=pivot,prefix=prefix)
        budget.charge(12+8*k,"expanded")
        if k==len(blocks):
            budget.charge(23+16*N,"trials")
            report["strict_even_geometries"] += 1
            x = {v:t for a in selected for v,t in a["indices"].items()}
            sums = [x[u]+x[v] for u,v in cross]
            ranks = {min(q,c-q) for q in sums}
            if ranks!=set(range(n-eps)):
                report["odd_rejections"] += 1
                return None
            return dict(indices=x,geometry=selected.copy())
        a,b = menus[k]
        choices = a if k<pivot else (b if k==pivot else (a,b))
        sources = choices if k>pivot else (choices,)
        lane = blocks[k]["lane"]
        for source in sources:
            for opt,mask,change in source:
                budget.where = dict(stage="packing trial",pivot=pivot,prefix=prefix,
                                    next=(opt["root"],opt["anchor"],opt["signs"]))
                budget.charge(22+6*len(change),"trials")
                if occupied[lane]&mask:
                    report["lane_collisions"] += 1
                    continue
                if any(n-d in flips and flips[n-d]!=v for d,v in change.items()):
                    report["pair_rejections"] += 1
                    continue
                budget.charge(8+len(change),"generated")
                occupied[lane] |= mask
                flips.update(change)
                selected.append(opt)
                out = visit(k+1,pivot)
                selected.pop()
                for d in change:
                    del flips[d]
                occupied[lane] ^= mask
                if out is not None:
                    return out
        return None
    for pivot,(_,strict) in enumerate(menus):
        budget.where = dict(stage="first strict component",pivot=pivot)
        budget.charge(8,"trials")
        if strict:
            budget.charge(6,"generated")
            out = visit(0,pivot)
            if out is not None:
                return out
    return None
