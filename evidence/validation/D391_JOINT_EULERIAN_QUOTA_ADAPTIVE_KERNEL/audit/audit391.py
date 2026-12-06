"""D391 independent retained-only audit. No investigation worker/producer imports."""

from collections import Counter, deque
from hashlib import sha1, sha256
from pathlib import Path
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL"
SCRATCH = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from lcl.verify import verify_certificate
from support366 import Native

CASES = list("ABCDEFGH")
ROSTER_SHA = "ba63ba94db937feda4ecf627c1203248a160aaa456e3c92c29bb9ec9c1b913af"
CHECKER_BLOB = "d008f35f0843e1a5c770db3e7f42ed7d987360d7"
MIB, GIB = 2**20,2**30
DOCUMENTARY_OUTPUT_LIMIT = 16*MIB


def canonical(value, newline=False):
    text=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False)
    return (text+("\n" if newline else "")).encode("utf-8")


def sha(value, newline=False):
    return sha256(canonical(value,newline)).hexdigest()


def sha_shape(ident):
    assert isinstance(ident,str) and len(ident)==64 and set(ident)<=set("0123456789abcdef"),ident


def blob_digest(raw):
    return sha1(f"blob {len(raw)}\0".encode("ascii")+raw).hexdigest()


def edge(u,v):
    assert u!=v,(u,v)
    return tuple(sorted((u,v)))


class EvidenceReader:
    def __init__(self,input_limit):
        self.input_limit=input_limit
        self.bytes_read=0

    def reserve(self,path,ceiling):
        size=path.stat().st_size
        assert 0<size<=ceiling and self.bytes_read+size<=self.input_limit,(path,size,self.bytes_read)
        self.bytes_read+=size
        return size

    def read(self,path,ceiling=MIB):
        size=self.reserve(path,ceiling)
        data=path.read_bytes()
        assert len(data)==size,path
        return data

    def json(self,path,ceiling=MIB):
        data=self.read(path,ceiling)
        return json.loads(data),{"bytes":len(data),"sha256":sha256(data).hexdigest()}

    def events(self,path,receipt,ceiling):
        size=self.reserve(path,ceiling)
        assert size==receipt["bytes"]
        cursor=0
        hasher=sha256()
        with path.open("rb") as stream:
            while data:=stream.readline(MIB+1):
                assert data.endswith(b"\n") and len(data)<=MIB,path
                hasher.update(data)
                yield cursor, json.loads(data), sha256(data).hexdigest()
                cursor+=len(data)
        assert cursor==size and hasher.hexdigest()==receipt["sha256"],path


def within(record,limits):
    for key,cap in limits.items():
        value=record[key]
        assert type(value) in (int,float) and 0<=value<=cap,(key,value,cap)
        if key in {"attempts","events","states","ops","read","write","raw"}:
            assert type(value) is int,(key,value)


def induced(graph,names):
    subset=set(names)
    assert subset<=set(graph["vertices"])
    return {"vertices":sorted(subset),"edges":[e for e in graph["edges"] if set(e)<=subset]}


def adjacency(graph):
    neighbors={v:set() for v in graph["vertices"]}
    assert len(neighbors)==len(graph["vertices"])
    for u,v in graph["edges"]:
        assert u!=v and v not in neighbors[u]
        neighbors[u].add(v)
        neighbors[v].add(u)
    assert len(graph["edges"])+1==len(neighbors)
    chain=[min(neighbors)]
    reached=set(chain)
    for u in chain:
        for v in neighbors[u]-reached:
            reached.add(v)
            chain.append(v)
    assert reached==neighbors.keys()
    return neighbors


def frozen_case(row):
    target=row["target"]
    names=target["vertices"]
    edges=target["edges"]
    assert names==sorted(names) and edges==sorted(edges) and all(e==sorted(e) for e in edges)
    assert sha(target,newline=True)==row["digest"]
    attached=adjacency(target)
    names_set=set(names)
    spine=row["spine"]
    assert set(spine)<=names_set and len(spine)==len(set(spine))
    assert all(v in attached[u] for u,v in zip(spine,spine[1:]))
    assigned=set(spine)
    accounted={edge(u,v) for u,v in zip(spine,spine[1:])}
    for host,directs in row["directs"].items():
        assert host in spine and directs and not (assigned&set(directs))
        assert all(attached[v]=={host} for v in directs)
        assigned|=set(directs)
        accounted.update(edge(host,v) for v in directs)
    for branch in row["branches"]:
        center,leaf_set,host=branch["center"],set(branch["leaves"]),branch["host"]
        assert host in spine and leaf_set and not (assigned&({center}|leaf_set))
        assert attached[center]=={host}|leaf_set and all(attached[v]=={center} for v in leaf_set)
        assigned|={center}|leaf_set
        accounted.add(edge(host,center))
        accounted.update(edge(center,v) for v in leaf_set)
    assert assigned==names_set and accounted==set(map(tuple,edges))
    expected={}
    leaves={v for v,x in attached.items() if len(x)==1}
    for i,u in enumerate(sorted(leaves)):
        expected[(u,)]= "single"
        for v in sorted(leaves)[i+1:]:
            expected[(u,v)]="two-leaves"
        v,=attached[u]
        if len(attached[v])==2:
            expected[edge(u,v)]="terminal-arm"
    actual={tuple(log["removed"]):log["kind"] for log in row["logs"]}
    assert list(actual)==sorted(actual,key=lambda log:(len(log),log)) and actual==expected
    return attached,actual


