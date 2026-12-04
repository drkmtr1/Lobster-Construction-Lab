"""Rebuild exact D336 names and reversals before forming any D337 seed coordinates."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fiber import HERE,ROOT,make_case,read,require,save,seed_projection,sha,verifier

D336=ROOT/"evidence/validation/D336_TAIL_DEFECT_TRANSPORT"
EXPECTED={"U5":(11,5),"P6":(11,5),"P7":(10,4),"P8":(10,5)}


def graph_profile(profile):
    names=[f"p{i}" for i in range(len(profile))]
    edges=[[a,b] for a,b in zip(names,names[1:])]
    for i, section in enumerate(profile):
        for j,q in enumerate(section):
            branch=f"{'b' if q else 'd'}:{i}:{j}"
            names.append(branch)
            edges.append([f"p{i}",branch])
            for k in range(q):
                leaf=f"l:{i}:{j}:{k}"
                names.append(leaf)
                edges.append([branch,leaf])
    return {"vertices":names,"edges":edges}


def mapped(name,n):
    if name.startswith("p"):
        return f"p{n-int(name[1:])-1}"
    role,i,*rest=name.split(":")
    return ":".join((role,str(n-int(i)-1),*rest))


def originals():
    old=D336/"ORIGINALS.json"
    require(sha(old)=="994883cbb551e6df1f6a7c3fae46e6f400842c81fa1fe502ad657209a22c6782","STALE_D336_GRAPH_FREEZE")
    retained={r["id"]:r for r in read(old)["rows"]}
    centers=[f"b:{i}" for i in range(5)]
    ends=[f"l:{i}" for i in range(5)]
    u5={"vertices":["z",*centers,*ends],"edges":[["z",u] for u in centers]+[[u,v] for u,v in zip(centers,ends,strict=True)]}
    profiles={"P6":[[2],[0],[1],[0]],"P7":[[1,1],[],[2]],"P8":[[0],[1,2],[0]]}
    out=[]
    checker=verifier()
    for key, (n,leaves) in EXPECTED.items():
        old_row=retained[key]
        if key=="U5":
            forward,reverse=u5,u5
            reversal={x:x for x in u5["vertices"]}
        else:
            sections=profiles[key]
            forward,reverse=graph_profile(sections),graph_profile(sections[::-1])
            reversal={x:mapped(x,len(sections)) for x in forward["vertices"]}
        require(forward==old_row["original"] and reverse==old_row["reverse"]
                and reversal==old_row["reversal"],f"ORIGINAL_INCIDENCE_MISMATCH {key}")
        row={"id":key,"original":forward,"reverse":reverse,"reversal":reversal,
             "digest":old_row["digest"],"reverse_digest":old_row["reverse_digest"]}
        case=make_case(row,checker)
        require(case["m"]+1==n and sum(case["quota"])==leaves,"DISALLOWED_ORDER_OR_FIBER_SIZE")
        out.append(row | {"order":n,"leaf_count":leaves,"core":case["core"],"quota":case["quota"]})
    return {"rows":out,"D336_originals_sha256":sha(old)}


def seeds():
    frozen=read(HERE/"ORIGINALS.json")
    old=D336/"SEEDS.json"
    require(sha(old)=="6602e85c2360fea8b06b2229359fa1ed3d238fd117b7385402c3825c2f4011c7","STALE_D336_SEEDS")
    retained={r["id"]:r for r in read(old)["rows"]}
    result=[]
    checker=verifier()
    for row in frozen["rows"]:
        case=make_case(row,checker)
        directions=[]
        for i in (0,1):
            h=seed_projection(case,i)
            d336=retained[row["id"]]["directions"][i]
            require(dict(zip(case["core"],h,strict=True))==d336["core"],"D336_CORE_ORIENTATION_MISMATCH")
            value=sum(q*x for q,x in zip(case["quota"],h,strict=True))
            require(value==d336["phi"],"D336_ENERGY_MISMATCH")
            directions.append({"core":h,"psi":value})
        result.append({"id":row["id"],"graph_digest":row["digest"],"directions":directions})
    return {"originals_sha256":sha(HERE/"ORIGINALS.json"),"D336_seeds_sha256":sha(old),"rows":result}


if __name__=="__main__":
    if sys.argv[1:] == ["graphs"]:
        save(HERE/"ORIGINALS.json",originals())
    elif sys.argv[1:] == ["seeds"]:
        save(HERE/"SEEDS.json",seeds())
    else:
        raise ValueError("choose graphs or seeds")
