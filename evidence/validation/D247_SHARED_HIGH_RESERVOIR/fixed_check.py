"""Fixed D247 formula and original-certificate checks. No target discovery."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
D246 = ROOT / "evidence/validation/D246_FREE_PAIR_AND_COMPULSORY_SINGLE"
HELPER = D246 / "fixed_check.py"
CHECKER = ROOT / "lcl/verify.py"
RESIDUAL = ((3,5),(5,3),(5,5),(7,3),(7,5),(9,3),(9,5))
THEOREM = (
    ("right-max-reservoir",(1,7,5,5,9)),
    ("all-singles-reservoir",(5,7,11,3,9)),
    ("axis",(11,1,3,1,1)),
    ("eleven-ray-and-triples",(15,7,5,1,1)),
    ("thirteen-ray",(13,7,3,1,1)),
    ("dominant-L2-blocks",(33,5,3,3,5)),
)
EVENTS = 0


def charge(n):
    global EVENTS
    EVENTS += n
    if EVENTS>265_000:
        raise RuntimeError("fixed-verification charge limit")


def sha(raw):
    return sha256(raw).hexdigest()


def encode(obj):
    return json.dumps(obj,separators=(",",":"),sort_keys=True).encode("utf-8")


def read(path):
    raw = path.read_bytes()
    charge(1+len(raw)//32)
    return raw


def emit(name, obj):
    raw = encode(obj)+b"\n"
    charge(1+len(raw)//32)
    with (HERE/name).open("xb") as out:
        out.write(raw)


def source_namespace(path, raw):
    ns = {"__name__":"d247_fixed_operand","__file__":str(path)}
    exec(compile(raw,str(path),"exec"),ns)
    return ns


def sources():
    return [HELPER,CHECKER,*(ROOT/"evidence/runs/d242-binary-interior-kernel-001"/f"candidate-{j:03d}.json"
                            for j in (0,16,24))]


def name(path):
    return path.relative_to(ROOT).as_posix()


def helper(raw):
    ns = source_namespace(HELPER,raw[HELPER])
    ns["charge"] = charge
    ns["retained"] = lambda j: json.loads(raw[ns["ARCHIVE"]/f"candidate-{j:03d}.json"])["rows"]
    return ns


def specs():
    yield from ((f"residual-q{q}-v{v}-t{t}",(q,t,v,1,1))
                for q,v in RESIDUAL for t in (1,3,5))
    yield from THEOREM


def freeze():
    raw = {p:read(p) for p in sources()}
    api = helper(raw)
    fixed = []
    for ident,(q,t,v,l6,l7) in specs():
        profile = [[1],[q,1],[1]*12+[v,l6,l7],[t]]
        graphs = [api["graph"](profile),api["graph"](profile[::-1])]
        fixed.append({"id":ident,"demands":[q,t,v,l6,l7],"graphs":graphs,
                      "graph_ids":[api["graph_id"](g) for g in graphs]})
    emit("ORIGINALS.json",{"schema":"d247.fixed_profiles.v1","cases":fixed,
                           "sources":{name(p):sha(data) for p,data in raw.items()}})
    return {"fixed_originals":len(fixed)}


def converted_reflection(width, pairs, weight_minus_input_origin):
    """Make the exact local row list after disjoint labelled transpositions."""
    out = [width-1-x for x in range(width)]
    owners = ["H5"]*width
    used = set()
    for h,i,j in pairs:
        charge(1)
        if i==j or not (0<=i<width and 0<=j<width) or i in used or j in used:
            raise ValueError("invalid or duplicate conversion indices")
        if weight_minus_input_origin+width-1-i-j!=3-int(h[1:]) or h[0]!="L":
            raise ValueError("invalid reservoir displacement")
        used.update((i,j))
        out[i],out[j] = out[j],out[i]
        owners[i] = owners[j] = h
    charge(width)
    return [(h,x,y) for x,(h,y) in enumerate(zip(owners,out,strict=True))]


def shared(api,rows,cut,low_increases,reserve):
    i,w = cut
    if w-i!=-2 or i+w!=len(rows)-5:
        raise ValueError("shared calibration")
    if reserve<0 or reserve%2 or any(a<0 or a%2 for a in low_increases.values()):
        raise ValueError("nonnegative even growth")
    shifts = sorted((int(h[1:])-5,h) for h,a in low_increases.items() for _ in range(a//2))
    d = reserve//2
    b = max(0,-shifts[0][0]) if shifts else 0
    guard = b+(max(0,shifts[-1][0]) if shifts else 0)
    if d<guard:
        raise ValueError("reservoir guard")
    n = len(shifts)+d
    pairs = [(h,b+j+r,2*n-1-(b+j)) for j,(r,h) in enumerate(shifts)]
    out = api["translate_cut"](rows,cut,2*n)
    out.extend((h,x+i,y+w) for h,x,y in converted_reflection(2*n,pairs,-2))
    new_cut = (i+n,w+n)
    api["translate_cut"](out,new_cut,0)
    return out,new_cut


def adjacent_axis(api,q,v):
    a,d = (q-1)//2,(v-1)//2
    if d<1:
        raise ValueError("adjacent axis needs at least three H5")
    g = 2*(a+d)
    rows = api["translate_cut"](api["UNIT_SHARED"],(4,2),g)
    rows.remove(("H5",3,2+g))
    pairs = [("L2",j,g-2-j) for j in range(a)]
    rows.extend((h,x+3,y+2) for h,x,y in converted_reflection(g+1,pairs,-1))
    return rows


def stitch(api,middle,extra_blocks):
    length = sum(width for width,_ in extra_blocks)
    shift = 5+length
    f = len(middle)+2*shift
    n = (f-1)//2
    residual = list(api["PREFIX"])
    cursor = 5
    for width,block in extra_blocks:
        residual.extend((h,a,x+cursor,b,y+cursor) for h,a,x,b,y in block)
        cursor += width
    if cursor!=shift:
        raise ValueError("closed block shift")
    out = [(h,2*n-x if a else x,2*n-y if b else y) for h,a,x,b,y in residual]
    out.extend((h,i+shift,w+shift) for h,i,w in middle)
    return out+[("L4",2,1),("L3",f-1,f-1)]


def nine_midpoint(api):
    return api["center"](9,[("L6",3,0),("L7",8,4),("H3",2,3),("H5",1,2)])


def calibrated(api,q,t,v):
    if q==9:
        rows,cut = stitch(api,nine_midpoint(api),[]),(9,7)
    else:
        rows = api["small_ray"](q,1)
        cut = {3:(6,4),5:(7,5),7:(8,6)}[q]
    if sum(cut)!=len(rows)-3:
        raise ValueError("initial skew cut calibration")
    base = api["add_right"](rows,cut,2)
    base,cut = shared(api,base,cut,{},v-1)
    prior = cut
    out,cut = shared(api,base,cut,{"L5":t-3},0)
    return out,{"t3_cut":prior,"final_cut":cut,"t3_core":base}


def midpoint_axis(api,q,v):
    f = q+v-1
    z = (f-1)//2
    if f==11:
        special = [("L6",3,0),("L7",10,6),("H3",5,2),("H5",1,4)]
    else:
        special = [("L7",f-1,f-5),("H5",f-6,0),("L6",z,z-3),("H3",z-4,z+1)]
        available = [(i,f-7-i) for i in range((f-7)//2) if not {z,z-4}&{i,f-7-i}]
        for i,j in available[:(v-1)//2]:
            special.extend((("H5",i,j+1),("H5",j,i+1)))
    charge(f)
    return api["center"](f,special)


def midpoint(api,q,t,v):
    q0 = 11 if q%4==3 else 13
    r = (q-q0)//4
    if t>=3+2*r:
        if q0==11:
            f,cut = 13,(5,3)
            special = [("H3",2,7),("H5",4,3),("L6",3,0),("L7",12,8),("L5",6,4),("L5",7,5)]
        else:
            f,cut = 15,(6,4)
            special = [("L6",3,0),("H5",4,5),("H3",5,6),("L7",14,10),("L5",6,4),("L5",9,7)]
        middle,cut = shared(api,api["center"](f,special),cut,{"L5":t-2*r-3},v-1)
        route = f"central-ray-{q0}"
    else:
        r = (t-1)//2
        middle = midpoint_axis(api,q-4*r,v)
        cut,route = None,"explicit-midpoint-axis"
    api["normalized"](middle,len(middle))
    return middle,[(3,api["TRIPLE"])]*r,{"supplier":route,"closed_triples":r,"midpoint_cut":cut}


def dominant_block(k):
    d = k-3
    block = [("L2",0,i,0,i+1) for i in range(d)]
    block.extend((("L"+str(k),0,d,0,0),("L"+str(k),1,0,1,d)))
    block.extend(("L2",1,i,1,i-1) for i in range(1,d+1))
    return d+1,block


def construct(api, ident, quota):
    q,t,v,l6,l7 = quota
    if ident in ("right-max-reservoir","all-singles-reservoir"):
        out,cut = shared(api,api["UNIT_SHARED"],(4,2),
                         {"L2":q-1,"L5":t-1,"L6":l6-1,"L7":l7-1},v-1)
        info = {"supplier":"two-half-reservoir","final_cut":cut}
    elif ident.startswith("residual-"):
        if t==1:
            out = adjacent_axis(api,q,v)
            info = {"supplier":"adjacent-old-row-axis"}
        else:
            out,info = calibrated(api,q,t,v)
            info["supplier"] = "calibrated-raw-skew"
    else:
        q_prime = q-3*(l6-1)-4*(l7-1)
        middle,blocks,info = midpoint(api,q_prime,t,v)
        blocks.extend([dominant_block(6)]*((l6-1)//2)+[dominant_block(7)]*((l7-1)//2))
        out = stitch(api,middle,blocks)
        info["dominant_counts"] = [(l6-1)//2,(l7-1)//2]
    named = dict(zip(("L2","L5","H5","L6","L7"),quota,strict=True))
    expected = Counter({h:named.get(h,1) for h in api["HOSTS"]})
    if api["normalized"](out,len(out))!=expected or len(out)!=sum(expected.values()):
        raise ValueError("explicit core quotas")
    if ("L4",2,1) not in out or ("L3",len(out)-1,len(out)-1) not in out:
        raise ValueError("exact S2 anchors")
    return out,info


def rejects(action, message):
    try:
        action()
    except ValueError as error:
        if message not in str(error):
            raise
    else:
        raise ValueError("adverse regression unexpectedly passed")


def adverse(api):
    rejects(lambda:converted_reflection(8,[("L2",0,7)],-2),"displacement")
    rejects(lambda:converted_reflection(8,[("L5",0,7),("L5",0,7)],-2),"duplicate")
    rejects(lambda:shared(api,api["UNIT_SHARED"],(5,3),{"L2":2},6),"calibration")
    rejects(lambda:shared(api,api["UNIT_SHARED"],(4,2),{"L2":2},4),"guard")
    contaminated = list(api["UNIT_SHARED"])
    contaminated[0] = ("L1",4,5)
    rejects(lambda:api["normalized"](contaminated,11),"palettes")
    return ["invalid-displacement","duplicate-pair","uncalibrated-cut","insufficient-reserve","wrong-palette"]


def verify(which, expected_originals):
    original_raw = read(HERE/"ORIGINALS.json")
    if sha(original_raw)!=expected_originals:
        raise ValueError("frozen originals hash")
    doc = json.loads(original_raw)
    if doc["schema"]!="d247.fixed_profiles.v1":
        raise ValueError("frozen schema")
    raw = {p:read(p) for p in sources()}
    if doc["sources"]!={name(p):sha(content) for p,content in raw.items()}:
        raise ValueError("protected or retained source hash")
    if [(c["id"],tuple(c["demands"])) for c in doc["cases"]]!=list(specs()):
        raise ValueError("exact fixed case split")
    api = helper(raw)
    check = source_namespace(CHECKER,raw[CHECKER])["verify_certificate"]
    cases = doc["cases"][:14] if which=="a" else doc["cases"][14:]
    observations = {}
    for fixed in cases:
        ident = fixed["id"]
        core,info = construct(api,ident,fixed["demands"])
        joined = api["join"](core,1,1)
        orig,rev = fixed["graphs"]
        labels = api["label"](joined,orig)
        rev_labels = {api["reverse"](k):v for k,v in labels.items()}
        obs = []
        for g,l,gh in zip((orig,rev),(labels,rev_labels),fixed["graph_ids"],strict=True):
            charge(6*len(g["edges"]))
            verdict = check(g,l,expected_graph_digest=gh)
            spectrum = api["spectra"](g,l,"original")
            if not verdict["valid"] or verdict["edge_differences"]!=spectrum["edge_differences"]:
                raise ValueError("protected original checker or endpoint disagreement")
            obs.append({"labels":l,"original":spectrum,"fold":api["spectra"](g,l,"fold")})
        observations[ident] = {"core":core,"joined":joined,"route":info,"named":obs}
    calls = 2*len(cases)
    emit("VERIFICATION_"+which.upper()+".json",{
        "schema":"d247.fixed_evidence.v1","originals_sha256":expected_originals,
        "source_sha256":sha(read(Path(__file__))),"cases":observations,"checker_calls":calls,
        "adverse":adverse(api) if which=="a" else [],
    })
    return {"cases":len(cases),"protected_checker_calls":calls,"spectra":4*len(cases),
            "differences":4*sum(len(c["graphs"][0]["edges"]) for c in cases)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=("freeze","a","b"))
    parser.add_argument("--originals-sha256")
    args = parser.parse_args()
    cpu,wall = process_time(),perf_counter()
    result = freeze() if args.mode=="freeze" else verify(args.mode,args.originals_sha256)
    print(encode(result | {"events":EVENTS,"process_cpu_s":process_time()-cpu,
                           "worker_wall_s":perf_counter()-wall}).decode("utf-8"))


if __name__=="__main__":
    main()
