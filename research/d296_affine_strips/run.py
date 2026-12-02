"""D296 fixed-only native qualification with a closed science gate."""
from contextlib import ExitStack
from importlib.machinery import PathFinder
from os import getpid
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
EVIDENCE=ROOT/"evidence/validation/D296_AFFINE_STRIPS"
FIXED=EVIDENCE/"fixed-release-001"
PREV=ROOT/"evidence/validation/D289_RECURSIVE_PAIRING"
D290=ROOT/"evidence/validation/D290_ADAPTIVE_PHASE"
EXE=ROOT/".venv/d269-runtime/python.exe"
SETTINGS={
    "fixed":dict(events=2_000_000,input_mib=29,output_mib=16,cpu_seconds=55,wall_seconds=70,named_evaluations=96),
    "preparation":dict(events=3_000_000,input_mib=47,output_mib=14,cpu_seconds=75,wall_seconds=130,named_evaluations=0),
    "stale":dict(events=50_000,input_mib=2,output_mib=1,cpu_seconds=32,wall_seconds=50,named_evaluations=0),
    "interrupted":dict(events=200_000,input_mib=12,output_mib=1,cpu_seconds=32,wall_seconds=50,named_evaluations=0),
}

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
        and not sys.flags.optimize and sys.pycache_prefix is None):
    raise ValueError("exact isolated interpreter")


def no_cache(path):
    if path.with_suffix(".pyc").exists() or list((path.parent/"__pycache__").glob(path.stem+".*.pyc")):
        raise ValueError(f"compiled repository candidate: {path.name}")


class SourceFinder:
    @staticmethod
    def find_spec(fullname,path=None,target=None):
        spec=PathFinder.find_spec(fullname,path,target)
        if spec and spec.origin:
            p=Path(spec.origin).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                if p.suffix!=".py":
                    raise ValueError("exact repository source type")
                no_cache(p)
        return spec