def weight_inventory(graph,labels):
    assert set(labels)==set(graph["vertices"]) and all(type(x) is int for x in labels.values())
    m=len(graph["edges"])
    assert sorted(labels.values())==list(range(m+1)),labels
    result={tuple(e):abs(labels[e[0]]-labels[e[1]]) for e in graph["edges"]}
    assert sorted(result.values())==list(range(1,m+1)),(graph,labels,result)
    return result


def check_original(graph,labels):
    actual=weight_inventory(graph,labels)
    check=verify_certificate(graph,labels,sha(graph))
    assert check["valid"],check
    return actual


def cut_model(graph,labels,cut):
    """Recompute high/low sets on physical edges and cut-facing coordinates."""
    assert type(cut) is int and 0<=cut<=len(labels)
    full=weight_inventory(graph,labels)
    bank={v:int(x>=cut) for v,x in labels.items()}
    offset={v:x-cut if bank[v] else cut-1-x for v,x in labels.items()}
    F=sorted(e for e in full if bank[e[0]]==bank[e[1]])
    low=sorted(full[e] for e in F)
    odd=[d for d in low if d%2]
    even=[d for d in low if not d%2]
    a,b=len(odd),len(even)
    assert odd==list(range(1,2*a,2)) and even==list(range(2,2*b+1,2)),(cut,F,low)
    return {"bank":bank,"offset":offset,"F":F,"a":a,"b":b,
            "size":[sum(not right for right in bank.values()),sum(bank.values())]}


def log_graph(frozen,removed,kind,registered):
    log=tuple(removed)
    assert log in registered and registered[log]==kind
    target=frozen["target"]
    source=induced(target,set(target["vertices"])-set(removed))
    adjacency(source)
    return source


def rank_gap(source_labels,cuts,ordered_names):
    assert len(cuts)==len(ordered_names) and all(type(x) is int for x in cuts)
    assert cuts==sorted(cuts) and all(0<=x<=len(source_labels) for x in cuts)
    assert len(set(ordered_names))==len(ordered_names) and not (source_labels.keys()&set(ordered_names))
    patched={v:x+sum(site<=x for site in cuts) for v,x in source_labels.items()}
    patched.update({v:c+i for i,(v,c) in enumerate(zip(ordered_names,cuts,strict=True))})
    assert sorted(patched.values())==list(range(len(patched)))
    return patched

def seed_check(row,seed):
    spine=row["spine"]
    mask=seed["mask"]
    counts=seed["direct_counts"]
    assert type(mask) is int and 0<=mask<1<<len(row["branches"])
    assert set(counts)==set(row["directs"]) and type(seed["reverse"]) is bool
    required=set(spine)
    active_branches=[]
    for i,branch in enumerate(row["branches"]):
        if mask&(1<<i):
            required.add(branch["center"])
        else:
            active_branches.append(branch)
    for v,run in row["directs"].items():
        n=counts[v]
        assert type(n) is int and 0<=n<=len(run)
        required.update(run[:n])
    fixed=mask==0 and all(counts[v]==len(run) for v,run in row["directs"].items())
    assert seed["fixed"] is fixed and seed["kernel"]==sorted(required)
    demand=set(row["target"]["vertices"])-required
    assert 2<=len(demand)<=8 and len(demand)%2==0
    adjacency0=adjacency(induced(row["target"],required))
    ordered=spine[::-1] if seed["reverse"] else spine
    lower,upper=[ordered[0]],[]
    for i,v in enumerate(ordered):
        current=sorted(adjacency0[v]-set(spine))
        if i+1<len(ordered):
            current.append(ordered[i+1])
        (upper if i%2==0 else lower).extend(current)
    labels={v:i for i,v in enumerate(lower)}|{v:len(required)-1-i for i,v in enumerate(upper)}
    assert seed["labels"]==labels and seed["cut"]==len(lower)
    model=cut_model(induced(row["target"],required),labels,seed["cut"])
    assert not model["a"] and not model["b"]
    true_arms={branch["center"]:(branch["host"],branch["leaves"][0]) for branch in active_branches}
    return labels,seed["cut"],true_arms


