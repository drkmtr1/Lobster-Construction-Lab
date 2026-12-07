"""LCL preparation, bounded execution and evidence custody for installed V5."""

import argparse
from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time

from v5_native import execute
from v5_release import inventory, sha


REPO = Path(__file__).resolve().parents[1]
APP = Path.home() / "Projects" / "Lobster-Evidence-Collector-V5"
PRODUCTION = Path.home() / "Projects" / "Lobster-Evidence-Data-v5"
ADAPTER = ("lcl_v5.py", "v5_native.py", "v5_bridge.py", "v5_release.py", "v5_evidence.py", "v5_d396.py",
           "v5_d399.py", "d397_run.py", "d397_worker.py")
STAGES = {"sources", "source_only", "starts", "repair", "direct", "lifts", "screens", "fixed", "free", "count"}
SUPPORT = dict(memory_bytes=1 << 30, processes=4, cpu_ms=45_000, wall_ms=90_000,
               read_stop_bytes=256 << 20, write_stop_bytes=128 << 20, log_stop_bytes=16 << 20)
QA = dict(memory_bytes=1 << 30, processes=4, cpu_ms=45_000, wall_ms=75_000,
          read_stop_bytes=256 << 20, write_stop_bytes=128 << 20, log_stop_bytes=16 << 20)
QA_TOTAL = dict(cpu_ms=90_000, wall_ms=150_000, read_bytes=512 << 20, write_bytes=256 << 20)
LEGACY = re.compile(r"^(?:v[1-4]|lobster[-_ ]evidence[-_ ](?:data|collector)"
                    r"(?:[-_ ]evo[-_ ]?2)?(?:[-_ ]v?[1-4])?)$", re.IGNORECASE)


def input_path(path):
    path = path.expanduser().absolute()
    if any(LEGACY.fullmatch(part) for part in path.parts):
        raise ValueError("Historical collector paths are excluded")
    resolved = path.resolve()
    if any(LEGACY.fullmatch(part) for part in resolved.parts):
        raise ValueError("Historical collector paths are excluded")
    return resolved


def json_bytes(data):
    return (json.dumps(data, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode()


def write_new(path, data):
    with path.open("xb") as f:
        f.write(json_bytes(data))
        f.flush()
        os.fsync(f.fileno())


def read_json(path):
    path = input_path(path)
    if not path.is_file() or path.stat().st_size > 16 << 20:
        raise ValueError(f"Missing or oversized JSON input {path}")
    return json.loads(path.read_bytes())


def adapter():
    return {name: sha((REPO / "tools" / name).read_bytes()) for name in ADAPTER}


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(REPO), *args],
                                   text=True, timeout=30).strip()


def packet_options(packet):
    body = read_json(packet)
    if not isinstance(body.get("v5"), dict) or set(body["v5"]) != {"config"}:
        raise ValueError("The packet needs an explicit v5.config mapping with exact stage budgets")
    options = body["v5"]["config"]
    if (not isinstance(options, dict) or not isinstance(options.get("budget"), dict)
            or set(options["budget"]) != STAGES or type(options.get("seed")) is not int):
        raise ValueError("Packet V5 configuration needs all stage budgets and an exact integer seed")
    return options


def invoke(app, action, args, folder, *, limits=SUPPORT, stop=None, observe=None):
    if os.name != "nt":
        raise ValueError("This adapter is qualified only for its native Windows Job path")
    if shutil.disk_usage(folder.parent).free < 24 << 30:
        raise ValueError("Less than 24 GiB of free local storage")
    folder.mkdir(exist_ok=False)
    path = REPO / "tools" / "v5_bridge.py"
    command = [str(app / "windows-runtime" / "python.exe"), "-I", "-B", "-X",
               f"pycache_prefix={folder / 'pycache'}", str(path), str(app), action, *map(str, args)]
    env = os.environ.copy()
    env.pop("LEC5_QA_WATCH", None)
    env.update(TEMP=str(folder), TMP=str(folder))
    result = execute(command, limits, folder / "stdout.txt", folder / "stderr.txt",
                     cwd=app, env=env, stop=stop, observe=observe,
                     poll_seconds=0.005 if action == "d399-run" else 0.025)
    write_new(folder / "native.json", dict(result, limits=limits))
    if result["stop"] or result["exit_code"] not in (0, 1):
        return result, None
    out = folder / "stdout.txt"
    if out.stat().st_size >= limits["log_stop_bytes"]:
        return result, None
    try:
        return result, read_json(out)
    except (ValueError, UnicodeError):
        return result, None


