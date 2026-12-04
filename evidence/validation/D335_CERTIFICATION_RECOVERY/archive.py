"""Create and independently readable index of bounded raw controls and terminal evidence."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from binding import load_json, require, sha, unique_file, write_json
from qualify import SCRATCH
from audit_driver import HERE


def preserve_first_failed_driver():
    destination = SCRATCH/"initial-valid-valid/predecessor-audit_driver.py"
    if destination.is_file():
        return
    current = (HERE/"audit_driver.py").read_bytes()
    start = current.index(b"    system_roots =")
    end = current.index(b"    env.update", start)
    predecessor = current[:start] + b'    system = Path(env["SystemRoot"])\n' + current[end:]
    expected = load_json(SCRATCH/"initial-valid-valid.json")["sources"]["audit_driver.py"]
    require(sha256(predecessor).hexdigest() == expected, "FAILED_DRIVER_RECONSTRUCTION_MISMATCH")
    unique_file(destination, predecessor)


def pack(output, paths):
    require(sum(path.stat().st_size for _, path in paths) < 2*(1 << 30), "RAW_EVIDENCE_LIMIT")
    index = []
    with ZipFile(output, "x", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for relative, path in sorted(paths):
            data = path.read_bytes()
            archive.writestr(relative, data)
            index.append({"path": relative, "bytes": len(data), "sha256": sha256(data).hexdigest()})
    with ZipFile(output) as archive:
        require(archive.namelist() == [x["path"] for x in index], "RAW_ARCHIVE_ORDER")
        for row in index:
            data = archive.read(row["path"])
            require(len(data) == row["bytes"] and sha256(data).hexdigest() == row["sha256"],
                    f"ARCHIVE_MEMBER_MISMATCH {row['path']}")
    return {"archive_sha256": sha(output), "bytes": output.stat().st_size, "members": index}


def main():
    if sys.argv[1:] == ["predecessor"]:
        preserve_first_failed_driver()
        return
    if sys.argv[1:] == ["exercise"]:
        source = SCRATCH/"final-path-valid"
        output = SCRATCH/"qualification-archive.zip"
        paths = [(path.name, path) for path in (source/"receipt.json", source/"D335Audit.log")]
        index = pack(output, paths)
        try:
            pack(output, paths)
        except FileExistsError:
            require(sha(output) == index["archive_sha256"], "ARCHIVE_REPLACED")
        else:
            raise ValueError("ARCHIVE_NONREPLACEMENT_FALSE_PASS")
        write_json(SCRATCH/"qualification-archive.json", index)
        return
    paths = []
    for file in SCRATCH.rglob("*"):
        relative = file.relative_to(SCRATCH)
        if file.is_file() and relative.parts[0] != "custody":
            paths.append((relative.as_posix(), file))
    write_json(HERE/"RAW_EVIDENCE_INDEX.json", pack(HERE/"RAW_EVIDENCE.zip", paths))


if __name__ == "__main__":
    main()

