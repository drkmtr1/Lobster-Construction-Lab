"""D351 identity-bound exact query and named allocation worker."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import os
import sys
import time
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from inputs351 import ROOT, PREVIOUS, QUOTAS, cell_aux, record, require, rows, sha, truth, verified_vector
from allocation350 import select
from literal351 import materialize, named_graph
from audit350 import audit_region
from feas351 import solve
from fiber import read, save, signal, verifier
from ipc350 import await_identity, sharing_control
import native

ACCEPTANCE = "1b228d3c98bc558d978e3982ce849e5b8ba04d96"
SCRATCH = ROOT / "runs" / "d351-20261205T013639Z-r2"
MIB, GIB = 1 << 20, 1 << 30
COUNTERS = ("nodes","events")
MAX = {"nodes":10_000_000,"events":10_000_000_000}
SOURCES = ("inputs351.py", "worker351.py", "driver351.py", "release351.py", "feas351.py", "literal351.py")
FIXTURES = ("arithmetic","ipc","literal","nodes","interrupt","wall","memory")


def zip_import_control():
    buffer = BytesIO()
    with ZipFile(buffer,"w") as arch:
        arch.writestr("ipc.txt","D351")
    buffer.seek(0)
    with ZipFile(buffer) as arch:
        require(arch.read("ipc.txt") == b"D351","ZIP_CODEC_CHECK")


def observed():
    return {str(Path(p).resolve()) for mod in tuple(sys.modules.values())
            for p in (getattr(mod,"__file__",None),getattr(mod,"__cached__",None))
            if p and Path(p).is_file()}


def runtime_gate():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize,"UNBOUND_FLAGS")
    zip_import_control()
    doc = read(HERE/"SOURCE_FREEZE.json")
    require(doc["acceptance"] == ACCEPTANCE and doc["python"] == sys.executable and
            set(doc["sources"]) == set(SOURCES) and
            doc["runtime_version"] == sys.version and
            SCRATCH == ROOT/"runs"/"d351-20261205T013639Z-r2" and SCRATCH.is_dir() and
            SCRATCH.resolve() == SCRATCH,"WRONG_RUNTIME_OR_SCRATCH")
    require(str(Path(native.__file__).resolve()) in doc["dependencies"] and
            str(Path(sys.modules["ipc350"].__file__).resolve()) in doc["dependencies"],
            "NATIVE_OR_IPC_IMPORT")
    require(not any((loc/"__pycache__").exists() for loc in (HERE,PREVIOUS,PREVIOUS/"RECOVERY_2")),
            "UNBOUND_LOCAL_IMPORT_CACHE")
    for section in ("sources","inputs","dependencies","runtime"):
        for name,digest in doc[section].items():
            p=(HERE/name).resolve()
            require(p.is_file() and sha(p)==digest,"STALE_"+section.upper()+" "+name)
    require(observed() <= set(doc["runtime"])|set(doc["dependencies"])|{str(HERE/f) for f in SOURCES},
            "UNBOUND_RUNTIME_FILES")


def release_document():
    runtime_gate()
    names = ("SOURCE_FREEZE.json", "REGISTRATION.json", "PACKET.json", "PROOFS.md", "QUALIFICATION.json",
             "MATH_REVIEW.md", "IMPLEMENTATION_REVIEW.md", "ADMISSION.md")
    return {n:sha(HERE/n) for n in names}


def check_release(expected):
    require(sha(HERE/"RELEASE.json")==expected and read(HERE/"RELEASE.json")==release_document(),"INVALID_RELEASE")


def validate(cfg, slug, admit=True):
    names={"id","mode","operand","limits","freeze","release","raw_bytes"}
    require(set(cfg)==names and cfg["id"]==slug and slug and len(slug)<=80 and
            all(c.isascii() and (c.isalnum() or c=="-") for c in slug),"BAD_CONFIG_ID")
    require(cfg["freeze"]==sha(HERE/"SOURCE_FREEZE.json") and set(cfg["limits"])==set(MAX) and
            all(type(v) is int and 0<v<=MAX[k] for k,v in cfg["limits"].items()) and
            type(cfg["raw_bytes"]) is int and 128*1024<=cfg["raw_bytes"]<=32*MIB,"BAD_CONFIG_LIMIT")
    mode=cfg["mode"]
    require(mode in {"fixture","query","allocation"},"BAD_MODE")
    operand=cfg["operand"]
    if mode=="fixture":
        require(cfg["release"] is None and operand in FIXTURES,"BAD_FIXTURE_SCOPE")
    else:
        if admit:
            check_release(cfg["release"])
        if mode=="query":
            require(operand in read(HERE/"REGISTRATION.json")["queries"] and
                    operand["same_as"]==operand["id"],"UNREGISTERED_QUERY")
        else:
            row=operand["query"]
            require(row in read(HERE/"REGISTRATION.json")["queries"] and row["role"]=="final" and
                    verified_vector(row,operand["free_witness"])==operand["lengths"] and
                    operand["original"]==original(row["skeleton"],operand["lengths"]),
                    "UNBOUND_ALLOCATION_ORIGINAL")


class Capped(Exception):
    pass


class Meter:
    def __init__(self, cfg, out, stream):
        self.cap=cfg["limits"]
        self.counts={k:0 for k in self.cap}
        self.out,self.stream=out,stream
        self.raw,self.written=cfg["raw_bytes"],0
        self.next_poll=0.0
        self.event_headroom=1_000_000

    def tick(self,name,n=1):
        require(type(n) is int and n>=0,"COUNTER_NOT_MONOTONE")
        key="nodes" if name in ("nodes","allocation_branches","allocation_partial_states") else name
        require(key in self.cap,"UNKNOWN_COUNTER")
        if self.counts[key]+n>self.cap[key]-(self.event_headroom if key=="events" else 0):
            raise Capped(key)
        self.counts[key]+=n
        now=time.monotonic()
        if now>=self.next_poll:
            self.next_poll=now+.025
            if (self.out/"stop.request").is_file():
                raise Capped("native_stop")

    def emit(self,row):
        data=record(row)
        self.tick("events",24*len(data)+150)
        if self.written+len(data)>self.raw-96*1024:
            raise Capped("raw_trace")
        require(self.stream.write(data)==len(data),"SHORT_TRACE_WRITE")
        self.written+=len(data)


def original(s,lengths):
    order=1+sum(lengths)+sum(QUOTAS[s].values())
    return {"order":order, "graph":named_graph(s,lengths) if order<=4096 else None,
            "naming":"Frozen D350 literal path segments, host-leaf names and rev: name transport."}


def literal_certificate(s,lengths,witness,operand,meter):
    if operand["graph"] is None:
        return None
    data=materialize(s,lengths,witness,meter.tick)
    graph=data["graph"]; reverse=data["reversal"]
    require(graph==operand["graph"] and reverse["graph"]=={
        "vertices":["rev:"+v for v in graph["vertices"]],
        "edges":[["rev:"+u,"rev:"+v] for u,v in graph["edges"]]} and
        reverse["labels"]=={"rev:"+v:x for v,x in data["labels"].items()},"LITERAL_OR_REVERSAL_IDENTITY")
    check=verifier()
    for item in (data,reverse):
        g=item["graph"]
        meter.tick("events",1000*len(g["vertices"])+1000*len(g["edges"]))
        binding=check.verify_graph(g)["graph_digest"]
        require(check.verify_certificate(g,item["labels"],binding)["valid"],"UNCHANGED_CHECKER_REJECTED")
    return data


def query(row,meter):
    from threshold350 import from_json
    result=solve(from_json(row["formula"]),len(row["free"]),meter.tick,meter.emit)
    if result is None:
        return {"status":"PROVISIONAL_UNION_COVERS_SECTOR"}
    lengths=verified_vector(row,result)
    return {"status":"PROVISIONAL_UNCOVERED_VECTOR","free_witness":result,"lengths":lengths}


def allocation(operand,meter):
    row=operand["query"]
    s,lengths=row["skeleton"],tuple(operand["lengths"])
    if any(n.bit_length()>128 for n in lengths):
        raise Capped("inherited_selector_length_bit_envelope")
    witness=select(s,lengths,meter.tick,meter.emit,sector=tuple(row["sector"]))
    if witness is None:
        return {"status":"PROVISIONAL_COMPLETE_N_NONFINDING"}
    audit_region(s,lengths,witness,meter.tick)
    data=literal_certificate(s,lengths,witness,operand["original"],meter)
    meter.emit({"kind":"verified_named_branch","branch":witness,"literal":data,
                "literal_status":"CHECKED_BOTH" if data else "DEFERRED_OVER_ORDER_4096"})
    return {"status":"PROVISIONAL_N_WITNESS","literal":data is not None}


def fixtures(key,meter,out):
    from threshold350 import conj, disj, div, ge, neg
    if key=="ipc":
        return sharing_control(out,meter)
    if key in {"interrupt","wall","nodes"}:
        (out/"exercising.json").open("xb").close()
        while True:
            meter.tick("nodes",1)
            if key!="nodes":
                time.sleep(.02)
    if key=="memory":
        try:
            oversized=bytearray(384*MIB)
        except MemoryError:
            meter.emit({"kind":"memory_cap","denied_bytes":384*MIB})
            return {"status":"PASS"}
        raise ValueError("MEMORY_FIXTURE_UNCONTAINED "+str(len(oversized)))
    if key=="literal":
        spec={"skeleton":"S1","unit":(0,)}
        ell=(1,1,1)
        branch=select(spec["skeleton"],ell,meter.tick,meter.emit,sector=spec["unit"])
        require(branch is not None,"LITERAL_CONTROL_NO_WITNESS")
        audit_region("S1",ell,branch,meter.tick)
        lit=literal_certificate("S1",ell,branch,original("S1",ell),meter)
        check=verifier()
        graph,bad=lit["graph"],dict(lit["labels"])
        a,b=tuple(bad)[:2]
        bad[a]=bad[b]
        require(not check.verify_certificate(graph,bad,check.verify_graph(graph)["graph_digest"])["valid"],
                "BAD_NAMED_CERTIFICATE_ACCEPTED")
        meter.emit({"kind":"literal_fixture","literal":lit,"duplicate_rejected":True})
        at=original("S1",(1,4090,1)); above=original("S1",(1,4091,1))
        require(at["order"]==4096 and len(at["graph"]["vertices"])==4096 and
                check.verify_graph(at["graph"])["valid"] and above["graph"] is None and
                above["order"]==4097,"BIGGER_LITERAL_ENVELOPE")
        meter.tick("events",4_000_000)
        meter.emit({"kind":"literal_envelope","checked_order":4096,"deferred_order":4097})
        return {"status":"PASS"}
    positive=ge((1,),-2);upper=ge((-1,),2)
    formulas=((conj((positive,upper,neg(div(4,(1,),-3)),positive)),(2,)),
              (conj((positive,neg(positive))),None),
              (disj((neg(div(1,(1,),-3)),conj((ge((0,),0),positive,upper)))),(2,)),
              (conj((div(4,(2,),-2),div(6,(1,),-1))), (1,)),
              (neg(ge((0,),-1)),(0,)),(False,None),
              (conj((ge((1,1),-2),ge((-1,-1),2),neg(div(2,(1,0),0)),ge((0,-1),0))),None))
    for f,expect in formulas:
        dim=2 if f is formulas[-1][0] else 1
        answer=solve(f,dim,meter.tick,meter.emit)
        require((answer is None)==(expect is None) and
                (answer is None or truth(f,answer) and answer==expect),"ARITHMETIC_FIXTURE")
    require(cell_aux(("div",3,(1,),-8),(1,),False)==(0,3,1,0) and
            cell_aux(("ge",(1,),-2),(1,),False)==(0,) and
            cell_aux(("div",3,(1,),-8),(2,),True)==(0,2),"EUCLIDEAN_FIXTURE")
    try:
        cell_aux(("div",1,(1,),-4),(0,),False)
    except ValueError:
        pass
    else:
        raise ValueError("MODULUS_ONE_FALSE_ACCEPTED")
    return {"status":"PASS"}


def main():
    paths=sys.argv[1:]
    require(len(paths)==3,"WRONG_INVOCATION")
    config,digest,out=Path(paths[0]),paths[1],Path(paths[2])
    runtime_gate()
    require(config.parent==out.parent==SCRATCH and config.resolve()==config and
            sha(config)==digest and out.resolve()==out and
            {x.name for x in out.iterdir()}=={"worker.log"},"UNBOUND_WORKER_OPERANDS")
    cfg=read(config)
    validate(cfg,config.stem)
    identity={"pid":os.getpid(),"config_sha256":digest,"python":sys.executable}
    signal(out/"ready.json",identity)
    await_identity(out/"go.json",identity,time.monotonic()+15)
    trace=out/"trace.jsonl"
    with trace.open("xb",buffering=0) as stream:
        meter=Meter(cfg,out,stream)
        try:
            if cfg["mode"]=="fixture":
                result=fixtures(cfg["operand"],meter,out)
            else:
                result={"query":query,"allocation":allocation}[cfg["mode"]](cfg["operand"],meter)
            if (out/"stop.request").is_file():
                raise Capped("native_stop")
        except Capped as error:
            result={"status":"INCOMPLETE","reason":str(error),
                    "cursor":getattr(error,"projection_cursor",getattr(error,"allocation_cursor",None))}
    freeze=read(HERE/"SOURCE_FREEZE.json")
    require(observed()<=set(freeze["runtime"])|set(freeze["dependencies"])|
            {str(HERE/f) for f in SOURCES},"FINAL_RUNTIME_DRIFT")
    final=result|{"id":cfg["id"],"config_sha256":digest,"counts":meter.counts,
                  "trace_bytes":trace.stat().st_size,"trace_sha256":sha(trace)}
    terminal=record(final)
    require(len(terminal)+meter.written<cfg["raw_bytes"],"TERMINAL_RAW_SAFETY")
    require(24*len(terminal)+2000<=meter.event_headroom,"TERMINAL_EVENT_HEADROOM")
    meter.counts["events"]+=24*len(terminal)+2000
    save(out/"result.json",final)


if __name__=="__main__":
    main()
