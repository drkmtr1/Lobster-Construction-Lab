"""Bind the installed V5 release and the narrowly scoped Windows lifecycle fix."""

import hashlib
import importlib.util
from pathlib import Path, PurePosixPath
import sys


MANIFEST = "a2ec21367bbb0d1486296f7689df6a33c3ac57b6c714bb02b069a5f273e1c0d0"
COORDINATOR = "00da3122155ac845a322fb40b19f94eaea2ce6546c9a81bdb4c753521308fe9f"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def repaired_coordinator(raw):
    if sha(raw) != COORDINATOR:
        raise ValueError("Coordinator differs from the exact reviewed predecessor")
    first = b"from contextlib import contextmanager"
    second = b"with _db(root) as con: _check_ns(con,namespace)"
    if raw.count(first) != 1 or raw.count(second) != 2:
        raise ValueError("SQLite ownership repair anchor changed")
    return raw.replace(first, b"from contextlib import closing, contextmanager").replace(
        second, b"with closing(_db(root)) as con: _check_ns(con,namespace)")


def activate(app):
    """Load only the two fixed namespace-check closes. Never edit installed files."""
    path = app / "coordinator.py"
    spec = importlib.util.spec_from_file_location("coordinator", path)
    if "coordinator" in sys.modules:
        raise RuntimeError("Coordinator was imported before the bridge applied the Windows repair")
    module = importlib.util.module_from_spec(spec)
    sys.modules["coordinator"] = module
    exec(compile(repaired_coordinator(path.read_bytes()), str(path), "exec"), module.__dict__)


def inventory(app):
    manifest = (app / "PACKAGE-SHA256.txt").read_bytes()
    if sha(manifest) != MANIFEST:
        raise ValueError("Unqualified V5 package manifest")
    paths = {}
    for line in manifest.decode("utf-8-sig").splitlines():
        digest, name = line.split("  ", 1)
        rel = PurePosixPath(name)
        if rel.is_absolute() or ".." in rel.parts or name in paths:
            raise ValueError("Unsafe package entry")
        path = app.joinpath(*rel.parts)
        if not path.resolve().is_relative_to(app) or path.is_symlink():
            raise ValueError("Package file redirects outside installation")
        if sha(path.read_bytes()) != digest:
            raise ValueError(f"Installed package differs at {name}")
        paths[name] = digest
    # Fail if a new loadable module or DLL can shadow the qualified implementation.
    scopes = [app, app / "tests", app / "windows-runtime"]
    for directory in scopes:
        for path in directory.iterdir():
            if path.is_file() and path.suffix.lower() in {".py", ".pyc", ".pyd", ".dll", ".zip", ".exe", "._pth"}:
                if path.relative_to(app).as_posix() not in paths:
                    raise ValueError(f"Uninventoried executable input {path.name}")
    return dict(manifest_sha256=MANIFEST, files=paths,
                effective_coordinator_sha256=sha(repaired_coordinator((app / "coordinator.py").read_bytes())))
