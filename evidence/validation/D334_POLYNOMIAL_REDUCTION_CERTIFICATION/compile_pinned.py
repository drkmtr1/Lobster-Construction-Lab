"""Build a frozen Lean dependency order using one compiler child at a time."""

from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def inside(path, allowed):
    path = Path(path).resolve()
    if not path.is_relative_to(allowed):
        raise ValueError(f"outside bound workspace: {path}")
    return path


def require_hash(path, expected):
    obtained = sha(path)
    if obtained != expected:
        raise ValueError(f"STALE_IDENTITY {path} {obtained}")


def named_imports(path):
    imports = []
    for l in path.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"(?:(?:public|private|meta) )*import ([A-Za-z0-9_.]+)\s*", l)
        if match:
            imports.append(match.group(1))
        elif re.match(r"^\s*(?:(?:public|private|meta)\s+)*import\s+", l):
            raise ValueError(f"unmodeled import form in pinned source: {path}: {l}")
    return imports


def target_path(root, name, suffix):
    if not re.fullmatch(r"[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*", name):
        raise ValueError(f"unrecognized module name {name}")
    return root.joinpath(*name.split(".")).with_suffix(suffix)


def main():
    plan_path = Path(sys.argv[1]).resolve()
    plan = json.loads(plan_path.read_bytes())
    scratch = Path(plan["scratch"]).resolve()
    inside(plan_path, scratch)
    toolchain = inside(plan["toolchain_bin"], scratch)
    lean = toolchain / "lean.exe"
    require_hash(lean, plan["lean_sha256"])
    binroot = toolchain.parent / "lib" / "lean"
    # Validate the declared ordered libraries and exact project imports before creating any outputs.
    libraries = [inside(p,scratch) for p in plan["dependency_roots"]]
    assert all(p.is_dir() for p in libraries) and len(set(libraries)) == len(libraries)
    dependencies = {inside(p,scratch):h for p,h in plan["dependency_oleans"].items()}
    src = inside(plan["source"],scratch)
    audit = inside(plan["audit_source"],scratch)
    output = inside(plan["output"],scratch)
    modules = plan["modules"]
    seen = set()
    for row in modules:
        name = row["module"]
        p = target_path(src,name,".lean")
        require_hash(p,row["sha256"])
        if name in seen:
            raise ValueError(f"duplicate build module {name}")
        physical_imports = named_imports(p)
        if physical_imports != row["imports"]:
            raise ValueError(f"import binding mismatch at {name}")
        for m in physical_imports:
            if m in seen:
                continue
            if target_path(src,m,".lean").exists():
                raise ValueError(f"unbuilt project import {m} required by {name}")
            candidates = [target_path(b,m,".olean") for b in [*libraries,binroot]]
            actual = next((p for p in candidates if p.is_file()),None)
            if actual is None:
                raise ValueError(f"missing import {m} required by {name}")
            if actual.is_relative_to(binroot):
                continue
            if actual not in dependencies:
                raise ValueError(f"unbound dependency {m} at {actual}")
        seen.add(name)
    if not modules or modules[-1]["module"] != plan["terminal_module"]:
        raise ValueError("wrong declared terminal module")
    for p,h in dependencies.items():
        require_hash(p,h)
    for name,sha256 in plan["audit_sha256"].items():
        require_hash(inside(audit/name,scratch),sha256)
    output.mkdir(exist_ok=False)
    env=os.environ | {"LEAN_PATH":os.pathsep.join(map(str,[output,*libraries])),
                      "LEAN_NUM_THREADS":"1","LEAN_ABORT_ON_PANIC":"1"}
    def compile_one(name, root, source, write_artifact=True):
        args = [str(lean),"-j1","-t0",f"--root={root}","-Ddebug.skipKernelTC=false"]
        product = target_path(output,name,".olean")
        if write_artifact:
            product.parent.mkdir(parents=True,exist_ok=True)
            if product.exists():
                raise ValueError(f"stale destination {product}")
            args.extend(["-o",str(product)])
        args.append(str(source))
        started=time.monotonic()
        print("D334_JOB_START " + json.dumps({"module":name,"args":args}),flush=True)
        child=subprocess.run(args,env=env,cwd=root,timeout=plan["module_timeout_s"],check=False)
        print("D334_JOB_END " + json.dumps({"module":name,"returncode":child.returncode,
                "wall_s":round(time.monotonic()-started,3),
                "sha256":sha(product) if child.returncode==0 and write_artifact else None}),flush=True)
        child.check_returncode()
    for row in modules:
        name=row["module"]
        compile_one(name,src,target_path(src,name,".lean"))
    compile_one("AuditCore",audit,audit/"AuditCore.lean")
    compile_one("D334Audit",audit,audit/"D334Audit.lean",False)
    print("D334_BUILD_AND_DIRECT_AUDIT_FINISHED",flush=True)


if __name__=="__main__":
    main()
