"""D300 fixed-only native admission, reuse of D280 creation-time containment."""
from contextlib import ExitStack
from importlib.machinery import PathFinder
from os import getpid
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence/validation/D300_RESERVED_LAYER"
FIXED = EVIDENCE / "fixed-release-001"
EXE = ROOT / ".venv/d269-runtime/python.exe"
SETTINGS = {
    "fixed": dict(events=12_000_000,input_mib=52,output_mib=24,cpu_seconds=110,wall_seconds=165,named_evaluations=48),
    "stale": dict(events=50_000,input_mib=2,output_mib=1,cpu_seconds=32,wall_seconds=50,named_evaluations=0),
    "interrupted": dict(events=200_000,input_mib=12,output_mib=1,cpu_seconds=32,wall_seconds=50,named_evaluations=0),
    "preparation": dict(events=3_000_000,input_mib=47,output_mib=14,cpu_seconds=75,wall_seconds=130,named_evaluations=0),
    "controller": dict(events=3_000_000,input_mib=64,output_mib=32,cpu_seconds=110,wall_seconds=235,named_evaluations=0),
}

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
        and not sys.flags.optimize and sys.pycache_prefix is None):
    raise ValueError("exact isolated interpreter")


def no_cache(path):
    if path.with_suffix(".pyc").exists() or list((path.parent/"__pycache__").glob(path.stem+".*.pyc")):
        raise ValueError(f"compiled repository candidate: {path.name}")


class SourceFinder:
    @staticmethod
    def find_spec(fullname, path=None, target=None):
        spec = PathFinder.find_spec(fullname, path, target)
        if spec and spec.origin:
            candidate = Path(spec.origin).resolve()
            if candidate.is_relative_to(ROOT) and ".venv" not in candidate.parts:
                if candidate.suffix != ".py":
                    raise ValueError("exact repository source type")
                no_cache(candidate)
        return spec


sys.meta_path[sys.meta_path.index(PathFinder)] = SourceFinder
sys.path.insert(0, str(ROOT))

from research.d204_readiness_v4 import native
from research.d254_archived_donor.crosswalk import Meter
from research.d264_small_right.fixed import binding
from research.d269_transfer_orders.run import runtime
from research.d280_signed_rounding import supervisor
from research.d284_dormant_banks.audit import check_binding, require
from research.d293_compact_spectrum.fixed import rejected
from research.d300_reserved_layer import fixed, originals


def sources():
    paths = {
        "registration": EVIDENCE/"REGISTRATION.md",
        "acceptance": EVIDENCE/"D299_ACCEPTANCE.md",
        "matrix": EVIDENCE/"PAPER_MATRIX.json",
        "archive_auditor": EVIDENCE/"archive_audit.py",
        "active_proof": ROOT/"research/D300_RESERVED_LAYER.md",
    }
    for mod in tuple(sys.modules.values()):
        name = getattr(mod, "__file__", None)
        if name:
            p = Path(name).resolve()
            if p.is_relative_to(ROOT) and ".venv" not in p.parts:
                no_cache(p)
                paths[p.relative_to(ROOT).as_posix()] = p
    return paths


