"""Independent fixed-fixture oracle and native D397 readiness controls."""
from collections import Counter
import ctypes as ct
from ctypes import wintypes as wt
from itertools import combinations, permutations
from pathlib import Path
import json
import secrets
import sys
import time
from unittest.mock import patch

from d397_worker import comparison, gap_screen, menu, source_inventory


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def graph(edges, spine, *, names=None):
    names = sorted({v for edge in edges for v in edge}) if names is None else names
    return {"names": names, "edges": [list(e) for e in edges], "spine": list(spine)}


def log(t, removed, spine, ordinal=0):
    q = graph([e for e in t["edges"] if set(removed).isdisjoint(e)], spine,
              names=[v for v in t["names"] if v not in removed])
    edges = [e for e in t["edges"] if not set(removed).isdisjoint(e)]
    return {"source": q, "removed": list(removed), "restored_edges": edges, "ordinal": ordinal}


def path(*vertices):
    return list(zip(vertices, vertices[1:]))


def examples():
    source = ("qa:a", "qa:b", "qa:c", "qa:d")
    old = path(*source)
    z, y = "qa:z", "qa:y"
    unit = graph(old + [(source[0], z)], [z, *source])
    forks = graph(old + [(source[0], z), (source[2], y)], [z, *source])
    arm = graph(old + [(source[2], z), (z, y)], source)
    simple = graph([(source[0], z)], [source[0], z])
    return [(unit, log(unit, [z], source[1:3])),
            (forks, log(forks, [z, y], source[1:3])),
            (arm, log(arm, [z, y], source[1:3])),
            (simple, log(simple, [z], source[:1]))]


def inspect_literal(t, q, labels, holes, assigned):
    """Oracle builds the complement of literal holes and tests named edges."""
    m = len(t["edges"])
    live = sorted(set(range(m + 1)).difference(holes))
    target = {v: live[labels[v]] for v in q["names"]}
    target.update(zip(assigned, holes))
    old = tuple(abs(labels[x] - labels[y]) for x, y in q["edges"])
    new = tuple(abs(target[x] - target[y]) for x, y in t["edges"])
    need(sorted(target.values()) == list(range(m+1)), "Malformed oracle target alphabet")
    return target, old, new


def oracle_controls():
    counts = Counter()
    for t, d in examples():
        q = d["source"]
        size, k = len(q["names"]), len(d["removed"])
        expected_menu = [(tuple(x-i for i, x in enumerate(holes)), names)
                         for holes in combinations(range(len(t["names"])), k)
                         for names in permutations(d["removed"])]
        need(list(menu(size-1, d["removed"])) == expected_menu, "Menu differs from literal holes")
        for ranks in permutations(range(size)):
            labels = dict(zip(q["names"], ranks))
            rows, a, prefix = source_inventory(q, labels)
            receipts = [tuple(labels.get(v, v) for v in edge) for edge in d["restored_edges"]]
            screen = gap_screen(k, size-1, a, prefix)
            for cs, names in expected_menu:
                holes = tuple(c+i for i, c in enumerate(cs))
                _, old, new = inspect_literal(t, q, labels, holes, names)
                exact = sorted(new) == list(range(1, len(t["names"])))
                verdict = comparison(rows, prefix, receipts, cs, names, k, screen)
                need((verdict == 0) == exact, "False acceptance or prune against literal oracle")
                if 1 <= verdict <= 31:
                    first = next(i for i in range(1, len(t["names"])) if sum(w <= i for w in new) != i)
                    need(first == verdict, "First adverse threshold mismatch")
                counts["tested"] += 1
                counts[str(verdict)] += 1
                if exact:
                    counts["defective_hits" if len(set(old)) < len(old) else "graceful_hits"] += 1
                if len(cs) == 2:
                    counts["coincident" if cs[0] == cs[1] else "distinct"] += 1
    t, d = examples()[0]
    source_labels = dict(zip(("qa:a", "qa:b", "qa:c", "qa:d"), (0, 3, 2, 1)))
    mapped, old, new = inspect_literal(t, d["source"], source_labels, (3,), ("qa:z",))
    need(old == (3,1,1) and new == (4,2,1,3), "Fixed path control weights")
    need(tuple(mapped[v] for v in ("qa:z","qa:a","qa:b","qa:c","qa:d")) == (3,0,4,2,1),
         "Fixed path control labels")
    need(all(counts[v] for v in ["defective_hits","graceful_hits","coincident","distinct","64","65"]),
         "Coverage missed a required fixture branch")
    return dict(counts)


