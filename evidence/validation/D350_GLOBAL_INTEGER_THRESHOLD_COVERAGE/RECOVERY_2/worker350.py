"""Frozen arithmetic workers and exact provisional dispositions."""
from datetime import datetime, timezone
from pathlib import Path
from hashlib import file_digest
from zipfile import ZipFile
import codecs
import io
import os
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
PRIOR=HERE.parent.parent/"D337_CORE_FIBER_REPAIR"
sys.path[:0]=[str(HERE),str(PRIOR)]

from fiber import read,record,require,save,sha,signal,verifier
from threshold350 import evaluate, from_json, ProjectionLimit, solve
from allocation350 import materialize,named_graph,select
from regions350 import PORTFOLIO,SECTORS,admitted,uncovered

SCRATCH=ROOT/"runs"/"d350-20261204T212117Z-r4"
FAILED=ROOT/"runs"/"d350-20261204T212117Z-r3"
EXPIRES=datetime.fromisoformat("2026-12-06T21:21:17+00:00")
ACCEPT="73e92cffbfb76fd8d9c05ec5fa72af54fc7c2455"
MIB=1<<20
GIB=1<<30
COUNTERS=("substitutions","nodes","allocation_branches","allocation_partial_states","literal_maps","events")
FIX={"substitutions":20_000,"nodes":100_000,"allocation_branches":2_000,
     "allocation_partial_states":20_000,"literal_maps":2_000,"events":50_000_000}
PROJECTION=FIX|{"substitutions":400_000,"nodes":1_000_000,"allocation_branches":0,
                "allocation_partial_states":0,"literal_maps":0,"events":80_000_000_000}
ALLOCATION=PROJECTION|{"substitutions":0,"nodes":0,"allocation_branches":1_000_000,
                        "allocation_partial_states":4_000_000}
FIXTURES=("ipc-lock","literal-s4","reference","prefix","interrupt","wall","memory")
SOURCES=("threshold350.py","allocation350.py","regions350.py","worker350.py",
         "driver350.py","controls350.py","audit350.py","release350.py","projection_audit350.py","ipc350.py")
from controls350 import fixture
from audit350 import audit_region
from ipc350 import await_identity, sharing_control

def zip_import_control():
    # Exercise actual filename decoding. Construct both local and central names from ASCII.
    mem=io.BytesIO()
    with ZipFile(mem,"w") as z:
        z.writestr("marked.txt",b"exact")
    data=mem.getvalue().replace(b"marked.txt",b"\x82arked.txt")
    with ZipFile(io.BytesIO(data),"r") as z:
        require(z.namelist()==["\u00e9arked.txt"] and z.read("\u00e9arked.txt")==b"exact","ZIP_CODEC")
    require(codecs.lookup("cp437").name=="cp437","ZIP_CODEPAGE")

def runtime_observed():
    return {str(Path(p).resolve()) for mod in list(sys.modules.values())
            for p in (getattr(mod,"__file__",None),getattr(mod,"__cached__",None))
            if p and Path(p).is_file()}