def require_result(result):
    native, value = result
    if native["exit_code"] != 0 or native["stop"] or value is None:
        raise RuntimeError("Contained V5 call failed. See its native receipt and raw logs.")
    return value


def prepare(app, out, config, *, named=None, packet=None, qa=False):
    """Create a DRAFT or QA control directory. This function never opens a database."""
    out = input_path(out)
    if not out.is_relative_to((REPO / "runs").resolve()) or out == REPO / "runs":
        raise ValueError("Choose a new control directory under ignored LCL runs/")
    if qa and packet:
        raise ValueError("QA never uses an issued science packet")
    options = read_json(config)
    if packet is not None and options != packet_options(packet):
        raise ValueError("V5 configuration differs from the packet's explicit configuration")
    if not isinstance(options, dict) or not isinstance(options.get("budget"), dict) or set(options["budget"]) != STAGES:
        raise ValueError("Specify all ten stage ceilings explicitly. V5 defaults activate omitted stages.")
    if "data_namespace" in options and options["data_namespace"] != ("qa" if qa else "production"):
        raise ValueError("Config namespace mismatch")
    options["data_namespace"] = "qa" if qa else "production"
    options.setdefault("seed", secrets.randbits(63))
    if qa and (options.get("gpu") is not False or options.get("workers") != 1
               or type(options.get("wall_seconds")) is not int or options["wall_seconds"] > 70
               or type(options.get("max_originals")) is not int or options["max_originals"] > 8
               or any(type(n) is not int or n > 16 for n in options.get("orders", [128]))
               or any(type(n) is not int or n > 4096 for n in options["budget"].values())):
        raise ValueError("Use small fixed CPU QA fixtures. Native device qualification is separate.")
    software = inventory(app)
    graph_list = read_json(named) if named else None
    packet_binding = {"sha256": sha(input_path(packet).read_bytes()), "name": packet.name} if packet else None
    out.mkdir(parents=True, exist_ok=False)
    write_new(out / "CONFIG.json", options)
    args = [out / "CONFIG.json"]
    if named:
        write_new(out / "NAMED.json", graph_list)
        args.append(out / "NAMED.json")
    prepared = require_result(invoke(app, "prepare", args, out / "preview"))
    write_new(out / "FROZEN.json", prepared)
    record = {"schema": 1, "scope": "disposable-engineering" if qa else "DRAFT",
              "checkpoint": git("rev-parse", "HEAD"), "original_config_sha256": sha(config.read_bytes()),
              "packet": packet_binding, "config_sha256": sha((out / "CONFIG.json").read_bytes()),
              "named_sha256": sha((out / "NAMED.json").read_bytes()) if named else None,
              "frozen_sha256": sha((out / "FROZEN.json").read_bytes()), "app": str(app),
              "release": software, "adapter": adapter(), "campaign": secrets.token_hex(16)}
    write_new(out / "PLAN.json", record)
    return {"scope": record["scope"], "plan_sha256": sha((out / "PLAN.json").read_bytes()),
            "frozen_sha256": record["frozen_sha256"], "roster": prepared["manifest"]["roster"],
            "generation": prepared["manifest"]["generation"], "seed": options["seed"]}


