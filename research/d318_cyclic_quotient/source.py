"""Named quotients from independently chosen actual D312 matchings."""
from research.d310_core_edge_split.cohort import graph, identity
from research.d315_independent.geometry import matching
from research.d318_cyclic_quotient.model import Capped


def pair_name(u,v):
    return f"group:{len(u)}:{u}{v}"


def extremal(state,budget):
    vectors = []
    for low in (True,False):
        counts = {}
        residual = list(state["s"])
        capacity = state["U"].copy()
        for host in sorted(state["pool"]):
            budget.charge(15)
            lane = state["phase"][host]
            q = len(state["pool"][host])
            capacity[lane] -= q
            value = max(0,residual[lane]-capacity[lane]) if low else min(q,residual[lane])
            counts[host] = value
            residual[lane] -= value
        if residual != [0,0]:
            raise ValueError("balanced exact same-phase demands")
        if counts not in vectors:
            vectors.append(counts)
    return vectors


def quotient(row,state,counts,budget):
    budget.charge(95*len(row["original"]["vertices"])**2)
    pairs = [list(p) for p in state["pairs"]]
    phase = state["phase"].copy()
    psi = {}
    for u,v in pairs:
        psi[u] = psi[v] = pair_name(u,v)
    between = []
    singleton = None
    for lane in (0,1):
        reps = sorted(x for h,xs in state["pool"].items() if phase[h]==lane for x in xs[:counts[h]])
        mates = sorted(x for h,xs in state["pool"].items() if phase[h]==lane for x in xs[counts[h]:])
        if lane==0 and state["eps"]:
            singleton = reps.pop(0)
            psi[singleton] = singleton
        for u,v in zip(reps,mates,strict=True):
            psi[u] = psi[v] = u
            phase[v] ^= 1
            between.append([u,v])
    vertices = sorted(set(psi.values()))
    edges = [(psi[u],psi[v]) for u,v in row["original"]["edges"] if phase[u]==phase[v]]
    q = graph(vertices,edges)
    digest = identity(q)
    return dict(pairs=pairs,phase=phase,psi=psi,paired_leaves=between,singleton=singleton,
                counts=counts,quotient=q,digest=digest)


def select(row,budget):
    # In even order orient from the first actual name, not the input vertex ordering.
    normalized = row | {"original":row["original"] | {"vertices":sorted(row["original"]["vertices"])}}
    budget.charge(25*len(row["original"]["vertices"]))
    state,bits = matching(normalized,budget)
    return state,list(bits),extremal(state,budget)


def supply(operand,budget):
    q = operand["quotient"]
    adj = {v:[] for v in q["vertices"]}
    budget.charge(45*len(adj))
    for v,w in q["edges"]:
        adj[v].append(w)
        adj[w].append(v)
    order = sorted(adj,key=lambda v:(-len(adj[v]),v))
    n = len(order)
    labels,used,weights_seen,orbits = {},set(),set(),set()
    results = []

    def visit(i):
        budget.where = dict(stage="quotient node",prefix=list(labels.items()))
        budget.charge(10+3*i,"expanded")
        if i==n:
            ranks = tuple(labels[v] for v in order)
            orbit = min(ranks,tuple(n-1-x for x in ranks))
            budget.charge(12*n)
            if orbit not in orbits:
                orbits.add(orbit)
                results.append(labels.copy())
            return len(results)==2
        v = order[i]
        for h in range(n):
            budget.where = dict(stage="quotient label",prefix=list(labels.items()),next=(v,h))
            budget.charge(14+5*len(adj[v]),"trials")
            if h in used:
                continue
            weights = [abs(h-labels[w]) for w in adj[v] if w in labels]
            if len(set(weights)) != len(weights) or weights_seen.intersection(weights):
                continue
            budget.charge(7+len(weights),"generated")
            labels[v] = h
            used.add(h)
            weights_seen.update(weights)
            if visit(i+1):
                return True
            weights_seen.difference_update(weights)
            used.remove(h)
            labels.pop(v)
        return False

    try:
        budget.charge(6,"generated")
        status = "TWO_SOURCES" if visit(0) else "COMPLETED_TRAVERSAL"
        return results,dict(status=status),True
    except Capped as cap:
        return results,dict(status="INCOMPLETE",interrupted=budget.refusal(cap)),cap.local
