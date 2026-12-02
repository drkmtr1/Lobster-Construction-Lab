"""Independent named parity-base audit. No solver, protected-checker or native imports."""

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


def audit_certificate(spec, cert):
    row, base, root = spec["row"], spec["base"], spec["root"]
    pools, core = independently_group(row)
    old = cert["base_labels"]
    require(set(old) == set(base["vertices"]) and old[root] == 0
            and all(type(x) is int and x >= 0 for x in old.values())
            and len(set(old.values())) == len(old), "literal integer consistent palette")
    old_weights = sorted(abs(old[u]-old[v]) for u,v in base["edges"])
    require(old_weights == sorted(set(old.values())-{0})
            and max(old.values()) == cert["base_max"] <= spec["cap"], "actual named compact weights")
    m = len(row["graph"]["edges"])
    d = 2*(spec["b"]+spec["even"]) if spec["even"] else 1
    require(cert["scale"] == d and d*max(old.values()) <= m, "actual scale and capacity")
    values = {name:d*x for name,x in old.items()}
    occupied = set(values.values())
    for host,u,v,x,y in cert["pairs"]:
        require(host != root and u != v and {u,v} <= pools[host]
                and u not in values and v not in values and not {x,y} & occupied
                and 0 < x < y < values[host] and x+y == values[host],
                "literal pair identity and equality")
        values[u], values[v] = x,y
        occupied.update((x,y))
    require(len(cert["pairs"])*2 == spec["even"], "all actual nonroot pairs")
    require({v for v,_ in cert["root_receipts"]} == pools[root]
            and len(cert["root_receipts"]) == len(pools[root])
            and {x for _,x in cert["root_receipts"]} == set(range(1,m+1))-occupied,
            "literal remaining zero-host quota")
    values.update(cert["root_receipts"])
    require(values == cert["labels"] and all(type(x) is int for x in values.values()), "actual named assignment")
    graph = row["graph"]
    differences = literal(row,[values[v] for v in graph["vertices"]],True)
    reverse = {row["reverse_map"][v]:x for v,x in values.items()}
    reverse_diff = sorted(abs(reverse[u]-reverse[v]) for u,v in row["reversed"]["edges"])
    require(sorted(differences) == cert["weights"] == cert["reverse_weights"] == reverse_diff
            and reverse == cert["reverse_labels"], "archived exact reversal and both spectra")
    return dict(L=cert["base_max"],scale=d,order=m+1,base_weights=old_weights,
                pair_receipts=len(cert["pairs"]),root_receipts=len(cert["root_receipts"]),differences=2*m)


def audit_registry(rows):
    graph_specs = (
        ("A","01234","01 12 23 34","2","0134",4,13),
        ("B","012345","01 02 03 34 45","1","",209,221),
        ("C","012345","01 02 03 34 45","1","0245",297,309),
        ("D","rtabce","rt ra rb tc te","a","rbce",297,309),
        ("E","01234567","01 12 23 14 15 26 37","4","01267",592,609),
    )
    require(len(rows) == len(graph_specs), "exact registry length")
    identities = {}
    for spec,(case,chain,edge_codes,root,odd,q_root,order) in zip(rows,graph_specs):
        row,base = spec["row"],spec["base"]
        core = set(chain)
        actual_core = {frozenset(e) for e in edge_codes.split()}
        pools,edges = independently_group(row)
        require(row["case"] == case and row["order"] == order and list(chain) == row["core"]
                and spec["root"] == root and {frozenset(e) for e in edges} == actual_core,
                "literal prescribed core and root")
        quotas = {}
        for u in chain:
            if u == root:
                quotas[u] = q_root
            else:
                deg = sum(u in e for e in actual_core)
                quotas[u] = (1 if u in odd else 2 if deg == 1 else 0)
                if case != "A" and u == next(v for v in chain if v != root):
                    quotas[u] += 2
        require(spec["quotas"] == quotas and all(pool == {f"leaf:{u}:{j+1}" for j in range(quotas[u])}
                for u,pool in pools.items()), "exact original quotas and leaf names")
        kept = {u:f"leaf:{u}:1" for u in odd}
        pendant_edges = {frozenset(e) for e in kept.items()}
        check_edges = {frozenset(e) for e in base["edges"]}
        require(spec["retained"] == kept and {u: set(v) for u,v in spec["pools"].items()} == pools
                and set(base["vertices"]) == core.union(kept.values())
                and check_edges == actual_core | pendant_edges
                and digest(base) == spec["digest"], "literal frozen base subset")
        s,b = len(actual_core),len(check_edges)
        require((spec["s"],spec["b"],spec["cap"],spec["even"],spec["other"]) ==
                (s,b,b+s,order-1-b-q_root,order-1-s-q_root), "numeric frozen base capacity")
        identities[case] = [spec["digest"],row["digest"],row["reverse_digest"]]
    return identities


