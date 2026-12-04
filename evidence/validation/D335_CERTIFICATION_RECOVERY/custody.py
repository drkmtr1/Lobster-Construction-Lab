"""Read-only B1 authentication, physical inventories, and runtime binding."""
from hashlib import sha256
import importlib
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from binding import load_json, require, sha, verified, write_json
from audit_driver import HERE, HISTORY, LEAN, ORIGIN, TARGET_SHA, resolve_module

OLD = HERE.parent/"D334_POLYNOMIAL_REDUCTION_CERTIFICATION"
SDK = LEAN.parent.parent
SDK_ZIP = HISTORY/"lean-4.30.0-windows.zip"
PIN = "099ec10e6484e778d9f8108298d8de7afd91fc5c"
GIT = Path(r"C:\Program Files\Git\cmd\git.exe")


def inventory(root):
    require(root.is_dir() and root.resolve() == root, f"UNBOUND_LIBRARY {root}")
    found = {}
    pending = [root]
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as contents:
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
                    require(key.casefold() not in found, f"CASE_ALIAS {key}")
                    found[key.casefold()] = (key, attributes.st_size, attributes.st_mtime_ns)
    return sorted(found.values())


def check_inventory(root, rows):
    observed = inventory(root)
    require([(name, size) for name, size, _ in observed] ==
            sorted((row["path"], row["bytes"]) for row in rows), f"INVENTORY_CHANGED {root}")
    for row in rows:
        verified(root/row["path"], row["sha256"])
    require(observed == inventory(root), f"DURING_HASH_MUTATION {root}")
    return observed


def git(path, *args):
    proc = subprocess.run([str(GIT), "-C", str(path), *args], check=True, capture_output=True, timeout=60)
    return proc.stdout.decode("utf-8").strip()


def python_binding():
    import ctypes
    import json
    import subprocess
    import pathlib
    import zipfile
    import _ctypes
    import _hashlib
    import _winapi
    import msvcrt
    modules = (ctypes, json, subprocess, pathlib, zipfile, _ctypes, _hashlib, _winapi, msvcrt)
    paths = [Path(sys.executable), *[Path(m.__file__) for m in modules if hasattr(m, "__file__")]]
    dll = Path(sys.base_prefix)/f"python{sys.version_info.major}{sys.version_info.minor}.dll"
    require(dll.is_file(), "MISSING_ACTUAL_PYTHON_DLL")
    paths.append(dll)
    return {"version": sys.version, "files": {str(path): sha(path) for path in paths}}


