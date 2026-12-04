"""Freeze named physical sources and every target log before binding source labels."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/"D337_CORE_FIBER_REPAIR"))
from fiber import make_case, read, require, save, sha, verifier

D321=HERE.parent/"D321_SAME_ORDER_CORE_DESCENT"/"PROOFS.md"
D_ORDER=("p0","p1","p2","p3","p4","v","L0","L4","Lv")
D_EDGES=(("p0","p1"),("p1","p2"),("p2","p3"),("p3","p4"),("p2","v"),
         ("p0","L0"),("p4","L4"),("v","Lv"))
D_ROWS=(("D-v","p2","v","Lv",(2,8,0,4,6,5,1,3,7)),
        ("D-p0","p1","p0","L0",(1,8,0,4,2,6,3,5,7)),
        ("D-p4","p3","p4","L4",(2,4,0,8,1,6,5,3,7)))


def bound(names,edges,reverse,check,key):
    original={"vertices":list(names),"edges":[list(e) for e in edges]}
    reflected={"vertices":[reverse[x] for x in reversed(names)],
               "edges":[[reverse[b],reverse[a]] for a,b in reversed(edges)]}
    a=check.verify_graph(original)
    b=check.verify_graph(reflected)
    row={"id":key,"original":original,"reverse":reflected,"reversal":reverse,
         "digest":a["graph_digest"],"reverse_digest":b["graph_digest"]}
    make_case(row,check)
    return row


def geometry(key,names,edges,u,v,eligible,reverse,check,spine,groups):
    src=bound(names,edges,reverse,check,key)
    require(tuple(eligible)==tuple(sorted(eligible)) and v not in eligible,"INVALID_MOVABLE_ORDER")
    degree={x:0 for x in names}
    incident={}
    for i,(x,y) in enumerate(edges):
        degree[x]+=1
        degree[y]+=1
        if x==u:
            incident[y]=i
        if y==u:
            incident[x]=i
    require(v in incident and degree[v]==1 and all(w in incident and degree[w]==1 for w in eligible),
            "NOT_ACTUAL_DONOR_SIBLINGS")
    targets=[]
    for mask in range(1<<len(eligible)):
        es=list(edges)
        logs=[]
        for j,w in enumerate(eligible):
            if (mask>>j)&1:
                i=incident[w]
                a,b=edges[i]
                new=(v,b) if a==u else (a,v)
                es[i]=new
                logs.append({"edge":i,"removed":[a,b],"inserted":list(new),"pendant":w})
        target=bound(names,es,reverse,check,f"{key}-{mask}")
        targets.append({"mask":mask,"graph":target,"moves":logs})
    eligible_rows=[incident[w] for w in eligible]
    return {"key":key,"source":src,"u":u,"v":v,"movable":eligible,"eligible_edges":eligible_rows,
            "spine":list(spine),"groups":groups,"targets":targets}


def linear_case(key,quota,donor,check):
    spine=[f"p{i}" for i in range(5)]
    groups={p:[f"leaf:{i}:{j}" for j in range(q)] for i,(p,q) in enumerate(zip(spine,quota,strict=True))}
    names=spine+[w for p in spine for w in groups[p]]
    edges=list(zip(spine,spine[1:]))+[(p,w) for p in spine for w in groups[p]]
    reverse={p:spine[4-i] for i,p in enumerate(spine)}
    reverse.update({w:f"leaf:{4-i}:{j}" for i,p in enumerate(spine) for j,w in enumerate(groups[p])})
    u=spine[donor]
    return geometry(key,names,edges,u,groups[u][0],groups[u][1:],reverse,check,spine,groups)


def graphs():
    check=verifier()
    out=[linear_case("A",(1,5,0,2,1),1,check),linear_case("B",(0,2,4,1,1),2,check)]
    direct=[f"direct:{i}" for i in range(5)]
    branch=[f"b{i}" for i in range(3)]
    tips=[f"t{i}" for i in range(3)]
    names=["hub",*branch,*tips,*direct]
    edges=[("hub",b) for b in branch]+list(zip(branch,tips,strict=True))+[("hub",l) for l in direct]
    reverse={"hub":"hub"}|{b:branch[2-i] for i,b in enumerate(branch)}|{t:tips[2-i] for i,t in enumerate(tips)}
    reverse.update({x:direct[4-i] for i,x in enumerate(direct)})
    out.append(geometry("C",names,edges,"hub",direct[0],direct[1:],reverse,check,["hub"],{"hub":direct}))
    rev={x:f"reverse:{8-i}" for i,x in enumerate(D_ORDER)}
    for key,u,v,w,_ in D_ROWS:
        edges=[(u,w) if e==(v,w) else e for e in D_EDGES]
        out.append(geometry(key,D_ORDER,edges,u,v,[w],rev,check,[],{u:[v,w]}))
    return {"geometries":out,"D321_proof_sha256":sha(D321)}


def sweep(physical,direction):
    spine=physical["spine"][::direction]
    m=len(physical["source"]["original"]["edges"])
    lo,hi=1,m
    labels={spine[0]:0}
    for i,p in enumerate(spine):
        local=list(physical["groups"][p])
        if i+1<len(spine):
            local.append(spine[i+1])
        for w in local:
            if i%2==0:
                labels[w]=hi
                hi-=1
            else:
                labels[w]=lo
                lo+=1
    require(lo==hi+1,"SWEEP_ALPHABET_UNFILLED")
    return labels


def frames():
    path=HERE/"GRAPHS.json"
    g=read(path)
    require(g==graphs(),"MOVED_GRAPH_FREEZE")
    out=[]
    check=verifier()
    for row in g["geometries"]:
        key=row["key"]
        if key in ("A","B"):
            supplied=[("forward",sweep(row,1)),("reverse",sweep(row,-1))]
        elif key=="C":
            supplied=[("given",{"hub":0,"b0":2,"b1":4,"b2":6,"t0":5,"t1":3,"t2":1}
                       |{f"direct:{i}":7+i for i in range(5)})]
        else:
            vals=next(t[-1] for t in D_ROWS if t[0]==key)
            supplied=[("D321",dict(zip(D_ORDER,vals,strict=True)))]
        for direction,labels in supplied:
            pins=[row["v"],*row["movable"]] if key in ("A","B","C") else [row["v"]]
            for j,other in enumerate(pins):
                f=dict(labels)
                f[row["v"]],f[other]=f[other],f[row["v"]]
                original=row["source"]
                checked=check.verify_certificate(original["original"],f,original["digest"])
                require(checked["valid"],"INVALID_INDEPENDENT_SOURCE "+key)
                out.append({"id":f"{key}-{direction}-{j}","key":key,"direction":direction,
                            "pin_from":other,"labels":f,"source_digest":original["digest"],
                            "source_weights":checked["edge_differences"]})
    require(len(out)==26,"WRONG_FRAME_COUNT")
    return {"graph_freeze_sha256":sha(path),"frames":out}


if __name__=="__main__":
    if sys.argv[1:]==["graphs"]:
        save(HERE/"GRAPHS.json",graphs())
    elif sys.argv[1:]==["frames"]:
        save(HERE/"FRAMES.json",frames())
    else:
        raise ValueError("expected graphs or frames")
