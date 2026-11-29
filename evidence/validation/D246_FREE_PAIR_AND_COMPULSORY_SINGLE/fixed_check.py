"""Evaluate only the reviewed D246 formulas on fixed originals."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / "evidence/runs/d242-binary-interior-kernel-001"
CHECKER = ROOT / "lcl/verify.py"
B12 = [
    ("L1",8,10),("L1",4,6),("L3",11,11),("L3",9,9),("L4",2,1),("L4",6,5),
    ("H1",10,0),("H1",7,3),("H3",0,8),("H3",1,7),("H4",3,4),("H4",5,2),
]
B6 = [("L1",2,4),("L3",5,5),("L4",4,3),("H1",3,1),("H3",0,2),("H4",1,0)]
UNIT_SHARED = [
    ("L1",4,6),("L2",8,9),("L3",10,10),("L4",2,1),("L5",5,3),("L6",7,4),("L7",9,5),
    ("H1",1,8),("H3",0,7),("H4",6,0),("H5",3,2),
]
SMALL = {
    5: ([3,7,10,11,12], [(1,3),(14,14),(2,1),(8,6),(13,10),(4,0)],
        [(6,7),(9,2),(5,5),(0,9)], (7,5)),
    7: ([3,4,8,9,11,13,14], [(1,3),(16,16),(2,1),(15,13),(5,2),(10,6)],
        [(7,8),(6,7),(12,0),(0,11)], (8,6)),
}
PREFIX = [
    ("H4",0,0,1,4),("H1",1,1,0,0),("L1",0,1,0,3),("L2",0,3,0,4),("L5",0,4,0,2),
    ("L2",1,2,1,1),("L2",1,3,1,2),("L2",1,4,1,3),
]
TRIPLE = [
    ("L2",0,0,0,1),("L2",0,1,0,2),("L5",0,2,0,0),
    ("L2",1,1,1,0),("L2",1,2,1,1),("L5",1,0,1,2),
]
FREE = ("L1","H1","L3","H3","L4","H4")
HOSTS = {f"L{k}" for k in range(1,8)} | {"H1","H3","H4","H5"}
ROLES = [("L3",),("L6","H3"),
         ("L1","H1","L2","H2","L4","H4","L5","H5","L7","H7","L8","H8","H9","L10","L11"),
         ("L9",)]
# identity, nominal core L2, right exterior, actual cap H3, left exterior, core right H5
SPECS = (
    ("shared",1,7,1,1,5),("unit",1,1,1,1,1),("retained-three",3,5,3,1,1),
    ("five-ray",5,3,5,1,1),("seven-ray",7,3,7,1,1),("gate-nine-one",9,1,9,1,1),
    ("gate-nine-nine",9,9,9,1,1),("eleven-axis-exception",11,1,11,1,1),
    ("eleven-midpoint-minimum",11,3,11,1,1),("eleven-midpoint-growth",11,9,11,1,1),
    ("eleven-residue-triples",15,11,15,1,1),("axis-triples",17,3,17,1,1),
    ("nine-residue-triples",13,7,13,1,1),("independent-left-and-flanks",15,7,3,5,1),
)
EVENTS = 0


def charge(n):
    global EVENTS
    EVENTS += n
    if EVENTS>270_000:
        raise RuntimeError("fixed verification ceiling")


def encode(data):
    return json.dumps(data,sort_keys=True,separators=(",",":")).encode("utf-8")


def digest(data):
    return sha256(encode(data)).hexdigest()


def emit(name,data):
    raw = encode(data)+b"\n"
    charge(1+len(raw)//32)
    with (HERE/name).open("xb") as f:
        f.write(raw)


def graph(profile):
    spine = [f"s:{i}" for i in range(4)]
    roles = {s:{"kind":"spine","section":i} for i,s in enumerate(spine)}
    edges = [[spine[i-1],spine[i]] for i in range(1,4)]
    for i, quotas in enumerate(profile):
        for j, quota in enumerate(quotas):
            branch = f"b:{i}:{j}"
            roles[branch] = {"kind":"branch","section":i,"branch":j}
            edges.append([spine[i],branch])
            for e in range(quota):
                terminal = f"l:{i}:{j}:{e}"
                roles[terminal] = {"kind":"leaf","section":i,"branch":j,"leaf":e}
                edges.append([branch,terminal])
    charge(2*len(edges))
    return {"profile":profile,"vertices":list(roles),"edges":edges,"spine":spine,"roles":roles}


def graph_id(g):
    return digest(g | {"vertices":sorted(g["vertices"]),"edges":sorted(sorted(e) for e in g["edges"])})


def freeze():
    out = []
    for name,q,t,b,p,right_high in SPECS:
        right = [1]*15
        right[12] = right_high
        profile = [[p],[q,b],right,[t]]
        named = [graph(profile),graph(profile[::-1])]
        out.append({"id":name,"spec":[q,t,b,p,right_high],"graphs":named,"ids":[graph_id(g) for g in named]})
    path_items = ("candidate-000.json","candidate-008.json","candidate-016.json","candidate-024.json")
    sources = {str((ARCHIVE/name).relative_to(ROOT)).replace("\\","/"):sha256((ARCHIVE/name).read_bytes()).hexdigest()
               for name in path_items}
    sources["lcl/verify.py"] = sha256(CHECKER.read_bytes()).hexdigest()
    emit("ORIGINALS.json",{"sources":sources,"scope":"fixed formulas only","cases":out})
    return {"original_pairs":len(out)}


def normalized(rows,f):
    charge(4*len(rows)+f)
    if sorted(i for _,i,_ in rows)!=list(range(f)) or sorted(w for _,_,w in rows)!=list(range(f)):
        raise ValueError("exact numerical palettes")
    for h,i,w in rows:
        k = int(h[1:])
        if not (w-i==3-k if h[0]=="L" else i+w==f-1-k):
            raise ValueError("numerical affine row")
    return Counter(h for h,_,_ in rows)


def anchored(rows,q,t,high=1):
    f = len(rows)
    if normalized(rows,f)!=Counter({h:{"L2":q,"L5":t,"H5":high}.get(h,1) for h in HOSTS}):
        raise ValueError("exact core host counts")
    if ("L4",2,1) not in rows or ("L3",f-1,f-1) not in rows:
        raise ValueError("missing exact S2 anchor")


def translate_cut(rows,cut,gap):
    i,w = cut
    charge(len(rows)+gap)
    if any(((x>=i)==(y>=w))!=(h[0]=="L") for h,x,y in rows):
        raise ValueError("raw cut signature")
    return [(h,x+gap*(x>=i),y+gap*(y>=w)) for h,x,y in rows]


def add_right(rows,cut,delta):
    i,w = cut
    return translate_cut(rows,cut,delta)+[("L5",i+e,w+e) for e in range(delta)]


def shared(t,high):
    alpha,beta = (t-1)//2,(high-1)//2
    gap = 2*(alpha+beta)
    rows = translate_cut(UNIT_SHARED,(4,2),gap)
    for i in range(gap):
        low = min(i,gap-1-i)<alpha
        rows.append(("L5" if low else "H5",4+i,2+(i if low else gap-1-i)))
    anchored(rows,1,t,high)
    return rows


def retained(ident):
    return json.loads((ARCHIVE/f"candidate-{ident:03d}.json").read_bytes())["rows"]


def small_ray(q,t):
    if q in (1,3):
        rows = [(h+str(k),i,w) for (h,k),(_,i),(_,w) in retained(16 if q==1 else 24)]
        cut = (5,3) if q==1 else (6,4)
    else:
        plus,lows,highs,cut = SMALL[q]
        hosts = ("L1","L3","L4","L5","L6","L7","H1","H3","H4","H5")
        rows = list(zip(hosts,(*lows,*highs),strict=True))
        rows = [(h,*pair) for h,pair in rows]+[("L2",i,i+1) for i in plus]
    return add_right(rows,cut,t-1)


def center(f,special):
    used = {i for _,i,_ in special}
    if f-1 not in used:
        raise ValueError("default chain wraps")
    return special+[("L2",i,i+1) for i in range(f) if i not in used]


def large(q,t):
    d = q-2*t
    if d>=7:
        f = d+2
        r = (t-1)//2
        z = (f-1)//2
        if f==11:
            special = [("L6",3,0),("L7",10,6),("H3",5,2),("H5",1,4)]
        else:
            special = [("L7",f-1,f-5),("H5",f-6,0),("L6",z,z-3),("H3",z-4,z+1)]
        middle = center(f,special)
        route = "unit-exterior-axis"
    elif q%4==1:
        r = (q-9)//4
        t0 = t-2*r
        middle = add_right(center(9,[("L6",3,0),("L7",8,4),("H3",2,3),("H5",1,2)]),(4,2),t0-1)
        route = "nine-center-skew"
    else:
        r = (q-11)//4
        t0 = t-2*r
        special = [("H3",2,7),("H5",4,3),("L6",3,0),("L7",12,8),("L5",6,4),("L5",7,5)]
        middle = add_right(center(13,special),(5,3),t0-3)
        route = "eleven-center-skew"
    if r<0 or len(middle)+10+6*r!=q+t+9:
        raise ValueError("exact composition parameters")
    normalized(middle,len(middle))
    f = q+t+9
    n = (f-1)//2
    residual = list(PREFIX)
    for j in range(r):
        z = 5+3*j
        residual.extend((h,a,x+z,b,y+z) for h,a,x,b,y in TRIPLE)
    out = [(h,2*n-x if a else x,2*n-y if b else y) for h,a,x,b,y in residual]
    z = 5+3*r
    out.extend((h,i+z,w+z) for h,i,w in middle)
    return out+[("L4",2,1),("L3",f-1,f-1)],route


def outer(rows,aux):
    f,g = len(rows),len(aux)
    out = [(h,i+g,w+g) for h,i,w in rows]
    for h,i,w in aux:
        if h[0]=="L":
            out.extend(((h,i,w),(h,i+f+g,w+f+g)))
        else:
            out.extend(((h,i,w+f+g),(h,i+f+g,w)))
    return out


def cap(quota,old):
    n = (quota+7)//2
    if quota<=3:
        rows = retained(0 if quota==1 else 8)
        return [(h+str(k),i+old*(a=="U"),w+old*(b=="U")) for (h,k),(a,i),(b,w) in rows]
    rows = [
        ("L1",1,1,1,-1),("L2",1,-1,1,-2),("L3",1,-3,1,-3),("L7",1,-2,1,2),
        ("L8",1,n-4,1,n+1),("L4",0,2,0,1),("H1",0,n+2,1,n),("H2",0,4,1,3),("H4",0,3,1,4),
    ]
    lowers = (set(range(n))|{n+2})-{x for _,a,x,_,_ in rows if a==0}
    uppers = set(range(-3,n-2))-{x for _,a,x,_,_ in rows if a==1}
    rows.extend(("H3",0,x,1,x) for x in sorted(lowers))
    rows.extend(("H3",1,x,0,x) for x in sorted(uppers))
    up = old+2*n-4
    return [(h,up-i if a else i,up-w if b else w) for h,a,i,b,w in rows]


def join(rows,b,p):
    f = len(rows)
    n = (b+7)//2
    joined = [(h[0]+str(int(h[1:])+4),i+n,w+n-4) for h,i,w in rows
              if (h,i,w) not in {("L4",2,1),("L3",f-1,f-1)}]
    fresh = cap(b,f)
    if Counter(h for h,_,_ in fresh)!=Counter({h:b if h=="H3" else 1 for h in
             ("L1","L2","L3","L4","H1","H2","H3","H4","L7","L8")}):
        raise ValueError("exact cap and replacement counts")
    joined.extend(fresh)
    f += 2*n
    normalized(joined,f)
    g = (p-1)//2
    return [(h,i+g,w+g) for h,i,w in joined]+[("L3",i,i) for i in
        (*range(g),*range(f+g,f+2*g))]


def reverse(name):
    parts = name.split(":")
    parts[1] = str(3-int(parts[1]))
    return ":".join(parts)


def label(rows,g):
    m = len(g["edges"])
    count = normalized(rows,m-22)
    out = {"s:0":m-6,"s:1":0,"s:2":m,"s:3":12}
    by_host = {h:sorted((i,w) for other,i,w in rows if other==h) for h in count}
    if set(count)!={h for sec in ROLES for h in sec}:
        raise ValueError("all actual joined hosts")
    for i,(quotas,roles) in enumerate(zip(g["profile"],ROLES,strict=True)):
        for j,(q,h) in enumerate(zip(quotas,roles,strict=True)):
            k = int(h[1:])
            center_label = k if h[0]=="L" else m-k
            out[f"b:{i}:{j}"] = center_label
            if count[h]!=q:
                raise ValueError("exact physical host quota")
            for index,(x,w) in enumerate(by_host[h]):
                out[f"l:{i}:{j}:{index}"] = 13+x
                if abs(13+x-center_label)!=10+w:
                    raise ValueError("actual normalized endpoint")
    return out


def spectra(g,labels,mode):
    edges = g["edges"]
    if mode!="original":
        exterior = {("s:0","b:0:0"):["s:1","b:0:0"],("s:3","b:3:0"):["s:2","b:3:0"]}
        edges = [exterior.get(tuple(e),e) for e in edges]
    diffs = [abs(labels[a]-labels[b]) for a,b in edges]
    m = len(edges)
    charge(3*m)
    if set(labels)!=set(g["vertices"]) or sorted(labels.values())!=list(range(m+1)) or \
        sorted(diffs)!=list(range(1,m+1)):
        raise ValueError("actual named graceful spectrum")
    return {"edge_differences":diffs,"identity":graph_id(g | {"edges":edges}),
            "graph_and_label_sha256":digest([labels,sorted(sorted(e) for e in edges)])}


def auxiliaries():
    for aux,amount in ((B12,2),(B6,1)):
        if normalized(aux,len(aux))!=Counter({h:amount for h in FREE}):
            raise ValueError("exact selective support")
    base = shared(3,5)
    shifted = outer(outer(base,B6),B12)
    f = len(shifted)
    expected = Counter(h for h,_,_ in base)+Counter({h:6 for h in FREE})
    if (normalized(shifted,f)!=expected or ("L4",2,1) not in shifted
        or ("L3",f-1,f-1) not in shifted):
        raise ValueError("selective return fixture")
    return {"B6":B6,"B12":B12,"shared_unit":UNIT_SHARED,"combined_return_rows":shifted}


def verify(which):
    fixed = json.loads((HERE/"ORIGINALS.json").read_bytes())
    for file,expected in fixed["sources"].items():
        if sha256((ROOT/file).read_bytes()).hexdigest()!=expected:
            raise ValueError("protected or retained source changed")
    check = {"__name__":"d246_protected_original_checker"}
    exec(compile(CHECKER.read_bytes(),str(CHECKER),"exec"),check)
    cases = fixed["cases"][:8] if which=="a" else fixed["cases"][8:]
    results = {}
    calls = 0
    for case in cases:
        q,t,b,p,h = case["spec"]
        if case["id"]=="shared":
            core,route = shared(t,h),"shared-H5-L5"
        elif q<=7:
            core,route = small_ray(q,t),"raw-skew-small-ray"
        else:
            core,route = large(q,t)
        anchored(core,q,t,h)
        joined = join(core,b,p)
        orig,rev = case["graphs"]
        labels = label(joined,orig)
        pair = [labels,{reverse(k):v for k,v in labels.items()}]
        spectra_cases = []
        for g,lab,ident in zip(case["graphs"],pair,case["ids"],strict=True):
            charge(6*len(g["edges"]))
            result = check["verify_certificate"](g,lab,expected_graph_digest=ident)
            calls += 1
            s = spectra(g,lab,"original")
            if not result["valid"] or result["edge_differences"]!=s["edge_differences"]:
                raise ValueError("protected checker mismatch")
            spectra_cases.append({"labeling":lab,"original":s,"fold":spectra(g,lab,"fold")})
        results[case["id"]] = {"route":route,"core":core,"joined":joined,"named":spectra_cases}
    emit(f"VERIFICATION_{which.upper()}.json",{"source":sha256(Path(__file__).read_bytes()).hexdigest(),
        "originals":sha256((HERE/"ORIGINALS.json").read_bytes()).hexdigest(),"cases":results,
        "checker_calls":calls,"auxiliaries":auxiliaries() if which=="a" else {}})
    return {"cases":len(cases),"checker_calls":calls,"named_spectra":4*len(cases),
            "endpoint_differences":4*sum(len(c["graphs"][0]["edges"]) for c in cases)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=("freeze","a","b"))
    args = parser.parse_args()
    cpu,wall = process_time(),perf_counter()
    result = freeze() if args.mode=="freeze" else verify(args.mode)
    print(json.dumps(result | {"events":EVENTS,"process_cpu_s":process_time()-cpu,
                               "worker_wall_s":perf_counter()-wall},sort_keys=True))


if __name__=="__main__":
    main()
