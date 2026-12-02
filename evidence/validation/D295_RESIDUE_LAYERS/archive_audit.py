"""Independent exact residue audit. No solver, checker, or native imports."""

from hashlib import sha256
from collections import Counter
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


def registry_audit(rows):
    candidates=read(ROOT/"evidence/validation/D294_CORE_SPECTRUM/science-release-001/ORIGINALS.json",
                   "5bdef83fefc186e5dfe7936a86c4a8598ee01ea801e9c0388f9a5f70d9f15a22")["rows"]
    by_name={r["case"]:r for r in candidates}
    retained=("corona-8+two-arms","dense-direct","empty-middle","empty-tail")
    require([r["case"] for r in rows]==["boundary-first","boundary-second",*retained]
            and rows[2:]==[by_name[key] for key in retained] and max(r["order"] for r in rows)<=19,
            "six exact held identities")
    for row,profile in zip(rows[:2],([[0,0],[1],[],[0]],[[0],[2],[],[],[0,0]])):
        graph=row["graph"]
        require(graph["profile"]==profile,"exact boundary profile")
        expected=[{f"s:{i-1}",f"s:{i}"} for i in range(1,len(profile))]
        for i,section in enumerate(profile):
            for j,q in enumerate(section):
                expected.append({f"s:{i}",f"b:{i}:{j}"})
                expected.extend({f"b:{i}:{j}",f"l:{i}:{j}:{k}"} for k in range(q))
        require([set(e) for e in graph["edges"]]==expected,"actual boundary incidences")
        pool, core=independently_group(row)
        require(sum(map(len,pool.values()))==len(core),"exact Q=s registration boundary")
    for row in rows[2:]:
        independently_group(row)


def audit_lift(case, record):
    row=case["row"]
    graph=row["graph"]
    independently_group(row)
    values=record["labels"]
    differences=literal(row,values,True)
    labels=dict(zip(graph["vertices"],values))
    base=case["base"]
    d=case["stride"]
    M=len(base)-1
    old_edges=[e for e in graph["edges"] if set(e)<=set(base)]
    require(record["base"]==base and record["stride"]==d and values==case["labels"]
            and record["hosts"]==case["hosts"] and sorted(base.values())==list(range(M+1))
            and sorted(abs(base[u]-base[v]) for u,v in old_edges)==list(range(1,M+1))
            and all(labels[v]==d*g for v,g in base.items()),"fixed independent base and exact scale")
    edge_id={frozenset(e):i for i,e in enumerate(graph["edges"])}
    added={t["leaf"]:t for t in record["physical"]}
    require(len(added)==len(record["physical"]) and set(added)==set(labels)-set(base),"exact actual leaf names")
    tail=[]
    paired=[{} for _ in range((d-1)//2)]
    self_row={}
    for leaf,t in added.items():
        x=labels[leaf]
        u=t["host"]
        w=abs(x-labels[u])
        require(u in case["hosts"] and t["label"]==x and t["weight"]==w
                and sum(leaf in e for e in graph["edges"])==1 and edge_id[frozenset((leaf,u))]==t["edge"],
                "exact named old host and edge")
        color=base[u]
        if x>d*M:
            require(x==w and color==0,"exact forced tail")
            tail.append(x)
            continue
        xres=x%d
        wres=w%d
        rank=min(xres,d-xres)
        require(rank>0 and rank==min(wres,d-wres),"literal residue pair")
        if xres==d-xres:
            self_row[x//d]=[w//d,color]
        else:
            source=x//d+M*(xres!=rank)
            target=w//d+M*(wres!=rank)
            paired[rank-1][source]=[target,color]
    require(record["tail"]==sorted(tail)==list(range(d*M+1,len(values))),"complete tail inventory")
    recomputed=[[layer[q] for q in range(2*M)] for layer in paired]
    central=[self_row[q] for q in range(M)] if d%2==0 else []
    require(record["pair_layers"]==recomputed and record["central"]==central,"exact independent layer reconstruction")
    before=Counter((source,*arc) for layer in recomputed for source,arc in enumerate(layer))
    after=Counter((source,*arc) for layer in record["pooled_matchings"] for source,arc in enumerate(layer))
    require(before==after and all(sorted(target for target,_ in layer)==list(range(2*M))
                                  for layer in record["pooled_matchings"]),"exact Hall extraction with color custody")
    return dict(stride=d,retained_edges=M,pendants=len(added),layer_arcs=sum(map(len,recomputed))+len(central),
                pairs=len(paired),self_row=bool(central),tail=len(tail),spectrum=differences)


def main():
    start=perf_counter()
    cpu=process_time()
    fixed=HERE/"fixed-release-001"
    freeze,seal=freeze_audit(fixed)
    roster=read(fixed/"ORIGINALS.json",freeze["originals"])
    rows=read(fixed/"REGISTRY.json",freeze["registry"])
    registry_audit(rows)
    ready=read(fixed/"QUALIFIED.json")
    require(ready["freeze"]==seal and ready["registry"]==freeze["registry"],"exact qualified fixed identity")
    receipt=lifecycle(fixed,"fixed",seal)
    for name in ("stale","interrupted"):
        lifecycle(fixed,name,seal)
    report=read(fixed/"fixed-001/CONTROL_RESULTS.json")
    residues={key:audit_lift(roster[key],record) for key,record in report["operands"].items()}
    checked=0
    for name,case in roster.items():
        if "labels" in case:
            checked+=len(literal(case["row"],case["labels"],True))
    checked+=len(literal(roster["n159"]["row"],report["history"]["shifted_residues"],True))
    checked+=len(literal(roster["d294-regression"]["row"],report["d294_regression"],True))
    hist=report["history"]["n225_history"]
    require([max(r)-min(r) for r in hist]==[10,10,10,6,5,5,4],"restored historical spans")
    checked+=len(literal(roster["n225"]["row"],[x-min(hist[-1]) for x in hist[-1]],True))
    require(report["boundary_rank_checks"]==32 and report["counter"]==1 and not report["parity_only"],"fixed arithmetic and counter scopes")
    require(receipt["science_nodes"]==0 and not list(HERE.glob("science-release-*")),"symbolic science stop")
    result=dict(status="PASS",registered=len(rows),unvisited=len(rows),fixed_freeze=seal,source_bindings=len(freeze["source"]),
                runtime_bindings=len(freeze["runtime"]),fixed_named=receipt["named_evaluations"],fixed_lifts=residues,
                fixed_original_and_reverse_differences=2*checked,reads=READS[0],read_bytes=READS[1],
                cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start)
    with (HERE/"ARCHIVE_AUDIT.json").open("x",encoding="utf8",newline="\n") as stream:
        json.dump(result,stream,separators=(",",":"))
        stream.write("\n")


if __name__=="__main__":
    require(not sys.argv[1:],"fixed-only independent audit")
    main()


