"""Package and rehash the exact retained D350 run directories after drain."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic, process_time
from zipfile import ZIP_DEFLATED, ZipFile


def retained(scratch, kind):
    for path in sorted(scratch.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(scratch)
        name = relative.parts[0]
        if kind == "INITIAL":
            keep = name.startswith(("S1-", "S2-", "S3-", "S4-", "S5-", "S6-", "DISCOVERY_"))
        elif kind == "RECOVERY":
            keep = name.startswith("qual-") or name in {"QUALIFICATION.json", "STDIN_GUARD_ADVERSE.txt"}
        else:
            keep = name.startswith(("S2-r3-allocation-r4", "RERUN_"))
        if keep:
            yield relative, path


def main(scratch, output, kind):
    if kind not in {"INITIAL", "RECOVERY", "RERUN"}:
        raise ValueError("Unknown archive scope")
    start_cpu, start_wall = process_time(), monotonic()
    entries = list(retained(scratch, kind))
    chunks, group, size = [], [], 0
    for row in entries:
        n = row[1].stat().st_size
        if not 0 <= n <= 36 << 20:
            raise ValueError("Member too large")
        if group and size + n > 36 << 20:
            chunks.append(group)
            group, size = [], 0
        group.append(row)
        size += n
    if group:
        chunks.append(group)
    archives = []
    for number, group in enumerate(chunks, 1):
        path = output / f"{kind}_RAW_{number}.zip"
        members = []
        with ZipFile(path, "x", compression=ZIP_DEFLATED, compresslevel=6) as archive:
            for relative, source in group:
                raw = source.read_bytes()
                name = "run/" + relative.as_posix()
                archive.writestr(name, raw)
                members.append({"path": name, "length": len(raw), "sha256": sha256(raw).hexdigest()})
        with ZipFile(path) as archive:
            if archive.namelist() != [row["path"] for row in members] or archive.testzip() is not None:
                raise ValueError("Bad archive inventory or CRC")
            for row in members:
                data = archive.read(row["path"])
                if len(data) != row["length"] or sha256(data).hexdigest() != row["sha256"]:
                    raise ValueError("Archive round trip differs")
        archives.append({"path": path.name, "length": path.stat().st_size,
                         "sha256": sha256(path.read_bytes()).hexdigest(), "members": members})
    with (output / f"{kind}_RAW_INDEX.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"archives": archives, "cpu_seconds": process_time() - start_cpu,
                   "wall_seconds": monotonic() - start_wall},
                  stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
