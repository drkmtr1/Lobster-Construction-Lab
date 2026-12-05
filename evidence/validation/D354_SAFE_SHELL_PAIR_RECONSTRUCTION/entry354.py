"""Exact stdin entry for structural-bound D354 admission and one tranche."""
from pathlib import Path
import shutil
import sys

HERE=(Path.cwd()/"evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION").resolve()
sys.path.insert(0,str(HERE))
import guard354 as gate
from fiber import read, require, save, sha, verifier
import driver354
import worker354
import shell354
import pair354

def freeze():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize and getattr(sys.modules["__main__"],"__file__",None)=="<stdin>" and gate.HERE==HERE,
            "WRONG_STDIN_SCOPE")
    require(not gate.SCRATCH.exists() and not (HERE/"SOURCE_FREEZE.json").exists(),"NONEXCLUSIVE_FREEZE")
    require(shutil.disk_usage(HERE).free>=gate.FLOOR+gate.GIB, "DISK_FLOOR_HEADROOM")
    gate.zip_control()
    gate.native.bindings()
    verifier()
    prev=read(HERE.parent/"D353_LARGEST_SPECTRUM_CONTRACTION"/"SOURCE_FREEZE.json")
    require(prev["python"]==sys.executable and prev["version"]==sys.version,
            "CHANGED_PREDECESSOR_RUNTIME")
    dependencies={str(p):sha(p) for p in sorted(gate.dependency_paths())}
    unchanged={p:d for p,d in dependencies.items() if not p.endswith("shell353.py")}
    require(all(prev["dependencies"].get(p)==d for p,d in unchanged.items()),"CHANGED_NATIVE_DEPENDENCY")
    shell=HERE.parent/"D353_LARGEST_SPECTRUM_CONTRACTION"/"shell353.py"
    require(prev["sources"]["shell353.py"]==dependencies[str(shell)],"CHANGED_PREVIOUS_CUT_SELECTOR")
    interpreter=Path(sys.executable).parent
    retained={p:d for p,d in prev["runtime"].items() if Path(p).is_relative_to(interpreter)}
    require(all(Path(p).is_file() and sha(Path(p))==d for p,d in retained.items()),"RUNTIME_CHANGED")
    paths={p for p in gate.observed_paths() if Path(p).is_relative_to(interpreter)}
    runtime=retained|{p:sha(Path(p)) for p in sorted(paths)}
    relevant={str(HERE/file) for file in gate.SOURCES}|set(runtime)|set(dependencies)
    require(gate.observed_paths()<=relevant,"UNBOUND_FREEZE_IMPORTS")
    doc={"acceptance":gate.ACCEPTANCE,"python":sys.executable,"version":sys.version,
         "scratch":str(gate.SCRATCH),"sources":{p:sha(HERE/p) for p in gate.SOURCES},
         "inputs":{p:sha(HERE/p) for p in gate.INPUTS},"dependencies":dependencies,"runtime":runtime}
    save(HERE/"SOURCE_FREEZE.json",doc)
    gate.SCRATCH.mkdir(exist_ok=False)
    gate.runtime_gate()
    print("frozen",sha(HERE/"SOURCE_FREEZE.json"),flush=True)

def issue():
    gate.runtime_gate()
    expected=gate.SCRATCH/"QUALIFICATION.json"
    require(expected.is_file() and sha(HERE/"QUALIFICATION.json")==sha(expected),
            "NO_MATCHING_EXECUTED_NATIVE_QUALIFICATION")
    require(all(r.get("termination") is None or r["id"] in {"qual-interrupt","qual-wall"}
                for r in read(expected)["jobs"]),"UNRESOLVED_QUALIFICATION_TERMINATION")
    save(HERE/"RELEASE.json",gate.release_document())
    print("release",sha(HERE/"RELEASE.json"),flush=True)

if sys.argv[1:]==["freeze"]:
    freeze()
elif sys.argv[1:]==["fixtures"]:
    driver354.main("fixtures")
elif sys.argv[1:]==["issue"]:
    issue()
elif sys.argv[1:]==["discovery"]:
    driver354.main("discovery")
else:
    raise ValueError("NO_REGISTERED_ENTRY")
