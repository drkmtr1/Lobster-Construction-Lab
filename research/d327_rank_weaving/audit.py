"""Independent literal audit of the finite retained certificates, without traversal replay."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "evidence/validation/D327_ADAPTIVE_RANK_WEAVING"
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_certificate


def require(test, message):
    if not test:
        raise ValueError(message)


def read(path, digest=None, size=None):
    raw = path.read_bytes()
    require(digest is None or sha256(raw).hexdigest() == digest, f"actual SHA-256 {path}")
    require(size is None or len(raw) == size, f"actual length {path}")
    return json.loads(raw)


def literal(row, record, counts):
    labels = record["labels"]
    roots = row["original"]["vertices"]
    require(set(roots) == set(labels) and all(type(x) is int for x in labels.values()),
            "every actual original name and exact label")
    reverse = {row["reverse_map"][v]: len(roots)-1-x for v,x in labels.items()}
    require(reverse == record["reversal"], "literal immutable reversal or complement")
    for i, (side, values) in enumerate((("original", labels), ("reverse", reverse))):
        require(verify_certificate(row[side], values, row[side+"_digest"])["valid"],
                "unchanged target checker on exact actual graph")
        weights = [abs(values[u] - values[v]) for u,v in row[side]["edges"]]
        require(weights == record["differences"][i] and sorted(weights)==list(range(1,len(roots))),
                "literal named weight order and exact global palette")
        counts["literal_instances"] += 1
        counts["literal_edge_differences"] += len(weights)
    return labels


def adjacency(tree):
    adj = {v:set() for v in tree["vertices"]}
    for v,w in tree["edges"]:
        adj[v].add(w)
        adj[w].add(v)
    return adj


def compatible(adj, u, v):
    return u == v or (len(adj[u]) == len(adj[v]) == 1 and adj[u] == adj[v])


def direct(reference, source, adj, counts):
    counts["oracle_nodes"] += 1
    require(counts["oracle_nodes"] <= 1_000_000, "retained-certificate oracle bound")
    if not source:
        return not reference
    v = reference[0]
    return ((compatible(adj,v,source[0]) and direct(reference[1:], source[1:], adj, counts)) or
            (compatible(adj,v,source[-1]) and direct(reference[1:], source[:-1], adj, counts)))


def audit_references(row, adj, counts):
    require(set(row["roots"]) == {v for v in adj if len(adj[v]) > 1}, "all literal eligible roots")
    for root, branches in row["roots"].items():
        for branch in branches:
            ps = branch["parents"]
            coords = {v: Fraction(n,d) for v,(n,d) in branch["source"].items()}
            require(coords[root] == 0 and coords[branch["first"]] == 1 and
                    set(coords) == set(ps)|{root}, "actual pre-label independent branch")
            pool = {coords[v] for v in ps}
            diffs = {abs(coords[v]-coords[u]) for v,u in ps.items()}
            require(len(pool)==len(ps) and min(pool)>0 and pool==diffs and
                    sorted(ps,key=coords.__getitem__,reverse=True)==branch["orders"]["C"],
                    "actual C literal independent coordinate ordering and spectrum")
            counts["frozen_branch_references"] += 1


def mode_witness(row, root, item, requested, adj, counts):
    labels = literal(row, item["original"], counts)
    require(labels[root] == 0, "specified actual zero root")
    record = item["weave"]
    placed = {root: 0}
    options = {}
    reference_branches = row["roots"][root]
    for branch, saved in zip(reference_branches, record["branches"], strict=True):
        first = branch["first"]
        mode = saved["mode"]
        require(first == saved["first"] and mode in ("F","B","C") and
                (requested == "W" or requested == mode), "exact specified mode or permitted mixture")
        pool = sorted(branch["parents"], key=labels.__getitem__)
        require(pool == saved["ordered_source_names"] and [labels[u] for u in pool] == saved["labels"],
                "original actual partition and exact ordered literal pool")
        options[first] = [k for k in ("F","B","C") if direct(branch["orders"][k],pool,adj,counts)]
        require(mode in options[first], "independent direct membership")
        remaining = pool.copy()
        transport = {}
        for name, direction in zip(branch["orders"][mode],saved["steps"],strict=True):
            require(direction in ("low","high"), "exact extreme choice")
            taken = remaining.pop(0 if direction=="low" else -1)
            require(compatible(adj,name,taken), "literal same physical sibling class")
            placed[name] = labels[taken]
            transport[name] = taken
        require(not remaining and transport == saved["transport"], "actual named transport")
    require(options == item["membership"], "direct complete per-placement modes")
    if requested == "W":
        require(all(options.values()), "adaptive actual per-branch availability")
    for index, v in enumerate(record["positive_rank_order"],start=1):
        require(placed[v] == index, "literal verified global rank weave")
    require(set(record["positive_rank_order"]) == set(adj)-{root} and
            len(record["positive_rank_order"]) == len(adj)-1, "global order partitions actual names")
    require(placed == literal(row,record["literal"],counts), "exact reconstructed literal certificate")
    counts["weaves"] += 1
    return options


def load_case(dir_, name):
    folder = dir_/("science-"+name)
    data=read(folder/"CASE.json")
    archive=read(folder/"archive.json",data["archive"])
    receipt=read(folder/"receipt.json",archive["receipt"])
    objects={k:read(folder/k,v["sha256"],v["bytes"]) for k,v in receipt["bindings"].items()}
    result=objects["RESULT.json"]
    require(result["id"]==name and archive["stats"]["active"]==0 and
            receipt["freeze"]==archive["freeze"]==objects["admission.json"]["freeze"],
            "exact admitted case and drained archive")
    return result


def audit():
    frozen=read(E/"ORIGINALS.json")
    results={}
    totals={}
    keys=("frozen_branch_references","literal_instances","literal_edge_differences","weaves","oracle_nodes")
    for row in frozen["rows"]:
        name=row["id"]
        counts=dict.fromkeys(keys,0)
        adj=adjacency(row["original"])
        audit_references(row,adj,counts)
        record=load_case(E/"science-001",name)
        require(set(record["roots"])==set(row["roots"]), "exact registered original roots")
        for root,facts in record["roots"].items():
            for mode,item in facts["positives"].items():
                if mode=="E":
                    require(literal(row,item["original"],counts)[root]==0, "exact E zero root")
                else:
                    mode_witness(row,root,item,mode,adj,counts)
            for kind,item in facts["contrasts"].items():
                expected={"mixed_only_on_placement":("W",None),
                          "F_without_C_on_placement":("F","C"),
                          "C_without_F_on_placement":("C","F")}
                mode,lacks=expected[kind]
                bits=mode_witness(row,root,item,mode,adj,counts)
                common=set.intersection(*(set(value) for value in bits.values()))
                require((not common if lacks is None else lacks not in common), "exact placement-level contrast")
        results[name]={"status":record["status"],"counts":counts}
        for k,v in counts.items():
            totals[k]=totals.get(k,0)+v
    return {"scope":"literal retained certificates, local membership and frozen references; no target replay",
            "cases":results,"totals":totals}


if __name__ == "__main__":
    print(json.dumps(audit(),indent=2))
