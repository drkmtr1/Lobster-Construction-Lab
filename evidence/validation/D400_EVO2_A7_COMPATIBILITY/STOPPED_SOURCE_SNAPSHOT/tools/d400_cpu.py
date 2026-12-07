"""Disposable D400 controls for the installed V5 CPU scoring and scheduler."""

import argparse
from collections import Counter
from contextlib import closing
import ctypes as ct
from ctypes import wintypes as wt
import hashlib
import json
import os
from pathlib import Path
from random import Random
import shutil
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))

from d397_run import Controller
from v5_native import execute, windows_call
from v5_release import activate, inventory, sha

REPO = Path(__file__).resolve().parents[1]
APP = (Path.home() / "Projects" / "Lobster-Evidence-Collector-V5").resolve()
RUNTIME = APP / "windows-runtime" / "python.exe"
ORDERS = (12, 48, 96, 128)
JOBS = 32
CHUNK = 256
JOB_UNITS = 2048
SEED = 20261207400
GIB = 1 << 30


class MemoryStatus(ct.Structure):
    _fields_ = [("length", wt.DWORD), ("load", wt.DWORD)] + [
        (name, ct.c_uint64) for name in ("total_physical", "available_physical",
                                        "total_page", "available_page",
                                        "total_virtual", "available_virtual", "extended")]


def host_memory():
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    query = windows_call(kernel, "GlobalMemoryStatusEx", wt.BOOL, ct.POINTER(MemoryStatus))
    status = MemoryStatus(length=ct.sizeof(MemoryStatus))
    if not query(ct.byref(status)):
        raise ct.WinError(ct.get_last_error())
    return {"physical": status.total_physical, "available": status.available_physical}


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()


def record(out, value):
    with out.open("xb") as stream:
        stream.write(canonical(value) + b"\n")


def identity():
    return {
        path.name: sha(path.read_bytes()) for path in
        (Path(__file__).resolve(), REPO / "tools/v5_native.py", REPO / "tools/v5_release.py",
         REPO / "tools/d397_run.py", REPO / "lcl/verify.py")
    }


def graph(order):
    # Exactly one named path per fixed order. The graceful zigzag is a positive
    # independent control, and bounded seeded permutations exercise the scorer.
    names = [f"s:{i}" for i in range(order)]
    return {"names": names, "spine": names, "edges": list(map(list, zip(names, names[1:])))}


