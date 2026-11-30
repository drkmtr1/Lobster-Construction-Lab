"""Bind the executed fixed-only source, runtime and input identities."""

import ast
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

ROOT = Path.cwd().resolve()
EXPECTED = set("""
lcl/__init__.py
lcl/verify.py
research/d242_binary_interior_kernel/originals.py
research/d244_terminal_cap/model.py
research/d253_size_six_cap/audit.py
research/d253_size_six_cap/model.py
research/d253_size_six_cap/named.py
research/d254_archived_donor/crosswalk.py
research/d259_small_return/core.py
research/d259_small_return/fixed.py
research/d259_small_return/packets.py
research/d259_small_return/targets.py
research/d261_exceptional_basis/basis.py
research/d261_exceptional_basis/fixed.py
research/d261_exceptional_basis/preflight.py
research/d261_exceptional_basis/targets.py
""".split())


def check_cache(paths):
    for source in paths:
        path = ROOT/source
        caches = list((path.parent/"__pycache__").glob(path.stem+".*.pyc"))
        if path.with_suffix(".pyc").exists() or caches:
            raise ValueError(f"admitted bytecode: {source}")


check_cache(EXPECTED)
from . import fixed


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def closure():
    paths = set()
    for module in tuple(sys.modules.values()):
        file = getattr(module, "__file__", None)
        if file:
            path = Path(file).resolve()
            if path.is_relative_to(ROOT) and ".venv" not in path.parts:
                paths.add(path.relative_to(ROOT).as_posix())
    fixed.require(paths == EXPECTED, f"exact current closure: {sorted(paths ^ EXPECTED)}")
    check_cache(paths)
    for source in paths:
        path = ROOT/source
        ast.parse(path.read_bytes(), filename=source)
    return {source: file_hash(ROOT/source) for source in sorted(paths)}


def runtime():
    launcher = Path(sys.executable)
    base = Path(sys._base_executable)
    buffer = ctypes.create_unicode_buffer(32768)
    module_name = ctypes.windll.kernel32.GetModuleFileNameW
    module_name.argtypes = (ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint)
    module_name.restype = ctypes.c_uint
    length = module_name(ctypes.c_void_p(sys.dllhandle), buffer, len(buffer))
    fixed.require(sys.platform == "win32" and sys.version_info[:2] in ((3, 12), (3, 13))
                  and launcher.parent.parent.resolve() == ROOT/".venv" and 0 < length < len(buffer),
                  "project-local actual native runtime")
    paths = {"executable": launcher, "base": base, "loaded_dll": Path(buffer.value),
             "venv_cfg": launcher.parent.parent/"pyvenv.cfg"}
    return {k: {"file": v.name, "bytes": v.stat().st_size, "sha256": file_hash(v)} for k, v in paths.items()}


def main(registration_digest, original_digest):
    cpu, wall = process_time(), perf_counter()
    fixed.require(sys.dont_write_bytecode and sys.flags.ignore_environment and len(sys.argv) == 3,
                  "fixed interpreter flags and arguments")
    registration = fixed.read_registration(registration_digest)
    sources = closure()
    actual = runtime()
    destinations = [fixed.targets.EVIDENCE/name for name in ("FIXED_PREFLIGHT.json", "FIXED_CERTIFICATES.json", "FIXED_MEASUREMENTS.json")]
    fixed.require(not any(p.exists() for p in destinations), "vacant fixed evidence paths")
    record = {"schema": "lcl.d261.fixed-preflight.v1", "sources": sources, "runtime": actual,
              "registration_sha256": registration_digest, "originals_sha256": original_digest,
              "bytecode_candidates": 0, "science_modules": 0, "python": sys.version,
              "cpu_seconds": process_time()-cpu, "wall_seconds": perf_counter()-wall}
    with destinations[0].open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write("\n")
    measurements = fixed.run(registration, original_digest)
    fixed.require(closure() == sources and runtime() == actual
                  and fixed.read_registration(registration_digest) == registration,
                  "unchanged runtime, source and configuration across fixed verification")
    print(json.dumps(measurements))


if __name__ == "__main__":
    main(*sys.argv[1:])
