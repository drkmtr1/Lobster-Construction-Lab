"""Independent retained D392 audit. No source generation or scientific producer imports."""
from collections import Counter
from functools import cache
from hashlib import sha1,sha256
from pathlib import Path
import json
import shutil
import sys

ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/"evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK"
SCRATCH=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT),str(ROOT/"evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from lcl.verify import verify_certificate
from support366 import Native

CASES=list("ABCDEF")
ROSTER_SHA="2339a39d5adff15b4f54624ad24bd1d537c8817b7093320daa826bf90da9f2f5"
CHECKER_BLOB="d008f35f0843e1a5c770db3e7f42ed7d987360d7"
MIB,GIB=2**20,2**30
FILES={"EVENTS.jsonl","PULSE.json","OUTCOME.json"}
GATES={"SOURCE_FREEZE.json","CONTROL_RECEIPT.json","STOP_RECEIPT.json","ADMISSION.md",
       "MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md","ORIGINAL_REVIEW.json"}
LIMITS={
 "C":dict(attempts=1,events=510_000_000,states=127_000_000,ops=152_000_000_000,cpu=3780,wall=5670),
 "job":dict(attempts=1,events=510_000_000,states=127_000_000,ops=152_000_000_000,
            cpu=3780,wall=5670,read=512*MIB,write=512*MIB,raw=64*MIB),
}
TESTS=("E0","L","E1","R","C")


def canon(value,newline=False):
    x=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False)
    return (x+("\n" if newline else "")).encode("utf-8")


def hexsha(value,newline=False):
    return sha256(canon(value,newline)).hexdigest()


def blob_sha(raw):
    return sha1(f"blob {len(raw)}\0".encode("ascii")+raw).hexdigest()


def is_hex(value):
    return isinstance(value,str) and len(value)==64 and set(value)<=set("0123456789abcdef")


def bounded(record,limits):
    for key,ceiling in limits.items():
        val=record[key]
        assert type(val) in (int,float) and 0<=val<=ceiling,(record,key)
        if key in {"events","states","ops","attempts","read","write","raw"}:
            assert type(val) is int,(key,val)


class ReadLedger:
    def __init__(self):
        self.logical=0

    def claim(self,p,limit):
        n=p.stat().st_size
        assert 0<n<=limit and n+self.logical<=6*LIMITS["job"]["raw"]+16*MIB
        self.logical+=n
        return n

    def blob(self,p,limit=MIB):
        n=self.claim(p,limit)
        data=p.read_bytes()
        assert len(data)==n
        return data

    def json(self,p,limit=MIB):
        raw=self.blob(p,limit)
        return json.loads(raw),{"bytes":len(raw),"sha256":sha256(raw).hexdigest()}

    def events(self,p,bound):
        length=self.claim(p,LIMITS["job"]["raw"])
        assert length==bound["bytes"]
        reader=sha256()
        offset=0
        with p.open("rb") as stream:
            while row:=stream.readline(MIB+1):
                assert len(row)<=MIB and row.endswith(b"\n"),p
                reader.update(row)
                yield offset,json.loads(row)
                offset+=len(row)
        assert offset==length and reader.hexdigest()==bound["sha256"],p


def e(u,v):
    assert u!=v,(u,v)
    return tuple(sorted((u,v)))


def neighbors(graph):
    adj={v:set() for v in graph["vertices"]}
    assert len(adj)==len(graph["vertices"])
    assert len(graph["edges"])+1==len(adj)
    for u,v in graph["edges"]:
        assert u<v and v not in adj[u]
        adj[u].add(v)
        adj[v].add(u)
    first=min(adj)
    reached={first}
    queue=[first]
    for v in queue:
        for nxt in adj[v]-reached:
            reached.add(nxt)
            queue.append(nxt)
    assert reached==adj.keys()
    return adj


def shape(adj):
    @cache
    def root(v,parent=None):
        return "("+"".join(sorted(root(u,v) for u in adj[v]-{parent}))+")"
    return root,min(root(v) for v in adj)


