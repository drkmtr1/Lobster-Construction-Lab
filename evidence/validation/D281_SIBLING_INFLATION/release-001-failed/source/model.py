"""Actual sibling identities, named registry, and exact rank reconstruction."""
from collections import Counter
from itertools import product
from math import factorial

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import identity, original
from research.d279_two_axis_skew.model import require


def rename(v, s):
    name=v.split(":")
    name[1]=str(s-1-int(name[1]))
    return ":".join(name)


def groups(profile):
    result=[]
    for i, section in enumerate(profile):
        zeros=[f"b:{i}:{j}" for j,q in enumerate(section) if not q]
        if zeros:
            result.append([f"s:{i}",zeros])
        for j,q in enumerate(section):
            if q:
                result.append([f"b:{i}:{j}",[f"l:{i}:{j}:{k}" for k in range(q)]])
    return result


def increased(profile, gs, mask):
    out=[list(sec) for sec in profile]
    for index,(parent,tokens) in enumerate(gs):
        if not mask>>index&1:
            continue
        ids=parent.split(":")
        s=int(ids[1])
        if ids[0]=="s":
            out[s].extend((0,0))
        else:
            out[s][int(ids[2])]+=2
    return out


def adjacency(graph):
    out={v:[] for v in graph["vertices"]}
    for u,v in graph["edges"]:
        out[u].append(v)
        out[v].append(u)
    return out


def is_caterpillar(graph):
    adj=adjacency(graph)
    return all(sum(len(adj[u])>1 for u in nbr)<=2 for nbr in adj.values() if len(nbr)>1)


def caterpillar(graph):
    adj=adjacency(graph)
    path={v:[u for u in nbr if len(adj[u])>1] for v,nbr in adj.items() if len(nbr)>1}
    require(path and all(len(a)<=2 for a in path.values()),"independent nonleaf path")
    cur=next(v for v in path if len(path[v])<=1)
    prev=None
    colors={cur:0}
    high=len(graph["edges"])
    low=0
    labels={cur:0}
    low+=1
    while cur is not None:
        following=next((v for v in path[cur] if v!=prev),None)
        ordered=[v for v in adj[cur] if len(adj[v])==1]+([following] if following else [])
        for v in ordered:
            c=1-colors[cur]
            colors[v]=c
            if c==0:
                labels[v]=low
                low+=1
            else:
                labels[v]=high
                high-=1
        prev,cur=cur,following
    return labels


def frozen_entry(key, profile, charge, ceiling=18):
    g=original(profile)
    gs=groups(profile)
    dispositions=[]
    for mask in range(1<<len(gs)):
        dest=increased(profile,gs,mask)
        graph=original(dest)
        charge(8*len(graph["vertices"]))
        require(len(graph["vertices"])<=ceiling,"prescribed expanded order")
        dispositions.append([identity(graph),identity(original(dest[::-1]))])
    return {"key":key,"profile":profile,"groups":gs,"graph_orders":len(g["vertices"]),
            "targets":dispositions,"caterpillar":is_caterpillar(g),
            "star_obstruction":profile==[[1,1,1]]}


