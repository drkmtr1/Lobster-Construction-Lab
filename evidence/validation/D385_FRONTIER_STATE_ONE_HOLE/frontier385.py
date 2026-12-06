"""Original topology, exact local allocations and memoized frontier composition."""
import hashlib
import json

SHAPES={
    "A":(4,(1,),(1,0,0,1,2)), "B":(4,(1,),(2,0,0,1,1)),
    "C":(4,(1,),(2,0,0,1,3)), "D":(4,(1,),(1,1,0,1,3)),
    "E":(5,(1,2),(2,0,0,0,1,1,1)), "F":(5,(1,2),(1,0,0,0,1,1,2)),
    "G":(4,(3,3,3),(1,0,0,0,2,2,2)), "H":(4,(3,3,3),(1,0,0,0,1,2,3)),
}
LANES=("U1","U2","H2")
DIRECTIONS=("forward","reverse")
U=(0,0)


def pack(obj):
    return (json.dumps(obj,sort_keys=True,separators=(",",":"))+"\n").encode()


def digest(graph):
    return hashlib.sha256(pack(graph)[:-1]).hexdigest()


def original(spine_size,branches,quotas):
    spine=[f"p{i}" for i in range(spine_size)]
    centers=[f"b{i+1}" for i in range(len(branches))]
    names=spine+centers
    vertices=names[:]
    edges=list(zip(spine,spine[1:]))+[(u,spine[i]) for u,i in zip(centers,branches,strict=True)]
    for u,q in zip(names,quotas,strict=True):
        for j in range(q):
            leaf=f"l:{u}:{j}"
            vertices.append(leaf)
            edges.append((u,leaf))
    return {"vertices":sorted(vertices),"edges":sorted(sorted(e) for e in edges),"spine":spine}


def views(graph):
    # Determine core and all ownership from actual degrees and incidence.
    adj={name:[] for name in graph["vertices"]}
    for x,y in graph["edges"]:
        adj[x].append(y)
        adj[y].append(x)
    core={v for v in adj if len(adj[v])>1}
    spine=graph["spine"]
    assert spine and len(spine)==len(set(spine)) and set(spine)<=core
    assert all(v in adj[u] for u,v in zip(spine,spine[1:]))
    sections={}
    for u in spine:
        b=sorted(v for v in adj[u] if v in core and v not in spine)
        assert all(sum(w in core for w in adj[v])==1 for v in b)
        hosts=[u,*b]
        leaves={v:sorted(w for w in adj[v] if w not in core) for v in hosts}
        names=sorted(set(hosts)|{x for v in hosts for x in leaves[v]})
        sections[u]={"root":u,"branches":b,"leaves":leaves,"names":names}
    assert sorted(v for u in spine for v in sections[u]["names"])==graph["vertices"]
    ans={}
    for direct,path in zip(DIRECTIONS,(spine,list(reversed(spine))),strict=True):
        rows=[sections[u] for u in path]
        ans[direct]={"spine":path,"sections":rows,"sizes":[sum(len(row["names"]) for row in rows[i:])-1
                                                         for i in range(len(rows))]}
    return ans


def palettes(p,state):
    h,g=state
    if state==U:
        return tuple(range(p+1)),tuple(range(1,p+1))
    if not (1<=h<=p and 1<=g<=p+1):
        raise ValueError("invalid one-hole normalized state")
    return tuple(x for x in range(p+2) if x!=h),tuple(d for d in range(1,p+2) if d!=g)


def allowed_weights(incoming,outgoing):
    return set(outgoing)<=incoming


def label_image(incoming,outgoing,c,eps):
    served={c+eps*x for x in outgoing}
    return served if 0 not in served and served<=incoming else None


def window(view,i,k):
    rows=view["sections"][i:i+k]
    j=i+k
    child=view["spine"][j] if j<len(view["spine"]) else None
    root=rows[0]["root"]
    leaves={h:l for row in rows for h,l in row["leaves"].items()}
    core_edges=[(row["root"],v) for row in rows for v in row["branches"]]
    core_edges.extend(zip(view["spine"][i:j],view["spine"][i+1:j+1]))
    names=sorted(name for row in rows for name in row["names"])
    return root,child,names,leaves,core_edges