def load_plan(app, out):
    if not out.is_relative_to((REPO / "runs").resolve()):
        raise ValueError("Control directory must be under ignored LCL runs/")
    plan = read_json(out / "PLAN.json")
    if plan["app"] != str(app) or plan["adapter"] != adapter() or plan["release"] != inventory(app):
        raise ValueError("Runtime or adapter differs from the frozen preparation")
    for label, filename in (("frozen_sha256", "FROZEN.json"), ("config_sha256", "CONFIG.json"),
                            ("named_sha256", "NAMED.json")):
        if plan[label] is not None and sha((out / filename).read_bytes()) != plan[label]:
            raise ValueError(f"Frozen {filename} changed")
    return plan


def require_release(out, plan, release, packet):
    """Consume existing admission and authority records. Their substantive review stays with LCL."""
    if plan["scope"] == "disposable-engineering":
        if release or packet:
            raise ValueError("QA cannot consume a science release")
        return None
    if release is None or packet is None or plan["packet"] is None:
        raise ValueError("DRAFT. An issued packet and a separate executed LCL release are required")
    r = read_json(release)
    if (r.get("schema") != 1 or r.get("disposition") != "RELEASED"
            or r.get("plan_sha256") != sha((out / "PLAN.json").read_bytes())
            or r.get("packet_sha256") != sha(input_path(packet).read_bytes())
            or r["packet_sha256"] != plan["packet"]["sha256"]
            or r.get("checkpoint") != git("rev-parse", "HEAD")
            or r["checkpoint"] != plan["checkpoint"]
            or git("status", "--porcelain", "--", "STATE.md", "AGENTS.md", "docs") != ""):
        raise ValueError("Missing or stale packet, release, or checkout binding")
    if r.get("state_blob") != git("rev-parse", "HEAD:STATE.md"):
        raise ValueError("Current STATE differs from release")
    files = set()
    for role in ("authority", "admission", "mathematics", "readiness", "io_headroom"):
        ref = r["bindings"][role]
        source = input_path(REPO / ref["path"])
        if source in files or not source.is_relative_to(REPO) or sha(source.read_bytes()) != ref["sha256"]:
            raise ValueError(f"Missing or changed {role} record")
        files.add(source)
    effective = read_json(out / "FROZEN.json")["manifest"]
    if (effective["gpu"] or effective["workers"] != 1
            or r.get("campaign_mode") not in ("Discovery", "Development", "Certification")
            or type(r.get("max_launches")) is not int or not 1 <= r["max_launches"] <= 1000
            or r.get("recovery") != "orderly-checkpoints-only"):
        raise ValueError("This controlled path needs one CPU worker and orderly checkpoint authority")
    numeric = (*SUPPORT, "read_bytes", "write_bytes", "storage_bytes", "retained_bytes",
               "read_headroom_bytes", "write_headroom_bytes")
    if any(type(r["limits"].get(k)) is not int or r["limits"][k] <= 0 for k in numeric):
        raise ValueError("Release needs exact positive native resource limits")
    if (r["limits"]["processes"] != 4 or r["limits"]["memory_bytes"] > 1 << 30
            or r["limits"]["wall_ms"] > effective["wall_seconds"] * 1000 + 10_000
            or effective["storage_mb"] << 20 > r["limits"]["storage_bytes"]
            or effective["disk_reserve_mb"] < 24 << 10
            or r["limits"]["read_stop_bytes"] + r["limits"]["read_headroom_bytes"] > r["limits"]["read_bytes"]
            or r["limits"]["write_stop_bytes"] + r["limits"]["write_headroom_bytes"] > r["limits"]["write_bytes"]):
        raise ValueError("Release lacks a supported native envelope and I/O closeout headroom")
    definition = read_json(packet)
    if definition.get("task_id") == "D396":
        issued = definition["limits"]
        guard = issued["guard"]
        for key in ("cpu_ms", "wall_ms", "read_bytes", "write_bytes", "memory_bytes", "storage_bytes",
                    "retained_bytes", "log_bytes", "processes"):
            if type(r["limits"].get(key)) is not int or not 0 < r["limits"][key] <= issued[key]:
                raise ValueError(f"D396 release exceeds or omits {key}")
        if any(r["limits"][k] > v for k,v in guard.items()) or r["max_launches"] > issued["launches_per_allocation"]:
            raise ValueError("D396 release exceeds an issued guard")
        if r.get("execution_path") != "d396-guarded-lease":
            raise ValueError("D396 requires the independently qualified one-lease path")
    if definition.get("task_id") == "D399":
        from v5_d399 import BUDGETS
        kind = definition["investigation"]
        issued = definition["limits"]
        guard = issued["guard"]
        for key in ("cpu_ceiling_ms", "wall_ceiling_ms", "read_bytes", "write_bytes",
                    "memory_bytes", "storage_bytes", "retained_bytes", "log_bytes", "processes"):
            if type(r["limits"].get(key)) is not int or not 0 < r["limits"][key] <= issued[key]:
                raise ValueError(f"D399 release exceeds or omits {key}")
        if (any(r["limits"][k] > v for k,v in guard.items()) or
                r["max_launches"] > 3 or r.get("execution_path") != "d399-guarded-lease" or
                r.get("investigation") != kind or kind not in BUDGETS or
                {k:v for k,v in effective["budget"].items() if v} != BUDGETS[kind] or
                type(r.get("baseline_storage_bytes")) is not int or r["baseline_storage_bytes"] < 0):
            raise ValueError("D399 envelope differs from its scoped release")
        if kind != "A":
            for ref in (r.get("previous_audit"), r.get("previous_archive")):
                source = input_path(REPO / ref["path"])
                if not source.is_relative_to(REPO) or sha(source.read_bytes()) != ref["sha256"]:
                    raise ValueError("Preceding investigation custody changed")
    return r


