"""Exact D427 topology-only contraction freeze and read-only history reconciliation."""
from collections import Counter
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from d422_inputs import base_graph, encode, require, write
from lcl.verify import _check_graph, verify_certificate

VALIDATION = ROOT / "evidence/validation"
DOC = VALIDATION / "D427_SPECTRAL_CORE_CONTRACTION"
ALLOC = ROOT / "runs/d427-core-a927"
FROZEN = ALLOC / "FROZEN_PRIVATE.json"
PUBLIC = DOC / "FROZEN_PUBLIC.json"
AUTHORITY = "b33491809f802ffed3a94a545b8e6d23ef60ca90"
LIVE = "cc78bbfedc29ebf145f075632b9e89a3d72f01e8"
PURPOSE = "D427 exact inherited originals and actual core contractions"
FIXTURE = "D427 disposable fixture"
CASES = (7, 11, 12, 22, 38, 46, 60, 62, 63, 68, 76, 86, 91, 99, 102, 109, 110, 111, 125)
D426 = "D426_DUAL_SPECTRAL_INTEGRATION"
D425 = "D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION"
D310 = "D310_CORE_EDGE_SPLIT"
D321 = "D321_SAME_ORDER_CORE_DESCENT"
D322 = "D322_ADAPTIVE_PROMOTION_SUPPORT"
D394 = "D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION"
D395 = "D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR"
D396 = "D396_GUARDED_RECEIPT_CYCLES"
ARCHIVES = {
    D426: (524, "ea1fdef3f50de2b429c993b29bfedd41cdcc258dcd78a4942a8e25dbd7b832fe"),
    D425: (760, "0a1473d4ad38d5fe06e90bfdc2d1739534d983feaad1cddc61216f4bf5b2653a"),
}
MENU = {
    "S": "topology-only B supply and source-root distance inventory",
    "F": "spectral cut, canonical absolute anchor, actual component signs, canonical fixed pendant owners",
    "J": "same F frames, released actual merged-pool owner assignment",
    "A": "joint actual B owner/sign geometry and spectral cut/anchor, released actual merged-pool assignment",
}


def digest_bytes(raw):
    return sha256(raw).hexdigest()


def sha(path):
    return digest_bytes(path.read_bytes())


def digest(value):
    return digest_bytes(encode(value))


def load(path):
    return json.loads(path.read_bytes())


def blob(raw):
    return sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def git(*args, data=None):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT, input=data)


def git_bytes(paths):
    specs = [f"{AUTHORITY}:{p}" for p in paths]
    out = git("cat-file", "--batch", data=("\n".join(specs) + "\n").encode())
    records, cursor = {}, 0
    for path in paths:
        line_end = out.index(b"\n", cursor)
        identity, kind, length = out[cursor:line_end].decode().split()
        require(kind == "blob", f"Prior bound object is not a blob: {path}")
        begin, size = line_end + 1, int(length)
        raw = out[begin:begin+size]
        require(blob(raw) == identity and out[begin+size:begin+size+1] == b"\n",
                f"Corrupt prior Git payload: {path}")
        records[path] = raw
        cursor = begin + size + 1
    require(cursor == len(out), "Unexpected trailing historical Git payload")
    return records


def evidence_path(directory, suffix):
    return (VALIDATION / directory / suffix).relative_to(ROOT).as_posix()


def evidence_manifest(directory, selected):
    path = evidence_path(directory, "MANIFEST.json")
    manifest_raw = git_bytes([path])[path]
    manifest = json.loads(manifest_raw)
    listed = manifest.get("artifacts", manifest.get("files"))
    if isinstance(listed, dict):
        listed = [dict(row, path=p) for p, row in listed.items()]
    listed_paths = {r["path"]: r for r in listed}
    require(len(listed_paths) == len(listed), "Repeated historical manifest owner")
    keys = [evidence_path(directory, p) for p in selected]
    raw_artifacts = git_bytes(keys)
    for key, raw in raw_artifacts.items():
        item = listed_paths[key]
        require((item["git_blob"],item["bytes"],item["sha256"]) == (blob(raw),len(raw),digest_bytes(raw)),
                f"Prior manifest artifact differs: {key}")
    return ({key: raw_artifacts[path] if key.endswith(".zip") else json.loads(raw_artifacts[path])
             for key, path in zip(selected, keys)},
            dict(manifest=path, sha256=digest_bytes(manifest_raw), git_blob=blob(manifest_raw),
                 payloads={p: {k: listed_paths[p][k] for k in ("git_blob", "bytes", "sha256")} for p in keys}))


