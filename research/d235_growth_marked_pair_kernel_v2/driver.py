"""D235 V2 operational entry. The registered traversal and audits are retained verbatim."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic, process_time

from research.d235_growth_marked_pair_kernel.driver import Budget, Evidence, admit, execute, read_bytes, register


def validate_delta(root, revised):
    original = root / "research/d235_growth_marked_pair_kernel/registration.json"
    raw = read_bytes(original, 65536)
    if sha256(raw).hexdigest() != "d9cfba75f6400dd6182a0ff4c0ad8280cea57f2fc2fa552ed5c4b4e299fb5bfb":
        raise ValueError("original registration changed")
    expected = json.loads(raw)
    run_id = "d235-growth-marked-pair-kernel-002"
    expected.update(schema="lcl.d235.growth-marked.registration.v2", run_id=run_id,
                    output=f"runs/{run_id}", archive=f"evidence/runs/{run_id}",
                    max_process_commit_bytes=268435456, max_job_commit_bytes=536870912)
    del expected["max_process_working_set_bytes"]
    if revised != expected:
        raise ValueError("unapproved registration change")


def validate_v2_receipt(receipt, limits):
    contract = {"process_commit_limit_bytes": limits["max_process_commit_bytes"],
                "job_commit_limit_bytes": limits["max_job_commit_bytes"],
                "active_limit": 2}
    if receipt.get("operational_version") != "D235-operations-v2" or receipt.get("memory_contract") != contract:
        raise ValueError("receipt does not bind the approved V2 committed-memory contract")


def main():
    cpu_start, wall_start = process_time(), monotonic()
    parser = argparse.ArgumentParser()
    parser.add_argument("--admission", required=True, type=Path)
    parser.add_argument("--admission-sha256", required=True)
    args = parser.parse_args()
    root = Path.cwd().resolve()
    here = Path(__file__).resolve().parent
    if here != root / "research" / "d235_growth_marked_pair_kernel_v2":
        raise ValueError("run from LCL root")
    raw = read_bytes(here / "registration.json", 65536)
    limits = json.loads(raw)
    if limits["schema"] != "lcl.d235.growth-marked.registration.v2" or limits["workers"] != 1:
        raise ValueError("wrong frozen registration")
    validate_delta(root, limits)
    budget = Budget(limits, cpu_start, wall_start)
    output, receipt, manifest_sha = admit(root, here, args, raw, budget)
    validate_v2_receipt(receipt, limits)
    groups = register(limits, budget)

    from lcl.records import atomic_json

    budget.poll()
    output.mkdir(exist_ok=False)
    evidence = Evidence(output, budget, atomic_json)
    evidence.write("session.json", {
        "run_id": limits["run_id"], "source_manifest_sha256": manifest_sha,
        "registration_sha256": sha256(raw).hexdigest(),
        "admission_sha256": args.admission_sha256, "admission": receipt,
        "python": sys.version, "interpreter": str(Path(sys.executable).relative_to(root)),
    })
    completed, stop = execute(groups, evidence, budget)
    evidence.write("summary.json", {
        "completed_by_disposition": dict(completed),
        "unfinished_aggregates": limits["aggregate_keys"] - sum(completed.values()),
        "complete_positive_coverage": completed["COVERED"] == limits["aggregate_keys"],
        "stop_reason": stop, "counters_before_summary": budget.snapshot(),
        "evidence_before_summary": {"records": evidence.records, "bytes": evidence.bytes},
    }, terminal=True)
    return int(stop is not None)


if __name__ == "__main__":
    sys.exit(main())
