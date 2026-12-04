"""Read-only snapshot comparison for the exact physical B1 search roots."""
from pathlib import Path
import os
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from binding import load_json, require, verified


def physical_inventory(root):
    require(os.name == "nt" and root.is_dir() and root.resolve() == root, f"UNBOUND_LIBRARY {root}")
    seen = set()
    found = []
    pending = [root]
    while pending:
        with os.scandir(pending.pop()) as contents:
            for entry in contents:
                attributes = entry.stat(follow_symlinks=False)
                require(not attributes.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                        f"REPARSE_INPUT {entry.path}")
                path = Path(entry.path)
                if entry.is_dir(follow_symlinks=False):
                    pending.append(path)
                else:
                    require(entry.is_file(follow_symlinks=False), f"NON_REGULAR_INPUT {path}")
                    key = path.relative_to(root).as_posix()
                    require(key.casefold() not in seen, f"CASE_ALIAS {key}")
                    seen.add(key.casefold())
                    found.append([key, attributes.st_size, attributes.st_mtime_ns])
    return sorted(found)


def verify_snapshot(path, digest, roots):
    verified(path, digest)
    snapshot = load_json(path)
    require(set(snapshot) == {str(root) for root in roots}, "RELEASE_LIBRARY_ROSTER_MISMATCH")
    for root in roots:
        require(physical_inventory(root) == snapshot[str(root)], f"RELEASE_LIBRARY_CHANGED {root}")


def main():
    path = Path(sys.argv[1]).resolve()
    obj = load_json(path)
    roots = [Path(x) for x in obj["roots"]]
    from audit_driver import LEAN
    roots.append(LEAN.parent.parent/"lib/lean")
    verify_snapshot(path.with_name("LIBRARY_SNAPSHOT.json"), obj["library_snapshot"], roots)
    python = obj["python"]
    require(sys.version == python["version"], "CHANGED_PYTHON_VERSION")
    for file, digest in python["files"].items():
        verified(Path(file), digest)
    print("Release inventory and Python runtime agree", flush=True)


if __name__ == "__main__":
    main()

