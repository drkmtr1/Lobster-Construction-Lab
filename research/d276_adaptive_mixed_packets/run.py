"""One fresh native worker, source-bound fixed qualification and bounded slice."""

from contextlib import ExitStack
from hashlib import sha256
import json
from os import getpid
from pathlib import Path
import re
import sys
from time import sleep

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
EVIDENCE = ROOT/"evidence/validation/D276_ADAPTIVE_MIXED_PACKETS"
OUT = EVIDENCE/"repair-001"
PORTABLE = ROOT/".venv/d269-runtime"
PREVIOUS = ROOT/"evidence/validation/D275_MIXED_PACKETS/FREEZE.json"
PACKET = ROOT/"evidence/validation/D267_EVEN_PACKETS/FREEZE_002.json"
FROZEN = OUT/"FREEZE.json"
ORIGINALS = OUT/"ORIGINALS.json"
SCHEMA = "lcl.d276.freeze.v1"
FIXED = {"events": 1_150_000, "input_mib": 30, "output_mib": 6,
         "cpu_seconds": 75, "wall_seconds": 95, "named_evaluations": 64}
SCIENCE = {"events": 157_000_000, "input_mib": 200, "output_mib": 100,
           "cpu_seconds": 680, "wall_seconds": 700, "named_evaluations": 512}
VARS = {"limits": [FIXED, SCIENCE], "keys_per_engine": 6630, "nodes_per_engine": 4_000_000,
        "placement_caps": [250_000,500_000],
        "row_limit": 28, "order_limit": 78, "live_frames": 29}

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
        and not sys.flags.optimize and sys.pycache_prefix is None):
    raise ValueError("exact isolated fixed/science interpreter")
prior_raw = PREVIOUS.read_bytes()
if sha256(prior_raw).hexdigest() != "a914b73ab6858b91e06fb52ce2cb50818fbeca4afbd87a816dbdac67038efce3":
    raise ValueError("accepted D275 freeze identity")
packet_raw = PACKET.read_bytes()
allowed = {ROOT/key for key in (json.loads(prior_raw)["source"] | json.loads(packet_raw)["sources"])
           if key.endswith(".py")} | set(HERE.glob("*.py"))
for file in allowed:
    if file.with_suffix(".pyc").exists() or list((file.parent/"__pycache__").glob(file.stem+".*.pyc")):
        raise ValueError(f"repository bytecode candidate before imports: {file.name}")