def main():
    started = time.monotonic()
    cpu = time.process_time()
    plan = load_json(HISTORY/"certification-input/plan.json")
    summaries = []
    bound = {}
    project = Path(plan["output"])
    products = load_json(OLD/"COMPILED_ARTIFACTS.json")["physical_outputs"]
    require(len(products) == 164 and sum(p["bytes"] for p in products) == 68676920, "WRONG_PROJECT_INVENTORY")
    bound[str(project)] = check_inventory(project, products)
    verified(project/"Next/TreeEncodingPolynomialParityPacket.olean", TARGET_SHA)
    deps = load_json(OLD/"DEPENDENCY_IDENTITIES.json")
    package_root = Path(plan["source"])/".lake/packages"
    for package in deps["pinned_packages"]:
        checkout = package_root/package["name"]
        require(git(checkout, "rev-parse", "HEAD") == package["rev"] and not git(
            checkout, "status", "--porcelain", "--untracked-files=no"), f"PACKAGE_CHANGED {checkout}")
        summaries.append({"package": package["name"], "pin": package["rev"]})
    source = Path(plan["source"])
    require(git(source, "rev-parse", "HEAD") == PIN and not git(source, "status", "--porcelain",
            "--untracked-files=no"), "PROJECT_SOURCE_CHANGED")
    manifest = load_json(source/"lake-manifest.json")
    require({x["name"]: x["rev"] for x in manifest["packages"]} ==
            {x["name"]: x["rev"] for x in deps["pinned_packages"]}, "MANIFEST_PACKAGE_SET_CHANGED")
    modules = load_json(OLD/"PROJECT_MODULES.json")["project_modules_in_build_order"]
    require(len(modules) == 163, "BAD_MODULE_COUNT")
    for row in modules:
        path = source/("/".join(row["module"].split(".")) + ".lean")
        verified(path, row["sha256"])
    dep_paths = [Path(p) for p in plan["dependency_roots"]]
    dep_files = deps["library_artifacts"]
    require(len(dep_paths) == 8 and len(dep_files) == 32579 and sum(
        row["bytes"] for row in dep_files) == 2373077701, "WRONG_DEPENDENCY_INVENTORY")
    for root in dep_paths:
        name = root.parents[3].name
        bound[str(root)] = check_inventory(root, [row for row in dep_files if row["package"] == name])
    verified(SDK_ZIP, "5aadc39694d3805766879419cdd706de0313d3db65d188e3a17eef5a9bc462e9")
    allowed = {"lean.exe", "libleanshared.dll", "libleanshared_1.dll", "libleanshared_2.dll", "libInit_shared.dll",
               "libLake_shared.dll", "libc++.dll", "zlib1.dll", "leantar.exe", "libLLVM-19.dll"}
    stdlib = SDK/"lib/lean"
    with ZipFile(SDK_ZIP) as archive:
        prefix = "lean-4.30.0-windows/"
        root = prefix + "lib/lean/"
        stdrows = [m for m in archive.infolist() if not m.is_dir() and m.filename.startswith(root)]
        require(len(stdrows) == 11519, "WRONG_SDK_LIBRARY_COUNT")
        lookup = {member.filename[len(root):]: member for member in stdrows}
        bound[str(stdlib)] = inventory(stdlib)
        require([(name, size) for name, size, _ in bound[str(stdlib)]] ==
                sorted((rel, row.file_size) for rel, row in lookup.items()), "SDK_LIBRARY_INVENTORY_CHANGED")
        for rel, row in lookup.items():
            require(sha(stdlib/rel) == sha256(archive.read(row)).hexdigest(), f"SDK_LIBRARY_CHANGED {rel}")
        for name in sorted(allowed):
            raw = archive.read(prefix + "bin/" + name)
            verified(SDK/"bin"/name, sha256(raw).hexdigest())
    all_roots = [project, *dep_paths, stdlib]
    exact_imports = {module: str(resolve_module(all_roots,module)) for module in deps["direct_nonproject_import_names"]}
    require(len(exact_imports) == 51, "WRONG_DIRECT_IMPORT_COUNT")
    owners = {}
    for location, rows in bound.items():
        for rel, _, _ in rows:
            if rel.endswith(".olean"):
                require(rel.casefold() not in owners, f"SHADOWED_MODULE {rel}")
                owners[rel.casefold()] = location
    require(len(owners) == 5431, "WRONG_OLEAN_INVENTORY")
    out = Path(sys.argv[1])
    write_json(out/"LIBRARY_SNAPSHOT.json", bound)
    write_json(out/"B1_INPUTS.json", {"roots": list(map(str, [project, *dep_paths])),
               "ordered_imports": exact_imports, "project": str(project), "target": ORIGIN,
               "library_snapshot": sha(out/"LIBRARY_SNAPSHOT.json"), "python": python_binding()})
    write_json(out/"CUSTODY_ACCOUNT.json", {"project_products": len(products), "project_bytes": 68676920,
               "project_sources": len(modules), "dependencies": len(dep_files), "dependency_bytes": 2373077701,
               "sdk_files": len(stdrows), "import_owners": len(owners), "direct_imports": len(exact_imports),
               "package_pins": summaries, "wall_s": round(time.monotonic()-started, 3),
               "cpu_s": round(time.process_time()-cpu, 3)})
    print("B1 physical inventory authenticated", flush=True)


if __name__ == "__main__":
    main()

