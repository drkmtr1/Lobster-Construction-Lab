"""Exact worker for D353. All research candidates enter through actual ready/go."""
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))

from guard353 import (HERE, ROOT, SCRATCH, fixture_specs, registry, runtime_gate, science_limits,
                      validate_config)
from fiber import read, record, require, save, sha, signal, verifier
from ipc350 import await_identity, sharing_control
from shell353 import SearchLimit, check_labels, circular_cuts, lift, quotient, run_search

SECTION = {"Q":(10_000_000, 500_000_000,300,420),
           "R":(320_000_000,16_000_000_000,1800,2400),
           "U":(20_000_000,1_000_000_000,240,360)}

class Meter:
    """Counters checked before generation. Pending receipt space stays reserved."""
    def __init__(self, cfg, out, stream):
        self.cfg, self.out, self.stream = cfg, out, stream
        self.job = cfg["limits"]
        self.counts = dict(attempts=0, events=0)
        self.phases = {}
        self.root = (time.process_time(), time.monotonic())
        self.next_poll = 0
        self.ticks = 0
        self.written = 0
        self.cursor = None
        self.checker = verifier()

    def sample(self, scope):
        start, cpu, wall = self.phases[scope]
        return dict(attempts=self.counts["attempts"]-start["attempts"],
                    events=self.counts["events"]-start["events"],
                    worker_cpu=time.process_time()-cpu, worker_wall=time.monotonic()-wall)

    def tick(self, key, value=1):
        require(key in self.counts and type(value) is int and value>=0, "WRONG_COUNTER")
        reserve = 500_000 if key=="events" else 0
        if self.counts[key]+value > self.job[key]-reserve:
            raise SearchLimit("job",key)
        if self.cfg["mode"]=="science":
            for scope,(start,_,_) in self.phases.items():
                cap=SECTION[scope][0 if key=="attempts" else 1]
                reserve=100_000 if key=="events" else 0
                if self.counts[key]-start[key]+value>cap-reserve:
                    raise SearchLimit(scope,key)
        self.counts[key]+=value
        self.ticks+=1
        if self.ticks % 16:
            return
        now=time.monotonic()
        if now<self.next_poll:
            return
        self.next_poll=now+.02
        if (self.out/"stop.request").is_file():
            raise SearchLimit("job","native_stop")
        if now-self.root[1] >= self.job["wall"]-4 or time.process_time()-self.root[0]>=self.job["cpu"]-4:
            raise SearchLimit("job","cooperative_job_time")
        if self.cfg["mode"]=="science":
            for k in tuple(self.phases):
                sample=self.sample(k)
                if sample["worker_cpu"]>=SECTION[k][2]-3 or sample["worker_wall"]>=SECTION[k][3]-3:
                    raise SearchLimit(k,"cooperative_section_time")

    def emit(self, event):
        kind=event["kind"]
        ending=None
        scope="Q" if kind.startswith("quotient_") else event.get("stage")
        if kind in {"quotient_begin","stage_begin"}:
            self.phases[scope]=(self.counts.copy(), time.process_time(),time.monotonic())
            self.cursor={k:v for k,v in event.items() if k in ("kind","stage","shell_id")}
        elif kind in {"quotient_end","stage_end"}:
            ending=self.sample(scope)
            self.phases.pop(scope)
            event=event|{"measurement":ending}
        if kind=="positive":
            if self.cfg["mode"]=="science":
                row=next(x for x in registry() if x["id"]==self.cfg["operand"])
                graph=row["original"]
                reverse=row["reversal"]
                transported={row["reversal_map"][v]:x for v,x in event["witness"]["labels"].items()}
            else:
                graph=fixture_specs()[self.cfg["operand"]]["graph"]
                reverse={"vertices":["rev:"+v for v in graph["vertices"]],
                         "edges":[["rev:"+u,"rev:"+v] for u,v in graph["edges"]]}
                transported={"rev:"+v:x for v,x in event["witness"]["labels"].items()}
            self.tick("events",5000*(len(graph["vertices"])+len(graph["edges"])))
            for g,labels in ((graph,event["witness"]["labels"]),(reverse,transported)):
                binding=self.checker.verify_graph(g)["graph_digest"]
                require(self.checker.verify_certificate(g,labels,binding)["valid"], "LITERAL_CHECKER_REJECTED")
            event=event|{"literal_both":True}
        data=record(event)
        charge=24*len(data)+150
        administrative=kind in {"stage_end","quotient_end"}
        if self.written+len(data)>self.job["raw"]-256*1024:
            raise SearchLimit("job","trace_bytes")
        if administrative:
            require(self.counts["events"]+charge<=self.job["events"]-250_000,"RECEIPT_EVENT_HEADROOM")
            self.counts["events"]+=charge
        else:
            self.tick("events",charge)
        require(self.stream.write(data)==len(data),"SHORT_TRACE_WRITE")
        self.written+=len(data)

