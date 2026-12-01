"""Read-only D289 archive reconstruction without repository model imports."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

EVIDENCE = Path(__file__).resolve().parent
ROOT = EVIDENCE.parents[2]
ARCHIVE = EVIDENCE / "fixed-release-002"
OLD = EVIDENCE / "fixed-release-001"
RUNTIME = ROOT / ".venv/d269-runtime"
VALIDATION = ROOT / "evidence/validation"
ALIASES = {
    "registration": EVIDENCE / "REGISTRATION.md",
    "acceptance": EVIDENCE / "D288_ACCEPTANCE.md",
    "rank_tuple": VALIDATION / "D285_STRUCTURAL_PACKETS/release-003/fixed-001/FIXED_EXTRA.json",
    "helper_failure": VALIDATION / "D285_STRUCTURAL_PACKETS/release-002/failed-sources/run.py",
    "legacy_tuple": VALIDATION / "D285_STRUCTURAL_PACKETS/release-001/failed-sources/audit.py",
    "d286_controls": VALIDATION / "D286_RANK_PROGRAMS/fixed-release-001/fixed-001/DEFECT_CONTROLS.json",
    "failed_d287": VALIDATION / "D287_WHOLE_SPINE/fixed-failure-001/failed-sources/fixed.py",
    "d287_guard": VALIDATION / "D287_WHOLE_SPINE/audit-repair-002/FAILED_STDIN.py",
    "d287_guard_fixed": VALIDATION / "D287_WHOLE_SPINE/audit-repair-002/archive_audit.py",
    "d288_archive": VALIDATION / "D288_PAIRED_REDUCTION/ARCHIVE_AUDIT.json",
    "d288_certificates": VALIDATION / "D288_PAIRED_REDUCTION/fixed-release-001/fixed-001/NAMED_CERTIFICATES.json",
    "first_defect": OLD / "fixed-001/supervisor-failure.json",
    "first_fixed": OLD / "failed-sources/fixed.py",
    "repair": EVIDENCE / "REPAIR_001.md",
}
TOTALS = Counter()


def read(path, binding=None):
    raw = path.read_bytes()
    TOTALS["read_ops"] += 1
    TOTALS["input_bytes"] += len(raw)
    if binding:
        assert binding == {"bytes":len(raw),"sha256":sha256(raw).hexdigest()}, str(path)
    return raw


def graph(profile):
    spine = [f"s:{i}" for i in range(len(profile))]
    roles = {v:{"kind":"spine","section":i} for i,v in enumerate(spine)}
    edges = list(zip(spine,spine[1:]))
    for i, section in enumerate(profile):
        for j, size in enumerate(section):
            branch = f"b:{i}:{j}"
            roles[branch] = dict(kind="branch",section=i,branch=j)
            edges.append((spine[i],branch))
            for k in range(size):
                leaf = f"l:{i}:{j}:{k}"
                roles[leaf] = dict(kind="leaf",section=i,branch=j,leaf=k)
                edges.append((branch,leaf))
    seal = dict(profile=profile,spine=spine,roles=roles,vertices=sorted(roles),
                edges=sorted(sorted(edge) for edge in edges))
    return spine, roles, edges, sha256(json.dumps(seal,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def reconstruct(row, rec):
    spine, roles, edges, _ = graph(row["profile"])
    root, log = row["root"], row["log"]
    q = rec["split"]["quotient"]
    labels = rec["labels"]
    size = len(roles)
    adj = {v:set() for v in roles}
    for a,b in edges:
        adj[a].add(b)
        adj[b].add(a)
    parents,sizes = {root:None},{root:0}
    queue = [root]
    for v in queue:
        for u in adj[v]-parents.keys():
            parents[u] = v
            sizes[u] = sizes[v]+1
            queue.append(u)
    remaining = set(queue)
    for op,h,u,v in log:
        assert {h,u,v}<=remaining and len({h,u,v})==3 and len(remaining)>2
        assert parents[u]==h and sizes[v]==max(sizes[w] for w in remaining)
        if op=="siblings":
            assert parents[v]==h and len(adj[u]&remaining)==len(adj[v]&remaining)==1
        else:
            assert op=="path" and parents[v]==u and adj[u]&remaining=={h,v}
            assert adj[v]&remaining=={u}
        remaining.difference_update((u,v))
        TOTALS[op+"_rows"] += 1
    assert len(remaining)==2-size%2 and root in remaining
    child = next(iter(remaining-{root}),None)
    assert q["child"]==child and q["root"]==root
    phase = {v:x%2 for v,x in labels.items()}
    assert phase[root]==0 and (labels[root]==size-1 if child is None else phase[child]==1)
    g = dict.fromkeys(remaining,root)
    locked = []
    if child is not None and len(adj[root])>1 and len(adj[child])>1:
        locked.append((root,child))
    for op,h,u,v in log[::-1]:
        assert h in g and u not in g and v not in g and phase[u]!=phase[v]
        if op=="path":
            assert phase[u]==phase[h]
            if min(len(adj[u]),len(adj[v]))>1:
                locked.append((u,v))
        g[u]=g[v]=u
    assert g==q["map"] and len(set(g.values()))==(size+1)//2
    assert list(dict.fromkeys(g[v] for v in spine))==q["spine"]
    q_edges = {frozenset((g[a],g[b])) for a,b in edges if g[a]!=g[b]}
    assert q_edges=={frozenset(e) for e in q["edges"]}
    assert {frozenset(e) for e in locked}=={frozenset(e) for e in q["locks"]}
    c = 2*(size//2)-1
    indices = {v:(c-x)//2 if phase[v] else x//2 for v,x in labels.items()}
    assert rec["split"]["phase"]==phase and rec["split"]["indices"]==indices
    if row["id"]!="frontier":
        assert all(labels[a]+labels[b]==c for a,b in locked)
        TOTALS["retained_locks"]+=len(locked)
    same = [abs(labels[a]-labels[b])//2 for a,b in edges if phase[a]==phase[b]]
    odd = [abs(labels[a]-labels[b]) for a,b in edges if phase[a]!=phase[b]]
    assert same==rec["split"]["even"] and odd==rec["split"]["odd"]
    assert sorted(same)==list(range(1,(size+1)//2)) and sorted(odd)==list(range(1,size,2))
    TOTALS["same_edges"]+=len(same)
    TOTALS["opposite_edges"]+=len(odd)
    TOTALS["quotient_vertices"]+=len(set(g.values()))


def audit_named(row, rec):
    p = row["profile"]
    templates = [rec]
    if len(rec["labels"])%2==0:
        assert rec["complement"]["labels"]=={v:len(rec["labels"])-1-x for v,x in rec["labels"].items()}
        templates.append(rec["complement"])
    else:
        assert "complement" not in rec
    for item in templates:
        assert len(item["certificates"])==2
        for i, cert in enumerate(item["certificates"]):
            _, roles, edges, digest = graph(p if i==0 else p[::-1])
            def translate(v):
                kind, section, *other = v.split(":")
                return ":".join([kind,str(len(p)-1-int(section)),*other])
            expected = item["labels"] if i==0 else {translate(v):x for v,x in item["labels"].items()}
            assert expected==cert["labels"] and expected.keys()==roles.keys()
            assert all(type(x) is int for x in expected.values())
            assert sorted(expected.values())==list(range(len(roles)))
            assert digest==cert["digest"]==row["digests"][i]
            weights = [abs(expected[a]-expected[b]) for a,b in edges]
            assert weights==cert["differences"] and sorted(weights)==list(range(1,len(roles)))
            TOTALS["original_labelings"]+=1
            TOTALS["actual_differences"]+=len(weights)


def main():
    start, cpu = perf_counter(),process_time()
    first = json.loads(read(OLD/"FREEZE.json"))
    for stem in ("fixed","run","model"):
        read(OLD/"failed-sources"/f"{stem}.py",first["source"][f"research/d289_recursive_pairing/{stem}.py"])
    raw = read(ARCHIVE/"FREEZE.json")
    freeze = json.loads(raw)
    digest = sha256(raw).hexdigest()
    for src,binding in freeze["source"].items():
        read(ALIASES.get(src,ROOT/src),binding)
        TOTALS["source_bindings"]+=1
    for path,binding in freeze["runtime"].items():
        read(RUNTIME/path,binding)
        TOTALS["runtime_bindings"]+=1
    assert not freeze["config"]["declared_scientific_modes"]
    qualification = json.loads(read(ARCHIVE/"QUALIFIED.json"))
    assert qualification["seals"].keys()=={"fixed","stale","interrupted"}
    for mode,seal in qualification["seals"].items():
        folder = ARCHIVE/(mode+"-001")
        raw = read(folder/"archive.json")
        assert sha256(raw).hexdigest()==seal
        native = json.loads(raw)
        assert native["status"]=="PASS" and native["mode"]==mode and native["freeze"]==digest
        assert native["stats"]["lifetime"]==1 and native["stats"]["active"]==0
        if mode=="fixed":
            raw = read(folder/"receipt.json")
            assert sha256(raw).hexdigest()==native["receipt"]
            receipt = json.loads(raw)
            assert receipt["named_evaluations"]==32 and receipt["science_nodes"]==0
            for name,binding in receipt["bindings"].items():
                read(folder/name,binding)
        else:
            assert native["receipt"] is None and not (folder/"receipt.json").is_file()
            assert (folder/"admission.json").is_file()==(mode=="interrupted")
    raw = read(ARCHIVE/"ORIGINALS.json")
    assert sha256(raw).hexdigest()==freeze["originals"]
    roster = json.loads(raw)
    assert roster["science"]["traversals"]==0
    records = json.loads(read(ARCHIVE/"fixed-001/NAMED_CERTIFICATES.json"))
    assert records.keys()=={r["id"] for r in roster["cases"]} and len(records)==10
    for row in roster["cases"]:
        rec = records[row["id"]]
        audit_named(row,rec)
        reconstruct(row,rec)
    assert (TOTALS["original_labelings"],TOTALS["actual_differences"])==(32,220)
    print(json.dumps(dict(TOTALS)|dict(status="PASS",freeze=digest,cpu_seconds=process_time()-cpu,
                                    wall_seconds=perf_counter()-start),indent=2))


if __name__=="__main__":
    main()
