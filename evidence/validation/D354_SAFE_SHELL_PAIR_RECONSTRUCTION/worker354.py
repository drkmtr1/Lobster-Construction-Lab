"""D354 scientific and fixed support worker. Physical Job launch lives in driver."""
from itertools import product
from pathlib import Path
import os
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from guard354 import (HERE,SCRATCH,fixture_specs,registry,runtime_gate,science_limits,validate_config)
from fiber import read,record,require,save,sha,signal,verifier
from ipc350 import await_identity,sharing_control
from pair354 import safe_ports,solve
from shell354 import SearchLimit,run_search
from shell353 import circular_cuts

SECTION={"Q":(10_000_000,4_000_000_000,600,840),
         "R":(320_000_000,128_000_000_000,4800,6720),
         "U":(20_000_000,1_000_000_000,300,420)}

class Meter:
    def __init__(self,cfg,out,stream):
        self.cfg,self.out,self.stream=cfg,out,stream
        self.limit=cfg["limits"]
        self.counts=dict(attempts=0,events=0)
        self.phase={}
        self.used_q={}
        self.shell=None
        self.root=(time.process_time(),time.monotonic())
        self.next_poll=0
        self.ticks=0
        self.written=0
        self.cursor=None
        self.checker=verifier()
        self.science=cfg["mode"]=="science"
        self.row=(next(z for z in registry() if z["id"]==cfg["operand"]) if self.science else None)

    def measured(self,k):
        start,c,w=self.phase[k]
        return {"attempts":self.counts["attempts"]-start["attempts"],
                "events":self.counts["events"]-start["events"],
                "worker_cpu":time.process_time()-c,"worker_wall":time.monotonic()-w}

    def tick(self,key,value=1):
        require(key in self.counts and type(value) is int and value>=0,"INVALID_COUNTER")
        reserve=750_000 if key=="events" else 0
        if self.counts[key]+value>self.limit[key]-reserve:
            raise SearchLimit("job",key)
        if self.science:
            for k,(start,_,_) in self.phase.items():
                previous=self.used_q.get(self.shell,{}).get(key,0) if k=="Q" else 0
                cap=SECTION[k][0 if key=="attempts" else 1]
                if previous+self.counts[key]-start[key]+value>cap-(150_000 if key=="events" else 0):
                    raise SearchLimit(k,key)
        self.counts[key]+=value
        self.ticks+=1
        if self.ticks%16:
            return
        now=time.monotonic()
        if now<self.next_poll:
            return
        self.next_poll=now+.02
        if (self.out/"stop.request").is_file():
            raise SearchLimit("job","native_stop")
        if now-self.root[1]>=self.limit["wall"]-6 or time.process_time()-self.root[0]>=self.limit["cpu"]-6:
            raise SearchLimit("job","local_job_time")
        if self.science:
            for k in self.phase:
                sample=self.measured(k)
                prev=self.used_q.get(self.shell,{}) if k=="Q" else {}
                if (prev.get("worker_cpu",0)+sample["worker_cpu"]>=SECTION[k][2]-4 or
                    prev.get("worker_wall",0)+sample["worker_wall"]>=SECTION[k][3]-4):
                    raise SearchLimit(k,"local_section_time")

    def verify(self,labels):
        if self.science:
            g=self.row["original"]
            r=self.row["reversal"]
            reverse={self.row["reversal_map"][v]:x for v,x in labels.items()}
        else:
            g=fixture_specs()[self.cfg["operand"]]["graph"]
            r={"vertices":["rev:"+v for v in g["vertices"]],
               "edges":[["rev:"+u,"rev:"+v] for u,v in g["edges"]]}
            reverse={"rev:"+v:x for v,x in labels.items()}
        self.tick("events",5000*(len(g["vertices"])+len(g["edges"])))
        for graph,values in ((g,labels),(r,reverse)):
            d=self.checker.verify_graph(graph)["graph_digest"]
            require(self.checker.verify_certificate(graph,values,d)["valid"],"ORIGINAL_OR_REVERSAL_REJECTED")

    def emit(self,row):
        kind=row["kind"]
        scope="Q" if kind.startswith("quotient_") else row.get("stage")
        final=kind in {"quotient_end","stage_end"}
        if kind in {"stage_begin","quotient_begin"}:
            self.phase[scope]=(self.counts.copy(),time.process_time(),time.monotonic())
            if scope=="Q":
                self.shell=row["shell_id"]
            self.cursor={k:v for k,v in row.items() if k in {"kind","phase","stage","shell_id","cursor"}}
        elif final:
            m=self.measured(scope)
            # Charge terminal serialization to every active scope, including this scope.
            # Extra headroom covers expansion of the measurement it is charging.
            terminal_charge=30*len(record(row|{"measurement":m}))+1000
            require(self.counts["events"]+terminal_charge<=self.limit["events"]-350_000,
                    "TERMINAL_EVENT_RESERVE")
            if self.science:
                for k,(start,_,_) in self.phase.items():
                    earlier=self.used_q.get(self.shell,{}).get("events",0) if k=="Q" else 0
                    require(earlier+self.counts["events"]-start["events"]+terminal_charge<=SECTION[k][1],
                            "SECTION_CLOSING_EVENT_RESERVE")
            self.counts["events"]+=terminal_charge
            m["events"]+=terminal_charge
            self.phase.pop(scope)
            if scope=="Q":
                old=self.used_q.get(self.shell,{})
                self.used_q[self.shell]={x:m[x]+old.get(x,0) for x in m}
                self.shell=None
            row=row|{"measurement":m}
        if kind=="log_result":
            for result in row["outcomes"].values():
                if result["labels"] is not None:
                    self.verify(result["labels"])
            row=row|{"literal_checked":True}
        elif kind=="positive":
            self.verify(row["witness"]["labels"])
            row=row|{"literal_both":True}
        raw=record(row)
        charge=30*len(raw)+250
        if self.written+len(raw)>self.limit["raw"]-512*1024:
            raise SearchLimit("job","raw_prefix")
        if final:
            require(charge<=terminal_charge,"CLOSING_SERIALIZATION_CHARGE")
        else:
            self.tick("events",charge)
        require(self.stream.write(raw)==len(raw),"SHORT_TRACE")
        self.written+=len(raw)


