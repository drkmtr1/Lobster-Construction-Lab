"""Independent literal D308 archive audit, without project or solver imports."""

from collections import Counter
from base64 import b64decode
from hashlib import sha256
from fractions import Fraction
import json
from pathlib import Path
import sys
from time import perf_counter, process_time


E = Path(__file__).resolve().parent
ROOT = E.parents[2]
START_WALL, START_CPU = perf_counter(), process_time()
TOTAL = Counter()


def need(ok, why):
    if not ok:
        raise ValueError(why)


def charge(n=1):
    TOTAL["events"] += n
    need(TOTAL["events"] <= 12_000_000 and perf_counter() - START_WALL < 600
         and process_time() - START_CPU < 400, "independent audit bound")


def read(path, expected=None, size=None):
    n = path.stat().st_size
    TOTAL["input_bytes"] += n
    need(TOTAL["input_bytes"] <= 512 * 1024**2, "audit input budget")
    charge(1 + n // 64)
    raw = path.read_bytes()
    h = sha256(raw).hexdigest()
    need(n == len(raw) and (expected is None or expected == h) and (size is None or size == n),
         "exact raw archive identity: " + str(path))
    return json.loads(raw), h


def digest(graph):
    stable = dict(vertices=sorted(graph["vertices"]), edges=sorted(sorted(e) for e in graph["edges"]))
    return sha256(json.dumps(stable, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def literal_graphs(case, name, names, edges, q):
    [g] = case["goals"]
    row = g["row"]
    pools = {u: [f"leaf:{u}:{i}" for i in range(1, 1 + k)] for u, k in zip(names, q, strict=True)}
    vertices = names + [a for u in names for a in pools[u]]
    links = edges + [[u, a] for u in names for a in pools[u]]
    spectrum = dict(vertices=vertices, edges=links)
    charge(len(vertices) + len(links))
    need(case["core"] == names and case["edges"] == edges and g["quota"] == list(q) and g["pools"] == pools
         and row["graph"] == spectrum and row["digest"] == digest(spectrum) and row["case"] == name,
         "literal original and named host pools")
    p = row["reverse_map"]
    r = row["reversed"]
    need(set(p) == set(vertices) and len(set(p.values())) == len(vertices) and set(p.values()) == set(r["vertices"])
         and {frozenset(p[u] for u in a) for a in links} == set(map(frozenset, r["edges"]))
         and row["reverse_spine"] == [p[u] for u in reversed(case["spine"])] and digest(r) == row["reverse_digest"],
         "literal original reversal and actual incidences")


def endpoint(case, h, certificate):
    [g] = case["goals"]
    row = g["row"]
    actual = row["graph"]
    m = len(actual["edges"])
    core = case["core"]
    need(certificate["case"] == row["case"] and certificate["original_digest"] == row["digest"]
         and certificate["reverse_digest"] == row["reverse_digest"], "certificate actual original identity")
    result = dict(zip(core, h, strict=True))
    old = {abs(result[u] - result[v]) for u, v in case["edges"]}
    charge(len(core) + len(old))
    for item in certificate["allocation"]:
        charge()
        u, v, x, d = (item[k] for k in ("host", "leaf", "label", "difference"))
        need(u in g["pools"] and v in g["pools"][u] and v not in result and type(x) is type(d) is int
             and d == abs(result[u] - x) and d not in old, "literal original leaf host/weight receipt")
        result[v] = x
        old.add(d)
    rev = {row["reverse_map"][v]: m - f for v, f in result.items()}
    need(result == certificate["labels"] and rev == certificate["reversed_complement"], "exact original mapping")
    for graph, labels in ((actual, result), (row["reversed"], rev)):
        charge(2 * m + 1)
        need(set(labels) == set(graph["vertices"]) and len(labels) == m + 1 and
             all(type(x) is int for x in labels.values()) and set(labels.values()) == set(range(m + 1)) and
             sorted(abs(labels[u] - labels[v]) for u, v in graph["edges"]) == list(range(1, m + 1)),
             "ordinary exact palettes on literal original/reversal")
        TOTAL["named_labelings"] += 1
        TOTAL["named_differences"] += m


def artifact(folder, expected, freeze):
    a, _ = read(folder / "archive.json", expected)
    need(a["status"] == "PASS" and a["freeze"] == freeze and a["stats"]["active"] == 0
         and a["stats"]["lifetime"] == 1 and a["commit_caps"] == [512 * 1024**2] * 2, "native archive closure")
    path = folder / "receipt.json"
    if a["receipt"] is None:
        need(not path.exists(), "unsealed adverse native lifecycle")
        return None
    r, _ = read(path, a["receipt"])
    need(r["status"] == "PASS" and r["freeze"] == freeze and set(r["bindings"]) ==
         {"admission.json", "native-admission-observations.json", "RESULT.json"} and
         r["accounting_scope"] == "snapshot before this final receipt write", "exact receipt scope")
    outputs = {n: read(folder / n, rec["sha256"], rec["bytes"])[0] for n, rec in r["bindings"].items()}
    last = path.stat().st_size
    return outputs["RESULT.json"], dict(events=r["events"] + 1 + last // 64,
                                        input_bytes=r["input_bytes"], output_bytes=r["output_bytes"] + last,
                                        receipt_write_events=1 + last // 64, protected_calls=r["named_evaluations"],
                                        native_cpu=(a["stats"]["user"] + a["stats"]["kernel"]) / 10**7 + a["supervisor_cpu"],
                                        native_wall=a["wall_seconds"], peak_process=a["peak_commit"][0])


def slot(x, m):
    return (0, x) if x <= m - x else (1, m - x)


def seam(case, result, forced):
    f = result["core"]
    m = len(case["goals"][0]["row"]["graph"]["edges"])
    B, cut = case["B"], case["seam"]
    a = case["core"].index(case["root"])
    need(all(type(x) is int and min(x, m - x) <= B for x in f) and 0 in f, "independent endpoint band")
    expected = []
    for x in range(1, m + 1):
        charge()
        r = min(x, m - x)
        if cut - B < r <= cut + B:
            d = abs(x - f[a])
            dr = min(d, m - d)
            if (r <= cut) != (dr <= cut):
                expected.append((slot(x, m), slot(d, m)))
    actual = []
    for entry in result["allocation"]:
        charge()
        x, d, u = (entry[z] for z in ("label", "difference", "host"))
        src, dst = slot(x, m), slot(d, m)
        need(abs(src[1] - dst[1]) <= B, "literal folded arc bound")
        if forced and cut - B < src[1] <= cut + B:
            need(u == case["root"], "literal independent forced source window")
        if (src[1] <= cut) != (dst[1] <= cut):
            need(u == case["root"], "only anchor at exact crossing")
            actual.append((src, dst))
    declared = [(tuple(x), tuple(d)) for x, d in result["mask"]]
    need(sorted(actual) == sorted(expected) == declared, "independent exact crossing pattern")
    TOTAL["crossings"] += len(actual)


def originals():
    rows, seal = read(E/"ORIGINALS.json")
    cfg, method = read(E/"CONFIG.json")
    need([f["key"] for f in rows] == cfg["roster"] == ["Y1","Y2","Y3","Y4"] and cfg["literal_width"] == 64
         and cfg["system"] == dict(events=2_000_000, rows=100_000, live=20_000, bits=4096), "frozen method")
    descriptors = (
        ("v0 v1 v2 v3", "v0:v1 v1:v2 v2:v3", "v0 v1 v2 v3", (1,0,2,1), ("v0","v2"), "v1", 2880),
        ("v0 v1 v2 v3 v4 a b", "v0:v1 v1:v2 v2:v3 v3:v4 v1:a v3:b", "v0 v1 v2 v3 v4",
         (1,1,0,1,1,1,1), ("v1","v3"), "v2", 311040),
        ("x a b c d", "x:a x:b x:c x:d", "a x b", (0,1,2,1,1), ("a","b"), "x", 17280),
        ("x y z a b c d", "c:y y:x x:z z:d x:a x:b", "c y x z d",
         (0,1,1,1,1,1,1), ("y","a","b"), "x", 886464),
    )
    for face, (n,e,p,minimum,roots,center,total) in zip(rows,descriptors,strict=True):
        names, edges, spine = n.split(), [z.split(":") for z in e.split()], p.split()
        s = len(edges)
        m = 1024 + (s + sum(minimum)) % 2
        deg = sum(center in edge for edge in edges)
        need(deg%2==0 and minimum[names.index(center)]==0
             and all([v,center] in edges or [center,v] in edges for v in roots), "actual shared inactive even center")
        expected = [(r,extra) for r in roots for extra in (None,*(u for u in roots if u!=r))]
        need([(a["root"],a["extra"]) for a in face["branches"]]==expected and face["total_raw_patterns"]==total,
             "literal root/count menu and order")
        counted=0
        for spec,(root,extra) in zip(face["branches"],expected,strict=True):
            q = list(minimum)
            if extra is not None:
                q[names.index(extra)] += 2
            original_min=q.copy()
            r=names.index(root)
            b=s+sum(q)-q[r]
            q[r]=m-b
            key=face["key"]+"-"+root+"-"+("base" if extra is None else "plus2-"+extra)
            literal_graphs(spec,key,names,edges,q)
            retained_graph(spec,b)
            need(spec["spine"]==spine and spec["listed"]==original_min and spec["base_listed"]==list(minimum)
                 and spec["growing"]==list(roots) and spec["center"]==center, "literal retained count variant")
            counted += 2**s * 3**(b-s)
        need(counted==total,"complete literal type count")
    return rows,seal,method

def retained_graph(spec, b):
    [goal] = spec["goals"]
    root_pool = set(goal["pools"][spec["root"]])
    graph = goal["row"]["graph"]
    kept = [v for v in graph["vertices"] if v not in root_pool]
    edges = [edge for edge in graph["edges"] if all(v not in root_pool for v in edge)]
    charge(len(graph["vertices"]) + len(graph["edges"]))
    need(spec["retained"] == dict(vertices=kept, edges=edges, b=b) and len(edges) == b and len(kept) == b+1,
         "separate literal retained tree by removing root leaf names only")


def formal(spec, obj):
    book = spec["retained"]
    r = spec["root"]
    names = obj["retained_names"]
    n = len(names)
    need(obj["branch"] == spec["key"] and names[0] == r and set(names) == set(book["vertices"]) and len(set(names)) == n,
         "formal physical identity and root first")
    K, z = obj["slopes"], obj["offsets"]
    W = 1 + max(map(abs, z))
    eta = (book["b"] + spec["listed"][spec["core"].index(r)]) % 2
    minimum = max(16 * W, book["b"] + spec["listed"][spec["core"].index(r)])
    minimum += (eta-minimum) % 2
    [goal] = spec["goals"]
    m = goal["row"]["order"] - 1
    evaluated = m if W <= 64 else minimum
    need(0 == K[0] == z[0] and obj["B"] == W and obj["eta"] == eta == m % 2
         and obj["minimum_m"] == minimum and obj["threshold_m"] == evaluated
         and all(type(k) is type(t) is int and k in (0, 1, 2) and (k != 2 or t <= 0)
                 and (k != 0 or i == 0 or t > 0) for i, (k,t) in enumerate(zip(K,z,strict=True)))
         and len(K) == len(z) == n and len(set(zip(K,z,strict=True))) == n,
         "formal affine normal form and exact evaluated scale")
    ix = {v:i for i,v in enumerate(names)}
    need(all(K[ix[v]] in (0,2) for v in spec["core"]) and any(K[ix[v]] == 2 for v in spec["growing"]),
         "actual core slopes and available marked buffer")
    signed = obj["assignment"]
    owners = set()
    T = evaluated // 2
    h = [s*T+v for s,v in zip(K,z,strict=True)]
    weights = []
    for e, (u,v,p) in zip(book["edges"], signed, strict=True):
        charge(4)
        need(all(type(i) is int and 0 <= i < n for i in (u,v,p)) and {names[u],names[v]} == set(e)
             and p not in owners and p > 0 and v > 0 and (u > 0 or p == v)
             and K[v]-K[u] == K[p] and z[v]-z[u] == z[p] and h[v]-h[u] == h[p] > 0,
             "separately checked signed coefficient and actual named edge")
        owners.add(p)
        weights.append(h[v]-h[u])
    need(owners == set(range(1,n)) and set(weights) == set(h[1:]) and len(set(h)) == n,
         "exact retained equal palettes")
    lin = obj["linear"]
    if not lin.get("given"):
        d = lin["dimension"]
        forms = [[Fraction(num,den) for num,den in row] for row in lin["kernel"]]
        x = [Fraction(a,b) for a,b in lin["low_point"]]
        t, eps, shift = lin["direction_t"], Fraction(*lin["epsilon"]), Fraction(*lin["high_shift"])
        need(type(t) is int and t >= 0 and len(x) == d and len(forms) == n and all(len(row)==d for row in forms),
             "exact rational receipt dimensions")
        combo = [a + eps*t**i for i,a in enumerate(x)]
        for u,v,p in signed:
            charge(d)
            need(all(a-b == c for a,b,c in zip(forms[v],forms[u],forms[p],strict=True)), "receipt kernel in nullspace")
        for i, row in enumerate(forms):
            charge(d)
            y = sum(a*b for a,b in zip(row,combo,strict=True)) + shift*K[i]
            need(y * lin["denominator"] == z[i] * lin["common_factor"], "replayed rational perturbation, scale and primitive integer")
        need(all(sum(a*b for a,b in zip(row,x,strict=True)) >= 1
                 for i,row in enumerate(forms) if i and K[i] == 0), "actual feasible low point")
    core = [slot(h[ix[v]], evaluated) for v in spec["core"]]
    rpos = spec["core"].index(r)
    growers = {spec["core"].index(v) for v in spec["growing"]}
    high = [i for i,role in enumerate(core) if i in growers and role[0] == 1]
    buffer = high[0]
    op = [i for i in growers if i != rpos and i not in high]
    c = [0]*len(core)
    c[rpos] = 2*W + sum(core[i][1] for i in high) + len(op)*core[buffer][1]
    c[buffer] = sum(abs(core[buffer][1]-core[i][1]) + 1 + core[buffer][1] for i in op)
    q = goal["quota"].copy()
    q[rpos] = evaluated-book["b"]
    need(c == obj["overhead"] and obj["threshold"] == [q0+2*x for q0,x in zip(q,c,strict=True)]
         and obj["buffer"] == spec["core"][buffer] and not any(c[i] for i in range(len(c)) if i not in growers),
         "selected growth retaining every fixed quota")
    cert = obj["literal"]
    if W <= 64:
        adapted = spec | {"B": W, "seam": 4*W}
        need(cert["core"] == [h[ix[v]] for v in spec["core"]] and
             all(cert["labels"][name] == h[i] for i,name in enumerate(names)),
             "original label receipt preserves every affine retained name")
        endpoint(adapted, cert["core"], cert)
        seam(adapted, cert, True)
        need(obj["threshold"] == cert["threshold"] and cert["mask"] == [], "independent threshold and empty seam")
    else:
        need(cert is None, "wide formal positive has no enlarged original")
    TOTAL["retained_edges"] += len(weights)
    TOTAL["formal_systems"] += 1


def exact_bridge(spec, row, expected):
    route=row["trace"]
    names=row["names"]
    need(route["bridge"]==expected and names[0]==spec["root"] and set(names)==set(spec["retained"]["vertices"]),
         "actual ports and retained identity")
    K,z=row["slopes"],row["offsets"]
    pairs=list(zip(K,z,strict=True))
    need(len(set(pairs))==len(names) and pairs[0]==(0,0) and all(type(k) is type(v) is int for k,v in pairs),
         "physical affine injectivity")
    inventory=[]
    for edge,(u,v,w) in zip(spec["retained"]["edges"],row["assignment"],strict=True):
        charge(4)
        need({names[u],names[v]}==set(edge) and pairs[v]>pairs[u]
             and (K[v]-K[u],z[v]-z[u])==pairs[w], "literal signed exact retained equation")
        inventory.append(pairs[w])
    need(set(inventory)==set(pairs[1:]) and len(inventory)==len(pairs)-1,"distinct exact positive palette")
    p,x,y,t=expected
    middle={u:Fraction(*a) for u,a in route["frozen"].items()}
    ordinary={u:Fraction(*a) for u,a in route["ordinary_low"].items()}
    lam=Fraction(*route["lambda_pair"])
    need(1<lam<2 and set(middle)==set(route["subtree"]) and max(middle.values())==middle[y]==lam
         and not set(ordinary)&set(middle), "actual separate middle and ordinary low classes")
    actual_edges=[e for e in spec["retained"]["edges"] if all(u in middle for u in e)]
    need({frozenset(e) for e in actual_edges}=={frozenset(e) for e in route["edges"]}
         and {abs(middle[u]-middle[v]) for u,v in actual_edges}==set(middle.values())-{middle[y]},
         "actual missing-at-y subtree inventory")
    def power_two(n):
        return n>0 and n&(n-1)==0
    for a in middle.values():
        for b in ordinary.values():
            charge()
            d=a/b
            need(not (power_two(d.numerator) and power_two(d.denominator)), "no cross-collection dyadic class")
    off=dict(zip(names,z,strict=True))
    scale=route["scale"]
    need(all(off[u]==scale*a for u,a in (middle | ordinary).items())
         and off[t]==off[p]-scale*middle[x]
         and off["leaf:"+t+":1"]==off[t]-scale*middle[y], "independent bridge offsets")
    TOTAL["constructed_retained_edges"]+=len(inventory)


def frozen_journal(face,response):
    records={a["key"]:a for a in face["branches"]}
    need(response["byteorder"] in ("little","big") and set(response["branches"])<=set(records)
         and 0<=response["peak_live"]<=6712, "bounded live journal state")
    total_sys=total_props=yielded=0
    witnesses=[]
    for k,row in response["branches"].items():
        spec=records[k]
        s=len(spec["edges"])
        b=spec["retained"]["b"]
        raw, words=b64decode(row["state"],validate=True),b64decode(row["steps"],validate=True)
        charge(2*len(raw)+1)
        counts=row["counts"]
        need(len(raw)==row["attempted"]==counts.get("patterns",0)
             and len(words)==4*len(raw) and len(raw)<=row["total"]==2**s*3**(b-s)
             and all(c in (0,1,2,3) for c in raw)
             and sum(c!=0 for c in raw)==counts.get("admitted",0) and raw.count(2)==counts.get("returned",0),
             "exact type ordinal prefix and state counts")
        steps=[int.from_bytes(words[j:j+4],response["byteorder"]) for j in range(0,len(words),4)]
        need(all(n==0 if c==0 else True for c,n in zip(raw,steps,strict=True)),
             "rejected types have no signature step")
        need(sum(steps)==sum(counts.get(tag,0) for tag in ("root ownership","orientation","ownership","partial collision","system")),
             "exact yielded step receipts")
        for index,c in enumerate(raw):
            if c!=3:
                continue
            witnesses.append(k)
            values=[]
            for i in range(b,0,-1):
                index,q=divmod(index,2 if i<=s else 3)
                values.append(2*q if i<=s else q)
            need(index==0 and response["certificate"]["slopes"]==[0,*reversed(values)],
                 "actual coefficient assignment recovered from witness ordinal")
        total_sys+=counts.get("system",0)
        total_props+=len(raw)
        yielded+=sum(steps)
    actual=response["counters"]
    need(0<=actual["systems"]-total_sys<=1 and total_props+yielded<=actual["proposals"]+actual["systems"],
         "combined attempted-type, signature and system accounting")
    need(witnesses==([response["certificate"]["branch"]] if response["certificate"] else []),"sole first witness state")
    for entry in response["capped_systems"]:
        x=json.loads(entry)
        need(x["branch"] in records and x["phase"]=="system" and
             0<=x["ordinal"]<response["branches"][x["branch"]]["attempted"] and
             x["rows"]<=100_000 and x["peak_rows"]<=20_000 and x["events"]<=2_000_000,
             "preserved exact local incomplete system")
    return {k:dict(row["counts"], attempted=row["attempted"], total=row["total"])
            for k,row in response["branches"].items()}


def fixed():
    path=E/"qualification-001"
    qual,_=read(path/"QUALIFIED.json")
    frozen,_=read(path/"ORIGINALS.json")
    conf,seal=read(path/"FREEZE.json",qual["freeze"])
    r,work=artifact(path/"fixed-001",qual["archives"]["fixed"],seal)
    for mode in ("stale","interrupted"):
        need(artifact(path/(mode+"-001"),qual["archives"][mode],seal) is None,"native adverse phase")
    obs,_=read(path/"interrupted-001/unsealed.json")
    need(obs=={"promoted":False} and conf["phase"]=="fixed","raw interrupted bytes and disjoint fixtures")
    rows=frozen["bridge"]
    for start,end,m,q,ports,old,new in (
        ("F128","F166",128,[158,0,0,5],["p","x","x","t"],{162,5,159},{41,123}),
        ("F416","F538",416,[526,0,0,0,6,1],["p","x","y","t"],{514,265},{127,128,402,403}),
    ):
        base=r["given"][start]
        spec=rows[start]
        big=rows[end]
        literal_graphs(big,end,spec["core"],spec["edges"],q)
        formal(spec,base["begin"])
        cert=base["grown"]
        endpoint(big,cert["core"],cert)
        used=set(spec["goals"][0]["pools"]["t"])
        pending={a["leaf"]:a["label"] for a in cert["allocation"] if a["host"]=="t"}
        need({x for leaf,x in pending.items() if leaf in used}==old and
             {x for leaf,x in pending.items() if leaf not in used}==new,"separate exact old/new bridge labels")
        if start=="F416":
            need(cert["labels"]["leaf:a:1"]==2,"physical fixed branch leaf")
        for cut in base["splice"]["outer_cuts"]:
            seam(big | {"seam":cut},cert | {"mask":[]},False)
        exact_bridge(spec,r["rational"][start],ports)
    exact_bridge(rows["Prefix"],r["rational"]["Prefix"],["p","x","y","t"])
    for key in ("lazy_positive","lazy_shared","lazy_local"):
        frozen_journal(rows["Lazy"],r[key])
    win=r["lazy_positive"]["certificate"]
    spec=next(x for x in rows["Lazy"]["branches"] if x["key"]==win["branch"])
    formal(spec,win)
    need(r["lazy_shared"]["rounds"]==2 and r["lazy_shared"]["shared_cap"]=="proposals"
         and len(r["lazy_local"]["capped_systems"])==4 and
         r["cp_memory"]["max_live"]==6800,"actual shared/local cutoffs and memory observation")
    reuse=r["reused"]
    for key in ("F96","F97"):
        formal(frozen["prior"][key],reuse["supplied"][key]["begin"])
    formal(frozen["prior"]["F1024"],reuse["formal_wide"])
    need(reuse["formal_wide"]["literal"] is None and reuse["structure"]["P3"]["marked"] is False and
         reuse["arithmetic"]["reverse_point"]==[[1,1],[3,2]],"affected exact inherited controls")
    return dict(fixed_groups=r["fixed_groups"],worker=work,memory=r["cp_memory"],
                lazy_probe=r["lazy_positive"]["counters"])


def results():
    rows,orig,method=originals()
    folder=E/"science-001"
    cfg,freeze=read(folder/"FREEZE.json")
    need((cfg["originals"],cfg["method"])==(orig,method),"actual admitted inputs and method")
    read(folder/"ORIGINALS.json",orig)
    read(folder/"CONFIG.json",method)
    outer,_=read(E/"OUTER-SCIENCE.json")
    ctl,_=read(folder/"CONTROLLER.json")
    need(ctl["starts"]==4 and ctl["freeze"]==freeze and
         (outer["native"]["lifetime"],outer["native"]["active"])==(5,0), "complete batch containment and drain")
    report={}
    for face in rows:
        k=face["key"]
        raw,worker=artifact(folder/("science-"+k),ctl["archives"][k],freeze)
        counter=raw["counters"]
        caps=dict(events=795_000_000,proposals=2_000_000,systems=500_000,rows=5_000_000,generated=8_000_000,expanded=8_000_000)
        need(all(0<=counter[c]<=v for c,v in caps.items()),"literal case caps")
        parent=ctl["case_checks"][k]
        need(parent["cpu_seconds"]<3590 and parent["wall_seconds"]<7190 and
             worker["events"]+parent["parent"]["events"]<=800_000_000 and
             worker["input_bytes"]+parent["parent"]["input_bytes"]<=512*1024**2 and
             worker["output_bytes"]+parent["parent"]["output_bytes"]<=64*1024**2,"combined case limits")
        branch_counts=frozen_journal(face,raw)
        x=raw["certificate"]
        need(raw["status"]==("PROVISIONAL_SUPPLIED" if x else "INCOMPLETE"),"scoped exact case result")
        if x:
            b=next(r for r in face["branches"] if r["key"]==x["branch"])
            formal(b,x)
        report[k]=dict(status=raw["status"],scope=raw["scope"],shared_cap=raw["shared_cap"],counters=counter,
                       rounds=raw["rounds"],peak_live=raw["peak_live"],branches=branch_counts,
                       capped=len(raw["capped_systems"]),worker=worker, branch=x["branch"] if x else None,
                       width=x["B"] if x else None,literal=x is not None and x["literal"] is not None,
                       threshold=x["threshold"] if x else None,threshold_m=x["threshold_m"] if x else None)
    return dict(provisional=report)

def main():
    need(Path.cwd() == ROOT and Path(sys.executable).resolve() == ROOT / ".venv/d269-runtime/python.exe", "actual audit checkout")
    [mode] = sys.argv[1:]
    if mode == "roster":
        rows, seal, method = originals()
        branches = [b for obj in rows for b in obj["branches"]]
        out = dict(keys=[r["key"] for r in rows], goals=len(rows), branches=len(branches), originals=seal, method=method,
                   max_order=max(b["goals"][0]["row"]["order"] for b in branches),
                   retained_max=max(b["retained"]["b"] for b in branches))
    else:
        need(mode in ("fixed", "results"), "exact audit scope")
        out = fixed() if mode == "fixed" else results()
    out.update(status="PASS", metrics=dict(TOTAL), cpu_seconds=process_time()-START_CPU,
               wall_seconds=perf_counter()-START_WALL)
    data = (json.dumps(out, indent=2) + "\n").encode()
    need(len(data) <= 2*1024**2, "bounded audit write")
    with (E/("AUDIT_"+mode.upper()+".json")).open("xb") as dest:
        dest.write(data)
    print(mode, out["status"], out["metrics"])


if __name__ == "__main__":
    main()
