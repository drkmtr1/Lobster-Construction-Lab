"""Independent, unrelated QA fixtures for the D398 changed paths."""
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product
import json
import os
from pathlib import Path
import secrets
import sys
import time
from unittest.mock import patch

import d398_worker as worker
from d397_controls import graph, inspect_literal, log, native_fixtures, need, oracle_controls, read_prefix

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT/"tools"
APP = Path(r"C:\Users\Will\Projects\Lobster-Evidence-Collector-V5")
CAPSULE = ROOT/"evidence/validation/D398_SHARED_CUT_SELECTION"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def sections_reference(source, reverse):
    spine = tuple(source["spine"][::-1] if reverse else source["spine"])
    node = spine[0]
    adj = {v:[] for v in source["names"]}
    for u,v in source["edges"]:
        adj[u].append(v)
        adj[v].append(u)
    parent = {node:None}
    visits = deque([node])
    while visits:
        u = visits.popleft()
        for v in adj[u]:
            if v != parent[u]:
                need(v not in parent, "Non-tree reference fixture")
                parent[v] = u
                visits.append(v)
    hosts = {}
    local = {u:[] for u in spine}
    for v in parent:
        if v in spine:
            hosts[v] = v
        else:
            hosts[v] = hosts[parent[v]]
        if v != node:
            local[hosts[parent[v]]].append((parent[v], v))
    sections = []
    for i,u in enumerate(spine):
        child = spine[i+1] if i+1 < len(spine) else None
        branch = tuple(sorted((v,tuple(sorted(x for x in adj[v] if x != u)))
                              for v in adj[u] if v not in spine and len(adj[v]) > 1))
        direct = tuple(sorted(v for v in adj[u] if v not in spine and len(adj[v]) == 1))
        sections.append((u,child,branch,direct,tuple(local[u])))
    return sections


def order_reference(branches, child_size):
    # Use numerical category permutations and bit tuples, independent of candidate().
    banks = ("L","B") if branches else ()
    if child_size:
        banks += ("W",)
    flags = [(0,)] * 3
    if child_size > 1:
        flags[0] = (0,1)
    if len(branches) > 1:
        flags[1:] = [(0,1),(0,1)]
    return [(p, a, b, c) for p in permutations(banks) for a in flags[0]
            for b in flags[1] for c in flags[2]]


def materialize(section, mode, child):
    u,w,branches,direct,local = section
    banks, reflection, pivot_reverse, pendant_reverse = mode
    physical = {
        "L": tuple(v for _,leaves in sorted(branches, reverse=bool(pendant_reverse)) for v in leaves),
        "B": tuple(v for v,_ in sorted(branches, reverse=bool(pivot_reverse))),
        "W": tuple(sorted(child, key=child.get, reverse=bool(reflection))),
    }
    rank_order = (u,) + tuple(v for bank in banks for v in physical[bank]) + direct
    labels = {v:i for i,v in enumerate(rank_order)}
    need(len(labels) == len(rank_order), "Reference concatenation duplicates a name")
    if w is not None:
        ranks = {labels[v] for v in child}
        lo, hi = min(ranks), max(ranks)
        need(ranks == set(range(lo,hi+1)) and labels[w] in (lo,hi), "Reference child reservoir")
        full = frozenset(range(lo+1,hi+1))
    else:
        full = frozenset()
    signatures = []
    for a,b in local:
        x,y = sorted((labels[a], labels[b]))
        cuts = frozenset(range(x+1,y+1))
        need(not cuts & full or full <= cuts, "Partial endpoint crossing in reference grammar")
        signatures.append((y-x,bool(cuts & full),cuts))
    supports = [a[2]^b[2] for a,b in combinations(signatures,2) if a[:2] == b[:2]]
    need(all(s and not s & full for s in supports), "Equal-status support must be a shell")
    return labels, bool(supports)


