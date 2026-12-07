"""Documentary D400 roster and immutable D399 source/exposure import only."""

from collections import Counter, defaultdict, deque
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter, process_time
import zipfile

ROOT = Path(__file__).resolve().parent.parent
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from lcl.verify import verify_certificate, verify_graph
from tools.d399_freeze import APP, checker_graph, encode, exact_module, identity, require
from tools.d400_cuts import Placement, SourceIdentity


CHECKPOINT = "c3e0b0e936eaecc1f4d088ed8edff970a7f86177"
D399 = ROOT / "evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY"
OUTPUT = ROOT / "evidence/validation/D400_EVO2_A7_COMPATIBILITY"
CONTROLS = ("00011-single", "00013-single", "00006-single")
ARCHIVED_SLOTS = 16
WAVES = ("A", "C")
MAX_MEMBER = 256 << 20
MAX_LINE = 2 << 20


def tracked(name):
    path = D399 / name
    body = path.read_bytes()
    oid = subprocess.check_output(
        ["git", "rev-parse", f"{CHECKPOINT}:{path.relative_to(ROOT).as_posix()}"],
        cwd=ROOT, text=True,
    ).strip()
    info = identity(body)
    require(info["git_blob"] == oid, f"D399 tracked bytes drifted: {name}")
    return body, info


def write_immutable(name, value):
    path = OUTPUT / name
    body = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    if path.exists():
        require(path.read_bytes() == body, f"Retained output already differs: {name}")
    else:
        with path.open("xb") as stream:
            stream.write(body)
    return identity(body)


def verified_job(job):
    graph = job["original"]["graph"]
    original = checker_graph(graph, job["structural_features"]["profile"])
    result = verify_graph(original)
    require(result["valid"] and result["graph_digest"] == job["independent_original_graph_digest"]
            and result["n"] == job["order"] and 1 <= result["n"] <= 96
            and sha256(encode(graph)).hexdigest() == job["exact_frozen_graph_sha256"],
            f"Original failed its unchanged exact checker identity: {job['job']}")
    actual_edges = {tuple(sorted(e)) for e in graph["edges"]}
    all_names = set(graph["names"])
    logs = job["deletion_logs"]
    require(len(logs) <= 8, "Previously registered deletion bound changed")
    seen = set()
    for ordinal, log in enumerate(logs):
        deleted = set(log["removed"])
        require(ordinal == log["ordinal"] and len(deleted) in (1, 2)
                and len(deleted) == len(log["removed"]) and deleted < all_names
                and frozenset(deleted) not in seen, "Invalid registered deletion")
        seen.add(frozenset(deleted))
        source = log["source"]
        retained_edges = {e for e in actual_edges if deleted.isdisjoint(e)}
        newly_restored = actual_edges - retained_edges
        retained_names = all_names - deleted
        source_check = verify_graph(checker_graph(source))
        require(source_check["valid"]
                and source_check["graph_digest"] == log["independent_source_graph_digest"]
                and set(source["names"]) == retained_names
                and {tuple(sorted(e)) for e in source["edges"]} == retained_edges
                and {tuple(sorted(e)) for e in log["restored_edges"]} == newly_restored
                and len(newly_restored) == len(deleted), "Registered log changed actual source or incidences")
        crossing = sorted((u, v) if u in retained_names else (v, u)
                          for u, v in newly_restored if len(deleted.intersection((u, v))) == 1)
        kind = "single" if len(deleted) == 1 else "two-leaf" if len(crossing) == 2 else "terminal-arm"
        require(list(map(list, crossing)) == log["boundary"] and kind == log["kind"],
                "Registered deletion kind or physical host differs")
    return {**job, "checker_graph": original}


