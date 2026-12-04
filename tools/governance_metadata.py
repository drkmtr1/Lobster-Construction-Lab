"""Read-only structural/navigation helper, not scientific or governance certification."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import sys


class InvalidRecord(ValueError):
    pass


def unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise InvalidRecord(f"duplicate JSON key: {key}")
        out[key] = value
    return out


def bad_constant(value):
    raise InvalidRecord(f"nonfinite JSON constant: {value}")


def finite_float(value):
    result = float(value)
    if not math.isfinite(result):
        raise InvalidRecord("nonfinite JSON number")
    return result


def safe_file(root: Path, name: str) -> Path:
    if not isinstance(name, str) or not name or "\\" in name or any(ord(c) < 32 for c in name) or ":" in name:
        raise InvalidRecord("invalid repository-relative path")
    pp = PurePosixPath(name)
    if pp.is_absolute() or any(x in ("", ".", "..") for x in name.split("/")):
        raise InvalidRecord(f"unsafe path: {name}")
    path = (root / name).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise InvalidRecord(f"path escapes root or is not a file: {name}")
    return path


def load(root: Path, name: str, *, schemas=(1,), max_bytes=1_000_000):
    p = safe_file(root, name)
    if max_bytes is not None and p.stat().st_size > max_bytes:
        raise InvalidRecord("record exceeds 1 MB administrative limit")
    with p.open(encoding="utf-8") as f:
        record = json.load(f, object_pairs_hook=unique, parse_constant=bad_constant, parse_float=finite_float)
    if not isinstance(record, dict) or type(record.get("schema")) is not int or record["schema"] not in schemas:
        raise InvalidRecord("expected schema " + " or ".join(map(str, schemas)) + " object")
    return record


def nonempty(record, fields):
    for field in fields:
        if not isinstance(record.get(field), str) or not record[field].strip() or len(record[field]) > 8192:
            raise InvalidRecord(f"missing/invalid field: {field}")


def verify_refs(root, record, required):
    refs = record.get("references")
    if not isinstance(refs, dict) or not set(required).issubset(refs):
        raise InvalidRecord("required references absent")
    if len(refs) > 100:
        raise InvalidRecord("too many references")
    for key, ref in refs.items():
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
            raise InvalidRecord(f"invalid reference: {key}")
        nonempty(ref, ("path", "sha256"))
        if not re.fullmatch(r"[a-f0-9]{64}", ref["sha256"]):
            raise InvalidRecord(f"invalid SHA-256: {key}")
        path = safe_file(root, ref["path"])
        if path.stat().st_size > 100_000_000:
            raise InvalidRecord(f"reference exceeds 100 MB administrative limit: {key}")
        with path.open("rb") as f:
            actual = hashlib.file_digest(f, "sha256").hexdigest()
        if actual != ref["sha256"]:
            raise InvalidRecord(f"source identity mismatch: {key}")
    return refs


def literal(s):
    # Escape newlines and control characters in the indented literal output.
    return json.dumps(s, ensure_ascii=False)


def render(kind, root, name):
    root = Path(root).resolve(strict=True)
    record = load(root, name)
    if record.get("mode") not in ("Discovery", "Development", "Certification", "Mixed", "Administrative"):
        raise InvalidRecord("invalid mode")
    if kind == "qualification":
        fields = ("record_id", "component", "mode", "scope", "environment", "identity", "executed_controls", "observed_limits", "exclusions", "invalidation_conditions")
        refs = verify_refs(root, record, ("source", "execution", "math_review", "implementation_review"))
        reviewers = record.get("reviewers")
        if not isinstance(reviewers, list) or len(reviewers) != 2:
            raise InvalidRecord("expected two recorded reviewer roles")
        review_refs = {"mathematical-scope": "math_review",
                       "implementation-readiness": "implementation_review"}
        for reviewer in reviewers:
            if not isinstance(reviewer, dict):
                raise InvalidRecord("invalid reviewer")
            nonempty(reviewer, ("role", "identity", "evidence_ref"))
            if review_refs.get(reviewer["role"]) != reviewer["evidence_ref"]:
                raise InvalidRecord("reviewer evidence does not match its role")
        if {x["role"] for x in reviewers} != review_refs.keys():
            raise InvalidRecord("incorrect reviewer roles")
        # Distinct strings are only a structural check, not evidence of independence.
        if len({x["identity"] for x in reviewers}) != 2 or len({x["evidence_ref"] for x in reviewers}) != 2:
            raise InvalidRecord("reviewer identity/evidence duplication requires resolution")
    elif kind == "closeout":
        fields = ("task_id", "mode", "observed_outcome", "limitations")
        refs = verify_refs(root, record, ("packet", "proof_or_evidence", "accounting", "review", "disposition"))
    else:
        raise InvalidRecord("unsupported record kind")
    nonempty(record, fields)
    heading = ("# Generated navigation — not acceptance or qualification\n\n"
               "Structural source-identity check only. Read actual evidence; no scientific or authority inference.\n\n")
    lines = [f"Record: {literal(name)}"]
    for field in fields:
        lines.append(f"- {field}: {literal(record[field])}")
    if kind == "qualification":
        for reviewer in reviewers:
            lines.append(f"- recorded reviewer: {literal(reviewer['role'])}, {literal(reviewer['identity'])}, {literal(reviewer['evidence_ref'])}")
    lines.extend(("", "Source references (repository-relative):"))
    for key, ref in sorted(refs.items()):
        lines.append(f"- {literal(key)}: {literal(ref['path'])} (sha256 {ref['sha256']})")
    # Keep untrusted record content out of Markdown link and HTML parsing.
    return heading + "\n".join("    " + line if line else "" for line in lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind", choices=("qualification", "closeout"))
    p.add_argument("--root", required=True)
    p.add_argument("--record", required=True)
    a = p.parse_args()
    try:
        output = render(a.kind, a.root, a.record)
        if hasattr(sys.stdout, "buffer"):
            sys.stdout.buffer.write(output.encode("utf-8"))
        else:
            sys.stdout.write(output)
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(f"BLOCKED: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