def ref_candidates(sections, arm, *, inject_duplicates=False):
    parents = [({},set(),0,[])]
    expected = []
    for level,part in enumerate(reversed(sections)):
        options = order_reference(part[2],len(parents[0][0]))
        if inject_duplicates:
            options.append(options[0])
        unique = {}
        scores = []
        for parent,child_weights,bound,lineage in parents:
            for mode in options:
                i = len(scores)
                mapped, added = materialize(part, mode, parent)
                wts = child_weights | {abs(mapped[u]-mapped[v]) for u,v in part[4]}
                d = len(mapped)-1-len(wts)
                b = bound+added
                key = tuple(sorted(mapped.items()))
                prior = unique.get(key)
                scores.append([d,b,None if prior is None else prior[1]])
                if prior is None:
                    operand = mapped,wts,b,lineage+[mode]
                    order = (d,b) if arm=="D" else (b,d)
                    unique[key] = order,i,operand
        pairs = [(score,key,i,op) for key,(score,i,op) in unique.items()]
        picked = sorted(pairs,key=lambda x:(x[0],x[1],x[2]))[:4]
        parents = [a[3] for a in picked]
        kept = [{"ordinal":i,"labels":op[0],"delta":len(op[0])-1-len(op[1]),
                 "B":op[2],"lineage":op[3]} for _,_,i,op in picked]
        expected.append({"level":level,"host":part[0],"options":options,"scores":scores,"kept":kept})
    return json.loads(worker.wire(expected))


def branched_fixture():
    # Separate named fixture with a two-branch internal section, a direct,
    # an unbranched continuation level and a terminal fork.
    u,v,w = [f"qa:{name}" for name in "hij"]
    edges = [(u,v),(v,w),(u,"qa:direct"),
             (u,"qa:b"),("qa:b","qa:b:0"),("qa:b","qa:b:1"),
             (u,"qa:c"),("qa:c","qa:c:0"),
             (w,"qa:d"),("qa:d","qa:d:0")]
    named = graph(edges+[("qa:b","qa:new:0"),("qa:c","qa:new:1")],[u,v,w])
    records = [log(named, ["qa:new:0"], [u,v,w],0),
               log(named, ["qa:new:0","qa:new:1"], [u,v,w],1)]
    return {"job":"qa:branched","original":{"graph":named},"deletion_logs":records,"baseline":False}


def elementary_fixtures():
    for n in (1,2,4):
        source = ["qa:r"] + [f"qa:p:{i}" for i in range(1,n)]
        target = graph([(source[0],v) for v in source[1:]]+[(source[0],"qa:extra")],source[:1])
        yield {"job":f"qa:elementary:{n}","original":{"graph":target},
               "deletion_logs":[log(target,["qa:extra"],source[:1])],"baseline":False}


def isolated_phase(job, base):
    base.mkdir()
    engine = worker.source_module("qa_engine",APP/"engine_graph.py",digest(APP/"engine_graph.py"))
    consumer = worker.source_module("qa_consumer",TOOLS/"d397_worker.py",digest(TOOLS/"d397_worker.py"))
    source = base/"source"
    lift = base/"lift"
    source.mkdir()
    lift.mkdir()
    worker.source_phase(job,source,engine)
    catalog = json.loads((source/"sources.json").read_bytes())
    worker.lift_phase(job,lift,catalog,consumer)
    return verify_scope(job,source,lift)


def score_trace(source, rows, direction, arm, *, injected=False):
    expected = ref_candidates(sections_reference(source,direction),arm,inject_duplicates=injected)
    observed = []
    for row in rows:
        kind = row["type"]
        if kind == "level":
            observed.append({"level":row["level"],"host":row["host"],"options":row["options"],
                             "scores":[],"kept":[]})
        elif kind == "scores":
            need(row["offset"] == len(observed[-1]["scores"]), "Missing source score range")
            observed[-1]["scores"].extend(row["scores"])
        elif kind == "frontier":
            observed[-1]["kept"] = row["kept"]
    need(observed == expected, "Production beam route, score, duplicate and tie differs from reference")
    return observed