def allocate(local,available,weights,c,meter):
    """First local allocation, with each literal resource spent exactly once."""
    root,child,names,leaves,edges=local
    host_names=list(leaves)
    f={root:0}
    if child is not None:
        f[child]=c
    available=set(available)-{0}
    linked={u:[] for u in f.keys()|leaves.keys()}
    for x,y in edges:
        linked[x].append(y)
        linked[y].append(x)
    unknown=sorted(set(host_names)-{root},
                   key=lambda u:(-sum(v in f for v in linked[u]),-len(linked[u]),u))

    def pendant(rest,needed):
        loads={u:len(leaves[u]) for u in host_names if leaves[u]}
        options=[]
        for x in sorted(rest):
            row=[]
            for u in loads:
                meter.event("s",7,(x,u))
                d=abs(x-f[u])
                if d in needed:
                    row.append((u,d))
            if not row:
                return None
            options.append((x,row))
        if set(d for _,row in options for _,d in row)!=needed:
            return None
        for u,quota in loads.items():
            meter.event("s",8+4*len(options)*max(1,len(loads)),(u,quota))
            if sum(any(v==u for v,_ in row) for _,row in options)<quota:
                return None
        options.sort(key=lambda item:(len(item[1]),item[0]))
        chosen={u:[] for u in loads}

        def visit(i,unused):
            if i==len(options):
                return {name:x for u in chosen for name,x in zip(leaves[u],sorted(chosen[u]),strict=True)}
            x,row=options[i]
            for u,d in row:
                meter.event("p",13,(i,x,u,d))
                if loads[u] and d in unused:
                    loads[u]-=1
                    chosen[u].append(x)
                    result=visit(i+1,unused-{d})
                    if result is not None:
                        return result
                    chosen[u].pop()
                    loads[u]+=1
            return None
        return visit(0,needed)

    def core(i,rest,needed):
        if i==len(unknown):
            alloc=pendant(rest,needed)
            return None if alloc is None else {u:f[u] for u in host_names}|alloc
        u=unknown[i]
        for x in sorted(rest):
            meter.event("c",12+6*len(linked[u]),(i,u,x))
            ds=[abs(x-f[v]) for v in linked[u] if v in f]
            if len(set(ds))!=len(ds) or any(d not in needed for d in ds):
                continue
            f[u]=x
            got=core(i+1,rest-{x},needed-set(ds))
            if got is not None:
                return got
            del f[u]
        return None

    fixed=[abs(f[x]-f[y]) for x,y in edges if x in f and y in f]
    meter.ops(100+12*len(edges)+len(names)**2)
    if len(fixed)!=len(set(fixed)) or not set(fixed)<=weights:
        return None
    return core(0,available,set(weights)-set(fixed))


def assemble(path,view,graph,lane="H2"):
    """Compose local affine embeddings, then bind owners on the complete original."""
    offsets=[]
    f={}
    place,sign=0,1
    i=0
    state=U
    for row in path:
        j=row["j"]
        if (row["i"]!=i or tuple(row["in"])!=state or not 1<=j-i<=(1 if lane=="U1" else 2)
                or j>len(view["spine"])):
            raise ValueError("invalid backpointer ordering or state")
        root,child,settled,leaves,edges=window(view,i,j-i)
        expected=edges+[(u,x) for u,items in leaves.items() for x in items]
        loc=row["settled"].copy()
        if set(loc)!=set(settled) or loc[root]!=0 or any(type(x) is not int for x in loc.values()):
            raise ValueError("invalid settled names or assignments")
        L,D=palettes(view["sizes"][i],state)
        if row["incoming_L"]!=list(L) or row["incoming_D"]!=list(D) or [list(x) for x in expected]!=[list(x) for x in row["settled_edges"]]:
            raise ValueError("invalid reconstructed incoming palette or actual edge")
        if row["quota"]!={u:len(items) for u,items in leaves.items()}:
            raise ValueError("invalid actual quota")
        c,eps=row["c"],row["epsilon"]
        if type(c) is not int or type(eps) is not int or eps not in (-1,1):
            raise ValueError("invalid affine embedding")
        if child is not None:
            state=tuple(row["out"])
            if state!=U and lane!="H2":
                raise ValueError("disallowed hole state")
            R,W=palettes(view["sizes"][j],state)
        else:
            if row["out"] is not None:
                raise ValueError("terminal row has a child state")
            R,W=(),()
        Z={c+eps*x for x in R}
        if (row["outgoing_L"]!=list(R) or row["outgoing_D"]!=list(W) or
                0 in Z or Z&set(loc.values()) or sorted([*Z,*loc.values()])!=list(L)):
            raise ValueError("invalid label complement")
        if child is not None:
            loc[child]=c
        if sorted([*W,*(abs(loc[u]-loc[v]) for u,v in expected)])!=list(D):
            raise ValueError("invalid weight complement")
        offsets.append((place,sign))
        for name,x in row["settled"].items():
            if name in f:
                raise ValueError("repeated settled actual name")
            f[name]=place+sign*x
        if row["out"] is not None:
            place+=sign*row["c"]
            sign*=row["epsilon"]
        i=j
    if i!=len(view["spine"]) or set(f)!=set(graph["vertices"]):
        raise ValueError("incomplete original backpointers")
    weights={abs(f[x]-f[y]):[x,y] for x,y in graph["edges"]}
    names={x:u for u,x in f.items()}
    history=[]
    for record,(base,s) in zip(path,offsets,strict=True):
        out=record["out"]
        if out is not None and out[0]:
            label=base+s*(record["c"]+record["epsilon"]*out[0])
            weight=out[1]
            history.append({"frontier":record["j"],"label":label,"label_owner":names[label],
                            "weight":weight,"weight_owner":weights[weight]})
    return {"labels":f,"path":path,"holes":history}