def parent_leaves(row):
    parents={v:u for u,vs in row["directs"].items() for v in vs}
    parents.update({v:b["center"] for b in row["branches"] for v in b["leaves"]})
    return parents


def arm_step(row,f,c,arms,center,declared=None):
    host,leaf=arms[center]
    source=induced(row["target"],f)
    model=cut_model(source,f,c)
    b=model["b"]
    assert model["a"]==0 and host in f and center not in f and leaf not in f
    facing=model["offset"][host]
    assert facing in {2*b,2*b+1},(host,center,f,c,b)
    opposite=facing==2*b
    side=model["bank"][host]^opposite
    on_sides=[center,leaf] if side==0 else [leaf,center]
    exact={"type":"arm","host":host,"ordered":on_sides,"cut":c,"a":0,"b":b,
           "born_center":center,"born_bank":side}
    if declared is not None:
        assert declared==exact,(declared,exact)
    assert edge(center,leaf) in set(map(tuple,row["target"]["edges"]))
    assert edge(center,host) in set(map(tuple,row["target"]["edges"]))
    patched=rank_gap(f,[c,c],on_sides)
    weights=weight_inventory(induced(row["target"],patched),patched)
    assert weights[edge(center,leaf)]==1 and weights[edge(center,host)]==2*b+2
    after=cut_model(induced(row["target"],patched),patched,c+1)
    assert (after["a"],after["b"])==(0,b+int(not opposite))
    return patched,c+1,exact


def arrival_context(row,seed,arm_steps):
    f,c,arms=seed_check(row,seed)
    order=[]
    for step in arm_steps:
        center=step["born_center"]
        assert center in arms and center not in order
        order.append(center)
        f,c,_=arm_step(row,f,c,arms,center,step)
    assert set(order)==set(arms)
    assert f.keys() < set(row["target"]["vertices"])
    parents=parent_leaves(row)
    hosts={v:parents[v] for v in sorted(set(row["target"]["vertices"])-f.keys())}
    model=cut_model(induced(row["target"],f),f,c)
    assert not model["a"] and all(u in f for u in hosts.values())
    x={u:model["offset"][u] for u in set(hosts.values())}
    side={u:model["bank"][u] for u in x}
    return {"seed":seed,"arm_history":arm_steps,"leaf_seed_labels":f,"leaf_seed_cut":c,
            "b":model["b"],"host_offsets":x,"host_banks":side,"leaf_hosts":hosts}


def parity_total(context):
    return sum(context["host_banks"][u]^(context["host_offsets"][u]%2)
               for u in context["leaf_hosts"].values())


def history_check(row,proof):
    history=proof["history"]
    seed,steps=history["seed"],history["steps"]
    f,c,arms=seed_check(row,seed)
    parents=parent_leaves(row)
    nleaf=0
    used=set()
    final_pre=None
    for step in steps:
        assert step["cut"]==c
        final_pre=f
        if step["type"]=="arm":
            center=step["born_center"]
            assert nleaf==0 and center in arms and center not in used
            used.add(center)
            f,c,_=arm_step(row,f,c,arms,center,step)
            continue
        assert step["type"]=="leaves" and used==set(arms)
        assert len(set(step["ordered"]))==len(set(step["roles"]))==2
        assert set(step["ordered"])==set(step["roles"])
        assert not (f.keys()&set(step["roles"]))
        odd,even=step["roles"]
        assert parents[odd] in f and parents[even] in f
        part=cut_model(induced(row["target"],f),f,c)
        a,b=part["a"],part["b"]
        assert (step["a"],step["b"])==(a,b)
        assert step["phase"]==[nleaf-a-b,b-a]
        patched=rank_gap(f,[c,c],step["ordered"])
        graph=induced(row["target"],patched)
        weights=weight_inventory(graph,patched)
        assert weights[edge(parents[odd],odd)]==2*a+1
        assert weights[edge(parents[even],even)]==2*b+2
        after=cut_model(graph,patched,c+1)
        A,B=after["a"],after["b"]
        new_banks=after["bank"]
        assert A==a+int(new_banks[parents[odd]]==new_banks[odd])
        assert B==b+int(new_banks[parents[even]]==new_banks[even])
        nleaf+=1
        assert step["next_phase"]==[nleaf-A-B,B-A]
        f,c=patched,c+1
    assert steps and used==set(arms)
    assert proof["source"]==final_pre and proof["target"]==f
    assert proof["cuts"]==[steps[-1]["cut"]]*2 and proof["ordered_gap_names"]==steps[-1]["ordered"]
    return {"fixed":seed["fixed"],"mask":seed["mask"],"reverse":seed["reverse"],
            "kernel_order":len(seed["kernel"]),"direct_counts":seed["direct_counts"],
            "arms":len(used),"leaf_pairs":nleaf,"last_step":steps[-1]}