def verify_scope(job, source, lift):
    source_frames = read_prefix(source/"raw.jsonl")
    lift_frames = read_prefix(lift/"raw.jsonl")
    catalog = json.loads((source/"sources.json").read_bytes())
    counts = Counter()
    complete_hits = 0
    for frame in source_frames+lift_frames:
        if frame["type"] == "charge":
            counts[frame["counter"]] += frame["count"]
            need(1 <= frame["count"] <= 32,"Excess group precharge")
            need(frame["ops"] == worker.COST[frame["counter"]]*frame["count"],"Bad operation charge")
    need(
        counts == Counter(lift_frames[-1]["counts"])
        and source_frames[-1]["counts"] == catalog["counts"]
        and lift_frames[0]["carried"] == catalog["counts"]
        and lift_frames[-1]["operations"] == worker.STARTUP+sum(worker.COST[k]*c for k,c in counts.items()),
        "Bad scope totals or source-catalog carry"
    )
    by_log = {d["ordinal"]:d for d in job["deletion_logs"]}
    target = job["original"]["graph"]
    facts = Counter()
    for d in by_log.values():
        for reverse, arm in product((False,True),("D","S")):
            subset = [x for x in source_frames if x.get("log") == d["ordinal"]
                      and x.get("reverse") == reverse and x.get("arm") == arm]
            trace = score_trace(d["source"],subset,reverse,arm)
            options = [row for row in trace if len(row["options"]) == 48]
            facts["full_local_option_levels"] += len(options)
            facts["trace_levels"] += len(trace)
            facts["tied_score_pairs"] += sum(len(row["scores"])-len({tuple(x[:2]) for x in row["scores"]}) for row in trace)
            facts["qualified_reflections"] += sum(any(k[1]==1 for k in r["options"]) for r in trace)
            facts["qualified_qualifying_frontiers"] += sum(x["B"]>0 for row in trace for x in row["kept"])
    final = [row for row in source_frames if row["type"] == "final"]
    need(len(catalog["slots"]) == len(final), "Final catalog cardinality")
    for entry,row in zip(catalog["slots"],final):
        need(all(v==row[k] for k,v in entry.items()), "Final catalog detached from source testimony")
        d = by_log[entry["log"]]
        labels = entry["labels"]
        need(sorted(labels.values()) == list(range(len(d["source"]["names"]))), "Final names not bijective")
        realized = [abs(labels[u]-labels[v]) for u,v in d["source"]["edges"]]
        need(realized == row["old_weights"] and len(realized)-len(set(realized)) == row["delta"],
             "Old weights or defect false")
        supports = []
        for sec in row["sections"]:
            j = set(range(sec["block"][0]+1,sec["block"][1]+1))
            w = set(range(sec["child_block"][0]+1,sec["child_block"][1]+1)) if sec["child_block"] else set()
            for pair in sec["shell_pairs"]:
                a,b = (sec["edges"][ix] for ix in pair)
                a_interval = set(range(a[2]+1,a[3]+1))
                b_interval = set(range(b[2]+1,b[3]+1))
                support = a_interval ^ b_interval
                need(a[4]==b[4] and bool(a_interval & w) == bool(b_interval & w)
                     and support and support <= j-w, "Bad section-separation support")
            if sec["shell_pairs"]:
                supports.append(j-w)
        need(row["B"] == len(supports) and all(not a&b for a,b in combinations(supports,2)),
             "Wrong disjoint shell accounting")
    received = Counter()
    pending = None
    for row in lift_frames:
        kind = row["type"]
        if kind == "charge":
            need(pending is None, "More than one uncommitted group")
            pending = (row["source"], row["offset"], row["count"])
        if kind != "lifts":
            continue
        code = bytes.fromhex(row["codes"])
        need(pending == (row["source"],row["offset"],len(code)), "Missing lift precharge")
        pending = None
        slot = catalog["slots"][row["source"]]
        d = by_log[slot["log"]]
        menu = [(holes, assignment) for holes in combinations(range(len(target["names"])),len(d["removed"]))
                for assignment in permutations(d["removed"])]
        need(received[row["source"]] == row["offset"], "Missing or overlapping lift partition")
        for ordinal, emitted in enumerate(code,row["offset"]):
            holes, assignment = menu[ordinal]
            _, _, weights = inspect_literal(target,d["source"],slot["labels"],holes,assignment)
            hit = sorted(weights) == list(range(1,len(target["names"])))
            need((emitted==0)==hit,"False lift acceptance or rejection against literal oracle")
            if hit:
                complete_hits += 1
            if 0<emitted<64:
                first = next(t for t in range(1,len(target["names"])) if sum(w<=t for w in weights)!=t)
                need(first==emitted, "Wrong literal first-threshold failure")
        received[row["source"]] += len(code)
    need(pending is None,"Uncommitted final lift group")
    for slot in catalog["slots"]:
        d = by_log[slot["log"]]
        n = len(target["names"])
        need(received[slot["source"]] == (n if len(d["removed"]) == 1 else n*(n-1)),
             "Incomplete physical assignment enumeration")
    return {"charged":dict(counts),"positive":complete_hits,"oracle":dict(facts)}


