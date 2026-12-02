"""Independent exact bank audit. No solver, protected-checker or native imports."""

from hashlib import sha256
from itertools import permutations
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


def audit_endpoint(row, cert):
    pools, edges=independently_group(row)
    values=cert["labels"]
    differences=literal(row,values,True)
    all_labels=dict(zip(row["graph"]["vertices"],values))
    core=cert["core"]
    m=len(differences)
    spectrum={abs(all_labels[u]-all_labels[v]) for u,v in edges}
    require(core=={u:all_labels[u] for u in pools} and sorted(spectrum)==cert["spectrum"],"actual endpoint core")
    R=set(range(m+1))-set(core.values())
    remaining=set(range(1,len(edges)+1))-spectrum
    order=cert["order"]
    require(len(order)==len(set(order)) and set(order)=={u for u in pools if pools[u]},"actual complete positive order")
    require(len(order)==len(cert["banks"]),"actual bank count")
    next_weight=len(edges)+1
    expected={}
    for u, bank in zip(order,cert["banks"]):
        stop=next_weight+len(pools[u])
        high=set(range(next_weight,stop))-spectrum
        low=bank["low"]
        require(bank["parent"]==u and bank["interval"]==[next_weight,stop-1] and sorted(high)==bank["high"],"actual high-bank ownership")
        require(len(set(low))==len(low) and set(low)<=remaining and len(low)+len(high)==len(pools[u]),"exact low exchange")
        remaining-=set(low)
        expected[u]=high|set(low)
        actual={abs(all_labels[u]-all_labels[v]) for v in pools[u]}
        require(actual==expected[u],"actual reconstructed leaf ownership")
        next_weight=stop
    require(next_weight==m+1 and not remaining,"complete bank palette")
    seen_weights=set()
    seen_labels=set()
    options=[]
    for token in cert["assignment"]:
        u,d,x=token["parent"],token["weight"],token["label"]
        allowed=sorted({core[u]-d,core[u]+d} & R)
        require(d in expected[u] and d not in seen_weights and x not in seen_labels and x in allowed
                and allowed==token["options"] and x in {all_labels[v] for v in pools[u]},"literal actual assignment")
        options.append(set(allowed))
        seen_labels.add(x)
        seen_weights.add(d)
    require(seen_labels==R and seen_weights==set(range(1,m+1))-spectrum,"exact residual palette")
    if cert["components"]:
        remaining_labels=set(R)
        groups=[]
        while remaining_labels:
            vertices={min(remaining_labels)}
            while True:
                enlarged=vertices.union(*(choice for choice in options if choice & vertices))
                if enlarged==vertices:
                    break
                vertices=enlarged
            incident={i for i, choice in enumerate(options) if choice & vertices}
            require(len(incident)==len(vertices),"literal component balance")
            groups.append(dict(vertices=sorted(vertices),tokens=sorted(incident)))
            remaining_labels-=vertices
        require(cert["components"]==groups,"literal component receipt")
    g=cert.get("source_core")
    def compatible(g):
        return (set(g)==set(pools) and sorted(g.values())==list(range(len(pools)))
                and sorted(abs(g[u]-g[v]) for u,v in edges)==list(range(1,len(pools)))
                and order==sorted(order,key=g.get))
    classification=cert.get("classification","FIXED_ENGINE_ONLY")
    scanned=0
    if classification=="SOURCE_COMPATIBLE":
        require(compatible(g),"literal graceful source in that order")
    elif classification=="DIRECT_BYPASS":
        require(g is None,"direct classification source sentinel")
        for seq in permutations(range(len(pools))):
            scanned+=1
            require(scanned<=100_000 and not compatible(dict(zip(sorted(pools),seq))),"no graceful source for recorded order")
    return dict(order=len(pools),pendants=len(R),difference_count=len(differences),
                classification=classification,source_orders_examined=scanned,differences=differences)


