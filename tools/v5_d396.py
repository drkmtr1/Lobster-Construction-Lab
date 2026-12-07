"""D396's bounded V5 lease and exact receipt-provenance adapter."""

from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import sys
import time

from v5_release import repaired_coordinator, sha


D396_STEP = "v5_d396:step"
WORK_SHA = "6f3cb41b1e15bbff282f5118ac1a342884aa763bf56a0640e1b935f25300ab92"
MAX_CURSOR = 4 << 20
MAX_FRAMES = 1 << 20
MAX_ROWS = 80
WAL_START_MAX = 32 << 20
WAL_CHECKPOINT = 16 << 20


class ScopeLimit(RuntimeError):
    pass


def replace_once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("D396 overlay source anchor changed")
    return raw.replace(old, new)


def worker_source(raw):
    if sha(raw) != WORK_SHA:
        raise ValueError("Unexpected V5 work.py input")
    raw = replace_once(raw, b'"omitted":omitted,"fixed_pairs":kw.get("fixed_pairs")})',
                       b'"omitted":omitted,"fixed_pairs":kw.get("fixed_pairs"),"context_index":slot["index"]})')
    return replace_once(raw, b'visited=slot["steps"],solver_reported=True)))',
                        b'visited=slot["steps"],solver_reported=True,anchor_ids=list(parents),context_index=slot["index"])))')


def load_exact(path, name, raw, extras=None):
    spec = spec_from_file_location(name, path)
    mod = module_from_spec(spec)
    sys.modules[name] = mod
    if extras:
        mod.__dict__.update(extras)
    exec(compile(raw, str(path), "exec"), mod.__dict__)
    return mod


def returned_bytes(result, encode):
    cursor = len(encode(result["cursor"]).encode())
    frames = sum(len(encode(x).encode()) for x in result["records"])
    if cursor > MAX_CURSOR or frames > MAX_FRAMES or len(result["records"]) > MAX_ROWS:
        raise ScopeLimit("D396 receipt/frontier wire ceiling before SQLite checkpoint")
    return cursor, frames


def step(payload, manifest, cursor, allowance):
    from common import APP, canonical

    if manifest["workers"] != 1 or manifest["gpu"] or manifest["budget"]["count"] != 0:
        raise ValueError("D396 science requires the admitted serial CPU and zero-count path")
    if len(payload["original"]["graph"]["names"]) > 32 or not 1 <= allowance <= 8:
        raise ValueError("Outside D396's issued chunk envelope")
    work = sys.modules.get("work")
    if not getattr(work, "_lcl_d396", False):
        path = APP / "work.py"
        work = load_exact(path, "work", worker_source(path.read_bytes()), {"_lcl_d396": True})
    result = work.step(payload, manifest, cursor, allowance)
    returned_bytes(result, canonical)
    return result


def coordinator_source(raw):
    raw = repaired_coordinator(raw)
    raw = replace_once(raw, b"if namespace=='production' and step!='work:step':",
                       b"if namespace=='production' and step not in ('work:step','v5_d396:step'):")
    raw = replace_once(raw, b"        ctx=multiprocessing.get_context('spawn')",
        b"""        lcl_guarded = step == 'v5_d396:step'
        if lcl_guarded:
            assert opts['workers'] == 1 and not opts['gpu'] and opts['chunk_units'] <= 8
            _lcl_setup(con, root)
            lcl_retained = con.execute('SELECT COALESCE(SUM(length(CAST(body AS BLOB))),0) FROM records WHERE campaign=?',(cid,)).fetchone()[0]
            lcl_floor = opts['disk_reserve_mb'] * MIB
        ctx=multiprocessing.get_context('spawn')""")
    raw = replace_once(raw, b'                            attempt=con.execute("INSERT INTO charges',
        b"""                            if lcl_guarded:
                                if (lcl_retained + _lcl_frame_limit > _lcl_retained_limit or
                                        shutil.disk_usage(root).free < lcl_floor + _lcl_storage_margin or
                                        _size(root) + _lcl_storage_margin > opts['storage_mb'] * MIB):
                                    reason='D396 pre-dispatch retained or storage headroom'
                                    state='limited'
                                    break
                                if not _lcl_checkpoint(con,root):
                                    reason='D396 WAL checkpoint deferred by an active reader'
                                    state='limited'
                                    break
                                _lcl_gate()
                            attempt=con.execute("INSERT INTO charges""")
    return replace_once(raw, b"                        n=result['used']",
        b"""                        if lcl_guarded:
                            _, lcl_bytes = _lcl_sizes(result, _json)
                            if lcl_retained + lcl_bytes > _lcl_retained_limit:
                                raise RuntimeError('D396 retained body limit before commit')
                            lcl_retained += lcl_bytes
                        n=result['used']""")


def wal_bytes(root):
    p = root / "v5.sqlite3-wal"
    try:
        return p.stat().st_size
    except FileNotFoundError:
        return 0


def wal_preflight(root):
    if wal_bytes(root) > WAL_START_MAX:
        raise ScopeLimit("D396 WAL is above its 32 MiB startup envelope")


def setup(con, root):
    wal_preflight(root)
    if con.execute("PRAGMA page_size").fetchone()[0] != 4096:
        raise ScopeLimit("D396 requires the qualified SQLite 4096-byte page size")
    con.execute("PRAGMA busy_timeout=400")
    con.execute("PRAGMA wal_autocheckpoint=0")
    con.execute("PRAGMA cache_spill=OFF")
    con.execute("PRAGMA journal_size_limit=0")


def checkpoint(con, root):
    # The single writer checks the real WAL before each reservation. On delay
    # it dispatches no additional work. No live dump or dashboard reader.
    if wal_bytes(root) <= WAL_CHECKPOINT:
        return True
    return con.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0] == 0


class Lease:
    """One admitted mathematical chunk between consecutive native guard samples."""

    def __init__(self, folder):
        self.folder = folder
        self.sequence = 0

    def wait(self):
        i = self.sequence
        request = self.folder / f"ask-{i}"
        permit = self.folder / f"pass-{i}"
        request.touch(exist_ok=False)
        while not permit.is_file():
            time.sleep(0.003)
        request.unlink()
        permit.unlink()
        self.sequence += 1

    def grant(self):
        i = self.sequence
        if (self.folder / f"ask-{i}").is_file():
            (self.folder / f"pass-{i}").touch(exist_ok=False)
            self.sequence += 1
        return None


def run(app, root, cid, namespace, control, retained):
    if "coordinator" in sys.modules:
        raise RuntimeError("Unexpected prior coordinator import")
    wal_preflight(root)
    path = app / "coordinator.py"
    c = load_exact(path, "coordinator", coordinator_source(path.read_bytes()),
                   {"_lcl_gate": Lease(control).wait, "_lcl_sizes": returned_bytes,
                    "_lcl_frame_limit": MAX_FRAMES, "_lcl_retained_limit": retained,
                    "_lcl_storage_margin": 128 << 20, "_lcl_setup": setup,
                    "_lcl_checkpoint": checkpoint})
    from common import software
    with c.snapshot_context(root, cid) as snapshot:
        if snapshot["manifest"]["software"] != software():
            raise ValueError("V5 software differs from frozen campaign")
    return c.run(root, cid, step=D396_STEP, namespace=namespace)
