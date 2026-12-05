"""Admitted D358 worker: fixed controls or one frozen named original."""
from pathlib import Path
import os
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import guard358 as gate
from coef357 import build_terms,parity_coefficient
from pool357 import count_pools
from fe358 import certify,extremal
from fiber import read,record,require,save,sha,signal,verifier
from ipc350 import await_identity,sharing_control

class Limit(RuntimeError):
    pass

def summary_new():
    return dict(rows=0,R=0,X=0,I=0,F=0,parity_trials=0,first_fe=None,first_odd=None)

class Meter:
    def __init__(self,cfg,out,stream):
        self.cfg,self.out,self.stream=cfg,out,stream
        self.limits=cfg["limits"]
        self.counts={"attempts":0,"events":0}
        self.start=(time.process_time(),time.monotonic())
        self.ticks=self.written=0
        self.poll=0.0
        self.science=cfg["mode"]=="science"
        self.audit_reserve=(1<<22) if self.science else 0
        self.summary=summary_new()
        self.cursor={"next_i":1,"h":None}
        self.peak=0
        self.checker=verifier()

    def tick(self,k,n=1):
        require(k in self.counts and type(n) is int and n>=0,"BAD_METER")
        reserve=self.audit_reserve+350_000 if k=="events" else 0
        if self.counts[k]+n>self.limits[k]-reserve:
            raise Limit(k)
        self.counts[k]+=n
        self.ticks+=1
        if self.ticks%32:
            return
        now=time.monotonic()
        if now<self.poll:
            return
        self.poll=now+.015
        if (self.out/"stop.request").is_file():
            raise Limit("native_stop")
        if now-self.start[1]>=self.limits["wall"]-60 or time.process_time()-self.start[0]>=self.limits["cpu"]-36:
            if self.science:
                raise Limit("local_science_time")

    def emit(self,row):
        raw=record(row)
        require(not self.science or len(raw)<=96,"D358_CORE_ROW_LIMIT")
        if self.written+len(raw)>self.limits["raw"]-2**19:
            raise Limit("raw_prefix")
        charge=30*len(raw)+450
        check=0
        if self.science:
            check=48*len(raw)+2304
            if row["f"]=="F" or row["p"]==1:
                check+=800*self.graph_units
            if self.counts["events"]+charge+self.audit_reserve+check>self.limits["events"]-350_000:
                raise Limit("combined_events")
        self.tick("events",charge)
        require(self.stream.write(raw)==len(raw),"SHORT_TRACE")
        self.written+=len(raw)
        self.audit_reserve+=check

    def check(self,row,labels):
        for g,v in ((row["original"],labels),
                    (row["reversal"],{row["reversal_map"][k]:x for k,x in labels.items()})):
            self.tick("events",1800+1700*(len(g["vertices"])+len(g["edges"])))
            d=self.checker.verify_graph(g)["graph_digest"]
            require(self.checker.verify_certificate(g,v,d)["valid"],"ORIGINAL_OR_REVERSAL_REJECTED")

def core_weights(values,indices):
    return [abs(values[u]-values[v]) for u,v in indices]

def reconstruct(known,rows,word,pools):
    used=[0]*len(pools)
    labels=dict(known)
    for x,u in zip(rows,word,strict=True):
        labels[pools[u][used[u]]]=x
        used[u]+=1
    require(used==list(map(len,pools)),"BAD_NAMED_QUOTAS")
    return labels

