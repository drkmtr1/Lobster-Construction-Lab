"""Read-only SQLite custody and literal D396 receipts. No solver or V5 replay imports."""

import argparse
from collections import Counter, defaultdict, deque
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sys
import zipfile

from lcl_v5 import REPO, PRODUCTION, database, read_json, write_new

sys.path.insert(0, str(REPO))
from lcl.verify import verify_certificate, verify_graph


MAX_SHARD = 64 << 20


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def named(graph):
    return digest({"names": graph["names"], "spine": graph["spine"],
                   "edges": sorted(sorted(e) for e in graph["edges"])})


def lcl(graph):
    return {"vertices": graph["names"], "edges": graph["edges"], "spine": graph["spine"]}


def edges(graph):
    return {frozenset(e) for e in graph["edges"]}


def checked(graph, labels):
    r = verify_certificate(lcl(graph), labels)
    if not r["valid"]:
        raise ValueError(f"Unchanged LCL checker rejected {named(graph)}: {r['errors']}")


def adj(graph):
    a = {u: [] for u in graph["names"]}
    for u, v in graph["edges"]:
        a[u].append(v)
        a[v].append(u)
    return a


def map_operand(source, q):
    if set(source["names"]) == set(q["names"]) and edges(source) == edges(q):
        return {u: u for u in source["names"]}
    left, right = adj(source), adj(q)

    def centers(a):
        def far_path(seed):
            previous = {seed: None}
            queue = deque([seed])
            while queue:
                v = queue.popleft()
                for u in a[v]:
                    if u not in previous:
                        queue.append(u)
                        previous[u] = v
            path = []
            while v is not None:
                path.append(v)
                v = previous[v]
            return path
        path = far_path(far_path(next(iter(a)))[0])[::-1]
        return path[(len(path)-1)//2:len(path)//2+1]

    def code(a, v, p):
        return tuple(sorted(code(a, u, v) for u in a[v] if u != p))

    def walk(u, v, pu, pv, out):
        out[u] = v
        uc = sorted((code(left, t, u), t) for t in left[u] if t != pu)
        vc = sorted((code(right, t, v), t) for t in right[v] if t != pv)
        for (_, x), (_, y) in zip(uc, vc):
            walk(x, y, u, v, out)

    for u in centers(left):
        for v in centers(right):
            if code(left, u, None) == code(right, v, None):
                out = {}
                walk(u, v, None, None, out)
                if set(out) == set(left) and set(out.values()) == set(right) and len(out) == len(right):
                    if {frozenset(out[x] for x in e) for e in edges(source)} == edges(q):
                        return out
    raise ValueError("Anchor has no verified actual map to its smaller operand")


def collect(root, out, plan, prepared, expected_terminal=False):
    out.mkdir()
    summary = {}
    with closing(database(root)) as db:
        cid = plan["campaign"]
        campaign = dict(db.execute("SELECT * FROM campaigns WHERE id=?", (cid,)).fetchone())
        if expected_terminal and campaign["status"] != "complete":
            raise ValueError("Expected a completed V5 stream")
        manifest = json.loads(campaign["manifest"])
        assert all(manifest.get(k)==v for k,v in prepared["manifest"].items())
        write_new(out / "CAMPAIGN.json", {"campaign": campaign, "metrics": [dict(r) for r in db.execute(
            "SELECT * FROM metrics WHERE campaign=? ORDER BY seq", (cid,))]})
        jobs = [dict(r) for r in db.execute("SELECT * FROM jobs WHERE campaign=? ORDER BY ordinal", (cid,))]
        assert len(jobs) == len(prepared["jobs"])
        for job, frozen in zip(jobs, prepared["jobs"]):
            jid = job["id"]
            assert jid == frozen["id"] and job["cap"] == frozen["limit"]
            assert json.loads(job["payload"]) == frozen["payload"]
            path = out / f"{jid}.zip"
            count = size = 0
            with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=4) as z:
                z.writestr("job.json", canonical(job))
                for table in ("charges", "records"):
                    with z.open(table+".jsonl", "w") as w:
                        for row in db.execute(f"SELECT * FROM {table} WHERE campaign=? AND job=? ORDER BY seq", (cid,jid)):
                            raw = canonical(dict(row)) + b"\n"
                            size += len(raw)
                            if size > MAX_SHARD:
                                raise ValueError("Per-original custody shard exceeds fixed replay bound")
                            count += 1
                            w.write(raw)
            blob = path.read_bytes()
            summary[jid] = {"sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob),
                            "raw_bytes": size, "rows": count, "job_status": job["status"]}
    write_new(out / "INDEX.json", summary)
    return summary