sys.meta_path[sys.meta_path.index(PathFinder)]=SourceFinder
sys.path.insert(0,str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding
from research.d269_transfer_orders.run import runtime
from research.d280_signed_rounding import supervisor
from research.d284_dormant_banks.audit import check_binding, require
from research.d285_structural_packets import coverage
from research.d289_recursive_pairing import model as previous_model
from research.d290_adaptive_phase import fixed as prior_fixed
from research.d296_affine_strips import fixed,model


def sources():
    paths={
        "registration":EVIDENCE/"REGISTRATION.md",
        "acceptance":EVIDENCE/"D295_ACCEPTANCE.md",
        "archive_auditor":EVIDENCE/"archive_audit.py",
        "previous_originals":PREV/"fixed-release-002/ORIGINALS.json",
        "previous_certificates":PREV/"fixed-release-002/fixed-001/NAMED_CERTIFICATES.json",
        "previous_controls":PREV/"fixed-release-002/fixed-001/DEFECT_CONTROLS.json",
        "d295_controls":ROOT/"evidence/validation/D295_RESIDUE_LAYERS/fixed-release-001/ORIGINALS.json",
        "d294_failed_search":ROOT/"evidence/validation/D294_CORE_SPECTRUM/fixed-release-001/failed-sources/search.py",
        "d291_controls":ROOT/"evidence/validation/D291_LANE_GAPS/fixed-release-001/fixed-001/CONTROL_RESULTS.json",
        "d290_controls":D290/"fixed-release-001/fixed-001/REGRESSIONS.json",
        "failed_fixed":PREV/"fixed-release-001/failed-sources/fixed.py",
        "d287_unclosed":ROOT/"evidence/validation/D287_WHOLE_SPINE/fixed-failure-001/failed-sources/fixed.py",
        "d287_guard":ROOT/"evidence/validation/D287_WHOLE_SPINE/audit-repair-002/archive_audit.py",
    }
    for mod in tuple(sys.modules.values()):
        name=getattr(mod,"__file__",None)
        if name:
            p=Path(name).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                no_cache(p)
                paths[p.relative_to(ROOT).as_posix()]=p
    return paths


def bindings(meter):
    inputs=sources()
    paths={key:path.relative_to(ROOT).as_posix() for key,path in inputs.items()}
    conf=dict(source=binding(inputs),source_paths=paths,runtime=runtime(),settings=SETTINGS,maximum_commit=supervisor.COMMIT)
    meter.input+=sum(row["bytes"] for k in ("source","runtime") for row in conf[k].values())
    require(meter.input<=meter.limits["input_mib"]*1024**2,"source/runtime read ceiling")
    meter.charge(len(conf["source"])+len(conf["runtime"]))
    return conf


def named_inputs(meter):
    s=sources()
    original,_,_=meter.read(s["previous_originals"])
    certs,_,_=meter.read(s["previous_certificates"])
    return original,certs


def read_raw(path,meter):
    size=path.stat().st_size
    meter.input+=size
    require(meter.input<=meter.limits["input_mib"]*1024**2,"raw read ceiling")
    buf=path.read_bytes()
    require(len(buf)==size,"exact raw length")
    meter.charge(1+size//64)
    return buf


def qualification(meter):
    prepared,freeze,_=meter.read(FIXED/"FREEZE.json")
    records={}
    for mode in ("fixed","stale","interrupted"):
        folder=FIXED/(mode+"-001")
        audit,seal,_=meter.read(folder/"archive.json")
        require(audit["status"]=="PASS" and audit["mode"]==mode and audit["freeze"]==freeze
                and audit["stats"]["lifetime"]==1 and audit["stats"]["active"]==0
                and audit["commit_caps"]==[supervisor.COMMIT]*2,"exact completed native qualification")
        if mode=="fixed":
            rec,_,_=meter.read(folder/"receipt.json",audit["receipt"])
            require(rec["science_nodes"]==0 and rec["bindings"].keys()=={"admission.json","native-admission-observations.json","CONTROL_RESULTS.json","TABLES.json","REGRESSIONS.json"},"exact fixed receipt roster")
            raw={name:read_raw(folder/name,meter) for name in rec["bindings"]}
            check_binding(rec,raw)
            fixed.rejected(lambda:check_binding({},raw),"malformed receipt bindings")
            changed=dict(raw)
            changed["CONTROL_RESULTS.json"]=b" "+raw["CONTROL_RESULTS.json"][1:]
            fixed.rejected(lambda:check_binding(rec,changed),"receipt SHA-256 mismatch")
        else:
            require(audit["receipt"] is None and not (folder/"receipt.json").exists()
                    and (folder/"admission.json").exists()==(mode=="interrupted"),"exact adverse terminal boundary")
        records[mode]=seal
    return dict(freeze=freeze,archives=records,registry=prepared["registry"],
                malformed_receipt="REJECTED",same_length_collision="REJECTED")


def admit(stack,meter,digest,base):
    for p in (*sources().values(),base/"FREEZE.json",base/"ORIGINALS.json"):
        native.locked_file(stack,p)
    conf,_,_=meter.read(base/"FREEZE.json",digest)
    for k in conf["runtime"]:
        native.locked_file(stack,EXE.parent/k)
    require(conf==bindings(meter)|{"originals":conf["originals"],"registry":conf["registry"],
                                 "qualification":conf["qualification"],"fixed_audit":conf["fixed_audit"]},"exact freeze identity")
    roster,_,_=meter.read(base/"ORIGINALS.json",conf["originals"])
    native.locked_file(stack,FIXED/"REGISTRY.json")
    prior,_,_=meter.read(sources()["d295_controls"],"52b4bb6946de56b1d8b5e9542a0cb0abcb48b3f003db52d5c9fe20f425ef0c13")
    registry,_,_=meter.read(FIXED/"REGISTRY.json",conf["registry"])
    require(base==FIXED and roster==fixed.originals(prior) and registry==model.registry(),"fixed-only scope and exact original freeze")
    require(conf["qualification"] is None and conf["fixed_audit"] is None,"fixed release has no scientific admission")
    return conf,roster,registry


def regressions(meter):
    p=sources()
    saved,_,_=meter.read(p["previous_controls"])
    require(saved["d288_swapped_token_order"]==[3,1] and saved["rank_tuple"]==[[1,0,2],[0,1,2]]
            and saved["json_round_trip"]=="PASS" and callable(coverage.rejected) and not hasattr(coverage,"reject"),
            "exact retained order/helper/JSON regression")
    prior,certs=named_inputs(meter)
    case=next(c for c in prior["cases"] if c["id"]=="P1")
    graph=prior_fixed.named.original(case["profile"])
    bad=[row[:] for row in case["log"]]
    bad[0][1]=case["root"]
    fixed.rejected(lambda:previous_model.quotient(graph,case["root"],bad),"actual peel host")
    require(certs["P1"]["labels"][case["root"]]==0,"actual old internal sibling fixture")
    require(b"prior.tau(1,2,9)==1" in read_raw(p["failed_fixed"],meter),"historical order defect")
    compile(read_raw(p["d287_guard"],meter),str(p["d287_guard"]),"exec")
    try:
        compile(read_raw(p["d287_unclosed"],meter),str(p["d287_unclosed"]),"exec")
    except SyntaxError as err:
        require(err.lineno==212 and "was never closed" in err.msg,"exact archived syntax defect")
    else:
        raise ValueError("archived syntax defect no longer reproduces")
    require(not (ROOT/"previous_originals").exists() and p["previous_originals"].is_file(),"actual alias resolution")
    previous,_,_=meter.read(p["d290_controls"])
    require(previous["invalid_log"]=="REJECTED" and previous["order"]==[3,1],"bound D290 controls")
    old_gaps,_,_=meter.read(p["d291_controls"])
    require(old_gaps["adverse_weights"]==[3,4,3] and old_gaps["stages"]==34,"bound D291 gap controls")
    saved_d294=read_raw(p["d294_failed_search"],meter)
    require(b'endpoint(ex,h,used,rows,groups,charge,alt=True)' in saved_d294,
            "literal missing-residual-argument evidence")
    return dict(order=[3,1],syntax="REPRODUCED",invalid_log="REJECTED",alias="RESOLVED",
                helper="BOUND",json_identity="PASS")


def worker(mode,digest,identity,gate1,gate2):
    require(mode in ("fixed","stale","interrupted") and identity==mode+"-001","exact process role")
    require(gate1!=gate2 and all(x.isdigit() and 0<int(x)<2**64 for x in (gate1,gate2)),
            "exact native handles")
    require(native.wait(int(gate1),23000),"creation membership gate")
    meter=Meter(SETTINGS[mode])
    base=FIXED
    folder=base/identity
    with ExitStack() as stack:
        conf,roster,registry=admit(stack,meter,digest,base)
        require(mode!="stale","stale mode cannot admit")
        if mode=="interrupted":
            meter.write(folder/"unsealed.json",{"promoted":False})
        meter.write(folder/"admission.json",dict(pid=getpid(),mode=mode,freeze=digest,originals=conf["originals"]))
        require(native.wait(int(gate2),27000),"exact second admission gate")
        if mode=="fixed":
            report=fixed.evaluate(roster,registry,folder,meter)
            _,seal,_=meter.read(folder/"CONTROL_RESULTS.json")
            try:
                meter.write(folder/"CONTROL_RESULTS.json",{"malformed":"collision"})
            except FileExistsError:
                meter.read(folder/"CONTROL_RESULTS.json",seal)
            else:
                raise ValueError("fixed archive clobbered")
            meter.write(folder/"REGRESSIONS.json",regressions(meter))
        else:
            raise ValueError("interruption escaped")
        seals={}
        for item in sorted(folder.glob("*.json")):
            _,sha,size=meter.read(item)
            seals[item.name]=dict(sha256=sha,bytes=size)
        require(bindings(meter)=={k:conf[k] for k in ("source","source_paths","runtime","settings","maximum_commit")},
                "unchanged admitted source and runtime")
        meter.write(folder/"receipt.json",meter.measurements()|dict(status="PASS",freeze=digest,
                    bindings=seals,report=report,science_nodes=0))


def prepare():
    FIXED.mkdir()
    meter=Meter(SETTINGS["preparation"])
    old,_,_=meter.read(sources()["d295_controls"],
                      "52b4bb6946de56b1d8b5e9542a0cb0abcb48b3f003db52d5c9fe20f425ef0c13")
    meter.write(FIXED/"REGISTRY.json",model.registry())
    _,reg_seal,_=meter.read(FIXED/"REGISTRY.json")
    meter.write(FIXED/"ORIGINALS.json",fixed.originals(old))
    _,orig,_=meter.read(FIXED/"ORIGINALS.json")
    meter.write(FIXED/"FREEZE.json",bindings(meter)|dict(originals=orig,registry=reg_seal,qualification=None,fixed_audit=None))
    _,digest,_=meter.read(FIXED/"FREEZE.json")
    for mode in ("fixed","stale","interrupted"):
        supervisor.launch(ROOT,FIXED/(mode+"-001"),EXE,Path(__file__).resolve(),mode,digest,orig,meter)
    meter.write(FIXED/"QUALIFIED.json",qualification(meter))
    meter.write(FIXED/"PREPARATION.json",meter.measurements())
    print(digest)


def main():
    require(Path.cwd().resolve()==ROOT and Path(sys.executable).resolve()==EXE,"exact workspace and interpreter")
    args=sys.argv[1:]
    if args==["prepare"]:
        prepare()
    elif len(args)==6 and args[0]=="worker" and re.fullmatch(r"[a-f0-9]{64}",args[2]):
        worker(*args[1:])
    else:
        raise ValueError("unregistered process role")


if __name__=="__main__":
    main()
