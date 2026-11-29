"""D249 verifies hand shell operands and predetermined physical controls."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V246 = ROOT/"evidence/validation/D246_FREE_PAIR_AND_COMPULSORY_SINGLE/fixed_check.py"
V247 = ROOT/"evidence/validation/D247_SHARED_HIGH_RESERVOIR/fixed_check.py"
V248 = ROOT/"evidence/validation/D248_BALANCED_RESERVOIR/fixed_check.py"
CHECKER = ROOT/"lcl/verify.py"
CAP = ROOT/"evidence/runs/d242-binary-interior-kernel-001/candidate-000.json"
HOSTS = ("L1","H1","L3","H3","L4","H4")
PAIRS = tuple(zip(HOSTS[::2],HOSTS[1::2],strict=True))
COMP = {"unit":(1,1,1,1,1),"arbitrary":(17,11,7,3,9)}
EVENTS = 0

# These are the eight literal symbolic witnesses. The classification does not
# run a row generator or search. Its exclusions are proved in the manuscript.
TEXT = {
    "000000": "",
    "110010": "LL L4 5 4; LL L1 0 2; UU L1 -1 1; UU L4 0 -1; LU H1 1 0; UL H1 1 0",
    "011010": "LL L4 5 4; LL L3 0 0; UU L3 1 1; UU L4 0 -1; LU H1 1 0; UL H1 -1 2",
    "111010": "LL L4 6 5; LL L1 0 2; LL L3 3 3; UU L1 0 2; UU L3 -1 -1; UU L4 1 0; LU H1 1 1; UL H1 2 0",
    "101110": "LL L4 6 5; LL L1 0 2; LL L3 3 3; UU L1 -1 1; UU L3 2 2; UU L4 1 0; LU H3 1 -1; UL H3 0 0",
    "011011": "LL L4 6 5; LL L3 3 3; UU L3 2 2; UU L4 1 0; LU H4 0 -1; LU H1 1 1; UL H4 -1 0; UL H1 0 2",
    "111110": "LL L4 7 6; LL L1 1 3; LL L3 4 4; UU L4 0 -1; UU L1 1 3; UU L3 2 2; LU H3 0 1; LU H1 3 0; UL H3 -1 2; UL H1 3 0",
    "111011": "LL L4 7 6; LL L4 3 2; LL L3 4 4; UU L1 -1 1; UU L1 1 3; UU L3 2 2; LU H4 0 0; LU H4 1 -1; UL H1 3 0; UL H1 0 3",
    "111111": "LL L4 8 7; LL L1 1 3; LL L3 5 5; UU L1 1 3; UU L4 3 2; UU L3 4 4; LU H4 0 1; LU H3 3 -1; LU H1 4 0; UL H4 -1 2; UL H3 2 0; UL H1 0 4",
}


def charge(n=1):
    global EVENTS
    EVENTS += n
    if EVENTS>270_000:
        raise RuntimeError("bounded event ceiling")


def sha(raw):
    return sha256(raw).hexdigest()


def encode(obj):
    return json.dumps(obj,separators=(",",":"),sort_keys=True).encode()


def read(path):
    raw = path.read_bytes()
    charge(1+len(raw)//64)
    return raw


def write(path,obj):
    raw = encode(obj)+b"\n"
    charge(1+len(raw)//64)
    with (HERE/path).open("xb") as fd:
        fd.write(raw)


def load(path,raw):
    ns = {"__name__":"d249_frozen_source","__file__":str(path)}
    exec(compile(raw,str(path),"exec"),ns)
    ns["charge"] = charge
    return ns


def inputs():
    raw = {p:read(p) for p in (V246,V247,V248,CHECKER,CAP)}
    api = load(V246,raw[V246])
    doc = json.loads(raw[CAP])

    def fixed_cap(j):
        if j!=0:
            raise ValueError("only the predetermined unit cap")
        return doc["rows"]

    api["retained"] = fixed_cap
    return raw,api


def source_map(raw):
    return {p.relative_to(ROOT).as_posix():sha(b) for p,b in raw.items()}


def rows_for(mask):
    if mask=="000000":
        return []
    return [(tag,h,int(i),int(w)) for tag,h,i,w in (r.split() for r in TEXT[mask].split(";"))]


def selected(mask):
    return {h for h,k in zip(HOSTS,mask,strict=True) if k=="1"}


def palettes(g):
    return ({"L":(set(range(g))-{2})|{g+2},"U":set(range(-1,g-1))},
            {"L":(set(range(g))-{1})|{g+1},"U":set(range(-1,g-1))})


def tagged_check(mask,rows):
    hset = selected(mask)
    g = len(hset)
    if g<=2:
        if not g and not rows:
            return
        raise ValueError("relocated L4 input collision")
    if "L4" not in hset:
        raise ValueError("mandatory L4")
    ii,ww = palettes(g)
    inputs,weights = [],[]
    for tag,h,i,w in rows:
        k = int(h[1:])
        if tag not in ("LL","UU","LU","UL") or i not in ii[tag[0]] or w not in ww[tag[1]]:
            raise ValueError("invalid tagged slot")
        if h[0]=="L":
            valid = tag[0]==tag[1] and w-i==3-k
        else:
            valid = tag[0]!=tag[1] and i+w==g-1-k
        if not valid:
            raise ValueError("wrong tagged equation")
        inputs.append((tag[0],i))
        weights.append((tag[1],w))
    expected_inputs = Counter((tag,i) for tag,values in ii.items() for i in values)
    expected_weights = Counter((tag,i) for tag,values in ww.items() for i in values)
    if Counter(inputs)!=expected_inputs or Counter(weights)!=expected_weights:
        raise ValueError("incomplete tagged palettes")
    if Counter(h for _,h,_,_ in rows)!=Counter({h:2 for h in hset}):
        raise ValueError("incorrect host demand")
    charge(4*len(rows))


def physical_key(free,side):
    l = [free[h] for flag,pair in zip(side,PAIRS,strict=True) if flag for h in pair]
    r = [free[h] for flag,pair in zip(side,PAIRS,strict=True) if not flag for h in pair]
    return sum(side),l.count(3),r.count(3)


def catalog():
    all_keys = {(s,x,y):[] for s in range(4) for x in range(2*s+1) for y in range(7-2*s)}
    rows = []
    for bits in product("01",repeat=6):
        charge()
        mask = "".join(bits)
        g = bits.count("1")
        if mask in TEXT:
            proof = rows_for(mask)
            tagged_check(mask,proof)
            record = {"mask":mask,"width":g,"status":"supplied","rows":proof}
            free = {h:1+2*int(b) for h,b in zip(HOSTS,bits,strict=True)}
            for side in product((0,1),repeat=3):
                all_keys[physical_key(free,side)].append([mask,list(side)])
        else:
            if g<=2:
                why = "anchor-collision"
            elif bits[4]=="0":
                why = "mandatory-L4"
            elif g==3 and bits[5]=="1":
                why = "width-three-H4"
            else:
                why = f"symbolic-width-{g}-case"
            record = {"mask":mask,"width":g,"status":"excluded-rigid-only","proof":why}
        rows.append(record)
    counts = Counter(sum(k[1:]) for k,links in all_keys.items() if links)
    if len(TEXT)!=9 or counts!=Counter({0:4,3:8,4:6,5:6,6:4}) or len(all_keys)!=44:
        raise ValueError("exact shell crosswalk")
    return {"host_order":HOSTS,"shells":rows,
            "physical":[{"key":k,"links":v} for k,v in all_keys.items()]}


def namekey(key,variant):
    return "-".join(map(str,key))+"-"+variant


def control_specs():
    repeat = ("110010","011010","110010")
    yield "repeat-unit",COMP["unit"],[1,0,0],repeat,"repeat"
    yield "repeat-arbitrary",COMP["arbitrary"],[1,0,0],repeat,"repeat"
    yield "one-triple-middle",(13,3,1,1,5),[0,1,0],(),"middle"
    yield "one-triple-raw-bands",(17,3,3,3,7),[0,0,0],(),"bands"


def places(free,side):
    l,r = [],[]
    for bit,pair in zip(side,PAIRS,strict=True):
        (l if bit else r).extend(pair)
    return sorted(l,key=lambda h:-free[h]),sorted(r,key=lambda h:-free[h])


def profile(comp,left,right):
    q,v,a,b,t = comp
    return [[1],[q,1]+left,[1]*6+right+[v,a,b],[t]]


def freeze():
    data = catalog()
    raw,api = inputs()
    targets = {}

    def put(name,comp,left,right):
        original = profile(comp,left,right)
        both = [original,original[::-1]]
        targets[name] = {"comp":comp,"profiles":both,
                         "ids":[api["graph_id"](api["graph"](p)) for p in both]}

    for entry in data["physical"]:
        s,x,y = entry["key"]
        for variant,comp in COMP.items():
            put(namekey((s,x,y),variant),comp,[3]*x+[1]*(2*s-x),[3]*y+[1]*(6-2*s-y))
    for name,comp,side,seq,route in control_specs():
        free = {h:1+2*sum(h in selected(m) for m in seq)+2*(not seq and h=="L3") for h in HOSTS}
        l,r = places(free,side)
        put(name,comp,[free[h] for h in l],[free[h] for h in r])
    write("ORIGINALS.json",{"schema":"d249.frozen_profiles.v1","sources":source_map(raw),"targets":targets})
    write("CROSSWALK.json",data)
    return {"frozen_profiles":len(targets),"classified_shell_masks":64,"binary_physical_coverage":28}


def base(api,v248,comp):
    q,v,a,b,t = comp
    key = (q,v,a,b)
    pairs = v248["packed_map"](key,"even")
    rows,cut = v248["reservoir"](api,key,"even",pairs)
    rows = api["add_right"](rows,cut,t-1)
    v248["check_core"](api,rows,key,t)
    return rows


def index_rows(rows):
    counts = Counter()
    out = []
    f = len(rows)
    for h,i,w in sorted(rows,key=lambda row: ((row in {("L3",f-1,f-1),("L4",2,1)}) is False,row)):
        out.append((h,i,w,counts[h]))
        counts[h] += 1
    return out


def relocate(api,old,mask):
    if mask=="000000":
        return list(old)
    shell = rows_for(mask)
    tagged_check(mask,shell)
    f,g = len(old),len(selected(mask))
    counts = Counter(h for h,_,_,_ in old)
    changed = []
    for h,i,w,j in old:
        if (h,i,w)==("L3",f-1,f-1):
            changed.append((h,f+2*g-1,f+2*g-1,j))
        elif (h,i,w)==("L4",2,1):
            changed.append((h,2,1,j))
        else:
            changed.append((h,i+g,w+g,j))
    for tag,h,i,w in shell:
        changed.append((h,i+(f+g)*(tag[0]=="U"),w+(f+g)*(tag[1]=="U"),counts[h]))
        counts[h] += 1
    if api["normalized"]([(h,i,w) for h,i,w,_ in changed],f+2*g)!=counts:
        raise ValueError("relocated core host counts")
    if not {("L4",2,1,0),("L3",f+2*g-1,f+2*g-1,0)}<=set(changed):
        raise ValueError("relocated actual anchor identities")
    charge(len(old))
    return changed


def corner_repair(old):
    m = len(old)-1
    keys = {
        ("H3",0,m-3),("H1",1,m-2),("H4",m-4,0),("L4",2,1),("L1",m-6,m-4),
        ("L6",m-3,m-6),("L2",m-2,m-1),("L7",m-1,m-5),("L3",m,m),
    }
    taken = {h:j for h,i,w,j in old if (h,i,w) in keys}
    if len(taken)!=9:
        raise ValueError("literal repair corner premise")
    rest = [(h,i+1,w+1,j) for h,i,w,j in old if (h,i,w) not in keys]
    rows = [
        ("LL","L4",2,1),("LL","L6",3,0),("LU","H3",0,3),("LU","H4",1,5),("UL","H1",3,2),
        ("UU","L7",2,6),("UU","L3",0,0),("UU","L3",1,1),("UU","L3",7,7),
        ("UU","L1",4,2),("UU","L2",5,4),
    ]
    for tag,h,i,w in rows:
        term = taken.pop(h) if h in taken else (1 if i==1 else 2)
        rest.append((h,m+2-i if tag[0]=="U" else i,m+2-w if tag[1]=="U" else w,term))
    if taken:
        raise ValueError("unassigned old corner identity")
    return rest


def alternative(api,v247,v248,route,comp):
    q,v,a,b,t = comp
    if route=="middle":
        middle,blocks,_ = v247["midpoint"](api,q,t,v)
        grow = [(1,[("L3",0,0,0,0),("L3",1,0,1,0)])]
        return index_rows(v247["stitch"](api,middle,grow+blocks))
    rows,cut = v248["raw_bands"]((q,v,a,b))
    u = cut[0]-3
    r = (t-1)//2
    width = 2*r+5
    gap = width-3
    carry = [(h,i+gap*(i>=u+3),w+gap*(w>=u+4))
             for h,i,w in rows if not u<=i<u+3]
    weights = list(range(width-1,-1,-1))
    tags = ["H5"]*width
    for h,i,j in [("L5",j,width+2-j) for j in range(4,r+4)]+[("L3",1,width-1)]:
        weights[i],weights[j] = weights[j],weights[i]
        tags[i] = tags[j] = h
    return index_rows(carry+[(h,u+i,u+1+w) for i,(h,w) in enumerate(zip(tags,weights,strict=True))])


def plus_four(h):
    return h[0]+str(int(h[1:])+4)


def join(api,core,left,right):
    f = len(core)
    anchors = {("L3",f-1,f-1):"L7",("L4",2,1):"L8"}
    inherited = {}
    joined = []
    for h,i,w,j in core:
        term = anchors.get((h,i,w))
        if term is None:
            joined.append((plus_four(h),i+4,w,j))
        else:
            inherited[term] = j
    if inherited!={"L7":0,"L8":0}:
        raise ValueError("cap inherited anchor indices")
    joined.extend((h,i,w,inherited.get(h,0)) for h,i,w in api["cap"](1,f))
    api["normalized"]([(h,i,w) for h,i,w,_ in joined],f+8)
    roles = (["L3"],["L6","H3",*map(plus_four,left)],
             ["L1","H1","L2","H2","L4","H4",*map(plus_four,right),"H9","L10","L11"],["L9"])
    return joined,roles,inherited


def labels(joined,roles,g):
    m = len(g["edges"])
    out = {"s:0":m-6,"s:1":0,"s:2":m,"s:3":12}
    for i,(quota,group) in enumerate(zip(g["profile"],roles,strict=True)):
        for j,(n,h) in enumerate(zip(quota,group,strict=True)):
            k = int(h[1:])
            center = k if h[0]=="L" else m-k
            out[f"b:{i}:{j}"] = center
            payload = [(x,w,e) for a,x,w,e in joined if a==h]
            if sorted(e for _,_,e in payload)!=list(range(n)):
                raise ValueError("physical host quota or actual terminal identity")
            for x,w,e in payload:
                out[f"l:{i}:{j}:{e}"] = 13+x
                if abs(13+x-center)!=10+w:
                    raise ValueError("actual terminal endpoint")
    charge(m)
    return out


def reject(action,text):
    try:
        action()
    except ValueError as exc:
        if text not in str(exc):
            raise
    else:
        raise ValueError("expected fixed adverse rejection")


def adverse(api):
    reject(lambda:tagged_check("001000",[]),"collision")
    reject(lambda:tagged_check("011000",[]),"collision")
    reject(lambda:tagged_check("011100",[]),"mandatory L4")
    a = rows_for("110010")
    reject(lambda:tagged_check("110010",[("LL","L4",4,4)]+a[1:]),"slot")
    reject(lambda:tagged_check("110010",[("LL","L4",5,2)]+a[1:]),"equation")
    rows = relocate(api,index_rows(api["UNIT_SHARED"]),"110010")
    got = Counter(h for h,_,_,_ in rows)
    wanted = profile(COMP["unit"],[3,3],[3,1,1,1])
    l,r = places(got,[0,1,0])
    joined,roles,_ = join(api,rows,l,r)
    reject(lambda:labels(joined,roles,api["graph"](wanted)),"physical host quota")
    return ["G1","G2","missing-L4","bad-slot","bad-equation","wrong-side"]


def plan(data):
    result = []
    arbitrary = 0
    for physical in data["physical"]:
        key,links = physical["key"],physical["links"]
        if not links and sum(key[1:])!=1:
            continue
        if links:
            mask,side = links[0]
            route = "shell"
        else:
            # Choose a side mask with pair 3 on the side of the lone triple.
            free = {h:3 if h=="L3" else 1 for h in HOSTS}
            side = next(side for side in product((0,1),repeat=3) if physical_key(free,side)==tuple(key))
            mask,route = "000000","corner-repair"
        for variant,comp in COMP.items():
            protect = variant=="unit"
            if variant=="arbitrary" and links and arbitrary<10:
                protect = True
                arbitrary += 1
            result.append((namekey(key,variant),comp,side,(mask,),route,protect))
    result.extend((name,comp,side,seq,route,True) for name,comp,side,seq,route in control_specs())
    yes = [row for row in result if row[-1]]
    no = [row for row in result if not row[-1]]
    if len(yes)!=48 or len(no)!=24:
        raise ValueError("fixed checker budget or control count")
    return [yes[j:j+16]+no[j//2:j//2+8] for j in (0,16,32)]


def verify(which,original_hash,relation_hash):
    original_raw,relation_raw = read(HERE/"ORIGINALS.json"),read(HERE/"CROSSWALK.json")
    if sha(original_raw)!=original_hash or sha(relation_raw)!=relation_hash:
        raise ValueError("frozen artifact binding")
    originals,relation = json.loads(original_raw),json.loads(relation_raw)
    raw,api = inputs()
    if originals["sources"]!=source_map(raw) or originals["schema"]!="d249.frozen_profiles.v1":
        raise ValueError("frozen case or source identity")
    v247,v248 = load(V247,raw[V247]),load(V248,raw[V248])
    checker = load(CHECKER,raw[CHECKER])["verify_certificate"]
    results = {}
    calls = diffs = 0
    for name,comp,side,seq,route,protect in plan(relation)[ord(which)-ord("a")]:
        if route in ("middle","bands"):
            core = alternative(api,v247,v248,route,comp)
        else:
            core = index_rows(base(api,v248,comp))
            if route=="corner-repair":
                core = corner_repair(core)
            else:
                for operand in seq:
                    core = relocate(api,core,operand)
        core_quota = api["normalized"]([(h,i,w) for h,i,w,_ in core],len(core))
        if not {("L4",2,1,0),("L3",len(core)-1,len(core)-1,0)}<=set(core):
            raise ValueError("actual anchor identity")
        left,right = places(core_quota,side)
        joined,roles,inherited = join(api,core,left,right)
        fixed = originals["targets"][name]
        actual_profile = profile(comp,[core_quota[h] for h in left],[core_quota[h] for h in right])
        if fixed["profiles"]!=[actual_profile,actual_profile[::-1]]:
            raise ValueError("frozen physical case mismatch")
        g,rev = (api["graph"](p) for p in fixed["profiles"])
        lab = labels(joined,roles,g)
        reverse = {api["reverse"](k):v for k,v in lab.items()}
        both = []
        for graph,label,expected in zip((g,rev),(lab,reverse),fixed["ids"],strict=True):
            if api["graph_id"](graph)!=expected:
                raise ValueError("frozen named identity")
            endpoint = api["spectra"](graph,label,"original")
            if protect:
                charge(6*len(graph["edges"]))
                checked = checker(graph,label,expected_graph_digest=expected)
                calls += 1
                if not checked["valid"] or checked["edge_differences"]!=endpoint["edge_differences"]:
                    raise ValueError("protected endpoint disagreement")
            both.append({"labels":label,"original":endpoint,"fold":api["spectra"](graph,label,"fold")})
            diffs += 2*len(graph["edges"])
        results[name] = {"route":route,"side":side,"sequence":seq,"core":core,"joined":joined,
                         "protected":protect,"roles":roles,"anchors_in_cap":inherited,"spectra":both}
    if calls!=32:
        raise ValueError("fixed checker limit")
    write(f"VERIFICATION_{which.upper()}.json",{
        "originals_sha256":original_hash,"crosswalk_sha256":relation_hash,
        "source_sha256":sha(read(Path(__file__))),"protected_calls":calls,"cases":results,
        "adverse":adverse(api) if which=="a" else [],
    })
    return {"cases":len(results),"protected_calls":calls,"named_spectra":4*len(results),"differences":diffs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=("freeze","a","b","c"))
    parser.add_argument("--originals-sha256")
    parser.add_argument("--crosswalk-sha256")
    args = parser.parse_args()
    cpu,wall = process_time(),perf_counter()
    result = freeze() if args.mode=="freeze" else verify(args.mode,args.originals_sha256,args.crosswalk_sha256)
    print(encode(result|{"events":EVENTS,"worker_cpu":process_time()-cpu,
                         "worker_wall":perf_counter()-wall}).decode())


if __name__=="__main__":
    main()
