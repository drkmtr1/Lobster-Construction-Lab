"""Independent contree sweep families and named D406 slot allocation."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import graph_id, require
from d404_core import adjacency, matching


def contree(source):
    graph_id(source)
    pairs = matching(source,False)
    group = {v:i for i,p in enumerate(pairs) for v in p}
    adj = [dict() for _ in pairs]
    for u,v in source['edges']:
        x,y = group[u],group[v]
        if x!=y:
            require(y not in adj[x],'Duplicate physical connector')
            adj[x][y] = (u,v)
            adj[y][x] = (v,u)
    require(sum(map(len,adj))==2*(len(pairs)-1),'Contree incidence drift')
    even = {0:pairs[0][0]}
    stack = [0]
    while stack:
        x = stack.pop()
        for y,(u,v) in sorted(adj[x].items()):
            if y in even:
                continue
            even[y] = v if u==even[x] else next(w for w in pairs[y] if w!=v)
            stack.append(y)
    require(len(even)==len(pairs),'Contree is disconnected')
    connectors = [[x,y,u,v] for x,nb in enumerate(adj) for y,(u,v) in sorted(nb.items()) if x<y]
    return dict(pairs=[list(p) for p in pairs],even=[even[i] for i in range(len(pairs))],connectors=connectors)


def quotient_adjacency(model):
    adj = [set() for _ in model['pairs']]
    for x,y,_,_ in model['connectors']:
        adj[x].add(y)
        adj[y].add(x)
    return adj


def eligible_paths(model):
    adj = quotient_adjacency(model)
    inner = {i for i,nb in enumerate(adj) if len(nb)>1}
    routes = []
    for root in range(len(adj)):
        todo = [(root,-1,[root])]
        while todo:
            x,parent,path = todo.pop()
            if inner<=set(path):
                routes.append(path)
            todo.extend((y,x,path+[y]) for y in sorted(adj[x],reverse=True) if y!=parent)
    # Long spines first, then different actual endpoints. Round-robin later gives every path exposure.
    return sorted(routes,key=lambda p:(-len(p),p))


def sweep(model,path):
    adj = quotient_adjacency(model)
    m = len(adj)
    on_path = set(path)
    require(path and len(path)==len(on_path) and all(y in adj[x] for x,y in zip(path,path[1:])),
            'Invalid oriented quotient path')
    ranks, choices = {path[0]:0}, {}
    lo,hi,far_high = 1,m-1,True
    for pos,x in enumerate(path):
        g = sorted(adj[x]-on_path)
        seq = g+([path[pos+1]] if pos+1<len(path) else [])
        block = []
        for y in seq:
            value = hi if far_high else lo
            if far_high: hi-=1
            else: lo+=1
            if y in g:
                require(len(adj[y])==1,'Off-path quotient group is not a leaf')
                block.append(value)
            else:
                ranks[y] = value
        slots = tuple(sorted(block))
        ranks.update(zip(g,slots,strict=True))
        if len(g)>1:
            choices.update({y:slots for y in g})
        far_high = not far_high
    require(sorted(ranks.values())==list(range(m)) and lo==hi+1,'Sweep is not a quotient rank bijection')
    return ranks,choices


def labels(model,ranks):
    b = 2*len(model['pairs'])-1
    f = {}
    for x,pair in enumerate(model['pairs']):
        for v in pair:
            f[v] = 2*ranks[x] if model['even'][x]==v else b-2*ranks[x]
    return f


def compile_cell_family(target,mode,model,rank,choices):
    """Each physical edge is assigned to the unique variable group it meets."""
    b = 2*len(model['pairs'])-1
    tokens = {}
    for g,pair in enumerate(model['pairs']):
        for v in pair:
            physical = mode['image'][v]
            is_even = model['even'][g]==v
            old = 2*rank[g] if is_even else b-2*rank[g]
            tokens[physical] = (g,is_even) if g in choices else old
    tokens.update((v,-1-i) for i,v in enumerate(mode['inserted']))
    require(set(tokens)==set(target['vertices']),'Transport loses actual target name')
    fixed, rows = [], {g:[] for g in choices}
    for edge in target['edges']:
        x,y = (tokens[v] for v in edge)
        hits = {e[0] for e in (x,y) if isinstance(e,tuple)}
        require(len(hits)<=1,'Edge depends on two variable contree groups')
        (rows[next(iter(hits))] if hits else fixed).append((edge,x,y))
    require(all(rows.values()),'A variable group has no original edge ownership')
    # Specialize rank-slot coordinates once per fixed path/mode, with no target input labels.
    groups = {g:{i:[(edge,*[(2*i if z[1] else b-2*i) if isinstance(z,tuple) else z for z in (x,y)])
                    for edge,x,y in group_edges] for i in choices[g]} for g,group_edges in rows.items()}
    return fixed,groups


def evaluate(items,y,m,charge):
    charge(differences=len(items))
    weights = [abs((y[x] if x>=0 else m[-x-1])-(y[z] if z>=0 else m[-z-1])) for _,x,z in items]
    return weights,mask(weights)


def mask(weights):
    bits = 0
    for w in weights:
        bit = 1<<w
        if not w or bits&bit:
            return 0
        bits |= bit
    return bits


def slot_hall(rows,charge):
    """Check only the bipartite group/slot projection of admissible rows."""
    used = {}
    def augment(g,seen):
        for i,_ in rows[g]:
            charge(nodes=1,matching=1)
            if i in seen:
                continue
            seen.add(i)
            if i not in used or augment(used[i],seen):
                used[i] = g
                return True
        return False
    return all(augment(g,set()) for g in sorted(rows,key=lambda j:(len(rows[j]),j)))


def full_cover(rows,initial,palette,charge,forbid=()):
    """Rows are (actual slot, actual weight bitmask) for each physical group."""
    selected={}
    def solve(todo,slots,weights):
        charge(nodes=1,cover=1)
        if not todo:
            return weights==palette and selected not in forbid
        g = None
        best = None
        union = weights
        for name in todo:
            possible=[]
            for i,bits in rows[name]:
                charge(nodes=1,cover=1)
                if not (slots&(1<<i) or weights&bits):
                    possible.append((i,bits))
                    union |= bits
            if not possible:
                return False
            if best is None or len(possible)<len(best):
                g,best = name,possible
        if union!=palette:
            return False
        rest=tuple(x for x in todo if x!=g)
        for i,bits in best:
            selected[g]=i
            if solve(rest,slots|(1<<i),weights|bits):
                return True
        selected.pop(g,None)
        return False
    return dict(selected) if solve(tuple(sorted(rows)),0,initial) else None


def clean_holes(thresholds):
    return [t+i for i,t in enumerate(sorted(thresholds))]
