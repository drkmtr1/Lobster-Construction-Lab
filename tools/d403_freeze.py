"""Freeze the exact D403 retained menus without evaluating signed triples."""
import base64
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import zipfile
import zlib

from d403_signed import (ROOT, check_context, digest, graceful, graph_id, groups,
                         menu_size, named, require, wire)
from a7_cps_math import identity, step

EVIDENCE = ROOT / "evidence" / "validation"
D401 = EVIDENCE / "D401_A7_EXPLORATORY_RECONNAISSANCE"
D399 = EVIDENCE / "D399_A7_MULTI_ANGLE_DISCOVERY"
CPS = EVIDENCE / "A7_CPS_RETAINED_EVIDENCE"
INDEX_HASH = "423d93ac3581b20f86a21eb6fc097df1c3b8da91bf9cf2a95a322ad63123684c"
ZIP_HASH = "7b3121493f04dd2fe048c567c207d61aa65d48f046af0cde2d2cab24ffd44fda"
ROW_LIMIT = 25000


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def blob_hash(raw):
    return hashlib.sha256(raw).hexdigest()


def old_graph(g):
    return named(dict(vertices=g["names"], edges=g["edges"]))


def make(cid, arm, q, t, labels, y, r, provenance, pure):
    c = dict(id=cid, arm=arm, source=q, target=t, labels=labels, added=y, host=r,
             source_id=graph_id(q), target_id=graph_id(t), provenance=provenance,
             pure=pure, triples=menu_size(groups(q), r))
    check_context(c)
    return c


def member(archive, inventory, filename):
    raw = archive.read(filename)
    expected = inventory[filename]
    require(len(raw) == expected["bytes"] and blob_hash(raw) == expected["sha256"],
            "Retained member identity mismatch: " + filename)
    return raw


def lineage(entries, row):
    a, labels = row["ancestry"], row["labels"]
    matches = []
    if set(a) == {"start"}:
        matches = [i for i, e in entries if e["type"] == "start" and e["slot"] == a["start"]
                   and e["result"]["graceful"] and e["result"]["labels"] == labels]
    if set(a) == {"repair_start", "moves"}:
        matches = [i for i, e in entries if e["type"] == "repair_event" and e["phase"] == "supply"
                   and e["seed"] == a["repair_start"] and e["event"]["graceful"]
                   and e["event"]["moves"] == a["moves"] and e["event"]["labels"] == labels]
    if set(a) == {"seeded_ordinal"}:
        matches = [i for i, e in entries if e["type"] == "score_batch" and
                   e["first"] <= a["seeded_ordinal"] < e["first"] + e["count"] and
                   e["score_counts"].get("0", 0) > 0]
    require(bool(matches), "D401 source genealogy lacks its retained source-only event")
    return matches


