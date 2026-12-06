"""Seal exact existing D372 files into deterministic, indexed archives."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RUNS=ROOT/"runs"
SCIENCE=RUNS/"d372-initial-v1"
CONTROL=RUNS/"d372-controls-v2"
CASES=("C1-A","C1-B","C2-A","C2-B","C3-A","C3-B")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def archive(name, base, members):
    where=HERE/name
    with zipfile.ZipFile(where,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as take:
        for p in members:
            item=zipfile.ZipInfo(p.relative_to(base).as_posix(),(1980,1,1,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED
            item.external_attr=0o100644 << 16
            with p.open("rb") as old,take.open(item,"w") as new:
                shutil.copyfileobj(old,new,1<<20)
    rows=[]
    with zipfile.ZipFile(where) as stream:
        assert stream.testzip() is None
        for p,z in zip(members,stream.infolist(),strict=True):
            with stream.open(z) as fp:
                check=hashlib.file_digest(fp,"sha256").hexdigest()
            assert digest(p)==check and p.stat().st_size==z.file_size
            rows.append({"member":z.filename,"bytes":z.file_size,"crc32":f"{z.CRC:08x}","sha256":check})
    return {"archive":name,"sha256":digest(where),"bytes":where.stat().st_size,"members":rows}


def main():
    assert sys.argv[1:]==["archive-only"]
    index=[]
    expected=("PANEL.json","SEAL.json","START.json","SUMMARY.json","TRACE.jsonl")
    for case in CASES:
        d=SCIENCE/case
        assert sorted(p.name for p in d.iterdir())==list(expected)
        index.append(archive("INITIAL_"+case+".zip", SCIENCE, [d/f for f in expected]))
    fixed=sorted(p for p in CONTROL.rglob("*") if p.is_file())
    index.append(archive("FIXED_V2.zip",CONTROL,fixed))
    shutil.copyfile(SCIENCE/"CONTROLLER.jsonl",HERE/"CONTROLLER.jsonl")
    with (HERE/"ARCHIVE_INDEX.json").open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(index,stream,indent=2,sort_keys=True)
        stream.write("\n")
    print(len(index),sum(len(a["members"]) for a in index),
          sum(x["bytes"] for a in index for x in a["members"]),
          sum(a["bytes"] for a in index))


if __name__=="__main__":
    main()
