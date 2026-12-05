"""Serialize reported native accounts from the exact sealed D358 operands."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE.parents[2] / "runs" / "d358-20261205-r1"
SOURCES = {
    HERE / "AUDIT.json": "14aa1f6c01010bb2f46b350c9686388811610b4c4ddec5db8f5e32022e159692",
    RUN / "DISCOVERY_START.json": "67d91a89144b767f82e35e89c430a6cdd6fae39e367d650d4a27355382d5c6a6",
    RUN / "DISCOVERY_RESULT.json": "e1524a9ff4b71ab9986b476c93a87b22eb1fb7ba36c8878c660f5312669af899",
}
FIELDS = (
    "id", "limits", "attempts", "events", "worker_seconds", "controller_seconds",
    "wall_seconds", "read_bytes", "write_bytes", "raw_bytes_before_receipt",
    "free_bytes", "conservative_custody", "terminal_poll_checks", "termination",
    "observed_cap_violation", "aggregate_section_accounting",
)


def main():
    inputs = {}
    for path, digest in SOURCES.items():
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError("Sealed source identity changed: " + path.name)
        inputs[path.name] = json.loads(raw)
    audit = inputs["AUDIT.json"]
    start = inputs["DISCOVERY_START.json"]
    result = inputs["DISCOVERY_RESULT.json"]
    if (audit["status"] != "PASS_RETAINED_RECORDS" or not audit["all_issued_jobs_sealed"]
            or not audit["all_predicates_resolved"] or any(result[key] for key in
            ("stop_gate", "outer_cap_failure", "uncertain_booked", "unvisited", "qualifying_reruns"))
            or len(result["jobs"]) != 8):
        raise ValueError("Expected the exact sealed initial scientific account")
    body = dict(schema=1, task="D358", evidence_level="PROVISIONAL",
                sealed_inputs={path.name: digest for path,digest in SOURCES.items()},
                initial_limits=start["initial_limits"], jobs_started=8, qualifying_reruns=0,
                closed_unused_dedicated_reserves=3,
                native_enclosing_observations=result["outer"],
                native_enclosing_in_out=audit["outer_io"], aggregate_charges=audit["aggregate_charges"],
                retained_totals=audit["totals"],
                observed_attributed_windows=[{field: job[field] for field in FIELDS}
                                             for job in result["jobs"]])
    data=(json.dumps(body,indent=2)+"\n").encode()
    with (HERE / "SCIENCE_ACCOUNT.json").open("xb") as stream:
        stream.write(data)
    print("SCIENCE_ACCOUNT.json",sha256(data).hexdigest())


if __name__ == "__main__":
    main()
