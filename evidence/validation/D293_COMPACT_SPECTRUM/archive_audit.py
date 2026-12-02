"""Independent literal archive audit. No solver, protected-checker or native imports."""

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


def source(row, state):
    pools, core_edges = independently_group(row)
    labels = dict(zip(row["graph"]["vertices"], state))
    s = len(core_edges)
    require(sorted(labels[u] for u in pools) == list(range(s+1)) and
            sorted(abs(labels[u]-labels[v]) for u,v in core_edges)==list(range(1,s+1)), "actual graceful core source")
    weight = s+1
    for parent in sorted(pools,key=labels.get):
        end = weight+len(pools[parent])
        require(sorted(labels[leaf]-labels[parent] for leaf in pools[parent])==list(range(weight,end)), "actual compact source groups")
        weight = end
    require(weight==len(state), "compact source full weight inventory")


def replay(row, history):
    require(history and history[0]["move"] is None, "recorded compact source")
    source(row,history[0]["state"])
    graphs = row["graph"]
    names = graphs["vertices"]
    edges = [(names.index(u),names.index(v)) for u,v in graphs["edges"]]
    for i, stage in enumerate(history):
        new = stage["state"]
        literal(row,new,i==len(history)-1)
        if not i:
            continue
        old = history[i-1]["state"]
        cuts, signs, signed = stage["move"]
        require(len(set(cuts))==len(cuts) in (1,2) and all(type(j) is int and 0<=j<len(edges) for j in cuts), "actual cut roster")
        cut_edges = [edges[j] for j in cuts]
        require([new[v]-new[u] for u,v in cut_edges]==signed and
                sorted(abs(x) for x in signed)==sorted(abs(old[v]-old[u]) for u,v in cut_edges), "exact cut allocation")
        unseen = set(range(len(new)))
        components = []
        kept = [e for j,e in enumerate(edges) if j not in cuts]
        while unseen:
            reached = {min(unseen)}
            while True:
                more = reached | {u for u,v in kept if v in reached} | {v for u,v in kept if u in reached}
                if more == reached:
                    break
                reached = more
            components.append(reached)
            unseen -= reached
        require(len(components)==len(signs)==len(cuts)+1 and all(eps in (-1,1) for eps in signs), "actual component orientations")
        for group, eps in zip(components,signs):
            require(len({new[i]-eps*old[i] for i in group})==1, "literal connected component isometry")
    return dict(stages=len(history),moves=len(history)-1,max_span=max(max(x["state"]) for x in history),
                final_spectrum=literal(row,history[-1]["state"],True))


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


def registry_audit(rows):
    prior = [x for x in read(ROOT/"evidence/validation/D292_WIDTH_RENEWAL/fixed-release-001/REGISTRY.json",
                            "16688d65b3f65bda87061d0ea324b556309e23c637f8dcd856f6f7299eb47c58") if x["proof"]]
    by_origin={x["digest"]:x for x in prior}
    profiles = {"profile-1":[[2,2,0],[],[],[]],"profile-2":[[2],[0],[],[2],[]],"profile-3":[[3],[3]]}
    require(len(rows)==len({x["digest"] for x in rows})==15 and max(x["order"] for x in rows)==12,"exact registry cardinality")
    for row in rows:
        independently_group(row)
        graph=row["graph"]
        require(len(graph["vertices"])==row["order"],"literal registry order")
        if row["case"] in profiles:
            p=profiles[row["case"]]
            require(graph["profile"]==p,"exact registered spine profile")
            expected=[{f"s:{i-1}",f"s:{i}"} for i in range(1,len(p))]
            for i,section in enumerate(p):
                for j,count in enumerate(section):
                    expected.append({f"s:{i}",f"b:{i}:{j}"})
                    expected.extend({f"b:{i}:{j}",f"l:{i}:{j}:{k}"} for k in range(count))
            require([set(e) for e in graph["edges"]]==expected,"exact named profile edges")
        else:
            old=by_origin[row["origins"]["seed"]]
            hub=f"v:{old['hub']}"
            arms=[v for v in old["graph"]["vertices"] if v in {f"v:{i}" for i in old["hosts"]} and v!=hub]
            kind=row["case"].partition("+")[2]
            hosts={"":[],"arm":arms[:1],"two-arms":arms[:2],"hub":[hub]}[kind]
            require(row["origins"]["hosts"]==hosts,"exact selected actual hosts")
            extras=[[host,f"growth:{host}:{i}"] for host in hosts for i in range(2)]
            require(graph["edges"]==old["graph"]["edges"]+extras and graph["vertices"]==old["graph"]["vertices"]+[e[1] for e in extras],"exact original plus stated leaves")