def old_triplets(q, marks, labels):
    a = adj(q)
    out = {}
    for u in q["names"]:
        if u in marks:
            continue
        assert len(a[u]) == 1 and a[u][0] in marks
        host = a[u][0]
        out[labels[u]] = (abs(labels[u]-labels[host]), host)
    return out


def cycle_receipt(base, free, bad):
    assert sorted(d for d,_ in base.values()) == sorted(d for d,_ in free.values())
    reverse = {d:x for x,(d,_) in base.items()}
    permutation = {x:reverse[d] for x,(d,_) in free.items()}
    seen = set()
    cycles = []
    net = Counter()
    for x in sorted(base):
        if x in seen:
            continue
        cycle = []
        y = x
        while y not in seen:
            seen.add(y)
            cycle.append(y)
            y = permutation[y]
        assert y == x
        if len(cycle) == 1 and base[x] == free[x]:
            assert x not in bad
            continue
        delta = Counter()
        for row in cycle:
            delta[base[row][1]] -= 1
            delta[free[row][1]] += 1
        net.update(delta)
        cycles.append({"rows": cycle, "old": [base[r] for r in cycle], "new": [free[r] for r in cycle],
                       "signed_quota": {k:v for k,v in delta.items() if v}, "old_guard_conflicts": sorted(bad.intersection(cycle))})
    assert not any(net.values())
    return cycles


def context(r, sources, q, *, outcome=False):
    rid = r["source_original"] if outcome else sources[r["source_id"]]["original_id"]
    marks = r["marks"] if outcome else r["placement"]
    return (r["original_id"], tuple(r["removed"]), rid, tuple(sorted(marks.items())),
            r["omitted"], tuple(r["cuts"]), tuple(r["assignment"]), tuple(r.get("anchor_ids", ())),
            r.get("context_index"), r["arm"])


def qualify_receipt(target, graph, row, sources):
    s = sources[row["source_id"]]
    q = graph[s["original_id"]]
    m = row["mapping"]
    removed = set(row["removed"])
    assert set(m) == set(q["names"]) and len(set(m.values())) == len(m)
    assert set(m.values()) == set(target["names"])-removed
    assert {frozenset(m[u] for u in e) for e in edges(q)} == {e for e in edges(target) if not e & removed}
    local = {m[u]:v for u,v in s["labels"].items()}
    cuts = row["cuts"]
    assert len(cuts) == len(removed) and cuts == sorted(cuts) and set(row["assignment"]) == removed
    assert all(type(c) is int and 0 <= c <= len(local) for c in cuts)
    labels = {u:x+sum(x>=c for c in cuts) for u,x in local.items()}
    labels.update({u:c+i for i,(u,c) in enumerate(zip(row["assignment"], cuts))})
    assert labels == row["labels"] and len(labels) == len(target["names"])
    if row["kind"] == "lift":
        checked(target, labels)
    else:
        x = row["collision"]
        assert len(x["edges"]) == 2 and frozenset(x["edges"][0]) != frozenset(x["edges"][1])
        for u,v in x["edges"]:
            assert frozenset((u,v)) in edges(target) and abs(labels[u]-labels[v]) == x["weight"]
    return local


