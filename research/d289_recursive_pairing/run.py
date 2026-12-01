"""Creation-time containment and immutable fixed-only D289 admission."""
from contextlib import ExitStack
from importlib.machinery import PathFinder
import json
from os import getpid
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
EVIDENCE=ROOT/"evidence/validation/D289_RECURSIVE_PAIRING"
OUT=EVIDENCE/"fixed-release-002"
FREEZE=OUT/"FREEZE.json"
ORIGINALS=OUT/"ORIGINALS.json"
PORTABLE=ROOT/".venv/d269-runtime"
FIX=dict(events=1_000_000,input_mib=21,output_mib=16,cpu_seconds=46,wall_seconds=58,named_evaluations=64)
CONTROL=dict(events=500_000,input_mib=24,output_mib=5,cpu_seconds=40,wall_seconds=60,named_evaluations=0)
INTERRUPTED=FIX|dict(events=200_000,input_mib=12,output_mib=1,named_evaluations=0)
STALE=FIX|dict(events=50_000,input_mib=1,output_mib=1,named_evaluations=0)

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
from research.d280_signed_rounding import supervisor
from research.d284_dormant_banks.audit import check_binding, require
from research.d285_structural_packets import coverage as prior_coverage
from research.d289_recursive_pairing import fixed


def sources():
    archive=ROOT/"evidence/validation/D285_STRUCTURAL_PACKETS"
    paths={"registration":EVIDENCE/"REGISTRATION.md","acceptance":EVIDENCE/"D288_ACCEPTANCE.md",
           "rank_tuple":archive/"release-003/fixed-001/FIXED_EXTRA.json",
           "helper_failure":archive/"release-002/failed-sources/run.py",
           "legacy_tuple":archive/"release-001/failed-sources/audit.py",
           "d286_controls":ROOT/"evidence/validation/D286_RANK_PROGRAMS/fixed-release-001/fixed-001/DEFECT_CONTROLS.json",
           "failed_d287":ROOT/"evidence/validation/D287_WHOLE_SPINE/fixed-failure-001/failed-sources/fixed.py",
           "d287_guard":ROOT/"evidence/validation/D287_WHOLE_SPINE/audit-repair-002/FAILED_STDIN.py",
           "d287_guard_fixed":ROOT/"evidence/validation/D287_WHOLE_SPINE/audit-repair-002/archive_audit.py",
           "d288_archive":ROOT/"evidence/validation/D288_PAIRED_REDUCTION/ARCHIVE_AUDIT.json",
           "d288_certificates":ROOT/"evidence/validation/D288_PAIRED_REDUCTION/fixed-release-001/fixed-001/NAMED_CERTIFICATES.json",
           "first_defect":EVIDENCE/"fixed-release-001/fixed-001/supervisor-failure.json",
           "first_fixed":EVIDENCE/"fixed-release-001/failed-sources/fixed.py",
           "repair":EVIDENCE/"REPAIR_001.md"}
    for mod in tuple(sys.modules.values()):
        name=getattr(mod,"__file__",None)
        if name:
            p=Path(name).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                no_cache(p)
                paths[p.relative_to(ROOT).as_posix()]=p
    return paths


def bindings(meter):
    out={"source":binding(sources()),"runtime":runtime(),"config":{
        "fixed":FIX,"control":CONTROL,"stale":STALE,"interrupted":INTERRUPTED,
        "modes":["fixed","stale","interrupted"],"arithmetic":["actual-recursive-pairing","split-spectra","pendant-traversals","named-spectra"],
        "commit":supervisor.COMMIT,"declared_scientific_modes":[],"fixture_ceiling":16}}
    meter.input+=sum(row["bytes"] for k in ("source","runtime") for row in out[k].values())
    require(meter.input<=meter.limits["input_mib"]*1024**2,"source/runtime read ceiling")
    return out


def admit(stack,meter,digest):
    for p in (*sources().values(),FREEZE,ORIGINALS):
        native.locked_file(stack,p)
    conf,_,_=meter.read(FREEZE,digest)
    for k in conf["runtime"]:
        p=Path(k)
        native.locked_file(stack,p if p.is_absolute() else PORTABLE/p)
    require(conf==bindings(meter)|{"originals":conf["originals"]},"exact freeze identity")
    roster,_,_=meter.read(ORIGINALS,conf["originals"])
    require(roster["fixtures"]==list(fixed.FIXTURES) and roster["science"]=={
                "disposition":"SYMBOLIC_SUPPLY","named_views_frozen":0,"traversals":0},"fixed-only roster")
    require(roster==fixed.roster(meter.charge),"exact frozen profiles, roots, logs and reversals")
    return conf,roster


