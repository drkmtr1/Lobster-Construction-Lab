"""Deferred D238 entrypoint. Requires a separately reviewed and supervised admission."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
from time import monotonic, process_time


class Limit(Exception):
    """An effort stop without a mathematical negative."""


class Budget:
    def __init__(self, config, started):
        self.config = config
        self.wall_start, self.cpu_start = started
        self.primary = 0
        self.combined = 0
        self.counts = Counter()

    def poll(self):
        if process_time() - self.cpu_start >= self.config["cooperative_cpu_seconds"]:
            raise Limit("DRIVER_CPU")
        if monotonic() - self.wall_start >= self.config["cooperative_wall_seconds"]:
            raise Limit("DRIVER_WALL")

    def charge(self, phase, kind):
        self.poll()
        if self.combined >= self.config["combined_charges"]:
            raise Limit("COMBINED_CHARGES")
        if phase == "primary" and self.primary >= self.config["primary_charges"]:
            raise Limit("PRIMARY_CHARGES")
        self.combined += 1
        self.primary += int(phase == "primary")
        self.counts[f"{phase}.{kind}"] += 1

    def snapshot(self):
        return {"primary_charges": self.primary, "combined_charges": self.combined,
                "driver_cpu_seconds": process_time() - self.cpu_start,
                "driver_wall_seconds": monotonic() - self.wall_start, "counts": dict(self.counts)}


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=strict_object)


def read_bytes(path, limit):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"expected ordinary input file: {path.name}")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError(f"oversized input: {path.name}")
    return raw


def digest(raw):
    return sha256(raw).hexdigest()


def hexadecimal(text, width):
    return isinstance(text, str) and re.fullmatch(f"[0-9a-f]{{{width}}}", text) is not None


def admitted_input(root, here, args):
    if os.name != "nt" or not sys.dont_write_bytecode:
        raise ValueError("requires reviewed Windows runtime and -B")
    registration_raw = read_bytes(here / "registration.json", 65536)
    config = decode(registration_raw)
    if config["schema"] != "lcl.d238.registration.v1" or config["workers"] != 1 or config["targets"] != 1:
        raise ValueError("unexpected registration")
    if args.admission.absolute() != root / config["receipt"]:
        raise ValueError("unexpected receipt path")
    raw_receipt = read_bytes(args.admission, 65536)
    if digest(raw_receipt) != args.admission_sha256:
        raise ValueError("receipt hash mismatch")
    receipt = decode(raw_receipt)
    manifest_raw = read_bytes(here / "source_manifest.json", 65536)
    manifest = decode(manifest_raw)
    bindings = manifest["files"]
    essential = {f"research/d238_paired_closure/{file}" for file in
                 ("registration.json", "target.json", "driver.py", "primary.py", "independent.py",
                  "control_bindings.json")}
    essential.update((config["controls"], config["runtime"], "lcl/verify.py", "lcl/allocation.py",
                      "lcl/model.py", "lcl/__init__.py"))
    if manifest["schema"] != "lcl.d238.source-manifest.v1" or not essential <= set(bindings):
        raise ValueError("missing source bindings")
    for relative, expected in bindings.items():
        path = root / relative
        if path.relative_to(root).as_posix() != relative or path.resolve() != path:
            raise ValueError("source path is not canonical")
        if digest(read_bytes(path, 262144)) != expected:
            raise ValueError(f"frozen source mismatch: {relative}")
    runtime_raw = read_bytes(root / config["runtime"], 65536)
    runtime = decode(runtime_raw)
    executable = root / runtime["launcher"]
    if (Path(sys.executable) != executable or sys.version != runtime["python"]
            or digest(read_bytes(executable, 1048576)) != runtime["sha256"]["launcher"]):
        raise ValueError("live interpreter identity mismatch")
    constraints = {name: config[name] for name in
                   ("process_commit_limit_bytes", "job_commit_limit_bytes", "active_limit")}
    expected = {"schema": "lcl.d238.admission.v1", "decision": "AUTHORIZE_D238_EXECUTION",
                "run_id": config["run_id"], "d237_acceptance": config["acceptance"],
                "registration_sha256": digest(registration_raw), "manifest_sha256": digest(manifest_raw),
                "runtime_sha256": digest(runtime_raw), "memory_contract": constraints,
                "foreground_cpu_seconds": config["cpu_seconds"],
                "foreground_wall_seconds": config["wall_seconds"]}
    if any(receipt.get(k) != v for k, v in expected.items()):
        raise ValueError("invalid admission bindings")
    for name in ("preparation_checkpoint", "execution_checkout", "director_acceptance_checkpoint"):
        if not hexadecimal(receipt.get(name), 40):
            raise ValueError(f"missing admitted commit: {name}")
    for name in ("owner_authorization_sha256", "supervision_manifest_sha256"):
        if not hexadecimal(receipt.get(name), 64):
            raise ValueError(f"missing admitted identity: {name}")
    out, archive = root / config["output"], root / config["archive"]
    for path in (out, archive):
        if path.resolve() != path or path.exists() or path.is_symlink():
            raise ValueError("scientific destinations must be vacant and canonical")
    return config, receipt, out


class Evidence:
    def __init__(self, directory, config):
        self.directory = directory
        self.config = config
        self.records = 0
        self.bytes = 0

    def write(self, name, value, terminal=False):
        # Ordinary records reserve one complete terminal-record allowance.
        data = json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=True, allow_nan=False).encode("ascii") + b"\n"
        limit = self.config["record_bytes"]
        reserve = 0 if terminal else limit
        if (len(data) > limit or self.records + 1 + int(not terminal) > self.config["records"]
                or self.bytes + len(data) + reserve > self.config["total_bytes"]):
            raise Limit("EVIDENCE_LIMIT")
        path = self.directory / name
        temporary = path.with_suffix(".tmp")
        created = False
        try:
            with temporary.open("xb") as stream:
                created = True
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            # On admitted Windows, rename fails if the destination exists.
            os.rename(temporary, path)
            created = False
        finally:
            if created:
                temporary.unlink(missing_ok=True)
        self.records += 1
        self.bytes += len(data)


def recording_candidate(evidence, budget, stage, target, witness):
    from research.d238_paired_closure.independent import audit_pair

    evidence.write(f"{stage}-candidate.json", {"stage": stage, "auxiliary_labels": witness})
    budget.charge("audit", "certificate")
    result = audit_pair(target, witness)
    evidence.write(f"{stage}-audit.json", result)


def controls(root, here, config, frozen, budget):
    from research.d238_paired_closure import independent, primary

    historical = decode(read_bytes(root / config["controls"], 262144))
    scope = decode(read_bytes(here / "control_bindings.json", 32768))
    reports = {}
    r226_controls = {}
    for key, item in scope["fixed"].items():
        budget.charge("control", "fixed")
        retained = historical[key]
        if retained["profile"] != item["profile"]:
            raise ValueError(f"wrong frozen control profile: {key}")
        target = independent.reconstruct(item["profile"])
        if item["scope"] == "ordinary":
            labels = dict(retained["original"]["labels"])
            reverse = {independent.reverse_name(v): x for v, x in labels.items()}
            result = {"original": independent.audit_original(target["original"], labels, True),
                      "reversal": independent.audit_original(target["reversal"], reverse, True)}
        else:
            g = dict(retained["auxiliary"]["labels"])
            closed = item["scope"] == "paired"
            if primary.closure(target["extra"], g, len(target["original"]["edges"])) != closed:
                raise ValueError(f"closure guard control failed: {key}")
            result = independent.audit_pair(target, g, expect_closed=closed)
            if closed:
                remaining = set(sum(target["unit"], []))
                core = {v: x for v, x in g.items() if v not in remaining}
                budget.charge("control", "r226")
                completed = primary.core_consumer(target["auxiliary"], core)
                if completed is None:
                    raise ArithmeticError("R226 missed a retained fixed-core control")
                budget.charge("control", "r226_audit")
                checked = independent.audit_pair(target, completed)
                r226_controls[key] = {
                    "audit": "PASS",
                    "original": checked["original"]["graph_and_label_digest"],
                    "reversal": checked["reversal"]["graph_and_label_digest"],
                }
            elif target != frozen:
                raise ValueError("wrong frozen adverse incidence")
        for side in ("original", "reversal"):
            if result[side]["graph_and_label_digest"] != item[side]:
                raise ArithmeticError(f"retained control digest mismatch: {key} {side}")
        reports[key] = {side: result[side]["graph_and_label_digest"] for side in ("original", "reversal")}
    return {"fixed_digests": reports, "r226_completions": r226_controls,
            "documentary_controls": scope["documentary"]}


def execute(root, here, config, target, budget, evidence):
    from research.d238_paired_closure import independent, primary

    evidence.write("controls.json", controls(root, here, config, target, budget))
    if independent.reconstruct(target["original"]["profile"]) != target:
        raise ValueError("frozen target reconstruction mismatch")
    candidate = primary.search(target, budget.charge)
    if candidate is not None:
        recording_candidate(evidence, budget, "primary", target, candidate)
        return "PAIRED_POSITIVE"
    if (budget.counts["primary.parent"], budget.counts["primary.signed_key"]) != (600, 230400):
        raise ArithmeticError("primary raw exhaustion census disagrees")
    evidence.write("primary-completed.json", {"outcome": "NO_WITNESS", **budget.snapshot()})
    candidate = independent.direct_search(target, budget.charge)
    if candidate is not None:
        recording_candidate(evidence, budget, "independent", target, candidate)
        return "QUARANTINED_DISAGREEMENT"
    if (budget.counts["independent.parent"], budget.counts["independent.extra_subset"]) != (600, 31878000):
        raise ArithmeticError("independent raw exhaustion census disagrees")
    evidence.write("independent-completed.json", {"outcome": "NO_WITNESS", **budget.snapshot()})
    return "TWO_TRAVERSALS_NO_WITNESS_PENDING_REVIEW"


def main():
    started = monotonic(), process_time()
    parser = argparse.ArgumentParser()
    parser.add_argument("--admission", required=True, type=Path)
    parser.add_argument("--admission-sha256", required=True)
    args = parser.parse_args()
    root = Path.cwd().resolve()
    here = root / "research/d238_paired_closure"
    if here != Path(__file__).resolve().parent:
        raise ValueError("run from the authorized LCL root")
    config, receipt, directory = admitted_input(root, here, args)
    target = decode(read_bytes(here / "target.json", 65536))
    if (len(target["original"]["vertices"]), len(target["original"]["edges"]),
            len(target["auxiliary"]["vertices"]), len(target["auxiliary"]["edges"]),
            len(target["extra"]), [len(side) for side in target["unit"]]) != (50, 49, 25, 24, 4, [2, 15]):
        raise ValueError("wrong frozen target census")
    budget = Budget(config, started)
    budget.poll()
    directory.mkdir(exist_ok=False)
    evidence = Evidence(directory, config)
    evidence.write("session.json", {"schema": "lcl.d238.run.v1", "admission": receipt,
                                   "admission_sha256": args.admission_sha256, "registration": config,
                                   "interpreter": sys.version})
    reason = None
    try:
        status = execute(root, here, config, target, budget, evidence)
    except Limit as stop:
        status, reason = "INCOMPLETE", str(stop)
    except MemoryError:
        status, reason = "INCOMPLETE", "DRIVER_MEMORY_ERROR_CAUSE_UNESTABLISHED"
    except (ArithmeticError, ValueError, TypeError, KeyError, OSError) as fault:
        status, reason = "QUARANTINED", f"{type(fault).__name__}: {str(fault)[:512]}"
    evidence.write("terminal.json", {"status": status, "reason": reason, **budget.snapshot(),
                                    "prior_records": evidence.records, "prior_bytes": evidence.bytes},
                   terminal=True)
    return int(status not in ("PAIRED_POSITIVE", "TWO_TRAVERSALS_NO_WITNESS_PENDING_REVIEW"))


if __name__ == "__main__":
    sys.exit(main())