def freeze_a():
    idx = read(D401 / "RAW_INDEX.json")
    raw = D401 / "RAW_I.zip"
    require(raw.stat().st_size == idx["bytes"] and sha(raw) == idx["sha256"], "Wrong D401 archive")
    require(read(D401 / "INDEPENDENT_LINEAGE.json")["status"] == "PASS", "D401 audit unavailable")
    inventory = {m["name"]: m for m in idx["members"]}
    found = []
    structurally_bound = 0
    no_maps = []
    with zipfile.ZipFile(raw) as a:
        require(len(a.namelist()) == len(inventory) and set(a.namelist()) == set(inventory),
                "D401 archive inventory mismatch")
        for job in read(D401 / "FROZEN_ROSTER.json")["jobs"]:
            if job["branch"] != "B":
                continue
            stem = job["id"]
            f = stem + ".jsonl"
            journal = member(a, inventory, f)
            entries = [(i, json.loads(line)) for i, line in enumerate(journal.splitlines(), 1)]
            first, seal = entries[0][1], dict(entries[-1][1])
            require(first == dict(type="job", branch="B", id=stem, graph=job["ids"]), "Wrong D401 job")
            require(seal.pop("type") == "seal" and seal == json.loads(member(a, inventory, stem + ".seal.json")),
                    "Wrong D401 seal")
            targets = sorted((t for t in job["targets"] if t["kind"] == "single"), key=lambda t: t["slot"])
            require(len(targets) == 2, "D401 single menu changed")
            q = old_graph(job["graph"])
            require(graph_id(q) == job["ids"]["named"], "D401 Q id mismatch")
            maps = [(i, e) for i, e in entries if e["type"] == "map"]
            if not maps:
                no_maps.append(stem)
            structurally_bound += 4 * sum(menu_size(groups(q), t["hosts"][0]) for t in targets)
            rows, summaries = defaultdict(dict), {}
            allowed_targets = {t["ids"]["named"] for t in targets}
            for i, e in entries:
                if e["type"] not in ("atlas", "cut_row") or e["target"] not in allowed_targets:
                    continue
                k = e["map_index"], e["target"]
                if e["type"] == "atlas":
                    require(k not in summaries, "Duplicate retained atlas")
                    summaries[k] = (i, e)
                else:
                    require(e["row"] not in rows[k], "Duplicate retained historical cut row")
                    p = zlib.decompress(base64.b64decode(e["matrix"], validate=True))
                    require(len(p) == 3 and p[0] in (0, 2, 3) and p[2] == 0 and
                            (0 < p[1] <= len(q["vertices"]) if p[0] else p[1] == 0),
                            "Invalid retained single-row codec")
                    rows[k][e["row"]] = p
            expected_keys = set()
            for order, (map_line, m) in enumerate(maps):
                require(m["map_index"] == order and order < 4, "Invalid recorded map ordinal")
                lineage_lines = lineage([(i, e) for i, e in entries if i < map_line], m)
                for t in targets:
                    target = old_graph(t["graph"])
                    target_id = graph_id(target)
                    k = order, target_id
                    expected_keys.add(k)
                    require(target_id == t["ids"]["named"], "D401 T id mismatch")
                    atlas_line, atlas = summaries[k]
                    tape = rows[k]
                    expected = list(range(len(q["vertices"]) + 1))
                    require(atlas["kind"] == "single" and sorted(tape) == expected and atlas["total"] == len(expected) and
                            atlas["positives"] == [i for i in expected if tape[i][0] == 3],
                            "Incomplete or inconsistent retained pure menu")
                    context = make(f"A-{stem}-{order}-{t['slot']}", "A", q, target, m["labels"],
                                   t["removed"][0], t["hosts"][0],
                                   dict(origin="D401-source-only", raw=f, raw_sha256=inventory[f]["sha256"],
                                        map_line=map_line, map_index=order, lineage_lines=lineage_lines,
                                        genealogy=m["ancestry"], topology=job["family"], slot=t["slot"]),
                                   dict(status="POSITIVE" if atlas["positives"] else "REPORTED_NONFINDING",
                                        atlas_line=atlas_line, cuts=len(expected),
                                        positives=atlas["positives"], tape=[list(tape[i]) for i in expected]))
                    found.append(context)
            require(set(rows) == expected_keys and set(summaries) == expected_keys, "Unbound single tape")
    require(len(found) == 106 and len(no_maps) == 16 and structurally_bound == 50992, "D401 scope mismatch")
    return found, dict(archive_sha256=idx["sha256"], structural_bound=structurally_bound,
                        no_source_jobs=no_maps)


def freeze_b():
    row = next(r for r in read(D399 / "SELECTED_CONTRASTS.json")["C"]
               if r.get("seq") == 129940 and r.get("job") == "00013-single")
    job = next(r for r in read(D399 / "ROSTER.json")["jobs"] if r["job"] == row["job"])
    source = row["receipt"]
    log = job["deletion_logs"][0]
    require(source["origin"] == "independent-search" and source["selected_before_target"] is True and
            source["parents"] == [] and row["stage"] == "source_only" and
            source["source_search"]["method"] == "source-only marked-core allocation" and
            source["original_id"] == log["actual_source_named_id"] and
            source["target_id"] == job["original"]["id"] and log["removed"] == ["s:0"] and
            log["boundary"] == [["s:1", "s:0"]], "D399 source genealogy mismatch")
    q, t = old_graph(log["source"]), old_graph(job["original"]["graph"])
    labels = source["labels"]
    require(labels["s:1"] == len(q["edges"]) == 22 and
            [edge for edge in q["edges"] if "s:1" in edge] == [["s:1", "s:2"]], "Fixed D399 scope")
    c = make("B-D399-00013-129940", "B", q, t, labels, "s:0", "s:1",
             dict(origin="D399-source-only", sequence=129940, receipt_id=source["id"]),
             dict(status="SYMBOLIC_POSITIVE", cut=0, weight=23))
    pure_labels = {name: rank+1 for name, rank in labels.items()} | {"s:0": 0}
    require(c["triples"] == 0, "D399 target host unexpectedly has a representative")
    c["pure"].update(labels=pure_labels, differences=graceful(t, pure_labels, c["target_id"]))
    return c