def reject(call,text):
    try:
        call()
    except (ValueError,PermissionError) as err:
        require(text in str(err),"UNEXPECTED_REJECTION "+str(err))
    else:
        raise ValueError("ADVERSE_ACCEPTED "+text)


def literal_oracle(row):
    """Exhaust only predeclared tiny reflection masks, using literal original edges."""
    original,quotient,modes,g=(row[k] for k in ("original","quotient","shell_map","ranks"))
    q=root_n=len(quotient["vertices"])-1
    N=root_n+1
    root=quotient["root"]
    names=[x for x in quotient["vertices"] if x!=root]
    partners={x:next(y for y in names if g[y]==N-g[x]) for x in names}
    links={x:set() for x in names}
    for u,v in quotient["edges"]:
        if root not in (u,v):
            links[u].add(v)
            links[v].add(u)
    components=[]
    remaining=set(names)
    while remaining:
        w=min(remaining)
        active={w}
        pending=[w]
        for u in pending:
            for v in links[u]:
                if v not in active:
                    pending.append(v)
                    active.add(v)
        remaining-=active
        components.append(active)
    pairs=[{u,v} for u,v in partners.items() if g[u]<g[v]]
    found=[]
    for groups in ([],components,pairs):
        ok=False
        for bits in product((0,1),repeat=len(groups)):
            chosen=set().union(*(c for c,flip in zip(groups,bits,strict=True) if flip))
            values=modes[1]|{u:(N-g[u] if u in chosen else g[u])+int(modes[0]=="B") for u in names}
            literal=[abs(values[a]-values[b]) for a,b in original["edges"]]
            if (len(values)==len(original["vertices"]) and set(values.values())==set(range(q+4)) and
                sorted(literal)==list(range(1,q+4))):
                ok=True
        found.append(ok)
    return found