def runtime_gate():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize,"UNBOUND_FLAGS")
    zip_import_control()
    frozen=read(HERE/"SOURCE_FREEZE.json")
    require(frozen["acceptance"]==ACCEPT and frozen["python"]==sys.executable and
            frozen["version"]==sys.version and set(frozen["sources"])==set(SOURCES) and
            set(frozen["inputs"])=={"PORTFOLIO.json"},"UNBOUND_FREEZE")
    if "worker350" in sys.modules:
        require("native" in sys.modules,"UNBOUND_STDIN_NATIVE_CONTEXT")
    from native import LEGACY, BINDING
    from encodings import cp437
    required_paths={sys.executable,str(ROOT/"lcl"/"verify.py"),str(LEGACY),str(BINDING),
                    str(Path(cp437.__file__).resolve())}
    require(required_paths<=set(frozen["runtime"]),"MISSING_RUNTIME_PINS")
    require(SCRATCH==ROOT/"runs"/"d350-20261204T212117Z-r4" and SCRATCH.resolve()==SCRATCH
            and SCRATCH.is_dir(),"WRONG_SCRATCH")
    modules={key:HERE/(key+".py") for key in ("threshold350","allocation350","regions350",
                                             "controls350","audit350","ipc350")}
    modules["fiber"]=PRIOR/"fiber.py"
    if "worker350" in sys.modules:
        require("native" in sys.modules,"UNBOUND_STDIN_NATIVE_CONTEXT")
        modules|={"worker350":HERE/"worker350.py","native":PRIOR/"native.py"}
    require(all(Path(sys.modules[k].__file__).resolve()==v for k,v in modules.items()),"WRONG_MODULE")
    require(not any((d/"__pycache__").exists() for d in (HERE,PRIOR)),"UNBOUND_LOCAL_CACHE")
    for field in ("sources","inputs","runtime"):
        for name,digest in frozen[field].items():
            path=(HERE/name).resolve()
            require(path.is_file() and sha(path)==digest,"STALE_"+field.upper()+" "+name)
    allowed=set(frozen["runtime"])|{str(HERE/x) for x in SOURCES}
    require(runtime_observed()<=allowed,"UNBOUND_RUNTIME_FILES "+str(sorted(runtime_observed()-allowed)))

def release_document(qualification):
    runtime_gate()
    need=("SOURCE_FREEZE.json","MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md","QUALIFICATION.json","ADMISSION.md")
    require(sha(qualification)==sha(HERE/"QUALIFICATION.json"),"WRONG_QUALIFICATION_COPY")
    return {p:sha(HERE/p) for p in need}

def check_release(digest):
    path=HERE/"RELEASE.json"
    require(path.is_file() and sha(path)==digest,"SCIENCE_NOT_ADMITTED")
    require(read(path)==release_document(HERE/"QUALIFICATION.json"),"STALE_ADMISSION")

class Capped(Exception):
    pass

class Meter:
    def __init__(self, config, out):
        self.limit=config["limits"]
        self.counts=dict.fromkeys(COUNTERS,0)
        self.start=time.process_time()
        self.wall=time.monotonic()
        self.out=out
        self.steps=0
        self.raw=0
        self.raw_limit=config["raw"]-131072
        self.action=config["kind"]
        self.trace=None
    def tick(self,name,num=1):
        require(name in self.counts and type(num) is int and num>=0,"BAD_METER_CHARGE")
        if self.counts[name]+num>self.limit[name]:
            raise Capped(name)
        self.steps+=1
        if self.steps>=64:
            self.steps=0
            if (self.out/"stop.request").exists(): raise Capped("native_stop_requested")
            if datetime.now(timezone.utc)>=EXPIRES: raise Capped("absolute_expiry")
            if time.process_time()-self.start >= (56 if self.action=="fixture" else
                176 if self.action=="projection" else 596): raise Capped("worker_cpu")
            if time.monotonic()-self.wall >= (85 if self.action=="fixture" else
                236 if self.action=="projection" else 896): raise Capped("worker_wall")
        self.counts[name]+=num
    def emit(self,row):
        # Formula constructors cap the maximum row/coefficients before reaching this sink.
        data=record(row)
        self.tick("events",len(data)*4+200)
        if self.raw+len(data)>self.raw_limit: raise Capped("raw_output")
        require(self.trace.write(data)==len(data),"SHORT_TRACE_WRITE")
        self.raw+=len(data)

def validate_config(p,digest):
    runtime_gate()
    require(p.resolve()==p and p.parent==SCRATCH and sha(p)==digest,"STALE_CONFIG")
    x=read(p)
    validate_record(x,p.stem)
    return x

