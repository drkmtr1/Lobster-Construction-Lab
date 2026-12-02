"""Exact named bank operands and reflected-label allocation."""

from math import gcd

from lcl.model import build_graph
from research.d293_compact_spectrum.model import Tree, graph_row, need


def registry(previous):
    old = {row["case"]: row for row in previous["rows"]}
    rows = [old["subdivided-9+arm"], graph_row("dense-456", build_graph([[4, 5, 6]])),
            old["corona-8+two-arms"], graph_row("dense-direct", build_graph([[4,4,0,0],[3]])),
            graph_row("empty-middle", build_graph([[3,4],[],[3,0]])),
            graph_row("empty-tail", build_graph([[2,4],[0],[3],[]]))]
    need(len({row["digest"] for row in rows})==6 and max(row["order"] for row in rows)==19,
         "exact registered order and distinct original identities")
    return {"rows": rows}


class Exchange:
    def __init__(self, row):
        self.tree = Tree(row["graph"])
        self.n, self.m, self.s = self.tree.n, self.tree.m, self.tree.s
        self.core = self.tree.core
        self.core_edges = self.tree.core_edges
        self.leaves = dict(zip(self.core, self.tree.leaves))
        self.parents = tuple(u for u in self.core if self.leaves[u])
        self.q = {u:len(self.leaves[u]) for u in self.parents}
        self.low = tuple(range(1,self.s+1))

    def resources(self, labels, charge):
        charge(2*self.n+1)
        if set(labels)!=set(self.core) or len(set(labels.values()))!=len(self.core):
            return None
        if any(type(x) is not int or not 0<=x<=self.m for x in labels.values()):
            return None
        used={abs(labels[u]-labels[v]) for u,v in self.core_edges}
        if len(used)!=self.s:
            return None
        residual=set(range(self.n))-set(labels.values())
        return used, residual, tuple(d for d in self.low if d not in used)

    def banks(self, order, used):
        need(len(order)==len(set(order)) and set(order)==set(self.parents), "actual positive-parent order")
        start=self.s+1
        rows=[]
        for u in order:
            end=start+self.q[u]
            high=tuple(d for d in range(start,end) if d not in used)
            rows.append((u,start,end-1,high,self.q[u]-len(high)))
            start=end
        need(start==self.n,"consecutive bank boundaries")
        return rows

    def tokens(self, rows, lows, labels, residual, charge):
        return [(u,d,options(labels[u],d,residual,charge))
                for u,_,_,high,_ in rows for d in (*high,*lows[u])]

    def certificate(self, labels, used, rows, lows, tokens, assignment, charge):
        charge(3*self.n)
        result=[-1]*self.n
        groups={u:[] for u in self.parents}
        for (u,d,_), x in zip(tokens,assignment):
            groups[u].append((d,x))
        for u in self.core:
            result[u]=labels[u]
            for leaf, (_,x) in zip(self.leaves[u],sorted(groups.get(u,()))):
                result[leaf]=x
        need(self.tree.valid(tuple(result),self.m),"exact final potential spectra")
        name=self.tree.names
        return dict(order=[name[u] for u,_,_,_,_ in rows],
                    core={name[u]:labels[u] for u in self.core}, spectrum=sorted(used),
                    banks=[dict(parent=name[u],interval=[lo,hi],high=high,low=lows[u]) for u,lo,hi,high,_ in rows],
                    assignment=[dict(parent=name[u],weight=d,options=choices,label=x)
                                for (u,d,choices),x in zip(tokens,assignment)],labels=result)


def options(host, difference, residual, charge):
    charge(3)
    return tuple(x for x in (host-difference,host+difference) if x in residual)


def coarse(labels, parents, tokens, residual, charge):
    if any(not choices for _,_,choices in tokens):
        return False,False
    charge(len(tokens)+len(residual)+len(parents)+1)
    parity=sum((labels[u]+d)%2 for u,d,_ in tokens)==sum(x%2 for x in residual)
    if len(parents)<2:
        return parity,None
    a=labels[parents[0]]
    modulus=2*gcd(*(abs(labels[u]-a) for u in parents))
    def orbit(x):
        return min(x%modulus,(2*a-x)%modulus)
    return parity,sorted(orbit(c[0]) for _,_,c in tokens)==sorted(orbit(x) for x in residual)


def components(tokens, residual, charge):
    """A spanning tree rooted at the receiving end of the unique extra edge."""
    incident={x:[] for x in residual}
    for i,(_,_,choices) in enumerate(tokens):
        charge(1+len(choices))
        if not choices:
            return None,[]
        for x in choices:
            incident[x].append(i)
    assignment=[None]*len(tokens)
    visited=set()
    logs=[]
    for seed in sorted(residual):
        charge()
        if seed in visited:
            continue
        walk=[seed]
        visited.add(seed)
        edges=set()
        spanning=set()
        for x in walk:
            for i in incident[x]:
                charge(1+len(tokens[i][2]))
                edges.add(i)
                for y in tokens[i][2]:
                    if y not in visited:
                        walk.append(y)
                        visited.add(y)
                        spanning.add(i)
        logs.append(dict(vertices=sorted(walk),tokens=sorted(edges)))
        if len(edges)!=len(walk):
            return None,logs
        extra,=edges-spanning
        root=tokens[extra][2][0]
        assignment[extra]=root
        traversal=[root]
        reached={root}
        for x in traversal:
            for i in incident[x]:
                charge(1+len(tokens[i][2]))
                if i in spanning:
                    for y in tokens[i][2]:
                        if y not in reached:
                            assignment[i]=y
                            reached.add(y)
                            traversal.append(y)
    need(set(assignment)==residual,"literal complete component assignment")
    return assignment,logs


def matching(tokens, residual, charge):
    owners={}
    def augment(i, seen):
        charge()
        for x in tokens[i][2]:
            charge()
            if x in seen:
                continue
            seen.add(x)
            if x not in owners or augment(owners[x],seen):
                owners[x]=i
                return True
        return False
    for i in range(len(tokens)):
        charge()
        if not augment(i,set()):
            return None
    if set(owners)!=residual:
        return None
    return [x for x,_ in sorted(owners.items(),key=lambda row:row[1])]