def duplicate_fixture(base):
    base.mkdir()
    source = branched_fixture()["deletion_logs"][1]["source"]
    parts = worker.sections(source,False)
    path = base/"duplicated_option_trace.jsonl"
    writer = worker.Writer(path,1<<20)
    original = worker.options

    def duplicates(section, size):
        values = original(section,size)
        return [*values, values[0]]

    with patch.object(worker,"options",duplicates):
        # Select a nonsaturated level. The added entry tests Map equality; the
        # production grammar normally removes redundant singleton order flags.
        chosen = parts[1:]
        worker.beam(chosen,"S",{},writer)
    writer.terminal()
    writer.stream.close()
    changed_source = dict(source)
    changed_source["spine"] = source["spine"][1:]
    reference = sections_reference(source,False)[1:]
    expected = ref_candidates(reference,"S",inject_duplicates=True)
    observed = read_prefix(path)
    scores = [item for row in observed if row["type"]=="scores" for item in row["scores"]]
    need(any(x[2] is not None for x in scores)
         and [r["kept"] for r in observed if r["type"]=="frontier"] == [r["kept"] for r in expected],
         "Deduplication did not preserve the earliest canonical map")
    return {"levels":len(expected),"duplicate_proposals":sum(x[2] is not None for x in scores)}


def preliminary(base):
    complete = isolated_phase(branched_fixture(),base/"branch-oracle")
    elementary = [isolated_phase(job,base/job["job"].replace(":","-")) for job in elementary_fixtures()]
    check = complete["oracle"]
    need(check["full_local_option_levels"] and check["qualified_reflections"] and check["tied_score_pairs"]
         and check["qualified_qualifying_frontiers"],"Unrelated fixture missed a grammar branch")
    need(sum(x["positive"] for x in elementary)>0,"No elementary positive fixture")
    return {"branched":complete,"elementary":elementary,
            "duplicate":duplicate_fixture(base/"duplicates"),"literal":oracle_controls()}



def interrupt_fixture():
    spine = [f"qa:core:{i}" for i in range(4)]
    old = list(zip(spine,spine[1:]))
    leaves = []
    for u, counts in zip(spine,((4,2,1),(1,3),(2,4),(3,1))):
        old.extend((u,f"{u}:direct:{i}") for i in range(2))
        for i,count in enumerate(counts):
            branch = f"{u}:branch:{i}"
            old.append((u,branch))
            for j in range(count):
                leaf = f"{branch}:leaf:{j}"
                old.append((branch,leaf))
                leaves.append(leaf)
    target = graph(old,spine)
    return {
        "job":"qa-interrupt","original":{"graph":target},"baseline":False,
        "deletion_logs":[log(target,[leaves[i],leaves[-1-i]],spine,i) for i in range(8)]
    }