def validate_record(x, name):
    require(set(x)=={"id","kind","fixture","payload","limits","raw","freeze","release"}
            and x["freeze"]==sha(HERE/"SOURCE_FREEZE.json"),"INVALID_CONFIG")
    modes={"fixture":(FIX,4*MIB),"projection":(PROJECTION,8*MIB),"allocation":(ALLOCATION,32*MIB)}
    require(x["kind"] in modes,"UNKNOWN_MODE")
    cap,raw=modes[x["kind"]]
    require(set(x["limits"])==set(COUNTERS) and all(type(x["limits"][k]) is int and
            0<=x["limits"][k]<=cap[k] for k in COUNTERS)
            and type(x["raw"]) is int and 131072<x["raw"]<=raw,"BAD_CONFIG_LIMIT")
    require(isinstance(x["id"],str) and x["id"]==name,"BAD_RUN_ID")
    if x["kind"]=="fixture":
        require(x["release"] is None and x["fixture"] in FIXTURES and x["payload"] is None,
                "FIXTURE_SCIENCE_CONFUSION")
    else:
        require(x["kind"]=="allocation" and x["id"]=="S2-r3-allocation-r4" and
                x["fixture"] is None and x["payload"]==failed_operand(),"WRONG_RECOVERY_CONFIG")
        check_release(x["release"])
        k=x["payload"].get("skeleton")
        require(k in PORTFOLIO and tuple(x["payload"]["sector"]) in SECTORS[k]
                and type(x["payload"]["round"]) is int and 1<=x["payload"]["round"]<=8,
                "UNREGISTERED_SCIENCE_SCOPE")
    return x

def failed_operand():
    files={
        "S2-r3-allocation.json":"70a93357c32f58da4530dbedd7cca8c37213ba6f228358311b587ce272321bf4",
        "S2-r3-allocation/receipt.json":"64ceffe42fcb05676ed4451840912747585ee1ad7eb254acb27fab83118a7ec8",
        "S2-r3-allocation/worker.log":"c48e9303cc574d4a1b34b4cf743e676601c93111216a1f7b77e24181798966a4",
        "S2-r3-ORIGINAL.json":"e3965d0bad3e53f26b5d90eaeffaca2f50e5ccba6191eb08653d90e5c8b010b3",
        "S2-r3-UNION.json":"80a9f4cd985872971bfc27249d3a39e6c765535c340aa51b966025abf19f4695",
        "DISCOVERY_RESULT.json":"b57758f7a8f223015b7c026f274b35b7d900a982937d95241ea83702ec28c1fe",
    }
    require(all(sha(FAILED/name)==digest for name,digest in files.items()),"PREDECESSOR_RECOVERY_BINDING")
    operand=read(FAILED/"S2-r3-ORIGINAL.json")
    require(operand==read(FAILED/"S2-r3-allocation.json")["payload"] and operand["lengths"]==[1,22,1]
            and operand["sector"]==[0] and operand["skeleton"]=="S2" and operand["order"]==29,
            "PREDECESSOR_QUESTION_CHANGED")
    return operand

def exact_named_certificate(s,ell,witness,meter,original=None):
    if sum(ell)+len_original_quotas(s)+1>256:
        return None
    graph=named_graph(s,ell,meter.tick)
    if original is not None: require(original==graph,"PREBOUND_ORIGINAL_MISMATCH")
    data=materialize(s,ell,witness,meter.tick)
    require(data["graph"]==graph,"MATERIALIZED_ORIGINAL_CHANGED")
    reverse=data["reversal"]
    need_graph={"vertices":["rev:"+v for v in graph["vertices"]],
                "edges":[["rev:"+a,"rev:"+b] for a,b in graph["edges"]]}
    require(reverse["graph"]==need_graph and
            reverse["labels"]=={"rev:"+v:x for v,x in data["labels"].items()},"REVERSAL_IDENTITY")
    check=verifier()
    for g,labels in ((graph,data["labels"]), (data["reversal"]["graph"],data["reversal"]["labels"])):
        meter.tick("events",300*len(g["vertices"])+300*len(g["edges"]))
        result=check.verify_certificate(g,labels,check.verify_graph(g)["graph_digest"])
        require(result["valid"],"UNCHANGED_CHECKER_REJECTED")
    return data