def main(mode):
    start=perf_counter()
    cpu=process_time()
    fixed=HERE/"fixed-release-001"
    freeze, seal=freeze_audit(fixed)
    roster=read(fixed/"ORIGINALS.json",freeze["originals"])
    rows=read(fixed/"REGISTRY.json",freeze["registry"])["rows"]
    registry_audit(rows)
    fixed_receipt=lifecycle(fixed,"fixed",seal)
    for adverse in ("stale","interrupted"):
        lifecycle(fixed,adverse,seal)
    results=read(fixed/"fixed-001/CONTROL_RESULTS.json")
    literal(roster["n159"],results["shifted_residues"],True)
    require([len(set(r)) for r in results["n225_moves"]]==[5,5,5,5,5,4,5,5,5,4],"historical single moves")
    require([max(r)-min(r) for r in results["n225_history"]]==[10,10,10,6,5,5,4],"historical plateau spans")
    for r,steps in zip(results["n225_history"],results["n225_signed"]):
        require([v-u for u,v in zip(r,r[1:])]==steps,"historical signed integration")
    example=results["two_host"]
    fixed_move=[example["cuts"],example["orientations"],example["signed"]]
    replay(roster["two-host"],[dict(state=example["source"],move=None),dict(state=example["repaired"],move=fixed_move)])
    replay(roster["n159"],results["fixed_forward"]["history"])
    report=dict(status="PASS",registered=len(rows),fixed_named_evaluations=fixed_receipt["named_evaluations"],
                fixed_freeze=seal,source_bindings=len(freeze["source"]),runtime_bindings=len(freeze["runtime"]),historical_rows=17)
    if mode=="science":
        base=HERE/"science-release-001"
        scientific_bytes=raw(base/"FREEZE.json")
        scientific=json.loads(scientific_bytes)
        require(all(scientific[k]==freeze[k] for k in ("source","source_paths","runtime","maximum_commit","settings")),"exact qualified release equality")
        require(read(base/"ORIGINALS.json",scientific["originals"])["rows"]==rows,"exact science originals")
        read(fixed/"QUALIFIED.json",scientific["qualification"])
        fixed_audit=read(HERE/"FIXED_AUDIT.json",scientific["fixed_audit"])
        require(fixed_audit["fixed_freeze"]==seal and fixed_audit["status"]=="PASS","exact independent fixed audit")
        receipt=lifecycle(base,"science",sha256(scientific_bytes).hexdigest())
        folder=base/"science-001"
        dispositions=read(folder/"RAW_DISPOSITIONS.json")
        require([x["case"] for x in dispositions]==[r["case"] for r in rows],"exact dispositions")
        positives={}
        for row, disposition in zip(rows,dispositions):
            if disposition["status"]=="UNVISITED_AFTER_STOP":
                require(not (folder/f"{row['case']}.json").exists(),"literal unvisited key")
                continue
            outcome=read(folder/f"{row['case']}.json")
            require(outcome["digest"]==row["digest"] and outcome["status"]==disposition["status"],"exact case outcome")
            if outcome["status"]=="POSITIVE":
                positives[row["case"]]=replay(row,outcome["history"])
            if outcome.get("corroboration",{}).get("ordinary") is not None:
                literal(row,outcome["corroboration"]["ordinary"],True)
        report.update(dispositions=dispositions,positives=positives,named_evaluations=receipt["named_evaluations"])
    report.update(reads=READS[0],read_bytes=READS[1],cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start)
    output="FIXED_AUDIT.json" if mode=="fixed" else "ARCHIVE_AUDIT.json"
    with (HERE/output).open("x",encoding="utf8",newline="\n") as stream:
        json.dump(report,stream,separators=(",",":"))
        stream.write("\n")


if __name__=="__main__":
    require(sys.argv[1:] in (["fixed"],["science"]),"exact independent audit mode")
    main(sys.argv[1])
