"""Replay retained D350 certificates after drain. This file performs no search."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from time import monotonic, process_time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "D337_CORE_FIBER_REPAIR")]

from audit350 import audit_region
from fiber import verifier
from projection_audit350 import audit, direct, json_lines
from regions350 import PORTFOLIO, QUOTAS, SECTORS, admitted, uncovered
from threshold350 import from_json


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check(condition, issue):
    if not condition:
        raise ValueError(issue)


def check_literal(original, literal, meter):
    names, edges = original["vertices"], original["edges"]
    labels = literal["labels"]
    reverse = literal["reversal"]
    check(literal["graph"] == original, "Unfrozen target graph")
    check(set(labels) == set(names) and sorted(labels.values()) == list(range(len(names)))
          and all(type(x) is int for x in labels.values()), "Incorrect label inventory")
    check(reverse["graph"] == {"vertices": ["rev:" + v for v in names],
                               "edges": [["rev:" + u, "rev:" + v] for u, v in edges]}
          and reverse["labels"] == {"rev:" + v: x for v, x in labels.items()},
          "Incorrect literal reversal")
    checker = verifier()
    for graph, labeling in ((original, labels), (reverse["graph"], reverse["labels"])):
        meter("events", 600 * (len(names) + len(edges)))
        spectrum = sorted(abs(labeling[u] - labeling[v]) for u, v in graph["edges"])
        check(spectrum == list(range(1, len(names))), "Incorrect actual difference inventory")
        truth = checker.verify_certificate(graph, labeling, checker.verify_graph(graph)["graph_digest"])
        check(truth["valid"], "Unchanged checker rejected")
    return len(edges)


def main(run, output):
    start_cpu, start_wall = process_time(), monotonic()
    phase = read(run / "DISCOVERY_RESULT.json")
    portfolio = read(HERE / "PORTFOLIO.json")["skeletons"]
    counts = Counter()
    records = []
    predicate_results = []

    def meter(key, n):
        counts[key] += n
        check(counts["events"] <= 10_000_000_000 and counts["observations"] <= 12_000_000,
              "Separate review cap")

    def load_action(action, kind):
        key = action["key"]
        cfg_path, folder = run / (key + ".json"), run / key
        cfg, result, receipt = read(cfg_path), read(folder / "result.json"), read(folder / "receipt.json")
        trace = folder / "trace.jsonl"
        hash_config = digest(cfg_path)
        check(cfg["kind"] == kind and cfg["id"] == result["id"] == receipt["id"] == key,
              "Mismatched action kind or name")
        check(result["status"] == action["status"] and
              result["config_sha256"] == receipt["config_sha256"] == hash_config,
              "Mismatched action status or config")
        check(cfg["release"] == digest(HERE / "RELEASE.json") and
              cfg["freeze"] == digest(HERE / "SOURCE_FREEZE.json"), "Mismatched freeze or release")
        check(receipt["result_sha256"] == digest(folder / "result.json") and
              result["trace_sha256"] == digest(trace) and result["trace_bytes"] == trace.stat().st_size,
              "Mismatched result or trace")
        check(receipt["drain"]["job"]["active"] == 0 and receipt["drain"]["pids"] == [],
              "Action did not drain")
        return cfg["payload"], result, trace

    for row in phase["rows"]:
        s = row["skeleton"]
        union = portfolio[s]["initial"]
        for trial in row["rounds"]:
            stem = f"{s}-r{trial['round']}"
            check(read(run / (stem + "-UNION.json")) == union, "Incorrect frozen union")
            for sector_number, action in enumerate(trial["sectors"]):
                payload, result, trace = load_action(action, "projection")
                sector = SECTORS[s][sector_number]
                check(payload["skeleton"] == s and tuple(payload["sector"]) == sector and
                      payload["round"] == trial["round"] and payload["union"] == union,
                      "Incorrect query operand binding")
                formula = from_json(payload["formula"])
                old = [from_json(r["formula"]) for r in union]
                check(formula == uncovered(s, sector, old), "Frozen uncovered formula differs")
                dimension = len(PORTFOLIO[s])
                order = tuple(i for i in range(dimension) if i not in sector) + sector
                want = {"PROVISIONAL_SECTOR_EMPTY": "COMPLETE_INFEASIBLE",
                        "PROVISIONAL_UNCOVERED_VECTOR": "WITNESS",
                        "INCOMPLETE": "INCOMPLETE"}[result["status"]]
                got = audit(formula, order, json_lines(trace, meter=meter), meter,
                            allow_incomplete=want == "INCOMPLETE", dimension=dimension)
                meter("observations", got["observations"])
                check(got["status"] == want, "Replay certificate disposition differs")
                if want == "WITNESS":
                    ell = result["lengths"]
                    z = tuple(x - 1 for x in ell)
                    check(ell == trial["lengths"] and admitted(s, ell) and
                          all(ell[i] == 1 for i in sector) and got["witness"] == z and
                          direct(formula, z, meter) and not any(direct(q, z, meter) for q in old),
                          "Returned vector fails direct unprojected check")
                records.append({"key": action["key"], "primary": result["status"], "review": got})
            action = trial["allocation"]
            if action is None:
                continue
            if action["status"] == "INCOMPLETE_UNSEALED":
                key = action["key"]
                folder = run / key
                cfg_path = run / (key + ".json")
                cfg = read(cfg_path)
                receipt = read(folder / "receipt.json")
                check(receipt["config_sha256"] == digest(cfg_path) and
                      cfg["payload"] == read(run / (stem + "-ORIGINAL.json")) and
                      not (folder / "result.json").exists() and receipt["drain"]["pids"] == [] and
                      receipt["drain"]["job"]["active"] == 0,
                      "Unsealed native custody differs")
                records.append({"key": key, "primary": action["status"], "receipt": receipt,
                                "worker_log_sha256": digest(folder / "worker.log")})
                continue
            operand, result, trace = load_action(action, "allocation")
            check(operand == read(run / (stem + "-ORIGINAL.json")) and
                  operand["skeleton"] == s and operand["lengths"] == trial["lengths"] and
                  operand["source_query"] == trial["sectors"][-1]["key"],
                  "Unbound original")
            ell = tuple(operand["lengths"])
            check(operand["order"] == sum(ell) + sum(QUOTAS[s].values()) + 1, "Incorrect original order")
            serial, certificate = 0, None
            for event in json_lines(trace, limit=512 << 20, meter=meter):
                meter("observations", 1)
                if event.get("type") == "allocation_attempt":
                    check(event["serial"] == serial, "Allocation ordinal discontinuity")
                    serial += 1
                if event.get("kind") == "verified_region":
                    check(certificate is None, "Duplicated region certificate")
                    certificate = event
            status = result["status"]
            check(serial <= result["counts"]["allocation_branches"] and
                  (status == "INCOMPLETE" or serial == result["counts"]["allocation_branches"]),
                  "Allocation attempted-count mismatch")
            check((certificate is not None) == (status == "PROVISIONAL_REGION"),
                  "Allocation certificate disposition mismatch")
            literal_edges = 0
            if certificate:
                witness, literal = certificate["witness"], certificate["literal"]
                check(witness["region"] == result["region"] and
                      tuple(witness["sector"]) == tuple(operand["sector"]) and
                      direct(from_json(result["region"]), tuple(x - 1 for x in ell), meter),
                      "Region binding failed")
                audit_region(s, ell, witness, meter)
                check((literal is not None) == (operand["order"] <= 256) == result["literal"],
                      "Literal materialization status differs")
                if literal:
                    literal_edges = check_literal(operand["original"], literal, meter)
                union = union + [{"source": action["key"], "formula": result["region"]}]
                check(read(run / (stem + "-ADDED.json")) == union, "Sufficient union update differs")
            records.append({"key": action["key"], "primary": status, "attempt_records": serial,
                            "region_checked": certificate is not None,
                            "literal_differences_each_direction": literal_edges})
        check(row.get("union_count", len(union)) == len(union), "Final union count differs")
        predicate_results.append({"skeleton": s, "disposition": row["status"], "union": union})
    report = {"records": records, "counts": dict(counts), "final_unions": predicate_results,
              "cpu_seconds": process_time() - start_cpu, "wall_seconds": monotonic() - start_wall}
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, separators=(",", ":"), sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