def freeze_roster(roster, audits):
    jobs = sorted(roster["jobs"], key=lambda job: job["ordinal"])
    names = {job["job"]: job for job in jobs}
    orders, families = roster["orders"], roster["families"]
    require(len(names) == len(jobs) == 48 and all(set(a["jobs"]) == set(names) for a in audits.values())
            and orders == [12, 24, 48, 96]
            and families == ["natural", "stratified", "branches", "empty", "direct", "caterpillar"],
            "Different D399 tracked roster or audit domain")
    positives = set()
    for name, job in names.items():
        for audit in audits.values():
            receipt = audit["jobs"][name]
            require(receipt["original"] == job["original"]["id"] and receipt["order"] == job["order"]
                    and receipt["family"] == job["family"] and receipt["cohort"] == job["cohort"],
                    "D399 tracked audit and topology differ")
        if any(audits[wave]["jobs"][name]["tallies"].get(kind, 0)
               for wave, kind in (("A", "lift"), ("B", "witness"), ("B", "repair"), ("C", "lift"))):
            positives.add(name)
    require(len(positives) == 26 and set(CONTROLS) <= set(names), "D399 observed-witness census differs")
    queues = {(order, family): deque(j["job"] for j in jobs if j["order"] == order
                                   and j["family"] == family and j["job"] not in positives | set(CONTROLS))
              for order in orders for family in families}
    offsets = dict.fromkeys(orders, 0)
    selected = list(CONTROLS)
    while len(selected) < 12:
        before = len(selected)
        for order in orders:
            for _ in families:
                family = families[offsets[order]]
                offsets[order] = (offsets[order] + 1) % len(families)
                candidates = queues[order, family]
                if candidates:
                    selected.append(candidates.popleft())
                    break
            if len(selected) == 12:
                break
        require(len(selected) > before, "Insufficient eligible D399 originals")
    return {
        "schema": 1,
        "d399_checkpoint": CHECKPOINT,
        "status": "retrospective diagnostic topology freeze",
        "controls": CONTROLS,
        "prior_positive_originals": sorted(positives),
        "selection": ("After the controls, cycle orders 12, 24, 48, 96. Within each order advance a "
                      "rotating D399 family cursor and take the lowest remaining registered ordinal."),
        "jobs": [verified_job(names[name]) for name in selected],
    }


def history_for_job(roster_job, history_job):
    """Adapt previously verified, frozen exact archive history to CutIndex buckets."""
    graph = roster_job["checker_graph"]
    digest = roster_job["independent_original_graph_digest"]
    vertices = tuple(sorted(graph["vertices"]))
    edges = tuple(sorted(tuple(sorted(edge)) for edge in graph["edges"]))
    out = {}
    for log, frozen in zip(roster_job["deletion_logs"], history_job["logs"], strict=True):
        require(log["ordinal"] == frozen["ordinal"] and log["removed"] == frozen["removed"],
                "History differs from the registered literal deletion")
        deleted = tuple(sorted(log["removed"]))
        b = len(log["source"]["names"]) - 1
        for bucket in frozen["buckets"]:
            ranks = tuple(bucket["ranks"])
            require(sorted(ranks) == list(range(b + 1)), "History source is not a full rank inventory")
            key = SourceIdentity(digest, vertices, edges, deleted, ranks)
            placements = set()
            for item in bucket["placements"]:
                cuts, names = tuple(item["cuts"]), tuple(item["slot_names"])
                placement = Placement(cuts, names)
                require(placement not in placements
                        and len(cuts) == len(deleted) and tuple(sorted(cuts)) == cuts
                        and all(0 <= c <= b + 1 for c in cuts) and tuple(sorted(names)) == deleted
                        and item["disposition"] in ("lift", "collision") and item["receipts"],
                        "Invalid duplicate, scoped or unbound historical placement")
                placements.add(placement)
            require(key not in out and placements, "Repeated or empty exact historical bucket")
            out[key] = frozenset(placements)
    return out