def roster(charge):
    options=[(u,v,z) for u,v,z in product(range(4),range(4),range(3)) if u+v<=3]
    def rows(s, remaining, order, used):
        if not s:
            yield []
            return
        for u,v,z in options:
            if u+v<=remaining and 2*u+3*v+z<=order and used+(z>0)<=2:
                for tail in rows(s-1,remaining-u-v,order-2*u-3*v-z,used+(z>0)):
                    yield [[1]*u+[2]*v+[0]*z,*tail]
    cases=[]
    for s in range(1,6):
        for p in rows(s,3,8-s,0):
            if any(q>0 for sec in p for q in sec):
                cases.append(frozen_entry(f"seed-{len(cases):03d}",p,charge))
    counts=Counter(e["graph_orders"] for e in cases)
    by_spine=Counter(len(e["profile"]) for e in cases)
    require(len(cases)==324 and counts==dict(zip(range(3,9),(1,4,12,32,82,193),strict=True))
            and by_spine==dict(zip(range(1,6),(17,71,111,90,35),strict=True))
            and sum(all(len(g[1])==1 for g in e["groups"]) for e in cases)==159
            and sum(len(e["targets"]) for e in cases)==1776,"exact registry arithmetics")
    require(sum(sum(factorial(n)//factorial(n-k) for k in range(n+1))*v for n,v in counts.items())==22_343_205
            and sum(factorial(n)*v for n,v in counts.items())==8_219_622,"exact unpruned maxima")
    controls={
        "paired-star": [[2,0,0]],
        "opposite-siblings": [[2],[2]],
        "empty-and-direct": [[0,0],[],[1]],
        "ordinary-star": [[1,1,1]],
        "M11": [[1],[1]],
        "M-run": [[1],[1],[1],[1]],
    }
    return {"cases":cases,"fixed":{key:frozen_entry(key,p,charge,256) for key,p in controls.items()}}


def columns(graph, gs, labels, charge):
    edges=[tuple(sorted((labels[u],labels[v]))) for u,v in graph["edges"]]
    out={}
    for parent,tokens in gs:
        for t in tokens:
            p=labels[t]
            d=abs(p-labels[parent])
            charge(len(edges))
            out[t]=[int(a<p<b)-int(d<b-a) for a,b in edges]
    return out


def widths_for(gs, cols):
    result={}
    for i,(_,tokens) in enumerate(gs):
        zero=next((t for t in tokens if not any(cols[t])),None)
        if zero is not None:
            result[i]={zero:2}
        elif len(tokens)==2 and all(a==-b for a,b in zip(*(cols[t] for t in tokens),strict=True)):
            result[i]=dict.fromkeys(tokens,1)
    return result


def exact_label(graph, labels, digest, meter):
    require(identity(graph)==digest,"exact caller-retained graph")
    n=len(graph["vertices"])
    require(set(labels)==set(graph["vertices"]) and all(type(v) is int for v in labels.values())
            and sorted(labels.values())==list(range(n)),"actual vertex palette")
    diffs=[abs(labels[u]-labels[v]) for u,v in graph["edges"]]
    require(sorted(diffs)==list(range(1,n)),"actual edge spectrum")
    meter.charge(12*n)
    meter.named+=1
    require(meter.named<=meter.limits["named_evaluations"],"exact protected checker budget")
    checked=verify_certificate(graph,labels,expected_graph_digest=digest)
    require(checked["valid"] and checked["edge_differences"]==diffs,"unchanged original-target checker")
    return {"labels":labels,"differences":diffs,"digest":digest}


def exact_pair(profile, labels, digests, meter):
    reverse={rename(v,len(profile)):val for v,val in labels.items()}
    return [exact_label(original(p),lab,seal,meter)
            for p,lab,seal in zip((profile,profile[::-1]),(labels,reverse),digests,strict=True)]


def inflate(base, target, gs, labels, widths, charge):
    old=original(base)
    new=original(target)
    require(gs==groups(base),"exact original sibling groups and parents")
    selected={t:p for p,tokens in gs for t in tokens}
    require(widths.keys()<=selected.keys() and all(type(g) is int and g>=0 for g in widths.values()),
            "explicit nonnegative integral token widths")
    cols=columns(old,gs,labels,charge)
    require(not any(sum(widths.get(t,0)*col[row] for t,col in cols.items()) for row in range(len(old["edges"]))),
            "same-seed exact inflation kernel")
    new_groups=dict(groups(target))
    token_blocks={}
    extra_edges=[]
    for p,tokens in gs:
        actual=new_groups[p]
        require(actual[:len(tokens)]==tokens and len(actual)-len(tokens)==sum(widths.get(t,0) for t in tokens),
                "exact sibling sizes and original identities")
        extra=len(tokens)
        for t in tokens:
            g=widths.get(t,0)
            token_blocks[t]=[t,*actual[extra:extra+g]]
            extra+=g
            extra_edges.extend((p,v) for v in token_blocks[t][1:])
    require({frozenset(e) for e in new["edges"]}=={frozenset(e) for e in (*old["edges"],*extra_edges)},
            "exact expanded original incidences")
    out={}
    starts={}
    for v in sorted(labels,key=labels.get):
        block=token_blocks.get(v,[v])
        starts[v]=len(out)
        for new_name in block:
            require(new_name not in out,"distinct actual sibling names")
            out[new_name]=len(out)
    increase=0
    for u,v in sorted(old["edges"],key=lambda e:abs(labels[e[0]]-labels[e[1]])):
        d=abs(labels[u]-labels[v])
        t=next((x for x in (u,v) if x in token_blocks),None)
        p=v if t==u else u
        diffs=[abs(out[p]-out[x]) for x in token_blocks[t]] if t else [abs(out[u]-out[v])]
        g=widths.get(t,0)
        require(sorted(diffs)==list(range(d+increase,d+increase+1+g)),"exact edge block interval")
        increase+=g
        charge(len(diffs)+1)
    require(set(out)==set(new["vertices"]),"complete target identity")
    return out,token_blocks,cols


def witness(entry, mask, labels, meter, widths=None):
    p,gs=entry["profile"],entry["groups"]
    if widths is None:
        ops=widths_for(gs,columns(original(p),gs,labels,meter.charge))
        require(all(i in ops for i in range(len(gs)) if mask>>i&1),"same-seed selected support")
        widths={t:g for i,op in ops.items() if mask>>i&1 for t,g in op.items()}
    t=increased(p,gs,mask)
    out,blocks,cols=inflate(p,t,gs,labels,widths,meter.charge)
    return {"mask":mask,"widths":widths,"blocks":blocks,"columns":cols,
            "base":exact_pair(p,labels,entry["targets"][0],meter),
            "expanded":exact_pair(t,out,entry["targets"][mask],meter)}
