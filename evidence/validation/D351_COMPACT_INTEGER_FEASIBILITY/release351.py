"""Canonical isolated stdin entry. Freeze, test, release or execute D351."""
from pathlib import Path
import shutil
import sys

here=(Path.cwd()/"evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY").resolve()
sys.path.insert(0,str(here))
import driver351 as driver
import worker351 as worker
from fiber import read, require, save, sha, verifier


def freeze():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize and "native" in sys.modules,"WRONG_STDIN_CONTROLLER_CONTEXT")
    require(shutil.disk_usage(here).free>=12*worker.GIB,"PRELAUNCH_FREE_SPACE")
    worker.zip_import_control()
    worker.native.bindings()
    verifier()
    expected=read(worker.PREVIOUS/"RECOVERY_2"/"SOURCE_FREEZE.json")["runtime"]
    require(all(Path(p).is_file() and sha(Path(p))==digest for p,digest in expected.items()),
            "PREVIOUS_RUNTIME_CHANGED")
    deps={worker.PREVIOUS/name for name in
          ("regions350.py","threshold350.py","allocation350.py","audit350.py","PORTFOLIO.json",
           "FINAL_SUFFICIENT_UNIONS.json","RECOVERY_2/ipc350.py")}
    deps|={Path(worker.native.__file__).resolve(),Path(sys.modules["fiber"].__file__).resolve(),
           worker.native.LEGACY,worker.native.BINDING,worker.ROOT/"lcl/verify.py"}
    local={str(here/n) for n in worker.SOURCES}
    dependencies={str(p):sha(p) for p in sorted(deps)}
    remaining=(worker.observed()|set(expected)|{sys.executable})-set(dependencies)-local
    actual={p:sha(Path(p)) for p in sorted(remaining)}
    require(not any(p.exists() for p in (here/"REGISTRATION.json",here/"SOURCE_FREEZE.json",worker.SCRATCH)),
            "NONREPLACEMENT_FREEZE")
    roster=driver.record(worker.rows())
    require(len(roster)<8*worker.MIB,"REGISTRY_SERIALIZATION")
    save(here/"REGISTRATION.json",worker.rows())
    save(here/"SOURCE_FREEZE.json",{"acceptance":worker.ACCEPTANCE,"python":sys.executable,
          "runtime_version":sys.version,"sources":{n:sha(here/n) for n in worker.SOURCES},
          "dependencies":dependencies,"runtime":actual,
          "inputs":{"REGISTRATION.json":sha(here/"REGISTRATION.json")}})
    worker.SCRATCH.mkdir(exist_ok=False)
    worker.runtime_gate()
    print("frozen",sha(here/"SOURCE_FREEZE.json"),flush=True)


def issue():
    require(sha(here/"QUALIFICATION.json")==sha(worker.SCRATCH/"QUALIFICATION.json") and
            read(here/"QUALIFICATION.json")["status"]=="EXECUTED_PASS","QUALIFICATION_RECEIPT_NOT_BOUND")
    doc=worker.release_document()
    save(here/"RELEASE.json",doc)
    print("released",sha(here/"RELEASE.json"),flush=True)


if sys.argv[1:]==["freeze"]:
    freeze()
elif sys.argv[1:]==["issue"]:
    issue()
elif sys.argv[1:] in (["fixtures"],["discovery"]):
    driver.main()
else:
    raise ValueError("UNREGISTERED_LAUNCH_MODE")
