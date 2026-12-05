"""Retain all frozen qualification or science scratch bytes with indexed custody."""
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED


def archive(scratch, target, prefix, support):
    files=[]
    for path in sorted(scratch.rglob("*")):
        if not path.is_file():
            continue
        relative=path.relative_to(scratch).as_posix()
        fixture=relative.startswith("qual-") or relative=="QUALIFICATION.json"
        if fixture==support:
            files.append((relative,path))
    groups=[]
    group,mass=[],0
    for relative,path in files:
        size=path.stat().st_size
        if group and mass+size>48*(1<<20):
            groups.append(group)
            group,mass=[],0
        if size>48*(1<<20):
            raise ValueError("oversized single member")
        group.append((relative,path))
        mass+=size
    if group:
        groups.append(group)
    records=[]
    for index,entries in enumerate(groups,1):
        output=target/f"{prefix}_{index}.zip"
        members=[]
        with ZipFile(output,"x",ZIP_DEFLATED,compresslevel=6) as saved:
            for relative,path in entries:
                data=path.read_bytes()
                saved.writestr(relative,data)
                members.append({"name":relative,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()})
        with ZipFile(output) as saved:
            if saved.namelist()!=[r["name"] for r in members] or saved.testzip() is not None:
                raise ValueError("archive inventory or CRC")
            for member in members:
                raw=saved.read(member["name"])
                if len(raw)!=member["bytes"] or hashlib.sha256(raw).hexdigest()!=member["sha256"]:
                    raise ValueError("archive readback drift")
        with output.open("rb") as stream:
            digest=hashlib.file_digest(stream,"sha256").hexdigest()
        records.append({"archive":output.name,"bytes":output.stat().st_size,"sha256":digest,"members":members})
    with (target/f"{prefix}_INDEX.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(records,out,sort_keys=True,indent=2)
        out.write("\n")


if __name__=="__main__":
    archive(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],sys.argv[3]=="QUALIFICATION_RAW")
