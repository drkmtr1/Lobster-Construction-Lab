"""Bind exactly the D413 original/matching and independently supplied strong frames."""
import argparse
from collections import Counter
from math import factorial, prod
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from d403_signed import ROOT, digest, require, wire
from d409_worker import verified
from d414_blocks import build, source_frame

PURPOSE = "D414 frozen matched-star blocks, strong frames and literal order-side shards"
FIXTURE = "D414 disposable matched-star qualification"
DOC = ROOT / "evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS"
PRIOR = ROOT / "runs/d413-donors-0e73/FROZEN.json"
PRIOR_SHA = "c80517211bed2e010900185f0dc9342bbd559826d980adbd798610b3945667cf"
PRIOR_DOC = ROOT / "evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION"
B_ORIGINS = {"F12", "CPS462", "C1", "C2"}
LIMITS = dict(frames=100_000, vectors=4_000_000, differences=40_000_000,
              transitions=1_000_000_000, checks=16)
TOTALS = dict(frames=1_500_000, vectors=60_000_000, differences=500_000_000,
              transitions=10_000_000_000, checks=1500)


def permutation_ordinal(order):
    unused = list(range(len(order)))
    rank = 0
    for x in order:
        i = unused.index(x)
        unused.pop(i)
        rank += i * factorial(len(unused))
    return rank


def frame_cost(m):
    return 128 + 64*m + 40*m*m


def vector_cost(m):
    return 40 + 24*(m-1)


def preflight(row, count, n, *, check_limit=16):
    m = len(row["model"]["groups"])
    active = sum(r > 0 for r in row["quota"])
    n_vectors = count * (1 + 2 * active + prod(r+1 for r in row["quota"]))
    # Includes named reconstruction and two literal checker passes, with ample fixed setup headroom.
    return dict(frames=count, vectors=n_vectors, checks=check_limit,
                differences=(n_vectors+count*(2+active))*(m-1) + 3*(n-1)*check_limit,
                transitions=10_000 + count*frame_cost(m) + n_vectors*vector_cost(m)
                + check_limit*(48*n+96))


def tasks_for(rows):
    jobs = []
    for i, row in enumerate(rows):
        n, m = len(row["original"]["vertices"]), len(row["model"]["groups"])
        for j, fixed in enumerate(row["frames"]):
            jobs.append(dict(key=f"{i:02d}-A{j:02d}", role=i, lane="A", index=j,
                             count=1, raw=1, bounds=preflight(row, 1, n)))
        if row["original_role"] in B_ORIGINS:
            require(m <= 7, "Released role exceeds issued group limit")
            overlaps = Counter(permutation_ordinal(x["order"])%4 for x in row["frames"])
            per = 2**(m-1)
            for s in range(4):
                raw = len(range(s, factorial(m), 4)) * per
                count = raw - overlaps[s]
                jobs.append(dict(key=f"{i:02d}-B{s}", role=i, lane="B", index=s,
                                 count=count, raw=raw, bounds=preflight(row,count,n)))
    return jobs


def freeze():
    prior = verified(PRIOR, PRIOR_SHA)
    outcome = json.loads((PRIOR_DOC / "RESULTS.json").read_bytes())
    require(outcome["totals"]["distinct_orders"] == 49, "Accepted order inventory changed")
    rows = []
    for old in prior["roles"]:
        require(old["duplicate_of"] is None, "Expected actual 18 distinct roles")
        original, matching = old["original"], old["matching"]
        model = build(original, matching)
        quota = [len(g["leaves"]) for g in model["groups"]]
        require(model["original_id"] == old["id"] and sum(quota) == old["model"]["h"] <= 5
                and 1 < len(original["vertices"]) <= 40, "Actual original identity or envelope changed")
        frames = []
        for a in old["attempts"]:
            if a["duplicate_of"] is not None:
                continue
            origin = a["index"]
            order, sides = source_frame(model, a["order"])
            if a["reuse"]:
                reuse = a["reuse"]
                verified(ROOT/reuse["path"]/"RECEIPT.json", reuse["receipt_sha256"])
                from d403_run import sha
                require(sha(ROOT/reuse["path"]/"JOURNAL.jsonl") == reuse["journal"], "D412 custody mismatch")
            frames.append(dict(order=order, sides=sides, D413_order=origin,
                               D413_order_sha=digest(a["order"]),
                               reuse=a["reuse"]))
        require(len({(f["order"],f["sides"]) for f in frames}) == len(frames),
                "Unexpected duplicate strong frame in one matching")
        rows.append({k:old[k] for k in ("role","original_role","original","matching","matching_sha","private")}
                    | dict(original_id=old["id"], model=model, quota=quota, frames=frames))
    jobs = tasks_for(rows)
    totals = Counter()
    for job in jobs:
        require(all(v <= LIMITS[k] for k,v in job["bounds"].items()), f"Preflight shard exceeds envelope: {job['key']}")
        totals.update(job["bounds"])
    require(len(rows)==18 and len({j["original_id"] for j in rows})==9
            and len(jobs)==81 and sum(j["lane"]=="A" for j in jobs)==49
            and sum(j["lane"]=="B" for j in jobs)==32
            and all(v<=TOTALS[k] for k,v in totals.items()), "Aggregate scientific envelope changed")
    return dict(purpose=PURPOSE, prior_sha=PRIOR_SHA, rows=rows, jobs=jobs, bounds=dict(totals),
                control=prior["control"], outside=["F15 resolved by F14 same-original h=0 control","CPS880 outside"])


def public(record):
    rows = []
    for row in record["rows"]:
        if row["private"]:
            rows.append({k:row[k] for k in ("role","original_role","original_id","matching_sha","private")}
                        | dict(m=len(row["quota"]), h=sum(row["quota"]),
                               active=sum(x>0 for x in row["quota"]), frame_hash=digest(row["frames"])))
        else:
            rows.append(row)
    return record | dict(rows=rows, local_freeze_sha256=digest(record),
                         control={"role":"F14","original_id":record["control"]["id"],"scope":"D413 h=0 control, outside science"})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("local", type=Path)
    p.add_argument("public", type=Path)
    args = p.parse_args()
    require(args.local.resolve().is_relative_to(ROOT/"runs"), "Literal freeze must stay local")
    data = freeze()
    for path, record in ((args.local, data), (args.public, public(data))):
        with path.open("xb") as out:
            out.write(wire(record))