def witness_check(row,proof,lane,registered):
    source=log_graph(row,proof["removed"],proof["kind"],registered)
    assert source==proof["source_graph"] and sha(source,newline=True)==proof["source_identity"]
    old=proof["source"]
    new=proof["target"]
    assert set(proof["removed"])==set(proof["ordered_gap_names"])
    assert rank_gap(old,proof["cuts"],proof["ordered_gap_names"])==new
    old_weights=check_original(source,old)
    new_weights=check_original(row["target"],new)
    if lane=="P":
        past=history_check(row,proof)
    else:
        assert proof["history"] is None
        maximum,=[(u,v) for (u,v),d in old_weights.items() if d==len(old_weights)]
        assert [old[v] for v in maximum]==[0,len(old_weights)]
        past=None
    return {"removed":proof["removed"],"kind":proof["kind"],"cuts":proof["cuts"],
            "ordered_gap_names":proof["ordered_gap_names"],"history_summary":past,
            "source_differences":len(old_weights),"target_differences":len(new_weights),
            "digest":sha(proof,newline=True)}


def euler_obstruction(start, edges):
    if not edges:
        return None
    adjacent={}
    degrees=Counter()
    for lo,hi in edges:
        assert lo!=hi
        adjacent.setdefault(lo,set()).add(hi)
        adjacent.setdefault(hi,set()).add(lo)
        degrees.update((lo,hi))
    queue=[start]
    connected={start}
    for p in queue:
        for q in adjacent.get(p,set())-connected:
            queue.append(q)
            connected.add(q)
    if len(connected)!=len(adjacent) or start not in adjacent:
        return "disconnected"
    odds={v for v,count in degrees.items() if count%2}
    if odds and (len(odds)!=2 or start not in odds):
        return "endpoint-parity"
    return None


def phase_edge(x,s,y,t):
    assert s^(x%2)==t^(y%2)
    if s!=t:
        eta=-(x+y+1)//2
        delta=(y-x-1)//2
        return (eta,delta),(eta+1,delta)
    eta=-(x+y)//2
    delta=(y-x-2)//2
    return (eta,delta),(eta,delta+1)


CONTEXT=("seed","arm_history","leaf_seed_labels","leaf_seed_cut","b","host_offsets","host_banks","leaf_hosts")


def check_context(frozen,detail):
    context=arrival_context(frozen,detail["seed"],detail["arm_history"])
    assert all(context[k]==detail[k] for k in CONTEXT),(context,detail)
    return context


def signature(context):
    return sha([context["host_offsets"],context["host_banks"],context["b"]],newline=True)


def check_mechanism(row,frozen):
    reason=row["reason"]
    if reason.startswith("arm-"):
        f,c,arms=seed_check(frozen,row["seed"])
        offsets=cut_model(induced(frozen["target"],f),f,c)["offset"]
        lines=[((-offsets[u],0),(1-offsets[u],0)) for u,_ in arms.values()]
        assert json.loads(canonical(lines))==row["arm_edges"]
        assert "arm-"+str(euler_obstruction((0,0),lines))==reason
    elif reason=="distinct-born-state":
        a,b=(check_context(frozen,row[k]) for k in ("first","second"))
        assert a["seed"]==b["seed"] and signature(a)!=signature(b)
    elif reason=="host-type-parity":
        context=check_context(frozen,row)
        assert parity_total(context)%2==1
    else:
        assert reason in {"leaf-disconnected","leaf-endpoint-parity"}
        ctx=check_context(frozen,row)
        roles=row["ordered_roles"]
        hosts=ctx["leaf_hosts"]
        assert sorted(v for pair in roles for v in pair)==sorted(hosts)
        x,s=ctx["host_offsets"],ctx["host_banks"]
        lines=[phase_edge(x[hosts[u]],s[hosts[u]],x[hosts[v]],s[hosts[v]]) for u,v in roles]
        assert json.loads(canonical(lines))==row["edges"]
        assert "leaf-"+str(euler_obstruction((-ctx["b"],ctx["b"]),lines))==reason

LANES=("P","G")
FILES={"EVENTS.jsonl","PULSE.json","OUTCOME.json"}
GATES={"SOURCE_FREEZE.json","CONTROL_RECEIPT.json","STOP_RECEIPT.json","ADMISSION.md",
       "MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md","ORIGINAL_REVIEW.json"}
LIMITS={
 "P":dict(attempts=1,events=10_000_000,states=2_000_000,ops=2_000_000_000,cpu=180,wall=270),
 "G":dict(attempts=1,events=500_000_000,states=125_000_000,ops=150_000_000_000,cpu=3600,wall=5400),
 "job":dict(attempts=2,events=510_000_000,states=127_000_000,ops=152_000_000_000,
            cpu=3780,wall=5670,read=512*MIB,write=512*MIB,raw=64*MIB),
}


