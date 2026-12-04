"""Byte-exact archive and nonreplacement for stopped D345 output roots."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"D337_CORE_FIBER_REPAIR"))
from fiber import require,save,sha


def pack(source,dest,index):
    require(source.is_dir() and dest.parent==index.parent and dest!=index and
            not dest.is_relative_to(source),"ARCHIVE_PATH")
    files=sorted(p for p in source.rglob("*") if p.is_file())
    members=[]
    total=0
    with ZipFile(dest,"x",compression=ZIP_DEFLATED,compresslevel=6) as out:
        for p in files:
            require(p==p.resolve() and p.is_relative_to(source),"ARCHIVE_ALIAS")
            n=p.stat().st_size
            total+=n
            require(n<=64*(1<<20) and total<=int(1.5*(1<<30)),"ARCHIVE_SIZE")
            data=p.read_bytes()
            require(len(data)==n,"ARCHIVE_RACING_LENGTH")
            name=p.relative_to(source).as_posix()
            out.writestr(name,data)
            members.append({"name":name,"bytes":n,"sha256":sha256(data).hexdigest()})
    with ZipFile(dest) as reopened:
        require(reopened.namelist()==[item["name"] for item in members],"ARCHIVE_MEMBER_ORDER")
        for row,p in zip(members,files):
            data=reopened.read(row["name"])
            require(len(data)==row["bytes"] and row["sha256"]==sha256(data).hexdigest()==sha(p),
                    "ARCHIVE_BYTE_MISMATCH")
    save(index,{"archive_sha256":sha(dest),"archive_bytes":dest.stat().st_size,
                "raw_bytes":total,"members":members})


if __name__=="__main__":
    src,out,idx=(Path(s).resolve() for s in sys.argv[1:])
    require(not out.exists() and not idx.exists(),"FRESH_ARCHIVE_ID")
    pack(src,out,idx)
