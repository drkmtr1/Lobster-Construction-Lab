"""Independently freeze the eight issued D391 trees and connected deletion logs.

Only physical topology is built. There are no labels, original checker calls,
scientific candidate evaluations, or imports of the investigation's producer.
"""
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR"))
from support366 import Native

# The Owner-forwarded D391 §4 table, transcribed with actual physical host names.
ISSUED = {
    "A": (3, {"p1": (1, 1, 1)}, {"p0": 1, "p2": 1}),
    "B": (3, {"p1": (2, 2)}, {"p0": 1, "p2": 1}),
    "C": (3, {"p1": (1, 3)}, {"p0": 1, "p2": 1}),
    "D": (5, {"p1": (2,), "p3": (2,)}, {"p0": 1, "p4": 1}),
    "E": (5, {"p1": (1, 1), "p3": (1,)}, {"p0": 1, "p4": 1}),
    "F": (5, {"p1": (3,), "p3": (1,)}, {"p0": 1, "p4": 1}),
    "G": (3, {"p1": (2, 2)}, {"p1": 2}),
    "H": (5, {"p1": (2,), "p3": (2,)}, {}),
}


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)+"\n").encode("utf-8")


def edge(u, v):
    assert u != v
    return tuple(sorted((u, v)))


def distances(allowed, adjacency, starts):
    answer = dict.fromkeys(starts, 0)
    visit = deque(starts)
    while visit:
        here = visit.popleft()
        for nxt in adjacency[here] & allowed:
            if nxt not in answer:
                answer[nxt] = answer[here]+1
                visit.append(nxt)
    return answer


def has_lobster_path(allowed, adjacency):
    """Check the path-distance definition on a known connected induced tree."""
    ordered = sorted(allowed)
    shortest = {v: distances(allowed, adjacency, (v,)) for v in ordered}
    assert all(set(d)==allowed for d in shortest.values())
    for i, u in enumerate(ordered):
        for v in ordered[i:]:
            path = [z for z in ordered if shortest[u][z]+shortest[v][z]==shortest[u][v]]
            radius = max(distances(allowed, adjacency, path).values())
            if radius <= 2:
                return True
    return False


def literal_roster_row(spec):
    count, branch_shape, direct_shape = spec
    spine = [f"p{i}" for i in range(count)]
    assert set(branch_shape) | set(direct_shape) <= set(spine)
    edges = {edge(u,v) for u,v in zip(spine,spine[1:])}
    branches = []
    directs = {}
    for host in spine:
        if host in direct_shape:
            direct_names = [f"l:{host}:{i}" for i in range(direct_shape[host])]
            assert direct_names
            directs[host] = direct_names
            edges.update(edge(host,v) for v in direct_names)
        for i,quota in enumerate(branch_shape.get(host, ())):
            assert type(quota) is int and quota > 0
            center = f"b:{host}:{i}"
            leaves = [f"l:{center}:{j}" for j in range(quota)]
            branches.append(dict(host=host,center=center,leaves=leaves))
            edges.add(edge(center,host))
            edges.update(edge(center,v) for v in leaves)
    names = sorted({v for e in edges for v in e})
    adjacency = {v:set() for v in names}
    for a,b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    whole = set(names)
    assert len(edges)+1==len(names) <= 13
    assert set(distances(whole,adjacency,(names[0],)))==whole
    assert max(distances(whole,adjacency,spine).values())<=2
    actual_leaves = {v for v,neighbors in adjacency.items() if len(neighbors)==1}
    logs = {}
    for leaf in actual_leaves:
        logs[(leaf,)] = "single"
        parent, = adjacency[leaf]
        if len(adjacency[parent])==2:
            logs[edge(leaf,parent)] = "terminal-arm"
    logs.update((pair,"two-leaves") for pair in combinations(sorted(actual_leaves),2))

    # An independent exact connectivity cross-check catches missing and spurious
    # logs, including physical spine ends which can themselves be leaves or arms.
    connected = set()
    examined = 0
    for length in (1,2):
        for removed in combinations(names,length):
            examined += 1
            kept = whole - set(removed)
            if distances(kept,adjacency,(min(kept),)).keys()==kept:
                connected.add(removed)
                assert has_lobster_path(kept,adjacency)
    assert connected==set(logs)
    assert len(logs)<=104
    target = {"vertices":names,"edges":[list(x) for x in sorted(edges)]}
    return dict(target=target,digest=sha256(canonical(target)).hexdigest(),spine=spine,
                directs=directs,branches=branches,
                logs=[dict(removed=list(removed),kind=logs[removed])
                      for removed in sorted(logs,key=lambda row:(len(row),row))]), examined


def main(output):
    assert (not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
            and sys.flags.dont_write_bytecode)
    assert output.resolve().parent==SCRATCH and output.name=="FROZEN_ROSTER.json" and not output.exists()
    native = Native()
    before = native.sample()
    roster = {}
    examined = 0
    for case,spec in ISSUED.items():
        roster[case],checked = literal_roster_row(spec)
        examined += checked
    assert len({row["digest"] for row in roster.values()})==len(ISSUED)
    raw = canonical(roster)
    with output.open("xb") as stream:
        assert stream.write(raw)==len(raw)
    result = {}
    for case,row in roster.items():
        result[case] = dict(digest=row["digest"], order=len(row["target"]["vertices"]),
                            logs=dict(Counter(log["kind"] for log in row["logs"])))
    print(json.dumps(dict(status="PASS",output=str(output),bytes=len(raw),sha256=sha256(raw).hexdigest(),
                          script_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                          checked_physical_removal_subsets=examined, cases=result,
                          before=before,after=native.sample()),sort_keys=True))


if __name__=="__main__":
    assert len(sys.argv)==2
    main(Path(sys.argv[1]))
