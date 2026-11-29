"""D248 arithmetic menu census and predetermined exact formula verification."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "evidence/validation/D246_FREE_PAIR_AND_COMPULSORY_SINGLE/fixed_check.py"
CHECKER = ROOT / "lcl/verify.py"
CAP = ROOT / "evidence/runs/d242-binary-interior-kernel-001/candidate-000.json"
BLOCKS = {
    "even": ((4, (1,2,3,0)), (5, (2,3,4,0,1)), (6, (1,3,4,0,5,2)), (4, (1,3,None,0))),
    "odd": ((4, (2,3,0,1)), (5, (3,4,0,1,2)), (3, (2,None,0))),
}
SHIFTS = {"even":(-3,1,2), "odd":(-2,2,3)}
HOSTS = ("L2","L6","L7")
GATES = ((5,3,3,3),(3,5,5,5))
CONTROLS = (
    ("odd-sorted-1",(5,9,3,3,1),"odd",None),
    ("odd-sorted-7",(5,9,3,3,7),"odd",None),
    ("even-balanced",(5,5,5,5,1),"even",2),
    ("odd-balanced",(5,5,5,1,1),"odd",0),
)
PROTECTED_A = {
    (5,3,3,1),(7,3,3,1),(9,3,3,1),(13,3,3,1),
    (7,3,3,3),(15,3,3,3),(17,3,3,3),(23,3,3,3),
    (7,5,5,3),(35,7,7,3),
}
PROTECTED_B = {(9,3,3,1),(15,3,3,1),(17,3,3,3),(23,3,3,3),(7,5,5,3),(35,7,7,3)}
EVENTS = 0
LIMIT = 275_000


def charge(n=1):
    global EVENTS
    EVENTS += n
    if EVENTS>LIMIT:
        raise RuntimeError("bounded check event ceiling")


def digest(raw):
    return sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value,separators=(",",":"),sort_keys=True).encode()


def read(path):
    raw = path.read_bytes()
    charge(1+len(raw)//64)
    return raw


def write(file,value):
    raw = encode(value)+b"\n"
    charge(1+len(raw)//64)
    with (HERE/file).open("xb") as out:
        out.write(raw)


def load(path,raw):
    scope = {"__name__":"d248_retained_bytes","__file__":str(path)}
    exec(compile(raw,str(path),"exec"),scope)
    return scope


def helper(raw):
    scope = load(OLD,raw[OLD])
    scope["charge"] = charge
    cap_rows = json.loads(raw[CAP])["rows"]

    def fixed_cap(j):
        if j!=0:
            raise ValueError("D248 registers only the unit cap")
        return cap_rows

    scope["retained"] = fixed_cap
    return scope


def increments(key):
    q,v,a,b = key
    return (q-1)//2,(a-1)//2,(b-1)//2,(v-1)//2


def guard(parity,left):
    x,y,z,d = left
    ordered = SHIFTS[parity]
    support = [r for r,count in zip(ordered,(x,y,z),strict=True) if count]
    c = max(0,-min(support)) if support else 0
    p = max(0,max(support)) if support else 0
    return d >= (c+p if parity=="even" else max(c,c+p-1))


def block_costs(parity):
    costs = []
    for width,targets in BLOCKS[parity]:
        shifts = Counter(e-f for f,e in enumerate(targets) if e is not None)
        if len(targets)!=width or sum(shifts.values())!=sum(shifts[r] for r in SHIFTS[parity]):
            raise ValueError("invalid frozen block")
        costs.append(tuple(shifts[r] for r in SHIFTS[parity])+(width-sum(shifts.values()),))
    return costs


def pack(parity,left,start=0):
    # Counts of supplied blocks only; this never generates a graph row.
    charge()
    if guard(parity,left):
        return []
    costs = block_costs(parity)
    for j in range(start,len(costs)):
        new = tuple(a-b for a,b in zip(left,costs[j],strict=True))
        if min(new)<0:
            continue
        rest = pack(parity,new,j)
        if rest is not None:
            return [j]+rest
    return None


def menu(key):
    charge()
    q,v,a,b = key
    inc = increments(key)
    retained = (
        (q==1 and (v>=5 or max(v,a,b)<=3),"D247-right-singles"),(a==b==1,"D247-three-variable"),
        (q<=3 and max(v,a,b)<=3,"D242-binary"),(guard("even",inc),"even-sorted"),
        (q>=11+3*(a-1)+4*(b-1),"D247-dominant-L2"),
    )
    for applicable,supplier in retained:
        if applicable:
            return 0,supplier
    if guard("odd",inc):
        return 1,"odd-sorted"
    for parity in ("even","odd"):
        plan = pack(parity,inc)
        if plan is not None:
            return 2,[parity,plan]
    return 3,None


def census():
    entries = []
    residual = []
    classes = [0]*4
    extra = 0
    for q in range(1,66,2):
        for v in range(1,10,2):
            for a in range(1,v+1,2):
                for b in range(1,a+1,2):
                    key = (q,v,a,b)
                    stage,witness = menu(key)
                    classes[stage] += 1
                    orientations = []
                    for right in sorted(set(permutations((v,a,b)))):
                        jj,proof = menu((q,*right)) if right!=(v,a,b) else (stage,witness)
                        if jj<3:
                            orientations.append([right,jj,proof])
                    if stage==3:
                        residual.append(key)
                        extra += bool(orientations)
                    entries.append({"key":key,"prior_stage":stage,"prior_proof":witness,
                                    "orientation_witnesses":orientations})
    if classes!=[733,240,101,81] or extra!=21:
        raise ValueError("independent exact menu count")
    return {"canonical_counts":classes,"extra_permutation_supplies":extra,
            "residual":residual,"rows":entries}


def ident(key,t):
    return "-".join(map(str,(*key,t)))


def freeze():
    data = census()
    raw = {p:read(p) for p in (OLD,CHECKER,CAP)}
    api = helper(raw)
    cases = {}
    for key in data["residual"]:
        for t in (1,3,5,7,9,11):
            cases[ident(key,t)] = (*key,t)
    cases.update({name:spec for name,spec,_,_ in CONTROLS})
    profiles = {}
    for name,(q,v,a,b,t) in cases.items():
        profile = [[1],[q,1],[1]*12+[v,a,b],[t]]
        reverse = profile[::-1]
        profiles[name] = {"key":[q,v,a,b,t],"profiles":[profile,reverse],
                          "names":[api["graph_id"](api["graph"](p)) for p in (profile,reverse)]}
    write("CROSSWALK.json",data)
    write("ORIGINALS.json",{"schema":"d248.fixed_profiles.v1","cases":profiles,
                           "sources":{p.relative_to(ROOT).as_posix():digest(b) for p,b in raw.items()}})
    return {"canonical":data["canonical_counts"],"permutation_extra":data["extra_permutation_supplies"],
            "frozen_profiles":len(profiles),"max_residual_q":max(row[0] for row in data["residual"])}


def packed_map(key,parity,blocks=()):
    x,y,z,d = increments(key)
    remaining = (x,y,z,d)
    pairs = []
    offset = 0
    for j in blocks:
        width,targets = BLOCKS[parity][j]
        remaining = tuple(p-q for p,q in zip(remaining,block_costs(parity)[j],strict=True))
        if min(remaining)<0:
            raise ValueError("invalid block reserve")
        pairs.extend((f+offset,e+offset) for f,e in enumerate(targets) if e is not None)
        offset += width
    if not guard(parity,remaining):
        raise ValueError("sorted reserve guard")
    shifts = [r for r,k in zip(SHIFTS[parity],remaining[:3],strict=True) for _ in range(k)]
    c = max(0,-min(shifts)) if shifts else 0
    pairs.extend((offset+c+j,offset+c+j+r) for j,r in enumerate(shifts))
    return pairs


def tail_map(key):
    x,y,z,d = increments(key)
    a,r = x+y+z,y+z
    if d<2 or r>min(4,d+1) or a<(5 if z else 4):
        raise ValueError("tail map guard")
    positive = [(a+j-s,a+j) for j,s in enumerate([3]*z+[2]*y)]
    skip = {f-2 for f,_ in positive}
    return positive+[(e+2,e) for e in range(a) if e not in skip]


def odd_small(key):
    q,v,a,b = key
    if key==(3,5,5,5):
        return [(1,4),(2,5),(0,2),(4,6),(3,1)]
    if (q,a,b)==(5,3,1):
        return [(0,2),(2,0),(3,1)]
    if (q,a,b)==(5,3,3):
        return [(0,2),(1,4),(2,0),(3,1)]
    if key==(7,3,3,1):
        return [(1,3),(2,0),(3,1),(4,2)]
    x = (q-1)//2
    if (v,a,b)!=(3,3,3) or not 3<=x<=7:
        raise ValueError("small map scope")
    if x<=3:
        pos = [(0,2),(1,4)]
        neg = [f for f in range(2,x+3) if f-2 not in (2,4)][:x]
    elif x<=6:
        pos = [(0,2),(4,7)]
        neg = [f for f in range(2,x+3) if f!=4]
    else:
        pos = [(1,3),(5,8)]
        neg = [f for f in range(2,10) if f!=5]
    return pos+[(f,f-2) for f in neg]


def reservoir(api,key,parity,pairs):
    x,y,z,d = increments(key)
    n = x+y+z+d
    g = 2*n
    odd = int(parity=="odd")
    # Even starts at (4,2), odd at (3,2) and includes the old H5 row.
    base = api["translate_cut"](api["UNIT_SHARED"],(4,2),g)
    if odd:
        base.remove(("H5",3,2+g))
    width = g+odd
    weights = [width-1-i for i in range(width)]
    tags = ["H5"]*width
    shifts = dict(zip(SHIFTS[parity],HOSTS,strict=True))
    seen_f,seen_e = set(),set()
    for f,e in pairs:
        charge()
        if f in seen_f or e in seen_e or not 0<=f<n or not 0<=e<n+odd:
            raise ValueError("duplicate or out-of-range matching index")
        host = shifts.get(e-f)
        if host is None:
            raise ValueError("invalid matching displacement")
        seen_f.add(f)
        seen_e.add(e)
        j = width-1-f
        tags[e] = tags[j] = host
        weights[e],weights[j] = weights[j],weights[e]
    rows = base+[(h,i+4-odd,w+2) for i,(h,w) in enumerate(zip(tags,weights,strict=True))]
    cut = (4+n,2+n)
    return rows,cut


def raw_bands(key):
    q,v,a,b = key
    if (v,a,b)==(3,3,1) and q>=9:
        u = (q+5)//2
        m = 2*u+8
        early = [("H3",0,m-3),("L4",2,1),("L6",3,0),("L6",6,3)]
        late = [("H1",m-5,4),("H4",m-11,7)]
        paths = [("L3",0,1),("L6",1,5),("L5",4,7),("L7",7,12),("L1",12,11)]
    elif (v,a,b)==(3,3,3) and q>=13:
        u = (q+7)//2
        m = 2*u+8
        early = [("H1",0,m-1),("L4",2,1),("L6",3,0),("L6",9,6),("L5",5,3)]
        late = [("H3",m-7,4),("H4",m-14,10)]
        paths = [("L3",0,1),("L6",1,5),("L7",5,10),("L7",10,15),("L1",15,14),("L7",2,7)]
    else:
        raise ValueError("raw-band profile")
    rows = early+[("L2",i,i+1) for i in range(u) if i not in {x for _,x,_ in early}]
    rows.extend(("H5",u+j,u+3-j) for j in range(3))
    rows.extend(late)
    rows.extend((h,m-z,m-p+1) for h,z,p in paths)
    present = {i for _,i,_ in rows}
    rows.extend(("L2",i,i+1) for i in range(u+3,m+1) if i not in present)
    charge(len(rows))
    return rows,(u+3,u+1)


def seed(api,key,control):
    q,v,a,b = key
    if control:
        parity,block = control
        pairs = packed_map(key,parity,() if block is None else (block,))
        rows,cut = reservoir(api,key,parity,pairs)
        return rows,cut,[parity,pairs]
    if v==3 and ((b==1 and q>=9) or (b==3 and q>=17)):
        rows,cut = raw_bands(key)
        return rows,cut,["raw-three-bands"]
    small = v==3 or q<=5
    pairs = odd_small(key) if small else tail_map(key)
    rows,cut = reservoir(api,key,"odd",pairs)
    return rows,cut,["odd-adjacent",pairs]


def check_core(api,rows,key,t):
    q,v,a,b = key
    cfg = {"L2":q,"H5":v,"L6":a,"L7":b,"L5":t}
    actual = api["normalized"](rows,q+v+a+b+t+6)
    if actual!=Counter({h:cfg.get(h,1) for h in api["HOSTS"]}):
        raise ValueError("wrong compulsory quotas")
    if not {("L4",2,1),("L3",len(rows)-1,len(rows)-1)}<=set(rows):
        raise ValueError("incorrect S2 anchors")


def construct(api,name,spec):
    q,v,a,b,t = spec
    key = (q,v,a,b)
    control = {k:(p,j) for k,_,p,j in CONTROLS}.get(name)
    rows,cut,route = seed(api,key,control)
    i,w = cut
    if w!=i-2 or i<4 or i>=len(rows) or w>=len(rows):
        raise ValueError("exterior threshold geometry")
    check_core(api,rows,key,1)
    out = api["add_right"](rows,cut,t-1)
    check_core(api,out,key,t)
    return out,cut,route


def rejected(fn,message):
    try:
        fn()
    except ValueError as err:
        if message not in str(err):
            raise
    else:
        raise ValueError("expected adverse fixture")


def adverse(api):
    k = (5,9,3,3)
    rejected(lambda:reservoir(api,k,"odd",[(0,1)]),"displacement")
    rejected(lambda:reservoir(api,k,"odd",[(0,2),(0,3)]),"duplicate")
    rejected(lambda:packed_map((5,3,3,3),"odd"),"reserve guard")
    rejected(lambda:api["translate_cut"](api["UNIT_SHARED"],(5,3),2),"signature")
    rows,_,_ = construct(api,"gate",(5,3,3,3,1))
    rejected(lambda:check_core(api,rows,(3,3,5,3),1),"quotas")
    return ["displacement","duplicate","reserve","false-skew","wrong-role-quotas"]


def selection(which,key,t):
    if which=="a":
        return t==1
    if which=="b":
        return t==11 or key in GATES and t in (3,5,7,9)
    return key not in GATES and t in (3,5,7,9)


def verify(which,expected,expected_crosswalk):
    originals = read(HERE/"ORIGINALS.json")
    census_bytes = read(HERE/"CROSSWALK.json")
    if digest(originals)!=expected or digest(census_bytes)!=expected_crosswalk:
        raise ValueError("frozen originals/crosswalk binding")
    doc,crosswalk = json.loads(originals),json.loads(census_bytes)
    raw = {p:read(p) for p in (OLD,CHECKER,CAP)}
    if doc["schema"]!="d248.fixed_profiles.v1" or doc["sources"]!={
            p.relative_to(ROOT).as_posix():digest(b) for p,b in raw.items()}:
        raise ValueError("frozen source closure")
    api = helper(raw)
    checker = load(CHECKER,raw[CHECKER])["verify_certificate"] if which in ("a","b") else None
    chosen = [(ident(tuple(row),t),tuple(row),t) for row in crosswalk["residual"]
              for t in (1,3,5,7,9,11) if selection(which,tuple(row),t)]
    if which=="a":
        chosen.extend((name,spec[:4],spec[4]) for name,spec,_,_ in CONTROLS)
    checks = records = spectra = differences = 0
    result = {}
    for name,key,t in chosen:
        expected_case = doc["cases"][name]
        if expected_case["key"]!=[*key,t]:
            raise ValueError("frozen quota identity")
        rows,cut,route = construct(api,name,(*key,t))
        item = {"core":rows,"cut":cut,"route":route}
        if which in ("a","b"):
            joined = api["join"](rows,1,1)
            fixed,rev = (api["graph"](p) for p in expected_case["profiles"])
            lab = api["label"](joined,fixed)
            rev_lab = {api["reverse"](k):v for k,v in lab.items()}
            protected = (
                key in GATES
                or which=="a" and (key in PROTECTED_A or name.startswith(("odd-","even-")))
                or which=="b" and key in PROTECTED_B
            )
            named = []
            for g,labels,target in zip((fixed,rev),(lab,rev_lab),expected_case["names"],strict=True):
                if target!=api["graph_id"](g):
                    raise ValueError("independently named original changed")
                decoded = api["spectra"](g,labels,"original")
                if protected:
                    charge(6*len(g["edges"]))
                    observed = checker(g,labels,expected_graph_digest=target)
                    checks += 1
                    if not observed["valid"] or observed["edge_differences"]!=decoded["edge_differences"]:
                        raise ValueError("protected endpoint disagreement")
                named.append({"labels":labels,"original":decoded,"fold":api["spectra"](g,labels,"fold")})
                spectra += 2
                differences += 2*len(g["edges"])
            item.update(named=named,protected=protected,joined=joined)
        result[name] = item
        records += 1
    if checks!={"a":32,"b":32,"c":0}[which]:
        raise ValueError("protected fixture budget/identity")
    write("VERIFICATION_"+which.upper()+".json",{
        "cases":result,"protected_checker_calls":checks,"originals_sha256":expected,
        "crosswalk_sha256":expected_crosswalk,"source_sha256":digest(read(Path(__file__))),
        "adverse":adverse(api) if which=="a" else [],
    })
    return {"cases":records,"protected_checker_calls":checks,"spectra":spectra,"differences":differences}


def main():
    global LIMIT
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=("freeze","a","b","c"))
    parser.add_argument("--originals-sha256")
    parser.add_argument("--crosswalk-sha256")
    args = parser.parse_args()
    if args.mode=="freeze":
        LIMIT = 1_950_000
    cpu,wall = process_time(),perf_counter()
    result = freeze() if args.mode=="freeze" else verify(args.mode,args.originals_sha256,args.crosswalk_sha256)
    print(encode(result | {"events":EVENTS,"process_cpu_s":process_time()-cpu,
                           "worker_wall_s":perf_counter()-wall}).decode())


if __name__=="__main__":
    main()
