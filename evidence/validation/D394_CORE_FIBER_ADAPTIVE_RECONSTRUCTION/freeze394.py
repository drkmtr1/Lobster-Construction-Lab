"""Independent D394 literal original/deletion freeze. No projected frame evaluation."""
from collections import Counter, deque
from hashlib import sha1, sha256
from itertools import combinations
from math import comb, prod
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(__file__).resolve().parent
PREV = ROOT / "evidence/validation/D393_AFFINE_SOURCE_SWITCHING/FROZEN_ROSTER.json"
TERMINAL = "34dc1fa7803c8754bf637d37b77b689f91234952"
PREV_BLOB = "074898e07a3685cbc65cdef749ca7a8c56a08fab"
CHECKER_BLOB = "d008f35f0843e1a5c770db3e7f42ed7d987360d7"
CASES = "ABCDEF"
PREDS = {"E0", "L", "E1", "R", "C"}
sys.path[:0] = [str(ROOT), str(ROOT / "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from support366 import Native


def encode(value, newline=True):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            + ("\n" if newline else "")).encode("utf-8")


def digest(value, newline=True):
    return sha256(encode(value, newline)).hexdigest()


def info(raw):
    return {"bytes": len(raw), "sha256": sha256(raw).hexdigest(),
            "git_blob": sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()}


def read_bound(path, blob):
    size = path.stat().st_size
    assert 0 < size <= 1 << 20, path
    raw = path.read_bytes()
    identity = info(raw)
    assert len(raw) == size and identity["git_blob"] == blob, (path, identity, blob)
    return raw, identity


def canonical_edge(u, v):
    return sorted((u, v))


def adjacency(graph):
    vertices = graph["vertices"]
    edges = graph["edges"]
    assert vertices == sorted(set(vertices)) and vertices
    assert edges == sorted(edges) and len(edges) == len(vertices)-1
    ans = {v:set() for v in vertices}
    for u, v in edges:
        assert u < v and v not in ans[u] and u not in ans[v]
        ans[u].add(v)
        ans[v].add(u)
    reached = {vertices[0]}
    pending = deque(reached)
    while pending:
        new = ans[pending.popleft()]-reached
        reached |= new
        pending.extend(new)
    assert reached == ans.keys()
    return ans


def induced(graph, names):
    return {"vertices":[v for v in graph["vertices"] if v in names],
            "edges":[e for e in graph["edges"] if set(e) <= names]}


def root_shape(adj, root, previous=None):
    return "("+"".join(sorted(root_shape(adj, v, root) for v in adj[root] if v != previous))+")"


def verify_rooted_maps(previous, singles):
    root_codes = {}
    shapes = {}
    for deleted, row in singles.items():
        adj = adjacency(row["graph"])
        root_codes[deleted] = {v:root_shape(adj, v) for v in adj}
        shapes.setdefault(min(root_codes[deleted].values()), []).append(deleted)
    assert {cls["representative"] for cls in previous["classes"]} == {
        members[0] for members in shapes.values()
    }
    seen = set()
    for cls in previous["classes"]:
        rep = cls["representative"]
        members = shapes[cls["signature"]]
        assert rep == members[0]
        assert all(v not in seen for v in members)
        seen.update(members)
        expected = set()
        for deleted in members:
            actual = singles[deleted]
            actual_host = actual["boundary"][0]["host"]
            wanted = root_codes[deleted][actual_host]
            expected.update((u, deleted) for u,code in root_codes[rep].items() if code == wanted)
        assert sorted({u for u,_ in expected}) == cls["hosts"]
        observed = [(item["host"],item["removed"]) for item in cls["mappings"]]
        assert set(observed)==expected and len(observed)==len(expected)
        assert cls["vertex_cover"] is all(u in cls["hosts"] or v in cls["hosts"]
                                         for u,v in singles[rep]["graph"]["edges"])
        for item in cls["mappings"]:
            q = singles[rep]["graph"]
            target = singles[item["removed"]]
            named = item["map"]
            assert set(named) == set(q["vertices"])
            assert len(set(named.values())) == len(named) and set(named.values()) == set(target["graph"]["vertices"])
            assert named[item["host"]] == target["boundary"][0]["host"]
            assert sorted(canonical_edge(named[u],named[v]) for u,v in q["edges"]) == target["graph"]["edges"]
        for deleted in members:
            singles[deleted]["class"] = rep
            singles[deleted]["rooted_transports"] = [m for m in cls["mappings"] if m["removed"] == deleted]
    assert seen == singles.keys()


def verify_source(frame, graph, checker):
    f = frame["labels"]
    assert f.keys() == set(graph["vertices"]) and all(type(x) is int for x in f.values())
    assert sorted(f.values()) == list(range(len(f)))
    weights = [abs(f[u]-f[v]) for u,v in graph["edges"]]
    assert sorted(weights) == list(range(1,len(f)))
    checked = checker(graph, f, digest(graph, newline=False))
    assert checked["valid"] and checked["edge_differences"] == weights
    assert frame["source_provenance"]["label_sha256"] == digest(f,newline=False)
    assert frame["source_provenance"]["graph_digest"] == digest(graph)
    return len(weights)


def topology_log(target, original_core, removed, kind):
    gone = set(removed)
    remain = set(target["vertices"])-gone
    q = induced(target, remain)
    actual = adjacency(q)
    skeleton = sorted(original_core & remain)
    assert skeleton, (target,removed)
    adjacency(induced(q,set(skeleton)))
    quotas = dict.fromkeys(skeleton,0)
    for leaf in sorted(remain-set(skeleton)):
        assert len(actual[leaf]) == 1
        (host,) = actual[leaf]
        assert host in quotas
        quotas[host] += 1
    restored_edges = [e for e in target["edges"] if set(e) & gone]
    boundary = []
    for e in restored_edges:
        hosts, deleted = set(e)&remain, set(e)&gone
        if hosts and deleted:
            (host,), (leaf,) = hosts, deleted
            assert host in quotas
            boundary.append({"host":host,"removed":leaf})
    assert len(restored_edges) == len(removed)
    assert sum(quotas.values()) == len(q["vertices"])-len(skeleton)
    assert len(boundary) == (1 if kind in {"single","terminal-arm"} else 2)
    return {
        "removed":list(removed),"kind":kind,"graph":q,"digest":digest(q),
        "skeleton":skeleton,"quotas":quotas,"restored_edges":restored_edges,"boundary":boundary,
    }


def topology(case, previous, checker):
    target = previous["target"]
    actual = adjacency(target)
    assert previous["digest"] == digest(target)
    spine = previous["spine"]
    assert spine and len(spine)==len(set(spine)) and set(spine)<=actual.keys()
    assert all(v in actual[u] for u,v in zip(spine,spine[1:]))
    at_most_one = set(spine) | {w for u in spine for w in actual[u]}
    assert at_most_one | {w for u in at_most_one for w in actual[u]} == actual.keys()
    leaves = sorted(u for u in actual if len(actual[u])==1)
    core = {u for u in actual if len(actual[u])>1}
    adjacency(induced(target,core))
    singles = {z:topology_log(target,core,(z,),"single") for z in leaves}
    assert [x["removed"] for x in previous["logs"]] == leaves
    for historic in previous["logs"]:
        name = historic["removed"]
        now = singles[name]
        assert now["graph"] == historic["graph"] and now["digest"] == historic["digest"]
        assert now["boundary"] == [{"host":historic["host"],"removed":name}]
        assert set(now["skeleton"]) == core
    verify_rooted_maps(previous,singles)

    kind = "host_switch_R" if case=="E" else "class_no_C"
    starts = [f for f in previous["frames"] if f["kind"]==kind]
    assert len(starts)==1
    start = starts[0]
    rep = singles[start["representative"]]
    assert rep["class"]==start["representative"] and len(rep["removed"])==1
    cls = next(c for c in previous["classes"] if c["representative"]==start["representative"])
    baseline = start["baseline"]
    assert start["eligible_hosts"]==cls["hosts"] and baseline.keys()<=set(cls["hosts"])
    assert start["unknown_baseline_hosts"]==sorted(set(cls["hosts"])-baseline.keys())
    assert all(flags.keys()==PREDS and all(type(flag) is bool for flag in flags.values()) for flags in baseline.values())
    if kind=="class_no_C":
        assert baseline.keys()==set(cls["hosts"]) and all(not flags["C"] for flags in baseline.values())
    else:
        assert any(not any(flags.values()) for flags in baseline.values())
    source_diffs = verify_source(start,rep["graph"],checker)
    start = {**start,"graph":rep["graph"],"digest":rep["digest"],"boundary":rep["boundary"],
             "rooted_transports":cls["mappings"],"registered_prior_terminal":TERMINAL,
             "registered_prior_roster_git_blob":PREV_BLOB}
    f = start["labels"]
    assert core<=f.keys()

    pairs = []
    for u,v in combinations(target["vertices"],2):
        duo = {u,v}
        if u in leaves and v in leaves:
            family = "two-leaves"
        elif len(duo & set(leaves))==1:
            (z,) = duo & set(leaves)
            (neighbor,) = actual[z]
            if neighbor not in duo or len(actual[neighbor])!=2 or len(actual[neighbor]-duo)!=1:
                continue
            family = "terminal-arm"
        else:
            continue
        row = topology_log(target,core,(u,v),family)
        assert set(row["skeleton"]) <= f.keys()
        used = {f[name] for name in row["skeleton"]}
        row["projection_ranks"] = sorted(set(range(len(f)))-used)
        assert len(row["projection_ranks"]) == len(f)-len(row["skeleton"])
        pairs.append(row)

    # Independent removal-kind completeness check using graph connectivity only.
    retained_pair_names = {tuple(r["removed"]) for r in pairs}
    for two in combinations(target["vertices"],2):
        keep = set(target["vertices"])-set(two)
        if not keep:
            continue
        reached = {min(keep)}
        todo = deque(reached)
        while todo:
            unseen = (actual[todo.popleft()] & keep)-reached
            reached |= unseen
            todo.extend(unseen)
        assert (reached==keep)==(two in retained_pair_names)
    return {
        "target":target,"digest":previous["digest"],"spine":spine,"core":sorted(core),"start":start,
        "singles":[singles[z] for z in leaves],"pairs":pairs,
    }, source_diffs


def write_new(name, raw):
    path = SCRATCH/name
    assert not path.exists() and 0 < len(raw) <= 1 << 20
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)