def native_fixtures():
    root, host, branch, end = "qa:r", "qa:u", "qa:branch", "qa:w"
    z = "qa:insert"
    old = [(root, host), (host, end), (host, branch), (root, "qa:r:leaf"),
           (end, "qa:w:leaf"), (branch, "qa:b:1"), (branch, "qa:b:2")]
    t = graph(old+[(host,z)], [root, host, end])
    success = {"job": "fixed-claw", "original": {"graph": t},
               "deletion_logs": [log(t,[z],[root,host,end])]}
    names = [f"qa:star:{i:02d}" for i in range(32)]
    t = graph([(names[0],v) for v in names[1:]], names[:1])
    interrupted = {"job": "fixed-interruption", "original": {"graph": t},
                   "deletion_logs": [log(t,[names[i],names[i+8]],names[:1],i-1) for i in range(1,9)]}
    return success, interrupted


def combined_receipt(result):
    measured, controller = result["measured"], result["controller"]
    for direction in ("read", "write"):
        field = direction+"_bytes"
        need(result["combined_"+direction] == measured[field]+controller[field],
             "Worker plus controller I/O reconciliation")
    need(result["combined_cpu_100ns"] == measured["user_100ns"]+measured["kernel_100ns"]+controller["cpu_100ns"],
         "Worker plus controller CPU reconciliation")


def process_observer():
    from v5_native import Job, windows_call

    class ProcessList(ct.Structure):
        _fields_ = [("assigned", wt.DWORD), ("count", wt.DWORD), ("pids",ct.c_size_t*8)]

    kernel = ct.WinDLL("kernel32", use_last_error=True)
    open_process = windows_call(kernel,"OpenProcess",wt.HANDLE,wt.DWORD,wt.BOOL,wt.DWORD)
    get_image = windows_call(kernel,"QueryFullProcessImageNameW",wt.BOOL,wt.HANDLE,wt.DWORD,
                             wt.LPWSTR,ct.POINTER(wt.DWORD))
    close = windows_call(kernel,"CloseHandle",wt.BOOL,wt.HANDLE)
    original = Job.sample
    states = []

    def sample(job):
        current = original(job)
        ids = job.info(3,ProcessList)
        images = []
        for pid in ids.pids[:ids.count]:
            handle = open_process(0x1000,False,pid)
            image = None
            if handle:
                try:
                    buf = ct.create_unicode_buffer(2048)
                    size = wt.DWORD(len(buf))
                    if get_image(handle,0,buf,ct.byref(size)):
                        image = Path(buf.value).name
                finally:
                    close(handle)
            images.append(image)
        state = {"active":current["active_processes"],"assigned":ids.assigned,"images":images}
        if not states or states[-1] != state:
            states.append(state)
        return current

    return patch.object(Job,"sample",sample), states


def read_prefix(path):
    data = path.read_bytes()
    lines = data.splitlines()
    if not data.endswith(b"\n"):
        lines.pop()
    return [json.loads(line) for line in lines]


def verify_worker_prefix(job, frames, *, complete):
    """Check literal verdicts only on unrelated qualification operands."""
    hit_count = charged = checks = 0
    starts = {}
    keep = {}
    t = job["original"]["graph"]
    by_log = {row["ordinal"]:row for row in job["deletion_logs"]}
    anchors = {}
    terminal = None
    for row in frames:
        kind = row["type"]
        start = row.get("start")
        if kind == "start_intent":
            anchors[start] = row["log"]
        elif kind == "start":
            d = by_log[anchors[start]]
            q = d["source"]
            labels = row["labels"]
            old = [abs(labels[u]-labels[v]) for u,v in q["edges"]]
            multiplicities = [old.count(i) for i in range(1,len(q["names"]))]
            net = Counter()
            for atom in row["atoms"]:
                for w in atom["plus"]:
                    net[w] += 1
                for w in atom["minus"]:
                    net[w] -= 1
            need(row["weights"] == old and row["multiplicity"] == multiplicities, "Named source audit")
            need([net[i] for i in range(1,len(q["names"]))] == [n-1 for n in multiplicities], "Atom audit")
            need(row["defect"] == sum(v==0 for v in multiplicities), "Defect audit")
            starts[start] = (d, labels)
        elif kind == "charge":
            keep[start,row["offset"]] = row["count"]
            charged += row["count"]
        elif kind == "commit":
            d, labels = starts[start]
            cases = [(h, ass) for h in combinations(range(len(t["names"])), len(d["removed"]))
                     for ass in permutations(d["removed"])]
            codes = bytes.fromhex(row["codes"])
            need(keep.pop((start,row["offset"])) == len(codes), "Missing aligned precharge")
            for n, code in enumerate(codes, row["offset"]):
                holes, ass = cases[n]
                _, _, new = inspect_literal(t, d["source"], labels, holes, ass)
                matches = sorted(new) == list(range(1,len(t["names"])))
                need((code == 0) == matches, "Native fixture hit mismatch")
                hit_count += matches
            checks += len(codes)
        elif kind == "terminal":
            terminal = row
    if complete:
        need(terminal and not keep and checks == charged == terminal["proposals"], "Complete frontier")
        need(hit_count == terminal["hits"], "Terminal count mismatch")
        need(terminal["operations"] == sum(f.get("operation_charge",0) for f in frames), "Operation accounting")
    else:
        need(terminal is None and 0 < checks <= charged and len(keep) <= 1, "Unsealed bounded prefix")
    return {"starts":len(starts), "checked":checks, "charged":charged, "hits":hit_count,
            "pending":sum(keep.values())}


