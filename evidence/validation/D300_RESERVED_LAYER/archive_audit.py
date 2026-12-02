"""Independent D300 archive review. Standard library only."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNTIME = ROOT / ".venv/d269-runtime"
BASE = HERE / "fixed-release-001"
CPU, WALL = process_time(), perf_counter()
METRICS = dict(events=0,input_bytes=0,output_bytes=0,graphs=0,labelings=0,
               edge_differences=0,pair_receipts=0,root_receipts=0)


def require(ok, what):
    if not ok:
        raise ValueError(what)


def charge(amount=1):
    METRICS["events"] += amount
    require(METRICS["events"] <= 1_000_000 and process_time()-CPU <= 60
            and perf_counter()-WALL <= 120, "archive audit ceilings")


def raw(path, seal=None, size=None):
    length = path.stat().st_size
    METRICS["input_bytes"] += length
    require(METRICS["input_bytes"] <= 64*1024**2, "archive read ceiling")
    data = path.read_bytes()
    charge(1+length//64)
    require(len(data) == length and (size is None or size == length)
            and (seal is None or sha256(data).hexdigest() == seal), "raw identity: "+path.name)
    return data


def read(path, seal=None):
    return json.loads(raw(path,seal))


def hash_graph(graph):
    charge(len(graph["vertices"])+len(graph["edges"]))
    body = {"vertices":sorted(graph["vertices"]),"edges":sorted(sorted(e) for e in graph["edges"])}
    return sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()


def original_identity(spec, hosts, quotas, odd):
    row = spec["row"]
    names = "r"+hosts
    pools = {u:[f"leaf:{u}:{i}" for i in range(1,n+1)] for u,n in zip(names,quotas,strict=True)}
    vertices = [*names]+[v for u in names for v in pools[u]]
    edges = [["r",u] for u in hosts]+[[u,v] for u in names for v in pools[u]]
    inverse = {v:f"reverse:{len(vertices)-i-1}" for i,v in enumerate(vertices)}
    charge(len(vertices)+len(edges))
    require(row["graph"] == {"vertices":vertices,"edges":edges} and row["core"] == list(names)
            and row["leaf_pools"] == pools and spec["pools"] == pools, "literal actual incidence and leaf names")
    require(row["reverse_map"] == inverse and row["reversed"] == {
        "vertices":[inverse[v] for v in reversed(vertices)],
        "edges":[[inverse[v],inverse[u]] for u,v in reversed(edges)],
    } and row["spine"] == ["r"] and row["reverse_spine"] == [inverse["r"]], "literal named reversal and spine")
    for key,seal in (("graph","digest"),("reversed","reverse_digest")):
        require(hash_graph(row[key]) == row[seal], "graph seal")
        METRICS["graphs"] += 1
    retained = {u:pools[u][0] for u in odd}
    require(spec["retained"] == retained and spec["base"] == {
            "vertices":[*names,*retained.values()],
            "edges":[["r",u] for u in hosts]+[[u,v] for u,v in retained.items()],
            } and hash_graph(spec["base"]) == spec["digest"]
            and spec["even"] == {u:len(pools[u])-int(u in odd) for u in hosts},
            "literal parity base, rooted quotas and inclusion")


def differences(graph, labels, consecutive):
    expected = set(range(len(graph["vertices"]))) if consecutive else set(labels.values())
    require(set(labels) == set(graph["vertices"]) and len(expected) == len(labels)
            and all(type(x) is int and x >= 0 for x in labels.values())
            and set(labels.values()) == expected and 0 in expected, "literal integer vertex palette")
    weights = [abs(labels[u]-labels[v]) for u,v in graph["edges"]]
    require(sorted(weights) == sorted(expected-{0}), "literal actual edge differences")
    METRICS["labelings"] += 1
    METRICS["edge_differences"] += len(weights)
    charge(len(labels)+len(weights))
    return sorted(weights)


def check_certificate(spec, cert):
    row, f, d = spec["row"], cert["base_labels"], cert["scale"]
    require(type(d) is int and d in (1,6,10) and d*max(f.values()) < row["order"], "actual unpadded scale")
    labels = {u:d*x for u,x in f.items()}
    colors, left, right = Counter(), set(), set()
    for u,l,i,j,a,b,x,z in cert["receipts"]:
        charge()
        require(a != b and a not in labels and b not in labels and a in spec["pools"][u]
                and b in spec["pools"][u] and x == d*i+l and z == d*j+d-l
                and 0 <= i < max(f.values()) and 0 <= j < max(f.values()) and x+z == d*f[u] and 1 <= 2*l < d and (l,i) not in left and (l,j) not in right,
                "two literal named leaves per color and per-side slot")
        left.add((l,i))
        right.add((l,j))
        labels.update({a:x,b:z})
        colors[u] += 2
        METRICS["pair_receipts"] += 1
    require(colors == Counter(spec["even"]), "literal quota")
    if d > 1:
        duplicates = Counter((u,i,j) for u,_,i,j,*_ in cert["receipts"])
        decomposed = cert["decomposed"]
        require(duplicates == Counter((u,i,j) for u,_,i,j in decomposed)
                and len({(l,i) for _,l,i,j in decomposed}) == len(decomposed)
                and len({(l,j) for _,l,i,j in decomposed}) == len(decomposed)
                and all(1 <= 2*l < d for _,l,_,_ in decomposed), "exact decomposed real arc identities")
        charge(len(decomposed))
    available = set(range(1,row["order"]))-set(labels.values())
    tail = cert["root_receipts"]
    require([v for v,_ in tail] == spec["pools"]["r"] and sorted(x for _,x in tail) == sorted(available),
            "literal original root fill")
    METRICS["root_receipts"] += len(tail)
    labels.update(tail)
    reverse = {row["reverse_map"][v]:x for v,x in labels.items()}
    require(labels == cert["labels"] and reverse == cert["reverse"]
            and differences(row["graph"],labels,True) == cert["weights"]
            and differences(row["reversed"],reverse,True) == cert["reverse_weights"],
            "literal original and reverse certificates")


def negative_audit(results, matrix):
    paper = matrix["quarter_rows"]
    require(len(paper) == 12, "actual paper row count")
    cols, diagonals = Counter(), Counter()
    for row, cells in enumerate(paper):
        require(len({j for j,_ in cells}) == len(cells) and sum(n for _,n in cells) == 4,
                "exact paper row")
        for column, q in cells:
            require(0 <= column < 12 and 1 <= q <= 4, "exact rational entry")
            cols[column] += q
            diagonals[row-column] += q
            charge()
    require(cols == Counter({i:4 for i in range(12)}) and
            diagonals == Counter({-8:4,-7:4,-3:20,1:4,7:12,8:4}), "literal column and X-ray profiles")
    c = results["restricted_C"]
    expected = [[8,[[0,0],[0,6],[1,0],[1,6]]],
                [9,[[0,1],[0,5],[1,1],[1,5]]],
                [10,[[1,0],[1,1],[5,0],[5,1]]],
                [11,[[0,0],[0,1],[6,0],[6,1]]]]
    require(c["result"] == "EXCLUDED_ONE_LAYER" and c["exact_proof_cases"] == expected
            and c["fractional"]["max_load"] == "1", "independently reduced largest-cell case table")
    b = results["restricted_B"]
    require(b["max_rank8"] == 2 and b["blocked"] == [[[i,7-i],[4+i,3-i]] for i in range(4)],
            "literal B alternating components")
    require(len(b["subsets"]) == 16 and all(verdict == [True,True] and
            3*a+7*c >= (a+c)*(a+c-1) and a <= 4 and a+c <= 8
            for a,c,verdict in b["subsets"]), "B finite subset moment checks")
    return len(diagonals)


def audit():
    frozen = raw(BASE/"FREEZE.json")
    seal = sha256(frozen).hexdigest()
    conf = json.loads(frozen)
    require(conf["source"].keys() == conf["source_paths"].keys(), "complete frozen sources")
    for key, row in conf["source"].items():
        raw(ROOT/conf["source_paths"][key],row["sha256"],row["bytes"])
    for name,row in conf["runtime"].items():
        raw(RUNTIME/name,row["sha256"],row["bytes"])
    roster = read(BASE/"ORIGINALS.json",conf["originals"])
    qualification = read(BASE/"QUALIFIED.json")
    require(qualification["science_starts"] == qualification["science_reruns"] == 0
            and qualification["freeze"] == seal and qualification["status"] == "PASS"
            and qualification["malformed_receipt"] == qualification["same_length_changed_receipt"] == "REJECTED",
            "actual qualification gate")
    receipt = None
    for mode in ("fixed","stale","interrupted"):
        folder = BASE/(mode+"-001")
        archive = read(folder/"archive.json",qualification["archives"][mode])
        require(archive["status"] == "PASS" and archive["freeze"] == seal and archive["mode"] == mode
                and archive["stats"]["active"] == 0 and archive["stats"]["lifetime"] == 1
                and archive["commit_caps"] == [512*1024**2]*2 and max(archive["peak_commit"]) <= 512*1024**2,
                "literal native commitment and clean drain")
        if mode == "fixed":
            receipt = read(folder/"receipt.json",archive["receipt"])
            require(receipt["status"] == "PASS" and receipt["freeze"] == seal
                    and receipt["expanded_nodes"] == receipt["science_nodes"] == 0
                    and set(receipt["bindings"]) == {"CONTROLS.json","admission.json","native-admission-observations.json"},
                    "literal fixed receipt")
            for name,info in receipt["bindings"].items():
                raw(folder/name,info["sha256"],info["bytes"])
        else:
            require(archive["receipt"] is None and not (folder/"receipt.json").exists(),
                    "no adverse completed receipt")
            if mode == "interrupted":
                require(read(folder/"unsealed.json") == {"promoted":False}, "unpromoted interrupt")
            else:
                require("source identity" in archive["worker_output"] and not (folder/"admission.json").exists(),
                        "stale failed before admission")
    results = read(BASE/"fixed-001"/"CONTROLS.json",receipt["bindings"]["CONTROLS.json"]["sha256"])
    require(set(roster) == {"A","B","C80","C120","O"} and set(results["certs"]) == {"A","C120","O"},
            "fixed input and supplied certificate roster")
    expected = {"A":("ABC",(43,2,28,24),""),"B":("AB",(18,6,6),""),
                "C80":("ABCDEF",(50,2,2,10,2,6,2),""),
                "C120":("ABCDEF",(90,2,2,10,2,6,2),""),"O":("A",(2,1),"A")}
    for key,spec in roster.items():
        original_identity(spec,*expected[key])
        differences(spec["base"],results["bases"][key],False)
        if key in results["certs"]:
            cert = results["certs"][key]
            require(cert["base_labels"] == results["bases"][key], "same independently supplied base")
            check_certificate(spec,cert)
    colors = negative_audit(results,read(HERE/"PAPER_MATRIX.json"))
    require(METRICS["graphs"] == 10 and METRICS["pair_receipts"] == 39 and METRICS["root_receipts"] == 135,
            "literal certificate totals")
    return dict(status="PASS",freeze=seal,fractional_matrix_colors=colors,science_starts=0,science_reruns=0,
                fixed_negatives={"B":"EXCLUDED_ONE_LAYER","C80":"EXCLUDED_ONE_LAYER"},
                controls="A, C120 and O exact original/reversal",metrics=METRICS)


if __name__ == "__main__":
    require(len(sys.argv) == 1 and Path.cwd().resolve() == ROOT and
            Path(sys.executable).resolve() == RUNTIME/"python.exe", "literal isolated audit role")
    result = audit()
    result["cpu_seconds"] = process_time()-CPU
    result["wall_seconds"] = perf_counter()-WALL
    out = HERE/"ARCHIVE_AUDIT.json"
    charge()
    for _ in range(5):
        data = (json.dumps(result,indent=2)+"\n").encode()
        if len(data) == METRICS["output_bytes"]:
            break
        METRICS["output_bytes"] = len(data)
    else:
        raise ValueError("exact serialized audit byte accounting")
    require(len(data) <= 16*1024**2, "archive audit write ceiling")
    with out.open("xb") as stream:
        stream.write(data)
    print(json.dumps(result))
