"""Single admitted D355 native worker and fixed disjoint fixture operations."""
from itertools import combinations, permutations
from pathlib import Path
import os
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
import guard355 as gate
from fiber import read,record,require,save,sha,signal,verifier
from ipc350 import await_identity,sharing_control
from gap355 import _run_admitted

LIMITS={"D":(5_000_000,1_000_000_000,400,560),
        "L":(90_000_000,18_000_000_000,7200,10080),
        "U":(10_000_000,1_000_000_000,400,560)}

class Limit(RuntimeError):
    def __init__(self,scope,reason):
        super().__init__(reason)
        self.scope=scope

class Meter:
    def __init__(self,cfg,out,stream):
        self.cfg,self.out,self.stream=cfg,out,stream
        self.limits=cfg["limits"]
        self.counts={"attempts":0,"events":0}
        self.root=(time.process_time(),time.monotonic())
        self.phases={}
        self.ticks=self.written=0
        self.next_poll=0.0
        self.cursor=None
        self.checker=verifier()
        self.science=cfg["mode"]=="science"
        self.row=next(r for r in gate.registry() if r["id"]==cfg["operand"]) if self.science else None

    def measurement(self,scope):
        start,cpu,wall=self.phases[scope]
        return {**{k:self.counts[k]-start[k] for k in start},
                "worker_cpu":time.process_time()-cpu,"worker_wall":time.monotonic()-wall}

    def tick(self,key,n=1):
        require(key in self.counts and type(n) is int and n>=0,"INVALID_COUNTER")
        reserve=5_000_000 if self.science and key=="events" else 350_000 if key=="events" else 0
        if self.counts[key]+n>self.limits[key]-reserve:
            raise Limit("job",key)
        if self.science:
            for scope,(start,_,_) in self.phases.items():
                cap=LIMITS[scope][0 if key=="attempts" else 1]
                if self.counts[key]-start[key]+n>cap-reserve:
                    raise Limit(scope,key)
        self.counts[key]+=n
        self.ticks+=1
        if self.ticks%16:
            return
        now=time.monotonic()
        if now<self.next_poll:
            return
        self.next_poll=now+.015
        if (self.out/"stop.request").is_file():
            raise Limit("job","native_stop")
        if now-self.root[1]>=self.limits["wall"]-6 or time.process_time()-self.root[0]>=self.limits["cpu"]-6:
            raise Limit("job","local_job_time")
        if self.science:
            for scope in self.phases:
                sample=self.measurement(scope)
                if sample["worker_cpu"]>=LIMITS[scope][2]-6 or sample["worker_wall"]>=LIMITS[scope][3]-6:
                    raise Limit(scope,"local_section_time")

    def trace(self,row,closing=False):
        raw=record(row)
        if self.written+len(raw)>self.limits["raw"]-2**19:
            raise Limit("job","raw_prefix")
        if not closing:
            self.tick("events",30*len(raw)+250)
        require(self.stream.write(raw)==len(raw),"SHORT_TRACE")
        self.written+=len(raw)

    def emit(self,row):
        self.trace(row)

    def begin(self,scope,**extra):
        self.cursor={"scope":scope,**extra}
        self.phases[scope]=(self.counts.copy(),time.process_time(),time.monotonic())
        kind={"D":{"kind":"log_begin"},"L":{"kind":"stage_begin","stage":"L"},
              "U":{"kind":"stage_begin","stage":"U"}}[scope]
        self.trace(kind|extra)

    def end(self,scope,row):
        sample=self.measurement(scope)
        kind={"D":{"kind":"log_end"},"L":{"kind":"stage_end","stage":"L"},
              "U":{"kind":"stage_end","stage":"U"}}[scope]
        payload=row|kind|{"measurement":sample}
        charge=30*len(record(payload))+1000
        require(self.counts["events"]+charge<=self.limits["events"]-350_000,"TERMINAL_EVENT_RESERVE")
        if self.science:
            for phase,(start,_,_) in self.phases.items():
                require(self.counts["events"]-start["events"]+charge<=LIMITS[phase][1],
                        "SECTION_CLOSING_EVENT_RESERVE")
        self.counts["events"]+=charge
        sample["events"]+=charge
        self.trace(payload,closing=True)
        self.phases.pop(scope)

    def check(self,graph,reversal,names,labels):
        self.tick("events",5000*(len(graph["vertices"])+len(graph["edges"])))
        for g,values in ((graph,labels),(reversal,{names[v]:x for v,x in labels.items()})):
            d=self.checker.verify_graph(g)["graph_digest"]
            require(self.checker.verify_certificate(g,values,d)["valid"],"ORIGINAL_OR_REVERSAL_REJECTED")

    def check_fixture(self,g,labels):
        names={v:"rev:"+v for v in g["vertices"]}
        r={"vertices":list(names.values()),"edges":[[names[u],names[v]] for u,v in g["edges"]]}
        self.check(g,r,names,labels)

