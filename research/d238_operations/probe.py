"""D238 static import-closure and runtime probe; use intended venv with -B -."""
import ast
import ctypes
from hashlib import sha256
import importlib.machinery
import json
from pathlib import Path
import platform
import sys


ROOT = Path.cwd().resolve()
OPS = ROOT / "research/d238_operations"
CONFIG = json.loads((OPS / "binding.json").read_bytes())
SCIENCE = CONFIG["science"]
MANIFEST = json.loads((ROOT / SCIENCE["manifest_path"]).read_bytes())
FROZEN = json.loads((ROOT / "evidence/validation/D238_OPERATIONAL_QUALIFICATION_001/FROZEN_SOURCE.json").read_bytes())
RUNTIME = json.loads((ROOT / SCIENCE["runtime_path"]).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def closure():
    finder = importlib.machinery.PathFinder
    base = Path(sys.base_prefix).resolve()
    venv = ROOT / ".venv"
    paths = tuple(dict.fromkeys(Path(value or ".").resolve() for value in sys.path))
    assert paths[0] == ROOT
    assert set(paths) <= {ROOT, base, base / "python313.zip", base / "DLLs", base / "Lib",
                          venv, venv / "Lib/site-packages"}
    for name in ("lcl", "research"):
        locations = [spec for path in paths if (spec := finder.find_spec(name, [str(path)]))]
        assert len(locations) == 1
        assert tuple(map(Path, locations[0].submodule_search_locations)) == (ROOT / name,)
        assert locations[0].origin == (str(ROOT / "lcl/__init__.py") if name == "lcl" else None)
    sources = sorted({p for p in MANIFEST["files"] if p.endswith(".py")}
                     | {p for p in FROZEN["files"] if p.endswith(".py")})
    stdlib = set()
    for relative in sources:
        source = ROOT / relative
        if relative.startswith("research/"):
            folder = source.parent
            package = finder.find_spec(folder.name, [str(folder.parent)])
            assert package and package.origin is None
            assert tuple(map(Path, package.submodule_search_locations)) == (folder,)
        location = finder.find_spec(source.stem, [str(source.parent)])
        assert location and Path(location.origin).resolve() == source, relative
        for suffix in (".pyc", ".pyo"):
            assert not source.with_suffix(suffix).exists(), relative
            assert not tuple((source.parent / "__pycache__").glob(source.stem + ".*" + suffix)), relative
        for node in ast.walk(ast.parse(source.read_bytes())):
            if isinstance(node, ast.Import):
                stdlib.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
                stdlib.add(node.module.split(".")[0])
    assert stdlib - sys.stdlib_module_names <= {"lcl", "research"}
    for name in stdlib & sys.stdlib_module_names:
        assert not finder.find_spec(name, [str(ROOT), str(venv / "Lib/site-packages")]), name
    assert not any(name.split(".")[0] in ("lcl", "research", "sitecustomize", "usercustomize")
                   for name in sys.modules)
    return sources, [str(p) for p in paths], len(stdlib & sys.stdlib_module_names)


def main():
    assert sys.dont_write_bytecode and sys.implementation.name == "cpython"
    assert sys.version == RUNTIME["python"] and platform.machine() == "AMD64"
    launcher, base = Path(sys.executable), Path(sys._base_executable)
    venv = ROOT / ".venv"
    assert launcher == ROOT / RUNTIME["launcher"] and Path(sys.prefix) == venv
    dll_name = ctypes.create_unicode_buffer(32768)
    query = ctypes.WinDLL("kernel32", use_last_error=True).GetModuleFileNameW
    query.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint32]
    query.restype = ctypes.c_uint32
    count = query(sys.dllhandle, dll_name, len(dll_name))
    assert 0 < count < len(dll_name)
    dll = Path(dll_name.value)
    assert dll == Path(sys.base_prefix) / "python313.dll"
    artifacts = {"launcher": launcher, "base": base, "dll": dll, "venv_cfg": venv / "pyvenv.cfg"}
    assert {key: digest(path) for key, path in artifacts.items()} == RUNTIME["sha256"]
    for relative, expected in (MANIFEST["files"] | FROZEN["files"]).items():
        assert digest(ROOT / relative) == expected, relative
    sources, startup, checks = closure()
    print(json.dumps({"python": sys.version, "artifacts": {k: str(v) for k, v in artifacts.items()},
                      "sha256": RUNTIME["sha256"], "bytecode_generation_disabled": True,
                      "scientific_modules_imported": [], "source_paths": sources, "startup_paths": startup,
                      "stdlib_shadow_checks": checks, "closure_cache_objects": 0,
                      "manifest_bindings": len(MANIFEST["files"])}))


if __name__ == "__main__":
    main()