def bindings(meter):
    inputs = sources()
    paths = {key:path.relative_to(ROOT).as_posix() for key,path in inputs.items()}
    conf = dict(source=binding(inputs), source_paths=paths, runtime=runtime(),
                settings=SETTINGS, maximum_commit=supervisor.COMMIT)
    size = sum(row["bytes"] for key in ("source","runtime") for row in conf[key].values())
    meter.input += size
    require(meter.input <= meter.limits["input_mib"]*1024**2, "source/runtime read ceiling")
    meter.charge(len(conf["source"])+len(conf["runtime"])+size//64)
    return conf


def worker(mode, digest, identity, gate1, gate2):
    require(mode in ("fixed","stale","interrupted") and identity == mode+"-001",
            "exact fixed process role")
    require(gate1 != gate2 and all(x.isdigit() and 0 < int(x) < 2**64 for x in (gate1,gate2)),
            "exact native handles")
    require(native.wait(int(gate1),23000), "creation membership gate")
    meter = Meter(SETTINGS[mode])
    folder = FIXED/identity
    with ExitStack() as stack:
        for p in (*sources().values(), FIXED/"FREEZE.json", FIXED/"ORIGINALS.json"):
            native.locked_file(stack,p)
        conf,_,_ = meter.read(FIXED/"FREEZE.json",digest)
        for k in conf["runtime"]:
            native.locked_file(stack,EXE.parent/k)
        require(conf == bindings(meter)|{"originals":conf["originals"]}, "exact freeze identity")
        roster,_,_ = meter.read(FIXED/"ORIGINALS.json",conf["originals"])
        require(roster == originals.freeze(meter.charge), "literal fixed original freeze")
        require(mode != "stale", "stale mode cannot admit")
        if mode == "interrupted":
            meter.write(folder/"unsealed.json", {"promoted":False})
        meter.write(folder/"admission.json",dict(pid=getpid(),mode=mode,freeze=digest,
                                                 originals=conf["originals"]))
        require(native.wait(int(gate2),27000), "exact second admission gate")
        require(mode == "fixed", "interruption escaped")
        matrix,_,_ = meter.read(sources()["matrix"], conf["source"]["matrix"]["sha256"])
        result = fixed.finish(roster,matrix,meter)
        meter.write(folder/"CONTROLS.json",result)
        _,seal,_ = meter.read(folder/"CONTROLS.json")
        try:
            meter.write(folder/"CONTROLS.json",{"malformed":"collision"})
        except FileExistsError:
            meter.read(folder/"CONTROLS.json",seal)
        else:
            raise ValueError("fixed archive clobbered")
        seals = {}
        for item in sorted(folder.glob("*.json")):
            _,sha,size = meter.read(item)
            seals[item.name] = dict(sha256=sha,bytes=size)
        require(bindings(meter) == {k:conf[k] for k in conf if k != "originals"},
                "unchanged admitted source and runtime")
        meter.write(folder/"receipt.json",meter.measurements()|dict(status="PASS",freeze=digest,
                    bindings=seals,science_nodes=0,expanded_nodes=0))


def review_receipt(folder, archive, meter):
    record,_,_ = meter.read(folder/"receipt.json",archive["receipt"])
    require(record["bindings"].keys() == {
        "admission.json","native-admission-observations.json","CONTROLS.json",
    } and record["expanded_nodes"] == record["science_nodes"] == 0,"exact fixed archive roster")
    raw = {}
    for name in record["bindings"]:
        raw[name] = (folder/name).read_bytes()
        meter.input += len(raw[name])
        require(meter.input <= meter.limits["input_mib"] * 1024**2, "raw receipt recheck ceiling")
        meter.charge(1+len(raw[name])//64)
    check_binding(record,raw)
    rejected(lambda:check_binding({},raw),"malformed receipt bindings")
    altered = dict(raw)
    altered["CONTROLS.json"] = b" "+raw["CONTROLS.json"][1:]
    rejected(lambda:check_binding(record,altered),"receipt SHA-256 mismatch")


def prepare():
    FIXED.mkdir()
    meter = Meter(SETTINGS["preparation"])
    meter.write(FIXED/"ORIGINALS.json", originals.freeze(meter.charge))
    _,orig,_ = meter.read(FIXED/"ORIGINALS.json")
    meter.write(FIXED/"FREEZE.json", bindings(meter)|dict(originals=orig))
    _,digest,_ = meter.read(FIXED/"FREEZE.json")
    meter.write(FIXED/"PREPARATION.json",meter.measurements())
    control = Meter(SETTINGS["controller"])
    summaries = {}
    for mode in ("fixed","stale","interrupted"):
        folder = FIXED/(mode+"-001")
        # Use the smaller attempt cap for native creation and controller polling.
        attempt = Meter(SETTINGS[mode]|dict(events=min(SETTINGS[mode]["events"],3_000_000),
                                            input_mib=min(SETTINGS[mode]["input_mib"],12),
                                            output_mib=min(SETTINGS[mode]["output_mib"],8)))
        supervisor.launch(ROOT,folder,EXE,Path(__file__).resolve(),mode,digest,orig,attempt)
        control.events += attempt.events
        control.input += attempt.input
        control.output += attempt.output
        require(control.input <= control.limits["input_mib"]*1024**2 and
                control.output <= control.limits["output_mib"]*1024**2,"controller aggregate I/O")
        control.charge()
        archive,seal,_ = control.read(folder/"archive.json")
        require(archive["status"] == "PASS" and archive["stats"]["active"] == 0 and
                archive["stats"]["lifetime"] == 1, "native qualification and complete drain")
        if mode == "fixed":
            review_receipt(folder,archive,control)
        else:
            require(archive["receipt"] is None and not (folder/"receipt.json").exists()
                    and (folder/"admission.json").exists() == (mode == "interrupted"),
                    "adverse terminal boundary")
        summaries[mode] = seal
    control.write(FIXED/"QUALIFIED.json", dict(status="PASS", freeze=digest, archives=summaries,
                  malformed_receipt="REJECTED",same_length_changed_receipt="REJECTED",
                  science_starts=0,science_reruns=0))
    control.write(FIXED/"CONTROLLER.json", control.measurements())
    print(digest)


def main():
    require(Path.cwd().resolve() == ROOT and Path(sys.executable).resolve() == EXE,
            "exact workspace and interpreter")
    args = sys.argv[1:]
    if args == ["prepare"]:
        prepare()
    elif len(args) == 6 and args[0] == "worker" and re.fullmatch(r"[a-f0-9]{64}",args[2]):
        worker(*args[1:])
    else:
        raise ValueError("unregistered process role")


if __name__ == "__main__":
    main()
