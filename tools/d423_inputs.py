"""D423 exactly inherited topology freeze and independent shell candidates."""
import argparse
from itertools import combinations_with_replacement
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tools")]
from d422_inputs import INDEX,INDEX_SHA,base_graph,binding,encode,require,sha,write
from lcl.verify import _check_graph,verify_certificate

DOC=ROOT/"evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION"
ALLOC=ROOT/"runs/d423-shell-a40f"
FROZEN=ALLOC/"FROZEN_PRIVATE.json"
D422=ROOT/"runs/d422-orientation-b97e"
SOURCE_FREEZE_SHA="26536708feb7e3f4a225a52fb6217c25f15ea5ec239b5d7a4704fec0e5999ca9"
AUTHORITY="f15140c200c984b3e0792e50df583879aa53c511"
LIVE="cc78bbfedc29ebf145f075632b9e89a3d72f01e8"
PURPOSE="D423 exact inherited original and deletion topology freeze"
FIXTURE="D423 disposable mathematical or native qualification"
CASES=(11,38,46,62,91,111,12,110)
RHO="@D423:rho"
TOPO_OPS=2_500_000
SHELL_CAP=32
ATTEMPT_CAP=512
FRAME_OPS=6_000_000

def load(path):
    import json
    return json.loads(path.read_bytes())

def freeze():
    require(sha(INDEX)==INDEX_SHA and sha(D422/"FROZEN_PRIVATE.json")==SOURCE_FREEZE_SHA,"Prior immutable topology identity differs")
    prior=load(D422/"FROZEN_PRIVATE.json")
    require(len(prior["logs"])==24 and set(prior["originals"])=={str(n) for n in CASES},"Inherited scope differs")
    rows=[]
    for case in CASES:
        q=prior["originals"][str(case)]
        result=_check_graph(q)
        require(result["valid"] and result["n"]<=21,"Invalid inherited original")
        rows.append(dict(key=f"case:{case}:direct",route="D",Q=q))
    for row in prior["logs"]:
        original=prior["originals"][str(row["case"])]
        expected=binding(original,row["deleted"])
        require(all(row[k]==v for k,v in expected.items()) and len(row["Q"]["vertices"])<=19,
                "Inherited actual deletion shape differs")
        rows.append(dict(key=row["id"],route="IJ",Q=row["Q"],original=original,deleted=row["deleted"],
                         restored=row["restored"],kind=row["kind"]))
    ident=write(FROZEN,dict(purpose=PURPOSE,inherited_sha=SOURCE_FREEZE_SHA,rows=rows))
    projection=[dict(key=row["key"],route=row["route"],order=len(row["Q"]["vertices"]),
                     named_graph_digest=_check_graph(row["Q"])["graph_digest"])
                for row in rows]
    write(DOC/"FROZEN_PUBLIC.json",dict(sha256=ident,private=FROZEN.relative_to(ROOT).as_posix(),
                                      inherited=SOURCE_FREEZE_SHA,index=INDEX_SHA,rows=projection))

def adjacency(q):
    adj={v:[] for v in q["vertices"]}
    for u,v in q["edges"]:
        adj[u].append(v)
        adj[v].append(u)
    return {v:tuple(sorted(a)) for v,a in adj.items()}

def nonleaf(adj):
    return {v for v,a in adj.items() if len(a)>=2}

def induced(q,names):
    return base_graph(names,[e for e in q["edges"] if set(e)<=names])

def core_path(q):
    adj=adjacency(q)
    c=nonleaf(adj)
    if not c:
        return sorted(adj)[:1]
    if len(c)==1:
        return list(c)
    links={v:tuple(a for a in adj[v] if a in c) for v in c}
    if any(len(a)>2 for a in links.values()):
        return None
    ends=sorted(v for v,a in links.items() if len(a)==1)
    if len(ends)!=2:
        return None
    order=[ends[0]]
    while order[-1]!=ends[1]:
        a=[x for x in links[order[-1]] if len(order)==1 or x!=order[-2]]
        if len(a)!=1:
            return None
        order.append(a[0])
    return order if len(order)==len(c) else None

def tree_path(adj,start,end):
    queue=[start]
    parent={start:None}
    for v in queue:
        if v==end:
            path=[]
            while v is not None:
                path.append(v)
                v=parent[v]
            return path[::-1]
        for w in adj[v]:
            if w not in parent:
                parent[w]=v
                queue.append(w)
    raise ValueError("Unconnected physical tree")