def authenticated_archive(directory):
    receipt_path = evidence_path(directory, "CUSTODY_I.json")
    receipt_raw = git_bytes([receipt_path])[receipt_path]
    rec = json.loads(receipt_raw)
    members, identity = ARCHIVES[directory]
    require(rec["members"] == members and rec["archive"]["sha256"] == identity,
            "Predecessor archive identity differs")
    for record in rec.values():
        if isinstance(record, dict) and {"path", "bytes", "sha256"} <= set(record):
            path = ROOT / record["path"]
            require(path.stat().st_size == record["bytes"] and sha(path) == record["sha256"],
                    f"Prior local receipt differs: {record['path']}")
    manifest = load(ROOT / rec["inventory"]["path"])["files"]
    with ZipFile(ROOT / rec["archive"]["path"]) as z:
        require(len(z.namelist()) == len(manifest) == members and set(z.namelist()) == set(manifest)
                and z.testzip() is None, "Prior archive member uniqueness, inventory or CRC differs")
        acquired = {}
        for path, info in manifest.items():
            member = Path(path)
            require(not member.is_absolute() and ".." not in member.parts and "\\" not in path,
                    "Unsafe path in closed historical archive")
            raw = z.read(path)
            require(info == dict(bytes=len(raw),sha256=digest_bytes(raw)) and raw == (ROOT / path).read_bytes(),
                    f"Prior archive payload differs: {path}")
            acquired[path] = raw
    return rec, acquired, dict(path=receipt_path, sha256=digest_bytes(receipt_raw), git_blob=blob(receipt_raw))


def graph_id(graph):
    check = _check_graph(graph)
    require(check["valid"], f"Invalid lobster tree identity: {check['errors']}")
    return check["graph_digest"]


def adjacency(graph):
    result = {v: set() for v in graph["vertices"]}
    for a, b in graph["edges"]:
        result[a].add(b)
        result[b].add(a)
    return result


def contraction(original, case, ordinal, hosts):
    adj = adjacency(original)
    u, v = sorted(hosts)
    core = {x for x, neigh in adj.items() if len(neigh) > 1}
    ce = sorted([e for e in original["edges"] if core.issuperset(e)])
    require([u, v] in ce, "Contraction owner is not an actual core edge")
    w = f"merge:D427:{case:03}:{ordinal:02}"
    require(w not in adj, "Merged actual name collides")
    pools = {host: sorted(x for x in adj[host] if len(adj[x]) == 1) for host in (u,v)}
    leaves = set(pools[u]) | set(pools[v])
    mapping = {x: w if x in (u, v) else x for x in adj}
    Q = base_graph(set(mapping.values()), [[mapping[a], mapping[b]] for a,b in original["edges"] if {a,b}!={u,v}])
    B = base_graph(set(Q["vertices"])-leaves, [e for e in Q["edges"] if leaves.isdisjoint(e)])
    qa = adjacency(Q)
    ba = adjacency(B)
    require({x for x in qa[w] if len(qa[x])==1} == leaves, "Actual merged pendant pool changed")
    require({x for x,neigh in qa.items() if len(neigh)>1} == {mapping[x] for x in core},
            "Contraction did not reduce actual core by one")
    components = []
    reached = {w}
    for first in sorted(ba[w]):
        physical = [host for host in (u,v) if first in adj[host]]
        require(len(physical) == 1 and first not in reached, "Collapsed physical boundary")
        branch = {first}
        queue = [first]
        reached.add(first)
        for x in queue:
            new = ba[x] - reached
            branch.update(new)
            reached.update(new)
            queue.extend(sorted(new))
        components.append(dict(root=first, host=physical[0], vertices=sorted(branch)))
    require(reached == set(B["vertices"]), "Contraction B components did not partition actual names")
    original_id, q_id, b_id = tuple(map(graph_id, (original, Q, B)))
    terminal_hosts = [h for h in (u, v) if len(adj[h] & core)==1]
    log = dict(original=original_id, quotient=q_id, backbone=b_id, hosts=[u,v], w=w,
               contraction_map=mapping, pools=pools, components=components)
    return dict(key=f"case:{case}:edge:{ordinal:02}", case=case, ordinal=ordinal, hosts=[u,v], w=w,
                kind="terminal" if terminal_hosts else "internal", terminal_hosts=terminal_hosts,
                original=original, core=sorted(core), core_edges=ce, Q=Q, B=B, pools=pools,
                components=components, contraction_map=mapping, target_digest=original_id,
                q_digest=q_id, b_digest=b_id, log_digest=digest(log))