def main():
    import d397_run as run

    t0, c0 = time.monotonic(), time.process_time()
    oracle = oracle_controls()
    base = run.ROOT/"runs"/("d397-fixed-review-"+secrets.token_hex(6))
    base.mkdir()
    sha = run.file_sha(run.APP/"engine_graph.py")
    success, interrupted = native_fixtures()
    good = run.contained(success, base/"complete", sha)
    need(good["exit_code"] == 0 and not good["stop"] and not good["hard_violation"], "Native completion")
    combined_receipt(good)
    passed = verify_worker_prefix(success, read_prefix(base/"complete"/"raw.jsonl"), complete=True)
    need(passed["hits"] > 0, "Missing expected native witness")

    def has_commit(raw):
        if not raw.exists():
            return False
        with raw.open("rb") as f:
            return b'"type":"commit"' in f.read(8192)

    instrumentation, process_states = process_observer()
    with instrumentation:
        killed = run.contained(interrupted, base/"interrupted", sha, fixture_stop=has_commit)
    need(killed["stop"] == "qualification interruption" and killed["exit_code"] != 0,
         "Native stop was not exercised")
    need(not killed["hard_violation"] and not killed["measured"]["active_processes"], "Job failed to drain")
    combined_receipt(killed)
    partial = verify_worker_prefix(interrupted, read_prefix(base/"interrupted"/"raw.jsonl"), complete=False)
    drift = run.contained(success, base/"source-drift", "0"*64)
    need(drift["exit_code"] != 0 and not (base/"source-drift"/"raw.jsonl").exists()
         and b"identity drift" in (base/"source-drift"/"stderr.txt").read_bytes(),
         "Changed engine source identity did not stop before proposals")
    try:
        run.checked_release({"mode":"D397 initial","checkpoint":"fixture-stale"}, "fixture-other")
    except ValueError as exc:
        need("stale" in str(exc).lower(), "Wrong stale release disposition")
    else:
        raise AssertionError("Stale release accepted")
    wall = run.contained(interrupted, base/"wall-cutoff", sha,
                         limits={**run.LIMITS,"wall_ms":1})
    need(wall["stop"] == "supervisor wall cutoff" and not wall["hard_violation"]
         and not wall["measured"]["active_processes"], "Windows wall stop control")
    combined_receipt(wall)
    source_paths = [run.ROOT/"tools"/n for n in
                    ("d397_controls.py","d397_run.py","d397_worker.py","v5_native.py")]
    source_paths.extend(run.PYTHON.parent/n for n in ("python.exe","python312.dll","python312.zip","python312._pth"))
    source_paths.append(run.APP/"engine_graph.py")
    receipt = {"disposition": "PASS", "scope": "Unrelated fixed fixtures only",
               "fixture_root": base.name, "oracle":oracle,
               "complete":{"native":good,"audit":passed},
               "interruption":{"native":killed,"audit":partial,"process_observations":process_states},
               "stale_denied":True, "source_drift_denied":drift, "wall_cutoff":wall,
               "identities":{p.name:run.file_sha(p) for p in source_paths},
               "controller_python_sha256":run.file_sha(Path(sys.executable)),
               "support_wall_s":time.monotonic()-t0, "support_cpu_s":time.process_time()-c0}
    run.exclusive(base/"CONTROLS.json", receipt)
    print(json.dumps({"receipt": str(base/"CONTROLS.json"), "result":receipt}))


if __name__ == "__main__":
    main()