class PReceipt:
    def __init__(self,frozen):
        self.frozen=frozen
        self.notes={}
        self.contexts={}
        self.signatures={}
        self.active=None
        self.counts=Counter()
        self.parity={}
        self.blocks=[]
        self.orders={}
        self.signature_offsets={}
        self.outcomes={}

    def event(self,row,offset):
        kind=row["event"]
        if kind=="born_signature":
            ctx=check_context(self.frozen,row)
            a,b=sha(ctx["seed"],newline=True),signature(ctx)
            assert (a,b)==(row["seed_id"],row["signature_id"])
            seen=self.signatures.setdefault(a,[])
            assert b not in seen and row["signature_index"]==len(seen)
            seen.append(b)
            self.contexts[a,b]=ctx
            self.signature_offsets[a,b]=offset
            assert row["kind"]==("fixed" if ctx["seed"]["fixed"] else "adaptive")
            self.counts["born_signatures"]+=1
        elif kind=="leaf_arrival":
            assert self.active is None
            key=row["seed_id"],row["signature_id"]
            ctx=self.contexts[key]
            assert self.signatures[key[0]][row["signature_index"]]==key[1]
            f,c,arms=seed_check(self.frozen,ctx["seed"])
            actual_order=row["arm_order"]
            assert len(actual_order)==len(arms) and set(actual_order)==set(arms)
            steps=[]
            for center in actual_order:
                f,c,s=arm_step(self.frozen,f,c,arms,center)
                steps.append(s)
            independent=arrival_context(self.frozen,ctx["seed"],steps)
            assert signature(independent)==key[1]
            for p in ("host_offsets","host_banks","leaf_hosts","b"):
                assert independent[p]==ctx[p]
            self.counts["arrivals"]+=1
            assert row["arrival"]==self.counts["arrivals"]
            self.active=row["arrival"]
            self.parity[self.active]=parity_total(independent)%2
            self.orders[self.active]=(key,list(actual_order),offset)
        elif kind=="leaf_outcome":
            assert row["arrival"]==self.active
            state=row["status"]
            assert state in {"HOST_TYPE_PARITY","EXHAUSTED","POSITIVE"}
            assert (state=="HOST_TYPE_PARITY")==bool(self.parity[self.active])
            self.outcomes[self.active]=state
            self.counts[state]+=1
            self.active=None
        elif kind=="mechanism":
            mark=row["kind"],row["reason"]
            assert "/".join(mark) not in self.notes
            check_mechanism(row,self.frozen)
            self.notes["/".join(mark)]=offset
        elif kind=="kernel_block":
            scope,state=row["kind"],row["status"]
            assert scope in {"fixed","adaptive"} and state in {"POSITIVE","EXHAUSTED"}
            assert self.active is None
            assert (scope=="fixed" and not self.blocks) or (scope=="adaptive" and self.blocks==[("fixed","EXHAUSTED")])
            self.blocks.append((scope,state))
        else:
            raise ValueError(("unexpected P record",row))

    def finish(self,status,tally,positive):
        if status!="INCOMPLETE":
            assert self.active is None and self.blocks
            assert self.blocks[-1][1]==status
            verified=tally["statistics"]
            assert verified.get("arm-trails",0)==self.counts["arrivals"]==verified.get("leaf-arrivals",0)
            assert verified.get("host-type-parity",0)==self.counts["HOST_TYPE_PARITY"]
            assert sum(self.counts[x] for x in ("HOST_TYPE_PARITY","EXHAUSTED","POSITIVE"))==self.counts["arrivals"]
            expect=int(bool(positive and positive["history_summary"]["leaf_pairs"]))
            assert self.counts["POSITIVE"]==expect
            assert all(verified.get(mark.split("/")[1],0)>0 for mark in self.notes)
        compact=[]
        for key,ctx in self.contexts.items():
            compact.append({"seed_id":key[0],"signature_id":key[1],"raw_offset":self.signature_offsets[key],
                            "kind":"fixed" if ctx["seed"]["fixed"] else "adaptive",
                            "arm_order":[s["born_center"] for s in ctx["arm_history"]],
                            "offsets":ctx["host_offsets"],"banks":ctx["host_banks"],
                            "leaf_hosts":ctx["leaf_hosts"],"b":ctx["b"],
                            "arrivals":[{"arrival":i,"arm_order":order,"raw_offset":raw,
                                         "outcome":self.outcomes.get(i,"RETAINED_PARTIAL")}
                                        for i,(sig,order,raw) in self.orders.items() if sig==key]})
        return {"blocks":self.blocks,"counts":dict(self.counts),"first_mechanism_raw_offsets":self.notes,
                "distinct_seeds_at_leaf_stage":len(self.signatures),
                "multi_signature_seeds":sum(len(s)>1 for s in self.signatures.values()),
                "distinct_signature_examples":compact[:32],"pending_arrival":self.active}