class RetainedJob:
    def __init__(self, literal, job):
        self.literal = literal
        self.job = job
        self.target = literal.Tree(job["original"]["graph"])
        require(self.target.id == job["original"]["id"], "Original graph differs from its named ID")
        self.trees = {}
        self.log_of_id = {}
        self.log_of_removed = {}
        for log in job["deletion_logs"]:
            tree = literal.Tree(log["source"])
            require(tree.id == log["actual_source_named_id"] and tree.shape_id() == log["actual_source_shape_id"],
                    "Retained source differs from the frozen name or shape")
            self.trees[tree.id] = tree
            self.log_of_id[tree.id] = log["ordinal"]
            self.log_of_removed[tuple(sorted(log["removed"]))] = log["ordinal"]
        self.available = [dict() for _ in job["deletion_logs"]]
        self.history = [defaultdict(dict) for _ in job["deletion_logs"]]
        self.accounts = {}

    def add_source(self, ordinal, labels, ref, record, transport=None):
        key = tuple(labels[v] for v in sorted(labels))
        choices = self.available[ordinal]
        source = choices.setdefault(key, {"labels": labels, "origin": record["origin"], "receipts": []})
        provenance = {**ref, "source_record_id": record["id"], "prior_parents": record["parents"]}
        if transport is not None:
            provenance["literal_transport"] = transport
        source["receipts"].append(provenance)

    def source(self, wave, stage, ref, row, prior):
        gid, origin, parents = row["original_id"], row["origin"], row["parents"]
        require(gid in self.trees and isinstance(parents, list)
                and len(set(parents)) == len(parents) and all(pid in prior for pid in parents),
                "A historical source lacks an earlier literal parent in this wave/job")
        graph = self.job["deletion_logs"][self.log_of_id[gid]]["source"]
        checked = verify_certificate(checker_graph(graph), row["labels"])
        require(checked["valid"], "Invalid source spectrum in a frozen D399 source receipt")
        if origin == "independent-search":
            require(not parents and stage in ("sources", "source_only")
                    and row["selected_before_target"] is True, "Independent source provenance differs")
        elif origin == "derived-source-only":
            require(parents and stage == "source_only" and row["selected_before_target"] is True
                    and all(prior[pid][0]["selected_before_target"] is True for pid in parents),
                    "Derived source has a target-conditioned ancestor or incorrect stage")
        else:
            require(origin == "joint-allocation" and wave == "C" and stage in ("fixed", "free")
                    and row["selected_before_target"] is False
                    and all(prior[pid][0]["origin"] == "independent-search" for pid in parents),
                    "Unrecognized joint-allocation scope or a target-conditioned parent")
            return
        self.literal.check_source_generation(self.trees[gid], row)
        self.add_source(self.log_of_id[gid], row["labels"], ref, row)

    def lift(self, wave, stage, ref, row, prior):
        sid = row["source_id"]
        require(sid in prior, "An exact placement must name its earlier full source record")
        source, source_ref = prior[sid]
        exact = (wave == "A" and stage == "lifts" and row["method"] == "fixed-source cut"
                 and source["selected_before_target"] is True)
        joint = (wave == "C" and stage in ("fixed", "free") and row["method"] == f"{stage} paired allocation"
                 and source["origin"] == "joint-allocation" and source["selected_before_target"] is False)
        require(row["original_id"] == self.target.id and (exact or joint),
                "Literal evaluated placement is detached from its frozen original or wave")
        removed = tuple(sorted(row["removed"]))
        require(removed in self.log_of_removed, "Evaluated placement has an unregistered deletion")
        ordinal = self.log_of_removed[removed]
        log = self.job["deletion_logs"][ordinal]
        old_tree = self.trees[source["original_id"]]
        actual = self.trees[log["actual_source_named_id"]]
        mapping = row["mapping"]
        require(set(mapping) == set(old_tree.names) and set(mapping.values()) == set(actual.names)
                and {tuple(sorted((mapping[u], mapping[v]))) for u, v in old_tree.edges} == actual.edges,
                "Recorded transport changes an actual retained name or edge")
        labels = {mapping[v]: rank for v, rank in source["labels"].items()}
        cuts, slots = tuple(row["cuts"]), tuple(row["assignment"])
        placement = Placement(cuts, slots)
        require(len(cuts) == len(removed) and tuple(sorted(cuts)) == cuts
                and all(0 <= c <= len(labels) for c in cuts) and tuple(sorted(slots)) == removed,
                "Recorded literal cuts or physical assignment are invalid")
        stretched = {v: y + sum(c <= y for c in cuts) for v, y in labels.items()}
        stretched.update({v: c + i for i, (v, c) in enumerate(zip(slots, cuts, strict=True))})
        require(stretched == row["labels"], "Recorded literal expanded ranks disagree with the operand")
        # Verify the immutable operand/key. Its retained outcome is reused, without a target evaluation.
        key = tuple(labels[v] for v in sorted(labels))
        occurrence = {**ref, "source": source_ref, "method": row["method"]}
        bucket = self.history[ordinal][key]
        entry = bucket.setdefault(placement, {"cuts": cuts, "slot_names": slots,
                                             "disposition": row["kind"], "receipts": []})
        require(entry["disposition"] == row["kind"], "Conflicting retained outcomes on one exact operand")
        entry["receipts"].append(occurrence)
        if exact:
            self.add_source(ordinal, labels, occurrence, source, transport=mapping)

    def consume(self, wave, audit, locator, pin):
        job, literal = self.job, self.literal
        data = locator.read_bytes()
        require(len(data) == pin["bytes"] and sha256(data).hexdigest() == pin["sha256"],
                f"Owner-controlled D399 archive changed: {wave}/{job['job']}")
        prior, counts = {}, Counter()
        records, record_bytes, sequence = 0, 0, 0
        with zipfile.ZipFile(BytesIO(data)) as archive:
            members = archive.infolist()
            require(sorted(info.filename for info in members) == ["charges.jsonl", "job.json", "records.jsonl"]
                    and all(info.file_size <= MAX_MEMBER for info in members), "Unrecognized retained archive members")
            header = literal.read_json(archive.read("job.json"))
            payload = literal.read_json(header["payload"])
            saved = audit["jobs"][job["job"]]
            require(header["id"] == job["job"] and header["ordinal"] == job["ordinal"]
                    and header["campaign"] == audit["campaign"] and header["status"] == saved["status"]
                    and header["spent"] == saved["spent"] and payload["original"] == job["original"]
                    and payload["cohort"] == job["cohort"], "Archive job differs from the frozen audit and original")
            with archive.open("charges.jsonl") as stream:
                charges = set()
                for line in stream:
                    charge = literal.read_json(line)
                    require(charge["campaign"] == audit["campaign"] and charge["job"] == job["job"]
                            and charge["state"] == "committed" and charge["seq"] not in charges,
                            "Archive ledger identity or terminal charge state changed")
                    charges.add(charge["seq"])
                require(len(charges) == saved["charge_states"]["committed"], "Mismatch in retained charge count")
            with archive.open("records.jsonl") as stream:
                while line := stream.readline(MAX_LINE + 1):
                    require(len(line) <= MAX_LINE and line.endswith(b"\n"), "Unexpected archived record size or framing")
                    outer = literal.read_json(line)
                    require(outer["campaign"] == audit["campaign"] and outer["job"] == job["job"]
                            and type(outer["seq"]) is int and outer["seq"] > sequence and outer["attempt"] in charges,
                            "D399 record is outside the retained literal job, sequence or committed lease")
                    sequence = outer["seq"]
                    records += 1
                    record_bytes += len(outer["body"].encode())
                    frame = literal.read_json(outer["body"])
                    if frame["table"] == "originals":
                        row = frame["data"]
                        gid = row["id"]
                        graph = (job["original"]["graph"] if gid == self.target.id else
                                 job["deletion_logs"][self.log_of_id[gid]]["source"])
                        require(row["graph"] == graph, "Archive supplies a different named graph")
                        continue
                    row = frame["data"]
                    kind, stage = row["kind"], frame.get("stage")
                    require(frame["table"] == "records" and row["status"] == "PROVISIONAL"
                            and row["target_id"] == self.target.id and row["id"] == literal.content_id(row),
                            "Invalid immutable record identity")
                    counts[kind] += 1
                    ref = {"wave": wave, "seq": sequence, "record_id": row["id"]}
                    if kind == "source":
                        self.source(wave, stage, ref, row, prior)
                        prior.setdefault(row["id"], (row, ref))
                    elif kind in ("lift", "collision"):
                        self.lift(wave, stage, ref, row, prior)
        require(record_bytes == saved["retained_record_bytes"]
                and all(counts[k] == saved["tallies"].get(k, 0) for k in ("source", "lift", "collision",
                                                                        "screen", "capacity", "exhausted", "incomplete")),
                "Archive record coverage differs from the accepted retained audit")
        self.accounts[wave] = {"campaign": audit["campaign"], "archive": locator.name, **pin,
                               "record_frames": records, "record_body_bytes": record_bytes,
                               "retained_kind_counts": dict(counts)}

    def outputs(self):
        sources, history = [], []
        for log, available, buckets in zip(self.job["deletion_logs"], self.available, self.history, strict=True):
            key = {"ordinal": log["ordinal"], "removed": log["removed"]}
            selected = list(available.values())[:ARCHIVED_SLOTS]
            sources.append({**key, "archived_sources": selected, "archived_vacancies": ARCHIVED_SLOTS - len(selected),
                            "eligible_archive_ranks": list(available)})
            history.append({**key, "buckets": [{"ranks": ranks, "placements": list(placements.values())}
                                              for ranks, placements in buckets.items()]})
        return {"logs": sources}, {"logs": history, "archives": self.accounts}