def rejected(f, reason):
    try:
        f()
    except (ValueError, PermissionError) as err:
        require(reason in str(err), "WRONG_REJECTION "+str(err))
        return
    raise ValueError("ADVERSE_ACCEPTED "+reason)

def hand_controls(meter):
    specs=read(HERE/"FIXTURES.json")["hand"]
    for pattern, row in specs.items():
        graph={k:row[k] for k in ("vertices","edges")}
        m=len(graph["edges"])
        shell_map=(pattern,{v:row["labels"][v] for pair in row["shell"] for v in pair})
        require(sorted(abs(row["labels"][u]-row["labels"][v]) for u,v in row["shell"])==
                [m-2,m-1,m],"WRONG_FIXED_TOP_THREE")
        rejected(lambda: lift(graph,("omitted",shell_map[1]),row["ranks"],meter.tick),"unregistered shell")
        q=quotient(graph,row["shell"],meter.tick)
        ranks={q["root"]:0,**row["ranks"]}
        cuts=circular_cuts(q["vertices"],q["edges"],ranks,meter.tick)
        require(list(cuts)==row["cuts"], "WRONG_ADMISSIBLE_CUTS "+pattern)
        direct=[]
        for t in range(len(q["vertices"])):
            h={v:(x-t)%len(q["vertices"]) for v,x in ranks.items()}
            weights=sorted(abs(h[u]-h[v]) for u,v in q["edges"])
            if weights==list(range(1,len(q["vertices"]))):
                direct.append(t)
        require(direct==row["cuts"],"HAND_CIRCULAR_COMPARISON")
        require(lift(graph,shell_map,row["ranks"],meter.tick)==row["labels"],"WRONG_LITERAL_LIFT")
        require(check_labels(graph,{v:m-x for v,x in row["labels"].items()},meter.tick),"BAD_COMPLEMENT")
        if pattern=="B":
            wrong=dict(shell_map[1]); wrong["b"],wrong["d"]=wrong["d"],wrong["b"]
            rejected(lambda: lift(graph,("B",wrong),row["ranks"],meter.tick),"shell")
            a,b=row["ranks"]
            require(lift(graph,shell_map,{a:row["ranks"][b],b:row["ranks"][a]},meter.tick) is None,
                    "WRONG_BOUNDARY_RANKS_ACCEPTED")
        meter.emit({"kind":"hand_check","pattern":pattern,"cuts":direct})
    q={"vertices":list("abcd"),"edges":[["a","b"],["b","c"],["c","d"]]}
    require(not circular_cuts(q["vertices"],q["edges"],dict(zip(q["vertices"],range(4))),meter.tick),
            "BAD_CLASS_MULTIPLICITY")
    return {"status":"PASS"}

