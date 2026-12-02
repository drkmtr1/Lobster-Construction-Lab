"""One bounded frozen-input primary and oracle pair. No quotient generation."""
from lcl.verify import verify_certificate
from research.d311_global_release import oracle, primary

PRIMARY = dict(gaps=14,pairs=1008,generated=8_000_000,expanded=8_000_000,allocations=2_500_000,
               events=55_000_000,cpu_seconds=102,wall_seconds=212)
AUDIT = dict(gaps=14,pairs=1008,generated=12_000_000,expanded=12_000_000,allocations=2_500_000,
             events=88_000_000,cpu_seconds=102,wall_seconds=212)


def execute(row,stream,item,meter,first=PRIMARY,second=AUDIT):
    work = primary.Budget(meter,first)
    check = primary.Budget(meter,second)
    out = {k:item.get(k) for k in ("key","ordinal","role","stream","original_digest","quotient_digest","result","audit")}
    data, review = {}, {"witness_checks":0,"differences":0}
    out.update(primary=data,audit_result=review, primary_counts=work.tally,audit_counts=check.tally)
    def retain(witness):
        check.where = {"gap":witness["gap"],"pair":witness["pair"],"step":"independent witness audit"}
        review["differences"] += oracle.audit_witness(row,stream,item,witness,check)
        review["witness_checks"] += 1
    try:
        if item["role"]=="positive":
            witness = item["local"]
            m = len(item["f"])
            work.tick(30*m)
            meter.named += 1
            if not verify_certificate(row["original"],witness["labels"],row["original_digest"])["valid"]:
                raise ValueError("old local positive is not a literal global incumbent")
            out["known_feasible_gap"] = witness["gap"]
        primary.run(row,stream,item,work,data,retain)
        oracle.check(row,stream,item,data,check,review)
        check.tick(20+6*sum(len(g["geometry"])+1 for g in data["gaps"]))
        out["status"] = "complete"
        witnessed = [g["best"] for g in data["gaps"] if g["best"]]
        if item["role"]=="positive" and min((w["outside_changed"] for w in witnessed), default=-1)!=0:
            raise ValueError("complete global search conflicts with known local lift")
        for key,gaps in (("all",data["gaps"]),("endpoint",[g for g in data["gaps"] if g["gap"] in (0,len(item["f"]))])):
            best = [g["best"] for g in gaps if g["best"]]
            out[key] = dict(distinct_core=sum(len(g["geometry"]) for g in gaps),
                            parity_valid=sum(x[2]!="parity" for g in gaps for x in g["geometry"]),
                            feasible=sum(x[2]=="positive" for g in gaps for x in g["geometry"]),
                            minimum=min((w["outside_changed"] for w in best),default=None),
                            best_gap=min(best,key=lambda w:w["outside_changed"])["gap"] if best else None)
    except primary.StopInput as stop:
        cap, running = stop.args
        out.update(status="INCOMPLETE", cap=cap,
                   phase="primary" if running is work else "audit", interrupted=running.where)
    return out