def induced(g, names):
    keep = set(names)
    require(keep <= set(g["vertices"]), "Missing physical CPS names")
    return named(dict(vertices=list(keep), edges=[e for e in g["edges"] if set(e) <= keep]))


def shape_key(graph):
    adj = {v: [] for v in graph["vertices"]}
    for a, b in graph["edges"]:
        adj[a].append(b)
        adj[b].append(a)

    def rooted(v, parent):
        return "(" + "".join(sorted(rooted(w, v) for w in adj[v] if w != parent)) + ")"

    return min(rooted(v, None) for v in adj)


def heterogeneity(graph):
    degree = Counter(v for edge in graph["edges"] for v in edge)
    core = {v for v, d in degree.items() if d > 1}
    internal = Counter(v for edge in graph["edges"] if set(edge) <= core for v in edge)
    return max(internal.values(), default=0) > 2, len(set(map(len, groups(graph).values())))


def pick_c(rows):
    pools = defaultdict(list)
    exact = set()
    for row in rows:
        q, t, labels, ft = (json.loads(row[k]) for k in ("q_graph", "t_graph", "source_labels", "features"))
        y, = ft["deleted"]
        r, = ft["host_ranks"]
        k = (row["source_graph"], row["source_labels"], row["target_graph"], y)
        if k in exact:
            continue
        exact.add(k)
        count = menu_size(groups(q), r)
        key = (row["provenance"], bool(count))
        pools[key].append((row, q, t, labels, y, r, shape_key(t), heterogeneity(q)))
    used_case, used_shape = set(), set()
    result = []
    for key, pool in sorted(pools.items()):
        controls = [e for e in pool if (e[0]["case_id"], e[0]["job"], e[0]["line"]) == (126, 113, 746)]
        for _ in range(min(4, len(pool))):
            choice = controls.pop() if controls else min(pool, key=lambda e: (
                e[0]["case_id"] in used_case, e[6] in used_shape,
                not e[7][0], -e[7][1], e[0]["case_id"], e[0]["job"], e[0]["line"], e[0]["id"]))
            result.append(choice)
            pool.remove(choice)
            used_case.add(choice[0]["case_id"])
            used_shape.add(choice[6])
    require(any((e[0]["case_id"], e[0]["job"], e[0]["line"]) == (126, 113, 746) for e in result),
            "Missing required constructive control")
    return result