def len_original_quotas(s):
    from regions350 import QUOTAS
    return sum(QUOTAS[s].values())

def project(payload,meter):
    s,unit=payload["skeleton"],tuple(payload["sector"])
    union=[from_json(r["formula"]) for r in payload["union"]]
    original=uncovered(s,unit,union)
    require(original==from_json(payload["formula"]),"UNCOVERED_QUERY_NOT_EXACT")
    order=tuple(i for i in range(len(PORTFOLIO[s])) if i not in unit)+unit
    witness=solve(original,order,meter.tick,meter.emit)
    if witness is None:
        return {"status":"PROVISIONAL_SECTOR_EMPTY","proof":"complete"}
    coords=tuple(witness[i]+1 for i in range(len(PORTFOLIO[s])))
    require(all(coords[i]==1 for i in unit) and admitted(s,coords) and
            evaluate(original,witness) and not any(evaluate(r,witness) for r in union),
            "UNVALIDATED_UNCOVERED_WITNESS")
    return {"status":"PROVISIONAL_UNCOVERED_VECTOR","lengths":coords,"proof":"witness"}

def allocate(payload,meter):
    s,ell=payload["skeleton"],tuple(payload["lengths"])
    unit=tuple(payload["sector"])
    require(admitted(s,ell) and all(ell[i]==1 for i in unit),"INVALID_ORIGINAL_SPECIFICATION")
    if any(x.bit_length()>128 for x in ell):
        raise Capped("length_coordinate_envelope")
    witness=select(s,ell,meter.tick,meter.emit,sector=unit)
    if witness is None:
        return {"status":"PROVISIONAL_COMPLETE_N_NONFINDING"}
    require(evaluate(witness["region"],tuple(x-1 for x in ell)),"REGION_LOST_WITNESS")
    audit_region(s,ell,witness,meter.tick)
    literal=exact_named_certificate(s,ell,witness,meter,payload["original"])
    meter.emit({"kind":"verified_region","witness":witness,"literal":literal,
                "literal_status":"CHECKED_BOTH" if literal else "UNMATERIALIZED_ORDER_GT_256"})
    return {"status":"PROVISIONAL_REGION","region":witness["region"],
            "literal":literal is not None}

def main():
    p,digest,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    cfg=validate_config(p,digest)
    require(out.resolve()==out and out.parent==SCRATCH and
            {x.name for x in out.iterdir()}=={"worker.log"},"BAD_OUTPUT_IDENTITY")
    identity={"pid":os.getpid(),"config_sha256":digest,"python":sys.executable}
    signal(out/"ready.json",identity)
    await_identity(out/"go.json",identity,time.monotonic()+15)
    meter=Meter(cfg,out)
    trace=out/"trace.jsonl"
    with trace.open("xb",buffering=0) as stream:
        meter.trace=stream
        try:
            if cfg["fixture"]=="ipc-lock":
                data=sharing_control(out,meter)
            elif cfg["kind"]=="fixture":
                data=fixture(cfg["fixture"],meter,out,exact_named_certificate)
            else:
                data={"allocation":allocate,"projection":project}[cfg["kind"]](cfg["payload"],meter)
        except (Capped,ProjectionLimit) as exc:
            data={"status":"INCOMPLETE","reason":str(exc),
                  "projection_cursor":getattr(exc,"projection_cursor",None),
                  "allocation_cursor":getattr(exc,"allocation_cursor",None)}
    frozen=read(HERE/"SOURCE_FREEZE.json")
    require(runtime_observed()<=set(frozen["runtime"])|{str(HERE/f) for f in SOURCES},"LATE_UNBOUND_IMPORT")
    save(out/"result.json",data|{"id":cfg["id"],"config_sha256":digest,"counts":meter.counts,
         "trace_sha256":sha(trace),"trace_bytes":trace.stat().st_size})

if __name__=="__main__":
    main()