def reject(call,marker):
    try:
        call()
    except (ValueError,PermissionError) as err:
        require(marker in str(err),"WRONG_ADVERSE "+str(err))
    else:
        raise ValueError("ADVERSE_ACCEPTED "+marker)

def literal_placement(g,log,source,holes,order):
    # Literal insertion by numeric missing positions, independently of cut updates.
    m=len(g["edges"])
    labels={v:y for v,y in zip(sorted(source,key=source.__getitem__),
                               (i for i in range(m+1) if i not in holes),strict=True)}
    labels.update(zip(order,holes,strict=True))
    weight=lambda e:abs(labels[e[0]]-labels[e[1]])
    old=[weight(e) for e in log["retained"]["edges"]]
    added=[weight(e) for e in log["removed_edges"]]
    missing=sorted(set(range(1,m+1))-set(old))
    if len(old)!=len(set(old)):
        status="DUPLICATE_RETAINED"
    elif sorted(added)!=missing:
        status="MISSING_WEIGHT_MISMATCH"
    else:
        status="LIFTABLE"
    return labels,status

def fixed(key,s,ctx,meter):
    graph,log,source=s["graph"],s["log"],s["labels"]
    if key=="oracle":
        ans=_run_admitted(ctx,"fixed",graph,meter.tick,log=log,labels=source)
        observed=[(tuple(r["cuts"]),tuple(r["order"]),r["status"])
                  for r in ans["first"]["hole_dispositions"]]
        reference=[]
        for holes in combinations(range(len(graph["vertices"])),len(log["removed"])):
            for order in permutations(sorted(log["removed"])):
                cuts=tuple(x-i for i,x in enumerate(holes))
                _,status=literal_placement(graph,log,source,holes,order)
                meter.tick("events",1024)
                reference.append((cuts,order,status))
        require(observed==reference and (ans["liftable"] is not None)==s["expect_lift"],
                "TINY_LITERAL_ORACLE_MISMATCH")
        for row in ans["first"]["hole_dispositions"]:
            if row["status"]=="LIFTABLE":
                labels,_=literal_placement(graph,log,source,[c+i for i,c in enumerate(row["cuts"])],row["order"])
                meter.check_fixture(graph,labels)
        meter.trace({"kind":"fixed_oracle","result":ans})
    else:
        c,order=gate.named_placement(s)
        ans=_run_admitted(ctx,"one_fixed",graph,meter.tick,log=log,labels=source,placement=(c,order))
        holes=[v+i for i,v in enumerate(c)]
        labels,status=literal_placement(graph,log,source,holes,order)
        meter.tick("events",4096)
        require(ans["first"]["hole_dispositions"][0]["status"]==status and
                (status=="LIFTABLE")==s["expect_lift"],"WRONG_FIXED_CONTROL")
        require(status==s.get("expected_placement",status),"WRONG_EXPLICIT_DISPOSITION")
        if status=="LIFTABLE":
            require(ans["liftable"]["lift"]["labels"]==labels,"FIXED_NAMED_INVERSE_MISMATCH")
            meter.check_fixture(graph,labels)
            if key=="split":
                wrong={**graph,"edges":[["a","x"] if e==["b","x"] else e for e in graph["edges"]]}
                d=meter.checker.verify_graph(wrong)["graph_digest"]
                require(not meter.checker.verify_certificate(wrong,labels,d)["valid"],"WRONG_INVERSE_HOST_ACCEPTED")
                names={v:"rev:"+v for v in graph["vertices"]}
                rev={"vertices":list(names.values()),"edges":[[names[u],names[v]] for u,v in graph["edges"]]}
                transported={names[v]:x for v,x in labels.items()}
                transported["rev:b"],transported["rev:c"]=transported["rev:c"],transported["rev:b"]
                digest=meter.checker.verify_graph(rev)["graph_digest"]
                require(not meter.checker.verify_certificate(rev,transported,digest)["valid"],
                        "WRONG_REVERSAL_ACCEPTED")
        meter.trace({"kind":"fixed_placement","result":ans})
    return {"status":"PASS"}

