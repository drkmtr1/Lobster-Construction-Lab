"""Literal named rooted cuts and exact schedule search."""
from collections import Counter
import hashlib
import json

SHAPES={
    "A":(4,(1,2),(1,1,0,1,1,2)), "B":(4,(1,2),(1,1,1,1,1,1)),
    "C":(3,(1,1,1),(1,0,2,1,1,1)), "D":(3,(1,1,1),(1,1,1,1,1,1)),
    "E":(5,(1,1,3,3),(1,0,1,0,1,2,2,1,1)), "F":(5,(1,1,3,3),(1,1,1,1,1,1,1,1,1)),
}
LANES=("I","S","B3","O")


def pack(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()


def digest(graph):
    return hashlib.sha256(pack(graph)[:-1]).hexdigest()


def original(spine_size,branches,quotas):
    spine=[f"p{i}" for i in range(spine_size)]
    names=spine+[f"b{i+1}" for i in range(len(branches))]
    edges=list(zip(spine,spine[1:]))+[(f"b{i+1}",spine[j]) for i,j in enumerate(branches)]
    vertices=names[:]
    for u,q in zip(names,quotas,strict=True):
        for i in range(q):
            leaf=f"l:{u}:{i}"
            vertices.append(leaf)
            edges.append((u,leaf))
    return {"vertices":sorted(vertices),"edges":sorted(sorted(e) for e in edges),"spine":spine}


def prepare(graph,root):
    names=graph["vertices"]
    index={u:i for i,u in enumerate(names)}
    adj=[[] for _ in names]
    for first,second in graph["edges"]:
        i,j=index[first],index[second]
        adj[i].append(j)
        adj[j].append(i)
    core=[i for i,ns in enumerate(adj) if len(ns)>1]
    if len(names)==1:
        core=[0]
    r=index[root]
    if r not in core:
        raise ValueError("normalization requires a core root")
    parent=[-2]*len(names)
    parent[r]=-1
    breadth=[r]
    for u in breadth:
        for v in sorted(adj[u],key=lambda i:(-len(adj[i]),names[i])):
            if v==parent[u]:
                continue
            if parent[v]!=-2:
                raise ValueError("not a tree")
            parent[v]=u
            breadth.append(v)
    if len(breadth)!=len(names):
        raise ValueError("disconnected")
    order=[i for i in breadth if i in core]+sorted(
        (i for i in breadth if i not in core),key=lambda i:(names[parent[i]],names[i]))
    bit={u:1<<p for p,u in enumerate(core)}
    groups=[sum(bit.get(v,0) for v in adj[u] if parent[v]==u) for u in core]
    cuts=[]
    edge_masks={}
    for a in range(1<<len(core)):
        if not a&bit[r] or any(a&bit[u] and parent[u]!=-1 and not a&bit[parent[u]] for u in core):
            continue
        edges=[]
        cut_bit=1<<len(cuts)
        for u in range(len(names)):
            if u==r:
                continue
            v=parent[u]
            while not a&bit.get(v,0):
                v=parent[v]
            x,y=sorted((u,v))
            edges.append([x,y])
            edge_masks[x,y]=edge_masks.get((x,y),0)|cut_bit
        cuts.append({"mask":a,"edges":edges})
    previous={key:[0]*len(cuts) for key in LANES[:-1]}
    for j,target in enumerate(cuts):
        for i,source in enumerate(cuts[:j]):
            a,b=source["mask"],target["mask"]
            if a&b!=a:
                continue
            added=b^a
            width=added.bit_count()
            if width==1:
                previous["I"][j]|=1<<i
            if width<=3:
                previous["B3"][j]|=1<<i
            if any(added==g and a&(1<<p) for p,g in enumerate(groups)):
                previous["S"][j]|=1<<i
    return {"names":names,"root":r,"core":core,"parent":parent,"order":order,"neighbors":adj[r],
            "cuts":cuts,"predecessors":previous,
            "edge_masks":[[x,y,m] for (x,y),m in sorted(edge_masks.items())]}


def reachable(alive,previous):
    reached=alive&1
    todo=alive&~1
    while todo:
        bit=todo&-todo
        todo^=bit
        if previous[bit.bit_length()-1]&reached:
            reached|=bit
    return bool(reached&(1<<(len(previous)-1)))


def literal_mask(plan,labels):
    alive=0
    for i,cut in enumerate(plan["cuts"]):
        ds=[abs(labels[x]-labels[y]) for x,y in cut["edges"] if labels[x]>=0 and labels[y]>=0]
        if len(ds)==len(set(ds)):
            alive|=1<<i
    return alive


def bit_names(plan,mask):
    return [plan["names"][u] for i,u in enumerate(plan["core"]) if mask&(1<<i)]


def certificate(plan,labels,lane,charge):
    n=len(labels)
    cuts=plan["cuts"]
    charge(100+24*n**3+24*len(cuts)*n+20*len(cuts)**2)
    named=dict(zip(plan["names"],labels,strict=True))
    parent=plan["parent"]
    r=plan["root"]
    if sorted(labels)!=list(range(n)) or labels[r]!=0:
        raise ValueError("invalid original-alphabet normalized map")
    alive=literal_mask(plan,labels)
    if not alive&(1<<(len(cuts)-1)):
        raise ValueError("original does not have the full spectrum")
    defects={}
    for u in plan["core"]:
        if u==r:
            continue
        v=parent[u]
        changes=Counter()
        for x in range(n):
            p=parent[x]
            while p>=0 and p!=u:
                p=parent[p]
            if p==u:
                changes[abs(labels[x]-labels[u])]+=1
                changes[abs(labels[x]-labels[v])]-=1
        defects[plan["names"][u]]=[[d,c] for d,c in sorted(changes.items()) if c]
    width={0:0}
    back={}
    chosen={0:None}
    for i,to in enumerate(cuts[1:],1):
        if not alive&(1<<i):
            continue
        b=to["mask"]
        options=[]
        for j,fr in enumerate(cuts[:i]):
            a=fr["mask"]
            if j in width and a&b==a:
                options.append((max(width[j],(a^b).bit_count()),j))
            if j in chosen and lane!="O" and plan["predecessors"][lane][i]&(1<<j):
                chosen.setdefault(i,j)
        width[i],back[i]=min(options)
    def path(backlinks):
        p=len(cuts)-1
        route=[p]
        while p:
            p=backlinks[p]
            route.append(p)
        return [bit_names(plan,cuts[i]["mask"]) for i in reversed(route)]
    return {"root":plan["names"][r],"labels":named,"defects":defects,
            "zero_cuts":[bit_names(plan,c["mask"]) for i,c in enumerate(cuts) if alive&(1<<i)],
            "minimum_width":width[len(cuts)-1],"minimum_schedule":path(back),
            "schedule":path(back if lane=="O" else chosen)}


class Search:
    def __init__(self,plan,lane,meter):
        self.plan,self.lane,self.meter=plan,lane,meter
        self.n=len(plan["names"])
        self.labels=[-1]*self.n
        self.labels[plan["root"]]=0
        self.occupied=[0]*self.n
        self.digest=hashlib.sha256()
        self.done=0
        self.pending=None
        self.found=None
        self.trace_prefix=[]
        self.last_candidate=None
        self.goal=1<<(len(plan["cuts"])-1)
        self.alive=2*self.goal-1
        self.previous=plan["predecessors"].get(lane)
        if self.previous is None:
            self.alive=self.goal
        meter.ops(300+32*self.n**2+10*len(plan["edge_masks"]))
        self.order=plan["order"]
        edges={(x,y):m&self.alive for x,y,m in plan["edge_masks"]}
        self.adj=[[(y,edges[tuple(sorted((x,y)))]) for y in self.order[:i]
                   if edges.get(tuple(sorted((x,y))),0)] for i,x in enumerate(self.order)]
        self.root_neighbors=set(plan["neighbors"])
        self.core=set(plan["core"])
        self.values=[1+i//2 if i%2 else self.n-1-i//2 for i in range(self.n-1)]

    def report(self):
        return {"done":self.done,"digest":self.digest.hexdigest(),"pending":self.pending,
                "prefix":self.trace_prefix,"last_candidate":self.last_candidate}

    def record(self,depth,label,code):
        self.digest.update(bytes((depth,label,code)))
        self.done+=1
        self.last_candidate=[depth,label,code]
        self.pending=None

    def walk(self,depth,free,alive):
        if depth==self.n:
            self.found=certificate(self.plan,self.labels,self.lane,self.meter.ops)
            return True
        u=self.order[depth]
        sibling=-1
        if depth>1 and u not in self.core:
            prior=self.order[depth-1]
            if prior not in self.core and self.plan["parent"][prior]==self.plan["parent"][u]:
                sibling=self.labels[prior]
        for value in self.values:
            self.meter.ops(6)
            bit=1<<value
            if not free&bit:
                continue
            self.meter.test(self)
            self.pending=[depth,value]
            if value<=sibling or (value==self.n-1 and u not in self.root_neighbors):
                self.record(depth,value,1)
                continue
            undo=[]
            surviving=alive
            self.meter.ops(16+13*len(self.adj[depth]))
            for v,mask in self.adj[depth]:
                d=abs(value-self.labels[v])
                old=self.occupied[d]
                undo.append((d,old))
                surviving&=~(old&mask)
                self.occupied[d]=old|mask
            allowed=bool(surviving&self.goal)
            if allowed and self.previous is not None and surviving!=alive:
                self.meter.ops(8+10*surviving.bit_count())
                allowed=reachable(surviving,self.previous)
            self.record(depth,value,0 if allowed else (2 if not surviving&self.goal else 3))
            if allowed:
                self.labels[u]=value
                self.trace_prefix.append([u,value])
                if self.walk(depth+1,free^bit,surviving):
                    return True
                self.trace_prefix.pop()
                self.labels[u]=-1
            for d,old in reversed(undo):
                self.occupied[d]=old
        return False

    def run(self):
        if self.n==1:
            self.found=certificate(self.plan,self.labels,self.lane,self.meter.ops)
            return True
        return self.walk(1,(1<<self.n)-2,self.alive)