def search(ctx,row,meter):
    gate.admit(ctx,"core-traversal",row)
    core=row["core"]
    host_indices=[core.index(x) for x in row["hosts"]]
    indices=[(core.index(u),core.index(v)) for u,v in row["core_edges"]]
    size=row["order"]
    meter.graph_units=size+len(row["original"]["edges"])
    meter.tick("events",200+70*size*size)
    state=[]
    def visit(unused):
        meter.tick("events",16)
        if len(state)==len(core):
            values=list(state)
            i=meter.summary["rows"]+1
            meter.cursor={"next_i":i,"h":values}
            meter.tick("attempts")
            meter.tick("events",44+28*len(indices))
            ws=core_weights(values,indices)
            item=dict(i=i,h=values,f="R",p=None,n=None,w=None)
            if len(set(ws))==len(ws):
                meter.tick("events",80+35*size)
                labels=sorted(set(range(size))-set(values))
                differences=sorted(set(range(1,size))-set(ws))
                hosts=[values[j] for j in host_indices]
                quotas=row["quotas"]
                status,word=certify(labels,differences,hosts,quotas,meter.tick)
                item["f"]=status
                if status!="F" and meter.summary["first_odd"] is None:
                    terms=build_terms(labels,differences,hosts,meter.tick)
                    parity,peak=parity_coefficient(terms,quotas,meter.tick)
                    meter.peak=max(meter.peak,peak)
                    item["p"]=parity
                if status=="F" or item["p"]==1:
                    count,literal_word=count_pools(labels,differences,hosts,quotas,meter.tick)
                    agree=(count==1 and word==literal_word if status=="F" else status=="I" and count%2==1)
                    if not agree:
                        obj={"core":values,"ordinal":i,"fe":status,"fe_word":word,
                             "parity":item["p"],"integer_count":count,"integer_word":literal_word}
                        meter.tick("events",30*len(record(obj))+1000)
                        save(meter.out/"CERTIFICATE_MISMATCH.json",obj)
                        raise ValueError("D358_CANDIDATE_COUNT_MISMATCH")
                    item.update(n=count,w=list(literal_word))
                    meter.tick("events",60+33*len(labels))
                    named=reconstruct(zip(core,values),labels,literal_word,row["pools"])
                    meter.check(row,named)
            meter.emit(item)
            meter.summary["rows"]+=1
            meter.summary[item["f"]]+=1
            meter.summary["parity_trials"]+=item["p"] is not None
            if item["p"]==1:
                meter.summary["first_odd"]=item
            if item["f"]=="F":
                meter.summary["first_fe"]=item
            meter.cursor={"next_i":i+1,"h":None}
            return item["f"]=="F"
        choices=unused
        while choices:
            meter.tick("events",36)
            meter.tick("attempts")
            bit=choices&-choices
            choices^=bit
            state.append(bit.bit_length()-1)
            found=visit(unused^bit)
            state.pop()
            if found:
                return True
        return False
    found=visit((1<<size)-1)
    require(found or meter.summary["rows"]==row["placements"],"D358_UNSEALED_COMPLETE_ORIGINAL")
    outcome=("FE_POSITIVE" if found else "ODD_WITHOUT_FE" if meter.summary["first_odd"] is not None
             else "NO_FE_OR_ODD")
    return {"status":"PROVISIONAL","outcome":outcome,"summary":meter.summary,
            "cursor":None,"peak_dp_keys":meter.peak}

def reject(call,marker):
    try: call()
    except (ValueError,PermissionError) as e:
        require(marker in str(e),"WRONG_ADVERSE "+str(e))
    else: raise ValueError("ADVERSE_ACCEPTED "+marker)

def fixture_target(g):
    names={v:"rev:"+v for v in g["vertices"]}
    rev={"vertices":list(names.values()),"edges":[[names[u],names[v]] for u,v in g["edges"]]}
    return {"original":g,"reversal":rev,"reversal_map":names}

def fixed_map(s,meter):
    g=s["graph"]
    labels=s["h"]
    pots=s["pools"]
    edges=[e for e in g["edges"] if all(v in labels for v in e)]
    rows=sorted(set(range(len(g["vertices"])))-set(labels.values()))
    ds=sorted(set(range(1,len(g["vertices"])))-{abs(labels[u]-labels[v]) for u,v in edges})
    hosts=[labels[v] for v in s["hosts"]]
    quotas=list(map(len,pots))
    p,peak=parity_coefficient(build_terms(rows,ds,hosts,meter.tick),quotas,meter.tick)
    n,w=count_pools(rows,ds,hosts,quotas,meter.tick)
    require([n,p]==s["np"],"D358_FIXED_COUNT_PARITY")
    f,fe_word=certify(rows,ds,hosts,quotas,meter.tick)
    require(f==s["fe"] and (f!="F" or (n==1 and fe_word==w)),"D358_FIXED_FE_COUNT")
    if n:
        labels=reconstruct(labels,rows,w,pots)
        t=fixture_target(g)
        meter.check(t,labels)
        if s.get("adverse",False):
            wrong=labels.copy()
            wrong["a"],wrong["d"]=labels["d"],labels["a"]
            gd=meter.checker.verify_graph(g)["graph_digest"]
            require(not meter.checker.verify_certificate(g,wrong,gd)["valid"],"WRONG_POOL_ACCEPTED")
            rev={t["reversal_map"][v]:x for v,x in labels.items()}
            rev["rev:b"],rev["rev:c"]=rev["rev:c"],rev["rev:b"]
            gd=meter.checker.verify_graph(t["reversal"])["graph_digest"]
            require(not meter.checker.verify_certificate(t["reversal"],rev,gd)["valid"],"WRONG_REVERSAL_ACCEPTED")
    meter.emit({"kind":"fixed-count","f":f,"n":n,"p":p,"word":w,"peak":peak})
    return {"status":"PASS"}

