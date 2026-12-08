"""D422 read-only topology freeze and compact custody projection."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lcl.verify import _check_graph

DOC = ROOT / "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION"
INDEX = ROOT / ("runs/retained-evidence/a7-cps/"
                "7b3121493f04dd2fe048c567c207d61aa65d48f046af0cde2d2cab24ffd44fda/index.sqlite")
INDEX_SHA = "423d93ac3581b20f86a21eb6fc097df1c3b8da91bf9cf2a95a322ad63123684c"
CASES = (11, 38, 46, 62, 91, 111, 12, 110)
EXTRA = {11: 3209, 111: 25553}
KINDS = ("sibling", "distinct", "arm")
AUTHORITY = "14d712d8f561da87e6d3a84c77ae65ad05cb00d1"
LIVE = "cc78bbfedc29ebf145f075632b9e89a3d72f01e8"
FROZEN_PURPOSE = "D422 authorized topology-only original and physical log freeze"
FIXTURE_PURPOSE = "D422 independent disposable fixture"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()

def sha(path):
    digest = sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()

def write(path, obj):
    payload = encode(obj)
    with path.open("xb") as stream:
        stream.write(payload)
    return sha256(payload).hexdigest()

def base_graph(names, edges):
    return {"vertices": sorted(names), "edges": sorted([sorted(e) for e in edges])}

def binding(original, deleted):
    """Freeze the actual names and incidences without importing any solved map."""
    check = _check_graph(original)
    require(check["valid"], "Invalid original")
    names, edges = check["vertices"], check["edges"]
    require(len(deleted) == 2 and len(set(deleted)) == 2 and set(deleted) <= set(names),
            "Invalid removed names")
    dset = set(deleted)
    kept = base_graph(set(names) - dset, [e for e in edges if dset.isdisjoint(e)])
    restored = sorted([list(e) for e in edges if not dset.isdisjoint(e)])
    require(len(restored) == 2 and _check_graph(kept)["valid"], "Invalid retained tree")
    inner = [e for e in restored if set(e) == dset]
    boundary = [e for e in restored if set(e) != dset]
    hosts = [next(v for v in edge if v not in dset) for edge in boundary]
    kind = "arm" if inner else ("sibling" if hosts[0] == hosts[1] else "distinct")
    return dict(Q=kept, deleted=sorted(deleted), restored=restored, kind=kind)

def freeze(out, projection):
    require(sha(INDEX) == INDEX_SHA, "Accepted CPS index hash differs")
    require(out.is_relative_to(ROOT / "runs") and out.parent.is_dir(), "Private freeze path required")
    originals, logs, graphs = {}, [], {}
    query = """SELECT c.graph_id,g.vertices,g.named_graph,c.cps_sha,c.topology_sha
               FROM cases AS c JOIN graphs AS g ON c.graph_id=g.id WHERE c.id=?"""
    retained = """SELECT s.id,s.case_id,json_extract(s.features,'$.deleted'),q.graph_id,t.graph_id,o.job,o.line
                  FROM steps AS s JOIN labelings AS q ON q.id=s.source
                  JOIN labelings AS t ON t.id=s.target JOIN occurrences AS o ON o.id=s.occurrence
                  WHERE s.id=?"""
    with sqlite3.connect(INDEX.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for case in CASES:
            graphid, n, payload, cps, topo = db.execute(query, (case,)).fetchone()
            require(sha256(payload.encode()).hexdigest() == graphid, "Named graph payload differs")
            original = json.loads(payload)
            check = _check_graph(original)
            require(check["valid"] and 3 <= n <= 21 and n == check["n"], "Out-of-scope original")
            originals[str(case)] = original
            graphs[str(case)] = dict(index_graph=graphid, graph_digest=check["graph_digest"],
                                     cps_sha=cps, topology_sha=topo, order=n)
            bykind = {}
            for removed in combinations(sorted(check["vertices"]), 2):
                a, b = removed
                distances = check["adjacency"]
                if len(distances[a]) == len(distances[b]) == 1:
                    role = "sibling" if set(distances[a]) == set(distances[b]) else "distinct"
                elif b in distances[a] and sorted((len(distances[a]), len(distances[b]))) == [1, 2]:
                    role = "arm"
                else:
                    continue
                if role not in bykind:
                    bykind[role] = binding(original, removed) | {"origin": "lex first actual pair"}
            chosen = [bykind[k] for k in KINDS if k in bykind]
            if case in EXTRA:
                step, c, deleted, source_key, target_key, job, line = db.execute(retained, (EXTRA[case],)).fetchone()
                require(c == case and target_key == graphid, "Retained log identity differs")
                add = binding(original, json.loads(deleted))
                source_payload, = db.execute("SELECT named_graph FROM graphs WHERE id=?", (source_key,)).fetchone()
                s = _check_graph(json.loads(source_payload))
                require(s["valid"] and base_graph(s["vertices"], s["edges"]) == add["Q"],
                        "Retained source not the exact induced tree")
                if add["deleted"] not in [x["deleted"] for x in chosen]:
                    chosen.append(add | dict(origin="exact retained deletion only", step=step, job=job, line=line))
            for row in chosen:
                ordinal = len(logs)
                logs.append(row | dict(id=f"case:{case}:log:{ordinal:02d}", case=case, ordinal=ordinal))
    require(len(logs) == 24 and len(graphs) == 8 and all(len(row["Q"]["vertices"]) <= 19 for row in logs),
            "Unexpected exact freeze scope")
    frozen = dict(purpose=FROZEN_PURPOSE,index_sha=INDEX_SHA,graphs=graphs,originals=originals,logs=logs)
    digest = write(out, frozen)
    compact = [{k: row[k] for k in ("id", "case", "ordinal", "kind", "origin")} |
               dict(source_digest=_check_graph(row["Q"])["graph_digest"],
                    deletion_sha=sha256(encode([row["deleted"],row["restored"]])).hexdigest())
               for row in logs]
    write(projection, dict(freeze_sha=digest,freeze_path=out.relative_to(ROOT).as_posix(),index_sha=INDEX_SHA,
                           graphs=graphs,logs=compact,private="Literal input graphs and deletion names remain local."))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("projection", type=Path)
    ns = parser.parse_args()
    freeze(ns.out.resolve(), ns.projection.resolve())
