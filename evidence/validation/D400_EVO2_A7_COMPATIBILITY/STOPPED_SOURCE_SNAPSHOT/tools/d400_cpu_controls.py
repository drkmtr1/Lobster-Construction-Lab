"""One paused continuation, one hard stop and one stale-identity D400 CPU control."""

from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from d400_cpu import (APP, GIB, REPO, audit, canonical, guarded_call,
                      host_memory, identity, record, workset)
from v5_release import inventory, sha


def config(out, name):
    pending = out / name
    pending.mkdir(exist_ok=False)
    order, jobs, units, workers = 96, 4, 4096, 4
    memory = host_memory()
    plan = dict(id=pending.name, order=order, workers=workers, eligible_workers=[4],
                action="start", jobs=jobs, units=units,
                roster=sha(canonical(workset(order, jobs, units))),
                installation=inventory(APP), bindings=identity(), science_free_active_s=90,
                limits=dict(processes=7, memory_bytes=min(2 * GIB, memory['available'] - 8 * GIB),
                            cpu_ms=90_000, wall_ms=95_000, read_stop_bytes=512 << 20,
                            write_stop_bytes=256 << 20, log_stop_bytes=4 << 20))
    return pending / "launch.json", plan


def ledger(control, cid):
    path = control.parent / "fixture" / "v5.sqlite3"
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True, timeout=.03)) as con:
        con.execute("PRAGMA query_only=ON")
        charges = con.execute("SELECT * FROM charges WHERE campaign=? ORDER BY seq", (cid,)).fetchall()
        rows = con.execute("SELECT * FROM records WHERE campaign=? ORDER BY seq", (cid,)).fetchall()
        return charges, rows


def at_prefix(control, plan, action):
    stopped_at = []

    def gate():
        if stopped_at or not control.with_suffix(".ready").exists():
            return None
        try:
            prefix = ledger(control,plan["id"])
        except sqlite3.OperationalError:
            return None
        if not prefix[1]:
            return None
        stopped_at.append(len(prefix[1]))
        return action(control, plan)
    return gate, stopped_at


def pause(control, plan):
    pause_flag = control.parent/"fixture"/("pause-"+hashlib.sha256(plan["id"].encode()).hexdigest())
    with pause_flag.open("xb"):
        pass
    return None


def stop(control, plan):
    return "D400 disposable real interruption after a committed receipt"


def actual(result):
    n, c = result["native"], result["controller"]
    m = n["measured"]
    return {"cpu_ms": (m["user_100ns"]+m["kernel_100ns"]+c["cpu_100ns"]+9999)//10000,
            "wall_ms": n["wall_ms"], "read_stop_bytes": m["read_bytes"]+c["read_bytes"],
            "write_stop_bytes": m["write_bytes"]+c["write_bytes"]}


def run(out):
    if not out.is_relative_to(REPO/"runs") or not out.name.startswith("d400-cpu-"):
        raise ValueError("D400 control path is not a disposable workspace")
    out.mkdir(exist_ok=False)
    control, plan = config(out, "d400-cpu-orderly")
    record(control,plan)
    gate, observed = at_prefix(control,plan,pause)
    first = guarded_call(control,plan,gate)
    if not observed or first["native"]["exit_code"] or first["native"]["stop"] or not first["scheduler"]:
        raise ValueError("Orderly pause did not execute")
    if first["scheduler"]["status"] != "paused" or first["scheduler"]["reason"] != "operator pause":
        raise ValueError("Orderly pause lost its actual scheduler provenance")
    initial = audit(plan,control.parent/"fixture",complete=False)
    if set(initial["charge_states"]) != {"committed"} or not 0 < sum(initial["scope"].values()) < 4*4096:
        raise ValueError("Not a drained partial checkpoint")
    old = ledger(control,plan["id"])
    record(out/"pause-ledger.json",old)
    used = actual(first)
    remaining = {**plan["limits"], **{k:plan["limits"][k]-v for k,v in used.items()}}
    if any(v <= 0 for v in remaining.values()):
        raise ValueError("No continuation allowance")
    resumed = {**plan, "action":"resume", "limits":remaining}
    resume_control = control.with_name("resume.json")
    record(resume_control,resumed)
    second = guarded_call(resume_control,resumed)
    if (second["native"]["exit_code"] or second["native"]["stop"] or not second["scheduler"]
            or second["scheduler"]["status"] != "complete"):
        raise ValueError("Continuation failed")
    now = ledger(control,plan["id"])
    if any(stream[:len(prefix)] != prefix for stream,prefix in zip(now,old,strict=True)):
        raise ValueError("Replayed or altered committed fixture prefix")
    done = audit(plan,control.parent/"fixture",complete=True)
    cumulative = {k:actual(second)[k]+v for k,v in used.items()}
    if any(v>plan["limits"][k] for k,v in cumulative.items()):
        raise ValueError("Exceeded shared continuation bound")
    record(out/"continuation-ledger.json",now)

    control, plan = config(out,"d400-cpu-hard-stop")
    record(control,plan)
    gate, observed = at_prefix(control,plan,stop)
    hard = guarded_call(control,plan,gate)
    if (not observed or not hard["native"]["stop"] or hard["native"]["measured"]["active_processes"]
            or hard["native"]["exit_code"] != 90):
        raise ValueError("Hard cutoff/drain control failed")
    durable = ledger(control,plan["id"])
    record(out/"interrupted-ledger.json",durable)
    partial = audit(plan,control.parent/"fixture",complete=False)
    if not 0 < sum(partial["scope"].values()) < 4*4096:
        raise ValueError("Hard cutoff did not preserve actual partial work")

    control, plan = config(out,"d400-cpu-stale")
    plan["bindings"]["d400_cpu.py"] = "00"*32
    record(control,plan)
    stale = guarded_call(control,plan)
    if (not stale["native"]["exit_code"] or (control.parent/"fixture").exists()
            or b"Stale fixture" not in control.with_suffix(".stderr").read_bytes()):
        raise ValueError("Stale fixture identity was accepted")
    report = dict(scope="Disposable support only. Production evidence unopened.",
                  status="PASS", initial=initial, final=done, interrupted=partial,
                  cumulative=cumulative, native=dict(pause=first, resume=second, interrupt=hard, stale=stale),
                  controls_sha256=sha(Path(__file__).read_bytes()),
                  exact_raw_sha256={str(p.relative_to(out)):sha(p.read_bytes()) for p in sorted(out.glob("*ledger.json"))})
    record(out/"CONTROL.json",report)
    print(json.dumps(dict(status=report["status"], folder=str(out.relative_to(REPO)),
                          pause_units=sum(initial["scope"].values()), final_units=sum(done["scope"].values()),
                          interrupted_units=sum(partial["scope"].values()), consumed=cumulative)))


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    if len(sys.argv)!=2:
        raise SystemExit("Choose a fresh D400 support folder")
    run(Path(sys.argv[1]).resolve())
