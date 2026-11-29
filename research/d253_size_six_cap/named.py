"""Independent target generation and exact original/fold endpoint audit."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations_with_replacement

from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from . import audit, model


BASE_CORE = (("L3",10,10),("L4",2,1),("L6",3,0),("H3",5,2),("H1",4,5),("H4",0,6),
             ("H5",1,4),("L1",6,8),("L2",8,9),("L5",9,7),("L7",7,3))
P1 = (("L4","LL",2,1),("L3","UU",7,7),("L1","UU",3,5),("L2","UU",5,6),
      ("L7","UU",6,2),("L8","UU",4,-1),("H1","LU",6,0),("H2","LU",1,4),
      ("H3","LU",3,1),("H4","LU",0,3))
P3 = (
    ("L1","LL",0,2),("L2","LL",3,4),("L3","LL",5,5),("L4","LL",7,6),
    ("L1","UU",18,20),("L1","UU",16,18),("L2","UU",20,21),("L2","UU",21,22),
    ("L3","UU",12,12),("L4","UU",15,14),("L7","UU",11,7),("L8","UU",22,17),
    ("H1","LU",14,8),("H1","LU",11,11),("H2","LU",6,15),("H2","LU",8,13),
    ("H3","LU",1,19),("H3","LU",4,16),("H4","LU",9,10),("H4","LU",10,9),
    ("H1","UL",13,9),("H2","UL",14,7),("H3","UL",17,3),("H4","UL",19,0),
    ("L4","LL",2,1),("L3","UU",23,23),
)
CORE_R = ("L1","H1","L3","H3","L4","H4","H5","L6","L7")


def target(i,left,right,restore=0):
    def profile(l,r,p,t):
        return [[p],l+[1],r+[1]*9+[restore]*8*bool(restore),[t]]
    lift=lambda s:[v+2+2*(v==5) for v in s]
    profiles=[profile(list(left),list(right),1,1),profile(lift(left),lift(right),7,5)]
    hashes=[[identity(original(p)),identity(original(p[::-1]))] for p in profiles]
    return {"id":i,"cap":[left,right],"profiles":profiles,"graph_digests":hashes,"restore":restore}


def freeze():
    targets=[]
    for a in range(1,12,2):
        for left in combinations_with_replacement((1,3,5),a):
            for right in combinations_with_replacement((1,3,5),11-a):
                if 1 in left+right:
                    targets.append(target(len(targets),left,right))
    hard=[t["id"] for t in targets if sorted(t["cap"][0]+t["cap"][1])
          in ([1]*10+[5],[1]+[5]*10)]
    units=[t["id"] for t in targets if set(t["cap"][0]+t["cap"][1])=={1}]
    extra=[target(f"return-P{q}",(1,), (1,)*10,q) for q in (1,3)]
    assert (len(targets),len(hard),len(units))==(2002,22,6)
    return {"schema":"lcl.d253.originals.v1","types":targets,"hard":hard,"units":units,"controls":extra}


def shift(h,value):
    return h[0]+str(int(h[1:])+value)


def core_seed(t):
    g=t-1
    rows=[(h,i+g*(i>=5),w+g*(w>=3),0) for h,i,w in BASE_CORE]
    rows.extend(("L5",5+j,3+j,j+1) for j in range(g))
    return rows


def append_packet(old,fresh,n,width,returns):
    f=len(old)
    old_anchors={f"L{3+width}":("L3",f-1,f-1,0),f"L{4+width}":("L4",2,1,0)}
    if not set(old_anchors.values())<=set(old):
        raise ValueError("physical inherited anchor missing")
    rows=[(shift(h,width),x+n,y+n-width,e) for h,x,y,e in old
          if (h,x,y,e) not in old_anchors.values()]
    slots=defaultdict(list)
    for h,x,y in fresh:
        slots[h].append((x,y))
    replacements=[]
    for h,coords in slots.items():
        if h in old_anchors:
            if len(coords)!=1:
                raise ValueError("one inherited row required")
            replacements.append((h,*coords[0],0))
        else:
            anchor=(2,1) if h=="L4" else (f+2*n-1,)*2 if h=="L3" else None
            positions=sorted(coords,key=lambda row:(not(returns and row==anchor),row))
            rows.extend((h,x,y,e) for e,(x,y) in enumerate(positions))
    if {h for h,*_ in replacements}!=set(old_anchors):
        raise ValueError("replacement identities")
    return rows+replacements,replacements


def exact_rows(rows,charge,returning=False):
    f=len(rows)
    charge(7*f)
    if sorted(x for _,x,_,_ in rows)!=list(range(f)) or sorted(y for _,_,y,_ in rows)!=list(range(f)):
        raise ValueError("joined exact palettes")
    for h,x,y,e in rows:
        k=int(h[1:])
        if not (y-x==3-k if h.startswith("L") else x+y==f-1-k):
            raise ValueError("joined exact normalized equation")
    if returning and not {("L3",f-1,f-1,0),("L4",2,1,0)}<=set(rows):
        raise ValueError("actual returned identities")


def variant(t,q,mask,cap,stage,checker,charge):
    p=t["profiles"][stage]
    rows=core_seed(p[3][0])
    exact_rows(rows,charge,True)
    caproles=model.cap_roles(mask)
    names={"L3":"b:0:0"}
    for side,hosts in enumerate(caproles,1):
        available=list(range(len(t["cap"][side-1])))
        for h in hosts:
            j=next((j for j in available if p[side][j]==q[h]), None)
            if j is None:
                raise ValueError("wrong physical cap side or value")
            available.remove(j)
            names[h]=f"b:{side}:{j}"
        if available:
            raise ValueError("unused real cap interior")
    core_names={"L2":f"b:1:{len(t['cap'][0])}","L5":"b:3:0"}
    start=len(t["cap"][1])
    core_names.update({h:f"b:2:{start+j}" for j,h in enumerate(CORE_R)})
    log=[]
    if t["restore"]:
        r=t["restore"]
        f=len(rows)
        packet=[(h,x+f*(tag[0]=="U"),y+f*(tag[1]=="U")) for h,tag,x,y in (P1 if r==1 else P3)]
        rows,log=append_packet(rows,packet,4*r,4,True)
        exact_rows(rows,charge,True)
        core_names={shift(h,4):name for h,name in core_names.items()}
        for k in range(1,5):
            core_names[f"L{k}"]=f"b:2:{start+9+2*(k-1)}"
            core_names[f"H{k}"]=f"b:2:{start+10+2*(k-1)}"
    n=model.size(q)
    u=len(rows)+2*n-6
    rows,replacements=append_packet(rows,[(h,u-x if a else x,u-y if b else y) for h,a,x,b,y in cap],
                                    n,6,False)
    names.update({shift(h,6):name for h,name in core_names.items()})
    g=(p[0][0]-1)//2
    f=len(rows)
    rows=[(h,x+g,y+g,e) for h,x,y,e in rows]
    rows.extend(("L3",x,x,j+1) for j,x in enumerate((*range(g),*range(f+g,f+2*g))))
    exact_rows(rows,charge)
    graph,rev = original(p),original(p[::-1])
    m=len(graph["edges"])
    h=(len(p[1])+len(p[2])+3)//2
    if m+1>224 or m!=2*h+2+len(rows) or len(set(names.values()))!=len(names):
        raise ValueError("original size or role count")
    labs={"s:0":m-h+4,"s:1":0,"s:2":m,"s:3":h+2}
    for slot,name in names.items():
        k=int(slot[1:])
        labs[name]=k if slot.startswith("L") else m-k
    for slot,x,w,e in rows:
        name=names[slot]
        leaf=f"l:{name[2:]}:{e}"
        if leaf in labs or abs(h+3+x-labs[name])!=h+w:
            raise ValueError("actual endpoint or original terminal index")
        labs[leaf]=h+3+x
    backward={reverse(name):v for name,v in labs.items()}
    if {frozenset(reverse(v) for v in edge) for edge in graph["edges"]} != {frozenset(e) for e in rev["edges"]}:
        raise ValueError("physical reverse incidences")
    out={"role_names":names,"cap_replacements":replacements,"return_replacements":log,"rows":rows}
    for i,(g,piece,order) in enumerate(((graph,labs,(0,3)),(rev,backward,(3,0)))):
        key=t["graph_digests"][stage][i]
        if identity(g)!=key or set(piece)!=set(g["vertices"]) or sorted(piece.values())!=list(range(m+1)):
            raise ValueError("frozen original or label bijection")
        change={frozenset((f"s:{s}",f"b:{s}:0")):(f"s:{1 if s==0 else 2}",f"b:{s}:0") for s in order}
        if [abs(piece[f"s:{s}"]-piece[f"b:{s}:0"]) for s in order] != [
                abs(piece[x]-piece[y]) for x,y in change.values()][::-1]:
            raise ValueError("literal exterior exchange")
        spectra=[]
        for edges in (g["edges"],[change.get(frozenset(e),e) for e in g["edges"]]):
            charge(8*m)
            diffs=[abs(piece[x]-piece[y]) for x,y in edges]
            if sorted(diffs)!=list(range(1,m+1)):
                raise ValueError("actual full edge spectrum")
            spectra.append({"identity":identity(dict(g,edges=edges)),"differences":diffs,
                            "labeled":sha256(canonical([piece,sorted(sorted(e) for e in edges)])).hexdigest()})
        verdict=checker(g,piece,key)
        if not verdict["valid"] or verdict["edge_differences"]!=spectra[0]["differences"]:
            raise ValueError("protected original-target rejection")
        out[("original","reverse")[i]]={"labels":piece,"spectra":spectra}
    return out
