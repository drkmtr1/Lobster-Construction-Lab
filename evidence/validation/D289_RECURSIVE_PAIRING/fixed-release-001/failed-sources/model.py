"""Actual recursive peeling and fixed-input split-index reconstruction."""
from collections import Counter, defaultdict

from research.d281_sibling_inflation import model as named
from research.d284_dormant_banks.audit import require


def rooted(graph, root):
    require(root in (graph["spine"][0],graph["spine"][-1]), "actual spine endpoint")
    adj = named.adjacency(graph)
    parents, depth = {root:None}, {root:0}
    todo = [root]
    for v in todo:
        for child in adj[v]:
            if child not in parents:
                parents[child] = v
                depth[child] = depth[v]+1
                todo.append(child)
    require(len(parents)==len(adj) and len(graph["edges"])==len(adj)-1, "actual rooted tree")
    return parents,depth,adj


def canonical(graph, root):
    parents, depth, adj = rooted(graph,root)
    alive, log = set(parents), []
    while len(alive)>2:
        v = max(alive,key=lambda x:(depth[x],x))
        u = parents[v]
        leaves = sorted(x for x in adj[u] if x in alive and parents[x]==u)
        if len(leaves)>1:
            first,second = leaves[:2]
            log.append(["siblings",u,first,second])
        else:
            first,second = u,v
            log.append(["path",parents[u],first,second])
        alive.difference_update((first,second))
    return log


def quotient(graph, root, log):
    parents,depth,adj = rooted(graph,root)
    alive = set(parents)
    for kind,host,u,v in log:
        require(len(alive)>2 and {host,u,v} <= alive and len({host,u,v})==3, "distinct live operands")
        require(parents[u]==host, "actual peel host")
        deepest = max(depth[x] for x in alive)
        if kind=="siblings":
            require(parents[v]==host and depth[u]==depth[v]==deepest and
                    not any(parents[x] in (u,v) for x in alive), "actual terminal sibling peel")
        else:
            require(kind=="path" and parents[v]==u and depth[v]==deepest and
                    {x for x in adj[u] if parents[x]==u and x in alive}=={v} and
                    not any(parents[x]==v for x in alive), "actual pendant path peel")
        alive.difference_update((u,v))
    require(root in alive and len(alive)==1+(len(parents)+1)%2, "exact rooted base")
    child = next(iter(alive-{root}),None)
    require(child is None or parents[child]==root, "genuine base edge")
    mapping = dict.fromkeys(alive,root)
    edges = []
    for _,host,u,v in reversed(log):
        mapping[u] = mapping[v] = u
        edges.append((mapping[host],u))
    on_path = list(dict.fromkeys(mapping[x] for x in graph["spine"]))
    mapped = {frozenset((mapping[u],mapping[v])) for u,v in graph["edges"] if mapping[u]!=mapping[v]}
    require(mapped=={frozenset(e) for e in edges} and len(edges)==len(set(mapping.values()))-1 and
            all(frozenset(e) in mapped for e in zip(on_path,on_path[1:])),
            "exact quotient incidence and actual spine")
    q_adj = defaultdict(list)
    for a,b in edges:
        q_adj[a].append(b)
        q_adj[b].append(a)
    near = set(on_path)
    for _ in range(2):
        near |= {y for v in near for y in q_adj[v]}
    require(near==set(mapping.values()), "actual quotient lobster")
    internal = [pair for pair in [(u,v) for kind,_,u,v in log if kind=="path"]+
                ([(root,child)] if child is not None else [])
                if all(len(adj[x])>1 for x in pair)]
    return dict(root=root,child=child,map=mapping,spine=on_path,edges=edges,locks=internal)


