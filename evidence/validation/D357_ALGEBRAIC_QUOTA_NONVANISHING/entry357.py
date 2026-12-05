"""Exact stdin controller/issue entry, shared by qualification and scientific release."""
from pathlib import Path
import shutil
import sys

HERE=(Path.cwd()/"evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING").resolve()
sys.path.insert(0,str(HERE))
import guard357 as gate
from fiber import read,require,save,sha,verifier
import driver357
import worker357
import coef357
import pool357

def freeze():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize and getattr(sys.modules["__main__"],"__file__",None)=="<stdin>"
            and HERE==gate.HERE,"WRONG_STDIN_SCOPE")
    require(not gate.SCRATCH.exists() and not (HERE/"SOURCE_FREEZE.json").exists(),"NONEXCLUSIVE_FREEZE")
    require(shutil.disk_usage(HERE).free>=gate.FLOOR+gate.GIB,"DISK_FLOOR_HEADROOM")
    gate.zip_control()
    gate.native.bindings()
    verifier()
    old=read(gate.PREVIOUS/"SOURCE_FREEZE.json")
    require(old["python"]==sys.executable and old["version"]==sys.version,"PREDECESSOR_RUNTIME_CHANGED")
    dependencies={str(p):sha(p) for p in sorted(gate.dependency_paths())}
    require(all(old["dependencies"].get(p)==d for p,d in dependencies.items()),"NATIVE_DEPENDENCY_CHANGED")
    interpreter=Path(sys.executable).parent
    retained={p:d for p,d in old["runtime"].items() if Path(p).is_relative_to(interpreter)}
    require(all(Path(p).is_file() and sha(Path(p))==d for p,d in retained.items()),"RUNTIME_CHANGED")
    extra={p for p in gate.observed_paths() if Path(p).is_relative_to(interpreter)}
    runtime=retained|{p:sha(Path(p)) for p in sorted(extra)}
    require(gate.observed_paths()<=set(runtime)|set(dependencies)|{str(HERE/n) for n in gate.SOURCES},
            "UNBOUND_FREEZE_IMPORTS")
    data={"acceptance":gate.ACCEPTANCE,"python":sys.executable,"version":sys.version,
          "scratch":str(gate.SCRATCH),"sources":{p:sha(HERE/p) for p in gate.SOURCES},
          "inputs":{p:sha(HERE/p) for p in gate.INPUTS},"dependencies":dependencies,"runtime":runtime}
    save(HERE/"SOURCE_FREEZE.json",data)
    gate.SCRATCH.mkdir(exist_ok=False)
    gate.runtime_gate()
    print("frozen",sha(HERE/"SOURCE_FREEZE.json"),flush=True)

def issue():
    gate.runtime_gate()
    r=gate.SCRATCH/"QUALIFICATION.json"
    require(r.is_file() and sha(HERE/"QUALIFICATION.json")==sha(r),"NO_MATCHING_EXECUTED_NATIVE_QUALIFICATION")
    require(all(x.get("termination") is None or x["id"] in {"qual-interrupt","qual-wall"}
                for x in read(r)["jobs"]),"UNRESOLVED_QUALIFICATION_TERMINATION")
    save(HERE/"RELEASE.json",gate.release_document())
    print("release",sha(HERE/"RELEASE.json"),flush=True)

if __name__=="__main__":
    args=sys.argv[1:]
    if args==["freeze"]:
        freeze()
    elif args==["issue"]:
        issue()
    elif args in (["fixtures"],["discovery"]):
        driver357.main(args[0])
    else:
        raise ValueError("NO_REGISTERED_ENTRY")
