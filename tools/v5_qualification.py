"""Independent-input disposable integration controls. No production database writes."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import secrets
import shutil
import subprocess
import sys
import time

from lcl_v5 import (
    APP, QA, REPO, STAGES, check_database, dispatch, invoke, load_plan, prepare,
    register, require_result, workspace, write_new,
)
from v5_evidence import audit, envelope
from v5_release import inventory, sha


def cli(*args, expected=0):
    r = subprocess.run([sys.executable, str(REPO / "tools" / "lcl_v5.py"), *map(str, args)],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != expected:
        raise RuntimeError(f"{args[0]} returned {r.returncode}: {r.stderr[-1500:]}")
    return json.loads(r.stdout) if expected == 0 else r.stderr.strip()


def options(order, selected):
    return dict(mode="Challenge a hypothesis", milestone="A7", seed=187, orders=[order],
                families=["path"], max_originals=1, gpu=False, workers=1, storage_mb=64,
                disk_reserve_mb=24576, chunk_units=1, wall_seconds=40,
                budget={name: selected.get(name, 0) for name in sorted(STAGES)})


def controls(root):
    app = APP.resolve()
    q = root / "named"
    graph = dict(names=["v0", "v1", "v2", "v3"], spine=["v0", "v1", "v2", "v3"],
                 edges=[["v0", "v1"], ["v1", "v2"], ["v2", "v3"]])
    cfg = root / "CONTROL_CONFIG.json"
    original = root / "ORIGINALS.json"
    write_new(original, [graph])
    write_new(cfg, options(4, dict(sources=32, source_only=20, starts=12, repair=12, direct=8,
                                   lifts=240, screens=24, fixed=22, free=22, count=16)))
    preview = cli("preview", cfg, "--out", q, "--named", original, "--qa")
    assert len(preview["roster"]) == 1 and not (q / "workspace").exists()
    plan = load_plan(app, q)
    cli("register", q)
    assert cli("status", q)["status"] == "ready"
    completed = cli("run", q)
    assert completed["status"] == "COMPLETE" and completed["v5"]["metrics"]["effective_workers"] == 1
    assert completed["native"]["measured"]["active_processes"] == 0
    assert "orderly pause" in cli("resume", q, expected=1)
    state = cli("inspect", q)["selected"]
    ordinary = cli("export", q)
    complete = cli("verify", q, ordinary["path"])
    assert complete["v5"]["verified"] and complete["lcl"]["guarded_lifts"] > 0
    contrast = next(f for f in state["findings"] if f["kind"] == "contrast")
    selected = cli("export", q, "--finding", contrast["id"])
    singular = cli("verify", q, selected["path"])
    assert singular["v5"]["verified"] and singular["lcl"]["candidate_findings"]
    increment = cli("export", q, "--after", max(0, state["last_record"] - 3))
    increment_check = cli("verify", q, increment["path"])
    assert increment_check["v5"]["verified"]
    false_prepared = json.loads((q / "FROZEN.json").read_bytes())
    false_prepared["jobs"][0]["payload"]["original"]["graph"]["edges"][0] = ["v0", "v2"]
    try:
        audit(Path(ordinary["path"]), false_prepared, plan["campaign"])
    except ValueError as exc:
        assert "substituted" in str(exc)
    else:
        raise AssertionError("The LCL audit accepted a substituted original")
    draft = root / "draft"
    cli("preview", cfg, "--out", draft)
    assert "DRAFT" in cli("register", draft, expected=1)
    assert not (draft / "registration").exists()
    drift = root / "drift"
    drift.mkdir()
    for n in ("PLAN.json", "CONFIG.json", "FROZEN.json"):
        shutil.copyfile(draft / n, drift / n)
    with (drift / "FROZEN.json").open("ab") as f:
        f.write(b"\n")
    assert "Frozen FROZEN.json changed" in cli("register", drift, expected=1)
    assert not (drift / "registration").exists()
    packet = root / "PACKET_FIXTURE.json"
    generated = root / "CONFIG_FROM_PACKET.json"
    write_new(packet, {"scope": "fixed engineering fixture", "v5": {"config": options(4, {"starts": 2})}})
    cli("config", packet, "--out", generated)
    assert json.loads(generated.read_bytes()) == options(4, {"starts": 2})

    larger = root / "PAUSE_CONFIG.json"
    write_new(larger, options(12, {"direct": 900}))
    p = root / "checkpoint-fixture"
    prepare(app, p, larger, qa=True)
    plan2 = load_plan(app, p)
    register(app, p, plan2, None, None)
    with ThreadPoolExecutor(max_workers=1) as pool:
        task = pool.submit(dispatch, app, p, plan2, resume=False)
        deadline = time.perf_counter() + 15
        while time.perf_counter() < deadline:
            s = check_database(workspace(plan2, p), plan2, p)
            if s["status"] == "running" and s["charges"].get("committed"):
                break
            if task.done():
                raise AssertionError(f"Pause fixture completed before its actual signal: {task.result()['status']}")
            time.sleep(0.01)
        cli("pause", p)
        opening = task.result(timeout=20)
    assert opening["status"] == "PAUSED" and opening["after"]["reason"] == "operator pause"
    assert opening["after"]["charges"].get("committed", 0) > 0
    assert not opening["after"]["charges"].get("uncertain")
    next_launch = dispatch(app, p, plan2, resume=True)
    assert next_launch["before"] == opening["after"]
    assert next_launch["status"] in {"COMPLETE", "INCOMPLETE"}
    assert next_launch["after"]["charges"].get("committed", 0) >= opening["after"]["charges"]["committed"]

    mem = dict(QA, memory_bytes=96 << 20, processes=1)
    memory = invoke(app, "fixture", ["memory"], root / "commit-adverse", limits=mem)
    assert require_result(memory)["memory_denied"] and memory[0]["measured"]["peak_tree_commit"] <= 96 << 20
    child_cut = invoke(app, "fixture", ["parent-and-child"], root / "tree-stop",
                       limits=dict(QA, wall_ms=650, processes=2))[0]
    assert child_cut["stop"] == "supervisor wall cutoff"
    assert child_cut["measured"]["total_processes"] >= 2 and child_cut["measured"]["active_processes"] == 0
    assert (root / "tree-stop" / "stdout.txt").read_text().strip().isdigit()
    cpu = invoke(app, "fixture", ["cpu"], root / "cpu-adverse",
                 limits=dict(QA, cpu_ms=350, wall_ms=5000, processes=1))[0]
    assert cpu["exit_code"] != 0 and cpu["measured"]["active_processes"] == 0
    assert cpu["wall_ms"] < 5000
    return {
        "scope": "engineering fixtures only", "qualification_source_sha256": sha(Path(__file__).read_bytes()),
        "identity": inventory(app), "generated_preview_has_no_database": True,
        "draft_registration_denied": True, "changed_original_denied": True, "changed_freeze_denied": True,
        "configuration_from_packet_fixture": True, "completion": completed,
        "orderly_pause": opening, "resume": next_launch, "native_commit": memory[0],
        "whole_tree_stop": child_cut, "native_cpu": cpu,
        "exported": [{"bytes": Path(x["path"]).stat().st_size, "sha256": x["sha256"],
                      "v5": y["v5"], "lcl_receipts": len(y["lcl"]["caller_bound_receipts"]),
                      "lcl_lifts": y["lcl"]["guarded_lifts"], "audit": y["receipt"], "archive": x["path"]}
                     for x, y in zip((ordinary, selected, increment), (complete, singular, increment_check))],
    }


if __name__ == "__main__":
    root = REPO / "runs" / ("v5-integration-" + secrets.token_hex(6))
    root.mkdir(parents=True)
    print(root, flush=True)
    result = controls(root)
    write_new(root / "INTEGRATION.json", result)
    print(json.dumps({"root": str(root), "qualification_passed": True}, indent=2))