def controller_seal(case,base,controller,reader):
    assert controller["event"]=="sealed" and controller["case"]==case
    seal,identity=reader.json(base/"SEAL.json")
    assert identity["sha256"]==controller["seal"]
    assert seal["case"]==case and set(seal["files"])==FILES
    out,out_id=reader.json(base/"OUTCOME.json")
    pulse,pulse_id=reader.json(base/"PULSE.json",2048)
    assert set(out["lanes"])==set(out["lane_counters"])==set(LANES) and out["case"]==case
    assert seal["files"]["OUTCOME.json"]==out_id and seal["files"]["PULSE.json"]==pulse_id
    content=sum(item["bytes"] for item in seal["files"].values())
    raw=content+identity["bytes"]
    assert raw<=LIMITS["job"]["raw"]
    actual,booked=seal["native"],seal["booked"]
    native_caps={key:LIMITS["job"][key] for key in ("read","write","cpu","wall")}
    within(actual,native_caps)
    within(booked,native_caps)
    assert actual["memory_limit"]==booked["memory_limit"]==GIB
    assert actual["active_process_limit"]==booked["active_process_limit"]==1
    assert 0<actual["peak_commit"]==booked["peak_commit"]<=GIB
    assert booked["read"]==actual["read"]+content+MIB and booked["write"]==actual["write"]+MIB
    assert all(abs(booked[key]-actual[key]-1)<1e-7 for key in ("cpu","wall"))
    for key in ("read","write"):
        prior=controller["controller_io"][key]
        assert type(prior) is int and 0<=prior<=112*MIB and booked[key]+prior<=LIMITS["job"][key]
    assert type(controller["poll"]["booked_bytes"]) is int and 0<=controller["poll"]["booked_bytes"]<=40*MIB
    assert pulse["job"]==out["counters"]
    assert all(pulse[k] is None for k in ("mode","lane","used","pending","candidate_digest")) and pulse["prefix_stack"]==[]
    stream=reader.events(base/"EVENTS.jsonl",seal["files"]["EVENTS.jsonl"],LIMITS["job"]["raw"])
    return out,stream,{"seal":identity,"raw_bytes":raw,"native":actual,"booked":booked,"controller":controller}