def freeze_scope(rec):
    target=rec["target"]
    assert hexsha(target,newline=True)==rec["digest"]
    adj=neighbors(target)
    leaves=sorted(x for x in adj if len(adj[x])==1)
    assert leaves==[x["removed"] for x in rec["logs"]]
    logs={row["removed"]:row for row in rec["logs"]}
    all_forms={}
    for z in leaves:
        elt=logs[z]
        owner,=adj[z]
        graph={"vertices":[v for v in target["vertices"] if z!=v],"edges":[x for x in target["edges"] if z not in x]}
        assert elt["host"]==owner and elt["graph"]==graph and elt["digest"]==hexsha(graph,newline=True)
        all_forms[z]=shape(neighbors(graph))
    seen=set()
    for cls in rec["classes"]:
        z=cls["representative"]
        first,form=all_forms[z]
        assert form==cls["signature"]
        group=sorted(n for n,(_,s) in all_forms.items() if s==form)
        assert not (seen&set(group)) and group[0]==z
        seen.update(group)
        q=logs[z]["graph"]
        ordered=cls["mappings"]
        expected={(u,v) for v in group for u in q["vertices"] if first(u)==all_forms[v][0](logs[v]["host"])}
        assert expected=={(m["host"],m["removed"]) for m in ordered} and len(expected)==len(ordered)
        assert cls["hosts"]==sorted({u for u,_ in expected})
        assert cls["vertex_cover"] is all(u in cls["hosts"] or v in cls["hosts"] for u,v in q["edges"])
        for m in ordered:
            log=logs[m["removed"]]
            patch=m["map"]
            assert set(patch)==set(q["vertices"]) and set(patch.values())==set(log["graph"]["vertices"])
            assert patch[m["host"]]==log["host"]
            assert sorted(e(patch[u],patch[v]) for u,v in q["edges"])==[tuple(x) for x in log["graph"]["edges"]]
    assert seen==set(leaves) and [c["representative"] for c in rec["classes"]]==sorted(c["representative"] for c in rec["classes"])
    return logs


def literal_weights(graph,labels):
    n=len(graph["vertices"])
    assert labels.keys()==set(graph["vertices"]) and all(type(x) is int for x in labels.values()),labels
    assert sorted(labels.values())==list(range(n)),labels
    return [abs(labels[u]-labels[v]) for u,v in graph["edges"]]


def original_checker(graph,labels,expected=True):
    w=literal_weights(graph,labels)
    want=list(range(1,len(labels)))
    assert (sorted(w)==want)==expected,(w,labels,expected)
    got=verify_certificate(graph,labels,hexsha(graph))
    assert got["valid"] is expected,got
    return w


def rotate(f,origin,N):
    return {u:(r-origin)%N for u,r in f.items()}


def insertion(h,c,hole):
    assert 0<=c<=len(h) and hole not in h
    return {v:x+int(c<=x) for v,x in h.items()}|{hole:c}


def compression(f,hole):
    cut=f[hole]
    return {u:x-int(x>cut) for u,x in f.items() if u!=hole}