def read_raw(path,meter):
    size=path.stat().st_size
    meter.input+=size
    require(meter.input<=meter.limits["input_mib"]*1024**2,"raw archive read ceiling")
    raw=path.read_bytes()
    require(len(raw)==size,"stable raw archive input")
    meter.charge(1+size//64)
    return raw


def regressions(meter):
    paths=sources()
    archive,_,_=meter.read(paths["rank_tuple"])
    label=archive["heterogeneous"][0]["labels"]
    triples=[[label[v] for v in ("s:0",f"l:0:{i}:0",f"b:0:{i}")] for i in (0,1)]
    rank=[tuple(sorted(seq).index(x) for x in seq) for seq in triples]
    old_rank=read_raw(paths["legacy_tuple"],meter)
    require(b"((1,0,2),(0,2,1))" in old_rank and rank==[(1,0,2),(0,1,2)],
            "executed named rank-tuple regression")
    old_run=read_raw(paths["helper_failure"],meter)
    require(old_run.count(b"coverage.reject(")==2 and not hasattr(prior_coverage,"reject")
            and callable(prior_coverage.rejected),"executed retained helper binding defect")
    require(not (ROOT/"registration").exists() and paths["registration"].is_file()
            and binding({"registration":paths["registration"]})["registration"]["bytes"]>0,
            "resolve declared source alias before opening")
    old={"modes":("fixed","stale","interrupted")}
    new={"modes":list(old["modes"])}
    require(json.loads(json.dumps(old))==new and old!=new and new==json.loads(json.dumps(new)),
            "retained tuple/list JSON binding")
    prior,_,_=meter.read(paths["d286_controls"])
    require(prior["rank_tuple"]==[list(x) for x in rank] and prior["path_alias"]=="RESOLVED"
            and prior["json_round_trip"]=="PASS" and prior["science_nodes"]==0,
            "exact retained D286 control receipt")
    failed=paths["failed_d287"]
    try:
        compile(read_raw(failed,meter),str(failed),"exec")
    except SyntaxError as e:
        require(e.lineno==212 and "was never closed" in e.msg,"exact saved syntax defect")
    else:
        raise ValueError("saved fixed syntax defect unexpectedly passed")
    bad = read_raw(paths["d287_guard"],meter)
    good = read_raw(paths["d287_guard_fixed"],meter)
    compile(good, str(paths["d287_guard_fixed"]), "exec")
    require(b'endswith("S")' in bad and b'endswith("S")' not in good
            and not "SUSU".endswith("S") and "SUSU"[2]=="S" and "S" not in "SUSU"[3:],
            "actual last spine versus last atom")
    d288,_,_=meter.read(paths["d288_archive"])
    require(d288["status"]=="PASS" and (d288["original_labelings"],d288["mate_assignments"])==(28,23),
            "exact retained D288 audited custody")
    failure,_,_=meter.read(paths["first_defect"])
    saved=read_raw(paths["first_fixed"],meter)
    require(failure["status"]=="FAILED" and "retained D288 strict arithmetic" in failure["worker_output"]
            and b"prior.tau(1,2,9)==1 and prior.tau(3,4,9)==3" in saved,
            "bind reproduced swapped-order regression")
    d288_cert,_,_=meter.read(paths["d288_certificates"])
    strict=d288_cert["strict"][0]
    require(strict["mates"]=={"1":"b:0:1","3":"b:0:0"} and
            [abs(strict["labels"][v]-strict["labels"][leaf]) for v,leaf in
             (("b:0:1","l:0:1:2"),("b:0:0","l:0:0:2"))]==[3,5],
            "literal preserved D288 weights in token order")
    return {"d287_syntax":"REPRODUCED","d286_control":"BOUND","rank_tuple":rank,"old_helper":"ABSENT","exact_helper":"AVAILABLE",
            "path_alias":"RESOLVED","json_round_trip":"PASS","d287_guard":"REPRODUCED",
            "d288_swapped_token_order":[3,1],"science_nodes":0}


def qualify(digest,meter):
    seals={}
    for mode in ("fixed","stale","interrupted"):
        path=OUT/(mode+"-001")
        archive,seal,_=meter.read(path/"archive.json")
        require(archive["status"]=="PASS" and archive["mode"]==mode and archive["freeze"]==digest
                and archive["stats"]["active"]==0 and archive["stats"]["lifetime"]==1
                and archive["commit_caps"]==[supervisor.COMMIT]*2
                and archive["creation_flags"]==supervisor.DETACHED_START,"exact drained native archive")
        if mode=="fixed":
            rec,_,_=meter.read(path/"receipt.json",archive["receipt"])
            names={"admission.json","native-admission-observations.json","CONTROLS.json",
                   "NAMED_CERTIFICATES.json","FIXED_AUDIT.json","DEFECT_CONTROLS.json"}
            require(rec["science_nodes"]==0 and names==set(rec["bindings"]),"exact fixed archive roster")
            raw={key:read_raw(path/key,meter) for key in names}
            check_binding(rec,raw)
            fixed.rejected(lambda:check_binding({},raw),"malformed receipt bindings")
            invalid=dict(raw)
            value=invalid["FIXED_AUDIT.json"]
            invalid["FIXED_AUDIT.json"]=b" "+value[1:]
            fixed.rejected(lambda:check_binding(rec,invalid),"receipt SHA-256 mismatch")
        seals[mode]=seal
    return {"seals":seals,"malformed_receipt":"REJECTED","changed_receipt":"REJECTED",
            "science_authorized_for_execution":False}


def worker(mode,digest,identity,gate1,gate2):
    require(mode in ("fixed","stale","interrupted") and identity==mode+"-001","exact worker role")
    require(gate1!=gate2 and all(g.isdigit() and 0<int(g)<2**64 for g in (gate1,gate2)),
            "exact inherited argument tail")
    require(native.wait(int(gate1),23000),"exact creation membership gate")
    meter=Meter({"fixed":FIX,"stale":STALE,"interrupted":INTERRUPTED}[mode])
    path=OUT/identity
    with ExitStack() as stack:
        conf,roster=admit(stack,meter,digest)
        require(mode!="stale","stale mode cannot admit")
        if mode=="interrupted":
            meter.write(path/"unsealed.json",{"promoted":False})
        meter.write(path/"admission.json",{"pid":getpid(),"mode":mode,"freeze":digest,
                                          "originals":conf["originals"]})
        require(native.wait(int(gate2),27000),"exact second admission gate")
        require(mode=="fixed","unexpected uninterrupted adverse")
        report=fixed.run(roster,path,meter)
        meter.write(path/"DEFECT_CONTROLS.json",regressions(meter))
        seals={}
        for item in sorted(path.glob("*.json")):
            _,sha,size=meter.read(item)
            seals[item.name]={"sha256":sha,"bytes":size}
        require(conf==bindings(meter)|{"originals":conf["originals"]},"unchanged admitted closure")
        meter.write(path/"receipt.json",meter.measurements()|{"status":"PASS","science_nodes":0,
                    "audit":report,"bindings":seals,"freeze":digest})


def main():
    require(Path.cwd().resolve()==ROOT and Path(sys.executable).resolve()==PORTABLE/"python.exe",
            "exact execution workspace and interpreter")
    args=sys.argv[1:]
    if args==["prepare"]:
        OUT.mkdir()
        meter=Meter(CONTROL)
        meter.write(ORIGINALS,fixed.roster(meter.charge))
        _,orig,_=meter.read(ORIGINALS)
        meter.write(FREEZE,bindings(meter)|{"originals":orig})
        _,digest,_=meter.read(FREEZE)
        with ExitStack() as stack:
            conf,_=admit(stack,meter,digest)
            for mode in ("fixed","stale","interrupted"):
                supervisor.launch(ROOT,OUT/(mode+"-001"),PORTABLE/"python.exe",Path(__file__).resolve(),
                                  mode,digest,conf["originals"],meter)
            meter.write(OUT/"QUALIFIED.json",qualify(digest,meter))
        meter.write(OUT/"PREPARATION.json",meter.measurements())
        print(digest)
    elif len(args)==6 and args[0]=="worker" and re.fullmatch(r"[a-f0-9]{64}",args[2]):
        worker(*args[1:])
    else:
        raise ValueError("unregistered execution identity")


if __name__=="__main__":
    main()
