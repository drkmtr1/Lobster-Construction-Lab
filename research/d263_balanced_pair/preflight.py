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
research/d204_readiness_v4/native.py
research/d242_binary_interior_kernel/originals.py
research/d244_terminal_cap/audit.py
research/d244_terminal_cap/model.py
research/d253_size_six_cap/audit.py
research/d253_size_six_cap/model.py
research/d253_size_six_cap/named.py
research/d254_archived_donor/crosswalk.py
research/d259_small_return/core.py
research/d259_small_return/fixed.py
research/d259_small_return/packets.py
research/d259_small_return/targets.py
research/d260_h2_bank/bank.py
research/d261_exceptional_basis/basis.py
research/d262_common_seven/construct.py
research/d262_common_seven/joins.py
research/d263_balanced_pair/fixed.py
research/d263_balanced_pair/preflight.py
research/d262_common_seven/targets.py
research/d263_balanced_pair/construct.py
research/d263_balanced_pair/joins.py
research/d263_balanced_pair/targets.py
""".split())


def check_cache(paths):
    for source in paths:
        path = ROOT/source
        caches = list((path.parent/"__pycache__").glob(path.stem+".*.pyc"))
        if path.with_suffix(".pyc").exists() or caches:
            raise ValueError(f"admitted bytecode: {source}")


check_cache(EXPECTED)
from research.d204_readiness_v4 import native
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


def memory_job(job, size):
    native.verify_layout()
    limit = native.ExtendedLimit()
    limit.basic.flags = 0x0008 | 0x0100
    limit.basic.active_limit = 1
    limit.process_memory = size
    native.check(native.SetJob(job, native.EXTENDED_LIMIT, native.OUT(limit), ctypes.sizeof(limit)))
    assign = native.api("AssignProcessToJobObject", native.BOOL, native.HANDLE, native.HANDLE)
    native.check(assign(job, native.CurrentProcess()))
    actual = native.job_info(job, native.EXTENDED_LIMIT, native.ExtendedLimit)
    fixed.require(native.in_job(native.CurrentProcess(), job) and actual.process_memory == size
                  and actual.basic.flags & limit.basic.flags == limit.basic.flags
                  and actual.basic.active_limit == 1, "actual fixed-worker committed-memory limit")


def main(registration_digest, original_digest):
    cpu, wall = process_time(), perf_counter()
    fixed.require(sys.dont_write_bytecode and sys.flags.ignore_environment and len(sys.argv) == 3,
                  "fixed interpreter flags and arguments")
    registration = fixed.read_registration(registration_digest)
    sources = closure()
    actual = runtime()
    destinations = [fixed.EVIDENCE/name for name in ("FIXED_PREFLIGHT.json", "FIXED_CERTIFICATES.json", "FIXED_MEASUREMENTS.json")]
    fixed.require(not any(p.exists() for p in (*destinations, fixed.EVIDENCE/"lifecycle", fixed.EVIDENCE/"FIXED_RESOURCES.json")),
                  "vacant fixed evidence paths")
    size = registration["worker_memory_mib"]*1024**2
    fixed.require(size == 512*1024**2, "exact registered fixed memory cap")
    with native.Owned(native.CreateJob(None, None)) as job:
        memory_job(job.handle, size)
        verify(registration, registration_digest, original_digest, sources, actual, destinations[0], cpu, wall,
               job.handle, size)


def verify(registration, registration_digest, original_digest, sources, actual, preflight, cpu, wall, job, size):
    record = {"schema": "lcl.d263.fixed-preflight.v1", "sources": sources, "runtime": actual,
              "registration_sha256": registration_digest, "originals_sha256": original_digest,
              "bytecode_candidates": 0, "science_modules": 0, "python": sys.version,
              "fixed_worker_committed_limit_bytes": size,
              "cpu_seconds": process_time()-cpu, "wall_seconds": perf_counter()-wall}
    with preflight.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write("\n")
    measurements = fixed.run(registration, original_digest, registration_digest)
    fixed.require(closure() == sources and runtime() == actual
                  and fixed.read_registration(registration_digest) == registration,
                  "unchanged runtime, source and configuration across fixed verification")
    end = native.job_info(job, native.EXTENDED_LIMIT, native.ExtendedLimit)
    stats = native.accounting(job)
    fixed.require(end.process_memory == size and 0 < end.peak_process <= size
                  and stats["active"] == stats["lifetime"] == 1, "observed fixed-job accounting")
    with (fixed.EVIDENCE/"FIXED_RESOURCES.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"committed_limit":size,"peak_process_commit":end.peak_process,"job":stats,
                   "process_cpu_s":process_time()-cpu,"internal_wall_s":perf_counter()-wall},stream)
        stream.write("\n")
    print(json.dumps(measurements))


if __name__ == "__main__":
    main(*sys.argv[1:])