def workspace(plan, out):
    return out / "workspace" if plan["scope"] == "disposable-engineering" else PRODUCTION.resolve()


@contextmanager
def sole_dispatch(out):
    import msvcrt

    with (out / ".dispatch.lock").open("a+b") as f:
        if f.tell() == 0:
            f.write(b"0")
            f.flush()
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def register(app, out, plan, release, packet):
    r = require_release(out, plan, release, packet)
    root = workspace(plan, out)
    with sole_dispatch(out):
        if (out / "REGISTERED.json").exists():
            raise ValueError("Registration already exists")
        ns = "qa" if r is None else "production"
        if r is not None and r.get("execution_path") == "d399-guarded-lease":
            from v5_d399 import footprint
            if footprint(root) != r["baseline_storage_bytes"]:
                raise ValueError("D399 pre-registration workspace footprint changed")
        result = require_result(invoke(app, "register", [root, out / "FROZEN.json", ns, plan["campaign"]],
                                       out / "registration"))
        if result["campaign"] != plan["campaign"]:
            raise RuntimeError("Registration changed the campaign identifier")
        check_database(root, plan, out)
        write_new(out / "REGISTERED.json", dict(result, release_sha256=sha(release.read_bytes()) if r else None))
        return result


def database(root):
    path = root / "v5.sqlite3"
    if path.is_symlink() or not path.is_file():
        raise ValueError("V5 database is missing or redirected")
    con = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=5)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA query_only=ON")
        con.execute("BEGIN")
        if con.execute("PRAGMA application_id").fetchone()[0] != 0x4C435635:
            raise ValueError("Selected database is not a V5 workspace")
    except BaseException:
        con.close()
        raise
    return con