def audit_one(case,frozen,base,controller,reader,refs):
    _,registered=frozen_case(frozen)
    out,records,report=controller_seal(case,base,controller,reader)
    binds={"target":frozen["digest"],"logs":sha(frozen["logs"],newline=True),**refs}
    assert out["bindings"]==binds
    offset,row,_=next(records)
    assert offset==0 and row=={"event":"frozen_original","case":case,"bindings":binds}
    p_observation=PReceipt(frozen)
    positive={}
    active=None
    finished={}
    gate=None
    visited=[]
    complete=[]
    incomplete_log=None
    g_logits=None
    nrows=1
    event_type_counts=Counter({"frozen_original":1})
    for offset,row,row_hash in records:
        nrows+=1
        kind=row["event"]
        event_type_counts[kind]+=1
        if kind=="g_gate":
            assert gate is None and active is None
            p=out["lanes"]["P"]
            assert (p["status"]=="UNVISITED") or finished["P"]==p
            expected=dict(case=case,target=binds["target"],**refs,p_status=p["status"],p_receipt=sha(p,newline=True))
            allowed=(p["status"]=="EXHAUSTED" and p["tally"] is not None and p["tally"]["witness"] is None
                     and p["measurement"]["within_time"] is True)
            expected.update(event="g_gate",eligible=allowed)
            assert row==out["g_gate"]==expected and row_hash==sha(expected,newline=True)
            gate={"receipt":row,"committed_row_sha256":row_hash,"raw_offset":offset}
            continue
        lane=row["lane"]
        assert lane in LANES
        if kind=="attempt_start":
            assert active is None and lane not in finished
            assert (lane=="P" and gate is None) or (lane=="G" and gate and gate["receipt"]["eligible"])
            active=lane
        elif kind=="attempt_finish":
            assert active==lane
            terminal={k:v for k,v in row.items() if k not in {"event","lane"}}
            assert out["lanes"][lane]==terminal
            measured=terminal["measurement"]
            within(measured,{k:v for k,v in LIMITS[lane].items() if k!="attempts"})
            assert measured["within_time"] is True
            sha_shape(measured["digest"])
            state,tally=terminal["status"],terminal["tally"]
            if state=="INCOMPLETE":
                assert tally is None and isinstance(terminal["reason"],str)
                if lane=="G" and visited and len(complete)<len(visited) and lane not in positive:
                    incomplete_log=visited[-1]["index"]
                if lane=="G" and measured["pending"] is not None:
                    waiting=measured["pending"]
                    i=waiting["log"]
                    assert 0<=i<len(frozen["logs"])
                    assert waiting["removed"]==frozen["logs"][i]["removed"]
                    if "anchor" in waiting:
                        q=induced(frozen["target"],set(frozen["target"]["vertices"])-set(waiting["removed"]))
                        assert waiting["anchor"] in q["edges"]
            else:
                assert state in {"EXHAUSTED","POSITIVE"} and terminal["reason"] is None
                assert (lane in positive)==(state=="POSITIVE")
                assert tally["witness"]==(positive[lane]["digest"] if lane in positive else None)
                if lane=="G":
                    positive_log=positive[lane]["registration_index"] if lane in positive else None
                    total=len(frozen["logs"])
                    assert tally["completed_logs"]==len(complete)
                    assert tally.get("positive_log")==positive_log
                    assert tally["unvisited_logs"]==(total-positive_log-1 if positive_log is not None else 0)
                    assert positive_log is not None or len(complete)==total
            if lane=="P":
                p_report=p_observation.finish(state,tally,positive.get("P"))
            finished[lane]=terminal
            active=None
        elif kind=="witness":
            assert active==lane and lane not in positive
            proof=witness_check(frozen,row["certificate"],lane,registered)
            idx=next(i for i,form in enumerate(frozen["logs"]) if form["removed"]==proof["removed"])
            proof.update(registration_index=idx,raw_offset=offset)
            if lane=="G":
                assert visited and visited[-1]["index"]==idx and len(complete)==len(visited)-1
            positive[lane]=proof
        elif kind=="log_visit":
            assert active==lane=="G" and "G" not in positive
            i=row["index"]
            assert i==len(visited)==len(complete) and 0<=i<len(frozen["logs"])
            form=frozen["logs"][i]
            assert row["removed"]==form["removed"] and row["kind"]==form["kind"]
            visited.append({"index":i,**form,"raw_offset":offset})
        elif kind=="log_complete":
            assert active==lane=="G" and "G" not in positive
            assert visited and row["index"]==visited[-1]["index"]==len(complete)
            complete.append({"index":row["index"],"raw_offset":offset})
        else:
            assert active==lane=="P"
            p_observation.event(row,offset)
    assert active is None and gate is not None
    counters=dict(attempts=len(finished),events=0,states=0,ops=0)
    scopes={}
    for lane in LANES:
        state=out["lanes"][lane]
        if lane in finished:
            actual=state["measurement"]
            assert out["lane_counters"][lane]=={"attempts":1,**{k:actual[k] for k in ("events","states","ops","cpu","wall")}}
            for k in ("events","states","ops"):
                counters[k]+=actual[k]
        else:
            assert state["status"]=="UNVISITED" and state["tally"] is None and state["measurement"] is None
            assert all(n==0 for n in out["lane_counters"][lane].values()) and isinstance(state["reason"],str)
        scopes[lane]=state["status"]
    if not gate["receipt"]["eligible"]:
        assert scopes["G"]=="UNVISITED" and out["lanes"]["G"]["reason"]=="P-"+scopes["P"]
    assert counters==out["counters"]
    within(counters,{k:LIMITS["job"][k] for k in counters})
    g_logits={"visited":visited,"completed":complete,"incomplete_log":incomplete_log,
              "unvisited_indices":list(range(len(visited),len(frozen["logs"]))),
              "reason":out["lanes"]["G"]["reason"]}
    return {**report,"ordinal_event_rows":nrows,"event_types":dict(event_type_counts),
            "binding":binds,"lane_status":scopes,"audit_counters":counters,
            "lanes":out["lanes"],"positives":positive,"g_gate":gate,"G_log_account":g_logits,
            "P_structure":p_report if "P" in finished else None}

