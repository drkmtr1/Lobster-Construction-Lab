"""Version-bound D285 admission, preparation and one scientific release."""
from contextlib import ExitStack
from hashlib import sha256
from importlib.machinery import PathFinder
import json
from os import getpid
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
EVIDENCE=ROOT/"evidence/validation/D285_STRUCTURAL_PACKETS"
OUT=EVIDENCE/"release-003"
FREEZE=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
PORTABLE=ROOT/".venv/d269-runtime"
FIX=dict(events=4_000_000,input_mib=40,output_mib=24,cpu_seconds=46,wall_seconds=58,named_evaluations=256)
SCI=dict(events=565_000_000,input_mib=72,output_mib=48,cpu_seconds=450,wall_seconds=830,named_evaluations=2000)
FIX_CONTROL=dict(events=1_500_000,input_mib=38,output_mib=8,cpu_seconds=40,wall_seconds=60,named_evaluations=0)
INTERRUPTED=FIX|dict(events=200_000,input_mib=12,output_mib=1,named_evaluations=0)
STALE=FIX|dict(events=50_000,input_mib=0.25,output_mib=1,named_evaluations=0)
SCI_CONTROL=dict(events=15_000_000,input_mib=40,output_mib=8,cpu_seconds=465,wall_seconds=860,named_evaluations=0)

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
                    raise ValueError(f"unexpected repository import {p}")
                no_cache(p)
        return spec


