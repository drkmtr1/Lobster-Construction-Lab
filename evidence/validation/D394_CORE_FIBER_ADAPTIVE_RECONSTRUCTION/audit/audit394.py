"""D394 independent retained-only audit. Only committed schemas and sealed receipts."""
from collections import Counter
from functools import cache
from hashlib import sha1, sha256
from math import prod
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/"evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION"
GROUP=ROOT/"runs/d394-initial"
SCRATCH=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT),str(ROOT/"evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from support366 import Native

FREEZE="c58f261ece8ed4856308988378d77d068c79d4fb7f41a099af5fbd080b78194c"
RELEASE="aa578f6dcb715b192cd62f5970343b68ba7ccdff118f904335d0cf8e0a2a6f2c"
ROSTER="ed5e1eab707a0bc40a66138f6c40f5f9d5ace44b90c7b74d187a0aabe42aa956"
CHECKER="d008f35f0843e1a5c770db3e7f42ed7d987360d7"
CASES="ABCDEF"
STATS={"keys","hits","transitions"}
FILES={"EVENTS.jsonl","OUTCOME.json","PULSE.json"}
MIB=1<<20
CAPS=dict(raw=64*MIB,read=512*MIB,write=512*MIB,cpu=3780,wall=5670,
          attempts=1,events=510_000_000,states=127_000_000,ops=152_000_000_000)


def canon(x, lf=True):
    return (json.dumps(x,sort_keys=True,separators=(",",":"))+("\n" if lf else "")).encode()


def sha(raw):
    return sha256(raw).hexdigest()


def digest(x, lf=True):
    return sha(canon(x,lf))


def blob(raw):
    return sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()


def is_hash(h):
    return isinstance(h,str) and len(h)==64 and set(h)<=set("0123456789abcdef")


class Reader:
    def __init__(self):
        self.total=0

    def read(self,path,bound=MIB):
        n=path.stat().st_size
        assert 0<n<=bound and self.total+n<=64*MIB, (path,n,self.total)
        data=path.read_bytes()
        assert len(data)==n
        self.total+=n
        return data


class Trace:
    def __init__(self,raw):
        self.rows=[]
        offset=0
        for r in raw.splitlines(keepends=True):
            assert r.endswith(b"\n") and len(r)<=16384
            self.rows.append((offset,json.loads(r)))
            offset+=len(r)
        assert offset==len(raw)
        self.i=0

    def peek(self):
        return self.rows[self.i][1]["event"] if self.i<len(self.rows) else None

    def take(self,e):
        assert self.peek()==e,(self.i,e,self.rows[self.i:self.i+1])
        at,row=self.rows[self.i]
        self.i+=1
        return at,row


def adjacent(graph):
    ans={u:set() for u in graph["vertices"]}
    for u,v in graph["edges"]:
        assert u!=v and v not in ans[u] and u not in ans[v]
        ans[u].add(v)
        ans[v].add(u)
    return ans


def graceful(graph,labels,checker):
    assert labels.keys()==set(graph["vertices"])
    assert all(type(x) is int for x in labels.values())
    assert sorted(labels.values())==list(range(len(labels)))
    weights=[abs(labels[u]-labels[v]) for u,v in graph["edges"]]
    assert sorted(weights)==list(range(1,len(labels)))
    got=checker(graph,labels,digest(graph,False))
    assert got["valid"] and got["edge_differences"]==weights,got
    return weights


def geometry(target,log,ranks):
    gone=set(log["removed"])
    restored=[e for e in target["edges"] if gone.intersection(e)]
    expected={"vertices":[u for u in target["vertices"] if u not in gone],
              "edges":[e for e in target["edges"] if e not in restored]}
    assert expected==log["graph"] and log["digest"]==digest(expected) and restored==log["restored_edges"]
    boundary=sorted((u,v) for e in restored for u,v in (e,e[::-1]) if u not in gone and v in gone)
    assert boundary==sorted((p["host"],p["removed"]) for p in log["boundary"])
    b=len(expected["edges"])
    marked=set(log["skeleton"])
    assert ranks.keys()==marked and len(set(ranks.values()))==len(marked)
    assert all(type(x) is int and 0<=x<=b for x in ranks.values())
    core_edges=[e for e in expected["edges"] if set(e)<=marked]
    assert len(core_edges)==len(marked)-1
    q=adjacent(expected)
    leaves={u:sorted(q[u]-marked) for u in sorted(marked)}
    assert {u:len(v) for u,v in leaves.items()}==log["quotas"]
    assert set().union(*map(set,leaves.values()))==set(expected["vertices"])-marked
    assert len(boundary)==(1 if log["kind"] in {"single","terminal-arm"} else 2)
    assert all(u in marked for u,_ in boundary)
    assert all(q[v]=={u} for u,p in leaves.items() for v in p)
    heavy=[abs(ranks[u]-ranks[v]) for u,v in core_edges]
    label_gap=sorted(set(range(b+1))-set(ranks.values()))
    difference_gap=sorted(set(range(1,b+1))-set(heavy))
    return {"graph":expected,"b":b,"h":ranks,"leaves":leaves,"core_edges":core_edges,
            "heavy":heavy,"R":label_gap,"W":difference_gap,"q":[len(v) for v in leaves.values()]}


def lift(rank,cuts):
    return rank+sum(c<=rank for c in cuts)


def actual_shift(x,y,cuts):
    return abs(lift(x,cuts)-lift(y,cuts))-abs(x-y)


def literal_match(g,matching,labels,word=None,cuts=()):
    assert [r[0] for r in matching]==g["R"]
    assert sorted(r[1] for r in matching)==g["W"]
    pools={u:[] for u in g["leaves"]}
    for x,d,u in matching:
        assert type(x) is type(d) is int and abs(x-g["h"][u])==d and len(pools[u])<len(g["leaves"][u])
        if word is not None:
            assert actual_shift(x,g["h"][u],cuts)==word[d-1]
        pools[u].append(x)
    exact=g["h"].copy()
    for u,names in g["leaves"].items():
        exact.update(zip(names,sorted(pools[u]),strict=True))
    assert exact==labels


@cache
def counts(n):
    """Metadata only: leaves and nodes of the full tiling-prefix tree."""
    if n==0:
        return (1,1)
    l1,t1=counts(n-1)
    l2,t2=counts(n-2) if n>=2 else (0,0)
    return (l1+l2,1+t1+t2)


def word_prefix(n,chars):
    """Compute visited ordinal and prefix-node count from the one retained word."""
    if n==0:
        assert not chars
        return (1,1,0)
    if chars[0]==1:
        leaves,nodes,dominoes=word_prefix(n-1,chars[1:])
        return leaves,nodes+1,dominoes
    assert n>=2 and chars[:2]==[2,0]
    l1,t1=counts(n-1)
    leaves,nodes,dominoes=word_prefix(n-2,chars[2:])
    return l1+leaves,t1+nodes+1,dominoes+1


def relation(start,log):
    if log["removed"]==[start["representative"]]:
        return "SAME_DELETE"
    if log["class"]!=start["representative"]:
        return "OTHER_UNROOTED_CLASS"
    start_host=start["boundary"][0]["host"]
    if any(m["host"]==start_host for m in log["rooted_transports"]):
        return "EQUIVALENT_ROOTED_CLASS"
    return "SAME_UNROOTED_OTHER_ROOT"


def path_check(start,core,donor,recipient,path):
    if path is None:
        return
    f=start["labels"]
    adj=adjacent(start["graph"])
    u=donor
    seen={u}
    used=set()
    for first,last,leaf,x,d in path:
        assert first==u and last in core and last not in seen and leaf not in core and leaf not in used
        assert adj[leaf]=={first} and f[leaf]==x
        assert abs(f[first]-x)==abs(f[last]-x)==d
        seen.add(last)
        used.add(leaf)
        u=last
    assert u==recipient


class Audit:
    def __init__(self,record,raw,checker):
        self.rec=record
        self.target=record["target"]
        self.start=record["start"]
        self.core=set(record["core"])
        self.base=self.start["labels"]
        self.checker=checker
        self.trace=Trace(raw)
        self.stats=Counter()
        self.used=Counter()
        self.positive=[]
        self.single_rows=[]
        self.projections=[]
        self.cells=[]
        self.charged_event(524288)
        self.charged_event(32768,len(self.trace.rows)-3)
        assert self.core=={name for name,nb in adjacent(self.target).items() if len(nb)>1}
        self.stats["original_source_differences"]+=len(graceful(self.start["graph"],self.base,self.checker))
        self.oldrows={}
        for u,v in self.start["graph"]["edges"]:
            if (u in self.core)==(v in self.core):
                continue
            a,z=(u,v) if u in self.core else (v,u)
            x=self.base[z]
            self.oldrows[x]=(abs(x-self.base[a]),a)

    def charged_event(self,units,n=1):
        self.used["events"]+=n
        self.used["ops"]+=units*n

    def state(self,n=1):
        self.charged_event(24,n)
        self.used["states"]+=n

    def dp_receipts(self,g,stats,calls):
        assert set(stats)==STATS and all(type(n) is int and n>=0 for n in stats.values())
        n,h=len(g["R"]),len(g["q"])
        keys,hits,trans=(stats[k] for k in ("keys","hits","transitions"))
        assert calls<=keys<=calls*(1<<n)*prod(x+1 for x in g["q"])
        assert hits<=trans<=keys*sum(q>0 for q in g["q"])
        assert keys+hits<=trans+calls
        self.charged_event(4096,calls)
        self.charged_event(1024,calls*n)
        self.charged_event(96,calls*n*h)
        self.charged_event(192,keys+hits)
        self.state(keys)
        self.charged_event(384,trans)
        self.stats.update(dp_calls=calls,dp_keys=keys,dp_hits=hits,dp_transitions=trans)

    def source(self,log,g,p):
        at,row=self.trace.take("source_fiber")
        assert row["removed"]==log["removed"] and row["p"]==p and row["h"]==g["h"]
        assert len(set(g["heavy"]))==len(g["heavy"]) and len(g["R"])==len(g["W"])==sum(g["q"])
        assert (row["R"],row["W"],row["q"])==(g["R"],g["W"],g["q"])
        self.dp_receipts(g,row["metrics"],1)
        status=row["status"]
        self.stats["source_fiber_"+status]+=1
        if status=="POSITIVE":
            literal_match(g,row["matching"],row["source"])
            self.stats["verified_unguarded_source_differences"]+=len(graceful(g["graph"],row["source"],self.checker))
            self.charged_event(16384)
        else:
            assert status=="NEGATIVE" and row["source"] is None and row["matching"] is None
        return status

    def exact_baseline(self,log,src):
        if len(log["removed"])!=1 or log["class"]!=self.start["representative"]:
            return []
        ans=[]
        for item in log["rooted_transports"]:
            mapped={v:self.base[u] for u,v in item["map"].items()}
            if mapped==src:
                ans.append({"start_host":item["host"],"predicates":self.start["baseline"].get(item["host"])})
        return ans

    def witness(self,at,log,g,w,cuts,order,sent,restored,p,meta):
        assert w["cuts"]==cuts and w["order"]==order and w["removed"]==log["removed"] and w["kind"]==log["kind"]
        assert w["ranks"]==g["h"] and w["restored_weights"]==restored
        word=w["word"]
        src=w["source"]
        literal_match(g,w["matching"],src,word,cuts)
        old=graceful(g["graph"],src,self.checker)
        actual_target={u:lift(x,cuts) for u,x in src.items()}|sent
        assert w["target"]==actual_target
        got=graceful(self.target,actual_target,self.checker)
        for (u,v),d in zip(g["graph"]["edges"],old):
            actual=actual_shift(src[u],src[v],cuts)
            assert actual==word[d-1]
        assert sorted(d+word[d-1] for d in range(1,len(word)+1))==[
            j for j in range(1,len(word)+len(restored)+1) if j not in restored]
        assert w["baseline_exact"]==self.exact_baseline(log,src)
        current={x:(d,u) for x,d,u in w["matching"]}
        changes={}
        if p is None:
            assert current.keys()==self.oldrows.keys()
            changes={"changed_rows":sum(current[x]!=self.oldrows[x] for x in current),
                     "changed_pairs":sum(current[x][0]!=self.oldrows[x][0] for x in current),
                     "changed_colors":sum(current[x][1]!=self.oldrows[x][1] for x in current)}
        self.stats["guarded_literal_differences"]+=len(old)+len(got)
        self.stats["guarded_verified_certificates"]+=2
        self.stats["P1_positive" if p is None else "P2_positive"]+=1
        self.stats["baseline_exact_compared"]+=len(w["baseline_exact"])
        self.charged_event(32768)
        self.positive.append({"offset":at,"removed":log["removed"],"cut":cuts,"order":order,"p":p,
                              "restored_weights":restored,"word":word,"changes":changes,
                              "baseline_exact":w["baseline_exact"],"dp_metadata":meta,
                              "source_sha256":digest(src),"target_sha256":digest(actual_target),
                              "restored_receipts":[[e,abs(actual_target[e[0]]-actual_target[e[1]])] for e in log["restored_edges"]]})

    def cell(self,e,log,g,p,cuts,order):
        at,row=self.trace.take(e)
        assert row["removed"]==log["removed"] and row["cuts"]==cuts
        if p is not None:
            assert row["p"]==p and row["block"]=="coincident" and row["order"]==order
        meta=row["result"]
        status=meta["status"]
        self.stats[e+"_"+status]+=1
        self.state()
        self.charged_event(4096)
        sent={v:cuts[i]+i for i,v in enumerate(order)}
        known={u:lift(x,cuts) for u,x in g["h"].items()}|sent
        restored=sorted(abs(known[u]-known[v]) for u,v in log["restored_edges"])
        valid=(len(set(restored))==len(cuts) and all(1<=w<=g["b"]+len(cuts) for w in restored))
        if not valid:
            assert meta=={"status":"RESTORED_WEIGHT_INVALID","words":0}
            return status,row
        assert status in {"POSITIVE","NEGATIVE"} and is_hash(meta["digest"])
        words,skeleton_rejects,dp_neg=(meta[k] for k in ("words","skeleton_rejects","dp_negative"))
        assert all(type(x) is int and x>=0 for x in (words,skeleton_rejects,dp_neg))
        positive=status=="POSITIVE"
        assert words==skeleton_rejects+dp_neg+int(positive)
        assert ("witness" in meta)==positive
        if len(cuts)==1:
            assert words==1
            self.state()
            if positive:
                assert meta["witness"]["word"]==[int(d>=restored[0]) for d in range(1,g["b"]+1)]
        else:
            a,L=restored[0]-1,restored[1]-restored[0]-1
            tail=g["b"]-a-L
            assert min(a,L,tail)>=0
            if positive:
                w=meta["witness"]["word"]
                assert len(w)==g["b"] and w[:a]==[0]*a and w[a+L:]==[2]*tail
                ordinals,nodes,dominoes=word_prefix(L,w[a:a+L])
                assert words==ordinals
                self.stats["positive_domino_tiles"]+=dominoes
            else:
                ordinals,nodes=counts(L)
                assert words==ordinals
            self.state(nodes)
            self.charged_event(96,nodes-1)
            self.charged_event(128,words)
        self.charged_event(2048,words)
        dp=dp_neg+int(positive)
        self.charged_event(512,dp)
        self.dp_receipts(g,{k:meta[k] for k in STATS},dp)
        self.stats.update(words_metadata=words,skeleton_rejects_metadata=skeleton_rejects,
                          guarded_dp_negative_metadata=dp_neg,
                          guarded_dp_calls_metadata=dp)
        if positive:
            self.witness(at,log,g,meta["witness"],cuts,order,sent,restored,p,
                         {k:meta[k] for k in ("keys","hits","transitions","words","dp_negative","skeleton_rejects")})
        return status,row

    def one(self):
        pos,source_pos=0,0
        for log in self.rec["singles"]:
            self.state()
            self.charged_event(32768)
            self.charged_event(16384)
            assert set(log["skeleton"])==self.core
            g=geometry(self.target,log,{u:self.base[u] for u in log["skeleton"]})
            status=self.source(log,g,None)
            host=log["boundary"][0]["host"]
            origin=self.start["boundary"][0]["host"]
            b=g["b"]
            parity=bool((self.base[origin]-self.base[host])%2)
            endpoint=self.base[host] in (0,b)
            count=0
            endpoint_ok=False
            if status=="POSITIVE":
                source_pos+=1
                assert not parity
                for c in range(b+2):
                    self.charged_event(128)
                    outcome,_=self.cell("one_cell",log,g,None,[c],log["removed"])
                    count+=outcome=="POSITIVE"
                    endpoint_ok |= (outcome=="POSITIVE" and ((self.base[host]==0 and c==b+1)
                                                            or (self.base[host]==b and c==0)))
                self.stats["visited_one_cuts"]+=b+2
            else:
                self.stats["dependent_one_cuts_unvisited"]+=b+2
            pos+=count
            at,row=self.trace.take("single_finish")
            path=row["midpoint_path"]
            assert row["host"]==host and row["removed"]==log["removed"] and row["relation"]==relation(self.start,log)
            assert row["end_eligible"] is endpoint and row["parity_obstruction"] is parity
            assert row["source_positive"] is (status=="POSITIVE") and row["positive"]==count
            assert row["cuts"]==(b+2 if status=="POSITIVE" else 0)
            assert row.get("skipped_dependent_cuts",0)==(b+2 if status=="NEGATIVE" else 0)
            if path is not None:
                assert endpoint and endpoint_ok
                path_check(self.start,self.core,host,origin,path)
                self.stats["verified_midpoint_paths"]+=1
            self.single_rows.append(row)
            self.stats["P1_logs"]+=1
        return {"status":"COMPLETE","positive":pos,"positive_source":source_pos,
                "negative_source":len(self.single_rows)-source_pos,
                "logs":[{k:v for k,v in r.items() if k!="event"} for r in self.single_rows]}

    def two(self):
        tally=Counter(dict(projections=0,core_collisions=0,negative_source=0,positive_source=0))
        cells=Counter()
        all_projections=sum(len(log["projection_ranks"]) for log in self.rec["pairs"])
        for index,log in enumerate(self.rec["pairs"]):
            self.state()
            self.charged_event(32768)
            assert set(log["skeleton"])==self.core-set(log["removed"])
            projection_order=sorted(set(range(len(self.base)))-{self.base[u] for u in log["skeleton"]})
            assert log["projection_ranks"]==projection_order
            for p in projection_order:
                self.state()
                self.charged_event(4096)
                tally["projections"]+=1
                h={u:x-(x>p) for u,x in self.base.items() if u in log["skeleton"]}
                g=geometry(self.target,log,h)
                b=g["b"]
                if len(set(g["heavy"]))<len(g["heavy"]):
                    status="CORE_COLLISION"
                    tally["core_collisions"]+=1
                else:
                    z=self.source(log,g,p)
                    status="SOURCE_"+z
                    tally[z.lower()+"_source"]+=1
                at,row=self.trace.take("projection")
                assert row["removed"]==log["removed"] and row["p"]==p and row["h"]==h and row["status"]==status
                self.projections.append({"at":at,"status":status,"removed":log["removed"],"p":p})
                if status!="SOURCE_POSITIVE":
                    assert (row["coincident_skipped"],row["distinct_skipped"])==(2*(b+2),(b+2)*(b+1))
                    self.stats["coincident_dependent_cut_orders_unvisited"]+=row["coincident_skipped"]
                    continue
                assert "coincident_skipped" not in row and "distinct_skipped" not in row
                for c in range(b+2):
                    self.charged_event(128)
                    for order in (log["removed"],log["removed"][::-1]):
                        outcome,cell=self.cell("two_cell",log,g,p,[c,c],order)
                        cells[outcome]+=1
                        self.stats["coincident_visited_cut_orders"]+=1
                        if outcome=="POSITIVE":
                            self.stats["coincident_positive_stop"]+=1
                            self.stats["coincident_stop_unvisited_projection_suffix"]+=all_projections-tally["projections"]
                            self.stats["coincident_stop_unvisited_current_cut_orders"]+=2*(b+1-c)+int(order==log["removed"])
                            return {"status":"POSITIVE_STOP",**tally,"cells":dict(cells),
                                    "witness":cell["result"]["witness"],"projection":p}
        raise AssertionError("Expected current admitted positive-stop snapshot, not another scope")

    def run(self,case,binding,outcome):
        assert self.trace.take("frozen_original")[1]=={"event":"frozen_original","case":case,"bindings":binding}
        assert self.trace.take("attempt_start")[1]=={"event":"attempt_start","lane":"C"}
        assert self.trace.take("actual_start")[1]=={"event":"actual_start","start":self.start,"core":self.rec["core"]}
        p1=self.one()
        released=p1["positive"]==0
        assert self.trace.take("P2_gate")[1]=={"event":"P2_gate","P1":p1,"released":released}
        self.stats["P2_released"]+=released
        self.stats["P2_unvisited"]+=not released
        co=self.two() if released else {"status":"UNVISITED"}
        distinct={"status":"UNVISITED"}
        if released:
            assert self.trace.take("distinct_gate")[1]=={"event":"distinct_gate","coincident":co,"released":False}
            assert self.trace.take("two_finish")[1]=={"event":"two_finish","distinct":distinct}
        closed={"P1":p1,"coincident":co,"distinct":distinct}
        assert outcome["status"]=="COMPLETE" and outcome["reason"] is None and outcome["tally"]==closed
        assert self.trace.take("attempt_finish")[1]=={"event":"attempt_finish","lane":"C",**outcome}
        assert self.trace.i==len(self.trace.rows)
        assert all(outcome["measurement"][k]==n for k,n in self.used.items()), (case,self.used,outcome["measurement"])
        assert outcome["measurement"]["within_time"] is True and outcome["measurement"]["state_stack"]==[]
        assert is_hash(outcome["measurement"]["digest"])
        return {"states":self.used["states"],"ops":self.used["ops"],"events":self.used["events"]}


def bounded(record,names):
    for k in names:
        assert type(record[k]) in (int,float) and 0<=record[k]<=CAPS[k],(k,record[k])


def audit_case(case,rec,binding,journal,reader,checker,compact):
    book,close=journal
    assert book=={"event":"book","case":case,**binding} and close["case"]==case and close["event"]=="sealed"
    folder=GROUP/case
    seal_raw=reader.read(folder/"SEAL.json")
    assert sha(seal_raw)==close["seal"]
    seal=json.loads(seal_raw)
    assert set(seal["files"])==FILES and seal["case"]==case
    payload={}
    for name,record in seal["files"].items():
        raw=reader.read(folder/name,CAPS["raw"])
        assert record=={"bytes":len(raw),"sha256":sha(raw)}
        payload[name]=raw
    size=sum(map(len,payload.values()))
    assert size+len(seal_raw)<=CAPS["raw"]
    native,booked=seal["native"],seal["booked"]
    assert booked=={**native,"read":native["read"]+size+MIB,"write":native["write"]+MIB,
                    "cpu":native["cpu"]+1,"wall":native["wall"]+1}
    for p in (native,booked):
        bounded(p,("cpu","wall","read","write"))
        assert p["active_process_limit"]==1 and p["memory_limit"]==1<<30
        assert 0<p["peak_commit"]<=p["memory_limit"]
    controller=close["controller_io"]
    assert all(type(x) is int and 0<=x<=112*MIB for x in controller.values())
    assert 0<=close["poll"]["booked_bytes"]<=40*MIB
    bounded({k:booked[k]+controller[k] for k in ("read","write")},("read","write"))
    assert rec["digest"]==digest(rec["target"])
    scope={"target":rec["digest"],**{k:digest(rec[k]) for k in ("singles","pairs","start")},**binding}
    outcome=json.loads(payload["OUTCOME.json"])
    assert outcome["case"]==case and outcome["bindings"]==scope
    lane=outcome["lanes"]["C"]
    checks=Audit(rec,payload["EVENTS.jsonl"],checker)
    counters={"attempts":1,**checks.run(case,scope,lane)}
    assert counters==outcome["counters"]
    bounded(counters,("attempts","events","states","ops"))
    clocks={k:lane["measurement"][k] for k in ("cpu","wall")}
    assert outcome["lane_counters"]["C"]=={**counters,**clocks}
    assert all(0<=clocks[k]<=native[k] for k in clocks)
    pulse=json.loads(payload["PULSE.json"])
    assert pulse["job"]==counters and pulse["prefix_stack"]==[]
    assert all(pulse[k] is None for k in ("candidate_digest","lane","mode","pending","used"))
    assert compact["seal"]==seal and compact["outcome"]==outcome and compact["controller"]==controller
    assert compact["retained_bytes"]==size+len(seal_raw) and compact["P1_single_logs"]==checks.single_rows
    actual_by_offset={at:row for at,row in checks.trace.rows}
    assert len(compact["positive_cells"])==len(checks.positive)
    for retained, proof in zip(compact["positive_cells"],checks.positive):
        assert retained["offset"]==proof["offset"] and retained["projection"]==proof["p"]
        assert retained["changes"]==proof["changes"]
        assert retained["witness"]==actual_by_offset[proof["offset"]]["result"]["witness"]
    return {"seal":close["seal"],"charged":counters,"native":native,"booked":booked,
            "controller_io":controller,"raw_bytes":size+len(seal_raw),"rows":len(checks.trace.rows),
            "verified":dict(checks.stats),"positive":checks.positive,"single_rows":checks.single_rows,
            "projections":checks.projections}


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    output=SCRATCH/"AUDIT.json"
    assert not output.exists()
    native=Native()
    begin=native.sample()
    from lcl.verify import verify_certificate
    reader=Reader()
    assert blob(reader.read(ROOT/"lcl/verify.py"))==CHECKER
    rf=reader.read(DOC/"SOURCE_FREEZE.json")
    rr=reader.read(DOC/"RELEASE.json")
    assert sha(rf)==FREEZE and sha(rr)==RELEASE
    frozen,released=json.loads(rf),json.loads(rr)
    assert frozen["group"]==released["group"]==GROUP.name and released["cases"]==list(CASES)
    assert released["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED" and released["envelope"]=="I"
    assert len(released["files"])==7 and released["files"]["SOURCE_FREEZE.json"]==FREEZE
    for name,identity in released["files"].items():
        assert Path(name).name==name and (name=="SOURCE_FREEZE.json" or sha(reader.read(DOC/name))==identity)
    for name,identity in frozen["environment"]["sources"].items():
        path=(ROOT/name).resolve()
        assert path.is_relative_to(ROOT) and sha(reader.read(path))==identity
    prior=reader.read(DOC/"FROZEN_ROSTER.json")
    assert sha(prior)==ROSTER
    registration=json.loads(prior)
    assert list(registration)==list(CASES)
    jc=reader.read(GROUP/"JOURNAL.jsonl")
    journal=[json.loads(row) for row in jc.splitlines()]
    assert len(journal)==2*len(CASES)
    compact=json.loads(reader.read(DOC/"RESULTS.json"))
    assert compact["journal"]==journal
    binding=dict(freeze=FREEZE,release=RELEASE)
    reports={case:audit_case(case,registration[case],binding,journal[2*i:2*i+2],reader,verify_certificate,
                             compact["cases"][case]) for i,case in enumerate(CASES)}
    examined,charged=Counter(),Counter()
    for report in reports.values():
        examined.update(report["verified"])
        examined.update(raw_bytes=report["raw_bytes"],rows=report["rows"])
        charged.update(report["charged"])
    assert charged["attempts"]==6 and all(charged[k]<=6*CAPS[k] for k in ("events","ops","states"))
    assert examined["source_fiber_POSITIVE"]==27 and examined["P1_positive"]==6 and examined["P2_positive"]==2
    assert examined["P2_released"]==examined["coincident_positive_stop"]==2 and examined["P2_unvisited"]==4
    assert examined["P1_logs"]==36
    for key,count in {"retained_P1_positive_cells":6,"retained_P2_positive_cells":2,
                      "P2_releases":2,"distinct_releases":0,"positive_unguarded_sources":27,"complete_P1_jobs":6,
                      "initial_sealed_jobs":6,"invalidations":0,"reruns":0,"numerical_promotions":0}.items():
        assert compact["manifest_science"][key]==count
    source_id=sha(reader.read(Path(__file__)))
    receipt={"status":"PASS_RETAINED_SCOPE","binding":binding,"roster_sha256":ROSTER,"checker_git_blob":CHECKER,
             "script_sha256":source_id,"journal_sha256":sha(jc),"verified":examined,"charged":charged,
             "cases":reports,"scope":"Exact retained positive certificates and actual closure/accounting receipts. "
                     "DP tallies and tiling prefix ordinals checked arithmetically without candidate or DP replay. "
                     "No independent nonfinding, global exhaustion or science promotion.",
             "native_before":begin,"native_before_receipt":native.sample(),"logical_input_bytes":reader.total}
    data=canon(receipt)
    assert len(data)<=MIB
    with output.open("xb") as stream:
        assert stream.write(data)==len(data)
    print(json.dumps(dict(receipt_bytes=len(data),receipt_sha256=sha(data),script_sha256=source_id,
                          verified=examined,charged=charged,logical=reader.total,
                          native_before=begin,native_after=native.sample(),
                          witnesses={c:r["positive"] for c,r in reports.items()}),sort_keys=True))


if __name__=="__main__":
    main()
