"""One-process retained-byte archive. This entry cannot generate science."""
import encodings.cp437
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")))
from support366 import Native


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pack(data):
    return (json.dumps(data,sort_keys=True,indent=2)+"\n").encode()


def retain(source,destination,paths):
    members = {}
    with zipfile.ZipFile(destination,"x",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for rel in paths:
            p = source/rel
            if p.stat().st_size>16<<20 or not p.resolve().is_relative_to(source.resolve()):
                raise ValueError("unsafe archived member")
            raw = p.read_bytes()
            z.writestr(zipfile.ZipInfo(rel,(2026,12,5,0,0,0)),raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
            members[rel]={"bytes":len(raw),"sha256":sha(raw)}
    with zipfile.ZipFile(destination) as z:
        if list(z.namelist())!=list(paths) or z.testzip() is not None:
            raise ValueError("archive paths or CRC failed")
        for name,row in members.items():
            raw = z.read(name)
            if len(raw)!=row["bytes"] or sha(raw)!=row["sha256"]:
                raise ValueError("archive round trip differed")
            row["crc32"]=f"{z.getinfo(name).CRC:08x}"
    packed = destination.read_bytes()
    return {"part":destination.name,"bytes":len(packed),"sha256":sha(packed),"members":members}


def save(path,data):
    with path.open("xb") as stream:
        stream.write(pack(data))


def main():
    if len(sys.argv)!=3 or sys.argv[1] not in ("fixed","retained"):
        raise SystemExit("expected fixed/retained and new output path")
    native = Native()
    start = native.sample()
    out = Path(sys.argv[2])
    if not out.resolve().is_relative_to(ROOT):
        raise ValueError("archive output outside canonical workspace")
    out.mkdir()
    if sys.argv[1]=="fixed":
        with tempfile.TemporaryDirectory(dir=ROOT/"runs") as scratch:
            source=Path(scratch)
            (source/"literal.json").write_bytes(b'{"support-fixture":true}\n')
            receipts=[retain(source,out/"support.zip",["literal.json"])]
    else:
        release = json.loads((HERE/"RELEASE.json").read_bytes())
        source = ROOT/"runs"/release["group"]
        journal = source/"JOURNAL.jsonl"
        events = [json.loads(line) for line in journal.read_bytes().splitlines()]
        finished = [x["case"] for x in events if x["event"]=="sealed"]
        if len(set(finished))!=len(finished) or any(x not in release["cases"] for x in finished):
            raise ValueError("invalid retained history")
        receipts=[]
        for name in finished:
            paths=[f"{name}/{member}" for member in ("OUTCOME.json","SEAL.json","SOURCE_COUNTS.json","trace.jsonl")]
            receipts.append(retain(source,out/(name+".zip"),paths))
        receipts.append(retain(source,out/"controller.zip",["JOURNAL.jsonl"]))
    save(out/"ARCHIVE_INDEX.json",{"parts":receipts,"support_observation":{"start":start,"end":native.sample()}})


if __name__=="__main__":
    main()