def main(group_id,output,freeze_id,release_id):
    assert not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert group_id.startswith("d391-") and all(c.isalnum() or c=="-" for c in group_id)
    assert output.resolve().parent==SCRATCH and not output.exists()
    group=(ROOT/"runs"/group_id).resolve()
    assert group.is_relative_to(ROOT/"runs") and group.is_dir()
    assert shutil.disk_usage(ROOT).free>=24*GIB
    native=Native()
    before=native.sample()
    reader=EvidenceReader(8*LIMITS["job"]["raw"]+16*MIB)
    check=reader.read(ROOT/"lcl/verify.py")
    assert CHECKER_BLOB in {blob_digest(check),blob_digest(check.replace(b"\r\n",b"\n"))}
    roster,roster_id=reader.json(DOC/"FROZEN_ROSTER.json")
    assert roster_id=={"bytes":15130,"sha256":ROSTER_SHA} and sorted(roster)==CASES
    assert sum(len(row["logs"]) for row in roster.values())==191
    freeze,frozen_id=reader.json(DOC/"SOURCE_FREEZE.json")
    release,release_receipt=reader.json(DOC/"RELEASE.json")
    assert (frozen_id["sha256"],release_receipt["sha256"])==(freeze_id,release_id)
    assert freeze["group"]==release["group"]==group_id and freeze["limits"]==LIMITS
    assert freeze["environment"]["sources"][(DOC/"FROZEN_ROSTER.json").relative_to(ROOT).as_posix()]==ROSTER_SHA
    assert release["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED" and release["envelope"]=="I"
    assert release["cases"]==CASES and set(release["files"])==GATES
    assert release["files"]["SOURCE_FREEZE.json"]==freeze_id
    for name,wanted in release["files"].items():
        if name!="SOURCE_FREEZE.json":
            assert sha256(reader.read(DOC/name)).hexdigest()==wanted,name
    journal_raw=reader.read(group/"JOURNAL.jsonl")
    assert journal_raw.endswith(b"\n")
    journal=[json.loads(raw) for raw in journal_raw.splitlines()]
    assert 0<len(journal)<=2*len(CASES)
    reports={}
    unknown_release=None
    bindings={"freeze":freeze_id,"release":release_id}
    for i in range(0,len(journal),2):
        case=CASES[i//2]
        assert journal[i]==dict(event="book",case=case,**bindings)
        if i+1==len(journal):
            unknown_release={"case":case,"event":"missing_close_book"}
            break
        end=journal[i+1]
        assert end["case"]==case
        if end["event"]=="unsealed":
            assert i+2==len(journal)
            unknown_release=end
            break
        base=(group/case).resolve()
        assert base.is_relative_to(group) and end["event"]=="sealed"
        assert all((base/name).resolve().is_relative_to(base) for name in (*FILES,"SEAL.json"))
        reports[case]=audit_one(case,roster[case],base,end,reader,bindings)
    unvisited=[key for key in CASES if key not in reports and (unknown_release is None or unknown_release["case"]!=key)]
    states=Counter()
    totals=Counter()
    science=Counter()
    docs={}
    for name,r in reports.items():
        states.update(f"{lane}/{status}" for lane,status in r["lane_status"].items())
        totals.update(r["audit_counters"])
        science.update(event_rows=r["ordinal_event_rows"],retained_raw_bytes=r["raw_bytes"])
        for found in r["positives"].values():
            science.update(positive_pairs=1,source_differences=found["source_differences"],
                           target_differences=found["target_differences"])
        docs[name]={"statuses":r["lane_status"],"positive":r["positives"],
                    "G_rejected":[x["index"] for x in r["G_log_account"]["completed"]],
                    "G_visited":[x["index"] for x in r["G_log_account"]["visited"]],
                    "G_unvisited":len(r["G_log_account"]["unvisited_indices"]),
                    "P_mechanisms":r["P_structure"]["first_mechanism_raw_offsets"] if r["P_structure"] else {},
                    "P_arrivals":r["P_structure"]["counts"] if r["P_structure"] else {}}
    assert totals["attempts"]<=16 and totals["events"]<=8*LIMITS["job"]["events"]
    assert totals["states"]<=8*LIMITS["job"]["states"] and totals["ops"]<=8*LIMITS["job"]["ops"]
    assert science["retained_raw_bytes"]<=8*LIMITS["job"]["raw"]
    source_hash=sha256(reader.read(Path(__file__))).hexdigest()
    result={"status":"PASS_RETAINED_SCOPE" if unknown_release is None else "RETAINED_PREFIX_ONLY",
            "review_scope":"Topology, finite saved receipts, actual named positive maps and meter. No replay, candidate search or independent negative exhaustion.",
            "authority":bindings,"roster_identity":roster_id,"unchanged_checker_git_blob":CHECKER_BLOB,
            "source_sha256":source_hash,"journal_sha256":sha256(journal_raw).hexdigest(),
            "case_reports":reports,"case_summaries":docs,"unvisited_cases":unvisited,"unsealed":unknown_release,
            "dispositions":dict(states),"counts":dict(totals),"checks":dict(science),
            "logical_inputs":reader.bytes_read,"native_before":before,"native_before_output":native.sample()}
    data=json.dumps(result,indent=2,sort_keys=True).encode("utf-8")+b"\n"
    assert len(data)<=DOCUMENTARY_OUTPUT_LIMIT
    with output.open("xb") as file:
        assert file.write(data)==len(data)
    print(json.dumps({"source_sha256":source_hash,"receipt":str(output),"receipt_sha256":sha256(data).hexdigest(),
                      "bytes":len(data),"scopes":result["dispositions"],"counts":result["counts"],
                      "checks":result["checks"],"summaries":docs,"logical":reader.bytes_read,
                      "native_before":before,"native_after_output":native.sample()},sort_keys=True))


if __name__=="__main__":
    assert len(sys.argv)==5
    main(sys.argv[1],Path(sys.argv[2]),sys.argv[3],sys.argv[4])