def prior_d310():
    roster_key = "ORIGINALS.json"
    first, _ = evidence_manifest(D310, [roster_key])
    roster = first[roster_key]
    suffixes = [roster_key, "science-001/ORIGINALS.json", "AUDIT_SUMMARY.json"]
    base = "science-001/science-"
    for row in roster:
        for stream in row["streams"]:
            prefix = f"{base}{stream['id']}/"
            suffixes.extend(prefix+f for f in ("RESULT.json", "receipt.json", "archive.json", "AUDIT.json"))
    artifacts, binding = evidence_manifest(D310, suffixes)
    require(artifacts[roster_key] == artifacts["science-001/ORIGINALS.json"] and len(roster)==8,
            "D310 roster differs from actual release")
    scopes = []
    historical_originals = set()
    for row in roster:
        old = row["original"]
        original_id = graph_id(old)
        require((original_id, graph_id(row["reverse"])) == (row["original_digest"], row["reverse_digest"]),
                "D310 original identity differs")
        historical_originals.update([row["original_digest"], row["reverse_digest"]])
        for st in row["streams"]:
            prefix = f"{base}{st['id']}/"
            result = artifacts[prefix+"RESULT.json"]
            archive = artifacts[prefix+"archive.json"]
            receipt = artifacts[prefix+"receipt.json"]
            audit = artifacts[prefix+"AUDIT.json"]
            expected = (row["id"], original_id, st["id"], graph_id(st["quotient"]))
            actual = (result["original"], result["original_digest"], result["stream"], result["quotient_digest"])
            require(expected == actual and st["digest"] == expected[-1], "D310 result detached from literal stream")
            require(archive["status"] == "PASS" and receipt["status"] == "PASS" and archive["freeze"] == receipt["freeze"],
                    "D310 worker archive/receipt mismatch")
            records = {}
            for outcome in ("positive", "negative"):
                candidate = result["records"].get(outcome)
                if candidate is not None:
                    labels = candidate["quotient"]
                    require(verify_certificate(st["quotient"], labels)["valid"], "D310 invalid literal source receipt")
                    full = candidate.get("full")
                    if full:
                        require(verify_certificate(old, full["labels"])["valid"], "D310 invalid literal positive receipt")
                    records[outcome] = dict(map=digest(labels), ordinal=candidate["ordinal"],
                                            target=digest(full["labels"]) if full else None)
            log = {k: st[k] for k in ("hosts", "w", "map", "incidences", "merged_leaves")}
            scopes.append(dict(original=original_id, reversed_original=row["reverse_digest"], quotient=st["digest"],
                               log=digest(log), stream=st["id"], termination=result["termination"], records=records,
                               menu="D310 rank gap / ordered physical pair / released quotient-leaf counts",
                               record_paths=[evidence_path(D310,prefix+f) for f in ("RESULT.json","receipt.json","archive.json","AUDIT.json")],
                               audit_id=digest(audit)))
    require(len(scopes)==38 and sum(len(s["records"]) for s in scopes)==72,
            "D310 issued 38 stream or 72 retained local result count differs")
    return dict(originals=sorted(historical_originals), targets=len(roster), streams=scopes, binding=binding)


def collect_graphs(data):
    if isinstance(data, list):
        for value in data:
            yield from collect_graphs(value)
    if isinstance(data, dict):
        names = data.get("vertices", data.get("names"))
        edges = data.get("edges")
        if isinstance(names, list) and isinstance(edges, list):
            graph = base_graph(names, edges)
            if _check_graph(graph)["valid"]:
                yield graph_id(graph)
        for value in data.values():
            yield from collect_graphs(value)