def fib(index):
    first, following = 1, 1
    for _ in range(index):
        first, following = following, first+following
    return first


def plan(record):
    report = Counter()
    maxima = Counter()
    for group in ("singles", "pairs"):
        for log in record[group]:
            q = log["graph"]
            b = len(q["edges"])
            names = len(q["vertices"])
            assert names == b+1
            cuts = names+1
            maxima["source_edge_order"] = max(maxima["source_edge_order"],b)
            maxima["original_edge_order"] = len(record["target"]["edges"])
            depth = sum(log["quotas"].values())
            maxima["residual_pendant_depth"] = max(maxima["residual_pendant_depth"],depth)
            maxima["coarse_difference_mask_capacity_states"] = max(
                maxima["coarse_difference_mask_capacity_states"],
                (1 << depth)*prod(quota+1 for quota in log["quotas"].values()))
            if group == "singles":
                report["single_logs"] += 1
                report["single_cut_upper"] += cuts
            else:
                projections = len(log["projection_ranks"])
                report[log["kind"].replace("-","_")+"_logs"] += 1
                report["pair_logs"] += 1
                report["projected_frames_before_guards"] += projections
                report["projected_coincident_cut_assignment_upper"] += projections*cuts*2
                report["projected_distinct_cut_assignment_upper"] += projections*comb(cuts,2)*2
                all_weak = comb(cuts+1,2)
                length = fib(b)
                maxima["tiling_word_upper_per_pair_cut_assignment"] = max(
                    maxima["tiling_word_upper_per_pair_cut_assignment"],length)
                report["projected_pair_cut_assignment_upper"] += projections*all_weak*2
                report["projected_pair_word_upper"] += projections*all_weak*2*length
    return {"totals":dict(report),"maxima":dict(maxima)}


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert all(not (SCRATCH/name).exists() for name in ("FROZEN_ROSTER.json","FREEZE_RECEIPT.json"))
    native = Native()
    before = native.sample()
    from lcl.verify import verify_certificate
    _, checker_identity = read_bound(ROOT/"lcl/verify.py",CHECKER_BLOB)
    prior_data, prior_id = read_bound(PREV,PREV_BLOB)
    earlier = json.loads(prior_data)
    assert list(earlier)==list(CASES)
    frozen, details, totals, max_job, max_structural = {}, {}, Counter(), Counter(), Counter()
    for case, prior in earlier.items():
        current, verified_differences = topology(case,prior,verify_certificate)
        frozen[case] = current
        deltas = plan(current)
        details[case] = {
            "target_sha256":current["digest"],"order":len(current["target"]["vertices"]),
            "original_core":current["core"],"start_kind":current["start"]["kind"],
            "start_representative":current["start"]["representative"],"source_graph_digest":current["start"]["digest"],
            "source_labels_sha256":current["start"]["source_provenance"]["label_sha256"],
            "source_differences_checked":verified_differences,"known_baseline_hosts":current["start"]["baseline"],
            "unknown_baseline_hosts":current["start"]["unknown_baseline_hosts"],
            "rooted_maps_checked":sum(len(x["rooted_transports"]) for x in current["singles"]),
            "class_count":len({x["class"] for x in current["singles"]}),
            **deltas,
        }
        totals.update(deltas["totals"])
        totals.update(sources_checked=1, source_differences_checked=verified_differences,
                      rooted_maps_checked=details[case]["rooted_maps_checked"], classes=details[case]["class_count"])
        for name,value in deltas["totals"].items():
            max_job[name]=max(max_job[name],value)
        for name,value in deltas["maxima"].items():
            max_structural[name]=max(max_structural[name],value)
    assert all(x["target"]==earlier[case]["target"] for case,x in frozen.items())
    raw = encode(frozen)
    write_new("FROZEN_ROSTER.json",raw)
    receipt = {
        "status":"PASS","scope":"Six authorized supplied graceful sources, physical original and deletion graphs, unoccupied "
        "source projection ranks and topology-only menu bounds. No compressed coordinates, projected spectra, candidate cases, "
        "second-stage target labels, solver, or historical traversal.",
        "prior_terminal":TERMINAL,"prior_roster":prior_id,"checker":checker_identity,
        "source":info(Path(__file__).read_bytes()),"frozen":info(raw),
        "cases":details,"total_counts":totals,"maximum_by_job":max_job,"max_structural_counts":max_structural,
        "before":before,"native_before_receipt":native.sample(),
    }
    data = encode(receipt)
    write_new("FREEZE_RECEIPT.json",data)
    print(json.dumps({
        **{k:v for k,v in receipt.items() if k not in {"cases","scope"}},
        "summary_by_case":{k:{"order":v["order"],"start":v["start_representative"],**v["totals"],**v["maxima"]}
                           for k,v in details.items()},
        "receipt":info(data),"native_after":native.sample(),
    },sort_keys=True))


if __name__ == "__main__":
    main()
