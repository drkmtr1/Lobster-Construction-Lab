"""Bind the D310 originals and only the already retained ordinal operands."""
from pathlib import Path
from lcl.verify import verify_certificate
from research.d310_core_edge_split import audit as old_audit, cohort as old_cohort

OLD = Path("evidence/validation/D310_CORE_EDGE_SPLIT")


def roster(meter):
    manifest, ms, _ = meter.read(OLD/"MANIFEST.json")
    identities = {a["path"]: a["sha256"] for a in manifest["artifacts"]}
    def frozen(p):
        return meter.read(p, identities[p.as_posix()])
    rows, rs, _ = frozen(OLD/"ORIGINALS.json")
    if old_audit.audit_roster(rows, meter.charge) != 38:
        raise ValueError("actual frozen quotient roster")
    inputs = []
    skipped = []
    for row in rows:
        for stream in row["streams"]:
            folder = OLD/"science-001"/("science-"+stream["id"])
            result, result_hash, _ = frozen(folder/"RESULT.json")
            audit, audit_hash, _ = frozen(folder/"AUDIT.json")
            if result["termination"] == "INCOMPLETE":
                if result["records"]:
                    raise ValueError("historical incomplete scope")
                skipped.append(stream["id"])
                continue
            records = result["records"]
            if (result["termination"] != "both retained" or
                    not {"positive","negative"} <= set(records) <= {"positive","negative","contrast"} or
                    result["original"] != row["id"] or result["stream"] != stream["id"] or
                    result["original_digest"] != row["original_digest"] or result["quotient_digest"] != stream["digest"] or
                    audit["stream"] != stream["id"] or
                    (records.get("contrast") and records["contrast"]["ordinal"] != records["positive"]["ordinal"])):
                raise ValueError("exact first local roles")
            for role in ("negative", "positive"):
                record = records[role]
                if (audit["checks"][role]["ordinal"] != record["ordinal"] or
                        audit["checks"][role]["full"] != (role == "positive")):
                    raise ValueError("source audit role")
                inputs.append({"key": stream["id"]+"-"+role, "original": row["id"],
                               "stream": stream["id"], "role": role, "ordinal": record["ordinal"],
                               "f": record["quotient"], "result": result_hash, "audit": audit_hash,
                               "quotient_digest": stream["digest"], "original_digest": row["original_digest"],
                               "local": record["full"]})
    if (len(inputs) != 72 or len({(x["stream"], x["ordinal"]) for x in inputs}) != 72 or
            skipped != ["C4-2-e1", "C4-2-e5"]):
        raise ValueError("exact archived input envelope")
    return {"rows": rows, "inputs": inputs, "source_originals": rs, "source_manifest": ms,
            "skipped": skipped}


def get(bundle, key):
    item = next(x for x in bundle["inputs"] if x["key"] == key)
    row = next(x for x in bundle["rows"] if x["id"] == item["original"])
    stream = next(x for x in row["streams"] if x["id"] == item["stream"])
    if (item["quotient_digest"] != stream["digest"] or item["original_digest"] != row["original_digest"] or
            not verify_certificate(stream["quotient"], item["f"], stream["digest"])["valid"]):
        raise ValueError("frozen actual quotient label binding")
    return row, stream, item


def fixtures():
    first, path, collision, zero = old_cohort.fixtures()
    path10 = old_cohort.make_row("Fpath10", tuple(f"x{k}" for k in range(1,9)),
                                  tuple((f"x{k}",f"x{k+1}") for k in range(1,8)),
                                  (1,0,0,0,0,0,0,1),tuple(f"x{k}" for k in range(1,9)))
    rows = [first,path,collision,zero,path10]
    operands = [
        (first, 0, {"merge:1":0, "leaf:u:1":1, "leaf:v:1":2}),
        (path, 1, {"leaf:x1:1":0, "x1":4, "merge:2":1, "x2":3, "leaf:x2:1":2}),
        (collision, 2, {"leaf:b:1":1, "b":2, "c":4, "merge:3":0, "leaf:v:1":3}),
        (zero, 0, {"merge:1":0, "z":2, "leaf:u:1":3, "leaf:z:1":1}),
        (path10, 0, dict(zip(("leaf:x1:1","merge:1","x3","x4","x5","x6","x7","x8","leaf:x8:1"),
                             (6,2,7,1,8,0,3,5,4), strict=True))),
    ]
    inputs = []
    for i, (row, e, f) in enumerate(operands):
        s = row["streams"][e]
        inputs.append(dict(key=f"F{i+1}", original=row["id"], stream=s["id"], quotient_digest=s["digest"],
                           original_digest=row["original_digest"], f=f, ordinal=0, role="fixed", local=None))
    return {"rows":rows, "inputs":inputs}
