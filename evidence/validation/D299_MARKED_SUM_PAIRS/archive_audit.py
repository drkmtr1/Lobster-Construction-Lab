"""Independent named marked-base and sum-pair audit. No solver, protected-checker or native imports."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNTIME = ROOT / ".venv/d269-runtime"
READS = [0, 0]


def require(ok, text):
    if not ok:
        raise ValueError(text)


def raw(path, seal=None, size=None):
    data = path.read_bytes()
    READS[0] += 1
    READS[1] += len(data)
    require(READS[1] <= 22*1024**2, "independent audit read reserve")
    require(size is None or len(data) == size, f"actual bytes at {path.name}")
    require(seal is None or sha256(data).hexdigest() == seal, f"actual digest at {path.name}")
    return data


def read(path, seal=None, size=None):
    return json.loads(raw(path, seal, size))


def digest(graph):
    canonical = dict(vertices=sorted(graph["vertices"]), edges=sorted(sorted(e) for e in graph["edges"]))
    canonical.update({key: graph[key] for key in ("profile","spine","roles") if key in graph})
    return sha256(json.dumps(canonical, sort_keys=True, separators=(",",":"), ensure_ascii=False).encode()).hexdigest()


def literal(row, values, final=False):
    graph = row["graph"]
    names = graph["vertices"]
    require(len(values) == len(names) == len(set(values)) and all(type(x) is int for x in values), "literal integer palette")
    require(values and min(values) == 0 and max(values) <= row["cap"], "literal span cap")
    labels = dict(zip(names, values))
    n = len(graph["edges"])
    differences = [abs(labels[u]-labels[v]) for u,v in graph["edges"]]
    require(sorted(differences) == list(range(1,n+1)), "actual full spectrum")
    if final:
        require(sorted(values) == list(range(n+1)), "ordinary final palette")
        inv = {row["reverse_map"][u]: x for u,x in labels.items()}
        require(set(inv) == set(row["reversed"]["vertices"]) and sorted(abs(inv[u]-inv[v]) for u,v in row["reversed"]["edges"]) == sorted(differences), "literal reversal spectrum")
    return differences


def independently_group(row):
    graph = row["graph"]
    neighbors = {v: [] for v in graph["vertices"]}
    for u,v in graph["edges"]:
        neighbors[u].append(v)
        neighbors[v].append(u)
    core = {v for v in neighbors if len(neighbors[v]) > 1} if len(neighbors) > 2 else set(neighbors)
    core_edges = [e for e in graph["edges"] if set(e) <= core]
    pools = {u: set(neighbors[u])-core for u in core}
    require(core == set(row["core"]) and core_edges == row["core_edges"]
            and pools == {k:set(v) for k,v in row["leaf_pools"].items()}
            and row["cap"] == len(core_edges)+len(graph["edges"]), "actual core and cap")
    require(digest(graph)==row["digest"] and digest(row["reversed"])==row["reverse_digest"], "actual graph seals")
    reverse = row["reverse_map"]
    require({frozenset(reverse[v] for v in e) for e in graph["edges"]} == {frozenset(e) for e in row["reversed"]["edges"]}, "actual reverse edge map")
    return pools, core_edges


def freeze_audit(folder):
    data = raw(folder/"FREEZE.json")
    freeze = json.loads(data)
    require(freeze["source_paths"].keys()==freeze["source"].keys(), "complete source paths")
    for label, record in freeze["source"].items():
        raw(ROOT/freeze["source_paths"][label],record["sha256"],record["bytes"])
    for name, record in freeze["runtime"].items():
        raw(RUNTIME/name,record["sha256"],record["bytes"])
    return freeze, sha256(data).hexdigest()


def lifecycle(base, mode, seal):
    folder=base/(mode+"-001")
    archived=read(folder/"archive.json")
    require(archived["status"]=="PASS" and archived["freeze"]==seal and archived["mode"]==mode
            and archived["stats"]["active"]==0 and archived["stats"]["lifetime"]==1
            and archived["commit_caps"]==[512*1024**2]*2 and max(archived["peak_commit"])<=512*1024**2,"literal native archive")
    if mode in ("fixed","science"):
        receipt=read(folder/"receipt.json",archived["receipt"])
        require(receipt["status"]=="PASS" and receipt["freeze"]==seal,"literal result receipt")
        for file,info in receipt["bindings"].items():
            raw(folder/file,info["sha256"],info["bytes"])
        return receipt
    require(archived["receipt"] is None and not (folder/"receipt.json").exists(),"no result from adverse native branch")
    return None


def audit_certificate(spec, cert, enforce_height):
    row,base,root,mark = spec["row"],spec["base"],spec["root"],spec["mark"]
    pools,edges = independently_group(row)
    m = len(row["graph"]["edges"])
    require({u:set(v) for u,v in spec["pools"].items()}==pools and digest(base)==spec["digest"],
            "actual base and named pools")
    require({frozenset(e) for e in base["edges"]}==
            ({frozenset(e) for e in edges} | {frozenset(e) for e in spec["retained"].items()}),
            "literal retained base incidences")
    f = cert["base_labels"]
    d,L = cert["scale"],cert["L"]
    require(set(f)==set(base["vertices"]) and f[root]==0 and len(set(f.values()))==len(f)
            and all(type(x) is int and x>=0 for x in f.values()) and max(f.values())==L
            and f[mark]==cert["marked"] and type(d) is int and 2<=d and d%2==0 and d*L<=m,
            "literal consistent marked input")
    w = sorted(abs(f[u]-f[v]) for u,v in base["edges"])
    require([0]+w==sorted(f.values()),"exact base spectra")
    if enforce_height:
        require(L<=spec["cap"] and 2*f[mark]>=L,"literal registered half-height")
    prepared = {u:d*x for u,x in f.items()}
    remaining = set(range(1,m+1))-set(prepared.values())
    count = Counter()
    for host,j,i,k,u,v,x,z in cert["receipts"]:
        require(host!=root and host in pools and type(j) is type(i) is type(k) is int
                and 1<=j<d//2 and 0<=i<L and 0<=k<L and x==i*d+j and z==k*d+d-j,
                "independent actual indexed arithmetic")
        require(u!=v and {u,v}<=pools[host] and u not in prepared and v not in prepared
                and x!=z and {x,z}<=remaining
                and {abs(prepared[host]-x),abs(prepared[host]-z)}=={x,z},
                "independent literal reflected pair")
        count[host] += 2
        remaining.difference_update({x,z})
        prepared[u],prepared[v] = x,z
    require(all(count[u]==len(pool)-int(u in spec["retained"]) for u,pool in pools.items() if u!=root),
            "literal nonroot quotas")
    pairs = cert["root_receipts"]
    require(len(pairs)==len(pools[root]) and {u for u,_ in pairs}==pools[root]
            and {x for _,x in pairs}==remaining,"literal root residuals including tail")
    prepared.update(pairs)
    require(prepared==cert["labels"],"all actual labels reconstructed")
    values = [prepared[v] for v in row["graph"]["vertices"]]
    difference = literal(row,values,True)
    rev = {row["reverse_map"][u]:x for u,x in prepared.items()}
    require(rev==cert["reverse"] and sorted(difference)==cert["weights"]==cert["reverse_weights"]
            ==sorted(abs(rev[u]-rev[v]) for u,v in row["reversed"]["edges"]),"independent actual reverse spectra")
    return dict(L=L,marked=f[mark],order=m+1,spectrum=w,scale=d,pairs=len(cert["receipts"]),
                root_receipts=len(pairs),full_differences=2*m)


def audit_registry(rows):
    explicit = (
        ("A","01234","01 12 23 34","0","4","13",215,126,80,10),
        ("B","012345","01 12 23 34 45","0","5","",126,80,40,10),
        ("C","0123456","01 12 23 14 25 36","4","6","025",318,186,120,15),
        ("D","rtabce","rt ra rb tc te","a","c","rtbe",298,174,112,14),
        ("E","01234567","01 12 23 14 15 26 37","4","7","01567",401,234,153,19),
    )
    require(len(rows)==len(explicit),"exact registry length")
    identities = {}
    for spec,data in zip(rows,explicit):
        key,names,edges,r,t,odd,order,qr,qt,cap = data
        row = spec["row"]
        pools,incidences = independently_group(row)
        graph = {frozenset(e) for e in edges.split()}
        require(row["case"]==key and row["core"]==list(names) and set(pools)==set(names)
                and {frozenset(e) for e in incidences}==graph and spec["root"]==r and spec["mark"]==t
                and row["order"]==order and len(pools[r])==qr and len(pools[t])==qt and spec["cap"]==cap,
                "actual registered names and numeric inputs")
        quotas = {r:qr,t:qt}
        first = next(x for x in names if x not in quotas)
        for u in names:
            if u in (r,t):
                continue
            degree = sum(u in edge for edge in graph)
            quotas[u] = (1 if u in odd else 2 if degree==1 else 0)+2*(u==first and key!="B")
        require(all(pools[u]=={f"leaf:{u}:{j+1}" for j in range(quotas[u])} for u in names)
                and {u:set(v) for u,v in spec["pools"].items()}==pools,"every exact named quota")
        held = {u:f"leaf:{u}:1" for u in odd}
        base = spec["base"]
        require(spec["retained"]==held and set(base["vertices"])==set(names).union(held.values())
                and {frozenset(e) for e in base["edges"]}==graph|{frozenset(e) for e in held.items()}
                and digest(base)==spec["digest"] and len(base["edges"])<=12,"actual retained names and base digest")
        even = {u:quotas[u]-int(u in held) for u in names if u!=r}
        require(even==spec["even"] and spec["E"]==sum(v for u,v in even.items() if u!=t),
                "literal even remainder")
        identities[key] = [spec["digest"],row["digest"],row["reverse_digest"]]
    return identities


def audit_fixed_identity(roster, archived):
    expected = {
        "endpoint": ("rwt","rw wt","r","t",{"r":8,"w":0,"t":6}),
        "dispersed": ("01234567","01 12 23 14 15 26 37","4","7",
                      dict(zip("01234567",(1,1,1,0,42,2,1,41)))),
    }
    ids = {}
    for key,(names,expected_edges,r,t,quotas) in expected.items():
        spec = roster[key]
        row = spec["row"]
        pools,edges = independently_group(row)
        require(row["core"]==list(names) and {frozenset(e) for e in edges}==
                {frozenset(e) for e in expected_edges.split()} and spec["root"]==r and spec["mark"]==t,
                "actual two fixed named originals")
        require(all(pools[u]=={f"leaf:{u}:{j+1}" for j in range(quotas[u])} for u in names),
                "fixed exact declared quotas and names")
        held = {u:f"leaf:{u}:1" for u in names if u!=r and quotas[u]%2}
        require(spec["retained"]==held and set(spec["base"]["vertices"])==set(names).union(held.values()),
                "fixed actual base names")
        ids[key] = [spec["digest"],row["digest"],row["reverse_digest"]]
    require(ids["dispersed"][0]==archived["base"],"exact archived E operand")
    return ids


def main(mode):
    start,cpu = perf_counter(),process_time()
    fixed = HERE/"fixed-release-001"
    freeze,seal = freeze_audit(fixed)
    rows = read(fixed/"REGISTRY.json",freeze["registry"])["rows"]
    identities = audit_registry(rows)
    roster = read(fixed/"ORIGINALS.json",freeze["originals"])
    old = read(ROOT/freeze["source_paths"]["d297_e"],freeze["source"]["d297_e"]["sha256"])
    fixtures = audit_fixed_identity(roster,old)
    receipt = lifecycle(fixed,"fixed",seal)
    for bad in ("stale","interrupted"):
        lifecycle(fixed,bad,seal)
        require((fixed/(bad+"-001")/"admission.json").exists()==(bad=="interrupted"),"precise adverse boundary")
    gate = read(fixed/"QUALIFIED.json")
    require(gate["freeze"]==seal and gate["registry"]==freeze["registry"]
            and gate["malformed_receipt"]==gate["same_length_collision"]=="REJECTED","exact receipt controls")
    data = read(fixed/"fixed-001/D299_CONTROLS.json")
    certificates = data["certificates"]
    require(certificates["dispersed"]["base_labels"]==old["certificate"]["base_labels"]
            and [r[:4] for r in certificates["endpoint"]["receipts"]]==[["t",j,0,0] for j in (1,2,3)]
            and [r[:4] for r in certificates["dispersed"]["receipts"]]==
                 [["5",1,0,5],["7",1,1,7],["7",1,2,6]]+[["7",j,i,8-i] for j in (2,3) for i in range(9)],
            "exact prescribed fixed allocations")
    reports = {k:audit_certificate(roster[k],v,k!="empty") for k,v in certificates.items()}
    received = data["pooled"]
    require(len({(layer,i) for _,layer,i,k in received})==len(received)
            and len({(layer,k) for _,layer,i,k in received})==len(received)
            and all(1<=layer<=2 and i+k==data["ranks"][u]-1 for u,layer,i,k in received)
            and Counter((u,i,k) for u,layer,i,k in received)=={(u,i,k):count for u,i,k,count in data["real"]},
            "literal pooled occurrences, rows and colors")
    for engine,out in data["engines"].items():
        require(out[0]["status"]=="POSITIVE" and out[1]["status"]=="EXHAUSTED","actual fixed branch outcomes")
        h=out[0]["labels"]
        require([0]+sorted(abs(h[u]-h[v]) for u,v in roster["endpoint"]["base"]["edges"])==sorted(h.values())
                and h["r"]==0 and 2*h["t"]>=max(h.values()),"fixed marked engine positive")
    require(data["determinant"]==[1,[1,2]] and data["counter"]["status"]=="INCOMPLETE"
            and data["screens"]==[[True,False],[True,True],[False,False],[True,True]]
            and receipt["science_nodes"]==0,"executed current arithmetic and exact fixed scope")
    branch_labels=data["branch_labels"]
    require([0]+sorted(abs(branch_labels[u]-branch_labels[v]) for u,v in data["branch"]["edges"])
            ==sorted(branch_labels.values()) and 3*branch_labels["t"]>2*branch_labels["w"],
            "independent nonunary height receipt")
    result = dict(status="PASS",registered=len(rows),identities=identities,fixed_identities=fixtures,
                  fixed_freeze=seal,source_bindings=len(freeze["source"]),runtime_bindings=len(freeze["runtime"]),
                  fixed_certificates=reports,fixed_named=receipt["named_evaluations"],pooled_occurrences=len(received))
    if mode=="science":
        science=HERE/"science-release-001"
        blob=raw(science/"FREEZE.json")
        active=json.loads(blob)
        require(all(active[k]==freeze[k] for k in ("source","source_paths","runtime","settings","maximum_commit")),
                "exact actually qualified identity")
        require(read(science/"ORIGINALS.json",active["originals"])=={"rows":rows},"exact scientific originals")
        read(fixed/"QUALIFIED.json",active["qualification"])
        checked=read(HERE/"FIXED_AUDIT.json",active["fixed_audit"])
        require(checked["status"]=="PASS" and checked["fixed_freeze"]==seal,"exact fixed audit")
        native=lifecycle(science,"science",sha256(blob).hexdigest())
        folder=science/"science-001"
        dispositions=read(folder/"DISPOSITIONS.json")
        require(list(dispositions)==list(identities) and native["report"]["dispositions"]==dispositions,
                "every exact registered result status")
        positives = {}
        stopped = None
        starts = adverse_starts = 0
        for spec in rows:
            case=spec["row"]["case"]
            path=folder/(case+".json")
            status=dispositions[case]
            if status=="UNVISITED":
                require(stopped is not None and not path.exists(),"unvisited remains unopened after stop")
                continue
            require(stopped is None,"no traversals after terminal result")
            out=read(path)
            starts += 1
            adverse_starts += int("adverse" in out)
            require(out["status"]==status and [out[k] for k in ("base","original","reverse")]==identities[case]
                    and out["primary_events"]<=16_000_000 and out.get("adverse_events",0)<=32_000_000,
                    "registered capped result")
            if status=="POSITIVE":
                require(out["primary"]["status"]=="POSITIVE" and "adverse" not in out,"exact positive route")
                positives[case]=audit_certificate(spec,out["certificate"],True)
            elif status=="CONTRADICTION_REVIEW_REQUIRED":
                require(out["primary"]["status"]=="EXHAUSTED" and out["adverse"]["status"]=="POSITIVE",
                        "literal disagreement")
                result["contradictory_operand"]=audit_certificate(spec,out["certificate"],True)
            elif status=="COMPACT_EXCLUDED":
                require(out["primary"]["status"]==out["adverse"]["status"]=="EXHAUSTED",
                        "independent bounded exhaustions")
            else:
                require(status=="INCOMPLETE","scoped unfinished result")
            if status!="POSITIVE":
                stopped=case
        stats=native["report"]
        require(stats["primary_starts"]==starts<=5 and stats["adverse_starts"]==adverse_starts<=1
                and stats["stopped"]==stopped,"exact traversal starts and terminal state")
        result.update(dispositions=dispositions,positives=positives,science_named=native["named_evaluations"])
    result.update(reads=READS[0],read_bytes=READS[1],cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start)
    output=HERE/("FIXED_AUDIT.json" if mode=="fixed" else "ARCHIVE_AUDIT.json")
    with output.open("x",encoding="utf8",newline="\n") as stream:
        json.dump(result,stream,separators=(",",":"))
        stream.write("\n")


if __name__=="__main__":
    require(sys.argv[1:] in (["fixed"],["science"]),"exact audit mode")
    main(sys.argv[1])