def fixture(key,ctx,out,meter):
    s=gate.fixture_specs()[key]
    if s["operation"]=="tiny_sources":
        ans=_run_admitted(ctx,"sources",s["graph"],meter.tick)
        require(ans["exhausted"] and len(ans["sources"])==s["count"],"TINY_SOURCE_COUNT")
        for labels in ans["sources"]:
            meter.check_fixture(s["graph"],labels)
        meter.trace({"kind":"tiny_sources","count":len(ans["sources"])})
        meter.begin("U")
        witness={"labels":ans["sources"][0]}
        meter.trace({"kind":"positive","level":"U","literal_both":True,"witness":witness})
        meter.end("U",{"status":"POSITIVE","witness":witness})
        return {"status":"PASS","tiny_sources":ans["sources"]}
    if s["operation"]=="fixed_map":
        return fixed(key,s,ctx,meter)
    if key=="scope":
        row=gate.registry()[0]
        def no_candidates(*_):
            raise ValueError("ADVERSE_ENTERED_CANDIDATE_TRAVERSAL")
        for actual in (row["original"],row["logs"][0]["retained"]):
            alias={v:"alias:"+v for v in actual["vertices"]}
            g={"vertices":list(alias.values()),"edges":[[alias[u],alias[v]] for u,v in actual["edges"]]}
            reject(lambda:_run_admitted(ctx,"sources",g,no_candidates),"FIXTURE_OPERAND_OR_TOPOLOGY")
        cfg={"id":"science-case-01","mode":"science","operand":"case-01","release":None,
             "freeze":ctx["configuration"]["freeze"],"limits":gate.science_limits()}
        reject(lambda:_run_admitted(ctx|{"configuration":cfg},"log",row["original"],no_candidates,
                                    log=row["logs"][0]),"NO_CURRENT_D355_ADMISSION")
        sample=[{"log_id":l["id"],"status":"ALL_NONLIFTABLE","exhausted":True,"E":False,"B":True,
                 "nonliftable":{"lift":None,"exhausted_holes":True}} for l in row["logs"]]
        require(gate.allows_u(row["logs"],sample) and not gate.allows_u(row["logs"],sample[:-1])
                and not gate.allows_u(row["logs"],[sample[0]|{"status":"INCOMPLETE"},*sample[1:]])
                and not gate.allows_u(row["logs"],[sample[0]|{"liftable":{}},*sample[1:]]),
                "CONDITIONAL_U_DENIAL_REGRESSION")
        return {"status":"PASS"}
    if key=="identity":
        reject(lambda:_run_admitted(ctx|{"plan_sha256":"0"*64},"sources",gate.fixture_specs()["edge"]["graph"],
                                    meter.tick),"WORKER_PLAN_CUSTODY")
        g=gate.fixture_specs()["three"]["graph"]
        d=meter.checker.verify_graph(g)["graph_digest"]
        for wrong in (dict(a=0,b=1,c=0),dict(a=0,b=1,c=2),dict(a=True,b=0,c=2)):
            require(not meter.checker.verify_certificate(g,wrong,d)["valid"],"WRONG_CERTIFICATE_ACCEPTED")
        return {"status":"PASS"}
    if key=="accounting":
        data=read(gate.HERE/"FIXTURES.json")["accounting"]
        payload=(data["seed"].encode()*65536)[:data["bytes"]]
        dest=out/"fixture-payload.bin"
        with dest.open("xb") as f:
            require(f.write(payload)==len(payload),"FIXTURE_WRITE")
        require(dest.read_bytes()==payload,"FIXTURE_READ")
        return {"status":"PASS","payload_bytes":len(payload)}
    if key=="ipc":
        return sharing_control(out,meter)
    if key=="memory":
        try:
            large=bytearray(256*1024*1024)
        except MemoryError:
            return {"status":"PASS","inner_process_commit_refused":True}
        del large
        raise ValueError("NATIVE_MEMORY_CONTROL_NOT_OBSERVED")
    if key in {"node-cap","interrupt","wall"}:
        (out/"exercising.json").open("xb").close()
        while True:
            meter.tick("attempts" if key=="node-cap" else "events")
            if key!="node-cap":
                time.sleep(.01)
    raise ValueError("UNDECLARED_FIXTURE")