def ensure_denied(fn, clue):
    try:
        fn()
    except (ValueError, FileExistsError) as exc:
        need(clue.lower() in str(exc).lower(), f"Unexpected stale/exclusive result {exc}")
        return str(exc)
    raise AssertionError("Expected a stale/exclusive denial")


def verify_native(receipt, *, status="COMPLETE"):
    need(receipt["status"] == status, str(receipt))
    q = receipt["native"]["measured"]
    need(q["active_processes"]==0 and receipt["peak_sampled_job_active"] in (1,2,3),
         "Unexpected native active process or drain")
    need(q["peak_tree_commit"] <= 1<<30 and
         q["peak_tree_commit"] <= receipt["usage"]["combined_commit"] <= (1<<30)+(256<<20),
         "Bad worker/combined commitment readback")
    u = receipt["usage"]
    for f in ("read_bytes","write_bytes"):
        need(u[f] >= q[f], "Combined I/O omitted native worker")
    need(u["cpu_100ns"] >= q["user_100ns"]+q["kernel_100ns"],"Combined CPU omitted native worker")
    need(u["logs"] <= 2<<20 and u["raw"] <= 128<<20,"Native evidence exceeded limits")
    return receipt


def check_stale(run, files):
    reason = ensure_denied(lambda:run.checked_release(
        {"mode":"D398 initial","status":"RELEASED","checkpoint":"old"}, "live"),"stale")
    identity = {
        "mode":"D398 initial", "status":"RELEASED","checkpoint":"live", "files":files
    }
    with patch.object(run.subprocess,"check_output",return_value="live\n"), \
         patch.object(run,"bindings",return_value=files):
        run.checked_release(identity,"live")
        drift = ensure_denied(lambda:run.checked_release({**identity,"files":{}}, "live"),"identity drift")
    return {"stale":reason,"changed_binding":drift}


def run_complete(run, base, files):
    job = branched_fixture()
    directory = base/job["job"].replace(":","-")
    # A literal colon cannot be used in a Windows directory. Only the harmless
    # fixture job's outer name is changed; the actual named tree stays fixed.
    job["job"] = directory.name
    directory.mkdir()
    source = verify_native(run.contained(job,directory/"source","source",files))
    launch_args = json.loads((directory/"source"/"args.json").read_bytes())
    for k in ("job","output","engine","consumer"):
        need(Path(launch_args[k]).is_absolute(), "Relative path crossed the worker cwd boundary")
    need(not (directory/"lift").exists(), "Lift existed before source was sealed")
    catalog = run.terminal_catalog(directory,source)
    need(catalog["sha256"] == digest(catalog["path"]), "Catalog was not hashed")
    lift = verify_native(run.contained(job,directory/"lift","lift",files,
                                     prior=source["cumulative"],catalog=catalog))
    for k,v in source["cumulative"].items():
        total = max(v,lift["usage"][k]) if k=="combined_commit" else v+lift["usage"][k]
        need(lift["cumulative"][k]==total,"Combined phase accounting reset or mismerged")
    expected = run.residual_guards(source["cumulative"], None)
    need(lift["limits"] == expected and lift["limits"]["cpu_ms"] < source["limits"]["cpu_ms"]
         and lift["limits"]["wall_ms"] < source["limits"]["wall_ms"],"Phase guard was not debited")
    oracle = verify_scope(job,directory/"source",directory/"lift")
    need(oracle["positive"],"Native named fixture missed its positive control")
    snapshot = digest(directory/"source"/"native.json")
    exclusive = ensure_denied(lambda:run.contained(job,directory/"source","source",files),"exists")
    need(snapshot == digest(directory/"source"/"native.json"),"Exclusive path overwrote its receipt")
    # Exercise the same negotiated path with a corrupted post-seal identity.
    bad = dict(catalog,sha256="0"*64)
    drift = run.contained(job,directory/"tampered","lift",files,prior=source["cumulative"],catalog=bad)
    verify_native(drift,status="INVALID")
    need(b"identity drift" in (directory/"tampered"/"stderr.txt").read_bytes()
         and not (directory/"tampered"/"raw.jsonl").exists(), "Stale source crossed the lift generation barrier")
    return {"source":source,"lift":lift,"exclusive":exclusive,"drift":drift,"oracle":oracle,
            "absolute_child_paths":True}


