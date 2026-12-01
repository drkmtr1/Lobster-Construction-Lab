"""Read-only D288 audit. No imports from the admitted model or checker."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = Path(__file__).resolve().parent
ARCHIVE = EVIDENCE / "fixed-release-001"
RUNTIME = ROOT / ".venv/d269-runtime"
ALIASES = {
    "registration": EVIDENCE / "REGISTRATION.md",
    "acceptance": EVIDENCE / "D287_ACCEPTANCE.md",
    "rank_tuple": ROOT / "evidence/validation/D285_STRUCTURAL_PACKETS/release-003/fixed-001/FIXED_EXTRA.json",
    "helper_failure": ROOT / "evidence/validation/D285_STRUCTURAL_PACKETS/release-002/failed-sources/run.py",
    "legacy_tuple": ROOT / "evidence/validation/D285_STRUCTURAL_PACKETS/release-001/failed-sources/audit.py",
    "d286_controls": ROOT / "evidence/validation/D286_RANK_PROGRAMS/fixed-release-001/fixed-001/DEFECT_CONTROLS.json",
    "failed_d287": ROOT / "evidence/validation/D287_WHOLE_SPINE/fixed-failure-001/failed-sources/fixed.py",
    "d287_guard": ROOT / "evidence/validation/D287_WHOLE_SPINE/audit-repair-002/FAILED_STDIN.py",
    "d287_guard_fixed": ROOT / "evidence/validation/D287_WHOLE_SPINE/audit-repair-002/archive_audit.py",
}
totals = Counter()
started, cpu = perf_counter(), process_time()


def read(path, sealed=None):
    raw = path.read_bytes()
    totals["read_ops"] += 1
    totals["input_bytes"] += len(raw)
    if sealed is not None:
        assert sealed == {"bytes":len(raw), "sha256":sha256(raw).hexdigest()}, str(path)
    return raw


def graph(profile):
    spine = [f"s:{i}" for i in range(len(profile))]
    roles = {v:{"kind":"spine","section":i} for i,v in enumerate(spine)}
    edges = list(zip(spine,spine[1:]))
    groups = defaultdict(list)
    for i, section in enumerate(profile):
        for j, quota in enumerate(section):
            parent = f"b:{i}:{j}"
            roles[parent] = dict(kind="branch",section=i,branch=j)
            edges.append((spine[i],parent))
            if quota == 0:
                groups[spine[i]].append(parent)
            for k in range(quota):
                name = f"l:{i}:{j}:{k}"
                roles[name] = dict(kind="leaf",section=i,branch=j,leaf=k)
                edges.append((parent,name))
                groups[parent].append(name)
    body = dict(profile=profile,spine=spine,roles=roles,vertices=sorted(roles),
                edges=sorted(sorted(edge) for edge in edges))
    seal = sha256(json.dumps(body,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return roles,edges,groups,seal


def verify_pair_maps(roles, edges, groups, s, rec):
    original = rec["labels"]
    g = rec["g"]
    mate = {int(key):value for key,value in rec["mates"].items()}
    m = len(original)-1-int(s is not None)
    representative = {s:s} if s is not None else {}
    sibling = []
    matching = []
    structural = roles.keys() - {x for group in groups.values() for x in group} - {s}
    for host,group in groups.items():
        active = [v for v in group if v != s]
        if len(active) % 2:
            left,*active = active
            matching.append((host,left))
            structural.remove(host)
        sibling.extend((host,left,right) for left,right in zip(active[::2],active[1::2],strict=True))
    while structural:
        neighbors = {v:[b if a==v else a for a,b in edges if v in (a,b)
                        and a in structural and b in structural] for v in structural}
        first = min(v for v,ns in neighbors.items() if len(ns)==1)
        second, = neighbors[first]
        matching.append(tuple(sorted((first,second),key=lambda x:(roles[x]["kind"]!="spine",roles[x]["section"]))))
        structural.difference_update((first,second))
    for a,b in matching:
        assert original[a]+original[b]==m and original[a]%2!=original[b]%2
        assert abs(original[a]-original[b])==abs(m-4*g[a])
        representative.update({a:a,b:a})
    if s is not None:
        assert original[s]==m+1 and g[s]==len(g)-1 and rec["flip"]==0
    else:
        assert original["s:0"]%2==rec["flip"]
    missing, seen, odd = {}, {}, []
    for host,left,right in sibling:
        representative[left] = left
        representative[right] = left
        phase = original[host] % 2
        label_same = original[left]
        label_opposite = original[right]
        assert label_same%2==phase and label_opposite%2!=phase
        assert label_same == (m-2*g[left] if phase else 2*g[left])
        token = (m-label_opposite)//2 if phase==0 else label_opposite//2
        missing[g[left]] = phase
        assert token not in seen
        seen[token] = host
        odd.append(abs(original[host]-label_opposite))
    assert seen==mate and seen.keys()==missing.keys()
    assert all(original[host]%2==missing[token] for token,host in seen.items())
    assert sorted(odd)==sorted(abs(m-4*x) for x in missing)
    assert representative.keys()==roles.keys() and set(representative.values())==g.keys()
    assert sorted(g.values())==list(range(len(g)))
    half = []
    for a,b in edges:
        if original[a]%2 == original[b]%2:
            weight = abs(g[representative[a]]-g[representative[b]])
            assert 2*weight==abs(original[a]-original[b])
            half.append(weight)
    assert sorted(half)==list(range(1,len(g)))
    totals["mate_assignments"] += len(seen)
    totals["auxiliary_differences"] += len(half)
    totals["paired_operands"] += 1


def main():
    freeze_raw = read(ARCHIVE / "FREEZE.json")
    freeze = json.loads(freeze_raw)
    digest = sha256(freeze_raw).hexdigest()
    for key, seal in freeze["source"].items():
        read(ALIASES.get(key, ROOT/key), seal)
        totals["source_bindings"] += 1
    for key, seal in freeze["runtime"].items():
        read(RUNTIME/key, seal)
        totals["runtime_bindings"] += 1
    assert freeze["config"]["declared_scientific_modes"] == []
    qualifications = json.loads(read(ARCHIVE/"QUALIFIED.json"))
    for mode, seal in qualifications["seals"].items():
        folder = ARCHIVE / (mode+"-001")
        raw = read(folder/"archive.json")
        assert sha256(raw).hexdigest()==seal
        outcome = json.loads(raw)
        assert outcome["status"]=="PASS" and outcome["freeze"]==digest and outcome["mode"]==mode
        assert outcome["stats"]["active"]==0 and outcome["stats"]["lifetime"]==1
        if mode=="fixed":
            raw = read(folder/"receipt.json")
            assert sha256(raw).hexdigest()==outcome["receipt"]
            receipt = json.loads(raw)
            assert receipt["science_nodes"]==0 and receipt["named_evaluations"]==28
            for name, binding in receipt["bindings"].items():
                read(folder/name,binding)
        else:
            assert outcome["receipt"] is None and not (folder/"receipt.json").exists()
    originals = read(ARCHIVE/"ORIGINALS.json")
    assert sha256(originals).hexdigest()==freeze["originals"]
    roster = json.loads(originals)
    records = json.loads(read(ARCHIVE/"fixed-001/NAMED_CERTIFICATES.json"))
    assert records.keys()=={r["id"] for r in roster["cases"]}
    for row in roster["cases"]:
        key = row["id"]
        p = row["profile"]
        assert len(records[key])==(2 if key in {"strict","opposite-positive"} else 1)
        nodes, edges, groups, _ = graph(p)
        for rec in records[key]:
            if key != "star-negative":
                verify_pair_maps(nodes,edges,groups,row["singleton"],rec)
            for i, proof in enumerate(rec["certificates"]):
                roles,edges_i,_,seal = graph(p if i==0 else p[::-1])
                label = proof["labels"]
                if i==1:
                    def reverse(name):
                        a,j,*rest = name.split(":")
                        return ":".join((a,str(len(p)-1-int(j)),*rest))
                    assert label=={reverse(v):x for v,x in rec["labels"].items()}
                else:
                    assert label==rec["labels"]
                values = sorted(label.values())
                assert label.keys()==roles.keys() and values==list(range(len(roles)))
                assert row["digests"][i]==proof["digest"]==seal
                differences = [abs(label[a]-label[b]) for a,b in edges_i]
                assert differences==proof["differences"] and sorted(differences)==values[1:]
                totals["original_labelings"] += 1
                totals["actual_differences"] += len(differences)
    assert (totals["original_labelings"],totals["actual_differences"])==(28,240)
    assert totals["paired_operands"]==13
    print(json.dumps(dict(totals)|dict(status="PASS",freeze=digest,
          cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-started), indent=2))


if __name__ == "__main__":
    main()
