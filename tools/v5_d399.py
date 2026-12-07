"""D399 envelope extension of the qualified serial lease, with unchanged stock V5 mathematics."""
import json
import os
from pathlib import Path
import sys

from v5_d396 import (Lease, ScopeLimit, checkpoint, coordinator_source as earlier_coordinator,
                     load_exact, replace_once, wal_bytes, worker_source)
from v5_release import sha

STEP = "v5_d399:step"
MIB = 1 << 20
MAX_CURSOR = 24*MIB
MAX_FRAMES = MIB
MAX_ROWS = 80
MARGIN = 192*MIB

BUDGETS = {
    "A":{"sources":1024, "lifts":2048},
    "B":{"starts":32, "repair":4096, "direct":2048},
    "C":{"sources":512, "source_only":1024, "screens":512, "fixed":2048, "free":2048}
}


def wire_bounds(result, encode):
    cursor = len(encode(result["cursor"]).encode())
    frames = sum(len(encode(x).encode()) for x in result["records"])
    if cursor>MAX_CURSOR or frames>MAX_FRAMES or len(result["records"])>MAX_ROWS:
        raise ScopeLimit("D399 receipt/frontier wire ceiling before checkpoint")
    return cursor,frames


def stages(manifest):
    return {name:n for name,n in manifest["budget"].items() if n}


def step(payload, manifest, cursor, allowance):
    from common import APP, canonical

    if manifest["workers"] != 1 or manifest["gpu"] or manifest["budget"]["count"] != 0:
        raise ValueError("D399 requires one CPU worker and a zero-count path")
    if not 1 <= len(payload["original"]["graph"]["names"]) <= 96 or not 1 <= allowance <= 8:
        raise ValueError("Outside D399 leaf-order or chunk envelope")
    work = sys.modules.get("work")
    if not getattr(work, "_lcl_d399", False):
        path = APP/"work.py"
        work = load_exact(path,"work",worker_source(path.read_bytes()),{"_lcl_d399":True})
    before = {stage:a["charged"] for stage,a in (cursor or {}).get("account",{}).items()}
    result = work.step(payload,manifest,cursor,allowance)
    wire_bounds(result,canonical)
    after = result["cursor"]
    charged = {stage:a["charged"]-before.get(stage,0) for stage,a in after.get("account",{}).items()}
    charged = {stage:n for stage,n in charged.items() if n}
    if sum(charged.values()) != result["used"] or any(
        n < 0 or after["account"][stage]["charged"] > manifest["budget"][stage]
        for stage,n in charged.items()
    ):
        raise ValueError("D399 V5 stage accounting disagrees with the lease")
    trace = {"stage_charge":charged}
    r = after.get("repair")
    if r and "repair" in charged:
        trace["repair_cursor"] = {k:r[k] for k in ("depth","parent","next_move","visited","hits","done")}
        trace["repair_cursor"].update(best=r["best"]["defect"],beam_size=len(r["beam"]),next_size=len(r["next_beam"]))
    result["lcl_trace"] = trace
    return result


def coordinator_source(raw):
    body = earlier_coordinator(raw).replace(b"v5_d396:step",b"v5_d399:step").replace(b"D396",b"D399")
    first,sep,run = body.partition(b"def run(root,cid,")
    if not sep or run.count(b"_size(root)") != 4:
        raise ValueError("D399 workspace-accounting anchor changed")
    run = run.replace(b"_size(root)",b"_lcl_growth(root)")
    run = replace_once(run,b"                        n=result['used']",
                       b"                        if lcl_guarded: detail['lcl_trace'] = result['lcl_trace']\n                        n=result['used']")
    return first+sep+run


def preflight(root):
    if wal_bytes(root)>128*MIB:
        raise ScopeLimit("D399 startup WAL exceeds its bounded envelope")


def setup(con, root):
    preflight(root)
    if con.execute("PRAGMA page_size").fetchone()[0] != 4096:
        raise ScopeLimit("D399 needs the qualified 4096-byte SQLite page size")
    con.execute("PRAGMA busy_timeout=400")
    con.execute("PRAGMA wal_autocheckpoint=0")
    con.execute("PRAGMA cache_spill=OFF")
    con.execute("PRAGMA journal_size_limit=0")


def footprint(root):
    return sum(p.stat().st_size for p in (root/"v5.sqlite3",root/"v5.sqlite3-wal",root/"v5.sqlite3-shm")
               if p.is_file())


def run(app, root, cid, namespace, control, retained, baseline, kind):
    if "coordinator" in sys.modules or kind not in BUDGETS:
        raise ValueError("Unexpected V5 import or D399 investigation")
    preflight(root)
    path = app/"coordinator.py"
    mod = load_exact(path,"coordinator",coordinator_source(path.read_bytes()),
                     {"_lcl_gate":Lease(control).wait,"_lcl_sizes":wire_bounds,
                      "_lcl_growth":lambda r:max(0,footprint(r)-baseline),
                      "_lcl_frame_limit":MAX_FRAMES,"_lcl_retained_limit":retained,
                      "_lcl_storage_margin":MARGIN,"_lcl_setup":setup,"_lcl_checkpoint":checkpoint})
    from common import software

    with mod.snapshot_context(root,cid) as snapshot:
        manifest = snapshot["manifest"]
        if manifest["software"] != software() or set(manifest["budget"]) != {
            "sources","source_only","starts","repair","direct","lifts","screens","fixed","free","count"
        }:
            raise ValueError("Frozen software or stage roster changed")
        if namespace=="production" and stages(manifest) != BUDGETS[kind]:
            raise ValueError("Outside the issued D399 investigation stages")
        if (manifest["workers"]!=1 or manifest["gpu"] or manifest["chunk_units"]>8 or
                manifest["storage_mb"]>4096 or manifest["disk_reserve_mb"]<24576 or
                manifest["budget"]["count"]!=0 or any(manifest["budget"][s]>v for s,v in BUDGETS[kind].items()) or
                set(stages(manifest))-set(BUDGETS[kind])):
            raise ValueError("Outside the reviewed CPU, storage or per-stream scope")
        if namespace=="production" and (manifest["beam"]!=8 or manifest["depth"]!=3 or
                manifest["allocation_contexts"]!=8 or manifest["holdout_percent"]!=25):
            raise ValueError("Outside issued D399 configuration")
    return mod.run(root,cid,step=STEP,namespace=namespace)
