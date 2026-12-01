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
OUT = ROOT/"evidence/validation/D275_MIXED_PACKETS"
PORTABLE = ROOT/".venv/d269-runtime"
PREVIOUS = ROOT/"evidence/validation/D274_JOINT_ROW_PARITY/FREEZE.json"
PACKET = ROOT/"evidence/validation/D267_EVEN_PACKETS/FREEZE_002.json"
FROZEN = OUT/"FREEZE.json"
ORIGINALS = OUT/"ORIGINALS.json"
SCHEMA = "lcl.d275.freeze.v1"
FIXED = {"events": 800_000, "input_mib": 28, "output_mib": 4,
         "cpu_seconds": 75, "wall_seconds": 95, "named_evaluations": 64}
SCIENCE = {"events": 30_000_000, "input_mib": 100, "output_mib": 50,
           "cpu_seconds": 250, "wall_seconds": 280, "named_evaluations": 512}
VARS = {"limits": [FIXED, SCIENCE], "keys_per_engine": 234, "nodes_per_engine": 2_000_000,
        "row_limit": 16, "order_limit": 72, "live_frames": 17}

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
        and not sys.flags.optimize and sys.pycache_prefix is None):
    raise ValueError("exact isolated fixed/science interpreter")
prior_raw = PREVIOUS.read_bytes()
if sha256(prior_raw).hexdigest() != "dd3969401a1e726fb0f22f35b6fffb87a2de6089c893d7a51499b3a180462957":
    raise ValueError("accepted D274 freeze identity")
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
from research.d275_mixed_packets import audit, construct as model, literals, search, targets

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
        "accepted-d274": PREVIOUS, "accepted-d267": PACKET,
        "registration": OUT/"REGISTRATION.md", "discovery": OUT/"DISCOVERY.md",
        "watchdog": HERE/"launch.ps1"}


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
            require(terminal["status"] == "PASS" and terminal["fixtures"] == 10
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


def fixtures(roster, meter, path):
    q = (2,)*8
    charge = meter.charge
    low = model.HOSTS.index("L3")
    bad = (1, 2, 2, 2, 2, 2, 2, 2)
    controls = []
    for rows, demand, mark in ((packet.P2, q, None), (packet.corner(charge), q[:low]+(4,)+q[low+1:], "L3")):
        packet.check(rows, charge, demand)
        for engine in (search.primary, search.corroborate):
            work = search.Work(100_000, charge)
            result = engine(demand, mark, work, 18)
            require(result is not None, "prespecified exact solver positive")
            packet.check(result, charge, demand)
            if mark:
                require(packet.marks(result, charge).get(0) == 3 or 0 in packet.marks(result, charge),
                        "prespecified marked solver positive")
            controls.append({"engine": engine.__name__, "mark": mark, "nodes": work.nodes})
    f, n = 9, 5
    vacant = set(range(f+2*n)) - {w+n-4 for w in range(f) if w not in {1, f-1}}
    require(1 not in vacant, "exact n5 anchor unavailable")
    controls.append(reject("short-cut", lambda: model.prior_mask(6, -1, 3, packet.palettes(6)[1]), "no uniform cut"))
    controls.append(reject("bad-parity", lambda: search.primary(bad, None, search.Work(1, charge)), "canonical parity"))
    duplicate = (packet.P2[0], *packet.P2[:-1])
    missing = packet.P2[:-2]
    controls.append(reject("duplicated-output", lambda: audit.independent_raw(duplicate, 8, dict.fromkeys(model.HOSTS, 2), {}, charge, 9),
                           "vacancy partition"))
    controls.append(reject("missing-output", lambda: audit.independent_raw(missing, 8, dict.fromkeys(model.HOSTS, 2), {}, charge, 9),
                           "vacancy partition"))
    entry = roster["fixed"][0]
    rows, base = model.dense(entry["quota"], charge)
    trace = audit.certificate(entry, rows, meter)
    seal = durable_candidate(path, "dense", trace | {"base_cost": base}, meter)
    first, second = trace["return_replacements"]
    wrong = [(first[0], first[1], first[2], 1), second]
    controls.append(reject("wrong-designation", lambda: audit.designation(trace["incoming"], wrong, trace["returned"], entry["n"]),
                           "actual inherited replacement identity"))
    for engine in (search.primary, search.corroborate):
        work = search.Work(100_000, charge)
        require(engine((3, 1)*4, "L2", work) is None and work.nodes > 0,
                "prespecified exhaustive high-crossing short-cut negative")
        controls.append({"engine": engine.__name__, "known_negative": True, "nodes": work.nodes})
    receipt = durable_candidate(path, "fixtures", {"outcomes": controls, "n5_anchor_unavailable": True}, meter)
    return {"fixtures": 10, "science_nodes": 0, "records": {"dense": seal, "fixtures": receipt}}


def science(roster, meter, path):
    cases = path/"cases"
    cases.mkdir()
    work = {name: search.Work(VARS["nodes_per_engine"], meter.charge)
            for name in ("primary", "corroboration")}
    visits = dict.fromkeys(work, 0)
    records = {}
    for entry in roster["cases"]:
        key = entry["id"]
        before = {name: tracker.nodes for name, tracker in work.items()}
        outcome = "ABSENT_CANONICAL_CUT"
        rows = None
        if entry["cuts"]:
            rows = literals.supply(key, meter.charge)
            outcome = "SYMBOLIC_SUPPLIED"
            if rows is None:
                q, mark = entry["quota"], entry["mark"]
                try:
                    visits["primary"] += 1
                    rows = search.primary(q, mark, work["primary"])
                    outcome = "SCIENTIFIC_POSITIVE"
                    if rows is None:
                        visits["corroboration"] += 1
                        answer = search.corroborate(q, mark, work["corroboration"])
                        if answer is not None:
                            meter.write(cases/f"{key}-corroboration-disagreement.json", {"rows": answer, "entry": entry})
                            raise ValueError("exact engines disagree")
                        outcome = "CANONICAL_EXHAUSTED_BOTH"
                except search.NodeCap:
                    outcome = "INCOMPLETE_NODE_CAP"
        require(all(v <= VARS["keys_per_engine"] for v in visits.values()), "engine key visit ceiling")
        nodes = {name: tracker.nodes-before[name] for name, tracker in work.items()}
        result = {"id": key, "status": outcome, "nodes": nodes}
        if rows is not None:
            raw = durable_candidate(cases, f"{key}-raw", {"rows": rows}, meter)
            result.update({"raw": raw, "certificate": audit.certificate(entry, rows, meter)})
        records[key] = durable_candidate(cases, key, result, meter)
    return {"nodes": {name: tracker.nodes for name, tracker in work.items()}, "visits": visits, "records": records}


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
            require(roster == targets.roster(), "independent frozen named roster")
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
                details = science(roster, meter, path) if mode == "science" else fixtures(roster, meter, path)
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
        meter.write(ORIGINALS, targets.roster())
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
