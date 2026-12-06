"""Read-only archive input validation for D387 closed worker books."""
from pathlib import Path
import sys

if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
    raise SystemExit("Use the existing isolated support runtime")
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE),str(ROOT),str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR"))]

import hashlib
import json
import zipfile
from support366 import Native

CAP=64*1024**2
GROUP=ROOT/"runs"/"d387-initial"
ARCHIVE=HERE/"archive"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    native=Native()
    start=native.sample()
    book=(GROUP/"JOURNAL.jsonl").read_bytes()
    if not 0<len(book)<65536:
        raise ValueError("invalid controller journal length")
    entries=[json.loads(line) for line in book.splitlines()]
    roster=json.loads((HERE/"FROZEN_ROSTER.json").read_bytes())
    ARCHIVE.mkdir()
    (ARCHIVE/"JOURNAL.jsonl").write_bytes(book)
    cases={}
    total=len(book)
    for row in entries:
        if row["event"]=="book":
            continue
        name=row["case"]
        if name not in roster or name in cases:
            raise ValueError("unexpected or duplicate controller case name")
        directory=GROUP/name
        sealed=row["event"]=="sealed"
        members={}
        if directory.is_dir():
            files=sorted(directory.iterdir())
            if any(not p.is_file() or not p.resolve().is_relative_to(directory.resolve()) for p in files):
                raise ValueError("unsafe retained worker path")
            size=sum(p.stat().st_size for p in files)
            if size>CAP:
                raise ValueError("closed book exceeds raw limit")
            members={p.name:p.read_bytes() for p in files}
        total+=sum(len(raw) for raw in members.values())
        if sealed:
            receipt=members["SEAL.json"]
            if digest(receipt)!=row["seal"]:
                raise ValueError("wrong sealed worker identity")
            meta=json.loads(receipt)["files"]
            if members.keys()!=meta.keys()|{"SEAL.json"}:
                raise ValueError("sealed member set differs")
            for member,identity in meta.items():
                if {"sha256":digest(members[member]),"bytes":len(members[member])}!=identity:
                    raise ValueError("sealed member bytes differ")
        p=ARCHIVE/(name+".zip")
        with zipfile.ZipFile(p,"x",zipfile.ZIP_DEFLATED) as z:
            for filename,data in sorted(members.items()):
                info=zipfile.ZipInfo(filename,(2026,12,6,0,0,0))
                z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(p) as z:
            if set(z.namelist())!=members.keys() or z.testzip() is not None:
                raise ValueError("archive member or CRC mismatch")
            for filename,data in members.items():
                if z.read(filename)!=data:
                    raise ValueError("archive bytes differ")
        cases[name]={"status":row["event"],"archive_sha256":digest(p.read_bytes()),
                     "archive_bytes":p.stat().st_size,
                     "members":{n:{"bytes":len(d),"sha256":digest(d)} for n,d in members.items()}}
    end=native.sample()
    out={"cases":cases,"bounded_raw_bytes":total,"journal_sha256":digest(book),
         "science_replay":False,"start":start,"end":end}
    (ARCHIVE/"INDEX.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf8")
    print(json.dumps({"cases":list(cases),"logical_raw_bytes":total,"start":start,"end":end}))


if __name__=="__main__":
    main()