def fixture(ctx,key,s,out,meter):
    op=s["operation"]
    gate.admit(ctx,op,s)
    if op=="literal":
        meter.check(fixture_target(s["graph"]),s["labels"])
        meter.emit({"kind":"literal","labels":s["labels"]})
    elif op=="fixed_map":
        return fixed_map(s,meter)
    elif op=="fe_operands":
        f,word=certify(s["rows"],s["differences"],s["hosts"],s["quotas"],meter.tick)
        require(f==s["fe"] and word is None,"D358_FE_RESOURCE_CONTROL")
        reject(lambda:certify([True],[1],[0],[1],meter.tick),"D358_INVALID_RESOURCE_OPERAND")
        meter.emit({"kind":"fixed-fe-operands","f":f})
    elif op=="moment":
        for control in s["controls"]:
            f,word=extremal(control["labels"],control["differences"],control["slots"],control["hosts"],meter.tick)
            expected=control["word"]
            require(f==control["fe"] and (list(word) if word is not None else None)==expected,
                    "D358_MOMENT_CONTROL")
        meter.emit({"kind":"fixed-moments","controls":len(s["controls"])})
    elif op=="matrix":
        p,peak=parity_coefficient(s["terms"],s["quotas"],meter.tick)
        require(p==s["parity"],"D358_SYNTHETIC_PARITY")
        meter.emit({"kind":"fixed-matrix","p":p,"peak":peak})
    elif op=="malformed":
        reject(lambda:parity_coefficient(s["terms"],s["quotas"],meter.tick),"D357_MALFORMED_COEFFICIENT")
    elif op=="duplicate":
        weights=core_weights(s["h"],s["edges"])
        require(len(set(weights))<len(weights),"D358_DUPLICATE_CONTROL")
        meter.emit({"kind":"duplicate-core","weights":weights})
    elif key=="scope":
        row=gate.registry()[0]
        newnames={v:"alias:"+v for v in row["original"]["vertices"]}
        changed={"vertices":list(newnames.values()),
                 "edges":[[newnames[u],newnames[v]] for u,v in row["original"]["edges"]]}
        reject(lambda:gate.admit(ctx,"core-traversal",changed),"FIXTURE_OPERAND_OR_TOPOLOGY")
        cfg={"id":"science-case-01","mode":"science","operand":"case-01","release":None,
             "freeze":ctx["configuration"]["freeze"],"limits":gate.science_limits()}
        reject(lambda:gate.admit(ctx|{"configuration":cfg},"core-traversal",row),"NO_CURRENT_D358_ADMISSION")
    elif key=="identity":
        reject(lambda:gate.admit(ctx|{"plan_sha256":"0"*64},op,s),"WORKER_PLAN_CUSTODY")
        f=gate.fixture_specs()["three"]["graph"]
        d=meter.checker.verify_graph(f)["graph_digest"]
        for bad in (dict(a=0,b=1,c=0),dict(a=0,b=1,c=2),dict(a=True,b=0,c=2)):
            require(not meter.checker.verify_certificate(f,bad,d)["valid"],"WRONG_CERTIFICATE_ACCEPTED")
    elif key=="accounting":
        p=read(gate.HERE/"FIXTURES.json")["accounting"]
        data=(p["seed"].encode()*65536)[:p["bytes"]]
        dest=out/"fixture-payload.bin"
        with dest.open("xb") as fh:
            require(fh.write(data)==len(data),"FIXTURE_WRITE")
        require(dest.read_bytes()==data,"FIXTURE_READ")
        return {"status":"PASS","payload_bytes":len(data)}
    elif key=="ipc":
        return sharing_control(out,meter)
    elif key=="memory":
        try: block=bytearray(256*1024*1024)
        except MemoryError: return {"status":"PASS","inner_process_commit_refused":True}
        del block
        raise ValueError("NATIVE_MEMORY_CONTROL_NOT_OBSERVED")
    elif key in {"node-cap","interrupt","wall"}:
        (out/"exercising.json").open("xb").close()
        while True:
            meter.tick("attempts" if key=="node-cap" else "events")
            if key!="node-cap": time.sleep(.01)
    else:
        raise ValueError("UNDECLARED_FIXTURE")
    return {"status":"PASS"}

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
    ctx={"configuration":cfg,"out":str(out),"plan":str(plan),"plan_sha256":digest}
    path=out/"trace.jsonl"
    with path.open("xb",buffering=0) as stream:
        meter=Meter(cfg,out,stream)
        try:
            if mode=="science":
                row=next(r for r in gate.registry() if r["id"]==cfg["operand"])
                result=search(ctx,row,meter)
            else:
                result=fixture(ctx,cfg["operand"],gate.fixture_specs()[cfg["operand"]],out,meter)
            if (out/"stop.request").is_file():
                result|={"status":"INCOMPLETE","native_stop":True}
                if mode=="science":
                    result.update(outcome="INCOMPLETE",cursor=meter.cursor)
        except Limit as err:
            result={"status":"INCOMPLETE","reason":str(err)}
            if mode=="science":
                result|={"outcome":"INCOMPLETE","summary":meter.summary,"cursor":meter.cursor,"peak_dp_keys":meter.peak}
    gate.runtime_gate()
    result|={"id":cfg["id"],"config_sha256":digest,"counts":meter.counts,
             "trace_sha256":sha(path),"trace_bytes":path.stat().st_size}
    length=len(record(result))
    require(length+meter.written<cfg["limits"]["raw"] and 30*length+3000<=350_000,"OUTPUT_RESERVE")
    meter.counts["events"]+=30*length+3000
    save(out/"result.json",result)

if __name__=="__main__":
    main()
