"""Named structural layouts, frozen targets and reusable symbolic suppliers."""
from itertools import product
from math import factorial

from research.d281_sibling_inflation import model as named

require = named.require
KINDS = ("U","E","O","UU","UE","UO","EE","EO","OO")
CONTEXTS = (("S",1,0),("P2",2,0),("P3",3,0),("M3",3,1))
WIDTH = {"U":1,"E":2,"O":3,"D":1}
LAYOUT = {"U":((1,),),"E":((2,),(1,1)),"O":((3,),(1,2)),"D":((1,),)}


def graph_record(profile):
    return {"profile":profile,"digests":[named.identity(named.original(p))
                                           for p in (profile,profile[::-1])]}


def case(context,k,host,kind,charge,key=None):
    targets=[]
    q=[WIDTH[x] if x!="D" else 0 for x in kind]
    for count in range(1,4):
        profile=[[] for _ in range(k)]
        profile[host]=q*count
        active=[j for j,x in enumerate(kind*count) if x in "EO"]
        combo=[p.copy() for p in profile]
        isolated=[]
        for j in active:
            combo[host][j]+=2
            only=[p.copy() for p in profile]
            only[host][j]+=2
            isolated.append(graph_record(only))
        require(len(named.original(combo)["vertices"])<=39,"named expanded ceiling")
        charge(sum(len(named.original(r["profile"])["vertices"])
                   for r in isolated)+2*len(named.original(combo)["vertices"]))
        targets.append({"base":graph_record(profile),"combined":graph_record(combo),"isolated":isolated})
    return {"id":key or context+"/"+kind,"K":k,"host":host,"kind":kind,"targets":targets}


def layouts(kind):
    yield from product(*(LAYOUT[x] for x in kind))