def fixtures(key, context, out, meter):
    spec=fixture_specs()[key]
    if spec["operation"]=="tiny_search":
        if key=="three":
            row=registry()[1]
            for g in (row["original"],row["shells"][0]["quotient"]):
                alias={v:"alias:"+v for v in g["vertices"]}
                renamed={"vertices":list(alias.values()),"edges":[[alias[u],alias[v]] for u,v in g["edges"]]}
                def forbidden(*args):
                    raise RuntimeError("CANDIDATE_ENTERED_ON_FORBIDDEN_TOPOLOGY")
                rejected(lambda:run_search(renamed,context,forbidden,forbidden),"FIXTURE_OPERAND_OR_TOPOLOGY")
        outcomes=run_search(spec["graph"],context,meter.tick,meter.emit)
        require(outcomes["U"]["status"]=="POSITIVE","TINY_ORDINARY_SOLVER")
        return {"status":"PASS","outcomes":outcomes}
    if key=="shell-maps":
        return hand_controls(meter)
    if key=="wrong-witness":
        g={"vertices":["a","b","c"],"edges":[["a","b"],["b","c"]]}
        d=meter.checker.verify_graph(g)["graph_digest"]
        for bad in (dict(a=0,b=1,c=0),dict(a=0,b=1,c=2),dict(a=True,b=0,c=2)):
            require(not check_labels(g,bad,meter.tick),"WRONG_LABEL_ACCEPTED")
            require(not meter.checker.verify_certificate(g,bad,d)["valid"],"ORIGINAL_BAD_CERT")
        return {"status":"PASS"}
    if key=="scope":
        q=registry()[1]["shells"][0]["quotient"]
        aliases={v:"other:"+v for v in q["vertices"]}
        renamed={"vertices":list(aliases.values()),"edges":[[aliases[u],aliases[v]] for u,v in q["edges"]]}
        def forbidden(*args):
            raise RuntimeError("PRE-ADMISSION LOOP OR RECORD")
        rejected(lambda:run_search(renamed,context,forbidden,forbidden),"FIXTURE_OPERAND_OR_TOPOLOGY")
        rejected(lambda:run_search(renamed,None,forbidden,forbidden),"NO_WORKER_ADMISSION_CONTEXT")
        scientific={"id":"science-case-02","mode":"science","operand":"case-02","release":None,
                    "freeze":context["configuration"]["freeze"],"limits":science_limits()}
        rejected(lambda:run_search(registry()[1]["original"],context|{"configuration":scientific},
                                   forbidden,forbidden),"NO_CURRENT_D353_ADMISSION")
        return {"status":"PASS"}
    if key=="identity":
        g=fixture_specs()["edge"]["graph"]
        rejected(lambda:run_search(g,context|{"plan_sha256":"0"*64},meter.tick,meter.emit), "WORKER_PLAN_CUSTODY")
        return {"status":"PASS"}
    if key=="ipc":
        return sharing_control(out,meter)
    if key=="memory":
        try:
            large=bytearray(256*1024*1024)
        except MemoryError:
            return {"status":"PASS","inner_process_commit_refused":True}
        del large
        raise ValueError("NATIVE_MEMORY_CAP_NOT_OBSERVED")
    if key in {"node-cap","wall","interrupt"}:
        (out/"exercising.json").open("xb").close()
        while True:
            meter.tick("attempts" if key=="node-cap" else "events")
            if key!="node-cap":
                time.sleep(.01)
    raise ValueError("UNKNOWN_FIXED_FIXTURE")

def main():
    require(len(sys.argv)==4,"WRONG_WORKER_ARGV")
    plan,digest,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    runtime_gate()
    require(out.parent==plan.parent==SCRATCH and out.resolve()==out and plan.resolve()==plan
            and sha(plan)==digest and {p.name for p in out.iterdir()}=={"worker.log"},"WORKER_OPERAND_BINDING")
    cfg=read(plan)
    mode=validate_config(cfg)
    require(out.name==cfg["id"] and plan.stem==cfg["id"],"WORKER_ID_BINDING")
    identity={"pid":os.getpid(),"config_sha256":digest,"python":sys.executable}
    signal(out/"ready.json",identity)
    await_identity(out/"go.json",identity,time.monotonic()+15)
    context={"configuration":cfg,"out":str(out),"plan":str(plan),"plan_sha256":digest}
    trace=out/"trace.jsonl"
    with trace.open("xb",buffering=0) as stream:
        m=Meter(cfg,out,stream)
        try:
            if mode=="fixture":
                result=fixtures(cfg["operand"],context,out,m)
            else:
                row=next(x for x in registry() if x["id"]==cfg["operand"])
                outcomes=run_search(row["original"],context,m.tick,m.emit)
                result={"status":"INCOMPLETE" if any(x["status"]=="INCOMPLETE" for x in outcomes.values())
                        else "PROVISIONAL","outcomes":outcomes}
            if (out/"stop.request").is_file():
                result=result|{"status":"INCOMPLETE","native_stop":True}
        except SearchLimit as error:
            result={"status":"INCOMPLETE","reason":str(error),"cursor":m.cursor,"scope":error.scope}
    runtime_gate()
    final=result|{"id":cfg["id"],"config_sha256":digest,"counts":m.counts,
                  "trace_bytes":trace.stat().st_size,"trace_sha256":sha(trace)}
    size=len(record(final))
    require(size+m.written<cfg["limits"]["raw"] and 24*size+2000<250_000,"TERMINAL_OUTPUT_HEADROOM")
    m.counts["events"]+=24*size+2000
    save(out/"result.json",final)

if __name__=="__main__":
    main()
