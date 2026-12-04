"""Freeze the registered original graphs before binding their starts."""
from pathlib import Path
import json
import sys
import zipfile
from hashlib import sha256

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "D338_DUAL_PRICED_RENEWAL"
sys.path.append(str(HERE.parent / "D337_CORE_FIBER_REPAIR"))
from fiber import make_case, read, require, save, seed_projection, sha, verifier

OLD_INPUTS = {
    "ORIGINALS.json": "8c307d149fb6c789df2f8f569d58ca97d1ddd990295b7c5640f4c54882a0221d",
    "SEEDS.json": "e5489285098c40f134e21b8c9a24a7cee5f3db58004e3ec5d30600969069f9aa",
    "RAW_EVIDENCE.zip": "d9aa4ea5153b44404aa9dfbaa9571de4e13538efb0c4711ae0e6e8aa24591c22",
    "RAW_INDEX.json": "2609bbfad7c9bee23909101295326502c2c762b36f5408dbcbfc11aefa216a29",
}
HISTORICAL = {"B": (1, 2, 13), "C": (1, 1, 13), "D": (0, 2, 14)}


def graphs():
    path = OLD/"ORIGINALS.json"
    require(sha(path)==OLD_INPUTS[path.name], "STALE_INHERITED_ORIGINAL")
    rows = [x for x in read(path)["rows"] if x["id"] in HISTORICAL]
    require([row["id"] for row in rows]==list(HISTORICAL),"WRONG_ROSTER")
    check = verifier()
    for row in rows:
        case = make_case(row,check)
        require(case["m"]+1 == HISTORICAL[row["id"]][2] and sum(case["quota"])==6
                and tuple(row["core"])==case["core"] and tuple(row["quota"])==case["quota"]
                and tuple(row["degrees"])==case["degrees"],"INCORRECT_CORE_INCIDENCE")
    return {"inherited_sha256":sha(path),"rows":rows}


def seeds():
    require(all(sha(OLD/p)==digest for p,digest in OLD_INPUTS.items()),"STALE_INHERITED_INPUTS")
    frozen = read(HERE/"ORIGINALS.json")
    require(frozen == graphs(), "CHANGED_GRAPH_ONLY_FREEZE")
    old = read(OLD/"SEEDS.json")
    require(old["originals_sha256"]==OLD_INPUTS["ORIGINALS.json"],"WRONG_HISTORICAL_SEED_BINDING")
    old_seeds = {row["id"]:row for row in old["rows"]}
    index = read(OLD/"RAW_INDEX.json")
    members = {item["name"]:item for item in index["members"]}
    zpath = OLD/"RAW_EVIDENCE.zip"
    require(index["sha256"]==sha(zpath) and index["bytes"]==zpath.stat().st_size,"BAD_ARCHIVE_BINDING")
    starts = []
    with zipfile.ZipFile(zpath) as z:
        require(sorted(z.namelist())==sorted(members),"BAD_ARCHIVE_INDEX")
        def load(path):
            data = z.read(path)
            expected = members[path]
            require(len(data)==expected["bytes"] and sha256(data).hexdigest()==expected["sha256"],
                    "BAD_ARCHIVE_MEMBER "+path)
            return json.loads(data), expected["sha256"]
        summary,_ = load("DISCOVERY_RESULT.json")
        for row in frozen["rows"]:
            key = row["id"]
            case = make_case(row,verifier())
            old_start = old_seeds[key]
            require(old_start["graph_digest"]==row["digest"],"CANONICAL_GRAPH_MISMATCH")
            for d in (0,1):
                direction = old_start["directions"][d]
                require(tuple(direction["core"])==seed_projection(case,d)
                        and direction["psi"]==sum(x*q for x,q in zip(direction["core"],case["quota"],strict=True)),
                        "CHANGED_CANONICAL_CORE")
                starts.append({"name":f"{key.lower()}-{d}","case":key,"mode":"independent",
                               "direction":d,"core":direction["core"],"graph":row["digest"]})
            d,psi,_ = HISTORICAL[key]
            run=f"science-{key.lower()}-{d}"
            result,result_hash=load(run+"/result.json")
            receipt,receipt_hash=load(run+"/receipt.json")
            config,config_hash=load(run+".json")
            claim=next(x for x in summary["directions"] if x.get("run")==run)
            end=result["history"][-1]
            require(result["case"]==key and result["direction"]==d and config["case"]==key
                    and config["direction"]==d and config["mode"]=="science"
                    and result["status"]=="PROVISIONAL_NEIGHBORHOOD_STALL" and
                    claim["result_sha256"]==receipt["result_sha256"]==result_hash
                    and receipt["config_sha256"]==config_hash and receipt["state"]=="SEALED"
                    and receipt["returncode"]==0 and receipt["termination"] is None
                    and receipt["worker_drain"]["job"]["active"]==0 and not receipt["worker_drain"]["pids"]
                    and end["oracle"]["phi"]==psi==end["phi"],
                    "INVALID_HISTORICAL_TERMINAL_BINDING")
            starts.append({"name":f"{key.lower()}-old","case":key,"mode":"historical","direction":d,
                           "graph":row["digest"],"core":end["core"],"owners":end["owners"],"old_psi":psi,
                           "result_sha256":result_hash,"receipt_sha256":receipt_hash,
                           "prior_witness":end["actual"]})
    return {"originals_sha256":sha(HERE/"ORIGINALS.json"),"old_inputs":OLD_INPUTS,"starts":starts}


if __name__=="__main__":
    if sys.argv[1:]==["graphs"]:
        save(HERE/"ORIGINALS.json",graphs())
    elif sys.argv[1:]==["seeds"]:
        save(HERE/"SEEDS.json",seeds())
    else:
        raise ValueError("expected graphs or seeds")