def check_database(root, plan, out):
    frozen = read_json(out / "FROZEN.json")
    cid = plan["campaign"]
    with closing(database(root)) as con:
        row = con.execute("SELECT * FROM campaigns WHERE id=?", (cid,)).fetchone()
        jobs = list(con.execute("SELECT id,payload,cap FROM jobs WHERE campaign=? ORDER BY ordinal", (cid,)))
        compared = len(jobs) == len(frozen["jobs"]) and all(
            (x["id"], json.loads(x["payload"]), x["cap"]) == (y["id"], y["payload"], y["limit"])
            for x, y in zip(jobs, frozen["jobs"])
        )
        if row is None or not compared:
            raise ValueError("Stored job roster, order, payload or limit differs from the frozen plan")
        manifest = json.loads(row["manifest"])
        if any(manifest.get(k) != v for k, v in frozen["manifest"].items()):
            raise ValueError("Stored V5 manifest differs from the frozen plan")
        charges = dict(con.execute("SELECT state,COUNT(*) FROM charges WHERE campaign=? GROUP BY state", (cid,)))
        facts = dict(row)
        facts.pop("manifest")
        retained = con.execute("SELECT COALESCE(SUM(length(CAST(body AS BLOB))),0) FROM records WHERE campaign=?",
                               (cid,)).fetchone()[0]
        return dict(facts, charges=charges, retained_record_bytes=retained)


def actual_charge(native, controller=None):
    a = native["measured"]
    controller = controller or {"cpu_100ns":0, "read_bytes":0, "write_bytes":0}
    return {"cpu_ms": (a["user_100ns"] + a["kernel_100ns"] + controller["cpu_100ns"] + 9999) // 10_000,
            "wall_ms": native["wall_ms"], "read_bytes": a["read_bytes"] + controller["read_bytes"],
            "write_bytes": a["write_bytes"] + controller["write_bytes"]}


