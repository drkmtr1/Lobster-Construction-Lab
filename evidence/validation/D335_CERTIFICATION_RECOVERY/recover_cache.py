"""Hash-bound isolated extraction and exclusive recovery of missing dependency files."""
from pathlib import Path
import subprocess

from binding import child, load_json, require, unique_file, verified, write_json

ROOT = Path(__file__).resolve().parents[3]
HISTORY = ROOT/"runs/d334-cert-20261204T012711Z"
ARCHIVE = HISTORY/"compressed-cache-pre-unpack/a18235599b634712.ltar"
ARCHIVE_SHA = "3b6633d6e1f4ea5abfbe7ddb365cd6fd67935be4046239a31a365ed51e17f733"
LEANTAR = HISTORY/"toolchain/lean-4.30.0-windows/bin/leantar.exe"
PLAN = HISTORY/"repair-03-notation-output-plan.json"


def restore(extracted, destination, rows):
    mapping = []
    for row in rows:
        source = child(extracted, row["path"])
        target = child(destination, row["path"])
        verified(source, row["sha256"])
        require(source.stat().st_size == row["bytes"], "EXTRACTED_LENGTH_MISMATCH")
        if target.exists():
            verified(target, row["sha256"])
        mapping.append((source, target, row["sha256"]))
    require(len({t for _, t, _ in mapping}) == len(mapping), "DUPLICATE_CACHE_PATH")
    created = []
    for source, target, digest in mapping:
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            unique_file(target, source.read_bytes())
            verified(target, digest)
            created.append(str(target.relative_to(destination)))
    return created


def expected_rejection(fn, token):
    try:
        fn()
    except (ValueError, FileExistsError) as exc:
        require(token in str(exc), f"WRONG_CACHE_REJECTION {exc}")
        return str(exc)
    raise ValueError(f"CACHE_CONTROL_FALSE_PASS {token}")


def exercise(out, env):
    verified(ARCHIVE, ARCHIVE_SHA)
    verified(PLAN, "aedfdda3a079d42e010645363f4a220ec22f61c5b6f40859f8b8c940876bde4c")
    verified(LEANTAR, "00b3a90bb6804987e22b819b8c4f497b9a18c0c4222bd83c2f5df18bdb72a0f8")
    extracted, destination, partial = out/"extracted", out/"restored", out/"partial"
    for path in (extracted, destination, partial):
        path.mkdir(exist_ok=False)
    archive = out/ARCHIVE.name
    unique_file(archive, ARCHIVE.read_bytes())
    verified(archive, ARCHIVE_SHA)
    args = [str(LEANTAR), "--jobs", "1", "-v", "-C", str(extracted), "-x", str(archive)]
    with (out/"leantar.log").open("xb") as log:
        subprocess.run(args, cwd=out, env=env, stdout=log, stderr=subprocess.STDOUT,
                       timeout=90, check=True)
    rows = load_json(PLAN)
    require(len(rows) == 13 and sum(row["bytes"] for row in rows) == 1038360, "WRONG_CACHE_ROSTER")
    require({str(p.relative_to(extracted).as_posix()) for p in extracted.rglob("*") if p.is_file()}
            == {row["path"] for row in rows}, "UNEXPECTED_EXTRACTION_PATH")
    require(len(restore(extracted, destination, rows)) == 13, "INCOMPLETE_EXCLUSIVE_RESTORE")
    require(restore(extracted, destination, rows) == [], "EXISTING_BYTES_WERE_REPLACED")
    partial_error = expected_rejection(lambda: restore(partial, out, rows), "STALE_IDENTITY")
    traversal = expected_rejection(lambda: restore(extracted, destination,
                                    [rows[0] | {"path": "../outside"}]), "PATH_ESCAPE")
    wrong = child(partial, rows[0]["path"])
    wrong.parent.mkdir(parents=True)
    unique_file(wrong, b"keep these existing bytes")
    existing = expected_rejection(lambda: restore(extracted, partial, rows), "STALE_IDENTITY")
    require(wrong.read_bytes() == b"keep these existing bytes", "UNAUTHORIZED_REPLACEMENT")
    identity = expected_rejection(lambda: verified(wrong, ARCHIVE_SHA), "STALE_IDENTITY")
    write_json(out/"cache.json", {"argv": args, "archive_sha256": ARCHIVE_SHA, "verified": rows,
                                 "partial": partial_error, "escape": traversal,
                                 "existing_different": existing, "identity": identity})