def circular_masks(edges,labels):
    """Independent origin comparison with exact per-edge arc bit masks."""
    N=len(labels)
    groups=[[] for _ in range(N//2)]
    for u,v in edges:
        lo,hi=sorted((labels[u],labels[v]))
        d=hi-lo
        assert 0<d<N
        k=min(d,N-d)
        groups[k-1].append([u,v,lo+1,hi+1,int(d!=k),d])
    all_bits=(1<<N)-1
    allowed=all_bits
    for k,items in enumerate(groups,1):
        expected=1 if 2*k==N else 2
        if len(items)!=expected:
            return [],groups,{"class":k,"observed":len(items),"required":expected}
        if len(items)==1:
            continue
        bits=[]
        for _,_,left,stop,long,_ in items:
            flip=((1<<stop)-(1<<left))&all_bits
            bits.append((all_bits^flip) if long else flip)
        allowed&=bits[0]^bits[1]
    return [t for t in range(N) if (allowed>>t)&1],groups,None


def crossing_profile(graph,f,c,w):
    n=len(f)
    crossing={abs(f[u]-f[v]) for u,v in graph["edges"] if (f[u]<c)!=(f[v]<c)}
    eps=[int(d==n or d in crossing) for d in range(n+1)]
    balance=[eps[d]-eps[n-d] for d in range(n+1)]
    jumps=[d for d in range(1,n+1) for _ in range(max(0,balance[d]-balance[d-1]))]
    chosen=sorted([w,n+1-w])
    assert all(1<=x<=n for x in chosen)
    step=[-1+sum(i<=d for i in chosen) for d in range(n+1)]
    return eps,balance,jumps,balance==step

def menu_receipt(row,h,cls,logs,frozen,old_origins,stats):
    hole,host=row["hole"],row["host"]
    q=logs[cls["representative"]]["graph"]
    assert hole==cls["representative"] and host in cls["hosts"]
    n=len(h)
    assert row["old_origins"]==old_origins
    source_extreme=[s for s in old_origins if (h[host]-s)%n in {0,n-1}]
    assert row["E1_origins"]==source_extreme
    tested=row["circular"]
    assert [t["c"] for t in tested]==list(range(n+1))
    target_edges=q["edges"]+[[host,hole]]
    linear=set()
    expected={}
    origin_count=Counter()
    adverse=None
    for rec in tested:
        c=rec["c"]
        cut_map=insertion(h,c,hole)
        w=abs(cut_map[host]-c)
        eps,profile,jump,balanced=crossing_profile(q,h,c,w)
        origins,groups,missing=circular_masks(target_edges,cut_map)
        assert (rec["w"],rec["eps"],rec["A"],rec["jumps"],rec["class_failure"],rec["origins"])==(
            w,eps,profile,jump,missing,origins)
        assert balanced==(missing is None)
        if missing is not None:
            origin_count["profile_class_failure"]+=1
        elif not origins:
            origin_count["balanced_without_origin"]+=1
        good=[]
        for t in origins:
            s=(t-int(t>c))%n
            favorable=s in old_origins
            if favorable:
                good.append(t)
                linear.add((s,(c-t)%(n+1)))
            kind="C_compressed" if favorable else "C_uncompressed"
            expected.setdefault(kind,(None,c,t,None,groups))
            origin_count[kind]+=1
        assert rec["graceful_compressions"]==good

    for s,gap in sorted(linear):
        expected.setdefault("R",(s,None,None,gap,None))
        if s==0:
            expected.setdefault("L",(s,None,None,gap,None))
        rank=(h[host]-s)%n
        if (rank,gap) in {(0,n),(n-1,0)}:
            expected.setdefault("E1",(s,None,None,gap,None))
            if s==0:
                expected.setdefault("E0",(s,None,None,gap,None))
    marks={"E0":h[host] in {0,n-1},"L":"L" in expected,"E1":bool(source_extreme),
           "R":bool(linear),"C":bool(origin_count["C_compressed"]+origin_count["C_uncompressed"])}
    assert ("E1" in expected)==marks["E1"] and ("E0" in expected)==marks["E0"]
    assert row["tests"]==marks and row["linear_hits"]==[list(x) for x in sorted(linear)]
    assert set(expected)==set(row["witnesses"])
    for kind,w in row["witnesses"].items():
        s,c,t,gap,groups=expected[kind]
        assert (w["source_origin"],w["cut"],w["origin"],w["source_gap"],w["classes"])==(
            s,c,t,gap,groups),(kind,w,expected[kind])
        if s is not None:
            lift=insertion(rotate(h,s,n),gap,hole)
        else:
            lift=rotate(insertion(h,c,hole),t,n+1)
        comp=compression(lift,hole)
        assert w["target"]==lift and w["compression"]==comp
        if kind=="C_uncompressed":
            observed=Counter(abs(comp[u]-comp[v]) for u,v in q["edges"])
            adverse={"representative_source":h,"deleted":hole,"host":host,"cut":c,"origin":t,
                     "compressed":comp,"repeated_weights":sorted(x for x,y in observed.items() if y>1),
                     "missing_weights":sorted(set(range(1,n))-set(observed))}
            assert adverse["repeated_weights"] and adverse["missing_weights"]

    applicable=[entry for entry in cls["mappings"] if entry["host"]==host]
    assert len(applicable)==len(row["physical"]) and applicable
    first_actual={}
    for record,m in zip(row["physical"],applicable,strict=True):
        z,mu=m["removed"],m["map"]
        actual=logs[z]["graph"]
        assert record["removed"]==z and record["parent"]==mu[host]==logs[z]["host"]
        preserved={mu[v]:x for v,x in h.items()}
        assert record["source"]==preserved
        stats["actual_source_checkers"]+=1
        stats["actual_source_differences"]+=len(original_checker(actual,preserved))
        assert record["witnesses"].keys()==row["witnesses"].keys()
        for kind,w in row["witnesses"].items():
            delivered=record["witnesses"][kind]
            target={z if v==hole else mu[v]:x for v,x in w["target"].items()}
            reduced={mu[v]:x for v,x in w["compression"].items()}
            assert delivered=={"labels":target,"compression":reduced}
            assert compression(target,z)==reduced
            stats["actual_target_checkers"]+=1
            stats["actual_target_differences"]+=len(original_checker(frozen["target"],target))
            accept=kind!="C_uncompressed"
            stats["graceful_compressions_checked" if accept else "nongraceful_compressions_checked"]+=1
            stats["compression_differences"]+=len(original_checker(actual,reduced,accept))
            if kind not in first_actual:
                first_actual[kind]={"removed":z,"physical_host":logs[z]["host"],"source":preserved,
                                    "target":target,"compression":reduced}
    stats.update(origin_count)
    stats["host_menus"]+=1
    stars={kind:row["witnesses"][kind] for kind in ("R","C_uncompressed","E1") if kind in row["witnesses"]}
    brief={"tests":marks,"cut_origin_counts":dict(origin_count),"nongraceful_compression":adverse,
           "representative_lifts":stars,"first_actual":{k:first_actual[k] for k in stars}}
    return marks,brief


class Scope:
    def __init__(self,case,record):
        self.case=case
        self.record=record
        self.logs=freeze_scope(record)
        self.classes={}
        self.class_=None
        self.anchor=None
        self.source=None
        self.stats=Counter()
        self.examples={}
        self.complete_sources=0
        self.complete_anchors=0
        self.audit_sources=0

    def save(self,key,offset,brief):
        if key not in self.examples:
            self.examples[key]={**brief,"raw_offset":offset,"class":self.class_["rep"],
                                "anchor_index":self.anchor["index"],"source_index":self.source["index"]}

    def accept(self,offset,row):
        event=row["event"]
        if event=="class_start":
            assert self.class_ is None and self.anchor is None and self.source is None
            i=row["class_index"]
            assert i==len(self.classes)
            cls=self.record["classes"][i]
            rep=cls["representative"]
            actual=self.logs[rep]["graph"]
            anchors=actual["edges"] or [[]]
            assert row==dict(event="class_start",class_index=i,**{"class":rep},
                            host_set=cls["hosts"],anchor_count=len(anchors),vertex_cover=cls["vertex_cover"])
            self.class_={"index":i,"rep":rep,"cls":cls,"anchors":anchors,"start":offset,"receipts":[],"statistics":Counter()}
            self.classes[rep]=self.class_
            return
        cls=self.class_
        assert cls and row["class"]==cls["rep"],row
        if "class_index" in row:
            assert row["class_index"]==cls["index"]
        if event=="class_finish":
            assert self.anchor is None and self.source is None and len(cls["receipts"])==len(cls["anchors"])
            cls["finish"]=offset
            self.class_=None
            return
        if event=="anchor_start":
            assert self.anchor is None and self.source is None
            i=row["anchor_index"]
            assert i==len(cls["receipts"]) and row["anchor"]==cls["anchors"][i]
            self.anchor={"index":i,"actual":row["anchor"],"start":offset,"sources":[],
                         "menu_counts":0,"literal_cycles":set()}
            cls["receipts"].append(self.anchor)
            return
        anchor=self.anchor
        assert anchor and row["anchor_index"]==anchor["index"],row
        if "anchor" in row:
            assert row["anchor"]==anchor["actual"],row
        if event=="anchor_finish":
            assert self.source is None
            count=len(anchor["sources"])
            assert row["retained"]==count and row["complete_host_menus"]==anchor["menu_counts"]
            assert type(row["repeats"]) is int and row["repeats"]>=0
            assert row["status"]==("TWO_ORDERS" if count==2 else "EXHAUSTED")
            anchor["finish"]=offset
            anchor["status"]=row["status"]
            anchor["duplicates_reported"]=row["repeats"]
            cls["statistics"][row["status"]]+=1
            self.complete_anchors+=1
            self.anchor=None
            return
        if event=="source_start":
            assert self.source is None and row["source_index"]==len(anchor["sources"])<2
            f=row["labels"]
            q=self.logs[cls["rep"]]["graph"]
            weight=original_checker(q,f)
            n=len(f)
            if anchor["actual"]:
                assert [f[u] for u in anchor["actual"]]==[0,n-1]
            names=q["vertices"]
            reduced=tuple((f[v]-f[names[0]])%n for v in names)
            assert row["cycle"]==list(reduced) and reduced not in anchor["literal_cycles"]
            anchor["literal_cycles"].add(reduced)
            old_origins,_,missing=circular_masks(q["edges"],f)
            assert missing is None and 0 in old_origins
            self.source={"index":row["source_index"],"start":offset,"labels":f,"old_origins":old_origins,
                         "menus":[],"union":dict.fromkeys(TESTS,False)}
            anchor["sources"].append(self.source)
            self.audit_sources+=1
            self.stats["retained_source_checkers"]+=1
            self.stats["retained_source_differences"]+=len(weight)
            return
        stage=self.source
        assert stage and row["source_index"]==stage["index"],row
        if event=="host_menu":
            index=len(stage["menus"])
            assert index<len(cls["cls"]["hosts"]) and row["host"]==cls["cls"]["hosts"][index]
            marks,brief=menu_receipt(row,stage["labels"],cls["cls"],self.logs,self.record,stage["old_origins"],self.stats)
            stage["menus"].append({"host":row["host"],"raw_offset":offset,"tests":marks})
            anchor["menu_counts"]+=1
            for k,value in marks.items():
                stage["union"][k]|=value
                if value:
                    self.stats[f"host_{k}"]+=1
            payload={"host":row["host"],**brief}
            if marks["C"] and not marks["R"]:
                self.stats["strict_C_host_menus"]+=1
                self.save("strict_C_without_R",offset,payload)
            if marks["R"] and not marks["E1"]:
                self.stats["R_without_E1_host_menus"]+=1
                self.save("R_without_E1",offset,payload)
            if marks["R"] and not marks["L"]:
                self.stats["R_without_L_host_menus"]+=1
                self.save("R_without_L",offset,payload)
            if marks["L"] and not marks["E0"]:
                self.stats["L_without_E0_host_menus"]+=1
                self.save("L_without_E0",offset,payload)
            if marks["E1"] and not marks["E0"]:
                self.stats["E1_without_E0_host_menus"]+=1
                self.save("E1_without_E0",offset,payload)
            if marks["C"] and brief["nongraceful_compression"] and marks["R"]:
                self.stats["C_both_compressions_host_menus"]+=1
                self.save("C_both_compressions",offset,payload)
            if self.case=="A" or cls["statistics"]["source_C"]==0:
                self.save("balanced_adverse_host" if not marks["C"] else "any_circ_positive",offset,payload)
        elif event=="source_complete":
            assert len(stage["menus"])==len(cls["cls"]["hosts"])
            assert row["union"]==stage["union"]
            for test,value in row["union"].items():
                if value:
                    cls["statistics"][f"source_{test}"]+=1
                    self.stats[f"source_{test}"]+=1
            if row["union"]["C"] and not row["union"]["R"]:
                self.stats["strict_C_source_unions"]+=1
                self.save("strict_C_complete_source_union",offset,{"actual_anchored_source":stage["labels"],"union":row["union"],
                          "positive_hosts":stage["menus"]})
            if row["union"]["R"] and not row["union"]["E1"]:
                self.stats["R_without_E1_source_unions"]+=1
                self.save("R_without_E1_complete_source_union",offset,{"actual_anchored_source":stage["labels"],"union":row["union"],
                          "positive_hosts":stage["menus"]})
            if not row["union"]["C"]:
                self.stats["adverse_no_C_source_unions"]+=1
                key=f"no_C_at_any_host_{cls['rep']}"
                self.save(key,offset,{"actual_anchored_source":stage["labels"],"union":row["union"],
                                     "host_menus":stage["menus"]})
            stage["finish"]=offset
            self.complete_sources+=1
            self.source=None
        else:
            raise ValueError((event,row))

    def report(self,status,tally,measurement):
        if status=="COMPLETE":
            assert self.class_ is self.anchor is self.source is None
            assert len(self.classes)==len(self.record["classes"])
            assert tally=={"complete_source_menus":self.complete_sources}
        else:
            assert status=="INCOMPLETE" and tally is None
            cursor=measurement["pending"]
            if cursor is not None:
                i=cursor["class_index"]
                form=self.record["classes"][i]
                assert cursor["class"]==form["representative"]
                if "anchor_index" in cursor:
                    q=self.logs[form["representative"]]["graph"]
                    assert cursor["anchor"]==(q["edges"] or [[]])[cursor["anchor_index"]]
                    assigned={v for v,_ in measurement["state_stack"]}
                    assert assigned<=set(q["vertices"])
                if "host" in cursor:
                    assert cursor["host"] in form["hosts"]
        saved={}
        for name,c in self.classes.items():
            rows=[]
            for a in c["receipts"]:
                rows.append({k:v for k,v in a.items() if k not in {"literal_cycles","sources"}}
                            |{"complete_sources":sum("finish" in z for z in a["sources"]),
                              "retained_sources":len(a["sources"])})
            saved[name]={"class_index":c["index"],"status":"COMPLETE" if "finish" in c else "INCOMPLETE",
                         "start":c["start"],"finish":c.get("finish"),"anchor_receipts":rows,
                         "unvisited_anchors":len(c["anchors"])-len(rows),
                         "statistics":dict(c["statistics"])}
        return {"audit_totals":dict(self.stats),"completed_source_menus":self.complete_sources,
                "started_sources":self.audit_sources,"completed_anchors":self.complete_anchors,
                "classes":saved,"unvisited_classes":[c["representative"] for c in self.record["classes"]
                                                      if c["representative"] not in self.classes],
                "contrast_examples":self.examples}

def audit_case(case,frozen,directory,controller,reads,release_bind):
    seal,seal_id=reads.json(directory/"SEAL.json")
    out,out_id=reads.json(directory/"OUTCOME.json")
    pulse,pulse_id=reads.json(directory/"PULSE.json",2048)
    assert seal["case"]==out["case"]==controller["case"]==case and controller["event"]=="sealed"
    assert controller["seal"]==seal_id["sha256"]
    assert set(seal["files"])==FILES and seal["files"]["OUTCOME.json"]==out_id and seal["files"]["PULSE.json"]==pulse_id
    raw_files=sum(row["bytes"] for row in seal["files"].values())
    raw_total=raw_files+seal_id["bytes"]
    assert raw_total<=LIMITS["job"]["raw"]
    pre,booked=seal["native"],seal["booked"]
    limit={x:LIMITS["job"][x] for x in ("cpu","wall","read","write")}
    bounded(pre,limit)
    bounded(booked,limit)
    assert pre["memory_limit"]==booked["memory_limit"]==GIB
    assert pre["active_process_limit"]==booked["active_process_limit"]==1
    assert 0<pre["peak_commit"]==booked["peak_commit"]<=GIB
    assert booked["read"]==pre["read"]+raw_files+MIB
    assert booked["write"]==pre["write"]+MIB
    assert all(abs(booked[x]-pre[x]-1)<1e-7 for x in ("cpu","wall"))
    for name in ("read","write"):
        control=controller["controller_io"][name]
        assert type(control) is int and 0<=control<=112*MIB and booked[name]+control<=LIMITS["job"][name]
    poll=controller["poll"]["booked_bytes"]
    assert type(poll) is int and 0<=poll<=40*MIB
    assert pulse["job"]==out["counters"]
    assert all(pulse[k] is None for k in ("mode","lane","used","pending","candidate_digest")) and pulse["prefix_stack"]==[]
    assert set(out["lanes"])==set(out["lane_counters"])=={"C"}
    bound={"target":frozen["digest"],"logs":hexsha(frozen["logs"],True),"classes":hexsha(frozen["classes"],True),**release_bind}
    assert out["bindings"]==bound
    events=reads.events(directory/"EVENTS.jsonl",seal["files"]["EVENTS.jsonl"])
    offset,row=next(events)
    assert offset==0 and row=={"event":"frozen_original","case":case,"bindings":bound}
    _,row=next(events)
    assert row=={"event":"attempt_start","lane":"C"}
    audited=Scope(case,frozen)
    final=None
    event_rows=2
    for offset,row in events:
        event_rows+=1
        assert final is None
        if row["event"]=="attempt_finish":
            assert row["lane"]=="C"
            final={k:v for k,v in row.items() if k not in ("event","lane")}
            assert out["lanes"]["C"]==final
        else:
            audited.accept(offset,row)
    assert final is not None
    met=final["measurement"]
    bounded(met,{k:v for k,v in LIMITS["C"].items() if k!="attempts"})
    assert met["within_time"] is True and is_hex(met["digest"])
    assert (isinstance(final["reason"],str) if final["status"]=="INCOMPLETE" else final["reason"] is None)
    assert out["lane_counters"]["C"]=={"attempts":1,**{k:met[k] for k in ("events","states","ops","cpu","wall")}}
    expected={"attempts":1,**{k:met[k] for k in ("events","states","ops")}}
    assert out["counters"]==expected
    bounded(expected,{k:LIMITS["job"][k] for k in expected})
    report=audited.report(final["status"],final["tally"],met)
    return {"case":case,"binding":bound,"status":final["status"],"terminal":final,
            "booked":booked,"worker_native":pre,"seal":seal_id,"receipts":report,
            "charged":expected,"event_rows":event_rows,"raw_bytes":raw_total,"controller":controller}


def main(group_id,output,freeze_id,release_id):
    assert not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert group_id.startswith("d392-") and all(c.isalnum() or c=="-" for c in group_id)
    assert output.resolve().parent==SCRATCH and not output.exists()
    group=(ROOT/"runs"/group_id).resolve()
    assert group.is_relative_to(ROOT/"runs") and group.is_dir()
    assert shutil.disk_usage(ROOT).free>=24*GIB
    native=Native()
    before=native.sample()
    reads=ReadLedger()
    checker=reads.blob(ROOT/"lcl/verify.py")
    assert CHECKER_BLOB in {blob_sha(checker),blob_sha(checker.replace(b"\r\n",b"\n"))}
    roster,roster_id=reads.json(DOC/"FROZEN_ROSTER.json")
    assert roster_id=={"bytes":33825,"sha256":ROSTER_SHA} and sorted(roster)==CASES
    assert sum(len(r["logs"]) for r in roster.values())==36
    assert sum(len(r["classes"]) for r in roster.values())==21
    assert sum(len(c["mappings"]) for r in roster.values() for c in r["classes"])==66
    freeze,fid=reads.json(DOC/"SOURCE_FREEZE.json")
    release,rid=reads.json(DOC/"RELEASE.json")
    bindings={"freeze":freeze_id,"release":release_id}
    assert (fid["sha256"],rid["sha256"])==(freeze_id,release_id)
    assert freeze["group"]==release["group"]==group_id and freeze["limits"]==LIMITS
    assert freeze["environment"]["sources"][(DOC/"FROZEN_ROSTER.json").relative_to(ROOT).as_posix()]==ROSTER_SHA
    assert release["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED" and release["envelope"]=="I"
    assert release["cases"]==CASES and set(release["files"])==GATES
    assert release["files"]["SOURCE_FREEZE.json"]==freeze_id
    for name,receipt in release["files"].items():
        if name!="SOURCE_FREEZE.json":
            assert sha256(reads.blob(DOC/name)).hexdigest()==receipt,name
    journal_raw=reads.blob(group/"JOURNAL.jsonl")
    assert journal_raw.endswith(b"\n")
    journal=[json.loads(x) for x in journal_raw.splitlines()]
    assert 0<len(journal)<=2*len(CASES)
    reports={}
    unsealed=None
    for i in range(0,len(journal),2):
        case=CASES[i//2]
        assert journal[i]=={"event":"book","case":case,**bindings}
        if i+1==len(journal):
            unsealed={"case":case,"event":"missing_close_book"}
            break
        book=journal[i+1]
        assert book["case"]==case
        if book["event"]=="unsealed":
            assert i+2==len(journal)
            unsealed=book
            break
        directory=(group/case).resolve()
        assert directory.is_relative_to(group) and book["event"]=="sealed"
        assert all((directory/name).resolve().is_relative_to(directory) for name in (*FILES,"SEAL.json"))
        reports[case]=audit_case(case,roster[case],directory,book,reads,bindings)
    dispositions=Counter()
    charged=Counter()
    checks=Counter()
    concise={}
    for case,r in reports.items():
        proof=r["receipts"]
        dispositions[r["status"]]+=1
        charged.update(r["charged"])
        checks.update(proof["audit_totals"])
        checks.update(raw_bytes=r["raw_bytes"],event_rows=r["event_rows"],
                      completed_source_menus=proof["completed_source_menus"],
                      started_sources=proof["started_sources"],completed_anchors=proof["completed_anchors"])
        concise[case]={"status":r["status"],"menus":proof["completed_source_menus"],
                       "statistics":proof["audit_totals"],"anchors":proof["completed_anchors"],
                       "examples":sorted(proof["contrast_examples"]),
                       "classes":{k:dict(status=v["status"],unvisited_anchors=v["unvisited_anchors"],**v["statistics"])
                                  for k,v in proof["classes"].items()}}
    assert charged["attempts"]<=6 and charged["events"]<=6*LIMITS["job"]["events"]
    assert charged["states"]<=6*LIMITS["job"]["states"] and charged["ops"]<=6*LIMITS["job"]["ops"]
    assert checks["raw_bytes"]<=6*LIMITS["job"]["raw"]
    source_sha=sha256(reads.blob(Path(__file__))).hexdigest()
    receipt={"status":"PASS_RETAINED_SCOPE" if unsealed is None else "RETAINED_PREFIX_ONLY",
             "scope":"Saved anchored sources and host-menu receipts only. Independently verify finite reported origins and named witnesses, no source/candidate traversal or independent exhaustion.",
             "binding":bindings,"roster_identity":roster_id,"checker_git_blob":CHECKER_BLOB,
             "journal_sha256":sha256(journal_raw).hexdigest(),"source_sha256":source_sha,
             "case_reports":reports,"dispositions":dict(dispositions),"charged":dict(charged),"verified":dict(checks),
             "unsealed":unsealed,"unvisited":[x for x in CASES if x not in reports and (unsealed is None or unsealed["case"]!=x)],
             "logical_inputs":reads.logical,"native_before":before,"native_before_output":native.sample()}
    data=json.dumps(receipt,indent=2,sort_keys=True).encode("utf-8")+b"\n"
    assert len(data)<=16*MIB
    with output.open("xb") as file:
        assert file.write(data)==len(data)
    print(json.dumps({
        "source_sha256":source_sha,"receipt":str(output),"receipt_sha256":sha256(data).hexdigest(),"receipt_bytes":len(data),
        "dispositions":receipt["dispositions"],"charged":receipt["charged"],"verified":receipt["verified"],
        "cases":concise,"logical":reads.logical,"native_before":before,"native_after":native.sample(),
    },sort_keys=True))


if __name__=="__main__":
    assert len(sys.argv)==5
    main(sys.argv[1],Path(sys.argv[2]),sys.argv[3],sys.argv[4])
