"""One serial, identity-bound Lean build/audit path for fixtures and Certification."""
import os
from pathlib import Path
from datetime import datetime, timezone
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from binding import child, contained, fields, load_json, number, parse_json, require, sha, unique_file, verified, write_json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNS = ROOT / "runs"
HISTORY = RUNS / "d334-cert-20261204T012711Z"
NATIVE = HERE.parent / "D334_POLYNOMIAL_REDUCTION_CERTIFICATION" / "bounded_job.py"
NATIVE_SHA = "36f27c7e3cacc87eee80736f8e0d1d2fd7b50ae12bc98f4776a5bfb1148d6681"
WIN32 = ROOT / "research/d204_windows_supervisor_qualification/win32.py"
WIN32_SHA = "dc1939a8085bfab9e43aca6a9f73460d985e07162bbbd1f24bdd1080db5c0f0e"
LEAN = HISTORY / "toolchain/lean-4.30.0-windows/bin/lean.exe"
LEAN_SHA = "8132256d484b8ecc4561bec70abd1271f4c0d03badbc3bc272f6c4053af9fdbc"
TARGET = "FixedCore.TreeEncoding.poly_parity_packet_two_sites"
ORIGIN = "Next.TreeEncodingPolynomialParityPacket"
TARGET_SHA = "8b56f842262cc35f48a4f00113fcecaf7eafbe3deb969818de92d12a874b473f"
CONTRACT = """∀ {V : Type u} [Fintype V] {G : SimpleGraph V},
  G.IsTree → ∀ (c : V → ℕ) (u v : V), u ≠ v →
  ParityPacket.trigger (Fintype.card V) (positiveDemandSites c).card 0 ≤ c u →
  ParityPacket.trigger (Fintype.card V) (positiveDemandSites c).card 0 ≤ c v →
  GraphGraceful (leafExtension G c)"""
ALLOW = {"propext", "Classical.choice", "Quot.sound"}
IDENT = r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*"
VARIANTS = {"valid", "legacy-layout", "premise", "conclusion", "universe", "origin", "not-theorem",
            "forbidden", "sorry", "native", "reserved", "backslash", "missing", "shadow", "stale",
            "incomplete", "duplicated", "malformed", "wrong-marker", "compile-failure", "timeout",
            "interrupt", "job-slots", "memory", "scratch", "read", "write", "exception", "cache"}
ENV_PREFIXES = ("LEAN_", "LAKE_", "ELAN_", "MATHLIB_", "PYTHON", "GIT_", "CURL_")
GIB = 1 << 30
MIB = 1 << 20
LIMITS = {"wall_s": 36000, "cpu_s": 115200, "native_user_s": 115200, "jobs": 1000,
          "process_slots": 4, "process_memory": 12*GIB, "job_memory": 24*GIB, "read_bytes": 100*GIB,
          "write_bytes": 20*GIB, "scratch_bytes": 49*GIB, "log_bytes": GIB, "module_timeout_s": 600}
KEYS = {"scratch", "attempt", "mode", "variant", "python_sha256", "lean_sha256", "sources",
        "limits", "release", "expires_utc"}


def path_for(root, module):
    require(re.fullmatch(IDENT, module), "INVALID_MODULE")
    return child(root, "/".join(module.split(".")) + ".olean")


def resolve_module(roots, name):
    head = name.split(".")[0]
    owners = [root for root in roots if (root / head).is_dir() or (root / (head + ".olean")).is_file()]
    require(len(owners) == 1, f"AMBIGUOUS_OR_MISSING_PREFIX {name} {owners}")
    result = path_for(owners[0], name)
    require(result.is_file(), f"MISSING_COMPILED_MODULE {name}")
    return result


