"""Physical consumer and independent named original, fold and reversal audit."""
from collections import Counter
from hashlib import sha256
import json

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse

from . import audit
from .model import INTERIOR, PAIRS


def match(q,mask,target):
    if type(mask) is not int or not 0<=mask<8:
        raise ValueError("invalid whole pair side mask")
    sides=[["H3"],[]]
    for k,roles in enumerate(PAIRS):
        sides[0 if mask & 1<<k else 1].extend(roles)
    result={"b:0:0":"L3","b:3:0":"L9"}
    for i,(roles,vals) in enumerate(zip(sides,target["cap"],strict=True),1):
        if Counter(q[h] for h in roles)!=Counter(vals):
            raise ValueError("wrong actual side or cap demand")
        for j,value in enumerate(vals):
            h=next(h for h in roles if q[h]==value)
            roles.remove(h)
            result[f"b:{i}:{j}"]=h
    l,r=map(len,target["cap"])
    result[f"b:1:{l}"]="L6"
    for j,h in enumerate(("L5","H5","L7","H7","L8","H8","H9","L10","L11"),r):
        result[f"b:2:{j}"]=h
    return result


def verify_assignment(roles,q,mask,target):
    physical={h:int(name.split(":")[1]) for name,h in roles.items()}
    if len(physical)!=len(roles) or physical.get("H3")!=1:
        raise ValueError("role multiplicity or wrong left single")
    for k,(a,b) in enumerate(PAIRS):
        side=1 if mask & 1<<k else 2
        if (physical.get(a)!=side or physical.get(b)!=side):
            raise ValueError("a cap pair crossed its side")
    for name,h in roles.items():
        sec,j=map(int,name.split(":")[1:])
        if h in INTERIOR and (j>=len(target["cap"][sec-1]) or q[h]!=target["cap"][sec-1][j]):
            raise ValueError("wrong actual assigned cap quota")


def source_rows(path,charge):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!="1479e75b510ea7ea248f80fc4bd6a2ac3a4844fd550ff38c0a8b27893703c97e":
        raise ValueError("D242 unit source identity")
    doc=json.loads(raw)
    out=tuple((side+str(k),i[1],w[1]) for (side,k),i,w in doc["rows"])
    charge(5*len(out))
    if (len(out)!=11 or ("L4",2,1) not in out or ("L3",10,10) not in out
            or Counter(i for _,i,_ in out)!=Counter(range(11))
            or Counter(w for _,_,w in out)!=Counter(range(11))):
        raise ValueError("actual fixed S2 source")
    for h,i,w in out:
        k=int(h[1:])
        center=k if h.startswith("L") else 25-k
        if abs(9+i-center)!=6+w:
            # Numerical source has g=6, F=11 and m=25.
            raise ValueError("source endpoint equality")
    return out


def lift(rows,core,n,charge):
    charge(len(core)+len(rows))
    carried=[(f"{h[0]}{int(h[1:])+4}",i+n,w+n-4)
             for h,i,w in core if (h,i,w) not in (("L4",2,1),("L3",10,10))]
    offset=11+2*n-4
    carried.extend((h,offset-x if a else x,offset-y if b else y) for h,a,x,b,y in rows)
    return carried


def one_variant(cap,quota,core,roles,graph,reflected_graph,checker,charge):
    n,_=audit.verify(cap,quota,charge,need=False)
    all_rows=lift(cap,core,n,charge)
    m=len(graph["edges"])
    if len(all_rows)!=m-22:
        raise ValueError("fixed original size")
    charge(5*len(all_rows)+m)
    if (Counter(i for _,i,_ in all_rows)!=Counter(range(len(all_rows)))
            or Counter(w for _,_,w in all_rows)!=Counter(range(len(all_rows)))):
        raise ValueError("full terminal palettes")
    terminal={}
    for h,i,w in all_rows:
        terminal.setdefault(h,[]).append((i,w))
    labels={"s:0":m-6,"s:1":0,"s:2":m,"s:3":12}
    for named,h in roles.items():
        sec,idx=map(int,named.split(":")[1:])
        k=int(h[1:])
        center=k if h.startswith("L") else m-k
        labels[named]=center
        if len(terminal[h])!=graph["profile"][sec][idx]:
            raise ValueError("named count")
        for e,(i,w) in enumerate(sorted(terminal[h])):
            z=i+13
            if abs(center-z)!=w+10:
                raise ValueError("lifted terminal endpoint")
            labels[f"l:{sec}:{idx}:{e}"]=z
    revlabels={reverse(v):w for v,w in labels.items()}
    edges_reversed=sorted(sorted(reverse(v) for v in edge) for edge in graph["edges"])
    if edges_reversed!=sorted(sorted(edge) for edge in reflected_graph["edges"]):
        raise ValueError("actual reversed physical graph")
    out={}
    for tag,g,lab in (("original",graph,labels),("reversal",reflected_graph,revlabels)):
        original_edges=[tuple(edge) for edge in g["edges"]]
        fold=[{("s:0","b:0:0"):("s:1","b:0:0"),("s:3","b:3:0"):("s:2","b:3:0")}.get(e,e)
              for e in original_edges]
        old=[abs(lab[f"s:{i}"]-lab[f"b:{i}:0"]) for i in (0,3)]
        inner=[abs(lab[f"s:{j}"]-lab[f"b:{i}:0"]) for i,j in ((0,1),(3,2))]
        if old!=inner[::-1] or sorted(old)!=[3,m-9]:
            raise ValueError("literal alternate exterior exchange")
        for variant,edges in ((tag,original_edges),("fold-"+tag,fold)):
            charge(7*m)
            actual=[abs(lab[u]-lab[v]) for u,v in edges]
            if (set(lab)!=set(g["vertices"]) or sorted(lab.values())!=list(range(m+1))
                    or sorted(actual)!=list(range(1,m+1))):
                raise ValueError("actual named spectrum")
            key=identity(dict(g,edges=edges))
            if variant==tag:
                verdict=checker(g,lab,key)
                if not verdict["valid"] or verdict["edge_differences"]!=actual:
                    raise ValueError("protected original checker disagreement")
            out[variant]={"graph":key,"labels_and_edges":sha256(canonical(
                {"labels":lab,"edges":sorted(sorted(e) for e in edges)})).hexdigest(),
                "edge_spectrum_in_graph_order":actual}
    return {"labels":labels,"reversal_labels":revlabels,"spectra":out,"edges":m}


def certificate(target,q,mask,rows,changed,newq,core,check,charge):
    roles=match(q,mask,target)
    verify_assignment(roles,q,mask,target)
    result={"roles":roles,"type":target["id"],"side_mask":mask}
    for name,packet,demands in (("base",rows,q),("lifted",changed,newq)):
        sections=target[name]
        charge(2*(22+sum(sum(x) for x in sections)))
        graph=original(sections)
        rev=original(sections[::-1])
        result[name]=one_variant(packet,demands,core,roles,graph,rev,check,charge)
    return result
