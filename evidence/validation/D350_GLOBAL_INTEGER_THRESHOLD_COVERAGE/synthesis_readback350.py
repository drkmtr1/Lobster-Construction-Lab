"""Verify the only affected recovery record and freeze all final complements."""
import json
from collections import Counter
from pathlib import Path
import sys
from time import monotonic, process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review350 import audit_region, check, check_literal, digest, direct, json_lines, read
from regions350 import SECTORS, admitted, uncovered
from threshold350 import from_json


def main(initial, recovered, output):
    started_cpu, started_wall = process_time(), monotonic()
    root = Path(__file__).resolve().parent
    key = "S2-r3-allocation-r4"
    job = recovered / key
    cfg_path = recovered / (key + ".json")
    cfg = read(cfg_path)
    result_path = job / "result.json"
    result = read(result_path)
    receipt = read(job / "receipt.json")
    terminal = read(recovered / "RERUN_RESULT.json")
    trace = job / "trace.jsonl"
    portfolio = read(root / "INITIAL_INDEPENDENT_AUDIT.json")["final_unions"]
    old = read(initial / "S2-r3-UNION.json")
    operand = read(initial / "S2-r3-ORIGINAL.json")
    ell, sector = tuple(operand["lengths"]), tuple(operand["sector"])
    check(ell == (1, 22, 1) and sector == (0,) and admitted("S2", ell), "Wrong r4 input")
    check(portfolio[1]["skeleton"] == "S2" and portfolio[1]["union"] == old,
          "Incorrect predecessor union")
    check(cfg["payload"] == operand and cfg["id"] == terminal["scope"] == result["id"] == key and
          read(initial / "S2-r3-allocation.json")["payload"] == operand, "Changed rerun question")
    check(cfg["freeze"] == digest(root / "RECOVERY_2" / "SOURCE_FREEZE.json") and
          cfg["release"] == digest(root / "RECOVERY_2" / "RELEASE.json"), "R4 release binding changed")
    check(terminal["result"] == result and terminal["receipt"] == receipt and
          receipt["config_sha256"] == result["config_sha256"] == digest(cfg_path) and
          receipt["result_sha256"] == digest(result_path), "R4 native terminal binding differs")
    check(receipt["returned"] == 0 and receipt["termination"] is None and
          receipt["drain"]["pids"] == [] and receipt["drain"]["job"]["active"] == 0,
          "R4 native result or drain differs")
    check(digest(trace) == result["trace_sha256"] and trace.stat().st_size == result["trace_bytes"],
          "R4 trace changed")
    check(result["status"] == "PROVISIONAL_REGION" and result["literal"] is True,
          "R4 status differs")
    counts = Counter()

    def meter(name, amount):
        counts[name] += amount
        check(counts["events"] <= 100_000_000 and counts["observations"] <= 20_000,
              "Rerun review slice cap")

    serial, retained = 0, None
    for row in json_lines(trace, limit=32 << 20, meter=meter):
        meter("observations", 1)
        if row.get("type") == "allocation_attempt":
            check(row["serial"] == serial, "Missing attempted branch ordinal")
            serial += 1
        if row.get("kind") == "verified_region":
            check(retained is None, "Multiple r4 witnesses")
            retained = row
    check(serial == result["counts"]["allocation_branches"] and retained is not None,
          "R4 attempted branch count or witness differs")
    check(retained["witness"]["region"] == result["region"], "R4 terminal region differs")
    z = tuple(x - 1 for x in ell)
    check(direct(uncovered("S2", sector, [from_json(x["formula"]) for x in old]), z, meter) and
          direct(from_json(result["region"]), z, meter), "R4 vector or region guard differs")
    audit_region("S2", ell, retained["witness"], meter)
    differences = check_literal(operand["original"], retained["literal"], meter)
    portfolio[1]["union"] = old + [{"source": key, "formula": result["region"]}]
    portfolio[1]["disposition"] = "PARTIAL_UNION_AFTER_AFFECTED_RERUN"
    for record in portfolio:
        skeleton = record["skeleton"]
        known = [from_json(r["formula"]) for r in record["union"]]
        record["uncovered_by_sector"] = [
            {"unit_slots": sector, "formula": uncovered(skeleton, sector, known)}
            for sector in SECTORS[skeleton]
        ]
    report = {"variables": "Nonnegative z_i = ell_i - 1. Unit slots are substituted as zero.",
              "uncovered_semantics": "Admitted complement of the retained sufficient union only.",
              "portfolio": portfolio,
              "rerun_readback": {"key": key, "selector_attempt_records": serial,
                                 "literal_differences_each_direction": differences,
                                 "counts": dict(counts), "trace_sha256": digest(trace),
                                 "cpu_seconds": process_time() - started_cpu,
                                 "wall_seconds": monotonic() - started_wall}}
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")


if __name__ == "__main__":
    main(*(Path(a) for a in sys.argv[1:]))
