"""Verify archive identity and report the retained named endpoint inventories."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"D337_CORE_FIBER_REPAIR"))
from fiber import require, verifier


def audit():
    check = verifier()
    root = json.loads((HERE/"ORIGINALS.json").read_bytes())
    cases = {r["id"]:r for r in root["rows"]}
    index = json.loads((HERE/"RAW_INDEX.json").read_bytes())
    conclusion = {}
    with zipfile.ZipFile(HERE/"RAW_EVIDENCE.zip") as archive:
        names = archive.namelist()
        require(len(set(names))==len(names)==len(index["members"]), "DUPLICATE_OR_MISSING_ARCHIVE_MEMBER")
        for row in index["members"]:
            data = archive.read(row["name"])
            require(len(data)==row["bytes"] and sha256(data).hexdigest()==row["sha256"], "RAW_ARCHIVE_MISMATCH")
        discovery = json.loads(archive.read("DISCOVERY_RESULT.json"))
        for row in discovery["directions"]:
            if "run" not in row or "result_sha256" not in row:
                continue
            folder = row["run"]
            rdata = archive.read(folder+"/result.json")
            receipt = json.loads(archive.read(folder+"/receipt.json"))
            data = json.loads(rdata)
            trace = archive.read(folder+"/trace.jsonl")
            require(sha256(rdata).hexdigest()==receipt["result_sha256"]==row["result_sha256"]
                    and sha256(trace).hexdigest()==receipt["trace_sha256"]
                    and receipt["worker_drain"]["job"]["active"]==0
                    and receipt["worker_drain"]["pids"]==[], "RECEIPT_NOT_DRAINED_OR_UNBOUND")
            g = cases[row["case"]]
            hist = Counter()
            for point in data["history"]:
                f = point["actual"]["labels"]
                r = point["actual"]["reverse_labels"]
                require(r == {g["reversal"][v]:x for v,x in f.items()}, "FALSE_REVERSAL_MAP")
                diffs = [abs(f[x]-f[y]) for x,y in g["original"]["edges"]]
                rev = [abs(r[x]-r[y]) for x,y in g["reverse"]["edges"]]
                cuts = [sum(w<=k for w in diffs)-k for k in range(1,len(diffs)+1)]
                require(cuts==point["D"] and sorted(diffs)==sorted(rev)
                        and sum(map(abs,cuts))==point["phi"], "WRONG_ACTUAL_CUT")
                hist["actual_edges"] += len(diffs)
                hist["reverse_edges"] += len(rev)
                if point["phi"]==0:
                    require(check.verify_certificate(g["original"],f,g["digest"])["valid"]
                            and check.verify_certificate(g["reverse"],r,g["reverse_digest"])["valid"],
                            "UNCHANGED_ENDPOINT_CHECKER_REJECTED")
                    hist["graceful_pair"] += 1
            conclusion[folder] = {"status":row["status"],"energies":[p["phi"] for p in data["history"]],
                                  "checked":dict(hist)}
    return conclusion


if __name__=="__main__":
    print(json.dumps(audit(), sort_keys=True, separators=(",",":")))