def related_receipts():
    related = {}
    paths = {
        D321: ["ORIGINALS.json"],
        D322: ["ORIGINALS.json", "OPERANDS.json", "FINAL_AUDIT.json"] + [
            f"science-001/science-J{i}/{tail}" for i in (1,2,3) for tail in ("RESULT.json","receipt.json","archive.json")],
        D394: ["FROZEN_ROSTER.json", "RESULTS.json", "SELECTED_RECEIPTS.json"],
        D395: ["FROZEN_ROSTER.json", "RESULTS.json", "SELECTED_RECEIPTS.json"],
        D396: ["FROZEN_ROSTER.json", "SYNTHESIS_DATA.json", "raw/INDEX.json"] + [
            f"raw/{ordinal:05}-single.zip" for ordinal in range(24)],
    }
    operations = {D321:"graph-only same-order flattening, science not released",D322:"same-order donor/terminal leaf promotion",
                  D394:"one/two actual name deletions and source-derived fibers",D395:"vacancy transport and one actual name deletion",
                  D396:"actual name deletions and guarded allocation"}
    for directory, selected in paths.items():
        artifacts, binding = evidence_manifest(directory, selected)
        if directory == D396:
            prior_index = artifacts["raw/INDEX.json"]
            jobs = artifacts["FROZEN_ROSTER.json"]["jobs"]
            require(len(jobs)==len(prior_index)==24, "D396 original/archive census differs")
            for job in jobs:
                job_id = job["id"]
                sealed = artifacts[f"raw/{job_id}.zip"]
                claim = prior_index[job_id]
                require(len(sealed)==claim["bytes"] and digest_bytes(sealed)==claim["sha256"],
                        "D396 raw archive differs from its exact index")
                with ZipFile(BytesIO(sealed)) as z:
                    require(len(z.namelist())==3 and set(z.namelist())=={"job.json","records.jsonl","charges.jsonl"}
                            and z.testzip() is None, "D396 raw member/CRC differs")
                    item = json.loads(z.read("job.json"))
                    require(item["id"]==job_id and json.loads(item["payload"])==job["payload"],
                            "D396 raw job payload differs from its literal original roster")
        related[directory] = dict(binding=binding, operation=operations[directory],
                                  graph_ids=sorted(set(collect_graphs(artifacts))))
    return related


def assert_no_historical_overlap(row, lane, geometry=None, frame=None):
    """Pre/post-selection guard, using exact graph, log, map and menu identity."""
    require(lane in MENU and "historical" in row, "Unbound D427 historical comparison")
    require(row["historical"] == [], "An actual historical contraction needs scoped exact disposition")
    return dict(original=row["target_digest"], log=row["log_digest"], history=row.get("history_sha"),
                geometry=digest(geometry) if geometry is not None else None,
                menu=digest(dict(operation=MENU[lane], frame=frame)))


def previous_roster():
    d426, raw426, receipt = authenticated_archive(D426)
    d425, raw425, pre_receipt = authenticated_archive(D425)
    previous = json.loads(raw426[d426["private_freeze"]["path"]])
    native = json.loads(raw426[d426["native_final"]["path"]])
    f425 = json.loads(raw425[d425["freeze"]["path"]])
    p425 = {r["key"]: r for r in f425["rows"] if r["route"] == "IJ"}
    public_path = evidence_path(D426, "FROZEN_PUBLIC.json")
    public_raw = git_bytes([public_path])[public_path]
    public = json.loads(public_raw)
    require(public["sha256"] == d426["private_freeze"]["sha256"] and len(public["rows"]) == len(previous["rows"]) == 65
            and native["status"] == "SEALED" and not native["unentered"], "D426 freeze or drain mismatch")
    lineage = {r["key"]: r for r in public["rows"]}
    originals = {}
    for old in previous["rows"]:
        key, case, original = old["key"], old["case"], old["original"]
        require(all(old[k] == p425[key][k] for k in ("original", "Q", "deleted", "restored", "kind", "case")),
                "D425/D426 same-named actual deletion changed")
        original_id = graph_id(original)
        require(lineage[key]["original_digest"] == original_id and lineage[key]["graph_digest"] == graph_id(old["Q"]),
                "D426 private/public literal graph identities differ")
        require(set(old["original"]["vertices"]) - set(old["deleted"]) == set(old["Q"]["vertices"])
                and len(old["restored"]) == len(old["deleted"]), "Historical log unexpectedly merged actual names")
        record = originals.setdefault(case, dict(original=original, target_digest=original_id, d426_roles=[]))
        require(record["original"] == original, "D426 repeats a case with differing actual names or incidences")
        record["d426_roles"].append(key)
    require(tuple(sorted(originals)) == CASES and len({a["target_digest"] for a in originals.values()}) == 19,
            "D427 issued exact 19 case identities differ")
    direct = dict(D426=dict(receipt=receipt, archive=d426["archive"], members=d426["members"],
                           freeze=d426["private_freeze"], public=dict(path=public_path,sha256=digest_bytes(public_raw)),
                           recognized_logs=65, operation="D355 actual name deletion and restoration"),
                  D425=dict(receipt=pre_receipt, archive=d425["archive"], members=d425["members"], freeze=d425["freeze"],
                           recognized_logs=65, operation="actual name deletion with shell quotient and D355 restoration"))
    return originals, direct


