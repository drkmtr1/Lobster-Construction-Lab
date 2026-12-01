"""Version-bound D284 admission, preparation and one scientific release."""
from contextlib import ExitStack
from hashlib import sha256
from importlib.machinery import PathFinder
import json
from os import getpid
from pathlib import Path
import re
from collections import Counter
import sys

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
EVIDENCE=ROOT/"evidence/validation/D284_DORMANT_BANKS"
OUT=EVIDENCE/"release-002"
FREEZE=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
PORTABLE=ROOT/".venv/d269-runtime"
PRIOR=ROOT/"evidence/validation/D283_AFFINE_ATTACHMENTS/release-001"
EARLIER=ROOT/"evidence/validation/D282_WEIGHTED_BLOCKS/release-001"
INPUTS={
    "originals": (PRIOR/"ORIGINALS.json","ea208bbbe6475c0f4ea5d00ef517c125d367628896d17f75078b0392051672e4"),
    "dispositions": (PRIOR/"science-001/DISPOSITIONS.json","935aaa2b9b929f40a236c33b6add76c3443a6180694653487094a6e425e29678"),
    "d282_originals": (EARLIER/"ORIGINALS.json","ccc3eb20d662a5e14983e5541c620748827f581deee05e9752f68cbd504fe3d8"),
    "d282_certificates": (EARLIER/"science-001/NAMED_CERTIFICATES.json","141a6345538627425dd2b1f8c4d282515a9c875c594d0e28e152f4c8dd49e29d"),
    "d283_certificates": (PRIOR/"science-001/NAMED_CERTIFICATES.json","a81510c868828f5307b0c5cf8830629d0229205272719d182b698ad8c4b644e1"),
}
FIX=dict(events=4_000_000,input_mib=40,output_mib=24,cpu_seconds=46,wall_seconds=58,named_evaluations=256)
SCI=dict(events=565_000_000,input_mib=72,output_mib=48,cpu_seconds=450,wall_seconds=830,named_evaluations=3000)
FIX_CONTROL=dict(events=1_500_000,input_mib=40,output_mib=8,cpu_seconds=40,wall_seconds=60,named_evaluations=0)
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
from research.d284_dormant_banks import audit, coverage, registry, search


def sources():
    paths={"registration":EVIDENCE/"REGISTRATION.md","acceptance":EVIDENCE/"D283_ACCEPTANCE.md"}
    paths.update({key: value[0] for key,value in INPUTS.items()})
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
        "commit":supervisor.COMMIT,"registered_counts":[44,88,150],"cap":[12,5,10,22,31,64,2048]}}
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
    require(len(roster["cases"])==44 and all(set(row["variants"])=={"P","R"} for row in roster["cases"])
            and sum(len(row["variants"]["P"]["members"]) for row in roster["cases"])==150
            and len(roster["controls"]["cases"])==2, "exact frozen source registry schema")
    return conf,roster


def raw_payload(path,receipt,meter):
    require(set(receipt["bindings"])=={"admission.json","native-admission-observations.json",
            "DISPOSITIONS.json","NAMED_CERTIFICATES.json","AUDIT.json"}, "exact release payload inventory")
    result={}
    for name in receipt["bindings"]:
        data=(path/name).read_bytes()
        meter.input+=len(data)
        require(meter.input<=meter.limits["input_mib"]*1024**2,"full archive raw read ceiling")
        meter.charge(1+len(data)//64)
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
            coverage.reject(lambda:audit.check_binding({},raw),"malformed receipt bindings")
            mutated=dict(raw)
            value=mutated["AUDIT.json"]
            mutated["AUDIT.json"]=(b" " if value[:1]!=b" " else b"{")+value[1:]
            coverage.reject(lambda:audit.check_binding(result,mutated),"receipt SHA-256 mismatch")
        seals[mode]=seal
    return seals


def roundtrip_regression(meter):
    evidence=EVIDENCE/"release-001"/"FREEZE.json"
    failed,digest,_=meter.read(evidence,"6c416eeefde8dc74799890291bc62f9bdb92f969d4ee81da58216d4fc398b284")
    corrected={"engines":list(search.SCIENCE),"fixed_engines":list(search.FIXED)}
    original={"engines":search.SCIENCE,"fixed_engines":search.FIXED}
    reopened={k:failed["config"][k] for k in original}
    require(json.loads(json.dumps(original))==reopened and original!=reopened,
            "reproduce historical pre-native list/tuple mismatch")
    require(corrected==reopened and json.loads(json.dumps(corrected))==corrected,
            "structurally exact corrected JSON configuration")
    meter.charge(12)
    return {"prior":digest,"reproduces_original_mismatch":True,"corrected_roundtrip":True}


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
        elif mode=="science":
            result=coverage.science(roster,path,meter)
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
        repair=Meter(dict(events=50_000,input_mib=1,output_mib=1,cpu_seconds=10,wall_seconds=30,named_evaluations=0))
        recovery=roundtrip_regression(repair)
        repair.write(OUT/"PRE_NATIVE_REGRESSION.json",recovery|repair.measurements())
        prior,dispositions,d282,d282_certs,d283_certs=(meter.read(path,digest)[0] for path,digest in INPUTS.values())
        require(set(d283_certs)=={member for pos in dispositions.values() for row in pos["chambers"].values()
                                if row["status"]=="SUPPLIED" for member in row["members"]},
                "exact accepted D283 supplied named certificate roster")
        roster=registry.registry(prior,dispositions,d282,d282_certs,meter.charge)
        require(Counter(len(v["names"]) for c in roster["cases"] for v in c["variants"].values())
                =={7:2,8:9,9:21,10:33,11:21,12:2}, "independent exact residual variant inventory")
        roster["controls"]=coverage.fixed_roster()
        coverage.frozen_sweep(roster,meter.charge)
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
