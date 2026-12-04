"""Strict manifest and path primitives for the D335 corrective release."""
from hashlib import file_digest
import json
from pathlib import Path
import re


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def exact_pairs(pairs):
    result = {}
    for key, val in pairs:
        require(key not in result, f"DUPLICATE_JSON_KEY {key}")
        result[key] = val
    return result


def load_json(path):
    return parse_json(path.read_bytes())


def parse_json(blob):
    def reject_constant(value):
        raise ValueError(f"INVALID_JSON_CONSTANT {value}")

    if isinstance(blob, bytes):
        blob = blob.decode("utf-8")
    return json.loads(blob, object_pairs_hook=exact_pairs, parse_constant=reject_constant)


def fields(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys), "BAD_SCHEMA")


def number(value, low, high, name):
    require(type(value) is int and low <= value <= high, f"BAD_LIMIT {name}")
    return value


def sha(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def verified(path, expected):
    require(type(expected) is str and re.fullmatch("[0-9a-f]{64}", expected), "BAD_HASH_SCHEMA")
    require(path.is_file() and sha(path) == expected, f"STALE_IDENTITY {path}")


def contained(path, root):
    require(type(path) is str or isinstance(path, Path), "BAD_PATH")
    literal = Path(path)
    p = literal.resolve()
    require(literal == p and ":" not in str(literal)[len(literal.drive):], f"PATH_ALIAS {literal}")
    require(p != root and p.is_relative_to(root), f"PATH_ESCAPE {p}")
    return p


def child(root, relative):
    require(type(relative) is str and bool(relative), "BAD_RELATIVE_PATH")
    p = Path(relative)
    require(not p.is_absolute() and not p.drive and ".." not in p.parts and ":" not in relative,
            f"PATH_ESCAPE {relative}")
    return contained(root / p, root)


def unique_file(path, blob):
    with path.open("xb") as f:
        f.write(blob)
    require(path.read_bytes() == blob, f"WRITE_READBACK_MISMATCH {path}")


def write_json(path, obj):
    unique_file(path, (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
