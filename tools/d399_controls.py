"""Independent D399 disposable order-96 qualification. No production roots."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
from itertools import combinations, zip_longest
import json
from pathlib import Path
import secrets
import sqlite3
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]

from d396_custody import qualify_receipt
from lcl.verify import verify_certificate, verify_graph
from lcl_v5 import APP, QA, STAGES, database, invoke, require_result, write_new
from v5_d399 import Lease, ScopeLimit, checkpoint, footprint, preflight, wal_bytes, wire_bounds
from v5_release import inventory

MIB = 1 << 20
QA_BUDGETS = {
    "A": {"sources": 96, "lifts": 320},
    "B": {"starts": 32, "repair": 512, "direct": 384},
    "C": {"sources": 96, "source_only": 96, "screens": 64, "fixed": 512, "free": 512},
}


def require(test, context):
    if not test:
        raise AssertionError(context)


def file_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def lcl(g):
    return {"vertices": g["names"], "spine": g["spine"], "edges": g["edges"]}


def graph(prefix, spine_count, branches=None, directs=None):
    """Build a caller-retained graph from named physical incidences."""
    spine = [f"qa-{prefix}-spine-{i:02d}" for i in range(spine_count)]
    names = list(spine)
    edges = [list(e) for e in zip(spine, spine[1:])]
    for i, counts in (branches or {}).items():
        for j, count in enumerate(counts):
            center = f"qa-{prefix}-branch-{i:02d}-{j:02d}"
            names.append(center)
            edges.append([spine[i], center])
            for t in range(count):
                leaf = f"{center}-leaf-{t:02d}"
                names.append(leaf)
                edges.append([center, leaf])
    for i, count in (directs or {}).items():
        for j in range(count):
            leaf = f"qa-{prefix}-direct-{i:02d}-{j:02d}"
            names.append(leaf)
            edges.append([spine[i], leaf])
    spec = {"names": names, "spine": spine, "edges": edges}
    require(verify_graph(lcl(spec))["valid"], "Independent fixture graph checker")
    return spec


def fixtures(phase):
    if phase == "A":
        return [graph("a96-path", 96),
                graph("a-small-branched", 5, {1: (1,), 3: (2,)}, {0: 2, 4: 3})]
    if phase == "B":
        return [graph("b96-branched", 9, {1: (7, 6), 3: (12, 4), 5: (9, 2), 7: (8, 1)},
                      {0: 14, 4: 7, 8: 9}),
                graph("b-small-direct", 4, directs={0: 3, 2: 2, 3: 3}),
                graph("b-small-branched", 5, {1: (1, 2), 3: (1, 3)}, {0: 1, 4: 2})]
    if phase == "C":
        return [graph("c96-star", 1, directs={0: 95}),
                graph("c-small-branches", 4, {1: (2, 1), 2: (1,)}, {0: 2, 3: 3})]
    raise ValueError("Unknown D399 QA phase")


def named_identity(g):
    normalized = dict(names=g["names"], spine=g["spine"],
                      edges=sorted(sorted(e) for e in g["edges"]))
    return sha256(json.dumps(normalized, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode()).hexdigest()


def deletion_menu(g):
    neighbors = {u: [] for u in g["names"]}
    for u, v in g["edges"]:
        neighbors[u].append(v)
        neighbors[v].append(u)
    leaves = [u for u in g["names"] if len(neighbors[u]) == 1]
    arms = []
    seen = set()
    for u in leaves:
        v = neighbors[u][0]
        if len(neighbors[v]) == 2 and frozenset((u, v)) not in seen:
            arms.append([v, u])
            seen.add(frozenset((u, v)))
    merged = zip_longest(([u] for u in leaves), combinations(leaves, 2), arms)
    return [list(entry) for row in merged for entry in row if entry is not None][:8]


def defect(g, labels):
    require(set(labels) == set(g["names"]) and all(type(i) is int for i in labels.values())
            and sorted(labels.values()) == list(range(len(g["names"]))), "Malformed label alphabet")
    weights = [abs(labels[u] - labels[v]) for u, v in g["edges"]]
    return len(set(range(1, len(labels))) - set(weights)), weights


def repair(g, row):
    labels = row["start_labels"]
    for move in row["moves"]:
        require(defect(g, labels)[0] == move["before_defect"], "Bad before-defect receipt")
        old = labels
        labels = dict(old)
        moved = [v for cycle in move["cycles"] for v in cycle]
        require(len(moved) == len(set(moved)) and set(moved) <= set(old), "Bad physical cycles")
        for cycle in move["cycles"]:
            require(len(cycle) >= 2, "Degenerate physical cycle")
            for i, v in enumerate(cycle):
                labels[v] = old[cycle[i - 1]]
        require(defect(g, labels)[0] == move["defect"], "Bad after-defect receipt")
    require(labels == row["labels"], "Wrong terminal repair labels")


def extract(root, cid):
    with closing(database(root)) as reader:
        saved = dict(reader.execute("SELECT * FROM campaigns WHERE id = ?", (cid,)).fetchone())
        jobs = [dict(x) for x in reader.execute(
            "SELECT id,payload,cursor,cap,spent,status FROM jobs WHERE campaign = ? ORDER BY ordinal",
            (cid,))]
        charges = [dict(x) for x in reader.execute(
            "SELECT * FROM charges WHERE campaign = ? ORDER BY seq", (cid,))]
        records = [json.loads(x["body"]) for x in reader.execute(
            "SELECT body FROM records WHERE campaign = ? ORDER BY seq", (cid,))]
    return saved, jobs, charges, records


def check_matched(frames, sources, graphs):
    by = {"fixed": {}, "free": {}}
    for frame in frames:
        stage, row = frame.get("stage"), frame["data"]
        if stage not in by or frame["table"] == "originals":
            continue
        if row["kind"] == "lift":
            qid = sources[row["source_id"]]["original_id"]
            marks = row["placement"]
        elif row["kind"] in ("exhausted", "incomplete") and "source_original" in row and "marks" in row:
            qid = row["source_original"]
            marks = row["marks"]
        else:
            continue
        require(type(row.get("context_index")) is int and isinstance(row.get("anchor_ids"), list),
                "Terminal allocation receipt lacks literal context identity")
        if len(row["anchor_ids"]) != 1 or row.get("omitted") is not None:
            continue
        anchor = sources[row["anchor_ids"][0]]
        require(anchor["origin"] == "independent-search" and anchor["selected_before_target"]
                and not anchor["parents"] and anchor["original_id"] in graphs, "Unqualified independent anchor")
        if stage == "fixed":
            require(isinstance(row["fixed_pairs"], dict), "Fixed pairing not frozen")
        ctx = (row["original_id"], tuple(row["removed"]), qid, tuple(sorted(marks.items())),
               row["omitted"], tuple(row["cuts"]), tuple(row["assignment"]),
               tuple(row["anchor_ids"]), row["context_index"])
        if ctx in by[stage]:
            require(by[stage][ctx]["kind"] == row["kind"], "Contradictory retained context")
        by[stage][ctx] = row
    common = set(by["fixed"]) & set(by["free"])
    paired = [(by["fixed"][k], by["free"][k]) for k in sorted(common, key=repr)]
    return {"fixed_anchored": len(by["fixed"]), "free_anchored": len(by["free"]),
            "exact_matches": len(paired),
            "matched_outcomes": dict(Counter(a["kind"] + "/" + b["kind"] for a, b in paired)),
            "sample": dict(zip(("fixed", "free"), paired[0])) if paired else None}


def validate_complete(phase, originals, budget, jobs, charges, frames):
    graphs = {named_identity(g): g for g in originals}
    root_ids = set(graphs)
    sources = {}
    kinds = Counter()
    lifted = Counter()
    samples = {}
    for f in frames:
        row = f["data"]
        if f["table"] == "originals":
            identity = row["id"]
            g = row["graph"]
            require(identity == named_identity(g), "Original frame renamed")
            if identity in graphs:
                require(verify_graph(lcl(g))["graph_digest"] ==
                        verify_graph(lcl(graphs[identity]))["graph_digest"], "Graph frame drift")
            graphs[identity] = g
        else:
            kind = row["kind"]
            kinds[(f.get("stage"), kind)] += 1
            if kind == "source":
                require(row["original_id"] not in root_ids, "Original used as its independent source")
                if row["origin"] == "joint-allocation":
                    require(not row["selected_before_target"], "Joint source provenance")
                else:
                    require(row["selected_before_target"] and row["origin"] in
                            {"independent-search", "derived-source-only"}, "Independent source provenance")
                require(all(parent in sources for parent in row["parents"]), "Forward/absent source dependency")
                sources[row["id"]] = row
    for f in frames:
        row = f["data"]
        if f["table"] == "originals":
            continue
        kind, stage = row["kind"], f.get("stage")
        g = graphs[row["original_id"]]
        if kind in ("source", "witness", "repair", "lift"):
            require(verify_certificate(lcl(g), row["labels"])["valid"], "Independent positive checker")
        if kind in ("lift","collision"):
            require(row["removed"] in deletion_menu(g), "Unregistered named deletion")
            qualify_receipt(g, graphs, row, sources)
            arity = len(row["removed"])
            tag = "single" if arity == 1 else "coincident" if len(set(row["cuts"])) == 1 else "distinct"
            if len(row["removed"]) == 2 and any(set(e) == set(row["removed"]) for e in g["edges"]):
                tag += "-arm"
            lifted[(kind, tag)] += 1
        if kind == "start":
            value, weights = defect(g, row["labels"])
            require(value == row["defect"] and weights == row["weights"], "Start defect/weight custody")
        if kind in ("repair", "near_miss"):
            repair(g, row)
        if kind in ("source","start","repair","near_miss","witness","lift","collision","screen","capacity"):
            samples.setdefault(f"{stage}/{kind}", {"record":row, "graph":g})
    used = Counter()
    for row in jobs:
        saved = json.loads(row["cursor"])
        actual = json.loads(row["payload"])["original"]["graph"]
        require(row["cap"] == sum(budget.values()) and row["status"] == "done", "Wrong job slot closure")
        if phase in ("A","C"):
            require(saved["deletions"] == deletion_menu(actual), "V5 deletion order differs independently")
        account = saved["account"]
        for name, entry in account.items():
            require(0 <= entry["charged"] <= budget[name], "Stage budget exceeded")
            used[name] += entry["charged"]
        require(sum(entry["charged"] for entry in account.values()) == row["spent"], "Job accounting drift")
    require(all(r["state"] == "committed" and 0 <= r["used"] <= r["reserved"] <= 8 for r in charges),
            "Native bounded charge transaction mismatch")
    require(sum(r["used"] for r in charges) == sum(used.values()), "Lease/work units differ")
    traces = [json.loads(row["detail"])["lcl_trace"] for row in charges]
    lease_stages = Counter()
    for row, trace in zip(charges, traces):
        increments = trace["stage_charge"]
        require(sum(increments.values()) == row["used"] and all(budget[k] > 0 and v > 0 for k,v in increments.items()),
                "Wrong stage precharge or disabled engine dispatch")
        lease_stages.update(increments)
    require(lease_stages == used, "Checkpoint account differs from stage trace sum")
    matched = check_matched(frames, sources, graphs) if phase == "C" else None
    if phase == "A":
        require(used["sources"] and used["lifts"] and sum(n for (k,_),n in lifted.items() if k=="lift"),
                "Independent source-to-target qualification did not exercise a positive lift")
    if phase == "B":
        require(all(used[n] for n in ("starts","repair","direct"))
                and kinds["starts","start"] and any(t.get("repair_cursor", {}).get("visited",0) for t in traces),
                "Missing repair, starts or direct qualification path")
    if phase == "C":
        require(all(used[n] for n in ("sources","source_only","screens","fixed","free"))
                and matched["exact_matches"], "Missing admitted context identity comparison")
    return {"used": dict(used), "repair_maximum_visits": max((t.get("repair_cursor", {}).get("visited",0) for t in traces), default=0),
            "records": [[a,b,n] for (a,b),n in sorted(kinds.items(),key=repr)],
            "lift_geometries": [[a,b,n] for (a,b),n in sorted(lifted.items())],
            "matched": matched, "sampled_rows": samples}


def settings(phase, originals):
    budget = {n:QA_BUDGETS[phase].get(n,0) for n in STAGES}
    return {"data_namespace":"qa","mode":"Investigate a mechanism","seed":11938541,
            "orders":sorted({len(g["names"]) for g in originals}),
            "families":["path"],"max_originals":len(originals),"workers":1,"gpu":False,
            "chunk_units":8,"beam":8,"depth":3,"disk_reserve_mb":24576,
            "storage_mb":384,"wall_seconds":50,"allocation_contexts":8,"budget":budget}


def new_fixture(base, phase):
    originals = fixtures(phase)
    require(max(len(g["names"]) for g in originals) == 96, "Upper-order fixture drift")
    base.mkdir()
    base = base.resolve()
    opts = settings(phase, originals)
    write_new(base / "config.json",opts)
    write_new(base / "named.json",originals)
    prepared = require_result(invoke(APP.resolve(),"prepare",[base/"config.json",base/"named.json"],base/"preview"))
    write_new(base / "prepared.json",prepared)
    cid = f"d399-fixture-{phase}-{secrets.token_hex(5)}"
    root = base / "workspace"
    baseline = footprint(root)
    require_result(invoke(APP.resolve(),"register",[root,base/"prepared.json","qa",cid],base/"registered"))
    return base, originals, root, cid, opts, baseline


def native_run(base, root, cid, action, retained, baseline, phase, *, stop_after=None):
    active = base / "active"
    gate = Lease(active)
    samples = []
    last = None

    def observe(metrics):
        nonlocal last
        last = metrics

    def stop():
        n = gate.sequence
        if stop_after is not None and n >= stop_after and (active/f"ask-{n}").exists():
            return "D399 disposable measured pre-dispatch interruption"
        gate.grant()
        if gate.sequence != n:
            require(last is not None, "Lease granted before native sampling")
            samples.append(last)
        return None

    limits = QA if phase != "C" else dict(QA,read_stop_bytes=1024*MIB,write_stop_bytes=1024*MIB)
    args = [root,cid,"qa",active,retained,baseline,phase]
    native, result = invoke(APP.resolve(),action,args,active,limits=limits,stop=stop,observe=observe)
    require(native["measured"]["active_processes"] == 0, "Windows Job descendants did not drain")
    require(native["measured"]["peak_tree_commit"] <= MIB*1024, "Peak Job commitment exceeded 1 GiB")
    prior = Counter()
    increments = []
    for row in [*samples,native["measured"]]:
        jump = {k:row[k]-prior[k] for k in ("read_bytes","write_bytes","user_100ns","kernel_100ns")}
        require(all(v >= 0 for v in jump.values()), "Nonmonotone native counters")
        increments.append(jump)
        prior.update(jump)
    native_sha = file_sha(active/"native.json")
    try:
        invoke(APP.resolve(),action,args,active,limits=limits)
    except FileExistsError:
        require(native_sha == file_sha(active/"native.json"), "Duplicate output altered custody")
    else:
        raise AssertionError("Existing active output group accepted")
    return native, result, samples, {k:max(x[k] for x in increments) for k in increments[0]}


def case(base, phase, action, *, stop_after=None, retained=512*MIB):
    base, originals, root, cid, opts, baseline = new_fixture(base, phase)
    n,result,samples,max_jump = native_run(base,root,cid,action,retained,baseline,phase,stop_after=stop_after)
    saved,jobs,charges,rows = extract(root,cid)
    write_new(base/"RAW_CONTROL.json",{"campaign":saved,"jobs":jobs,"charges":charges,"records":rows})
    if stop_after is not None:
        require(n["stop"] == "D399 disposable measured pre-dispatch interruption" and result is None
                and len(samples) == stop_after and len(charges) == stop_after
                and all(r["state"] == "committed" for r in charges)
                and sum(r["used"] for r in charges) > 0, "Interruption did not preserve the exact charged prefix")
        checks = {"committed_prefix":sum(r["used"] for r in charges),"pending":0}
    elif retained < MIB:
        require(n["exit_code"] == 0 and result and result["status"] == "limited"
                and not rows and not charges and not samples, "Retention didn't deny first lease")
        checks = {"blocked_before_first_lease":True}
    else:
        require(n["exit_code"] == 0 and result and result["status"] == "complete",
                ("Expected complete disposable execution",n,result))
        require(len(samples) == len(charges), "Reservation not bound to preceding native sample")
        checks = validate_complete(phase,originals,opts["budget"],jobs,charges,rows)
    return {"native":n,"result":result,"lease_count":len(samples),"max_sample_delta":max_jump,
            "database_growth_bytes":footprint(root)-baseline,"exclusive_native_group":True,
            "raw_control_sha256":file_sha(base/"RAW_CONTROL.json"),"checks":checks}


def wal_controls(base):
    base.mkdir()
    p = base/"v5.sqlite3"
    with closing(sqlite3.connect(p)) as writer, closing(sqlite3.connect(p)) as reader:
        writer.execute("PRAGMA journal_mode=WAL")
        writer.execute("PRAGMA wal_autocheckpoint=0")
        writer.execute("PRAGMA busy_timeout=0")
        writer.execute("CREATE TABLE disposable (v BLOB)")
        writer.commit()
        reader.execute("BEGIN")
        reader.execute("SELECT count(*) FROM disposable").fetchone()
        writer.executemany("INSERT INTO disposable VALUES(?)",[(b"w"*(64<<10),)]*304)
        writer.commit()
        held = wal_bytes(base)
        require(16*MIB < held < 32*MIB and not checkpoint(writer,base), "WAL busy limit")
        reader.rollback()
        require(checkpoint(writer,base) and wal_bytes(base) == 0, "WAL drain failed")
    sentinel = base/"sentinel"
    sentinel.mkdir()
    with (sentinel/"v5.sqlite3-wal").open("xb") as handle:
        handle.truncate(128*MIB+1)
    try:
        preflight(sentinel)
    except ScopeLimit:
        pass
    else:
        raise AssertionError("Oversized startup WAL accepted")
    for row in ({"cursor":{},"records":["x"*MIB]}, {"cursor":"x"*(24*MIB),"records":[]},
                {"cursor":{},"records":[None]*81}):
        try:
            wire_bounds(row,json.dumps)
        except ScopeLimit:
            pass
        else:
            raise AssertionError("Oversized wire burst accepted")
    return {"blocked_wal_bytes":held,"after_reader_drained":0,"oversized_startup_denied":True,
            "oversized_wire_denied":True}


def main():
    mode = sys.argv[1] if len(sys.argv)>1 else "all"
    action = sys.argv[2] if len(sys.argv)>2 else "d399-run"
    # Begin with relative fixture paths and resolve all child operands before
    # lcl_v5 changes cwd to the nested installed application.
    base = Path("runs")/f"d399-disposable-{secrets.token_hex(5)}"
    base.mkdir()
    print(base,flush=True)
    start = time.monotonic()
    cpu = time.process_time()
    rows = {}
    for phase in ("A","B","C") if mode == "all" else (mode,):
        rows[phase] = case(base/phase,phase,action)
        print(phase,rows[phase]["lease_count"],flush=True)
    if mode == "all":
        rows["retention"] = case(base/"retention","A",action,retained=100)
        rows["interrupt"] = case(base/"interrupt","A",action,stop_after=3)
        rows["wal"] = wal_controls(base/"wal")
    out = {"disposition":"PASS","fixture_root":str(base),"scope":"Fresh unrelated QA fixtures only",
           "cpu_s":time.process_time()-cpu,"wall_s":time.monotonic()-start,"phases":rows,
           "installation":inventory(APP.resolve()),
           "tools":{n:file_sha(ROOT/"tools"/n) for n in ("lcl_v5.py","v5_bridge.py","v5_native.py",
                   "v5_d396.py","v5_d399.py","v5_release.py","d399_controls.py")}}
    write_new(base/"CONTROLS.json",out)
    print(base/"CONTROLS.json",flush=True)


if __name__ == "__main__":
    main()
