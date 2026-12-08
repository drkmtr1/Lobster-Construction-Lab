"""D425 topology-only freeze of admitted original roles and actual shell choices."""

import argparse
from hashlib import sha256
from itertools import combinations
from pathlib import Path, PurePosixPath
import sqlite3
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from d422_inputs import INDEX, INDEX_SHA, base_graph, encode, require, sha, write
from d423_inputs import load
from lcl.verify import _check_graph

DOC = ROOT / "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION"
ALLOC = ROOT / "runs/d425-fullcore-a925"
FROZEN = ALLOC / "FROZEN_PRIVATE.json"
PRIOR_DOC = ROOT / "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION"
PRIOR_RUN = "runs/d424-rank-a924"
PRIOR_ARCHIVE_SHA = "7b02da87812183dcfc2e56952f60a8dafbb005c65023c475f6b0e7404bf34b7b"
PRIOR_INVENTORY_SHA = "36e8aaff609e79146e99c772e3bb37488a63ff1d1da0ab09fc54bf79ff87f818"
PRIOR_FREEZE_SHA = "be5db5ba0f50b16cb9324235f374e8122f817fd2532aee91e98b67dec291f0f5"
AUTHORITY = "9ac6b2f0078352575dc99d8113e51ff5482df428"
LIVE = "cc78bbfedc29ebf145f075632b9e89a3d72f01e8"
PURPOSE = "D425 exact topology-only graph, spine and literal shell freeze"
FIXTURE = "D425 disposable fixture"
OLD_CASES = (11, 38, 46, 62, 91, 111, 12, 110)
NEW_CASES = (7, 22, 60, 63, 68, 76, 86, 99, 102, 109, 125)
ROLES = ("single", "sibling", "distinct", "arm")


def digest(obj):
    return sha256(encode(obj)).hexdigest()


def adjacency(g):
    adj = {v: [] for v in g["vertices"]}
    for u, v in g["edges"]:
        adj[u].append(v)
        adj[v].append(u)
    return {v: tuple(sorted(a)) for v, a in adj.items()}


def inherited():
    """Authenticate the sealed predecessor and read only its structural role projection."""
    import json

    custody = load(PRIOR_DOC / "CUSTODY_I.json")
    references = (
        ("archive", f"{PRIOR_RUN}/I-retained.zip", PRIOR_ARCHIVE_SHA),
        ("inventory", f"{PRIOR_RUN}/I-retained.inventory.json", PRIOR_INVENTORY_SHA),
        ("freeze", f"{PRIOR_RUN}/FROZEN_PRIVATE.json", PRIOR_FREEZE_SHA),
    )
    verified = {}
    for name, location, identity in references:
        p = ROOT / location
        require(custody[name] == dict(bytes=p.stat().st_size, path=location, sha256=identity)
                and sha(p) == identity, f"Accepted D424 {name} identity differs")
        verified[name] = p
    files = load(verified["inventory"])["files"]
    with ZipFile(verified["archive"]) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == len(files) == custody["members"] == 259
                and set(names) == set(files) and z.testzip() is None,
                "D424 raw inventory, member uniqueness or CRC mismatch")
        for name, meta in files.items():
            rel = PurePosixPath(name)
            require(not rel.is_absolute() and ".." not in rel.parts, "Unsafe custody path")
            raw = z.read(name)
            require((len(raw), sha256(raw).hexdigest()) == (meta["bytes"], meta["sha256"])
                    and raw == (ROOT / rel).read_bytes(), "D424 retained bytes changed")
        predecessor = json.loads(z.read(references[2][1]))
    rows = predecessor["rows"]
    require(len(rows) == 32 and sum(r["route"] == "D" for r in rows) == 8,
            "D424 inherited role boundary changed")
    fields = ("key", "route", "Q", "original", "deleted", "restored", "kind")
    return [{k: row[k] for k in fields if k in row} for row in rows]


