"""Lossless streaming custody of D361's retained outputs. No candidate imports."""

from binascii import crc32
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAX_PART = 31 * (1 << 20)
MAX_OBJECT = 32 * (1 << 20)
BLOCK = 1 << 16


class BoundedWriter:
    def __init__(self, stream):
        self.stream = stream

    def write(self, data):
        if self.stream.tell() + len(data) > MAX_OBJECT:
            raise ValueError("D361_ARCHIVE_OBJECT_LIMIT")
        return self.stream.write(data)

    def __getattr__(self, name):
        return getattr(self.stream, name)


def stream_identity(stream, destination=None):
    digest = sha256()
    length = crc = 0
    while chunk := stream.read(BLOCK):
        length += len(chunk)
        digest.update(chunk)
        crc = crc32(chunk, crc)
        if destination is not None and destination.write(chunk) != len(chunk):
            raise OSError("D361_ARCHIVE_SHORT_WRITE")
    return {"bytes": length, "sha256": digest.hexdigest(), "crc32": crc}


def capture(root, label, selection):
    sources = []
    for name in sorted(selection):
        start = root / name
        if start.resolve() != start:
            raise ValueError("D361_ARCHIVE_INDIRECT_PATH")
        sources.extend(p for p in (start.rglob("*") if start.is_dir() else (start,)) if p.is_file())
    if not sources or len(sources) != len(set(sources)):
        raise ValueError("D361_ARCHIVE_EMPTY_OR_REPEATED_INPUT")

    batches = [[]]
    planned = 0
    for path in sorted(sources):
        if path.resolve() != path or not path.is_relative_to(root):
            raise ValueError("D361_ARCHIVE_UNBOUND_MEMBER")
        size = path.stat().st_size
        if size > MAX_PART:
            raise ValueError("D361_ARCHIVE_MEMBER_NEEDS_REVIEWED_SPLIT: " + str(path))
        if planned + size > MAX_PART:
            batches.append([])
            planned = 0
        batches[-1].append((path, size))
        planned += size

    index = HERE / f"{label}_RAW_INDEX.json"
    targets = [HERE / f"{label}_RAW_{i:02d}.zip" for i in range(1, len(batches) + 1)]
    if index.exists() or any(path.exists() for path in targets):
        raise ValueError("D361_ARCHIVE_NONEXCLUSIVE_OUTPUT")
    indexed = []
    for target, batch in zip(targets, batches, strict=True):
        members = []
        with target.open("xb") as out:
            with ZipFile(BoundedWriter(out), "w", compression=ZIP_DEFLATED,
                         compresslevel=6, allowZip64=False) as archive:
                for path, size in batch:
                    rel = path.relative_to(root).as_posix()
                    with path.open("rb") as stream, archive.open(rel, "w") as member:
                        identity = stream_identity(stream, member)
                    if identity["bytes"] != size:
                        raise ValueError("D361_ARCHIVE_INPUT_CHANGED: " + rel)
                    members.append({"path": rel, **identity})
        with ZipFile(target) as archive:
            if archive.namelist() != [entry["path"] for entry in members]:
                raise ValueError("D361_ARCHIVE_MEMBER_INVENTORY_CHANGED")
            for entry in members:
                name = entry["path"]
                info = archive.getinfo(name)
                with archive.open(name) as member:
                    actual = stream_identity(member)
                expected = {key: entry[key] for key in ("bytes", "sha256", "crc32")}
                if actual != expected or info.file_size != entry["bytes"] or info.CRC != entry["crc32"]:
                    raise ValueError("D361_ARCHIVE_READBACK_MISMATCH: " + name)
        with target.open("rb") as stream:
            identity = stream_identity(stream)
        if identity["bytes"] > MAX_OBJECT:
            raise ValueError("D361_ARCHIVE_OBJECT_READBACK_LIMIT")
        indexed.append({"path": target.name, "bytes": identity["bytes"],
                        "sha256": identity["sha256"], "members": members})
    with index.open("x", encoding="utf-8", newline="\n") as out:
        json.dump({"schema": 1, "scratch": root.name, "archives": indexed}, out, indent=2)
        out.write("\n")
    print(label, "archives", len(indexed), "members", len(sources), flush=True)


def main():
    if len(sys.argv) != 3:
        raise ValueError("expected exact scratch slug and archive scope")
    slug, mode = sys.argv[1:]
    if re.fullmatch(r"d361-20261205-r[1-9][0-9]*", slug) is None:
        raise ValueError("D361_ARCHIVE_UNBOUND_SCRATCH_SLUG")
    root = ROOT / "runs" / slug
    if not root.is_dir() or root.resolve() != root:
        raise ValueError("D361_ARCHIVE_UNBOUND_SCRATCH_PATH")
    if mode == "qualification":
        special = {"QUALIFICATION.json", "controller-parser-fixed-selection"}
        prefix = "qual-"
    elif mode == "science":
        special = {"DISCOVERY_START.json", "DISCOVERY_RESULT.json"}
        prefix = "science-"
    else:
        raise ValueError("D361_ARCHIVE_UNREGISTERED_SCOPE")
    selection = {path.name for path in root.iterdir() if path.name.startswith(prefix) or path.name in special}
    capture(root, mode.upper() + "_" + slug.rsplit("-", 1)[-1].upper(), selection)


if __name__ == "__main__":
    main()
