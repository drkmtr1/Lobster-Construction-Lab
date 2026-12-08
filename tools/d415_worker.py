"""One checkpointable D415 positive-frame job, contained by the native lease."""
from collections import Counter
import hashlib
from pathlib import Path
import sys
import time

if __name__=="__main__" and sys.stdin.buffer.readline()!=b"contained\n":
    raise RuntimeError("Both native Job assignments required")
sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_signed import graph_id, require, wire
from d409_worker import Meter,verified
from d409_aux import Limit
from d414_blocks import Frame,build,vectors
from d414_worker import exact_palette
from d415_chambers import chambers,projection,chamber_rows,failure
from d415_freeze import FIXTURE,LIMITS,PURPOSE,bounds
from lcl.verify import verify_certificate


class FrameMeter(Meter):
    def guard(self):
        if (self.out/"pause").exists() or (self.out.parent/"pause").exists():
            raise Limit("native-orderly-pause")
        span=self.elapsed()
        if span["cpu"]>=110:
            raise Limit("job-CPU-guard")
        if span["wall"]>=275:
            raise Limit("job-wall-guard")


def execute(row, job, out, identity, fixture):
    cap=job["bounds"] if fixture in ("science","union") else (LIMITS|({"vectors":0} if fixture=="cap" else {}))
    meter=FrameMeter(out,cap)
    n=len(row["original"]["vertices"])
    model=build(row["original"],row["matching"])
    quota=row["quota"]
    require(graph_id(row["original"])==row["original_id"] and wire(model)==wire(row["model"])
            and quota==[len(g["leaves"]) for g in model["groups"]]
            and n<=40 and sum(quota)<=5,"Changed actual original or group support")
    m=len(quota)
    if fixture=="science":
        require(job["bounds"]==bounds(row,job),"Changed exact per-job budget")
    frame=Frame(model,job["order"],job["sides"])
    active=tuple(i for i,r in enumerate(quota) if r)
    menu=tuple(chambers(quota))
    found={}
    outcome=[]
    reason=None
    cursor=dict(vectors=0,assignments=0,chamber=None)
    try:
        meter.charge(ops=20_000+128*m*m)
        if fixture in ("guard","force","memory"):
            (out/"ready").write_bytes(b"fixture\n")
            if fixture=="force":
                (out/"force_ready").touch()
            if fixture=="memory":
                try:
                    bytearray(1100*2**20)
                except MemoryError:
                    (out/"memory_denied").touch()
                else:
                    raise RuntimeError("Native job failed to deny hard commitment")
            else:
                while True:
                    time.sleep(.02)
                    meter.guard()
        actual=frame.compile(quota)
        observed=0
        for x in vectors(quota):
            meter.charge(vectors=1,ops=128*m)
            paid=actual.payments(x)
            cursor["vectors"]+=1
            if not exact_palette(actual,paid):
                continue
            observed+=1
            pi=tuple(actual.index[w] for w in paid)
            if pi in found:
                found[pi]["multiplicity"]+=1
            else:
                found[pi]=dict(pi=pi,x=x,multiplicity=1,payments=paid)
        require(observed==job["paid"],"D414 paid-vector identity mismatch")
        for entry in found.values():
            meter.charge(assignments=1,checks=1,ops=64*n+128*m*m)
            pi=entry["pi"]
            labels=frame.labels(quota,entry["x"])
            verdict=verify_certificate(row["original"],labels,row["original_id"])
            require(verdict["valid"],"Actual original rejected")
            rows=projection(frame,active,pi)
            meter.charge(rows=len(rows),ops=len(rows)*48)
            require(all(sum(a[j]*quota[r] for j,r in enumerate(active))<=b for a,b,_,_ in rows),
                    "Projected domain omitted its certified actual quota")
            evaluations=[]
            for i,blocks in enumerate(menu):
                cursor["chamber"]=i
                nrows=len(rows)*(1+len(blocks))
                meter.charge(chambers=1,rows=nrows,ops=48*nrows)
                mark=chamber_rows(rows,active,blocks)
                evaluations.append(dict(blocks=blocks,rows=mark,fail=failure(mark)))
            outcome.append(entry|dict(labels=labels,original_weights=verdict["edge_differences"],
                                      rows=rows,chambers=evaluations))
            cursor["assignments"]+=1
        cursor["chamber"]=None
    except Limit as stop:
        reason=str(stop)
    receipt=dict(key=job["key"],original_id=row["original_id"],role=row["role"],
                 identity=identity,active=active,cursor=cursor,status="COMPLETE" if reason is None else "INCOMPLETE",
                 reason=reason,counters=dict(meter.total),assigned=outcome,elapsed=meter.elapsed())
    raw=wire(receipt)
    require(len(raw)<=2**20,"Exact static scientific receipt envelope")
    with (out/"RECEIPT.json").open("xb") as h:
        h.write(raw)


if __name__=="__main__":
    ro,identity,output,idx,fi=sys.argv[1:]
    f,out=Path(ro),Path(output)
    require(f.is_absolute() and out.is_absolute() and out==Path.cwd(),"Bound exclusive paths required")
    data=verified(f,identity)
    require(data["purpose"]==(PURPOSE if fi=="science" else FIXTURE),"Fixture and science cannot mix")
    job=data["jobs"][int(idx)]
    execute(data["rows"][job["role"]],job,out,identity,fi)