def main(mode):
    start, cpu = perf_counter(), process_time()
    fixed = HERE/"fixed-release-001"
    freeze,seal = freeze_audit(fixed)
    rows = read(fixed/"REGISTRY.json",freeze["registry"])["rows"]
    identities = audit_registry(rows)
    roster = read(fixed/"ORIGINALS.json",freeze["originals"])
    receipt = lifecycle(fixed,"fixed",seal)
    for bad in ("stale","interrupted"):
        lifecycle(fixed,bad,seal)
        folder = fixed/(bad+"-001")
        require((folder/"admission.json").exists() == (bad=="interrupted"),"adverse admission boundary")
    g = read(fixed/"QUALIFIED.json")
    require(g["freeze"] == seal and g["registry"] == freeze["registry"]
            and g["malformed_receipt"] == g["same_length_collision"] == "REJECTED",
            "exact archive lifecycle and sealed receipt controls")
    data = read(fixed/"fixed-001/CONTROL_RESULTS.json")
    fixed_certificates = {k:audit_certificate(roster[k],cert) for k,cert in data["certificates"].items()}
    require(set(fixed_certificates) == {"mixed","append"} and set(data["engines"]) == {"primary","adverse"},
            "exact named fixture coverage")
    for key,cert in data["engines"].items():
        fixed_certificates[key] = audit_certificate(roster["mixed"],cert)
    require(data["determinants"] == [[1,[1,2]],[2,[1,2]],None]
            and len(data["refusals"]) == 7, "literal exact arithmetic and adverse fixture report")
    require(data["d295"]["d295"]["tail"] == [] and data["d295"]["d295-tail"]["tail"]
            and any(r["future"] for r in data["d296"]["columns"]), "prior actual resource controls")
    literal(roster["d294"],data["d294"],True)
    literal(roster["early"]["n159"],data["history"]["shifted_residues"],True)
    require([max(x)-min(x) for x in data["history"]["n225_history"]] == [10,10,10,6,5,5,4],
            "the actual plateau history")
    report = dict(status="PASS",registered=len(rows),identities=identities,fixed_freeze=seal,
                  source_bindings=len(freeze["source"]),runtime_bindings=len(freeze["runtime"]),
                  fixed_named=receipt["named_evaluations"],fixed_certificates=fixed_certificates)
    if mode == "science":
        science = HERE/"science-release-001"
        blob = raw(science/"FREEZE.json")
        active = json.loads(blob)
        require(all(active[k] == freeze[k] for k in ("source","source_paths","runtime","settings","maximum_commit")),
                "exact actually qualified science")
        require(read(science/"ORIGINALS.json",active["originals"]) == {"rows":rows},"preserved frozen original roster")
        read(fixed/"QUALIFIED.json",active["qualification"])
        accepted = read(HERE/"FIXED_AUDIT.json",active["fixed_audit"])
        require(accepted["fixed_freeze"] == seal and accepted["status"] == "PASS","qualified independent audit")
        final = lifecycle(science,"science",sha256(blob).hexdigest())
        folder = science/"science-001"
        dispositions = read(folder/"DISPOSITIONS.json")
        require(list(dispositions) == [spec["row"]["case"] for spec in rows]
                and final["report"]["dispositions"] == dispositions,"exact final dispositions")
        positives = {}
        for spec in rows:
            case = spec["row"]["case"]
            path = folder/(case+".json")
            status = dispositions[case]
            if status == "UNVISITED":
                require(not path.exists(),"unvisited actual case")
                continue
            outcome = read(path)
            require(status == outcome["status"] and [outcome[k] for k in ("base","original","reverse")] == identities[case]
                    and outcome["primary_events"] <= 16_000_000 and outcome.get("adverse_events",0) <= 32_000_000,
                    "scoped traversal receipt")
            if status == "POSITIVE":
                positives[case] = audit_certificate(spec,outcome["certificate"])
            elif status == "CONTRADICTION_REVIEW_REQUIRED":
                require(outcome["primary"]["status"] == "EXHAUSTED"
                        and outcome["adverse"]["status"] == "POSITIVE","conflicting traversals retained")
                report["contradictory_operand"] = audit_certificate(spec,outcome["certificate"])
            elif status == "COMPACT_EXCLUDED":
                require(outcome["primary"]["status"] == outcome["adverse"]["status"] == "EXHAUSTED",
                        "two exact bounded exhaustions")
            else:
                require(status == "INCOMPLETE","exact terminal case scope")
        report.update(dispositions=dispositions,positives=positives,science_named=final["named_evaluations"])
    report.update(reads=READS[0],read_bytes=READS[1],cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start)
    output = HERE/("FIXED_AUDIT.json" if mode == "fixed" else "ARCHIVE_AUDIT.json")
    with output.open("x",encoding="utf8",newline="\n") as stream:
        json.dump(report,stream,separators=(",",":"))
        stream.write("\n")


if __name__ == "__main__":
    require(sys.argv[1:] in (["fixed"],["science"]),"exact audit mode")
    main(sys.argv[1])