def registro(rows):
    prior={row["case"]:row for row in read(ROOT/"evidence/validation/D293_COMPACT_SPECTRUM/science-release-001/ORIGINALS.json",
             "b6e6cf9c4db0c2ea1d3063ddde08570a7ff396218dd82ed6cd84d6e895ffef4d")["rows"]}
    specs=[("subdivided-9+arm",None),("dense-456",[[4,5,6]]),("corona-8+two-arms",None),
           ("dense-direct",[[4,4,0,0],[3]]),("empty-middle",[[3,4],[],[3,0]]),
           ("empty-tail",[[2,4],[0],[3],[]])]
    require([r["case"] for r in rows]==[name for name,_ in specs] and max(r["order"] for r in rows)==19,"exact six-key registry")
    for row,(name,p) in zip(rows,specs):
        independently_group(row)
        if p is None:
            require(row==prior[name],"identical borrowed frozen original and reversal")
            continue
        graph=row["graph"]
        require(graph["profile"]==p and row["spine"]==[f"s:{i}" for i in range(len(p))],"exact physical profile and spine")
        expected=[{f"s:{i-1}",f"s:{i}"} for i in range(1,len(p))]
        for i,section in enumerate(p):
            for j,q in enumerate(section):
                expected.append({f"s:{i}",f"b:{i}:{j}"})
                expected.extend({f"b:{i}:{j}",f"l:{i}:{j}:{k}"} for k in range(q))
        require([set(e) for e in graph["edges"]]==expected,"actual named incidences")


def main(mode):
    start=perf_counter()
    cpu=process_time()
    fixed=HERE/"fixed-release-001"
    freeze,seal=freeze_audit(fixed)
    rows=read(fixed/"REGISTRY.json",freeze["registry"])["rows"]
    roster=read(fixed/"ORIGINALS.json",freeze["originals"])
    registro(rows)
    receipt=lifecycle(fixed,"fixed",seal)
    for adverse in ("stale","interrupted"):
        lifecycle(fixed,adverse,seal)
    records=read(fixed/"fixed-001/CONTROL_RESULTS.json")
    fixed_certificates=[audit_endpoint(roster[key], records[record]) for key,record in (("two-host","two_host"),("direct-only","direct_only"))]
    for key in ("fixed_primary","fixed_independent"):
        fixed_certificates.append(audit_endpoint(roster["zero-unequal"],records[key]["certificate"]))
    require(records["coarse"]["screens"]==[True,True] and records["residue"]["screens"]==[True,False],"fixed exact screen split")
    history=records["historical"]
    require([max(r)-min(r) for r in history["n225_history"]]==[10,10,10,6,5,5,4],"fixed plateau control")
    literal(roster["n159"],history["shifted_residues"],True)
    report=dict(status="PASS",registered=len(rows),fixed_freeze=seal,source_bindings=len(freeze["source"]),
                runtime_bindings=len(freeze["runtime"]),fixed_named=receipt["named_evaluations"],fixed_operands=fixed_certificates)
    if mode=="science":
        sf=HERE/"science-release-001"
        data=raw(sf/"FREEZE.json")
        active=json.loads(data)
        require(all(active[k]==freeze[k] for k in ("source","source_paths","runtime","settings","maximum_commit")),"qualified actual source identity")
        require(read(sf/"ORIGINALS.json",active["originals"])["rows"]==rows,"frozen exact originals")
        read(fixed/"QUALIFIED.json",active["qualification"])
        audited=read(HERE/"FIXED_AUDIT.json",active["fixed_audit"])
        require(audited["fixed_freeze"]==seal and audited["status"]=="PASS","independent fixed gate")
        sreceipt=lifecycle(sf,"science",sha256(data).hexdigest())
        folder=sf/"science-001"
        dispositions=read(folder/"RAW_DISPOSITIONS.json")
        require([row["case"] for row in rows]==[row["case"] for row in dispositions],"all exact status keys")
        positives={}
        for row, disposition in zip(rows,dispositions):
            path=folder/f"{row['case']}.json"
            if disposition["status"]=="UNVISITED_AFTER_STOP":
                require(not path.exists(),"unvisited case stays unopened")
                continue
            result=read(path)
            require(result["status"]==disposition["status"] and result["digest"]==row["digest"],"literal case status")
            if "certificate" in result:
                positives[row["case"]]=audit_endpoint(row,result["certificate"])
            if "ordinary" in result:
                literal(row,result["ordinary"],True)
        report.update(dispositions=dispositions,positives=positives,scientific_named=sreceipt["named_evaluations"])
    report.update(reads=READS[0],read_bytes=READS[1],cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start)
    name="FIXED_AUDIT.json" if mode=="fixed" else "ARCHIVE_AUDIT.json"
    with (HERE/name).open("x",encoding="utf8",newline="\n") as stream:
        json.dump(report,stream,separators=(",",":"))
        stream.write("\n")


if __name__=="__main__":
    require(sys.argv[1:] in (["fixed"],["science"]),"exact audit mode")
    main(sys.argv[1])


