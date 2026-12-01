"""Version-bound D282 admission, preparation and one scientific release."""
from contextlib import ExitStack
from hashlib import sha256
from importlib.machinery import PathFinder
from os import getpid
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
EVIDENCE=ROOT/"evidence/validation/D282_WEIGHTED_BLOCKS"
OUT=EVIDENCE/"release-001"
FREEZE=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
PORTABLE=ROOT/".venv/d269-runtime"
PRIOR=ROOT/"evidence/validation/D281_SIBLING_INFLATION/release-002"
SEED=PRIOR/"ORIGINALS.json"
MASKS=PRIOR/"science-001/MASKS.json"
WITNESSES=PRIOR/"science-001/WITNESSES.json"
FIX=dict(events=4_000_000,input_mib=32,output_mib=24,cpu_seconds=46,wall_seconds=58,named_evaluations=256)
SCI=dict(events=570_000_000,input_mib=72,output_mib=48,cpu_seconds=450,wall_seconds=830,named_evaluations=512)
FIX_CONTROL=dict(events=600_000,input_mib=27,output_mib=8,cpu_seconds=40,wall_seconds=60,named_evaluations=0)
INTERRUPTED=FIX|dict(events=200_000,input_mib=12,output_mib=1,named_evaluations=0)
STALE=FIX|dict(events=50_000,input_mib=0.25,output_mib=1,named_evaluations=0)
SCI_CONTROL=dict(events=16_000_000,input_mib=42,output_mib=10,cpu_seconds=465,wall_seconds=860,named_evaluations=0)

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
from research.d282_weighted_blocks import coverage, model, search


def sources():
    paths={"registration":EVIDENCE/"REGISTRATION.md","accepted_originals":SEED,
           "accepted_masks":MASKS,"accepted_witnesses":WITNESSES}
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
        "engines":search.INITIAL,"fixed_engines":search.FIXED,
        "commit":supervisor.COMMIT,"fixed_registry":[75,13],"maximum_slots":12}}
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
    require(len(roster["classes"])==13 and sum(len(x["members"]) for x in roster["classes"])==75,
            "exact frozen source registry schema")
    return conf,roster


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
        seals[mode]=seal
    return seals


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
        prior,_,_=meter.read(SEED)
        masks,_,_=meter.read(MASKS)
        proofs,_,_=meter.read(WITNESSES)
        require(set(proofs)==set(masks) and sum(map(len,proofs.values()))==395
                and all(sorted(w["mask"] for w in proofs[k])==row["maxima"] for k,row in masks.items()),
                "actual accepted witness support input")
        meter.write(ORIGINALS,model.roster(prior,masks,meter.charge))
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
        meter.write(OUT/"SCIENCE_WRAPPER.json",meter.measurements())
    elif len(args)==6 and args[0]=="worker" and re.fullmatch("[a-f0-9]{64}",args[2]):
        worker(*args[1:])
    else:
        raise ValueError("unregistered execution identity")


if __name__=="__main__":
    main()
