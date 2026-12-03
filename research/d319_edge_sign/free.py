"""Independent fixed-physical-phase search with unrestricted even ownership."""


def exact_f(record,budget,report):
    row = record["row"]
    original = row["original"]
    phase = record["operand"]["phase"]
    N = len(phase)
    K = N//2
    c = 2*K-1
    adj = {v:set() for v in original["vertices"]}
    budget.charge(65*N*N)
    for u,v in original["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    # Fix a connected order independently of the numerical candidates.
    pending = set(adj)
    order = []
    while pending:
        known = set(order)
        v = min(pending,key=lambda u:(-len(adj[u]&known),-len(adj[u]),u))
        order.append(v)
        pending.remove(v)
    report["assignment_order"] = order
    prev = {v:sorted(adj[v]&set(order[:i])) for i,v in enumerate(order)}
    alph = (range(N-K),range(K))
    occupied = [0,0]
    labels,indices = {},{}

    def visit(pos,weights):
        budget.where = dict(stage="F vertex expansion",prefix=list(indices.items()),used=weights)
        budget.charge(9+4*pos,"expanded")
        if pos==N:
            return dict(indices=indices.copy())
        u = order[pos]
        lane = phase[u]
        for x in alph[lane]:
            budget.where = dict(stage="F label trial",prefix=list(indices.items()),vertex=u,slot=x,used=weights)
            budget.charge(16+7*len(prev[u])+4*pos,"trials")
            flag = 1<<x
            if occupied[lane]&flag:
                report["lane_collisions"] += 1
                continue
            value = c-2*x if lane else 2*x
            fresh = 0
            for v in prev[u]:
                d = abs(value-labels[v])
                bit = 1<<d
                if d==0 or (weights|fresh)&bit:
                    break
                fresh |= bit
            else:
                budget.charge(8+len(prev[u]),"generated")
                labels[u],indices[u] = value,x
                occupied[lane] |= flag
                out = visit(pos+1,weights|fresh)
                if out is not None:
                    return out
                del labels[u],indices[u]
                occupied[lane] ^= flag
                continue
            report["difference_rejections"] += 1
        return None

    budget.charge(8,"generated")
    return visit(0,0)