def fixed(key,meter):
    data=read(HERE/"FIXTURES.json")["hand"]
    for name,row in data.items():
        o,q,l,g=(row[k] for k in ("original","quotient","shell_map","ranks"))
        qn=len(q["vertices"])
        require(qn<=5 and len(o["vertices"])<=8,"UNBOUND_TINY_HAND_OPERAND")
        cuts=circular_cuts(q["vertices"],q["edges"],g,meter.tick)
        require(bool(cuts),"FIXED_OPERAND_NOT_CIRCULAR")
        result=solve(o,q,l,g,meter.tick)
        actual=[result[k]["labels"] is not None for k in ("R_s","C","P")]
        require(actual==row["expected"],"WRONG_FIXED_DISPOSITION "+name+repr(actual))
        if key=="oracle":
            meter.tick("events",10_000)
            require(literal_oracle(row)==actual,"INDEPENDENT_ORACLE_DISAGREEMENT")
        if name=="C_only_identity_failure":
            manual={"r":0,"x1":4,"x2":1,"y1":2,"y2":3}
            require(not circular_cuts(q["vertices"],q["edges"],manual,meter.tick),"D353_CUT_ADVERSE")
            labels=l[1]|{v:x+1 for v,x in manual.items() if v!="r"}
            require(sorted(abs(labels[u]-labels[v]) for u,v in o["edges"])==list(range(1,8)),
                    "D354_HAND_C_OUTPUT")
        if name=="midpoint_forced_neutral":
            wrong=q|{"attachments":[["s0","x"]]}
            try:
                safe_ports(o,wrong,l,meter.tick)
            except ValueError:
                pass
            else:
                raise ValueError("WRONG_INVERSE_HOST_ACCEPTED")
        for k in ("R_s","C","P"):
            labels=result[k]["labels"]
            if labels is None:
                continue
            d=meter.checker.verify_graph(o)["graph_digest"]
            require(meter.checker.verify_certificate(o,labels,d)["valid"],"HAND_LITERAL_REJECTED")
            aliases={v:"rev:"+v for v in o["vertices"]}
            rev={"vertices":list(aliases.values()),"edges":[[aliases[u],aliases[v]] for u,v in o["edges"]]}
            rev_d=meter.checker.verify_graph(rev)["graph_digest"]
            require(meter.checker.verify_certificate(rev,{aliases[v]:x for v,x in labels.items()},rev_d)["valid"],
                    "HAND_REVERSAL_REJECTED")
        meter.emit({"kind":"fixed_orbit","name":name,"source_cuts":list(cuts),"levels":actual,
                    "certificates":{k:v["certificate"] for k,v in result.items()}})
    return {"status":"PASS"}