def dispatch(app, out, plan, *, resume, release=None, packet=None, stop=None):
    r = require_release(out, plan, release, packet)
    d399 = r is not None and r.get("execution_path") == "d399-guarded-lease"
    registration = read_json(out / "REGISTERED.json")
    if registration["release_sha256"] != (sha(release.read_bytes()) if r else None):
        raise ValueError("Registered release identity changed")
    root = workspace(plan, out)
    with sole_dispatch(out):
        metering = None
        if d399:
            from d397_run import Controller
            metering = Controller()
            begin = metering.sample()
        before = check_database(root, plan, out)
        if resume:
            if (before["status"] != "paused" or before["reason"] != "operator pause"
                    or any(x in before["charges"] for x in ("reserved", "uncertain"))):
                raise ValueError("Only a drained, reconciled orderly pause can resume through this command")
        elif before["status"] != "ready":
            raise ValueError("Start requires a ready frozen campaign")
        limits = dict(r["limits"] if r else QA)
        prior = sorted(out.glob("launch-*.json"))
        if len(prior) >= (r["max_launches"] if r else 3):
            raise ValueError("No launches left in the authorized envelope")
        total = r["limits"] if r else QA_TOTAL
        spent = {key: 0 for key in QA_TOTAL}
        disposition = None
        for ledger in prior:
            old = read_json(out / ledger.stem / "native.json")
            disposition = read_json(out / ledger.stem / "DISPOSITION.json")
            old_public = {k: v for k, v in old.items() if k != "limits"}
            if (old["stop"] or old["measured"]["active_processes"] or disposition["status"] != "PAUSED"
                    or disposition["native"] != old_public):
                raise ValueError("An earlier launch needs recovery disposition")
            for k, amount in (disposition["account_charge"] if d399 else actual_charge(old)).items():
                spent[k] += amount
        if disposition is not None and disposition["after"] != before:
            raise ValueError("The stored checkpoint changed since the last drained launch")
        for key, used in spent.items():
            guard = key if key in ("cpu_ms", "wall_ms") else key.replace("_bytes", "_stop_bytes")
            reserved = total[key] - (r["limits"][key] - r["limits"][guard] if r else 0)
            limits[guard] = min(limits[guard], reserved - used)
            if limits[guard] <= 0:
                raise ValueError(f"The shared {key} allowance is exhausted")
        idx = f"launch-{len(prior)+1:04d}"
        guarded = d399 or r is not None and r.get("execution_path") == "d396-guarded-lease"
        if guarded:
            prior_logs = sum((out / ledger.stem / name).stat().st_size
                             for ledger in prior for name in ("stdout.txt", "stderr.txt"))
            limits["log_stop_bytes"] = min(limits["log_stop_bytes"], r["limits"]["log_bytes"] - (8 << 20) - prior_logs)
            if limits["log_stop_bytes"] <= 0:
                raise ValueError("Shared native log headroom exhausted")
        write_new(out / f"{idx}.json", {"before": before, "limits": limits, "spent_before": spent})
        if guarded:
            from v5_d396 import Lease
            gate = Lease(out / idx)
            latest = {}

            def observe(sample):
                latest.update(sample)

            def allow():
                reason = stop() if stop is not None else None
                if d399 and not reason:
                    ch = actual_charge({"measured":latest, "wall_ms":0},
                                       {k:v-begin[k] for k,v in metering.sample().items()})
                    if (ch["cpu_ms"] >= limits["cpu_ms"] or ch["read_bytes"] >= limits["read_stop_bytes"]
                            or ch["write_bytes"] >= limits["write_stop_bytes"]):
                        reason = "D399 combined controller and native guard"
                return reason or gate.grant()
            args = [root, plan["campaign"], "production", out / idx, total["retained_bytes"]]
            if d399:
                args.extend((r["baseline_storage_bytes"], r["investigation"]))
            native, value = invoke(app, "d399-run" if d399 else "d396-run", args, out / idx,
                                   limits=limits, stop=allow, observe=observe if d399 else None)
        else:
            args = ["--root", root] + ([] if r else ["--qa"]) + ["resume", plan["campaign"]]
            native, value = invoke(app, "cli", args, out / idx, limits=limits, stop=stop)
        after = check_database(root, plan, out)
        status = ("INCOMPLETE" if native["stop"] or value is None or after["status"] in ("running", "limited")
                  else after["status"].upper())
        controller = {k:v-begin[k] for k,v in metering.sample().items()} if d399 else None
        actual = actual_charge(native, controller)
        ceilings = {**total, "cpu_ms":total["cpu_ceiling_ms"], "wall_ms":total["wall_ceiling_ms"]} if d399 else total
        if (any(spent[k] + used > ceilings[k] for k, used in actual.items())
                or not d399 and (actual["cpu_ms"] > limits["cpu_ms"] or actual["wall_ms"] > limits["wall_ms"])
                or r and after["retained_record_bytes"] > total["retained_bytes"]):
            status = "EXCEEDED_LIMIT_HOLD"
        if guarded and prior_logs + sum((out / idx / name).stat().st_size
                                        for name in ("stdout.txt", "stderr.txt")) > total["log_bytes"]:
            status = "EXCEEDED_LIMIT_HOLD"
        record = {"status": status, "v5": value, "before": before, "after": after, "native": native,
                  "evidence": "engineering fixture" if r is None else "PROVISIONAL pending LCL scope and review"}
        if d399:
            from v5_d399 import footprint
            growth = max(0,footprint(root)-r["baseline_storage_bytes"])
            record.update(account_charge=actual, controller_charge=controller, workspace_growth=growth)
            if growth > total["storage_bytes"]:
                record["status"] = "EXCEEDED_LIMIT_HOLD"
        write_new(out / idx / "DISPOSITION.json", record)
        return record


