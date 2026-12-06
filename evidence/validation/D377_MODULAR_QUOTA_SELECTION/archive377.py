"""Archive sealed recorded D377 streams. This does not generate a frame."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
from support366 import Native
from roster377 import GRAPH_REVIEW


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def archive(name,base,members):
    target = HERE/name
    with zipfile.ZipFile(target,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for path in members:
            item = zipfile.ZipInfo(path.relative_to(base).as_posix(),(1980,1,1,0,0,0))
            item.compress_type = zipfile.ZIP_DEFLATED
            item.external_attr = 0o100644 << 16
            with path.open("rb") as source,z.open(item,"w") as out:
                shutil.copyfileobj(source,out,1<<20)
    rows = []
    with zipfile.ZipFile(target) as z:
        for path,item in zip(members,z.infolist(),strict=True):
            with z.open(item) as stream:
                sha = hashlib.file_digest(stream,"sha256").hexdigest()
            assert item.filename==path.relative_to(base).as_posix()
            assert item.file_size==path.stat().st_size and sha==digest(path)
            rows.append({"member":item.filename,"bytes":item.file_size,"crc32":f"{item.CRC:08x}","sha256":sha})
    return {"archive":name,"sha256":digest(target),"bytes":target.stat().st_size,"members":rows}


def main():
    assert sys.argv[1:]==["archive-existing"]
    native=Native()
    start=native.sample()
    assert shutil.disk_usage(ROOT).free >= 24*(1<<30)
    base=ROOT/"runs/d377-initial-v2"
    result=[]
    for case in GRAPH_REVIEW:
        where=base/case
        seal=json.loads((where/"SEAL.json").read_bytes())
        summary=json.loads((where/"SUMMARY.json").read_bytes())
        assert summary["status"] in ("PROVISIONAL","INCOMPLETE") and not seal["excess"]
        assert seal["trace_sha256"]==digest(where/"TRACE.jsonl")
        assert seal["summary_sha256"]==digest(where/"SUMMARY.json")
        paths=sorted(where.iterdir())
        assert {p.name:p.stat().st_size for p in paths if p.name!="SEAL.json"}==seal["files"]
        result.append(archive("INITIAL_"+case+".zip",base,paths))
    for number in (1,2):
        fixed=ROOT/f"runs/d377-controls-v{number}"
        result.append(archive(f"FIXED_SCOPE_V{number}.zip",fixed,sorted(p for p in fixed.rglob("*") if p.is_file())))
    with (HERE/"CONTROLLER.jsonl").open("xb") as dst,(base/"CONTROLLER.jsonl").open("rb") as src:
        shutil.copyfileobj(src,dst)
    end=native.sample()
    summary={"archives":len(result),"members":sum(len(a["members"]) for a in result),
             "logical_members":sum(f["bytes"] for a in result for f in a["members"]),
             "physical_archives":sum(a["bytes"] for a in result),"native_start":start,"native_preindex":end}
    with (HERE/"ARCHIVE_INDEX.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump({"parts":result,"account":summary},out,indent=2,sort_keys=True)
        out.write("\n")
    print(json.dumps(summary,sort_keys=True))


if __name__=="__main__":
    main()
