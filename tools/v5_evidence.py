"""Cross-check V5 evidence against LCL's retained originals and unchanged checker."""

import json
from pathlib import Path
import sys
import zipfile


MAX_ARCHIVE = 64 << 20
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lcl.verify import verify_certificate, verify_graph


def envelope(path):
    if path.stat().st_size > MAX_ARCHIVE:
        raise ValueError("V5 archive exceeds the adapter's bounded verification scope")
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        if (len(infos) > 256 or len({x.filename for x in infos}) != len(infos)
                or sum(i.file_size for i in infos) > MAX_ARCHIVE):
            raise ValueError("V5 archive exceeds bounded replay or has duplicate entries")


def lcl_graph(graph):
    return {"vertices": graph["names"], "edges": graph["edges"], "spine": graph["spine"]}


def edges(graph):
    return {frozenset(x) for x in graph["edges"]}


def checked(graph, labels):
    result = verify_certificate(lcl_graph(graph), labels)
    if not result["valid"]:
        raise ValueError(f"LCL rejected named certificate: {result['errors']}")
    return result["graph_digest"]


def audit(path, prepared, campaign):
    """Use caller-bound topology and derive the exact smaller tree for every lift."""
    envelope(path)
    expected = {job["payload"]["original"]["id"]: job["payload"]["original"]["graph"]
                for job in prepared["jobs"]}
    with zipfile.ZipFile(path) as z:
        def rows(name):
            with z.open(name + ".jsonl") as stream:
                return [json.loads(line) for line in stream if line.strip()]

        header = json.loads(z.read("manifest.json"))
        stored = rows("campaigns")
        if (len(stored) != 1 or stored[0].get("id") != campaign
                or any(stored[0].get(k) != v for k, v in prepared["manifest"].items())):
            raise ValueError("Archive is not the frozen LCL campaign")
        original = {r["id"]: r["graph"] for r in rows("originals")}
        for oid, graph in expected.items():
            if oid in original and original[oid] != graph:
                raise ValueError("Export substituted a caller-retained original")
            if not verify_graph(lcl_graph(graph))["valid"]:
                raise ValueError("Invalid caller-retained named original")
        records = {r["id"]: r for r in rows("records")}
        receipts, seen_lifts = [], set()
        for row in records.values():
            kind = row["kind"]
            oid = row["original_id"]
            if kind not in ("witness", "repair", "lift", "collision") or oid not in expected:
                continue
            graph = expected[oid]
            if oid not in original:
                raise ValueError("Target receipt omits its caller-retained archive graph")
            labels = row["labels"]
            target_digest = None if kind == "collision" else checked(graph, labels)
            receipt = dict(id=row["id"], kind=kind, original=oid, lcl_graph_digest=target_digest)
            if kind in ("lift", "collision"):
                s = records[row["source_id"]]
                source = original[s["original_id"]]
                source_digest = checked(source, s["labels"])
                removed = row["removed"]
                assignment, cuts = row["assignment"], row["cuts"]
                remaining = set(graph["names"]) - set(removed)
                old = edges(graph)
                mapping = row["mapping"]
                if (len(set(removed)) != len(removed) or len(remaining) + len(removed) != len(graph["names"])
                        or set(mapping) != set(source["names"]) or set(mapping.values()) != remaining
                        or len(mapping) != len(remaining) or len(assignment) != len(removed)
                        or set(assignment) != set(removed) or len(cuts) != len(removed)
                        or any(type(c) is not int or not 0 <= c <= len(remaining) for c in cuts)
                        or cuts != sorted(cuts)):
                    raise ValueError("Not an actual induced named deletion and insertion")
                if {frozenset(mapping[v] for v in edge) for edge in edges(source)} != {e for e in old if e <= remaining}:
                    raise ValueError("Source map changes an original retained incidence")
                stretched = {mapping[v]: x + sum(x >= c for c in cuts) for v, x in s["labels"].items()}
                stretched.update({v: c + i for i, (v, c) in enumerate(zip(assignment, cuts))})
                if stretched != labels or sorted(stretched.values()) != list(range(len(graph["names"]))):
                    raise ValueError("Stored lift or obstruction disagrees with original-sized rank insertion")
                receipt.update(source=s["id"], source_lcl_digest=source_digest,
                               source_origin=s.get("origin"), actual_removed=removed, cuts=cuts)
                if kind == "collision":
                    pair = row["collision"]["edges"]
                    ws = [abs(labels[v] - labels[u]) for u, v in pair]
                    if (len(pair) != 2 or any(frozenset(e) not in old for e in pair)
                            or frozenset(pair[0]) == frozenset(pair[1]) or ws != [row["collision"]["weight"]] * 2):
                        raise ValueError("Collision does not occur on the actual named original")
                    receipt["collision"] = row["collision"]
                else:
                    seen_lifts.add(row["id"])
            receipts.append(receipt)
        findings = []
        audited = {r["id"] for r in receipts}
        for row in rows("findings"):
            matching = sorted(audited.intersection(row["record_ids"]))
            if not matching:
                continue
            findings.append({"id": row["id"], "kind": row["kind"], "original": row["original_id"],
                             "all_v5_record_ids": row["record_ids"], "lcl_audited_target_subset": matching,
                             "matched_context_check": "portable V5 verifier",
                             "disposition": "candidate mechanism, contrast or obstruction for human synthesis"})
    return {"scope": header["namespace"], "caller_bound_receipts": receipts,
            "guarded_lifts": len(seen_lifts), "candidate_findings": findings,
            "proof_duty": "Identify which matched physical choice changes compatibility, seek an independent supplier, and prove its exact extension domain.",
            "limitations": "This is retained arithmetic and custody. Completeness, independence of selection and scientific acceptance require their own evidence."}