def exposed_holes(prefix,view):
    """Owners fixed by this arrival, without using a claimed final witness."""
    spot,sign=0,1
    names,edges={},{}
    for row in prefix:
        coords=row["settled"].copy()
        if row["out"] is not None:
            coords[view["spine"][row["j"]]]=row["c"]
        for u,x in row["settled"].items():
            names[spot+sign*x]=u
        for u,v in row["settled_edges"]:
            edges[abs(coords[u]-coords[v])]=sorted((u,v))
        if row["out"] is not None:
            spot+=sign*row["c"]
            sign*=row["epsilon"]
    h,g=prefix[-1]["out"] or U
    if not h:
        return None
    label=spot+sign*h
    return {"label":label,"label_owner":names[label],"weight":g,"weight_owner":edges[g]}


class Frontier:
    def __init__(self,view,lane,meter,emit):
        self.view,self.lane,self.meter,self.emit=view,lane,meter,emit
        self.memo={}
        self.in_progress=[]
        self.counts={"memo_hits":0,"local_feasible":0,"local_dead":0,"embeddings":0,"states":0}
        self.pending=None

    def states(self,q):
        yield U
        if self.lane=="H2":
            for h in range(1,q+1):
                for g in range(1,q+2):
                    yield h,g

    def solve(self,i,state,prefix=()):
        key=(i,state)
        self.meter.state("k",key)
        if key in self.memo:
            self.counts["memo_hits"]+=1
            return self.memo[key]
        self.counts["states"]+=1
        self.in_progress.append([i,state])
        self.emit({"event":"state_entry","i":i,"state":state})
        p=self.view["sizes"][i]
        L,D=map(set,palettes(p,state))
        ans=None
        for k in range(1,min(len(self.view["spine"])-i,1 if self.lane=="U1" else 2)+1):
            local=window(self.view,i,k)
            child=local[1]
            j=i+k
            q=self.view["sizes"][j] if child is not None else None
            for out in self.states(q) if q is not None else (None,):
                self.meter.state("o",(i,k,state,out))
                self.pending=[i,state,k,out,None]
                R,W=palettes(q,out) if out is not None else ((),())
                self.meter.ops(24+8*len(W))
                if not allowed_weights(D,W):
                    continue
                child_result=None
                embeds=((c,sgn) for c in sorted(L-{0}) for sgn in (1,-1)) if R else ((0,1),)
                for c,eps in embeds:
                    self.pending=[i,state,k,out,[c,eps]]
                    self.meter.event("e",35+9*len(R)+6*len(D),(i,k,state,out,c,eps))
                    self.counts["embeddings"]+=1
                    Z=label_image(L,R,c,eps)
                    if Z is None:
                        continue
                    f=allocate(local,L-Z,D-set(W),c,self.meter)
                    if f is None:
                        continue
                    record={"i":i,"j":j,"in":state,"out":out,"c":c,"epsilon":eps,
                            "incoming_L":sorted(L),"incoming_D":sorted(D),
                            "outgoing_L":list(R),"outgoing_D":list(W),"settled":f,
                            "settled_edges":local[4]+[(u,v) for u,ls in local[3].items() for v in ls],
                            "quota":{u:len(ls) for u,ls in local[3].items()}}
                    self.counts["local_feasible"]+=1
                    arrival=(*prefix,record)
                    self.meter.ops(40+20*sum(len(a["settled_edges"]) for a in arrival))
                    self.emit({"event":"local_positive","transition":record,
                               "holes":exposed_holes(arrival,self.view)})
                    child_result=self.solve(j,out,arrival) if out is not None else []
                    self.emit({"event":"local_suffix","i":i,"j":j,"in":state,"out":out,
                               "status":"POSITIVE" if child_result is not None else "EXHAUSTED"})
                    if child_result is None:
                        self.counts["local_dead"]+=1
                    else:
                        ans=[record,*child_result]
                    break
                if ans is not None:
                    break
            if ans is not None:
                break
        self.memo[key]=ans
        self.emit({"event":"state_finish","i":i,"state":state,"status":"POSITIVE" if ans is not None else "EXHAUSTED"})
        self.in_progress.pop()
        return ans
