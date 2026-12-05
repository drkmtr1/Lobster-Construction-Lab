"""Export sealed science charges and already-audited first certificates."""
import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE.parents[2] / "runs" / "d357-20261205T1421Z-r1"
INPUTS = {
    HERE / "AUDIT.json": "d31547841c90066514532b128dc351c6c912e3a52215ee8a9951a07fa9b7247f",
    HERE / "REGISTRATION.json": "45cc3570fe730dba598d004c83651a7444cfd328cc9fe5eaae2e14fcf310423f",
    RUN / "DISCOVERY_RESULT.json": "91c998e9b30e1c61db8e744e306a33b0d54aef908e8e9629e331d391d62b3ecf",
    RUN / "DISCOVERY_START.json": "82972a8164adde7a2ac2f91db1f7eb99ac65309af28816540c1a0f563118b6f8",
}
ALLOWED_JOB_FIELDS = (
    "id", "limits", "attempts", "events", "worker_seconds", "controller_seconds",
    "wall_seconds", "read_bytes", "write_bytes", "raw_bytes_before_receipt",
    "free_bytes", "conservative_custody", "terminal_poll_checks", "termination",
    "observed_cap_violation", "aggregate_section_accounting",
)


def save(name, document):
    payload = (json.dumps(document, indent=2) + "\n").encode("utf-8")
    with (HERE / name).open("xb") as stream:
        stream.write(payload)
    print(name, sha256(payload).hexdigest())


def binding_inputs():
    verified = {}
    for path, expected in INPUTS.items():
        payload = path.read_bytes()
        if sha256(payload).hexdigest() != expected:
            raise ValueError("Sealed input changed: " + path.name)
        verified[path.name] = json.loads(payload)
    return verified


def first_certificates(registry, audited):
    for actual, row in zip(registry, audited, strict=True):
        if actual["id"] != row["original"] or not row["menu_complete"]:
            raise ValueError("This export expects complete ordered retained outcomes")
        for field in ("first_odd", "first_even"):
            witness = row["summary"][field]
            if witness is None:
                continue
            labels = dict(zip(actual["core"], witness["h"], strict=True))
            remaining = sorted(set(range(actual["order"])) - set(witness["h"]))
            positions = [iter(pool) for pool in actual["pools"]]
            for label, host in zip(remaining, witness["w"], strict=True):
                labels[next(positions[host])] = label
            if len(labels) != actual["order"]:
                raise ValueError("Incomplete retained certificate")
            reverse = {actual["reversal_map"][name]: label for name, label in labels.items()}
            yield dict(original=actual["id"], fiber_record=witness,
                       original_graph_sha256=actual["original_sha256"],
                       reversal_graph_sha256=actual["reversal_sha256"],
                       original_labels=labels, reversal_labels=reverse)


def main():
    values = binding_inputs()
    audit = values["AUDIT.json"]
    terminal = values["DISCOVERY_RESULT.json"]
    start = values["DISCOVERY_START.json"]
    if (audit["status"] != "PASS_RETAINED_RECORDS" or not audit["all_menus_complete"]
            or terminal["stop_gate"] is not None or terminal["qualifying_reruns"] != 0):
        raise ValueError("Expected the exact audited initial tranche")
    certificates = list(first_certificates(values["REGISTRATION.json"]["originals"], audit["rows"]))
    if [sum(c["fiber_record"]["s"] == kind for c in certificates) for kind in ("O", "E")] != [8, 5]:
        raise ValueError("Expected thirteen first-class retained records")
    identity = {path.name: digest for path, digest in INPUTS.items()}
    account = dict(schema=1, task="D357", evidence_level="PROVISIONAL", inputs=identity,
                   initial_slots=8, qualifying_reruns_used=0, dedicated_rerun_slots_closed_unused=3,
                   unvisited=terminal["unvisited"], incomplete=[], uncertain=terminal["uncertain_booked"],
                   initial_limits=start["initial_limits"],
                   observed_enclosing_native=terminal["outer"],
                   audited_outer_io=audit["outer_io"], combined_measured_and_reserved=audit["aggregate_charges"],
                   jobs=[{field: job[field] for field in ALLOWED_JOB_FIELDS} for job in terminal["jobs"]])
    save("SCIENCE_ACCOUNT.json", account)
    save("FIRST_CERTIFICATES.json", dict(schema=1, evidence_level="PROVISIONAL",
         inputs=identity, retained_verification="AUDIT.json", certificates=certificates))


if __name__ == "__main__":
    main()