sys.path.insert(0, str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding, native_job
from research.d265_adjacent_five.fixed import durable_candidate, reject
from research.d269_transfer_orders.run import runtime
from research.d275_mixed_packets import audit, construct as model, targets
from research.d276_adaptive_mixed_packets import catalog, crosswalk, search, coverage, late

packet, require = model.packet, model.require


def sources():
    closure = set()
    for module in tuple(sys.modules.values()):
        name = getattr(module, "__file__", None)
        if name:
            p = Path(name).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                closure.add(p)
    require(closure <= allowed, f"unbound current source: {sorted(closure-allowed)}")
    return {p.relative_to(ROOT).as_posix(): p for p in sorted(closure)} | {
        "accepted-d275": PREVIOUS, "accepted-d267": PACKET,
        "registration": EVIDENCE/"REGISTRATION.md", "discovery": EVIDENCE/"DISCOVERY.md",
        "scope-correction": EVIDENCE/"RELEASE_SCOPE.md",
        "watchdog": HERE/"launch.ps1", "constructive": EVIDENCE/"CROSSWALK.json",
        "four-mark": EVIDENCE/"CROSSWALK_ADDENDUM.json", "four-mark-mixed": EVIDENCE/"CROSSWALK_B.json",
        "four-mark-six-even": EVIDENCE/"CROSSWALK_D.json", "late": EVIDENCE/"CROSSWALK_D_LATE.json"}


def bound(meter):
    source, environment = binding(sources()), runtime()
    read = sum(row["bytes"] for group in (source, environment) for row in group.values())
    meter.input += read
    require(meter.input <= meter.limits["input_mib"]*1024**2, "measured binding read ceiling")
    meter.charge(1+read//4096)
    return source, environment


def startup_meter(limits):
    meter = Meter(limits)
    meter.input = len(prior_raw)+len(packet_raw)
    meter.charge(1+meter.input//4096)
    return meter


def expected_qualification(digest, meter):
    result = {}
    for name, mode in (("fixed-001", "fixed"), ("stale-001", "stale"), ("interrupted-001", "interrupted")):
        folder = OUT/name
        item, sha, _ = meter.read(folder/"archive.json")
        require(item["mode"] == mode and item["freeze"] == digest and item["status"] == "PASS",
                "observed same-package lifecycle")
        if mode == "fixed":
            terminal, _, _ = meter.read(folder/"receipt.json", item["receipt"])
            require(terminal["status"] == "PASS" and terminal["fixtures"] == 6
                    and terminal["science_nodes"] == 0, "prescribed fixed gate")
            for name, seal in terminal["records"].items():
                _, _, size = meter.read(folder/f"{name}.json", seal["sha256"])
                require(size == seal["bytes"], "completed fixed archive readback")
        elif mode == "stale":
            require(not (folder/"admission.json").exists(), "stale filed no admission")
        else:
            raw, _, _ = meter.read(folder/"unsealed.json", item["candidate"])
            require(raw == {"state": "raw-only", "promoted": False} and not (folder/"receipt.json").exists(),
                    "interruption preserved candidate without acceptance")
        result[name] = sha
    return result


def run(mode, digest, identity):
    require(re.fullmatch(r"(fixed|stale|interrupted|science)-[0-9]{3}", identity)
            and mode in {"fixed", "stale", "interrupted", "science"} and identity.startswith(mode+"-"),
            "exact fresh phase identity")
    meter = startup_meter(SCIENCE if mode == "science" else FIXED)
    path = OUT/identity
    path.mkdir()
    try:
        with ExitStack() as stack:
            for file in (*sources().values(), FROZEN, ORIGINALS):
                native.locked_file(stack, file)
            conf, _, _ = meter.read(FROZEN, digest)
            for key in conf["runtime"]:
                p = Path(key)
                native.locked_file(stack, p if p.is_absolute() else PORTABLE/p)
            source, env = bound(meter)
            require(conf["schema"] == SCHEMA and conf["source"] == source
                    and conf["runtime"] == env and conf["config"] == VARS, "exact phase binding")
            roster, _, _ = meter.read(ORIGINALS, conf["originals"])
            require(roster["schema"] == "lcl.d276.originals.v1" and len(roster["graphs"]) == 6630 and len(roster["physical"]) == 217, "independent frozen named roster")
            if mode == "science":
                qualification, _, _ = meter.read(OUT/"QUALIFIED.json")
                require(qualification == expected_qualification(digest, meter), "actual executed readiness")
            require(mode != "stale", "stale control cannot admit")
            with native.Owned(native.CreateJob(None, None)) as job:
                native_job(native, job.handle)
                membership = native.job_pids(job.handle)
                require(membership == {"reported_assigned": 1, "pids": [getpid()]}, "exact actual worker member")
                meter.write(path/"admission.json", {"freeze": digest, "mode": mode, "pid": getpid(),
                            "member": membership, "originals": conf["originals"]})
                if mode == "interrupted":
                    meter.write(path/"unsealed.json", {"state": "raw-only", "promoted": False})
                    sleep(12)
                    raise ValueError("interrupt gate wait expired")
                details = coverage.science(roster, meter, path) if mode == "science" else coverage.repair_fixtures(roster, meter, path)
                require(bound(meter) == (source, env), "exact post-run source/runtime custody")
                stats = native.accounting(job.handle)
                peak = native.job_info(job.handle, native.EXTENDED_LIMIT, native.ExtendedLimit)
                require(stats["active"] == stats["lifetime"] == 1 and native.job_pids(job.handle) == membership
                        and 0 < peak.peak_process <= 512*1024**2 and 0 < peak.peak_job <= 512*1024**2,
                        "actual one-worker native peak commitment")
                meter.write(path/"receipt.json", meter.measurements() | details | {
                    "status": "PASS", "commit_bytes": [peak.peak_process, peak.peak_job], "freeze": digest})
    except Exception as error:
        meter.write(path/"failure.json", meter.measurements() | {"status": "FAILED", "error": str(error)})
        raise


def main():
    require(Path.cwd().resolve() == ROOT, "bound working tree")
    args = sys.argv[1:]
    if args == ["freeze"]:
        meter = startup_meter(FIXED)
        meter.write(ORIGINALS, catalog.freeze(meter.charge))
        _, digest, _ = meter.read(ORIGINALS)
        source, env = bound(meter)
        meter.write(FROZEN, {"schema": SCHEMA, "originals": digest, "source": source, "runtime": env, "config": VARS})
        print(sha256(FROZEN.read_bytes()).hexdigest())
    elif len(args) == 2 and args[0] == "qualify":
        meter = startup_meter(FIXED)
        meter.write(OUT/"QUALIFIED.json", expected_qualification(args[1], meter))
    else:
        require(len(args) == 3 and re.fullmatch("[a-f0-9]{64}", args[1]), "exact invocation shape")
        run(*args)


if __name__ == "__main__":
    main()
