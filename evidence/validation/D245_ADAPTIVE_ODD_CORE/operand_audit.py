"""Deterministic D245 operand and count audit. No search or project imports."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RETAINED = ROOT / "evidence/runs/d242-binary-interior-kernel-001"
AUX_PATH = ROOT / "evidence/validation/D243_EXTERIOR_NEUTRAL_AUGMENTATION/AUXILIARIES.json"
HOSTS = tuple(f"L{k}" for k in range(1, 8)) + ("H1", "H3", "H4", "H5")
PAIRS = (("L1", "H1"), ("L3", "H3"), ("L4", "H4"))
ODDS = (1, 3, 5)
COUNTS = {n: tuple((i, j, n-i-j) for i in range(n+1) for j in range(n-i+1))
          for n in range(18)}
EVENTS = 0


def charge(n):
    global EVENTS
    EVENTS += n
    if EVENTS > 4_500_000:
        raise RuntimeError("deterministic audit charge ceiling")


def encode(value):
    return (json.dumps(value, separators=(",", ":"), sort_keys=True)+"\n").encode()


def load(path):
    data = path.read_bytes()
    charge(1+(len(data)//64))
    return json.loads(data), sha256(data).hexdigest()


def write(name, value):
    data = encode(value)
    charge(1+(len(data)//64))
    with (HERE/name).open("xb") as file:
        file.write(data)


def expand(count):
    return [v for v,n in zip(ODDS,count,strict=True) for _ in range(n)]


def grow(quotas):
    return [q+2+2*(q==5) for q in quotas]


def core_keys():
    for a in (1,3,5,7):
        yield from product(COUNTS[a],COUNTS[10-a],ODDS)


def global_keys():
    for ell in range(2,15,2):
        for a,b,t in product(COUNTS[ell],COUNTS[17-ell],ODDS):
            charge(1)
            if a[0]+b[0]+(t==1):
                yield a,b,t


def originals():
    cases = []
    for c,d,t in core_keys():
        charge(1)
        l,r = expand(c),expand(d)
        cases.append([[[1],l+[1],r+[1]*6,[t]],
                      [[1],grow(l)+[1],grow(r)+[1]*6,grow([t])]])
    # IDs are the zero-based position in these loops, using the ordered triples above.
    universe = list(global_keys())
    return {"counts_order": list(ODDS), "core_pairs": cases,
            "global_keys_count": len(universe), "global_key_sha256": sha256(encode(universe)).hexdigest(),
            "global_naming": "expand count triples in ascending quota at each actual side; left exterior representative one",
            "core_naming": "all chosen core names first on each side; final one left and six right branches form the unit cap"}


def verify(rows):
    f = len(rows)
    charge(4*f)
    if (f%2!=1 or f<11 or {i for _,i,_ in rows}!=set(range(f))
        or {w for _,_,w in rows}!=set(range(f))):
        raise ValueError("incomplete or repeated core palettes")
    q = Counter(h for h,_,_ in rows)
    if set(q)!=set(HOSTS) or any(v%2!=1 for v in q.values()):
        raise ValueError("core demand identity")
    if not {("L4",2,1),("L3",f-1,f-1)} <= set(rows):
        raise ValueError("S2 anchor identity")
    for h,i,w in rows:
        k = int(h[1:])
        # Independently use the actual h=6 terminal endpoint label and center.
        label, center = 9+i, k if h[0]=="L" else 14+f-k
        if abs(label-center)!=6+w:
            raise ValueError("unreflected endpoint")
    return q


def reflect(rows):
    n = (len(rows)-1)//2
    def tagged(value):
        return (0,value) if value<=n else (1,2*n-value)
    charge(len(rows))
    return [(h,*tagged(i),*tagged(w)) for h,i,w in rows
            if (h,i,w) not in {("L4",2,1),("L3",2*n,2*n)}]


def marks(rows):
    n = (len(rows)-1)//2
    residual = reflect(rows)
    found = {}
    for c in range(3,n-4):
        charge(2*len(residual)+1)
        earlier = {(b,y) for _,_,x,b,y in residual if x<c}
        outputs = {(b,y) for _,_,_,b,y in residual}
        pending = {(b,y-c) for b,y in outputs-earlier if y<c}
        scheduled = {(b,y-c) for b,y in earlier if y>=c}
        if not pending and not scheduled:
            found.setdefault(0,c)
        elif len(pending)==len(scheduled):
            k = len(pending)
            for sign in (1,-1):
                b = int(sign<0)
                if pending=={(1-b,y) for y in range(-k,0)} and scheduled=={(b,y) for y in range(k)}:
                    found.setdefault(sign*k,c)
    return found


def shift_for(h):
    return (3 if h[0]=="L" else 0)-int(h[1:])


def unreflect(residual,n):
    return [(h,2*n-x if a else x,2*n-y if b else y) for h,a,x,b,y in residual]+[
        ("L4",2,1),("L3",2*n,2*n)]


def insert(rows,c,new_rows,columns):
    n = (len(rows)-1)//2
    charge(len(rows)+len(new_rows))
    residual = [(h,a,x+(columns if x>=c else 0),b,y+(columns if x>=c else 0))
                for h,a,x,b,y in reflect(rows)]
    residual += [(h,a,c+x,b,c+y) for h,a,x,b,y in new_rows]
    return unreflect(residual,n+columns)


def pump(rows,h):
    s = shift_for(h)
    c = marks(rows)[s]
    cross = int(h[0]=="H")
    result = insert(rows,c,[(h,cross,0,0,s),(h,1-cross,0,1,-s)],1)
    expected = Counter(z for z,_,_ in rows)+Counter({h:2})
    if verify(result)!=expected or s not in marks(result):
        raise ValueError("certified insertion and return")
    return result


def right_growth(rows,i,w,delta):
    charge(2*len(rows)+delta)
    for h,x,y in rows:
        if ((x>=i) == (y>=w)) != (h[0]=="L"):
            raise ValueError("wrong D241 thresholds")
    return [(h,x+delta*(x>=i),y+delta*(y>=w)) for h,x,y in rows]+[
        ("L5",i+z,w+z) for z in range(delta)]


def sandwich(rows,aux):
    f,g = len(rows),len(aux)
    charge(2*f+3*g)
    out = [(h,i+g,w+g) for h,i,w in rows]
    for h,i,w in aux:
        gap = f+g
        if h[0]=="L":
            out.extend(((h,i,w),(h,i+gap,w+gap)))
        else:
            out.extend(((h,i,w+gap),(h,i+gap,w)))
    verify(out)
    return out


def unpack(doc):
    return [(h+str(k),i,w) for (h,k),(_,i),(_,w) in doc["rows"]]


def crossing(q,mask):
    left,right = ["L2"],["H5","L6","L7"]
    for j,pair in enumerate(PAIRS):
        (left if mask & (1<<j) else right).extend(pair)
    def counts(side):
        return tuple(sum(q[h]==d for h in side) for d in ODDS)
    return counts(left),counts(right),q["L5"]


def prior(key):
    a,b,_ = key
    ell = sum(a)
    return any(k<=a[0]+a[1] and 10-k<=b[0]+b[1] and ell-k in (1,3,5,7)
               for k in (1,3,5,7))


def eligible(c,d,t):
    for k in (1,3,5,7):
        if sum(c)+k<=14 and sum(d)+7-k>=3:
            for a,b in product(COUNTS[k],COUNTS[7-k]):
                charge(1)
                ga = tuple(x+y for x,y in zip(a,c,strict=True))
                gb = tuple(x+y for x,y in zip(b,d,strict=True))
                if ga[0]+gb[0]+(t==1):
                    yield ga,gb,t


def excursion(unit):
    # Hand-built neutral prefix followed by a signed ten-column excursion
    # and a fully translated unit suffix. This fixture never searches rows.
    prefix = [("L3",0,0,0,0),("L2",0,1,0,2),("L4",1,1,1,2),("L2",1,2,1,1)]
    middle = [
        ("H1",0,3,1,4),("H1",0,4,1,5),("H1",1,10,0,9),("H1",1,12,0,11),
        ("L3",1,3,1,3),("L3",0,12,0,12),
        ("H3",0,5,1,8),("H3",1,11,0,8),
        ("L6",1,4,1,7),("L6",1,6,1,9),("L6",0,9,0,6),("L6",0,10,0,7),
        ("L4",1,5,1,6),("L4",0,11,0,10),
        ("H4",0,6,1,10),("H4",1,9,0,5),("H5",0,7,1,12),("H5",1,8,0,3),
        ("L7",1,7,1,11),("L7",0,8,0,4),
    ]
    result = unreflect(prefix+middle,18)
    result += [(h,i+13,w+13) for h,i,w in unit]
    verify(result)
    return result


def fixed_named(rows,profile,cap_doc,mask):
    core_q = verify(rows)
    left,right = ["L2"],["H5","L6","L7"]
    for j, pair in enumerate(PAIRS):
        (left if mask&(1<<j) else right).extend(pair)
    roles = {"b:0:0":"L3","b:3:0":"L9"}
    for sec,side,cap_roles in ((1,left,["H3"]),(2,right,["L1","H1","L2","H2","L4","H4"])):
        for index,q in enumerate(profile[sec][:len(side)]):
            h = next(z for z in side if core_q[z]==q)
            side.remove(h)
            # Store the original core host temporarily to translate below.
            roles[f"b:{sec}:{index}"] = h[0]+str(int(h[1:])+4)
        for index,h in enumerate(cap_roles,len(profile[sec])-len(cap_roles)):
            roles[f"b:{sec}:{index}"] = h
    f = len(rows)
    joined = [(h[0]+str(int(h[1:])+4),i+4,w) for h,i,w in rows
              if (h,i,w) not in {("L4",2,1),("L3",f-1,f-1)}]
    joined += [(h+str(k),i+(f if a=="U" else 0),w+(f if b=="U" else 0))
               for (h,k),(a,i),(b,w) in cap_doc["rows"]]
    m = 22+sum(map(sum,profile))
    labels = {"s:0":m-6,"s:1":0,"s:2":m,"s:3":12}
    real_edges = [(f"s:{i}",f"s:{i+1}") for i in range(3)]
    if len(set(roles.values()))!=19:
        raise ValueError("assigned numerical roles")
    for b,h in roles.items():
        _,side,index = b.split(":")
        center = int(h[1:]) if h[0]=="L" else m-int(h[1:])
        labels[b] = center
        endpoints = sorted((i,w) for host,i,w in joined if host==h)
        if len(endpoints)!=profile[int(side)][int(index)]:
            raise ValueError("named joined quota")
        real_edges.append((f"s:{side}",b))
        for e,(i,w) in enumerate(endpoints):
            vertex = f"l:{side}:{index}:{e}"
            labels[vertex] = 13+i
            real_edges.append((b,vertex))
            if abs(center-labels[vertex])!=w+10:
                raise ValueError("joined terminal difference")
    def reverse(v):
        fields = v.split(":")
        fields[1] = str(3-int(fields[1]))
        return ":".join(fields)
    folded = [(s.replace("s:0","s:1") if b=="b:0:0" else
               s.replace("s:3","s:2") if b=="b:3:0" else s,b) for s,b in real_edges]
    obs = {}
    for name,edges in (("original",real_edges),("fold",folded)):
        for rev in (False,True):
            es = [(reverse(u),reverse(v)) for u,v in edges] if rev else edges
            lab = {reverse(v):x for v,x in labels.items()} if rev else labels
            diffs = [abs(lab[u]-lab[v]) for u,v in es]
            charge(4*m)
            if sorted(diffs)!=list(range(1,m+1)) or sorted(lab.values())!=list(range(m+1)):
                raise ValueError("full graph spectrum")
            key = name+("-reversed" if rev else "")
            obs[key] = {"label_edge_digest":sha256(encode([lab,sorted(sorted(e) for e in es)])).hexdigest(),
                        "edge_differences":diffs,"labels":lab,"edges":es}
    return {"profile":profile,"roles":roles,"rows":rows,"marks":marks(rows),"graphs":obs}


def audit():
    freeze,_ = load(HERE/"ORIGINALS.json")
    if freeze!=originals():
        raise ValueError("frozen input damage")
    aux_data,aux_hash = load(AUX_PATH)
    aux = [tuple(z) for z in aux_data["cores"][0]["rows"]]
    unit_doc,unit_hash = load(RETAINED/"candidate-016.json")
    unit = unpack(unit_doc)
    unit_q = verify(unit)
    if marks(unit):
        raise ValueError("unit mark adverse")
    neutral = sandwich(unit,aux)
    if marks(neutral).get(0)!=10 or len(neutral)!=31:
        raise ValueError("neutral positive fixture")
    hand = excursion(unit)
    if marks(hand).get(-5)!=8 or verify(hand)["H5"]!=3:
        raise ValueError("hand H5 control")
    hand_high = pump(hand,"H5")
    if verify(hand_high)["H5"]!=5:
        raise ValueError("hand H5 targeted growth")

    covered, operands, sources = {}, [], {}
    ids = {key:i for i,key in enumerate(core_keys())}

    def register(rows,origin):
        q = verify(rows)
        found = marks(rows)
        if any(q[h] not in ODDS or (q[h]==5 and shift_for(h) not in found) for h in HOSTS):
            return
        # Baseline covers every binary-interior key at every actual exterior.
        if all(q[h]<5 for h in HOSTS if h!="L5"):
            return
        additions = [(ids[crossing(q,m)],m) for m in range(8) if ids[crossing(q,m)] not in covered]
        charge(16)
        if additions:
            serial = len(operands)
            operands.append({"origin":origin,"q":dict(q),"rows":rows,"marks":found})
            for key,mask in additions:
                covered[key] = [serial,mask]

    def singles(rows,origin):
        register(rows,origin)
        q = verify(rows)
        found = marks(rows)
        for h in HOSTS:
            if q[h]>=5 or shift_for(h) not in found:
                continue
            out = rows
            for _ in range((5-q[h])//2):
                out = pump(out,h)
            register(out,origin+":"+h+"-to-five")

    for path in sorted(RETAINED.glob("candidate-*.json")):
        doc,digest = load(path)
        if doc["kind"]!="core" or doc["key"][0]!=6:
            continue
        rows = unpack(doc)
        q = verify(rows)
        counts = [int(q[f"L{k}"]==3) for k in (1,3,4)]
        expected = [6,sum(counts)]+[int(q[h]==3) for h in ("L2","H5","L6","L7")]
        if doc["key"]!=expected or q["L5"]!=1 or any(q[h] not in (1,3) for h in HOSTS):
            raise ValueError("D242 key identity")
        if any(q[f"L{k}"]!=q[f"H{k}"] for k in (1,3,4)) or tuple(expected) in sources:
            raise ValueError("D242 distinct homogeneous key")
        sources[tuple(expected)] = [path.name,digest]
        for delta in (0,2,4):
            i,w = doc["cut"]
            extended = right_growth(rows,i,w,delta)
            if verify(extended)!=q+Counter({"L5":delta}):
                raise ValueError("right exterior control")
            origin = f"{path.name}:right+{delta}"
            singles(extended,origin)
            singles(sandwich(extended,aux),origin+":neutral+2")
    if len(sources)!=64:
        raise ValueError("incomplete retained g=6 relation")

    # The only multi-host catalogue comes from a fixed hand solution.
    q = verify(hand)
    found = marks(hand)
    hs = [h for h in HOSTS if h!="L5" and shift_for(h) in found]
    for amounts in product(*(range((5-q[h])//2+1) for h in hs)):
        charge(1)
        out = hand
        for h,n in zip(hs,amounts,strict=True):
            for _ in range(n):
                out = pump(out,h)
        register(out,"hand-neutral-excursion")

    universe = tuple(global_keys())
    global_ids = {k:i for i,k in enumerate(universe)}
    baseline = {i for i,k in enumerate(universe) if prior(k)}
    mapped = {}
    for i,key in enumerate(core_keys()):
        if i not in covered:
            continue
        for k in eligible(*key):
            x = global_ids[k]
            if x not in baseline:
                mapped.setdefault(x,i)
    forced = [i for i,(a,b,t) in enumerate(universe)
              if (sum(a)==2 and b[2]==sum(b)) or (sum(a)==14 and a[2]==sum(a))
              or (2<sum(a)<14 and a[2]+b[2]==17)]
    if len(universe)!=36575 or len(ids)!=3978 or len(baseline)!=21900 or len(forced)!=39:
        raise ValueError("frozen census")
    if set(forced)&(baseline|mapped.keys()):
        raise ValueError("separate architecture dispositions overlap")
    cap_doc,cap_hash = load(RETAINED/"candidate-000.json")
    fixed = {}
    for tag,rows in (("neutral-L3-five",pump(neutral,"L3")),("negative-H5-five",hand_high)):
        q = verify(rows)
        base,lifted = freeze["core_pairs"][ids[crossing(q,0)]]
        fixed[tag] = fixed_named(rows,base,cap_doc,0)
        changed = rows
        for h in HOSTS:
            if q[h]==5:
                changed = pump(changed,h)
        changed = sandwich(changed,unit)
        fixed[tag+"-lifted"] = fixed_named(changed,lifted,cap_doc,0)
    write("OPERANDS.json",{"sources":sorted(sources.items()),"fixed_hashes":{
        "unit":unit_hash,"auxiliary":aux_hash,"cap":cap_hash},"operands":operands,
        "core_key_to_operand_and_mask":covered,"fixed":fixed,
        "hand_h5_three":{"rows":hand,"marks":marks(hand)}})
    write("CROSSWALK.json",{"unit_adjacent_baseline_count":len(baseline),
        "new_global_to_core":mapped,"covered":len(baseline)+len(mapped),
        "remaining_global_count":len(universe)-len(baseline)-len(mapped),
        "forced_L1_five_architecture_exclusions":forced})
    return {"baseline":len(baseline),"new_globals":len(mapped),
            "new_core_keys":len(covered),"operand_count":len(operands),"forced_L1_five":len(forced),
            "controls":{k:len(v["graphs"]["original"]["edge_differences"]) for k,v in fixed.items()}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=("freeze","audit"))
    args = parser.parse_args()
    cpu,wall = process_time(),perf_counter()
    if args.mode=="freeze":
        write("ORIGINALS.json",originals())
        result = {}
    else:
        result = audit()
    print(json.dumps(result | {"charged_events":EVENTS,"cpu_seconds":process_time()-cpu,
                               "wall_seconds":perf_counter()-wall},sort_keys=True))


if __name__=="__main__":
    main()