def read_shard(path, receipt):
    raw = path.read_bytes()
    assert len(raw) == receipt["bytes"] and hashlib.sha256(raw).hexdigest() == receipt["sha256"]
    with zipfile.ZipFile(path) as z:
        assert len(z.namelist()) == 3 and set(z.namelist()) == {"job.json", "records.jsonl", "charges.jsonl"}
        assert sum(z.getinfo(x).file_size for x in ("records.jsonl","charges.jsonl")) == receipt["raw_bytes"] <= MAX_SHARD
        return (json.loads(z.read("job.json")),
                [json.loads(x) for x in z.read("records.jsonl").splitlines()],
                [json.loads(x) for x in z.read("charges.jsonl").splitlines()])


def analyze(folder, out, prepared):
    summary = {}
    anchors = []
    structural = []
    capsule = read_json(folder / "CAMPAIGN.json")
    cid = capsule["campaign"]["id"]
    index = read_json(folder / "INDEX.json")
    for f in prepared["jobs"]:
        target = f["payload"]["original"]["graph"]
        ti = f["payload"]["original"]["id"]
        assert named(target) == ti and verify_graph(lcl(target))["valid"]
        job, rows, charges = read_shard(folder / (f["id"] + ".zip"), index[f["id"]])
        assert job["campaign"] == cid and len(rows)+len(charges)==index[f["id"]]["rows"]
        attempts = {ch["seq"]:ch for ch in charges}
        assert len(attempts)==len(charges) and all(ch["campaign"]==cid and ch["job"]==f["id"] for ch in charges)
        assert all(row["campaign"]==cid and row["job"]==f["id"]
                   and attempts[row["attempt"]]["state"]=="committed" for row in rows)
        assert [r["seq"] for r in rows] == sorted(set(r["seq"] for r in rows))
        assert json.loads(job["payload"]) == f["payload"]
        assert job["spent"] == sum(ch["used"] for ch in charges if ch["state"] != "reserved")
        assert job["cap"] == f["limit"] and sum(ch["used"] if ch["state"]!="reserved" else ch["reserved"] for ch in charges) <= job["cap"]
        cursor = json.loads(job["cursor"])
        operands = {ti:target}
        sc = {}
        sequence = {}
        records = []
        direct = Counter()
        for row in rows:
            body = json.loads(row["body"])
            v = body["data"]
            if body["table"] == "originals":
                assert named(v["graph"]) == v["id"] and verify_graph(lcl(v["graph"]))["valid"]
                assert v["id"] not in operands or operands[v["id"]] == v["graph"]
                operands[v["id"]] = v["graph"]
            elif body["table"] == "records":
                records.append(v)
                assert v["id"] == digest({k:x for k,x in v.items() if k!="id"})
                sequence.setdefault(v["id"], (row["seq"], row["attempt"], body.get("stage")))
                if v["kind"] in ("source","witness","repair"):
                    checked(operands[v["original_id"]], v["labels"])
                    if v["kind"]=="source":
                        sc[v["id"]] = v
                    elif v["original_id"] == ti:
                        direct[body.get("stage", "none")] += 1
        by_context = defaultdict(list)
        plain = defaultdict(dict)
        tally = Counter()
        for v in records:
            kind = v["kind"]
            tally[kind] += 1
            if kind in ("lift", "collision"):
                actual = qualify_receipt(target, operands, v, sc)
                d = v["removed"]
                type_ = "one leaf" if len(d)==1 else "terminal arm" if frozenset(d) in edges(target) else "two leaves"
                if kind=="lift":
                    tally[f"lift {type_}"] += 1
                    if len(d)==2:
                        tally["coincident" if v["cuts"][0]==v["cuts"][1] else "distinct"] += 1
                if v["method"] == "fixed-source cut":
                    p = (v["source_id"], tuple(d), tuple(v["assignment"]), tuple(sorted(v["mapping"].items())))
                    plain[p].setdefault(kind,v)
                if kind=="lift" and v["method"] in ("fixed paired allocation", "free paired allocation"):
                    assert set(v["mapping"]) == set(actual) and all(u==w for u,w in v["mapping"].items())
                    assert type(v["context_index"]) is int
                    by_context[context(v,sc,operands)].append((v,actual))
            elif kind in ("exhausted","incomplete") and v.get("fixed_pairs") is not None:
                assert type(v["context_index"]) is int
                by_context[context(v,sc,operands,outcome=True)].append((v,None))
        for d in plain.values():
            if set(d)=={"lift","collision"}:
                structural.append({"job":f["id"],"original":ti,"fixed_source":d["lift"]["source_id"],
                                   "positive":d["lift"],"adverse":d["collision"]})
        for key, hits in by_context.items():
            free = [(v,l) for v,l in hits if v.get("method") == "free paired allocation"]
            fixed = [v for v,l in hits if v.get("method") == "fixed paired allocation"]
            outcomes = [v for v,l in hits if v["kind"] in ("incomplete","exhausted")]
            anchor = key[7]
            if not free or len(anchor)!=1 or key[4] is not None:
                continue
            s = sc[anchor[0]]
            assert s["origin"]=="independent-search" and not s["parents"] and s["selected_before_target"] is True
            assert sequence[s["id"]][2] == "sources"
            v, labels = free[0]
            assert all(sequence[s["id"]][:2] < sequence[w["id"]][:2] for w,_ in hits)
            q = operands[key[2]]
            transport = map_operand(operands[s["original_id"]],q)
            base = {transport[u]:y for u,y in s["labels"].items()}
            assert all(base[u]==y for u,y in v["placement"].items())
            b = old_triplets(q,v["placement"],base)
            a = old_triplets(q,v["placement"],labels)
            for x in fixed + outcomes:
                assert x["fixed_pairs"] == {str(u):d for u,(d,_) in b.items()}
            crosses = lambda x,y: sum((x<c)!=(y<c) for c in v["cuts"])
            delta = {abs(labels[u]-labels[w]):crosses(labels[u],labels[w]) for u,w in q["edges"]}
            bad = {x for x,(d,h) in b.items() if crosses(x,base[h])!=delta[d]}
            cs = cycle_receipt(b,a,bad)
            cut = lambda x:x+sum(x>=c for c in v["cuts"])
            bound = {u:cut(x) for u,x in v["placement"].items()}
            bound.update({u:v["cuts"][i]+i for i,u in enumerate(v["assignment"])})
            taken = {abs(bound[u]-bound[w]) for u,w in target["edges"] if u in bound and w in bound}
            hosts = Counter(h for _,h in b.values())
            empty = [x for x,(d,_) in b.items() if not any(
                abs(x-base[h])==d and abs(cut(x)-cut(base[h])) not in taken for h in hosts)]
            anchors.append({"job":f["id"],"context":key,"free":v["id"],"fixed_success":[w["id"] for w in fixed],
                            "fixed_outcomes":[{"id":w["id"],"kind":w["kind"],"visited":w["visited"]} for w in outcomes],
                            "independent_anchor":s["id"],"physical_map":transport,"exact_empty_fixed_rows":empty,
                            "crossing_word":delta,"cycles":cs})
        summary[f["id"]]={"spent":job["spent"],"status":job["status"],"tallies":dict(tally),
                          "direct":dict(direct),"stage_account":cursor.get("account",{}),
                          "charges":dict(Counter(x["state"] for x in charges))}
    write_new(out, {"jobs":summary,"matched_anchor_fibers":anchors,"matched_cut_only":structural,
                    "classification":"PROVISIONAL. Literal audit and exact local deductions, no replay of candidate enumeration."})
    return {"jobs":len(summary),"matched_cut":len(structural),"anchored_free":len(anchors),
            "exact_fixed_empty_rows":sum(bool(x["exact_empty_fixed_rows"]) for x in anchors),
            "nontrivial_cycles":sum(any(len(c["rows"])>1 for c in x["cycles"]) for x in anchors)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("control", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    plan = read_json(args.control / "PLAN.json")
    prepared = read_json(args.control / "FROZEN.json")
    if hashlib.sha256((args.control/"FROZEN.json").read_bytes()).hexdigest()!=plan["frozen_sha256"]:
        raise ValueError("Frozen roster changed")
    collect(PRODUCTION.resolve(), args.out, plan, prepared)
    print(json.dumps(analyze(args.out, args.out / "SYNTHESIS_DATA.json", prepared)))


if __name__ == "__main__":
    main()
