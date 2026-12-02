"""Native fixed lifecycle and exact bounded D299 admission."""
from contextlib import ExitStack
from importlib.machinery import PathFinder
from os import getpid
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
EVIDENCE=ROOT/"evidence/validation/D299_MARKED_SUM_PAIRS"
FIXED=EVIDENCE/"fixed-release-001"
SCIENCE=EVIDENCE/"science-release-001"
EXE=ROOT/".venv/d269-runtime/python.exe"
SETTINGS={
    "fixed":dict(events=2_000_000,input_mib=29,output_mib=16,cpu_seconds=55,wall_seconds=70,named_evaluations=96),
    "preparation":dict(events=3_000_000,input_mib=47,output_mib=14,cpu_seconds=75,wall_seconds=130,named_evaluations=0),
    "stale":dict(events=50_000,input_mib=2,output_mib=1,cpu_seconds=32,wall_seconds=50,named_evaluations=0),
    "interrupted":dict(events=200_000,input_mib=12,output_mib=1,cpu_seconds=32,wall_seconds=50,named_evaluations=0),
    "science":dict(events=86_000_000,input_mib=128,output_mib=100,cpu_seconds=1080,wall_seconds=2100,named_evaluations=900),
    "science_control":dict(events=3_000_000,input_mib=27,output_mib=12,cpu_seconds=1150,wall_seconds=2260,named_evaluations=0),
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
from research.d299_marked_sum_pairs import fixed, model, search


def sources():
    paths={
        "registration":EVIDENCE/"REGISTRATION.md",
        "acceptance":EVIDENCE/"D298_ACCEPTANCE.md",
        "archive_auditor":EVIDENCE/"archive_audit.py",
        "d298_fixtures":ROOT/"evidence/validation/D298_TWO_EXTREME_PACKING/fixed-release-001/ORIGINALS.json",
        "d297_roster":ROOT/"evidence/validation/D297_CONSISTENT_BASES/science-release-001/ORIGINALS.json",
        "d297_e":ROOT/"evidence/validation/D297_CONSISTENT_BASES/science-release-001/science-001/E.json",
        "d294_failure":ROOT/"evidence/validation/D294_CORE_SPECTRUM/fixed-release-001/failed-sources/search.py",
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


def named_fixtures(meter):
    paths=sources()
    packed,_,_=meter.read(paths["d297_roster"],"21164f16499b05ad795b9914de28d4e0f3afb7c248de068429c24dd0ae7c0fbc")
    fixture,_,_=meter.read(paths["d298_fixtures"])
    meter.charge(1+len(packed["rows"]))
    return fixed.originals(packed,fixture)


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
            require(rec["science_nodes"]==0 and rec["bindings"].keys()=={"admission.json","native-admission-observations.json","CONTROL_RESULTS.json","D298_CONTROLS.json","D299_CONTROLS.json","REGRESSIONS.json"},"exact fixed receipt roster")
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
    if base==SCIENCE:
        native.locked_file(stack,FIXED/"QUALIFIED.json")
        native.locked_file(stack,FIXED/"FREEZE.json")
        native.locked_file(stack,EVIDENCE/"FIXED_AUDIT.json")
        audited,_,_=meter.read(EVIDENCE/"FIXED_AUDIT.json",conf["fixed_audit"])
        gate,_,_=meter.read(FIXED/"QUALIFIED.json",conf["qualification"])
        require(gate==qualification(meter) and gate["registry"]==conf["registry"]==conf["originals"],
                "exact qualified science input")
        prepared,_,_=meter.read(FIXED/"FREEZE.json",gate["freeze"])
        require(all(prepared[k]==conf[k] for k in ("source","runtime","settings","maximum_commit")),
                "science source and runtime actually qualified")
        require(audited["status"]=="PASS" and audited["registered"]==5 and audited["fixed_freeze"]==gate["freeze"],
                "independently audited fixed evidence")
        require(roster==model.registry(meter.charge),"exact frozen scientific originals")
    else:
        require(roster==named_fixtures(meter),"exact fixed fixtures")
        require(conf["qualification"] is None and conf["fixed_audit"] is None,"fixed release has no scientific admission")
    return conf,roster


def regressions(meter):
    data=read_raw(sources()["d294_failure"],meter)
    require(b"endpoint(ex,h,used,rows,groups,charge,alt=True)" in data,"literal archived D294 omitted argument")
    return {"d294_raw_omission":"BOUND","d294_corrected_inverse":"EXECUTED",
            "d295_retained_and_tail":"EXECUTED","d296_reservation_and_duplicate":"EXECUTED",
            "d297_missing_pair":"EXECUTED","d297_contradiction_stop":"EXECUTED",
            "d298_slot_and_reservoir_budgets":"EXECUTED"}


def worker(mode,digest,identity,gate1,gate2):
    require(mode in ("fixed","stale","interrupted","science") and identity==mode+"-001","exact process role")
    require(gate1!=gate2 and all(x.isdigit() and 0<int(x)<2**64 for x in (gate1,gate2)),
            "exact native handles")
    require(native.wait(int(gate1),23000),"creation membership gate")
    meter=Meter(SETTINGS[mode])
    base=SCIENCE if mode=="science" else FIXED
    folder=base/identity
    with ExitStack() as stack:
        conf,roster=admit(stack,meter,digest,base)
        require(mode!="stale","stale mode cannot admit")
        if mode=="interrupted":
            meter.write(folder/"unsealed.json",{"promoted":False})
        meter.write(folder/"admission.json",dict(pid=getpid(),mode=mode,freeze=digest,originals=conf["originals"]))
        require(native.wait(int(gate2),27000),"exact second admission gate")
        if mode=="fixed":
            old_e,_,_=meter.read(sources()["d297_e"],"f89ae937fb1eaef44a81fe856237d337bad04c1eae139f04122773ad8c233854")
            report=fixed.evaluate(roster,old_e,folder,meter)
            _,seal,_=meter.read(folder/"CONTROL_RESULTS.json")
            try:
                meter.write(folder/"CONTROL_RESULTS.json",{"malformed":"collision"})
            except FileExistsError:
                meter.read(folder/"CONTROL_RESULTS.json",seal)
            else:
                raise ValueError("fixed archive clobbered")
            meter.write(folder/"REGRESSIONS.json",regressions(meter))
        else:
            require(mode=="science","interruption escaped")
            report=search.run_science(roster["rows"],folder,meter)
        seals={}
        for item in sorted(folder.glob("*.json")):
            _,sha,size=meter.read(item)
            seals[item.name]=dict(sha256=sha,bytes=size)
        require(bindings(meter)=={k:conf[k] for k in ("source","source_paths","runtime","settings","maximum_commit")},
                "unchanged admitted source and runtime")
        meter.write(folder/"receipt.json",meter.measurements()|dict(status="PASS",freeze=digest,
                    bindings=seals,report=report,science_nodes=0 if mode=="fixed" else None))


def prepare():
    FIXED.mkdir()
    meter=Meter(SETTINGS["preparation"])
    meter.write(FIXED/"REGISTRY.json",model.registry(meter.charge))
    _,reg_seal,_=meter.read(FIXED/"REGISTRY.json")
    meter.write(FIXED/"ORIGINALS.json",named_fixtures(meter))
    _,orig,_=meter.read(FIXED/"ORIGINALS.json")
    meter.write(FIXED/"FREEZE.json",bindings(meter)|dict(originals=orig,registry=reg_seal,qualification=None,fixed_audit=None))
    _,digest,_=meter.read(FIXED/"FREEZE.json")
    for mode in ("fixed","stale","interrupted"):
        supervisor.launch(ROOT,FIXED/(mode+"-001"),EXE,Path(__file__).resolve(),mode,digest,orig,meter)
    meter.write(FIXED/"QUALIFIED.json",qualification(meter))
    meter.write(FIXED/"PREPARATION.json",meter.measurements())
    print(digest)


def science():
    meter=Meter(SETTINGS["science_control"])
    ready,ready_seal,_=meter.read(FIXED/"QUALIFIED.json")
    require(ready==qualification(meter),"exact fixed qualification before release")
    prepared,_,_=meter.read(FIXED/"FREEZE.json",ready["freeze"])
    audited,audited_seal,_=meter.read(EVIDENCE/"FIXED_AUDIT.json")
    require(audited["status"]=="PASS" and audited["fixed_freeze"]==ready["freeze"],"independent fixed archive audit")
    active=bindings(meter)
    require(all(prepared[k]==active[k] for k in active),"live science bindings actually qualified")
    SCIENCE.mkdir()
    registry,orig,_=meter.read(FIXED/"REGISTRY.json",ready["registry"])
    meter.write(SCIENCE/"ORIGINALS.json",registry)
    meter.read(SCIENCE/"ORIGINALS.json",orig)
    meter.write(SCIENCE/"FREEZE.json",active|dict(originals=orig,registry=orig,qualification=ready_seal,fixed_audit=audited_seal))
    _,digest,_=meter.read(SCIENCE/"FREEZE.json")
    supervisor.launch(ROOT,SCIENCE/"science-001",EXE,Path(__file__).resolve(),"science",digest,orig,meter)
    meter.write(SCIENCE/"CONTROLLER.json",meter.measurements())
    print(digest)


def main():
    require(Path.cwd().resolve()==ROOT and Path(sys.executable).resolve()==EXE,"exact workspace and interpreter")
    args=sys.argv[1:]
    if args==["prepare"]:
        prepare()
    elif args==["science"]:
        science()
    elif len(args)==6 and args[0]=="worker" and re.fullmatch(r"[a-f0-9]{64}",args[2]):
        worker(*args[1:])
    else:
        raise ValueError("unregistered process role")


if __name__=="__main__":
    main()