def topology_records():
    """Retrieve named topology from the immutable index. No label columns are queried."""
    import json

    require(sha(INDEX) == INDEX_SHA, "Accepted CPS topology index hash differs")
    query = """SELECT c.graph_id,g.vertices,g.named_graph,c.cps_sha,c.topology_sha
               FROM cases AS c JOIN graphs AS g ON c.graph_id=g.id WHERE c.id=?"""
    result = {}
    with sqlite3.connect(INDEX.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for cid in OLD_CASES + NEW_CASES:
            identity, n, raw, cps, topology = db.execute(query, (cid,)).fetchone()
            g = json.loads(raw)
            proof = _check_graph(g)
            require(proof["valid"] and proof["n"] == n <= 25
                    and sha256(raw.encode()).hexdigest() == identity == proof["graph_digest"],
                    "Actual original topology differs")
            adj = adjacency(g)
            core = {v for v, a in adj.items() if len(a) >= 2}
            top_degree = max((len(core.intersection(adj[v])) for v in core), default=0)
            require(cid not in NEW_CASES or top_degree >= 3, "New original misses core-degree guard")
            result[cid] = dict(Q=g, index_graph=identity, order=n, cps_sha=cps,
                               topology_sha=topology, core_max_degree=top_degree)
    require(len({r["topology_sha"] for r in result.values()}) == 19,
            "An added case shares a retained topology")
    return result


def typed_pair(adj, a, b):
    u, v = len(adj[a]), len(adj[b])
    if u == v == 1:
        return "sibling" if adj[a] == adj[b] else "distinct"
    if b in adj[a] and sorted((u, v)) == [1, 2]:
        return "arm"
    return None


def deletion(g, removed):
    adj = adjacency(g)
    require(len(removed) in (1, 2) and removed == sorted(set(removed))
            and set(removed) <= set(adj), "Invalid named deletion tuple")
    kind = ("single" if len(adj[removed[0]]) == 1 else None) if len(removed) == 1 else typed_pair(adj, *removed)
    require(kind is not None, "Illegal leaf or arm deletion")
    kept = set(adj) - set(removed)
    induced = [e for e in g["edges"] if kept.issuperset(e)]
    restored = sorted(sorted(e) for e in g["edges"] if not kept.issuperset(e))
    q = base_graph(kept, induced)
    require(len(restored) == len(removed) and _check_graph(q)["valid"],
            "Restored incidences or retained connectivity differ")
    return dict(Q=q, original=g, deleted=removed, restored=restored, kind=kind)


def lex_deletions(g):
    adj = adjacency(g)
    first = next((v for v in sorted(adj) if len(adj[v]) == 1), None)
    chosen = {"single": [first]} if first is not None else {}
    for a, b in combinations(sorted(adj), 2):
        kind = typed_pair(adj, a, b)
        if kind and kind not in chosen:
            chosen[kind] = [a, b]
    return chosen


def tree_path(adj, first, last):
    prev = {first: None}
    queue = [first]
    for v in queue:
        if v == last:
            path = []
            while v is not None:
                path.append(v)
                v = prev[v]
            return tuple(reversed(path))
        for u in adj[v]:
            if u not in prev:
                prev[u] = v
                queue.append(u)
    raise ValueError("Actual core disconnected")


def spines(q):
    adj = adjacency(q)
    core = {v for v, a in adj.items() if len(a) >= 2}
    inner = {v: tuple(u for u in adj[v] if u in core) for v in core}
    require(core, "Issued diagnostic has an empty actual core")
    if len(core) <= 2:
        path = tuple(sorted(core))
        require(len(path) == 1 or path[1] in inner[path[0]], "Invalid elementary core")
        choices = (path,)
    else:
        mid = {v: tuple(u for u in inner[v] if len(inner[u]) >= 2)
               for v, a in inner.items() if len(a) >= 2}
        require(mid and all(len(a) <= 2 for a in mid.values()), "Core is not a caterpillar")
        if len(mid) == 1:
            canonical = tuple(mid)
        else:
            ends = sorted(v for v, a in mid.items() if len(a) == 1)
            require(len(ends) == 2, "Canonical core spine lacks two ends")
            canonical = tree_path(mid, *ends)
            require(len(canonical) == len(mid), "Nonleaf-core spine disconnected")
        endpoints = sorted(v for v, a in inner.items() if len(a) == 1)
        diameters = (tree_path(inner, a, b) for a, b in combinations(endpoints, 2))
        diameter = min(diameters, key=lambda p: (-len(p), p))
        choices = (canonical, diameter)
    paths = list(dict.fromkeys(p for choice in choices for p in (choice, choice[::-1])))
    require(1 <= len(paths) <= 4 and all(
        all(v in p or set(inner[v]).intersection(p) for v in core) for p in paths
    ), "A frozen path fails the actual witnessing spine test")
    return core, paths


def choose_shells(row):
    q = row["Q"]
    core, paths = spines(q)
    adj = adjacency(q)
    pendants = {v: a[0] for v, a in adj.items() if len(a) == 1}
    marks = {v for edge in row.get("restored", []) for v in edge if v in pendants}
    shells = []
    for pi, spine in enumerate(paths):
        eligible = sorted(v for v in marks if pendants[v] in spine)
        require(len(eligible) <= 2, "Marked subset authority exceeded")
        unmarked = {u: sorted(v for v in adj[u] if v in pendants and v not in marks) for u in spine}
        duplicates = {}
        for k in range(len(eligible) + 1):
            for marked in combinations(eligible, k):
                for policy in ("zero", "all", "half", "one"):
                    chosen = set(marked)
                    for names in unmarked.values():
                        n = len(names)
                        take = dict(zero=0, all=n, half=n // 2, one=min(1, n))[policy]
                        chosen.update(names[:take])
                    added = tuple(sorted(chosen))
                    alias = {"policy": policy, "marks": list(marked)}
                    if added in duplicates:
                        duplicates[added]["aliases"].append(alias)
                        continue
                    names = core | chosen
                    h = base_graph(names, [e for e in q["edges"] if names.issuperset(e)])
                    live = set(adj) - names
                    require(live <= set(pendants) and all(pendants[v] in names for v in live)
                            and _check_graph(h)["valid"], "Shell contraction not actual rooted star")
                    quotas = {}
                    for v in sorted(live):
                        host = pendants[v]
                        quotas[host] = quotas.get(host, 0) + 1
                    require(sum(quotas.values()) == len(q["edges"]) - len(h["edges"]),
                            "Residual star quota does not balance")
                    authority = dict(role=row["key"], spine=list(spine), H=h, included=list(added),
                                     selected_marked=list(marked), quotas=quotas)
                    ident = digest(authority)
                    shell = dict(id=f"shell:{len(shells):03d}", digest=ident, spine=list(spine),
                                 spine_index=pi, H=h, included=list(added), selected_marked=list(marked),
                                 quotas=quotas, aliases=[alias])
                    duplicates[added] = shell
                    shells.append(shell)
    require(len(shells) * 8 <= 512 and len({s["digest"] for s in shells}) == len(shells),
            "Literal shell roster or numerical ceiling changed")
    return row | dict(marks=sorted(marks), spines=[list(p) for p in paths], shells=shells)


def public_row(row):
    original = row.get("original", row["Q"])
    return dict(key=row["key"], case=row["case"], route=row["route"], kind=row.get("kind"),
                order=len(row["Q"]["vertices"]), graph_digest=_check_graph(row["Q"])["graph_digest"],
                original_digest=_check_graph(original)["graph_digest"], provenance=row["provenance"],
                deletion_sha=digest([row.get("deleted", []), row.get("restored", [])]),
                marks_sha=digest(row["marks"]), spines=[digest(p) for p in row["spines"]],
                shells=[dict(id=x["id"], digest=x["digest"], graph_digest=_check_graph(x["H"])["graph_digest"],
                             spine_index=x["spine_index"], included=len(x["included"]),
                             marked=len(x["selected_marked"]), quota_multiset=sorted(x["quotas"].values()),
                             aliases=[dict(policy=y["policy"], marks_sha=digest(y["marks"]))
                                      for y in x["aliases"]]) for x in row["shells"]])


def freeze():
    require(not FROZEN.exists() and not (DOC / "FROZEN_PUBLIC.json").exists(),
            "D425 freeze output must be fresh")
    historical = inherited()
    sources = topology_records()
    prior = []
    for row in historical:
        case = int(row["key"].split(":")[1])
        require(case in OLD_CASES and sources[case]["Q"] == row.get("original", row["Q"]),
                "Inherited original disagrees with immutable CPS identity")
        if row["route"] == "IJ":
            require(all(row[k] == v for k, v in deletion(row["original"], row["deleted"]).items())
                    and len(row["deleted"]) == 2, "Inherited actual deletion or incidence changed")
        prior.append(row | dict(case=case, provenance="inherited D424 topology only"))
    new = []
    applicability = {}
    ordinal = 24
    for case in NEW_CASES:
        graph = sources[case]["Q"]
        new.append(dict(key=f"case:{case}:direct", case=case, route="D", Q=graph,
                        provenance="immutable CPS topology only"))
        available = lex_deletions(graph)
        roles = {}
        for kind in ROLES:
            if kind not in available:
                roles[kind] = "NOT APPLICABLE"
                continue
            key = f"case:{case}:log:{ordinal:02d}"
            binding = deletion(graph, available[kind])
            require(binding["kind"] == kind, "Frozen physical deletion kind differs")
            new.append(dict(key=key, case=case, route="IJ", provenance="lex-first actual CPS deletion") | binding)
            roles[kind] = key
            ordinal += 1
        applicability[str(case)] = roles
    rows = [choose_shells(row) for row in prior + new]
    require(len(rows) <= 87 and len({r["key"] for r in rows}) == len(rows)
            and sum(r["route"] == "D" for r in rows) == 19 and all(
                len(r["Q"]["vertices"]) <= (25 if r["route"] == "D" else 24) for r in rows),
            "Issued role and size limits exceeded")
    shells = sum(len(r["shells"]) for r in rows)
    retained = [r for r in rows if r["route"] == "IJ"]
    def cut_bound(row):
        n = len(row["Q"]["vertices"])
        return n + 1 if len(row["deleted"]) == 1 else (n + 1) * (n + 2)

    upper = sum(8 * len(r["shells"]) * cut_bound(r) for r in retained)
    counts = dict(roles=len(rows), direct=19, retained=len(retained), directed_spines=sum(len(r["spines"]) for r in rows),
                  shell_offers=sum(len(x["aliases"]) for r in rows for x in r["shells"]),
                  literal_shells=shells,
                  geometry_upper=8 * shells, retained_geometry_upper=8 * sum(len(r["shells"]) for r in retained),
                  joint_cut_upper=upper, source_cut_upper=2 * upper)
    metadata = {str(c): {k: v for k, v in data.items() if k != "Q"} for c, data in sources.items()}
    common = dict(index_sha=INDEX_SHA, inherited_archive=PRIOR_ARCHIVE_SHA,
                  inherited_inventory=PRIOR_INVENTORY_SHA, inherited_freeze=PRIOR_FREEZE_SHA,
                  cases=metadata, applicability=applicability, counts=counts)
    ALLOC.mkdir()
    output_sha = write(FROZEN, dict(purpose=PURPOSE, rows=rows) | common)
    write(DOC / "FROZEN_PUBLIC.json",
          dict(private=FROZEN.relative_to(ROOT).as_posix(), sha256=output_sha,
               rows=[public_row(row) for row in rows]) | common)
    print(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    freeze()