def freeze_c():
    root = ROOT / "runs" / "retained-evidence" / "a7-cps" / ZIP_HASH
    index = root / "index.sqlite"
    if not index.is_file():
        return [], dict(status="BLOCKED", reason="Accepted local index missing")
    actual_hash = sha(index)
    if actual_hash != INDEX_HASH:
        return [], dict(status="BLOCKED", reason="Index identity mismatch", measured_sha256=actual_hash)
    custody = read(CPS / "CUSTODY.json")
    zip_path = ROOT / next(f["path"] for f in custody["local_files"] if f["sha256"] == ZIP_HASH)
    require(sha(zip_path) == ZIP_HASH, "Wrong CPS immutable primary archive")
    query = """
    SELECT l.id,l.job,l.line,l.case_id,l.provenance,l.mode,l.source_graph,l.target_graph,
           l.source_labels,l.target_labels,l.features,q.named_graph AS q_graph,t.named_graph AS t_graph,
           c.graph_id,c.cps_sha
    FROM lift_steps l
    JOIN graphs q ON q.id=l.source_graph JOIN graphs t ON t.id=l.target_graph
    JOIN cases c ON c.id=l.case_id
    WHERE l.kind='witness' AND l.relation='derivation' AND l.depth=1 AND l.k=1
      AND l.verdict='compatible' AND l.mode IN ('adaptive','refine')
      AND l.provenance IN ('constructive_source_first_reported','solver_source_first_reported')
      AND json_extract(l.features,'$.source_provenance')=l.provenance
      AND q.vertices<=64 AND t.vertices=q.vertices+1
    ORDER BY l.case_id,l.job,l.line,l.id LIMIT ?
    """
    returned = 0
    result = []
    db = sqlite3.connect(index.as_uri() + "?mode=ro&immutable=1", uri=True)
    db.row_factory = sqlite3.Row
    cache = {}
    try:
        db.execute("PRAGMA query_only=ON")
        initial = list(db.execute(query, (ROW_LIMIT-100,)))
        returned += len(initial)
        require(returned < ROW_LIMIT-100, "CPS index row guard reached before selection")
        with zipfile.ZipFile(zip_path) as archive:
            def read_member(filename):
                nonlocal returned
                if filename not in cache:
                    entry = db.execute("SELECT bytes,sha256 FROM members WHERE name=?", (filename,)).fetchone()
                    returned += int(entry is not None)
                    require(entry is not None and returned <= ROW_LIMIT, "Missing index member identity")
                    key = custody["run"] + "/" + filename
                    cache[filename] = member(archive, {key: entry}, key)
                return cache[filename]

            for n, (row, q, t, labels, y, r, _, _) in enumerate(pick_c(initial)):
                j, l = row["job"], row["line"]
                event = read_member(f"events-{j}.jsonl").splitlines()[l - 1]
                ev = json.loads(event)
                certificate = ev["certificate"]
                chain = certificate["derivation"]
                original_slot = ev.get("case", 0)
                input_ = json.loads(read_member(f"input-{j}.json"))
                full = json.loads(read_member(f"originals-{j}.json"))[original_slot]
                method = ("caterpillar-plus-sibling-reflection" if
                          row["provenance"] == "constructive_source_first_reported" else
                          "independent-propagated-source")
                require(ev["type"] == "witness" and certificate["operator"] == "adaptive-rank-gap" and
                        input_["task_id"] == j and not input_["legacy"] and
                        input_["case_ids"][original_slot] == row["case_id"] and
                        certificate["source_method"] == chain["base_method"] == method and
                        certificate["original_sha256"] == row["cps_sha"] and
                        identity(full) == row["cps_sha"] and
                        graph_id(named(full)) == row["graph_id"], "CPS original/source method binding")
                item = chain["steps"][0]
                target_labels = json.loads(row["target_labels"])
                require(named(chain["base"]) == q and chain["base_labels"] == labels == item["source_labels"] and
                        item["labels"] == target_labels and item["deleted"] == [y] and
                        set(target_labels) == set(t["vertices"]) and induced(full, q["vertices"]) == q and
                        induced(full, t["vertices"]) == t, "CPS first-step graph or map differs")
                f = step(t, item)
                require(list(f["host_ranks"]) == [r] and f["holes"] == json.loads(row["features"])["holes"],
                        "CPS exact unit receipt mismatch")
                c = make(f"C-{n:02d}", "C", q, t, labels, y, r,
                         dict(origin="CPS-source-first", provenance=row["provenance"], method=method,
                              enclosing_case=row["case_id"], ancestor=row["graph_id"], job=j, line=l,
                              line_sha256=blob_hash(event), step_id=row["id"], depth=1),
                         dict(status="KNOWN_CHECKED_POSITIVE", cuts=f["cuts"], holes=f["holes"],
                              labels=target_labels, restored=f["restored"]))
                require((c["source_id"], c["target_id"]) == (row["source_graph"], row["target_graph"]),
                        "CPS indexed named identity differs")
                result.append(c)
    finally:
        db.close()
    return result, dict(status="BOUND", sha256=actual_hash, archive_sha256=ZIP_HASH,
                        index_rows=returned, eligible_metadata_rows=len(initial),
                        strata=dict(Counter(c["provenance"]["provenance"] + "/" +
                                            str(bool(c["triples"])) for c in result)))


def main():
    out = Path(sys.argv[1]).resolve()
    require(out.is_dir() and not (out / "FROZEN.json").exists(), "Freeze output must be vacant")
    a, a_info = freeze_a()
    b = freeze_b()
    c, c_info = freeze_c()
    contexts = [*a, b, *c]
    require(len(contexts) <= 123 and len({(x["source_id"], digest(x["labels"]))
                                         for x in contexts}) <= 70, "Frozen roster ceiling")
    body = dict(contexts=contexts, A=a_info, C=c_info)
    with (out / "FROZEN.json").open("xb") as f:
        f.write(wire(body))
    print(json.dumps(dict(A=len(a), B=1, C=len(c), index=c_info,
                          triples=sum(x["triples"] for x in contexts)), indent=2))


if __name__ == "__main__":
    main()

