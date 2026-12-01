"""Frozen fixed-only D274 entry point. No search path is present."""

from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "evidence/validation/D274_JOINT_ROW_PARITY"
PRIOR = ROOT / "evidence/validation/D273_SHARED_ROW_PARITY/FREEZE.json"
REGISTRATION = OUT / "REGISTRATION.md"
if sys.flags.optimize or sys.pycache_prefix is not None:
    raise ValueError("fixed runtime requires ordinary assertions and the standard cache layout")
raw = PRIOR.read_bytes()
if sha256(raw).hexdigest() != "bd0bfdb2029b0362c9c2e62eaf4e2669c127028d86f0ed25db603b283ad8827a":
    raise ValueError("accepted predecessor fixed identity")
allowed = {ROOT / key for key in json.loads(raw)["source"] if key.endswith(".py")}
allowed.update(HERE / key for key in ("fixed.py", "targets.py", "operands.py", "audit.py"))
for path in allowed:
    if path.with_suffix(".pyc").exists() or list((path.parent/"__pycache__").glob(path.stem+".*.pyc")):
        raise ValueError(f"repository bytecode candidate before import: {path.name}")
sys.path.insert(0, str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding, native_job
from research.d265_adjacent_five.fixed import durable_candidate
from research.d269_transfer_orders.run import runtime
from research.d270_reflected_allocation.native_controls import observe
from research.d274_joint_row_parity import audit, operands, targets

require = targets.require
ORIGINALS = OUT / "ORIGINALS.json"
FROZEN = OUT / "FREEZE.json"
LIMITS = {"events": 300_000, "cpu_seconds": 30, "wall_seconds": 75,
          "input_mib": 64, "output_mib": 4, "named_evaluations": 12}
SCHEMA = "lcl.d274.fixed.v1"


def sources():
    seen = set()
    for module in tuple(sys.modules.values()):
        file = getattr(module, "__file__", None)
        if file:
            path = Path(file).resolve()
            if path.is_relative_to(ROOT) and ".venv" not in path.parts:
                seen.add(path)
    require(seen <= allowed, "actual repository module closure")
    return {p.relative_to(ROOT).as_posix(): p for p in sorted(seen)} | {
        "prior": PRIOR, "registration": REGISTRATION, "fixed-watchdog": HERE/"verify.ps1"}


def charge_hashes(meter, bindings):
    meter.input += sum(item["bytes"] for item in bindings.values())
    require(meter.input <= meter.limits["input_mib"] * 1024**2, "fixed hash read ceiling")
    meter.charge(sum(1+item["bytes"]//4096 for item in bindings.values()))


def reject(callback, reason):
    try:
        callback()
    except ValueError as error:
        require(reason in str(error), f"exact adverse rejection: {reason}")
        return reason
    raise ValueError(f"adverse control unexpectedly succeeded: {reason}")


def fixtures(entry, meter):
    counts, width = entry["counts"], entry["width"]
    rows = operands.C
    old = [targets.output("H3", i, width) for i in (1, 2)]
    require(old == [26, 25] and targets.obeys("H4", 1, old[1], width)
            and targets.obeys("H2", 2, old[0], width), "literal high-row swap")

    def invalid(field, alter, reason):
        damaged = deepcopy(entry)
        alter(damaged[field])
        return reject(lambda: audit.validate_selected(damaged, rows, meter.charge), reason)

    def shared(pins):
        return targets.selection(counts, width, (), pins)

    rejections = [
        reject(lambda: targets.selection(counts, width, (("L10", "L9", "L11", 20, 21),), ()),
               "inactive midpoint"),
        reject(lambda: shared((("L2", "H1", 14, 15), ("L4", "H3", 14, 13))), "selected input collision"),
        reject(lambda: shared((("L2", "H3", 13, 14), ("L4", "H1", 15, 14))), "selected output collision"),
        invalid("pins", lambda pins: pins[1].update(leaf=pins[0]["leaf"]), "duplicate selected identity"),
        invalid("pins", lambda pins: pins.pop(), "missing selected terminal identity"),
        invalid("pins", lambda pins: pins[0].update(new=pins[0]["w"]), "exact exchanged or retained weight"),
        invalid("donor_counts", lambda quotas: quotas.update(L3=1), "exact raw host counts"),
    ]
    return {"high_swap": [[1, 26, "H4", 25], [2, 25, "H2", 26]], "adverses": rejections}


def main():
    require(Path.cwd().resolve() == ROOT and sys.flags.isolated and sys.flags.no_site
            and sys.dont_write_bytecode and sys.version_info[:3] == (3, 13, 17),
            "exact isolated project runtime")
    meter = Meter(LIMITS)
    meter.input = len(raw)
    files = sources()
    if sys.argv[1:] == ["originals"]:
        meter.write(ORIGINALS, targets.roster())
        return
    if sys.argv[1:] == ["freeze"]:
        _, original_digest, _ = meter.read(ORIGINALS)
        source, environment = binding(files), runtime()
        for bound in (source, environment):
            charge_hashes(meter, bound)
        meter.write(FROZEN, {"schema": SCHEMA, "limits": LIMITS, "source": source,
                            "runtime": environment, "originals": original_digest})
        print(sha256(FROZEN.read_bytes()).hexdigest())
        return
    if sys.argv[1:] == ["inert"]:
        meter.write(OUT/"NATIVE-001.json", observe(True))
        return
    require(len(sys.argv) == 4 and sys.argv[1] == "verify" and re.fullmatch("[a-f0-9]{64}", sys.argv[2])
            and re.fullmatch("fixed-[0-9]{3}", sys.argv[3]), "exact fixed argument tail")
    directory = OUT / sys.argv[3]
    directory.mkdir()
    wall, cpu = perf_counter(), process_time()
    try:
        with ExitStack() as locks:
            for path in (*files.values(), FROZEN, ORIGINALS):
                native.locked_file(locks, path)
            conf, digest, _ = meter.read(FROZEN, sys.argv[2])
            require(conf["schema"] == SCHEMA and conf["limits"] == LIMITS, "exact frozen mode and ceilings")
            for key in conf["runtime"]:
                p = Path(key)
                native.locked_file(locks, p if p.is_absolute() else ROOT/".venv/d269-runtime"/p)
            source, environment = binding(files), runtime()
            for bound in (source, environment):
                charge_hashes(meter, bound)
            require(conf["source"] == source and conf["runtime"] == environment, "exact frozen source and runtime")
            roster, _, _ = meter.read(ORIGINALS, conf["originals"])
            require(roster == targets.roster() and len(roster["entries"]) == 2, "independent frozen names and pins")
            with native.Owned(native.CreateJob(None, None)) as job:
                native_job(native, job.handle)
                member = native.job_pids(job.handle)
                require(member["pids"] == [native.api("GetCurrentProcessId", native.DWORD)()],
                        "exact fixed native member")
                meter.write(directory/"admission.json", {"freeze": digest, "mode": "fixed",
                            "originals": conf["originals"], "member": member, "science_nodes": 0})
                seals = {"fixtures": durable_candidate(directory, "fixtures",
                         fixtures(roster["entries"][1], meter), meter)}
                for entry in roster["entries"]:
                    key = entry["id"]
                    certificate = audit.audit_original(entry, operands.ROWS[key], meter)
                    seals[key] = durable_candidate(directory, key, certificate, meter)
                after_source, after_runtime = binding(sources()), runtime()
                for bound in (after_source, after_runtime):
                    charge_hashes(meter, bound)
                require(after_source == source and after_runtime == environment, "after-run source/runtime custody")
                stats = native.accounting(job.handle)
                peak = native.job_info(job.handle, native.EXTENDED_LIMIT, native.ExtendedLimit)
                require(stats["active"] == stats["lifetime"] == 1
                        and 0 < peak.peak_process <= 512*1024**2 and 0 < peak.peak_job <= 512*1024**2,
                        "one native fixed lifetime and commitment")
                meter.write(directory/"receipt.json", meter.measurements() | {
                    "status": "PASS", "seals": seals, "rows": 58, "science_nodes": 0,
                    "cpu_inclusive": process_time()-cpu, "wall_inclusive": perf_counter()-wall,
                    "peak_commit_bytes": [peak.peak_process, peak.peak_job]})
    except Exception as error:
        meter.write(directory/"failure.json", meter.measurements() | {"status": "FAILED", "error": str(error)})
        raise


if __name__ == "__main__":
    main()