def discovery(ctx,meter):
    r=meter.row
    graph,logs=r["original"],r["logs"]
    meter.begin("L")
    for l in logs:
        meter.begin("D",log_id=l["id"])
        progress={}
        try:
            result=_run_admitted(ctx,"log",graph,meter.tick,log=l,progress=progress)
        except Limit as error:
            prefix={"source_count":0,"first":None,"liftable":None,"nonliftable":None,"E":None,"B":None}
            result=prefix|progress|{"status":"INCOMPLETE","exhausted":False,"stop_reason":str(error),
                                    "stop_scope":error.scope}
        answer=result.get("liftable")
        if answer is not None:
            try:
                meter.check(graph,r["reversal"],r["reversal_map"],answer["lift"]["labels"])
            except Limit:
                # Preserve the raw prefix without emitting an unchecked positive.
                result={**result,"unvalidated_lift":answer,"liftable":None,"E":None,"status":"INCOMPLETE",
                        "exhausted":False,"stop_scope":"job"}
                if result["first"]==answer:
                    result["first"]=None
        item=result|{"log_id":l["id"]}
        meter.end("D",item)
        ctx["completed"].append(item)
        if item.get("stop_scope") not in {None,"D"}:
            break
    completed=ctx["completed"]
    outcome={"logs":"COMPLETE" if len(completed)==len(logs) and
                                  all(v["status"]!="INCOMPLETE" for v in completed) else "INCOMPLETE",
             "E":any(v["liftable"] is not None for v in completed),
             "B":any(v["nonliftable"] is not None for v in completed)}
    meter.end("L",{"outcomes":outcome})
    outcome=outcome|{"U":"UNVISITED"}
    if gate.allows_u(logs,completed):
        meter.begin("U")
        progress={}
        witness=None
        try:
            result=_run_admitted(ctx,"ordinary",graph,meter.tick,progress=progress)
            if result["labels"] is not None:
                meter.check(graph,r["reversal"],r["reversal_map"],result["labels"])
                candidate={"labels":result["labels"]}
                meter.trace({"kind":"positive","level":"U","literal_both":True,"witness":candidate})
                witness=candidate
            outcome["U"]=result["status"]
        except Limit as error:
            outcome["U"]="INCOMPLETE"
            progress["stop_reason"]=str(error)
        meter.end("U",{"status":outcome["U"],"witness":witness,"cursor":progress.get("cursor")})
    return {"status":"INCOMPLETE" if "INCOMPLETE" in outcome.values() else "PROVISIONAL",
            "outcomes":outcome,"unvisited_log_ids":[l["id"] for l in logs[len(completed):]]}

def main():
    require(len(sys.argv)==4,"WORKER_ARGV")
    plan,digest,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    gate.runtime_gate()
    require(out.parent==plan.parent==gate.SCRATCH and out.resolve()==out and plan.resolve()==plan
            and sha(plan)==digest and {p.name for p in out.iterdir()}=={"worker.log"},"WORKER_NAMED_PATHS")
    cfg=read(plan)
    mode=gate.validate_config(cfg)
    require(out.name==cfg["id"]==plan.stem,"WORKER_ID")
    identity={"pid":os.getpid(),"config_sha256":digest,"python":sys.executable}
    signal(out/"ready.json",identity)
    await_identity(out/"go.json",identity,time.monotonic()+15)
    ctx={"configuration":cfg,"out":str(out),"plan":str(plan),"plan_sha256":digest,"completed":[]}
    trace=out/"trace.jsonl"
    with trace.open("xb",buffering=0) as stream:
        meter=Meter(cfg,out,stream)
        try:
            result=fixture(cfg["operand"],ctx,out,meter) if mode=="fixture" else discovery(ctx,meter)
            if (out/"stop.request").is_file():
                result=result|{"status":"INCOMPLETE","native_stop":True}
        except Limit as err:
            result={"status":"INCOMPLETE","reason":str(err),"scope":err.scope,"cursor":meter.cursor}
    gate.runtime_gate()
    final=result|{"id":cfg["id"],"config_sha256":digest,"counts":meter.counts,
                  "trace_sha256":sha(trace),"trace_bytes":trace.stat().st_size}
    length=len(record(final))
    require(length+meter.written<cfg["limits"]["raw"] and 30*length+3000<=350_000,"OUTPUT_RESERVE")
    meter.counts["events"]+=30*length+3000
    save(out/"result.json",final)

if __name__=="__main__":
    main()