sys.meta_path[sys.meta_path.index(PathFinder)]=SourceFinder
sys.path.insert(0,str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding
from research.d269_transfer_orders.run import runtime
from research.d279_two_axis_skew.model import require
from research.d280_signed_rounding import supervisor
from research.d285_structural_packets import audit, coverage, model, search


def sources():
    paths={"registration":EVIDENCE/"REGISTRATION.md","acceptance":EVIDENCE/"D284_ACCEPTANCE.md"}
    paths["historical_audit_syntax"]=ROOT/"evidence/validation/D283_AFFINE_ATTACHMENTS/audit-repair-001/ARCHIVE_AUDIT.py"
    for mod in tuple(sys.modules.values()):
        name=getattr(mod,"__file__",None)
        if name:
            p=Path(name).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                no_cache(p)
                paths[p.relative_to(ROOT).as_posix()]=p
    return paths


def bindings(meter):
    result={"source":binding(sources()),"runtime":runtime(),"config":{
        "fixed":FIX,"science":SCI,"fixed_control":FIX_CONTROL,"science_control":SCI_CONTROL,
        "stale":STALE,"interrupted":INTERRUPTED,
        "engines":list(search.SCIENCE),"fixed_engines":list(search.FIXED),
        "commit":supervisor.COMMIT,"registered_counts":[36,135,330],"cap":[3,6,21,27,39,64,0]}}
    meter.input+=sum(v["bytes"] for k in ("source","runtime") for v in result[k].values())
    require(meter.input<=meter.limits["input_mib"]*1024**2,"exact source/runtime input accounting")
    return result


def admit(stack,meter,digest):
    for p in (*sources().values(),FREEZE,ORIGINALS):
        native.locked_file(stack,p)
    conf,_,_=meter.read(FREEZE,digest)
    for k in conf["runtime"]:
        p=Path(k)
        native.locked_file(stack,p if p.is_absolute() else PORTABLE/p)
    require(conf==bindings(meter)|{"originals":conf["originals"]},"exact current freeze binding")
    roster,_,_=meter.read(ORIGINALS,conf["originals"])
    require(len(roster["cases"])==36 and len(roster["deductions"])==22
            and len(roster["controls"]["cases"])==3, "exact frozen packet registry schema")
    return conf,roster


def raw_payload(path,receipt,meter):
    expected={"admission.json","native-admission-observations.json","DISPOSITIONS.json","NAMED_CERTIFICATES.json","AUDIT.json"}
    if path.name=="fixed-001":
        expected|={"FIXED_EXTRA.json","DEFECT_CONTROLS.json"}
    require(set(receipt["bindings"])==expected,"exact release payload inventory")
    result={}
    for name in receipt["bindings"]:
        item=path/name
        size=item.stat().st_size
        meter.input+=size
        require(meter.input<=meter.limits["input_mib"]*1024**2,"full archive raw read ceiling")
        data=item.read_bytes()
        require(len(data)==size,"stable raw receipt payload")
        meter.charge(1+size//64)
        result[name]=data
    return result

def qualification(digest,meter):
    seals={}
    for mode in ("fixed","stale","interrupted"):
        path=OUT/(mode+"-001")
        row,seal,_=meter.read(path/"archive.json")
        require(row["mode"]==mode and row["status"]=="PASS" and row["freeze"]==digest and
                row["commit_caps"]==[supervisor.COMMIT]*2 and row["creation_flags"]==supervisor.DETACHED_START,
                "same creation-time lifecycle branch")
        if mode=="fixed":
            result,_,_=meter.read(path/"receipt.json",row["receipt"])
            require(result["science_nodes"]==0,"qualification has no discovery")
            raw=raw_payload(path,result,meter)
            audit.check_binding(result,raw)
            coverage.rejected(lambda:audit.check_binding({},raw),"malformed receipt bindings")
            mutated=dict(raw)
            value=mutated["AUDIT.json"]
            mutated["AUDIT.json"]=(b" " if value[:1]!=b" " else b"{")+value[1:]
            coverage.rejected(lambda:audit.check_binding(result,mutated),"receipt SHA-256 mismatch")
        seals[mode]=seal
    return seals


def defect_controls(meter):
    previous={"engines":tuple(search.SCIENCE),"fixed":tuple(search.FIXED)}
    canonical={"engines":list(search.SCIENCE),"fixed":list(search.FIXED)}
    require(json.loads(json.dumps(previous))==canonical and previous!=canonical
            and canonical==json.loads(json.dumps(canonical)), "exact JSON type roundtrip")
    old=sources()["historical_audit_syntax"]
    current=HERE/"audit.py"
    result={}
    for label,path in (("historical",old),("current",current)):
        raw=path.read_bytes()
        meter.input+=len(raw)
        require(meter.input<=meter.limits["input_mib"]*1024**2,"syntax-control bytes")
        meter.charge(1+len(raw)//64)
        try:
            compile(raw,str(path),"exec")
        except SyntaxError as e:
            require(label=="historical" and "does not match" in e.msg,"known saved auditor syntax error")
            result[label]={"syntax":"EXPECTED_REJECTION","line":e.lineno}
        else:
            require(label=="current","failed historic audit syntax control")
            result[label]={"syntax":"PASS","runtime":"independent exact fixed archive checks executed"}
    return result | {"json_tuple_adverse":"EXPECTED_REJECTION","json_native_identity":"PASS"}


def worker(mode,digest,identity,gate1,gate2):
    require(mode in ("fixed","stale","interrupted","science") and identity==mode+"-001","exact worker role")
    require(gate1!=gate2 and all(str(g).isdigit() and 0<int(g)<2**64 for g in (gate1,gate2)),
            "exact inherited argument tail")
    require(native.wait(int(gate1),23000),"creation membership gate")
    meter=Meter({"fixed":FIX,"science":SCI,"stale":STALE,"interrupted":INTERRUPTED}[mode])
    path=OUT/identity
    with ExitStack() as stack:
        conf,roster=admit(stack,meter,digest)
        require(mode!="stale","stale mode cannot admit")
        if mode=="science":
            qual,_,_=meter.read(OUT/"QUALIFIED.json")
            require(qual==qualification(digest,meter),"same-package executed qualification")
        if mode=="interrupted":
            meter.write(path/"unsealed.json",{"promoted":False})
        meter.write(path/"admission.json",{"pid":getpid(),"mode":mode,"freeze":digest,"originals":conf["originals"]})
        require(native.wait(int(gate2),27000),"exact second admission gate")
        if mode=="fixed":
            result={"tests":coverage.fixed(roster,path,meter),"science_nodes":0}
            meter.write(path/"DEFECT_CONTROLS.json",defect_controls(meter))
        elif mode=="science":
            result=coverage.science(roster,roster["deductions"],path,meter)
        else:
            raise ValueError("invalid normal worker mode")
        seals={}
        for artifact in sorted(path.glob("*.json")):
            _,sha,size=meter.read(artifact)
            seals[artifact.name]={"sha256":sha,"bytes":size}
        require(conf==bindings(meter)|{"originals":conf["originals"]},"unchanged admitted closure")
        meter.write(path/"receipt.json",meter.measurements()|result|{
            "status":"PASS","bindings":seals,"freeze":digest})


def main():
    require(Path.cwd().resolve()==ROOT and Path(sys.executable).resolve()==PORTABLE/"python.exe",
            "exact execution workspace and interpreter")
    args=sys.argv[1:]
    if args==["prepare"]:
        OUT.mkdir()
        meter=Meter(FIX_CONTROL)
        roster=model.roster(meter.charge)
        roster["deductions"]=coverage.frozen_deductions(roster,meter)
        meter.write(ORIGINALS,roster)
        _,orig,_=meter.read(ORIGINALS)
        meter.write(FREEZE,bindings(meter)|{"originals":orig})
        _,digest,_=meter.read(FREEZE)
        with ExitStack() as stack:
            conf,_=admit(stack,meter,digest)
            for mode in ("fixed","stale","interrupted"):
                supervisor.launch(ROOT,OUT/(mode+"-001"),PORTABLE/"python.exe",Path(__file__).resolve(),
                                  mode,digest,conf["originals"],meter)
            meter.write(OUT/"QUALIFIED.json",qualification(digest,meter))
        meter.write(OUT/"PREPARATION.json",meter.measurements())
        print(digest)
    elif len(args)==2 and args[0]=="science" and re.fullmatch("[a-f0-9]{64}",args[1]):
        meter=Meter(SCI_CONTROL)
        with ExitStack() as stack:
            conf,_=admit(stack,meter,args[1])
            rec,_,_=meter.read(OUT/"QUALIFIED.json")
            require(rec==qualification(args[1],meter),"actual qualifying freeze")
            supervisor.launch(ROOT,OUT/"science-001",PORTABLE/"python.exe",Path(__file__).resolve(),
                              "science",args[1],conf["originals"],meter)
            path=OUT/"science-001"
            archive=meter.read(path/"archive.json")[0]
            receipt=meter.read(path/"receipt.json",archive["receipt"])[0]
            audit.check_binding(receipt,raw_payload(path,receipt,meter))
        meter.write(OUT/"SCIENCE_WRAPPER.json",meter.measurements())
    elif len(args)==6 and args[0]=="worker" and re.fullmatch("[a-f0-9]{64}",args[2]):
        worker(*args[1:])
    else:
        raise ValueError("unregistered execution identity")


if __name__=="__main__":
    main()
