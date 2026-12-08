"""Project exact, replay-free D424 d=0 receipts by fixed D425 frame identity."""
from hashlib import sha256
import json
import sys
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d425_inputs import ALLOC, FROZEN, PRIOR_ARCHIVE_SHA, PRIOR_RUN, ROOT, encode, load, require, sha, write

BASELINE = ALLOC/"BASELINE_PRIVATE.json"
PREFIX = PRIOR_RUN+"/I/"


def signature(key, group):
    return sha256(encode(dict(key=key,h=group["h"],a=group["a"],s=group["s"],pool=group["pool"],
                              singletons=sorted(group["singletons"])))).hexdigest()


def build():
    archive = ROOT/PRIOR_RUN/"I-retained.zip"
    require(sha(archive) == PRIOR_ARCHIVE_SHA, "D424 archive changed")
    current = {row["key"]:row for row in load(FROZEN)["rows"]}
    indexed = {}
    with ZipFile(archive) as z:
        native = json.loads(z.read(PREFIX+"NATIVE_FINAL.json"))
        for row in json.loads(z.read(PRIOR_RUN+"/FROZEN_PRIVATE.json"))["rows"]:
            key = row["key"]
            require(all(row.get(k)==current[key].get(k) for k in ("route","Q","original","deleted","restored","kind")),
                    "D424 frame comparison original changed")
            job = native["results"][key]
            root = PREFIX+job["path"]+"/"
            bank_file = root+"BANKS.jsonl"
            result_file = root+"RESULTS.jsonl"
            banks = {}
            for ordinal,raw in enumerate(z.read(bank_file).splitlines(keepends=True),1):
                item = json.loads(raw)
                banks[item["group"]] = item["bank"],ordinal,sha256(raw).hexdigest()
            records = z.read(result_file).splitlines(keepends=True)
            for ordinal,(group,raw) in enumerate(zip(row["groups"],records,strict=True),1):
                if group["d"]!=0:
                    continue
                result = json.loads(raw)
                require(result["group"]==group["digest"] and "cap" not in result,"D424 scope was unsealed")
                bank,bline,bsha = banks[group["digest"]]
                require(result["bank_sha"]==bsha and len(bank)<=2 and group["prior"] is None,
                        "Incompatible D424 bank provenance")
                sig = signature(key,group)
                require(sig not in indexed,"Duplicate predecessor fixed frame")
                keys=("source","D","I","J","D_positive","I_positive","J_positive")
                locator=dict(archive_sha=PRIOR_ARCHIVE_SHA,group=group["digest"],result_file=result_file,ordinal=ordinal,
                             result_sha=sha256(raw).hexdigest(),bank_file=bank_file,bank_line=bline,bank_sha=bsha)
                indexed[sig]=dict(key=key,result={k:result[k] for k in keys},bank=bank,locator=locator)
    print(len(indexed),write(BASELINE,indexed))


if __name__=="__main__":
    build()
