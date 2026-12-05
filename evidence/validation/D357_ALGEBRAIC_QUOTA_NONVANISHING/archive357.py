"""Lossless archive/readback of D357's own retained output. No solver imports."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
import json
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAX_PART = 40 * (1 << 20)
MAX_OBJECT = 64 * (1 << 20)

def capture(root, label, selection):
    names=[]
    for name in sorted(selection):
        start=root/name
        if start.is_dir():
            names.extend(x for x in start.rglob("*") if x.is_file())
        elif start.is_file():
            names.append(start)
    assert names and len(names)==len(set(names))
    batches=[[]]
    planned=0
    for p in sorted(names):
        assert p.resolve()==p and p.is_relative_to(root)
        size=p.stat().st_size
        if size > MAX_PART:
            raise ValueError("Split this retained member into lossless tracked parts before archival: "+str(p))
        if planned+size>MAX_PART:
            batches.append([])
            planned=0
        batches[-1].append(p)
        planned+=size
    rows=[]
    for i,batch in enumerate(batches,1):
        target=HERE/f"{label}_RAW_{i:02d}.zip"
        members=[]
        with ZipFile(target,"x",compression=ZIP_DEFLATED,compresslevel=6,allowZip64=False) as archive:
            for file in batch:
                rel=file.relative_to(root).as_posix()
                data=file.read_bytes()
                archive.writestr(rel,data)
                members.append({"path":rel,"bytes":len(data),"sha256":sha256(data).hexdigest()})
        assert target.stat().st_size < MAX_OBJECT
        with ZipFile(target) as archive:
            assert set(archive.namelist())=={x["path"] for x in members}
            assert archive.testzip() is None
            for rec in members:
                data=archive.read(rec["path"])
                assert len(data)==rec["bytes"] and sha256(data).hexdigest()==rec["sha256"]
                rec["crc32"]=archive.getinfo(rec["path"]).CRC
        rows.append({"path":target.name,"bytes":target.stat().st_size,
                     "sha256":sha256(target.read_bytes()).hexdigest(),"members":members})
    with (HERE/f"{label}_RAW_INDEX.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump({"schema":1,"scratch":root.name,"archives":rows},f,indent=2)
        f.write("\n")
    print(label,"archives",len(rows),"members",len(names),flush=True)

def main():
    if len(sys.argv)!=3:
        raise ValueError("expected exact scratch slug and archive scope")
    slug,mode=sys.argv[1:]
    if re.fullmatch(r"d357-20261205T1421Z-r[1-9][0-9]*",slug) is None:
        raise ValueError("unbound scratch")
    root=ROOT/"runs"/slug
    if not root.is_dir() or root.resolve()!=root:
        raise ValueError("missing actual scratch")
    if mode=="qualification":
        selection={p.name for p in root.iterdir() if p.name.startswith("qual-") or
                   p.name in {"QUALIFICATION.json","controller-parser-fixed-p3"}}
        capture(root,"QUALIFICATION_"+slug.rsplit("-",1)[-1].upper(),selection)
    elif mode=="science":
        selection={p.name for p in root.iterdir() if p.name.startswith("science-") or
                   p.name in {"DISCOVERY_START.json","DISCOVERY_RESULT.json"}}
        capture(root,"SCIENCE_"+slug.rsplit("-",1)[-1].upper(),selection)
    else:
        raise ValueError("unregistered archive scope")

if __name__=="__main__":
    main()
