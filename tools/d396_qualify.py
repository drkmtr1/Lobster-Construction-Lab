"""Fresh named D396 engineering fixtures. Never use registered research originals."""

from pathlib import Path
import json
import secrets
import sqlite3
from contextlib import closing

from lcl_v5 import APP, QA, REPO, STAGES, database, invoke, require_result, write_new
from v5_d396 import Lease, ScopeLimit, checkpoint, returned_bytes, wal_bytes, wal_preflight
from v5_d396 import worker_source, coordinator_source
from v5_release import sha


def case(base, graph, budget, retained, *, cap_only=False):
    base.mkdir()
    app = APP.resolve()
    settings = {"data_namespace": "qa", "mode": "Investigate a mechanism", "seed": 733101,
                "orders": [len(graph["names"])], "families": ["path"], "max_originals": 1,
                "workers": 1, "gpu": False, "chunk_units": 8, "beam": 8, "depth": 3,
                "disk_reserve_mb": 24576, "storage_mb": 256, "wall_seconds": 40,
                "allocation_contexts": 8, "budget": {k: budget.get(k, 0) for k in STAGES}}
    write_new(base / "config.json", settings)
    write_new(base / "graph.json", [graph])
    f = require_result(invoke(app, "prepare", [base / "config.json", base / "graph.json"], base / "preview"))
    write_new(base / "prepared.json", f)
    cid = "d396-qa-" + secrets.token_hex(8)
    root = base / "workspace"
    require_result(invoke(app, "register", [root, base / "prepared.json", "qa", cid], base / "registered"))
    gate = Lease(base / "active")
    samples = []
    last = None

    def observe(a):
        nonlocal last
        last = a

    def lease():
        n = gate.sequence
        gate.grant()
        if gate.sequence != n:
            samples.append(last)
        return None

    native, result = invoke(app, "d396-run", [root, cid, "qa", base / "active", retained],
                            base / "active", limits=QA, stop=lease, observe=observe)
    if native["exit_code"] or not result:
        raise ValueError((native, result, (base / "active" / "stderr.txt").read_text()))
    with closing(database(root)) as con:
        rows = [json.loads(r[0]) for r in con.execute("SELECT body FROM records ORDER BY seq")]
        charges = [dict(r) for r in con.execute("SELECT state,reserved,used FROM charges ORDER BY seq")]
    assert all(r["state"] == "committed" and 0 <= r["used"] <= r["reserved"] <= 8 for r in charges)
    assert sum(r["used"] for r in charges) <= sum(settings["budget"].values())
    assert len(samples) == len(charges)
    if cap_only:
        assert result["status"] == "limited" and not rows and not charges
    else:
        assert result["status"] == "complete", result
        fixed = [w["data"] for w in rows if w["table"] == "records"
                 and w["data"]["kind"] in ("exhausted", "incomplete")
                 and w["data"].get("fixed_pairs") is not None]
        asserts = [w for w in fixed if w["scope"].startswith("fixed allocation")]
        assert asserts and all(len(w["anchor_ids"]) == 1 and type(w["context_index"]) is int for w in asserts)
    terminal = native["measured"]
    audit = []
    prev = {k: 0 for k in terminal}
    for a in [*samples, terminal]:
        audit.append({k: a[k] - prev[k] for k in ("read_bytes", "write_bytes", "user_100ns", "kernel_100ns")})
        prev = a
    write_new(base / "literal_receipts.json", rows)
    return {"result": result, "native": native, "charges": charges, "gated_samples": len(samples),
            "per_permit_max": {k: max(x[k] for x in audit) for k in audit[0]},
            "record_frames": len(rows)}


def main():
    base = REPO / "runs" / ("d396-qualification-" + secrets.token_hex(6))
    base.mkdir()
    print(base, flush=True)
    names = [f"fixture.{i:02d}" for i in range(32)]
    graph = {"names": names, "spine": [names[0]],
             "edges": [[names[0], v] for v in names[1:]]}
    # This canonical star has 31 edges and distinct engineering names.
    budget = dict(sources=128, source_only=48, starts=8, repair=20, direct=32,
                  lifts=112, screens=48, fixed=160, free=160)
    out = {"upper_order_cpu": case(base / "order32", graph, budget, 512 << 20),
           "refuse_before_first_lease": case(base / "retention-denial", graph, budget, 100, cap_only=True)}
    try:
        returned_bytes({"cursor": {}, "records": ["X" * (1 << 20)]}, json.dumps)
    except ScopeLimit:
        out["wire_burst_rejected"] = True
    else:
        raise AssertionError("Oversized checkpoint escaped its boundary")
    p = base / "sqlite-wal-adverse"
    p.mkdir()
    path = p / "v5.sqlite3"
    with closing(sqlite3.connect(path)) as writer, closing(sqlite3.connect(path)) as reader:
        writer.execute("PRAGMA journal_mode=WAL")
        writer.execute("PRAGMA wal_autocheckpoint=0")
        writer.execute("PRAGMA busy_timeout=0")
        writer.execute("CREATE TABLE disposable (v BLOB)")
        writer.commit()
        reader.execute("BEGIN")
        reader.execute("SELECT count(*) FROM disposable").fetchone()
        writer.executemany("INSERT INTO disposable VALUES(?)", [(b"w"*(64<<10),)] * 304)
        writer.commit()
        blocked = wal_bytes(p)
        assert 16<<20 < blocked < 32<<20 and not checkpoint(writer, p)
        reader.rollback()
        assert checkpoint(writer, p) and wal_bytes(p)==0
        out["wal_reader_bound"] = {"held_bytes": blocked, "blocked_no_new_lease": True, "after_drain_bytes": 0}
    sentinel = base / "wal-start-adverse"
    sentinel.mkdir()
    with (sentinel / "v5.sqlite3-wal").open("xb") as f:
        f.truncate(32*(1<<20)+1)
    try:
        wal_preflight(sentinel)
    except ScopeLimit:
        out["wal_start_denied"] = True
    else:
        raise AssertionError("Oversized WAL start was not denied")
    app = APP.resolve()
    out["effective_worker"] = sha(worker_source((app / "work.py").read_bytes()))
    out["effective_coordinator"] = sha(coordinator_source((app / "coordinator.py").read_bytes()))
    out["scope"] = "Unrelated fresh engineering fixtures only. No research-original candidate execution."
    write_new(base / "QUALIFICATION.json", out)
    print(json.dumps({"result": "PASS", "base": str(base),
                      "max": out["upper_order_cpu"]["per_permit_max"],
                      "leases": out["upper_order_cpu"]["gated_samples"]}))


if __name__ == "__main__":
    main()
