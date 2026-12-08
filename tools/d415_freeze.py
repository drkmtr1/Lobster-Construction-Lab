"""Freeze only the positive frame coordinates from verified D414 custody."""
import argparse
from collections import Counter
from math import factorial, prod
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT,digest,require,wire
from d403_run import sha
from d414_blocks import canonical
from d414_worker import TAPE
from d415_chambers import chambers

DOC=ROOT/"evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY"
OLD=ROOT/"evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS"
PRIOR=ROOT/"runs/d414-blocks-a21e"
PURPOSE="D415 frozen D414-positive frame chambers"
FIXTURE="D415 disposable exact chamber controls"
LIMITS=dict(vectors=43,assignments=43,chambers=1333,rows=1_000_000,ops=100_000_000,checks=43)
TOTALS=dict(vectors=12_000,assignments=1000,chambers=31_000,rows=25_000_000,ops=2_000_000_000,checks=1500)


def ordinal_frame(row, job, ordinal):
    if job["lane"]=="A":
        require(ordinal==0,"Fixed frame ordinal")
        f=row["frames"][job["index"]]
        return f["order"],f["sides"]
    m=len(row["quota"])
    rank,bits=divmod(ordinal,1<<(m-1))
    require(rank%4==job["index"] and rank<factorial(m),"Ordinal outside B shard")
    unused=list(range(m))
    order=[]
    for k in reversed(range(m)):
        i,rank=divmod(rank,factorial(k))
        order.append(unused.pop(i))
    lead=order[0]
    a=row["model"]["groups"][lead]
    sides=[int(x) for x in format(bits,f"0{m-1}b")]
    sides.insert(lead,int(a["host"]>a["mate"]))
    require(tuple(sides)==canonical(row["model"],order,sides)
            and not any(list(x["order"])==order and list(x["sides"])==sides for x in row["frames"]),
            "Old canonical frame or disjoint-lane identity changed")
    return order,sides


def bounds(row, positive):
    n=len(row["original"]["vertices"])
    m=len(row["quota"])
    c=tuple(chambers(row["quota"]))
    a=positive["paid"]
    v=prod(q+1 for q in row["quota"])
    tests=a*2*(m-1)*(1+sum(1+len(x) for x in c))
    return dict(vectors=v,assignments=a,chambers=a*len(c),rows=tests,
                ops=20_000+128*m*m+v*128*m+a*(64*n+128*m*m)+tests*48,checks=a)


def summarize(rows,jobs):
    aggregate=Counter()
    for job in jobs:
        bound=bounds(rows[job["role"]],job)
        require(job["bounds"]==bound and all(bound[k]<=v for k,v in LIMITS.items()),"Frozen per-job bound")
        aggregate.update(bound)
    require(all(aggregate[k]<=v for k,v in TOTALS.items()),"Frozen aggregate envelope")
    return dict(aggregate)


def freeze():
    custody=json.loads((OLD/"CUSTODY_I.json").read_bytes())["objects"]
    def checked(p):
        raw=p.read_bytes()
        meta=custody[p.relative_to(ROOT).as_posix()]
        from hashlib import sha256
        require(len(raw)==meta["bytes"] and sha256(raw).hexdigest()==meta["sha256"],"Altered D414 retained bytes")
        return raw
    prior=json.loads(checked(PRIOR/"FROZEN.json"))
    output=json.loads((OLD/"RESULTS.json").read_bytes())
    expected={j["key"]:j for j in output["jobs"]}
    jobs=[]
    for j in prior["jobs"]:
        p=PRIOR/"I"/j["key"]
        receipt_raw=checked(p/"RECEIPT.json")
        report=json.loads(receipt_raw)
        raw=checked(p/"FRAMES.bin")
        require(report["status"]=="COMPLETE" and report["completed"]==j["count"]
                and sha(p/"FRAMES.bin")==report["tape"]==expected[j["key"]]["tape_sha256"]
                and custody[(p/"RECEIPT.json").relative_to(ROOT).as_posix()]["sha256"]==expected[j["key"]]["receipt_sha256"],
                "Historical tape boundary")
        row=prior["rows"][j["role"]]
        for ordinal,flags,natural,paid,support in TAPE.iter_unpack(raw):
            if not paid:
                continue
            order,sides=ordinal_frame(row,j,ordinal)
            record=dict(key=f"p{len(jobs):03d}",role=j["role"], prior_key=j["key"],ordinal=ordinal,
                        lane=j["lane"], flags=flags,natural=natural,paid=paid,support=support,
                        order=order,sides=sides,tape=report["tape"],receipt=expected[j["key"]]["receipt_sha256"])
            record["bounds"]=bounds(row,record)
            jobs.append(record)
    rows=prior["rows"]
    require(len(jobs)==397 and len(rows)==18 and sum(j["paid"] for j in jobs)==872
            and len({(j["role"],tuple(j["order"]),tuple(j["sides"])) for j in jobs})==397,"Frozen positive menu changed")
    return dict(purpose=PURPOSE,rows=rows,jobs=jobs,bounds=summarize(rows,jobs),
                prior_sha=sha(PRIOR/"FROZEN.json"))


def public(f):
    rows=[(r if not r["private"] else {k:r[k] for k in
           ("role","original_role","original_id","matching_sha","private")}) for r in f["rows"]]
    jobs=[(j if not f["rows"][j["role"]]["private"] else {k:j[k] for k in
          ("key","role","prior_key","lane","flags","natural","paid","tape","receipt","bounds")}) for j in f["jobs"]]
    return f | dict(rows=rows,jobs=jobs,local_freeze_sha256=digest(f))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("local",type=Path)
    p.add_argument("public",type=Path)
    args=p.parse_args()
    require(args.local.resolve().is_relative_to(ROOT/"runs"),"Private full freeze must remain local")
    f=freeze()
    for output,value in ((args.local,f),(args.public,public(f))):
        with output.open("xb") as s:
            s.write(wire(value))