def production_counts():
    with closing(database(PRODUCTION.resolve())) as con:
        meta = dict(con.execute("SELECT key,value FROM meta"))
        tables = ("campaigns", "jobs", "charges", "records", "metrics")
        counts = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in tables}
        return {"namespace": meta.get("namespace"), "data_identity_present": "data_identity" in meta,
                "counts": counts, "scientifically_empty": meta.get("namespace") == "production" and not any(counts.values()),
                "integrity": con.execute("PRAGMA quick_check").fetchone()[0], "read_only": True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--app", type=Path, default=APP)
    sub = p.add_subparsers(dest="action", required=True)
    v = sub.add_parser("config")
    v.add_argument("packet", type=Path)
    v.add_argument("--out", type=Path, required=True)
    v = sub.add_parser("preview")
    v.add_argument("config", type=Path)
    v.add_argument("--out", type=Path, required=True)
    v.add_argument("--named", type=Path)
    v.add_argument("--packet", type=Path)
    v.add_argument("--qa", action="store_true")
    for name in ("register", "run", "resume", "pause", "status", "inspect", "export", "verify"):
        v = sub.add_parser(name)
        v.add_argument("control", type=Path)
        if name in ("register", "run", "resume"):
            v.add_argument("--release", type=Path)
            v.add_argument("--packet", type=Path)
        if name == "export":
            sel = v.add_mutually_exclusive_group()
            sel.add_argument("--finding")
            sel.add_argument("--after", type=int)
        if name == "verify":
            v.add_argument("archive", type=Path)
    sub.add_parser("inventory")
    sub.add_parser("production-counts")
    a = p.parse_args()
    app = a.app.resolve()
    if app != APP.resolve():
        raise ValueError("Select the installed V5 release")
    if a.action == "inventory":
        value = inventory(app)
    elif a.action == "production-counts":
        value = production_counts()
    elif a.action == "config":
        output = input_path(a.out)
        if not output.is_relative_to((REPO / "runs").resolve()):
            raise ValueError("Choose a vacant config output in ignored LCL runs/")
        output.parent.mkdir(parents=True, exist_ok=True)
        write_new(output, packet_options(a.packet))
        value = {"status": "DRAFT", "path": str(output), "sha256": sha(output.read_bytes())}
    elif a.action == "preview":
        value = prepare(app, a.out, a.config, named=a.named, packet=a.packet, qa=a.qa)
    else:
        out = input_path(a.control)
        plan = load_plan(app, out)
        root = workspace(plan, out)
        ns = ["--qa"] if plan["scope"] == "disposable-engineering" else []
        prefix = ["--root", root, *ns]
        cid = plan["campaign"]
        if a.action == "register":
            value = register(app, out, plan, a.release, a.packet)
        elif a.action in ("run", "resume"):
            value = dispatch(app, out, plan, resume=a.action == "resume", release=a.release, packet=a.packet)
        else:
            if not (out / "REGISTERED.json").is_file():
                raise ValueError("No frozen registration")
            folder = out / f"{a.action}-{time.time_ns()}"
            if a.action == "status":
                value = check_database(root, plan, out)
            elif a.action in ("inspect", "pause"):
                check_database(root, plan, out)
                value = require_result(invoke(app, "cli", [*prefix, a.action, cid], folder))
            elif a.action == "export":
                check_database(root, plan, out)
                archive = folder / "EVIDENCE.zip"
                selection = (["--finding", a.finding] if a.finding is not None else
                             ["--after", a.after] if a.after is not None else [])
                value = require_result(invoke(app, "cli", [*prefix, "export", cid, archive, *selection], folder))
                value.update(path=str(archive), sha256=sha(archive.read_bytes()))
            else:
                archive = input_path(a.archive)
                if not archive.is_relative_to(out) or not archive.is_file():
                    raise ValueError("Select an archive in this frozen control directory")
                from v5_evidence import audit, envelope
                envelope(archive)
                folder.mkdir()
                snapshot = folder / "VERIFIED_INPUT.zip"
                raw = archive.read_bytes()
                if len(raw) > 64 << 20:
                    raise ValueError("Archive changed size after the bounded replay check")
                with snapshot.open("xb") as f:
                    f.write(raw)
                expected_sha = sha(raw)
                envelope(snapshot)
                value = require_result(invoke(app, "verify", [snapshot], folder / "portable"))
                bounded = audit(snapshot, read_json(out / "FROZEN.json"), cid)
                if sha(snapshot.read_bytes()) != expected_sha:
                    raise ValueError("Archive bytes changed during the dual check")
                bounded["archive_sha256"] = expected_sha
                write_new(folder / "LCL_AUDIT.json", bounded)
                value = dict(v5=value, lcl=bounded, receipt=str(folder / "LCL_AUDIT.json"))
    print(json_bytes(value).decode(), end="")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, OSError, KeyError, sqlite3.Error) as exc:
        sys.exit(str(exc))
