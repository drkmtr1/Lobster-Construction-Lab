"""Archive existing D375 receipts without reading or rebuilding research candidates."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
from support366 import Native

RUN=ROOT/"runs"/"d375-initial-v1"
CONTROLS=ROOT/"runs"/"d375-controls-v2"
CASES=("A1","A2","B1","B2","C1","D1")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def archive(name, base, members):
    destination=HERE/name
    with zipfile.ZipFile(destination,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for path in members:
            item=zipfile.ZipInfo(path.relative_to(base).as_posix(),(1980,1,1,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED
            item.external_attr=0o100644 << 16
            with path.open("rb") as source,z.open(item,"w") as target:
                shutil.copyfileobj(source,target,1<<20)
    rows=[]
    with zipfile.ZipFile(destination) as z:
        assert len(z.infolist())==len(members)
        for path,item in zip(members,z.infolist(),strict=True):
            with z.open(item) as stream:
                actual=hashlib.file_digest(stream,"sha256").hexdigest()
            assert item.filename==path.relative_to(base).as_posix()
            assert item.file_size==path.stat().st_size and actual==digest(path)
            rows.append({"member":item.filename,"bytes":item.file_size,
                         "crc32":f"{item.CRC:08x}","sha256":actual})
    return {"archive":name,"sha256":digest(destination),"bytes":destination.stat().st_size,"members":rows}


def main():
    assert sys.argv[1:]==["archive-existing"]
    native=Native()
    start=native.sample()
    assert shutil.disk_usage(ROOT).free>=8*(1<<30)
    index=[]
    required=("PANEL.json","SEAL.json","START.json","SUMMARY.json","TRACE.jsonl")
    for case in CASES:
        where=RUN/case
        assert sorted(p.name for p in where.iterdir())==list(required)
        seal=json.loads((where/"SEAL.json").read_bytes())
        assert not seal["excess"]
        assert seal["trace_sha256"]==digest(where/"TRACE.jsonl")
        assert seal["summary_sha256"]==digest(where/"SUMMARY.json")
        index.append(archive("INITIAL_"+case+".zip",RUN,[where/name for name in required]))
    index.append(archive("FIXED_SCOPE.zip",CONTROLS,sorted(p for p in CONTROLS.rglob("*") if p.is_file())))
    controller=HERE/"CONTROLLER.jsonl"
    with controller.open("xb") as out, (RUN/"CONTROLLER.jsonl").open("rb") as old:
        shutil.copyfileobj(old,out)
    with (HERE/"ARCHIVE_INDEX.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(index,out,sort_keys=True,indent=2)
        out.write("\n")
    end=native.sample()
    print(json.dumps({"archives":len(index),"members":sum(len(a["members"]) for a in index),
        "logical_members":sum(x["bytes"] for a in index for x in a["members"]),
        "physical_archives":sum(a["bytes"] for a in index),"native_start":start,"native_end":end},sort_keys=True))


if __name__=="__main__":
    main()
