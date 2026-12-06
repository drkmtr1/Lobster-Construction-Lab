"""Retained-file archive and standalone fixed round-trip; no scientific entry."""
import encodings.cp437
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import zipfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
from support366 import Native


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(value,f,sort_keys=True,indent=2)
        f.write("\n")


def retain(source,destination,members):
    result={}
    with zipfile.ZipFile(destination,"x",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for key,identity in members:
            p=source/key
            if not p.resolve().is_relative_to(source.resolve()) or p.stat().st_size>64<<20:
                raise ValueError("unsafe archival input")
            raw=p.read_bytes()
            row={"bytes":len(raw),"sha256":sha(raw)}
            if identity is not None and row!=identity:
                raise ValueError("expected archive identity mismatch")
            info=zipfile.ZipInfo(key,(2026,12,6,0,0,0))
            z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
            result[key]=row
    with zipfile.ZipFile(destination) as z:
        if list(z.namelist())!=list(result) or z.testzip() is not None:
            raise ValueError("archive CRC/sequence mismatch")
        for name,row in result.items():
            raw=z.read(name)
            if len(raw)!=row["bytes"] or sha(raw)!=row["sha256"]:
                raise ValueError("restored archive member drift")
            row["crc32"]=f"{z.getinfo(name).CRC:08x}"
    raw=destination.read_bytes()
    return {"part":destination.name,"bytes":len(raw),"sha256":sha(raw),"members":result}


def main(args):
    if len(args)!=2 or args[0] not in ("fixed","retained"):
        raise SystemExit("explicit fixed/retained mode and new directory only")
    job=Native()
    start=job.sample()
    out=Path(args[1])
    if not out.resolve().is_relative_to(ROOT):
        raise ValueError("output escapes local repository")
    out.mkdir()
    if args[0]=="fixed":
        with tempfile.TemporaryDirectory(dir=ROOT/"runs") as temp:
            source=Path(temp)
            (source/"literal.json").write_bytes(b'{"fixed":true}\n')
            receipts=[retain(source,out/"fixture.zip",[("literal.json",None)])]
            try:
                retain(source,out/"denied.zip",[("literal.json",{"bytes":0,"sha256":"bad"})])
            except ValueError:
                pass
            else:
                raise AssertionError("wrong member identity not denied")
    else:
        release=json.loads((HERE/"RELEASE.json").read_bytes())
        source=ROOT/"runs"/release["group"]
        journal=json.loads(b"[]")
        journal=[json.loads(l) for l in (source/"JOURNAL.jsonl").read_bytes().splitlines()]
        cases=[row["case"] for row in journal if row["event"]=="sealed"]
        if len(cases)!=len(set(cases)) or any(q not in release["cases"] for q in cases):
            raise ValueError("sealed cases do not match exact release")
        receipts=[]
        for case in cases:
            seal_path=f"{case}/SEAL.json"
            source_seal=(source/seal_path).read_bytes()
            journaled=next(row["seal"] for row in journal if row["event"]=="sealed" and row["case"]==case)
            if sha(source_seal)!=journaled:
                raise ValueError("journaled seal drift")
            seal=json.loads(source_seal)
            group=[(f"{case}/{key}",val) for key,val in seal["files"].items()]
            group.append((seal_path,{"bytes":len(source_seal),"sha256":sha(source_seal)}))
            receipts.append(retain(source,out/(case+".zip"),group))
        receipts.append(retain(source,out/"controller.zip",[("JOURNAL.jsonl",None)]))
    save(out/"ARCHIVE_INDEX.json",{"status":"PASS","parts":receipts,"native":{"start":start,"prewrite":job.sample()}})


if __name__=="__main__":
    main(sys.argv[1:])