def roster(charge):
    cases=[case(c,k,h,x,charge) for c,k,h in CONTEXTS for x in KINDS]
    fixed={"cases":[case("F",1,0,"D",charge,"fixed-direct"),
                    case("F",1,0,"U",charge,"fixed-negative"),
                    case("F",2,0,"UO",charge,"fixed-odd-pair")]}
    fixed["heterogeneous"]=graph_record([[1,1]])
    fixed["cycle"]=[graph_record([[a,b]]) for a,b in ((12,4),(12,2),(4,2))]
    complete=prefix=visits=0
    maxima=(0,0)
    for row in cases:
        k=row["K"]
        for lay in layouts(row["kind"]):
            r=len(lay)+sum(map(len,lay))
            sizes=[factorial(k+j)//factorial(k) for j in range(r+1)]
            visits+=factorial(k)
            complete+=factorial(k)*sizes[-1]
            prefix+=factorial(k)*sum(sizes)
            maxima=max(maxima,(sizes[-1],sum(sizes)))
    permutations=sum(factorial(row["K"]) for row in cases)
    graphs=sum(2*(2+len(t["isolated"])) for c in cases+fixed["cases"] for t in c["targets"])
    require((len(cases),permutations,visits,complete,prefix,maxima)==
            (36,135,330,3_074_058,3_486_998,(60_480,68_185)) and graphs<=1100,
            "complete independently generated registry envelope")
    return {"cases":cases,"controls":fixed,"extra_fixed_graph_views":8,"census":{
        "registered":36,"raw_core_candidates":permutations,"raw_layouts":visits,
        "complete_local":complete,"prefix_local":prefix,"maxima":list(maxima),"frozen_graph_views":graphs}}


def instance(case,layout,copies):
    n=case["K"]
    edges=[(i,i+1,-1) for i in range(n-1)]
    widths=[1]*n
    info=[]
    for j in range(copies):
        for b,(kind,slots) in enumerate(zip(case["kind"],layout,strict=True)):
            index=j*len(layout)+b
            if kind=="D":
                token=len(widths)
                widths.append(slots[0])
                leaf=len(edges)
                edges.append((case["host"],token,token))
                info.append((index,kind,-1,[token],-1,[leaf]))
                continue
            center=len(widths)
            connector=len(edges)
            widths.append(1)
            edges.append((case["host"],center,-1))
            tokens=[]
            terminal_edges=[]
            for w in slots:
                token=len(widths)
                tokens.append(token)
                terminal_edges.append(len(edges))
                widths.append(w)
                edges.append((center,token,token))
            info.append((index,kind,center,tokens,connector,terminal_edges))
    require(len(widths)<=21 and sum(widths)<=27,"positive formal and baseline ceilings")
    return {"K":n,"widths":widths,"edges":edges,"groups":info}


def slope_steps(kind,widths):
    if kind not in "EO":
        return ((0,),)
    return ((2,),) if len(widths)==1 else ((2,0),(1,1),(0,2))


def vectors(x,dirs):
    n=len(dirs)
    for g,kind,_,tokens,_,_ in x["groups"]:
        if kind not in "EO":
            continue
        v=[0]*len(x["widths"])
        for i,d in zip(tokens,dirs[g%n],strict=True):
            v[i]=d
        yield v


def vertex_starts(order,w):
    got=[0]*len(w)
    cursor=0
    for v in order:
        got[v]=cursor
        cursor+=w[v]
    return got


def exact_rows(layout,word,edges,w,constant):
    starts=vertex_starts(word,w)
    pos={v:i for i,v in enumerate(word)}
    cursor=constant
    for i in edges:
        a,b,leaf=layout["edges"][i]
        if pos[a]>pos[b]:
            a,b=b,a
        if starts[b]-starts[a]-w[a]+constant!=cursor:
            return False
        cursor+=constant if leaf<0 else w[leaf]
    return cursor==sum(w)


def labels_for(case,layout,word,base_width,widths):
    got=vertex_starts(word,widths)
    labels={f"s:{i}":got[i] for i in range(case["K"])}
    for g,kind,c,slots,_,_ in layout["groups"]:
        branch=f"b:{case['host']}:{g}"
        if kind=="D":
            labels[branch]=got[slots[0]]
            continue
        labels[branch]=got[c]
        old_at=0
        new_at=sum(base_width[i] for i in slots)
        for i in slots:
            old=base_width[i]
            extra=widths[i]-old
            for offset,token in enumerate([*range(old_at,old_at+old),*range(new_at,new_at+extra)]):
                labels[f"l:{case['host']}:{g}:{token}"]=got[i]+offset
            old_at+=old
            new_at+=extra
    return labels


def add(*vs):
    return [sum(v) for v in zip(*vs,strict=True)]


def certificates(case,witness,meter):
    archive=[]
    for copies,(vkey,ekey) in enumerate(zip(("local","pair","triple"),
                                             ("local_edges","pair_edges","triple_edges"),strict=True),1):
        x=instance(case,witness["layout"],copies)
        vord,eord=witness[vkey],witness[ekey]
        base=x["widths"]
        dirs=list(vectors(x,witness["directions"]))
        target=case["targets"][copies-1]
        require(exact_rows(x,vord,eord,base,1) and all(exact_rows(x,vord,eord,d,0) for d in dirs),
                "exact accepted coefficient layout")

        def original(profile,w):
            return named.exact_pair(profile["profile"],labels_for(case,x,vord,base,w),profile["digests"],meter)
        meter.charge((1+len(dirs))*(len(vord)+len(eord)))
        archive.append({"base":original(target["base"],base),
                        "combined":original(target["combined"],add(base,*dirs)),
                        "isolated":[original(t,add(base,d)) for t,d in zip(target["isolated"],dirs,strict=True)]})
    return archive


def symbolic(case,charge):
    k,kind,host=case["K"],case["kind"],case["host"]
    if kind=="D":
        out={"core_labels":[0],"layout":[[1]],"directions":[[0]]}
        for copies,key in enumerate(("local","pair","triple"),1):
            out[key]=list(range(copies+1))
            out[key+"_edges"]=list(range(copies))
        return out
    if k==1 or kind not in {"UU","UO","OO"}:
        return None
    layout=[[1] if q=="U" else [1,2] for q in kind]
    dirs=[[0] if q=="U" else [1,1] for q in kind]
    positions=([0,1] if k==2 else [0,2,1] if host==0 else [1,0,2])
    out={"core_labels":positions,"layout":layout,"directions":dirs}
    for copies,key in enumerate(("local","pair","triple"),1):
        x=instance(case,layout,copies)
        groups=[]
        for i in range(copies):
            _,h,hc,hs,he,ht=x["groups"][2*i]
            _,l,lc,ls,le,lt=x["groups"][2*i+1]
            groups.append({"H":hc,"L":lc,"He":he,"Le":le,"ll":ls[:1] if l=="O" else [],
                           "lh":ls[-1:],"hl":hs[-1:],"hh":hs[:1] if h=="O" else [],
                           "lle":lt[:1] if l=="O" else [],"lhe":lt[-1:],"hle":ht[-1:],
                           "hhe":ht[:1] if h=="O" else []})
        j=1 if host==0 else 0
        central_v=[2] if k==3 and host==0 else []
        central_e=[1] if central_v else []
        final=[2] if k==3 and host==1 else []
        final_e=[1] if final else []
        v=[host,*[g["L"] for g in groups],
           *[z for g in groups for z in g["hl"]+g["ll"]],
           *central_v,*[z for g in reversed(groups) for z in g["lh"]+g["hh"]],
           j,*[g["H"] for g in reversed(groups)],*final]
        e=[*[g["Le"] for g in groups],
           *[z for g in groups for z in g["hhe"]+g["lle"]],
           *central_e,*[z for g in reversed(groups) for z in g["lhe"]+g["hle"]],
           0,*[g["He"] for g in reversed(groups)],*final_e]
        require(exact_rows(x,v,e,x["widths"],1) and all(exact_rows(x,v,e,d,0) for d in vectors(x,dirs)),
                "symbolic odd-pair arithmetic")
        out[key],out[key+"_edges"]=v,e
        charge(len(v)+len(e))
    return out