def run_stopped(run, base, files):
    job = interrupt_fixture()
    directory = base/job["job"]
    directory.mkdir()
    source = verify_native(run.contained(job,directory/"source","source",files))
    catalog = run.terminal_catalog(directory,source)

    def stop_during_work(raw):
        if not raw.exists():
            return False
        with raw.open("rb") as inp:
            return b'"type":"lifts"' in inp.read(4096)

    phase = directory/"lift"
    interrupted = verify_native(run.contained(job,phase,"lift",files,
        prior=source["cumulative"],catalog=catalog,fixture_stop=stop_during_work),status="INCOMPLETE")
    need(interrupted["native"]["stop"]=="qualification interruption"
         and interrupted["native"]["exit_code"]!=0,"Native interruption was not exercised")
    ledger = read_prefix(phase/"raw.jsonl")
    need(ledger[0]["type"]=="job" and not any(r["type"]=="terminal" for r in ledger),
         "Incomplete fixture had a terminal scope")
    charged = committed = 0
    for row in ledger:
        if row["type"] == "charge":
            need(charged == committed and row["ops"] == row["count"]*worker.LIFT_COST,
                 "Interrupted prefix has overlapping charge")
            charged += row["count"]
        elif row["type"]=="lifts":
            committed += len(bytes.fromhex(row["codes"]))
            need(charged==committed,"Interrupted prefix crossed its charge")
    need(0<committed<=charged and charged-committed<=32,"Incorrect interrupted exposure")
    hard = base/"hard-wall"
    hard.mkdir()
    stopped = verify_native(run.contained(job,hard/"source","source",files,
                            limits={**run.GUARDS,"wall_ms":1}),status="INCOMPLETE")
    need(stopped["native"]["stop"]=="supervisor wall cutoff","Wall guard fixture did not execute")
    return {"interrupted":interrupted,"charged_lift_before_stop":charged,
            "committed_lift_before_stop":committed,"hard_wall":stopped}


def identities(run):
    files = {n:digest(TOOLS/n) for n in ("d398_worker.py","d398_run.py","d398_controls.py",
                                        "d397_worker.py","d397_run.py","v5_native.py")}
    files.update({n:digest(run.PYTHON.parent/n) for n in
                  ("python.exe","python312.dll","python312.zip","python312._pth")})
    files.update({"engine_graph.py":digest(APP/"engine_graph.py"),
                  "lcl.verify":digest(ROOT/"lcl/verify.py"),
                  "controller_python":digest(Path(sys.executable)),
                  "controller_python_dll":digest(Path(sys.executable).parent/"python313.dll")})
    return files


def main():
    import d398_run as run

    need(Path.cwd().resolve()==ROOT, "Run controls from the repository root")
    base = Path("runs")/("d398-controls-"+secrets.token_hex(6))
    base.mkdir()
    wall,cpu = time.monotonic(),time.process_time()
    files = identities(run)
    receipt = {
        "disposition":"PASS","scope":"Independent fixed qa fixtures only; no registered D398 words or predecessor replay.",
        "fixture_root":base.name, "files":files, "reference":preliminary(base),
        "complete":run_complete(run,base,files), "stopped":run_stopped(run,base,files),
        "stale_release":check_stale(run,files), "native_cpu_controller_s":time.process_time()-cpu,
        "support_wall_s":time.monotonic()-wall,
    }
    run.exclusive(base/"CONTROLS.json",receipt)
    print(json.dumps({"receipt":str(base/"CONTROLS.json"),"files":files,"status":"PASS"}))


if __name__ == "__main__":
    main()