def phases(graph, root, log, labels, retain=True):
    q = quotient(graph,root,log)
    require(labels.keys()==q["map"].keys() and all(type(x) is int for x in labels.values()),
            "exact named integer labels")
    phase = {root:0}
    if q["child"] is not None:
        phase[q["child"]] = 1
    for kind,host,u,v in reversed(log):
        bit = phase[host] if kind=="path" else labels[u]%2
        phase[u], phase[v] = bit, bit^1
    require(all(labels[x]%2==phase[x] for x in phase), "physical parity program")
    if q["child"] is None:
        require(labels[root]==len(labels)-1, "actual singleton maximum pin")
    m = len(phase)-1-int(q["child"] is None)
    indices = {v:(m-x)//2 if phase[v] else x//2 for v,x in labels.items()}
    sizes = [sum(bit==s for bit in phase.values()) for s in (0,1)]
    for bit,size in enumerate(sizes):
        require(sorted(indices[v] for v in phase if phase[v]==bit)==list(range(size)),
                "exact parity index alphabet")
    require(not retain or all(indices[a]==indices[b] for a,b in q["locks"]), "retained genuine locks")
    even,odd = [],[]
    for u,v in graph["edges"]:
        a,b = indices[u],indices[v]
        if phase[u]==phase[v]:
            even.append(abs(a-b))
        else:
            odd.append(abs(m-2*(a+b)))
    require(sorted(even)==list(range(1,sizes[0])) and sorted(odd)==list(range(1,m+1,2)),
            "complete split spectra")
    return dict(quotient=q,phase=phase,indices=indices,even=even,odd=odd)


def pendant_inventory(graph, supplied, phase, released, locks=(), pinned=()):
    """Actual leaf-slot menus, holding the rest of the named graph fixed."""
    num = len(graph["vertices"])
    last, c = num-1, 2*(num//2)-1
    adj = named.adjacency(graph)
    released = set(released)
    require(phase.keys()==adj.keys() and all(type(bit) is int and bit in (0,1) for bit in phase.values()),
            "exact named physical phases")
    require(not (released & set(pinned)) and all(v in adj and len(adj[v])==1 and
            adj[v][0] not in released and phase[v]!=phase[adj[v][0]] for v in released),
            "independent physical odd-pendant release")
    require(supplied.keys()==adj.keys()-released and all(type(x) is int and 0<=x<=last and x%2==phase[v]
            for v,x in supplied.items()) and len(set(supplied.values()))==len(supplied),
            "exact fixed labels")
    fixed = [abs(supplied[a]-supplied[b]) for a,b in graph["edges"] if a in supplied and b in supplied]
    require(0 not in fixed and len(set(fixed))==len(fixed) and
            sorted(w for w in fixed if not w%2)==list(range(2,last+1,2)), "exact locked spectrum")
    free = set(range(num))-set(supplied.values())
    missing = set(range(1,c+1,2))-set(fixed)
    require(len(free)==len(missing)==len(released), "complete released inventory")
    pinned_label = {}
    for a,b in locks:
        if a in released or b in released:
            leaf,host = (a,b) if a in released else (b,a)
            require(adj[leaf]==[host], "retained lock at actual released parent")
            pinned_label[leaf] = c-supplied[host]
        else:
            require(supplied[a]+supplied[b]==c, "retained fixed genuine lock")
    return {v:[(x,abs(x-supplied[adj[v][0]])) for x in sorted(free) if
               x%2==phase[v] and (v not in pinned_label or pinned_label[v]==x) and
               abs(x-supplied[adj[v][0]]) in missing] for v in sorted(released)}


def allocate(menus, charge):
    """Exact leaf-first fixed traversal. Return a witness or exhaust the small operand."""
    positions = sorted(menus,key=lambda v:(len(menus[v]),v))
    used, weights, solution = set(), set(), {}

    def fill(i):
        charge(1)
        if i==len(positions):
            return True
        v=positions[i]
        for x,w in menus[v]:
            charge(1)
            if x not in used and w not in weights:
                used.add(x)
                weights.add(w)
                solution[v]=x
                if fill(i+1):
                    return True
                del solution[v]
                used.remove(x)
                weights.remove(w)
        return False

    return solution if fill(0) else None