def shell_offers(q):
    adj=adjacency(q)
    c=nonleaf(adj)
    if c:
        yield "whole-core",c
    core={v:[u for u in adj[v] if u in c] for v in c}
    for a,z in combinations_with_replacement(sorted(c),2):
        path=set(tree_path(core,a,z))
        yield "core-path",path
        yield "core-neighborhood",path|{u for v in path for u in core[v]}
    for center in sorted(adj):
        leaves=[v for v in adj[center] if len(adj[v])==1]
        for third in adj[center]:
            others=[v for v in leaves if v!=third]
            if len(others)>=2:
                yield "safe-star",{center,third,*others[:2]}
    for terminal in sorted(v for v in adj if len(adj[v])==1):
        mid=adj[terminal][0]
        if len(adj[mid])!=2:
            continue
        nxt=next(v for v in adj[mid] if v!=terminal)
        cont=[v for v in adj[nxt] if v!=mid]
        if cont:
            yield "terminal-path",{terminal,mid,nxt,cont[0]}

def contract(q,names):
    require(RHO not in q["vertices"],"Auxiliary root collision")
    ext=set(q["vertices"])-names
    adj=adjacency(q)
    remaining=set(ext)
    parts=[]
    while remaining:
        head=min(remaining)
        remaining.remove(head)
        stack=[head]
        component=[]
        boundary=[]
        while stack:
            v=stack.pop()
            component.append(v)
            for u in adj[v]:
                if u in names:
                    boundary.append((u,v))
                elif u in remaining:
                    remaining.remove(u)
                    stack.append(u)
        require(len(boundary)==1,"A shell component lacks exactly one physical boundary")
        host,attach=boundary[0]
        parts.append(dict(names=sorted(component),host=host,attachment=attach))
    q_edges=[e for e in q["edges"] if set(e)<=ext]
    k=base_graph(ext|{RHO},q_edges+[[RHO,x["attachment"]] for x in parts])
    return k,parts

def select_shells(q,meter):
    eligible=[]
    seen=set()
    offered=[]
    n=len(q["vertices"])
    capped=False
    for origin,names in shell_offers(q):
        if len(offered)==ATTEMPT_CAP:
            capped=True
            break
        meter.tick(4*n*n)
        key=tuple(sorted(names))
        record=dict(origin=origin,names=key)
        offered.append(record)
        if key in seen:
            record["status"]="DUPLICATE"
            continue
        seen.add(key)
        h=induced(q,names)
        if not 1<=len(h["edges"])==len(names)-1 or len(names)==n or core_path(h) is None:
            record["status"]="SHELL_INELIGIBLE"
            continue
        k,parts=contract(q,names)
        if core_path(k) is None:
            record["status"]="QUOTIENT_NOT_CATERPILLAR"
            continue
        stratum=(len(h["edges"]),len({x["host"] for x in parts}),sum(len(x["names"])>1 for x in parts))
        candidate=dict(origin=origin,H=h,K=k,parts=parts,stratum=stratum,attempt=len(offered)-1)
        record["status"]="ELIGIBLE"
        eligible.append(candidate)
    selected=[]
    if eligible and eligible[0]["origin"]=="whole-core":
        selected.append(eligible.pop(0))
    strata={}
    for item in sorted(eligible,key=lambda x:x["H"]["vertices"]):
        strata.setdefault(item["stratum"],[]).append(item)
    while len(selected)<SHELL_CAP and any(strata.values()):
        for key in sorted(strata):
            if strata[key] and len(selected)<SHELL_CAP:
                selected.append(strata[key].pop(0))
    return dict(attempts=offered,attempt_cap=capped,eligible=sum(x["status"]=="ELIGIBLE" for x in offered),
                selected=selected)

def sweeps(q,meter):
    spine=core_path(q)
    require(spine is not None,"D290 requires an actual caterpillar")
    adj=adjacency(q)
    if len(adj)==2:
        spine=sorted(adj)
    spine_names=set(spine)
    distinct=set()
    result=[]
    for direction,order in enumerate((spine,list(reversed(spine)))):
        for flipped in (False,True):
            meter.tick(24*len(adj)**2)
            f={order[0]:0}
            lo,hi=1,len(adj)-1
            left=True
            last=None
            for i,v in enumerate(order):
                leaves=sorted((w for w in adj[v] if w not in spine_names),reverse=flipped)
                moves=leaves+order[i+1:i+2]
                for w in moves:
                    f[w]=hi if left else lo
                    last=(v,w)
                    if left:hi-=1
                    else:lo+=1
                left=not left
            signature=tuple(f[v] for v in q["vertices"])
            if signature in distinct:
                continue
            distinct.add(signature)
            require(verify_certificate(q,f)["valid"],"D290 exact old palette failed")
            a=min(f[v] for v in last)+1 if last else 1
            require(all((f[u]<a)!=(f[v]<a) for u,v in q["edges"]),"Actual alpha sweep failed")
            result.append(dict(labels=f,cut=a,direction=direction,reverse_leaves=flipped))
    return result

def independent_frames(selected,meter):
    for shell in selected["selected"]:
        shell["h_maps"]=sweeps(shell["H"],meter)
        shell["g_maps"]=sweeps(shell["K"],meter)
    return selected

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    freeze()