def main():
    wall0, cpu0 = perf_counter(), process_time()
    names = ["ROSTER.json", *(f"AUDIT_{w}.json" for w in "ABC"), *(f"{w}_ARCHIVE.json" for w in WAVES)]
    docs = {name: tracked(name) for name in names}
    parsed = {name: json.loads(data) for name, (data, _) in docs.items()}
    audits = {w: parsed[f"AUDIT_{w}.json"] for w in "ABC"}
    roster = freeze_roster(parsed["ROSTER.json"], audits)
    roster["source_identities"] = {name: docs[name][1] for name in names}
    roster_identity = write_immutable("RETAINED_ROSTER.json", roster)

    checker_sha = audits["A"]["sources"]["v5_standalone_literal_checker"]["sha256"]
    literal, verifier_id = exact_module(APP / "verify.py", "d400_literal_verifier", digest=checker_sha)
    checker = identity((ROOT / "lcl/verify.py").read_bytes())
    indexes, archive_roots = {}, {}
    for wave in WAVES:
        audit = audits[wave]
        pin = audit["sources"]
        require(pin["v5_standalone_literal_checker"]["sha256"] == verifier_id["sha256"]
                and pin["unchanged_lcl_checker"]["sha256"] == checker["sha256"],
                "Literal checker differs from the D399 retained audit identity")
        archive_root = ROOT / "runs/d399-archive" / wave
        require(archive_root.relative_to(ROOT).as_posix() == audit["archive_path"], "Wrong local archive root")
        tracked_bytes = docs[f"{wave}_ARCHIVE.json"][0]
        require((archive_root / "INDEX.json").read_bytes() == tracked_bytes
                and {"bytes": len(tracked_bytes), "sha256": sha256(tracked_bytes).hexdigest()} == audit["archive_identity"]
                and parsed[f"{wave}_ARCHIVE.json"] == audit["archive_index"], "Local index differs from Git-bound pin")
        indexes[wave] = audit["archive_index"]
        archive_roots[wave] = archive_root

    sources, history = {}, {}
    for job in roster["jobs"]:
        importer = RetainedJob(literal, job)
        jid = job["job"]
        for wave in WAVES:
            name = f"{jid}.zip"
            importer.consume(wave, audits[wave], archive_roots[wave] / name, indexes[wave][name])
        sources[jid], history[jid] = importer.outputs()
        history_for_job(job, history[jid])
    common = {"schema": 1, "d399_checkpoint": CHECKPOINT, "roster": roster_identity,
              "importer": identity(Path(__file__).read_bytes()), "standalone_verifier": verifier_id,
              "unchanged_original_checker": checker}
    source_id = write_immutable("RETAINED_SOURCES.json", {
        **common, "selection": "A then C, same job increasing sequence, exact actual ranks deduplicated per log",
        "rank_order": "lexically sorted actual retained names", "jobs": sources,
        "boundary": "Archived source slots only. Fresh slots and final pre-restoration source freeze are distinct.",
    })
    history_id = write_immutable("RETAINED_HISTORY.json", {
        **common, "rank_order": "lexically sorted actual retained names", "jobs": history,
        "scope": "Full independent or joint named lift/collision receipts only, with reused provisional dispositions",
        "excluded_from_history": "Abstract marked search, screens, capacities, exhaustions, incomplete and unvisited",
    })
    print(json.dumps({
        "jobs": list(sources), "roster": roster_identity, "sources": source_id, "history": history_id,
        "support_wall_s": perf_counter() - wall0, "support_cpu_s": process_time() - cpu0,
        "support_scope": "Read-only retained D399 provenance and identity checks. Zero target evaluations.",
    }, sort_keys=True))


if __name__ == "__main__":
    main()
