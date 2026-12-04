"""Exclusive D337 archive and exact per-member byte receipt."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fiber import HERE,require,save,sha
from worker import SCRATCH


def pack(out,paths):
    require(sum(path.stat().st_size for _,path in paths)<=int(1.5*(1<<30)),"RAW_EVIDENCE_LIMIT")
    rows=[]
    with ZipFile(out,"x",compression=ZIP_DEFLATED,compresslevel=6) as z:
        for name,path in paths:
            b=path.read_bytes()
            z.writestr(name,b)
            rows.append({"path":name,"bytes":len(b),"sha256":sha256(b).hexdigest()})
    with ZipFile(out) as z:
        require(z.namelist()==[r["path"] for r in rows],"ARCHIVE_MEMBER_SET")
        for row in rows:
            b=z.read(row["path"])
            require(len(b)==row["bytes"] and sha256(b).hexdigest()==row["sha256"],"ARCHIVE_READBACK")
    return {"sha256":sha(out),"size":out.stat().st_size,"members":rows}


if __name__=="__main__":
    if sys.argv[1:] == ["fixture"]:
        out=SCRATCH/"qualification-archive.zip"
        paths=[(name,SCRATCH/"qualification-oracles"/name) for name in ("receipt.json","result.json")]
        report=pack(out,paths)
        try:
            pack(out,paths)
        except FileExistsError:
            require(sha(out)==report["sha256"],"REPLACED_ARCHIVE")
        else:
            raise ValueError("ARCHIVE_FALSE_NONREPLACEMENT")
        save(SCRATCH/"archive-fixture.json",report)
        print("Exact fixture archive readback and nonreplacement PASS")
    elif sys.argv[1:] == ["closeout"]:
        paths=sorted((path.relative_to(SCRATCH).as_posix(),path)
                     for path in SCRATCH.rglob("*") if path.is_file())
        archive=HERE/"RAW_EVIDENCE.zip"
        row=pack(archive,paths)
        require(row["size"]<=64*(1<<20),"TRACKED_OBJECT_LIMIT")
        save(HERE/"RAW_INDEX.json",row)
        print("Sealed",len(row["members"]),"members and",row["size"],"tracked archive bytes")
    else:
        raise ValueError("expected fixture or closeout")