def fixtures(key,context,out,meter):
    spec=fixture_specs()[key]
    if spec["operation"]=="tiny_search":
        if key=="three":
            row=registry()[0]
            for base in (row["original"],row["shells"][0]["quotient"]):
                alias={v:"alias:"+v for v in base["vertices"]}
                changed={"vertices":list(alias.values()),"edges":[[alias[u],alias[v]] for u,v in base["edges"]]}
                def blocked(*_): raise RuntimeError("Candidate transitioned on a rejection-only shape")
                reject(lambda:run_search(changed,context,blocked,blocked),"FIXTURE_OPERAND_OR_TOPOLOGY")
        answer=run_search(spec["graph"],context,meter.tick,meter.emit)
        require(answer["U"]=="POSITIVE","MISSING_TINY_LITERAL")
        return {"status":"PASS","outcomes":answer}
    if key in {"hand","oracle"}:
        return fixed(key,meter)
    if key=="scope":
        row=registry()[0]
        def blocked(*_): raise RuntimeError("Traversal entered without a scientific receipt")
        cfg={"id":"science-case-01","mode":"science","operand":"case-01","release":None,
             "freeze":context["configuration"]["freeze"],"limits":science_limits()}
        reject(lambda:run_search(row["original"],context|{"configuration":cfg},blocked,blocked),
               "NO_CURRENT_D354_ADMISSION")
        reject(lambda:run_search(row["shells"][0]["quotient"],None,blocked,blocked),"NO_WORKER_ADMISSION_CONTEXT")
        return {"status":"PASS"}
    if key=="identity":
        reject(lambda:run_search(fixture_specs()["edge"]["graph"],context|{"plan_sha256":"0"*64},
                                 meter.tick,meter.emit),"WORKER_PLAN_CUSTODY")
        g=fixture_specs()["three"]["graph"]
        d=meter.checker.verify_graph(g)["graph_digest"]
        for wrong in (dict(a=0,b=1,c=0),dict(a=0,b=1,c=2),dict(a=True,b=0,c=2)):
            require(not meter.checker.verify_certificate(g,wrong,d)["valid"],"WRONG_CERTIFICATE_ACCEPTED")
        return {"status":"PASS"}
    if key=="accounting":
        fixed_data=read(HERE/"FIXTURES.json")["accounting"]
        expected=(fixed_data["seed"].encode()*65536)[:fixed_data["bytes"]]
        path=out/"fixture-payload.bin"
        with path.open("xb") as handle:
            require(handle.write(expected)==len(expected),"FIXTURE_WRITE")
        require(path.read_bytes()==expected,"FIXTURE_READ")
        return {"status":"PASS","payload_bytes":len(expected)}
    if key=="ipc":
        return sharing_control(out,meter)
    if key=="memory":
        try:
            high=bytearray(256*1024*1024)
        except MemoryError:
            return {"status":"PASS","inner_process_commit_refused":True}
        del high
        raise ValueError("NATIVE_MEMORY_CONTROL_NOT_OBSERVED")
    if key in ("node-cap","interrupt","wall"):
        (out/"exercising.json").open("xb").close()
        while True:
            meter.tick("attempts" if key=="node-cap" else "events")
            if key!="node-cap":
                time.sleep(.01)
    raise ValueError("UNDECLARED_FIXTURE")

def main():
    require(len(sys.argv)==4,"WORKER_ARGV")
    plan,digest,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    runtime_gate()
    require(out.parent==plan.parent==SCRATCH and out.resolve()==out and plan.resolve()==plan
            and sha(plan)==digest and {p.name for p in out.iterdir()}=={"worker.log"},"WORKER_NAMED_PATHS")
    cfg=read(plan)
    mode=validate_config(cfg)
    require(out.name==cfg["id"]==plan.stem,"WORKER_ID")
    identity={"pid":os.getpid(),"config_sha256":digest,"python":sys.executable}
    signal(out/"ready.json",identity)
    await_identity(out/"go.json",identity,time.monotonic()+15)
    ctx={"configuration":cfg,"out":str(out),"plan":str(plan),"plan_sha256":digest}
    trace=out/"trace.jsonl"
    with trace.open("xb",buffering=0) as stream:
        meter=Meter(cfg,out,stream)
        try:
            if mode=="fixture":
                result=fixtures(cfg["operand"],ctx,out,meter)
            else:
                answers=run_search(meter.row["original"],ctx,meter.tick,meter.emit)
                result={"status":"INCOMPLETE" if "INCOMPLETE" in answers.values() else "PROVISIONAL",
                        "outcomes":answers}
            if (out/"stop.request").is_file():
                result=result|{"status":"INCOMPLETE","native_stop":True}
        except SearchLimit as e:
            result={"status":"INCOMPLETE","reason":str(e),"scope":e.scope,"cursor":meter.cursor}
    runtime_gate()
    final=result|{"id":cfg["id"],"config_sha256":digest,"counts":meter.counts,
                  "trace_sha256":sha(trace),"trace_bytes":trace.stat().st_size}
    length=len(record(final))
    require(length+meter.written<cfg["limits"]["raw"] and 30*length+3000<=350_000,"OUTPUT_RESERVE")
    meter.counts["events"]+=30*length+3000
    save(out/"result.json",final)

if __name__=="__main__":
    main()
