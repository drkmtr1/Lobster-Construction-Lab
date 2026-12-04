"""Exact stdin entry for preparation, bound admission and worker launch."""
from pathlib import Path
import sys

here=(Path.cwd()/"evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE").resolve()
sys.path.insert(0,str(here))
import driver350 as driver
from worker350 import zip_import_control,SCRATCH,ACCEPT,HERE,SOURCES,runtime_observed
from fiber import save,read,sha,require
from native import bindings,LEGACY,BINDING

def freeze():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            "UNBOUND_PREPARATION_FLAGS")
    old=HERE.parent/"D345_SIGNED_DISPLACEMENT_CYCLES"/"SOURCE_FREEZE.json"
    runtime=read(old)["runtime"]
    for p,value in runtime.items():
        require(Path(p).is_file() and sha(Path(p))==value,"PREDECESSOR_RUNTIME_DRIFT "+p)
    zip_import_control()
    bindings()
    # Exercise the already bound verifier's standard-library imports without a graph trial.
    from fiber import verifier
    verifier()
    items=set(runtime)|runtime_observed()|{str(LEGACY),str(BINDING),sys.executable,
                                          str(driver.worker.ROOT/"lcl"/"verify.py")}
    items={p for p in items if Path(p).parent!=HERE}
    runtime={p:sha(Path(p)) for p in sorted(items)}
    for p in (HERE/"PORTFOLIO.json",HERE/"SOURCE_FREEZE.json",SCRATCH):
        require(not p.exists(),"PREEXISTING_FREEZE_OR_SCRATCH")
    save(HERE/"PORTFOLIO.json",driver.normalized())
    save(HERE/"SOURCE_FREEZE.json",{"acceptance":ACCEPT,"python":sys.executable,
         "version":sys.version,"sources":{x:sha(HERE/x) for x in SOURCES},
         "inputs":{"PORTFOLIO.json":sha(HERE/"PORTFOLIO.json")},"runtime":runtime})
    SCRATCH.mkdir(exist_ok=False)

mode=sys.argv[1:]
if mode==["freeze"]:
    freeze()
elif mode==["guard-adverse"]:
    sys.modules.pop("native",None)
    driver.guard()
elif mode==["issue"]:
    result=SCRATCH/"QUALIFICATION.json"
    frozen=driver.worker.release_document(result)
    require(read(result)["status"]=="EXECUTED_PASS","QUALIFICATION_NOT_PASS")
    save(HERE/"RELEASE.json",frozen)
elif mode in (["repair1"],["fixtures-rest"],["discovery"]):
    driver.main()
else:
    raise ValueError("UNREGISTERED_STDIN_COMMAND")