def freeze():
    require(not FROZEN.exists() and not PUBLIC.exists(), "D427 requires a fresh freeze")
    require(git("merge-base", AUTHORITY, "HEAD").decode().strip() == AUTHORITY, "Missing D426 acceptance ancestry")
    originals, exact = previous_roster()
    prior = prior_d310()
    related = related_receipts()
    history = dict(D310=prior, prior_named_delete=exact, related=related, action="No equivalent literal historical contraction")
    prior_contract = set(prior["originals"])
    require(all(o["target_digest"] not in prior_contract for o in originals.values()),
            "Historical original matches a contraction menu; adjudicate before freeze")
    hist_sha = digest(history)
    rows, public_rows, counts = [], [], Counter()
    for case in CASES:
        rec = originals[case]
        original = rec["original"]
        adj = adjacency(original)
        edges = [edge for edge in original["edges"] if all(len(adj[h]) > 1 for h in edge)]
        require(len(original["vertices"]) <= 25 and len(edges) <= 22, "Outside issued D427 original/role scope")
        for ordinal, hosts in enumerate(edges, 1):
            role = contraction(original, case, ordinal, hosts)
            role.update(historical=[],history_sha=hist_sha)
            assert_no_historical_overlap(role, "S")
            assert_no_historical_overlap(role, "A")
            rows.append(role)
            counts[role["kind"]] += 1
            public_rows.append({k: role[k] for k in ("key", "case", "ordinal", "kind", "target_digest", "q_digest", "b_digest", "log_digest")}
                               | dict(original_order=len(original["vertices"]), quotient_order=len(role["Q"]["vertices"]),
                                      backbone_order=len(role["B"]["vertices"]), quota=[len(role["pools"][h]) for h in role["hosts"]],
                                      components=len(role["components"]), terminal_hosts=len(role["terminal_hosts"]),
                                      historical_matches=0))
    require(counts == {"terminal":83, "internal":71}, "Direct role census changed")
    require(len({r["log_digest"] for r in rows}) == len(rows) == 154, "Repeated literal contraction identity")
    ALLOC.mkdir(exist_ok=True)
    frozen = dict(purpose=PURPOSE, rows=rows, originals=originals, history=history, history_sha=hist_sha)
    identity = write(FROZEN, frozen)
    common = dict(private=FROZEN.relative_to(ROOT).as_posix(), private_sha=identity, private_bytes=FROZEN.stat().st_size,
                  cases=list(CASES), originals=len(originals), rows=public_rows, counts=dict(counts),
                  history_sha=hist_sha, d426=exact["D426"], d425=exact["D425"],
                  d310=dict(manifest=prior["binding"]["manifest"], sha256=prior["binding"]["sha256"],
                            targets=prior["targets"], streams=len(prior["streams"]), literal_original_overlap=0),
                  related={k:{"operation":v["operation"], "manifest_sha256":v["binding"]["sha256"],
                              "identities":len(v["graph_ids"]), "named_identity_overlap":len(set(v["graph_ids"]) &
                                                    {r["target_digest"] for r in originals.values()})} for k,v in related.items()})
    print(dict(private=identity, public=write(PUBLIC, common), counts=counts,
               historical_sha=hist_sha, private_bytes=FROZEN.stat().st_size))


if __name__ == "__main__":
    freeze()