def clean_environment(temp, roots):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(ENV_PREFIXES)
           and k.upper() not in {"PATH", "TEMP", "TMP", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"}}
    system_roots = [Path(value) for key, value in env.items() if key.upper() == "SYSTEMROOT"]
    require(len(system_roots) == 1 and system_roots[0].is_absolute() and system_roots[0].is_dir()
            and system_roots[0].resolve() == system_roots[0] and (system_roots[0]/"System32").is_dir(),
            "INVALID_SYSTEMROOT_BINDING")
    system = system_roots[0]
    env.update(PATH=os.pathsep.join(map(str, (LEAN.parent, system / "System32", system))),
               TEMP=str(temp), TMP=str(temp), LEAN_PATH=os.pathsep.join(map(str, roots)),
               LEAN_NUM_THREADS="1", LEAN_ABORT_ON_PANIC="1")
    return env


def preflight(config_path, digest):
    require(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            "UNQUALIFIED_PYTHON_FLAGS")
    verified(config_path, digest)
    cfg = load_json(config_path)
    fields(cfg, KEYS)
    expiry = datetime.fromisoformat(cfg["expires_utc"])
    require(expiry.utcoffset() is not None and datetime.now(timezone.utc) < expiry, "EXPIRED_ACCOUNT")
    scratch = contained(cfg["scratch"], RUNS.resolve())
    contained(config_path, scratch)
    require(re.fullmatch(r"[a-z0-9-]{1,60}", cfg["attempt"]), "BAD_ATTEMPT")
    require(type(cfg["sources"]) is dict and set(cfg["sources"]) == {
        "AuditCore.lean", "binding.py", "supervise.py", "audit_driver.py", "interruption.py",
        "recover_cache.py", "inventory.py"},
        "BAD_SOURCE_SET")
    require(not any((folder/"__pycache__").exists() for folder in (HERE, WIN32.parent, NATIVE.parent)),
            "UNBOUND_LOCAL_BYTECODE_CACHE")
    for name, digest in cfg["sources"].items():
        verified(child(HERE, name), digest)
    require(cfg["lean_sha256"] == LEAN_SHA, "WRONG_TOOLCHAIN")
    verified(LEAN, LEAN_SHA)
    verified(Path(sys.executable), cfg["python_sha256"])
    verified(NATIVE, NATIVE_SHA)
    verified(WIN32, WIN32_SHA)
    require(cfg["mode"] in ("fixture", "certification"), "BAD_MODE")
    fields(cfg["limits"], LIMITS)
    for name, ceiling in LIMITS.items():
        number(cfg["limits"][name], 1, ceiling, name)
    require(cfg["limits"]["native_user_s"] <= cfg["limits"]["cpu_s"], "INCONSISTENT_CPU_LIMITS")
    require(cfg["limits"]["process_memory"] <= cfg["limits"]["job_memory"], "INCONSISTENT_MEMORY_LIMITS")
    if cfg["mode"] == "fixture":
        require(cfg["variant"] in VARIANTS and cfg["release"] is None, "BAD_FIXTURE")
        require(cfg["limits"]["wall_s"] <= 600 and cfg["limits"]["cpu_s"] <= 300
                and cfg["limits"]["jobs"] <= 25, "UNBOUND_FIXTURE")
    else:
        require(cfg["variant"] == "exact" and cfg["limits"]["jobs"] <= 20, "BAD_CERTIFICATION_MODE")
        release(cfg)
    return cfg, scratch


def release(cfg, *, check_snapshot=False):
    row = cfg["release"]
    fields(row, {"path", "sha256"})
    path = contained(row["path"], HERE)
    verified(path, row["sha256"])
    obj = load_json(path)
    fields(obj, {"route", "target", "target_sha256", "inputs", "mathematical_review",
                 "implementation_review", "audit_source"})
    require(obj["route"] == "B1" and obj["target"] == TARGET and obj["target_sha256"] == TARGET_SHA,
            "INVALID_RELEASE")
    for key in ("inputs", "mathematical_review", "implementation_review", "audit_source"):
        fields(obj[key], {"path", "sha256"})
        verified(child(HERE, obj[key]["path"]), obj[key]["sha256"])
    inputs = load_json(child(HERE, obj["inputs"]["path"]))
    actual_audit = child(HERE, obj["audit_source"]["path"]).read_bytes()
    require(actual_audit == render(ORIGIN, TARGET, "universe u\nopen FixedCore FixedCore.TreeEncoding",
                                   CONTRACT, "exact"), "AUDIT_SOURCE_FREEZE_MISMATCH")
    fields(inputs, {"roots", "ordered_imports", "project", "target", "library_snapshot", "python"})
    project = contained(inputs["project"], HISTORY)
    require(project == HISTORY / "certification-001-objects", "WRONG_PROJECT_ROOT")
    require(inputs["target"] == ORIGIN, "WRONG_TARGET_MODULE")
    roots = [contained(p, HISTORY) for p in inputs["roots"]]
    require(len(roots) == len(set(roots)) == 9 and all(p.is_dir() for p in roots), "INVALID_LIBRARY_ROOTS")
    require(project in roots, "PROJECT_ROOT_NOT_SEARCHABLE")
    verified(path_for(project, ORIGIN), TARGET_SHA)
    all_roots = roots + [LEAN.parent.parent / "lib" / "lean"]
    require(len(inputs["ordered_imports"]) == 51, "WRONG_DIRECT_IMPORT_COUNT")
    for name, filename in inputs["ordered_imports"].items():
        require(resolve_module(all_roots, name) == Path(filename), f"WRONG_IMPORT {name}")
    if check_snapshot:
        from inventory import verify_snapshot
        verify_snapshot(HERE/"LIBRARY_SNAPSHOT.json", inputs["library_snapshot"], all_roots)
        py = inputs["python"]
        fields(py, {"version", "files"})
        require(sys.version == py["version"], "CHANGED_PYTHON_VERSION")
        require(len(py["files"]) == 9 and str(Path(sys.executable)) in py["files"],
                "CHANGED_PYTHON_INPUT_ROSTER")
        for path, digest in py["files"].items():
            verified(Path(path), digest)
    return roots


def render(origin, declared, header, contract, variant):
    for name in (origin, declared):
        require(re.fullmatch(IDENT, name), "BAD_THEOREM_NAME")
    quote = chr(96)
    args = f"{quote}{declared} {quote}d335Contract {quote}{origin}"
    run = f"run_cmd do\n  d335CheckDeclaration {args}\n"
    if variant == "legacy-layout":
        run = f"run_cmd d335CheckDeclaration\n  {args}\n"
    if variant == "backslash":
        run = run.replace(quote, "\\" + quote, 2)
    if variant == "origin":
        run = run.replace(f"{quote}{origin}\n", f"{quote}Lean\n")
    return (f"import {origin}\nimport D335AuditCore\n\n{header}\n"
            f"def d335Contract : Prop :=\n  {contract}\n\n{run}").encode("utf-8")


def audit_markers(path, target, origin):
    success = []
    prefixes = ("D335_EXACT_TYPE", "D335_TYPE_PASS", "D335_AXIOMS", "D335_AUDIT_DONE")
    for line in path.read_bytes().splitlines():
        if not line.strip():
            continue
        msg = parse_json(line)
        require(type(msg) is dict and type(msg.get("data")) is str, "INVALID_LEAN_MESSAGE")
        data = msg["data"].rstrip("\n")
        require(msg.get("severity") != "error", "ERROR_DIAGNOSTIC_ON_SUCCESS")
        identified = [prefix for s in data.splitlines() for prefix in prefixes if s.startswith(prefix)]
        if identified:
            require(len(identified) == 1 and data.startswith(identified[0] + " ")
                    and msg.get("severity") == "information", "MALFORMED_AUDIT_MARKER")
            success.append(data)
    require(len(success) == 4, f"INCOMPLETE_OR_DUPLICATE_AUDIT_MARKERS {len(success)}")
    type_prefix = f"D335_EXACT_TYPE {target}: "
    require(success[0].startswith(type_prefix) and success[0][len(type_prefix):].strip()
            and success[1] == f"D335_TYPE_PASS {target} FROM {origin}"
            and success[3] == f"D335_AUDIT_DONE {target}", "WRONG_AUDIT_MARKER_IDENTITY")
    prefix = f"D335_AXIOMS {target} ["
    require(success[2].startswith(prefix) and success[2].endswith("]"), "BAD_AXIOM_MARKER")
    body = success[2][len(prefix):-1]
    names = body.split(",") if body else []
    require(len(names) == len(set(names)) and set(names) <= ALLOW, "FORBIDDEN_OR_DUPLICATE_AXIOMS")
    return names


def lean_command(module, source, roots, overlays, out, timeout, output=True):
    args = [str(LEAN), "-j1", "-t0", "--json", f"--root={source.parent}", "-Ddebug.skipKernelTC=false"]
    product = path_for(overlays, module)
    if output:
        require(not any(p.exists() for p in overlays.glob(product.name + "*")), "STALE_COMPILER_OUTPUT")
        args += ["-o", str(product)]
    args.append(str(source))
    raw = out / f"{module}.log"
    print(f"LEAN_START {module} {args!r}", flush=True)
    with raw.open("xb", buffering=0) as log:
        try:
            process = subprocess.run(args, env=clean_environment(out, roots), cwd=source.parent,
                                     stdout=log, stderr=subprocess.STDOUT, timeout=timeout, check=False)
        except subprocess.TimeoutExpired:
            print(f"LEAN_TIMEOUT {module}", flush=True)
            raise
    entry = {"module": module, "argv": args, "returncode": process.returncode,
             "log": raw.name, "log_sha256": sha(raw), "outputs": {}}
    if output and process.returncode == 0:
        require(product.is_file() and product.stat().st_size > 0, "MISSING_COMPILER_OUTPUT")
        entry["outputs"] = {p.name: sha(p) for p in overlays.glob(product.name + "*")}
    write_json(out / f"{module}.receipt.json", entry)
    require(process.returncode == 0, f"NONZERO_LEAN_RETURN {module} {process.returncode}")
    return raw


def fixture_sources(variant):
    theorem = "TinyProofs.good"
    contract = "∀ {α : Type u} (x : α), (x = x) = True"
    source = """import TinyDefs
universe u
namespace TinyProofs
theorem good {α : Type u} (x : α) : (x = x) = True := seed x
end TinyProofs
"""
    additions = {
        "not-theorem": ("def nonTheorem : True := True.intro", "TinyProofs.nonTheorem", "True"),
        "forbidden": ("axiom bad : False\ntheorem viaBad : False := bad", "TinyProofs.viaBad", "False"),
        "sorry": ("theorem viaSorry : False := by sorry", "TinyProofs.viaSorry", "False"),
        "native": ("theorem viaNative : (3 : Nat) + 2 = 5 := by native_decide",
                   "TinyProofs.viaNative", "(3 : Nat) + 2 = 5"),
    }
    if variant in additions:
        extra, theorem, contract = additions[variant]
        source += "namespace TinyProofs\n" + extra + "\nend TinyProofs\n"
    if variant == "premise":
        contract = "∀ {α : Type u} (x : α), True → (x = x) = True"
    if variant == "conclusion":
        contract = "∀ {α : Type u} (x : α), x ≠ x"
    if variant == "universe":
        contract = "∀ (x : Nat), x = x"
    if variant == "compile-failure":
        source += "theorem badMissing : undeclaredTerm := by trivial\n"
    return source.encode("utf-8"), theorem, contract


def worker(config_path, digest, out):
    cfg, scratch = preflight(config_path, digest)
    require(out == child(scratch, cfg["attempt"]), "UNBOUND_ATTEMPT_DIRECTORY")
    variant = cfg["variant"]
    if variant == "cache":
        from recover_cache import exercise
        exercise(out, clean_environment(out, []))
        write_json(out/"worker.json", {"state": "CACHE_PASS", "config_sha256": digest})
        return
    if variant in {"interrupt", "job-slots", "memory", "scratch", "read", "write", "exception"}:
        from interruption import probe
        probe(variant, out)
        return
    src, obj = out/"src", out/"objects"
    src.mkdir(exist_ok=False)
    obj.mkdir(exist_ok=False)
    stdlib = LEAN.parent.parent / "lib" / "lean"
    roots = [obj, *(release(cfg) if cfg["mode"] == "certification" else [])]
    timeout = cfg["limits"]["module_timeout_s"]
    if variant == "timeout":
        timeout = 2
    if cfg["mode"] == "fixture":
        raw_source, target, contract = fixture_sources(variant)
        origin, header = "TinyProofs", "universe u"
        seed = src/"TinyDefs.lean"
        data = ("universe u\ntheorem seed {a : Type u} (x : a) : (x = x) = True :=\n"
                "  propext ⟨fun _ => True.intro, fun _ => rfl⟩\n").encode("utf-8")
        if variant == "timeout":
            data += b"#eval IO.sleep 15000\n"
        unique_file(seed, data)
        if variant == "stale":
            unique_file(obj/"TinyDefs.olean", b"substituted, incomplete compiler output")
        if variant != "missing":
            lean_command("TinyDefs", seed, roots, obj, out, timeout)
        resolve_module([*roots, stdlib], "TinyDefs")
        proof = src/"TinyProofs.lean"
        unique_file(proof, raw_source)
        lean_command(origin, proof, roots, obj, out, timeout)
        if variant == "shadow":
            shadow = out/"shadow"
            shadow.mkdir()
            (shadow/"TinyProofs").mkdir()
            roots.insert(0, shadow)
    else:
        target, origin, header, contract = TARGET, ORIGIN, "universe u\nopen FixedCore FixedCore.TreeEncoding", CONTRACT
    resolved = resolve_module([*roots, stdlib], origin)
    if cfg["mode"] == "certification":
        verified(resolved, TARGET_SHA)
    core_src = src/"D335AuditCore.lean"
    core = (HERE/"AuditCore.lean").read_bytes()
    if variant == "reserved":
        core = core.replace(b"sameType", b"matches")
    if variant == "wrong-marker":
        core = core.replace(b'D335_AUDIT_DONE {actual}', b'D335_AUDIT_DONE SomeOther.theorem')
    if variant == "duplicated":
        core = core.replace(
            b'D335_EXACT_TYPE {actual}: {decl.type}"',
            b'D335_EXACT_TYPE {actual}: {decl.type}\nD335_EXACT_TYPE {actual}: duplicate"'.replace(b"\n", b"\\n"))
    unique_file(core_src, core)
    lean_command("D335AuditCore", core_src, roots, obj, out, timeout)
    resolve_module([*roots, stdlib], "D335AuditCore")
    audit_src = src/"D335Audit.lean"
    rendered = render(origin, target, header, contract, variant)
    if variant in {"incomplete", "malformed"}:
        if variant == "incomplete":
            rendered = rendered[:rendered.index(b"run_cmd do")]
        else:
            rendered += b'run_cmd Lean.logInfo "D335_AUDIT_DONE"\n'
    unique_file(audit_src, rendered)
    raw = lean_command("D335Audit", audit_src, roots, obj, out, timeout, output=False)
    closure = audit_markers(raw, target, origin)
    write_json(out/"worker.json",
               {"state": "AUDIT_PASS", "config_sha256": digest, "target": target, "origin": origin,
                "source_sha256": sha(audit_src), "raw_sha256": sha(raw), "axioms": closure})


if __name__ == "__main__":
    worker(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))

