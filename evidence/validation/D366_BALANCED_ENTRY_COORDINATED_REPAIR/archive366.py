"""D366 administrative custody of sealed bytes. Does not evaluate candidate maps."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
import json
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = ROOT / "runs" / "d366-initial-v1"
CASES = ("M1","M2","M3","M4","U1","U2","U3","U4")


def write_once(path, data):
    with path.open("xb") as f:
        f.write(data)


def row(path):
    return {"path": path.name, "bytes": path.stat().st_size,
            "sha256": sha256(path.read_bytes()).hexdigest()}


def run():
    if shutil.disk_usage(ROOT).free < 32 * (1 << 30):
        raise RuntimeError("archive headroom blocked")
    receipt = (RUN / "CONTROLLER.jsonl").read_bytes()
    controller = [json.loads(line) for line in receipt.splitlines()]
    cases = [r["case"] for r in controller if r["event"]=="sealed"]
    assert cases == list(CASES)[:len(cases)]
    # Only seal-bearing original records are described as sealed; retain any spent prefix.
    dirs = sorted(x for x in RUN.iterdir() if x.is_dir())
    archives = []
    for src in dirs:
        assert src.name in CASES and all(f.is_file() for f in src.iterdir())
        name = HERE / f"INITIAL_{src.name}.zip"
        with ZipFile(name, "x", compression=ZIP_DEFLATED, compresslevel=7) as z:
            for f in sorted(src.iterdir()):
                z.write(f, arcname=f.name)
        checks = []
        with ZipFile(name) as z:
            for f in sorted(src.iterdir()):
                member = z.getinfo(f.name)
                meta = row(f)
                assert member.file_size == meta["bytes"]
                assert sha256(z.read(member)).hexdigest() == meta["sha256"]
                checks.append(meta | {"crc32": member.CRC})
        assert name.stat().st_size <= 1 << 26
        archives.append(row(name) | {"case": src.name, "members": checks})
    write_once(HERE/"CONTROLLER.jsonl", receipt)
    write_once(HERE/"ARCHIVE_INDEX.json",
               (json.dumps({"protocol":"D366 sealed raw logical members","launcher_cases":list(CASES),
                            "controller":row(HERE/"CONTROLLER.jsonl"),"sealed_cases":cases,
                            "archives":archives},indent=2)+"\n").encode())
    print("archived", len(archives), "originals and",
          sum(len(a["members"]) for a in archives), "raw members")


if __name__ == "__main__":
    run()
