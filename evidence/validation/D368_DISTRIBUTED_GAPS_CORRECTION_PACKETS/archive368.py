"""Archive only the seven independently audited, sealed D368 initial case directories."""
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

CASES = ("S1","S2","S3","S4","S5","S6","U3")
MEMBERS = ("START.json","TRACE.jsonl","SUMMARY.json","SEAL.json")
HERE = Path(__file__).resolve().parent
RAW = HERE.parents[2]/"runs"/"d368-initial-v1"


def identity(blob):
    return {"bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}


def main():
    audit = json.loads((HERE/"AUDIT.json").read_bytes())
    assert audit["status"] == "PASS"
    controller = (RAW/"CONTROLLER.jsonl").read_bytes()
    assert identity(controller)["sha256"] == audit["controller_sha256"]
    with (HERE/"CONTROLLER.jsonl").open("xb") as file:
        file.write(controller)
    index = {"release": audit["release_sha256"], "controller": identity(controller), "archives": []}
    for case in CASES:
        original = RAW/case
        assert {p.name for p in original.iterdir()} == set(MEMBERS)
        files = {name:(original/name).read_bytes() for name in MEMBERS}
        seal = json.loads(files["SEAL.json"])
        assert not seal["observed_excess"]
        for name, key in (("SUMMARY.json","summary_sha256"),("TRACE.jsonl","trace_sha256")):
            assert identity(files[name])["sha256"] == seal[key]
        assert json.loads(files["SUMMARY.json"])["status"] == "PROVISIONAL"
        target = HERE/f"INITIAL_{case}.zip"
        with ZipFile(target,"x",compression=ZIP_DEFLATED,compresslevel=6) as archive:
            for name in MEMBERS:
                item = ZipInfo(name,(2026,12,5,0,0,0))
                item.compress_type = ZIP_DEFLATED
                archive.writestr(item,files[name],compresslevel=6)
        with ZipFile(target) as archive:
            assert archive.namelist() == list(MEMBERS) and archive.testzip() is None
            rows = []
            for item in archive.infolist():
                data = archive.read(item)
                assert data == files[item.filename] and len(data) == item.file_size
                rows.append({"path":item.filename,"crc32":f"{item.CRC:08x}",**identity(data)})
        index["archives"].append({"case":case,"path":target.name,
                                  **identity(target.read_bytes()),"members":rows})
    with (HERE/"ARCHIVE_INDEX.json").open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(index,stream,indent=2,sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