def candidate(order, ordinal):
    if ordinal == 0:
        return [i // 2 if i % 2 == 0 else order - 1 - i // 2 for i in range(order)]
    labels = list(range(order))
    Random(SEED * 1000 + order * 1_000_000 + ordinal).shuffle(labels)
    return labels


def step(payload, options, cursor, allowance):
    """The installed coordinator reserves this exact immutable interval first."""
    from opencl_service import score_candidates

    tree, slot = payload["graph"], payload["slot"]
    order = len(tree["names"])
    at = cursor.get("at", 0)
    if (options["namespace"] != "qa" or options["gpu"] is not False or order not in ORDERS
            or not 0 <= slot < options["fixture_jobs"] or not 0 <= at < options["fixture_job_units"]
            or not 1 <= allowance <= CHUNK):
        raise ValueError("Invalid disposable interval")
    end = min(options["fixture_job_units"], at + allowance)
    origin = slot * options["fixture_job_units"]
    maps = [dict(zip(tree["names"], candidate(order, origin + i), strict=True)) for i in range(at, end)]
    scores, backend = score_candidates(tree, maps, gpu=False)
    if backend["backend"] != "CPU" or backend["fallback"] is not None:
        raise ValueError("Unexpected CPU-only fixture backend")
    packed = b"".join(bytes(row.values()) for row in maps)
    receipt = {"slot": slot, "start": at, "end": end, "scores": list(scores),
               "candidate_sha256": hashlib.sha256(packed).hexdigest(), "worker": os.getpid()}
    return {"used": end - at, "done": end == options["fixture_job_units"],
            "cursor": {"at": end}, "records": [receipt]}


def workset(order, jobs, units):
    fixed = graph(order)
    return [{"id": f"slot-{slot:02d}", "payload": {"graph": fixed, "slot": slot, "qa_only": True},
             "limit": units} for slot in range(jobs)]


def run_child(config_file):
    if sys.stdin.buffer.readline(32) != b"contained\n":
        raise ValueError("Missing native containment handshake")
    config = json.loads(config_file.read_bytes())
    out = config_file.parent
    if not out.is_relative_to(REPO / "runs") or not out.name.startswith("d400-cpu-"):
        raise ValueError("Select a fresh disposable D400 output")
    if config["bindings"] != identity() or inventory(APP) != config["installation"]:
        raise ValueError("Stale fixture, checker, software or runtime identity")
    if APP != Path.cwd() or Path(sys.executable).resolve() != RUNTIME:
        raise ValueError("Unexpected actual V5 cwd or bundled interpreter")
    sys.path[:0] = [str(APP), str(REPO / "tools"), str(REPO)]
    activate(APP)
    import coordinator

    order, workers = config["order"], config["workers"]
    if order not in ORDERS or workers not in config["eligible_workers"] or workers > 32:
        raise ValueError("Unregistered scaling point")
    cid = config["id"]
    root = out / "fixture"
    if config["action"] == "start":
        root.mkdir(exist_ok=False)
        roster = workset(order, config["jobs"], config["units"])
        if config["roster"] != sha(canonical(roster)):
            raise ValueError("Frozen fixture roster differs")
        coordinator.create(root, dict(id=cid, seed=SEED, workers=workers, gpu=False, chunk_units=CHUNK,
                                      storage_mb=256, disk_reserve_mb=24 * 1024 + 256,
                                      memory_mb=config["limits"]["memory_bytes"] >> 20,
                                      wall_seconds=config["science_free_active_s"],
                                      fixture_jobs=config["jobs"], fixture_job_units=config["units"]),
                           roster, namespace="qa")
    else:
        before, = coordinator.summary(root, cid)["campaigns"]
        if before["status"] != "paused" or before["reason"] != "operator pause":
            raise ValueError("Only an orderly checkpoint may continue")
    record(config_file.with_suffix(".ready"), {"workspace": str(root), "campaign": cid})
    result = coordinator.run(root, cid, step="d400_cpu:step", namespace="qa")
    record(config_file.with_suffix(".result.json"), result)


def checked(original, labels):
    sys.path.insert(0, str(REPO))
    from lcl.verify import verify_certificate, verify_graph

    literal = {"vertices": original["names"], "spine": original["spine"], "edges": original["edges"]}
    g = verify_graph(literal)
    if not g["valid"]:
        raise AssertionError(g)
    return verify_certificate(literal, dict(zip(original["names"], labels, strict=True)),
                              expected_graph_digest=g["graph_digest"])


def audit(config, root, *, complete):
    # Deliberately read only the freshly created simulator workspace.
    import sqlite3

    path = root / "v5.sqlite3"
    outputs = {}
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as con:
        con.execute("PRAGMA query_only=ON")
        cid = config["id"]
        jobs = con.execute("SELECT id,spent,cap,status FROM jobs WHERE campaign=? ORDER BY ordinal", (cid,)).fetchall()
        charges = dict((seq, (job, state, reserved, used)) for seq, job, state, reserved, used in
                       con.execute("SELECT seq,job,state,reserved,used FROM charges WHERE campaign=?", (cid,)))
        framed = set()
        for job, attempt, raw in con.execute("SELECT job,attempt,body FROM records WHERE campaign=? ORDER BY seq", (cid,)):
            r = json.loads(raw)
            lo, hi, scores = r["start"], r["end"], r["scores"]
            if (attempt in framed or charges[attempt] != (job, "committed", hi-lo, hi-lo)
                    or not 0 <= lo < hi <= config["units"] or not hi - lo <= CHUNK
                    or len(scores) != hi-lo or job != f"slot-{r['slot']:02d}"
                    or any(type(d) is not int or not 0 <= d < config["order"] for d in scores)):
                raise ValueError("Invalid, duplicated or detached disposable lease")
            outputs.setdefault(job, []).append(r)
            framed.add(attempt)
        if any(state not in ("committed", "reserved", "uncertain") or not 0 <= used <= reserved <= CHUNK
               for _, state, reserved, used in charges.values()):
            raise ValueError("Unknown or oversized native lease")
        committed = {k for k, v in charges.items() if v[1] == "committed"}
        if framed != committed or len(jobs) != config["jobs"]:
            raise ValueError("Incomplete authoritative fixture accounting")
    h = hashlib.sha256()
    worker_rows = Counter()
    scope = {}
    original = graph(config["order"])
    ij = {u:i for i,u in enumerate(original["names"])}
    e = [(ij[u],ij[v]) for u,v in original["edges"]]
    sample = 0
    for job, spent, cap, status in jobs:
        at = 0
        for row in sorted(outputs.get(job, []), key=lambda x:x["start"]):
            if at != row["start"]:
                raise ValueError("Overlapping or discontinuous committed work")
            origin = row["slot"] * cap
            for offset in (0,len(row["scores"])-1):
                vals = candidate(config["order"], origin + at + offset)
                literal = config["order"] - 1 - len({abs(vals[a]-vals[b]) for a,b in e})
                if literal != row["scores"][offset]:
                    raise ValueError("Independent physical score rejection")
                sample += 1
            h.update(canonical({k:v for k,v in row.items() if k != "worker"}))
            worker_rows[row["worker"]] += row["end"] - row["start"]
            at = row["end"]
        if complete and (at != spent or spent != cap or status != "done"):
            raise ValueError("Missing completed fixture interval")
        scope[job] = at
    positive = candidate(config["order"], 0)
    adverse = positive.copy()
    adverse[0], adverse[1] = positive[1], positive[0]
    if not checked(original, positive)["valid"] or checked(original, adverse)["valid"]:
        raise ValueError("Unchanged original-target checker positive/adverse rejection")
    return {"ordered_score_and_identity_sha256": h.hexdigest(), "units_by_worker": dict(worker_rows),
            "scope": scope, "sampled_exact_scores": sample, "charge_states": dict(Counter(v[1] for v in charges.values())),
            "all_charges": len(charges), "complete": complete}


def launch(out, args):
    out.mkdir(exist_ok=False)
    host = host_memory()
    if shutil.disk_usage(out).free < 25*GIB or host["available"] < 10*GIB:
        raise ValueError("Unavailable physical memory or disk headroom")
    eligible = sorted({n for n in (1, 4, 8, 16, min(os.cpu_count() or 1, 32)) if n <= (os.cpu_count() or 1)})
    limits = dict(processes=args.workers+3,
                  memory_bytes=min(4*GIB, host["physical"]*85//100, host["available"]-8*GIB),
                  cpu_ms=180_000, wall_ms=180_000, read_stop_bytes=1536<<20,
                  write_stop_bytes=512<<20, log_stop_bytes=4<<20)
    frozen = dict(id=out.name, order=args.order, workers=args.workers, eligible_workers=eligible, action="start",
                  jobs=JOBS, units=JOB_UNITS, roster=sha(canonical(workset(args.order,JOBS,JOB_UNITS))),
                  installation=inventory(APP), bindings=identity(), limits=limits, science_free_active_s=170)
    control = out / "launch.json"
    record(control, frozen)
    result = guarded_call(control, frozen)
    if result["native"]["exit_code"] or result["native"]["stop"] or not result["scheduler"] or result["scheduler"]["status"] != "complete":
        raise RuntimeError(f"Disposable CPU fixture incomplete: {result['native']}, {result.get('scheduler')}")
    begin = Controller()
    before = begin.sample()
    after = audit(frozen, out / "fixture", complete=True)
    result["audit"] = after
    result["audit_support"] = {k:v-before[k] for k,v in begin.sample().items()}
    record(out / "receipt.json", result)
    return result


def guarded_call(control, frozen, extra_stop=None, *, child_script=None):
    controller = Controller()
    before = controller.sample()
    lowest = host_memory()["available"]
    peak_active = 0

    def observe(sample):
        nonlocal peak_active
        peak_active = max(peak_active, sample["active_processes"])

    def stop():
        nonlocal lowest
        lowest = min(lowest, host_memory()["available"])
        if lowest < 8*GIB or shutil.disk_usage(control.parent).free < 24*GIB:
            return "available physical memory or storage floor"
        return extra_stop() if extra_stop else None

    entry = Path(__file__).resolve() if child_script is None else child_script
    receipt = execute([str(RUNTIME), "-I", "-B", str(entry), "child", str(control)],
                      frozen["limits"], control.with_suffix(".stdout"), control.with_suffix(".stderr"),
                      cwd=str(APP), env=dict(os.environ, PYTHONNOUSERSITE="1"), observe=observe, stop=stop,
                      poll_seconds=.02)
    native = dict(receipt, initial_limits=frozen["limits"], peak_active_processes=peak_active,
                  minimum_available_host_bytes=lowest)
    result_path = control.with_suffix(".result.json")
    result = dict(native=native, controller={k:v-before[k] for k,v in controller.sample().items()},
                  scheduler=json.loads(result_path.read_bytes()) if result_path.exists() else None)
    record(control.with_suffix(".native.json"), result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    child = sub.add_parser("child")
    child.add_argument("config", type=Path)
    bench = sub.add_parser("scale")
    bench.add_argument("order", type=int, choices=ORDERS)
    bench.add_argument("workers", type=int)
    bench.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.action == "child":
        run_child(args.config.resolve(strict=True))
    else:
        out = args.output.resolve()
        if not out.is_relative_to(REPO / "runs") or not out.name.startswith("d400-cpu-"):
            raise ValueError("Choose an exclusive fixture directory under runs")
        result = launch(out, args)
        n = result["native"]
        scheduler = result["scheduler"]["metrics"]
        print(json.dumps(dict(order=args.order, workers=args.workers, units=JOBS*JOB_UNITS,
                              measured_job=n["measured"], native_wall_ms=n["wall_ms"],
                              peak_pending=scheduler["peak_active"],
                              worker_cpu_seconds=scheduler["worker_cpu_seconds"],
                              sha256=result["audit"]["ordered_score_and_identity_sha256"],
                              path=str(out.relative_to(REPO))),sort_keys=True))


if __name__ == "__main__":
    # The embedded runtime omits the script directory unless pinned explicitly.
    sys.dont_write_bytecode = True
    main()
