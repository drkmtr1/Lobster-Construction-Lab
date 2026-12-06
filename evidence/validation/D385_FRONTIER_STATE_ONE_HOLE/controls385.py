"""Independent small fixed oracle and exact qualification fixtures only."""
from io import BytesIO
from itertools import permutations
import copy
import json
from pathlib import Path
import tempfile
import zipfile
from lcl.verify import verify_certificate
from support366 import LimitReached
from frontier385 import (LANES,U,Frontier,allocate,allowed_weights,assemble,digest,exposed_holes,
                         label_image,original,palettes,views,window)
from baseline385 import corrections,raw_seed


class Fixed:
    def __init__(self,limit=None):
        self.n=0
        self.limit=limit
    def ops(self,_):
        pass
    def event(self,*_args):
        if self.limit is not None and self.n>=self.limit:
            raise LimitReached("fixed-candidate-cap")
        self.n+=1
    def state(self,*_args):
        self.event()


def make(*args):
    g=original(*args)
    return {"graph":g,"digest":digest(g),"views":views(g)}


def oracle(g,spine,lane):
    """Completely independent route predicate over all fixed tiny literal words."""
    suffix=[]
    for i,u in enumerate(spine):
        blocked=tuple(sorted((spine[i-1],u))) if i else ("","")
        adj={x:set() for x in g["vertices"]}
        for a,b in g["edges"]:
            if (a,b)!=blocked:
                adj[a].add(b)
                adj[b].add(a)
        seen={u}
        stack=[u]
        while stack:
            a=stack.pop()
            for b in adj[a]-seen:
                seen.add(b)
                stack.append(b)
        suffix.append(seen)
    root=spine[0]
    names=[x for x in g["vertices"] if x!=root]
    count=0
    for values in permutations(range(1,len(names)+1)):
        f={root:0,**dict(zip(names,values,strict=True))}
        actual={abs(f[a]-f[b]) for a,b in g["edges"]}
        if actual!=set(range(1,len(names)+1)):
            continue
        reach={0}
        for i,u in enumerate(spine[1:],1):
            src=suffix[i]
            label={f[v]-f[u] for v in src}
            if max(label)==0:
                label={-x for x in label}
            if min(label)<0:
                continue
            weight={abs(f[a]-f[b]) for a,b in g["edges"] if a in src and b in src}
            p=len(src)-1
            unit=label==set(range(p+1)) and weight==set(range(1,p+1))
            hole=(lane=="H2" and max(label)==p+1 and len(set(range(1,p+1))-label)==1 and
                  weight<=set(range(1,p+2)) and len(weight)==p)
            if (unit or hole) and any(i-j<= (1 if lane=="U1" else 2) for j in reach):
                reach.add(i)
        if any(len(spine)-j<= (1 if lane=="U1" else 2) for j in reach):
            count+=1
    return count


def check(g,f):
    return verify_certificate(g,f,digest(g))["valid"]


def firm(rec,i,state,k,out,c,eps):
    p=rec["views"]["forward"]
    a,b=map(set,palettes(p["sizes"][i],state))
    j=i+k
    R,W=palettes(p["sizes"][j],out) if out is not None else ((),())
    z={c+eps*x for x in R}
    assert z<=a and 0 not in z and set(W)<=b
    local=window(p,i,k)
    f=allocate(local,a-z,b-set(W),c,Fixed())
    assert f is not None
    return {"i":i,"j":j,"in":state,"out":out,"c":c,"epsilon":eps,"settled":f,
            "incoming_L":sorted(a),"incoming_D":sorted(b),"outgoing_L":list(R),"outgoing_D":list(W),
            "settled_edges":local[4]+[(u,x) for u,ls in local[3].items() for x in ls],
            "quota":{u:len(ls) for u,ls in local[3].items()}}


def run(root,native,run_case,seal,gate,preread,clock,pulse,caps):
    path=make(3,(),(1,0,1))
    for d,p,t,truth in ((0,2,2,True),(0,2,3,False),(1,2,3,True),
                         (2,2,1,False),(3,2,1,True)):
        rec=make(2,(0,),(d,p,t))
        v=rec["views"]["forward"]
        seed=raw_seed(v,rec["graph"],Fixed())
        result=corrections(v,rec["graph"],seed,Fixed())
        assert (result["composition"] is not None)==truth
        if truth:
            assert check(rec["graph"],result["composition"])
    for rec,kind in ((path,"composition"),(make(3,(0,1),(0,0,1,1,1)),"composition"),
                     (make(2,(1,1,1),(1,0,1,1,1)),"reflection")):
        seed=raw_seed(rec["views"]["forward"],rec["graph"],Fixed())
        assert check(rec["graph"],corrections(rec["views"]["forward"],rec["graph"],seed,Fixed())[kind])
    repeated=make(4,(1,),(1,4,0,2,2))
    v=repeated["views"]["forward"]
    seed=raw_seed(v,repeated["graph"],Fixed())
    assert [3,2] in seed["repeated_core"]
    assert check(repeated["graph"],corrections(v,repeated["graph"],seed,Fixed())["composition"])
    bridge=make(3,(0,),(0,0,1,1))
    edge=firm(bridge,0,U,1,(1,2),4,-1)
    trail=firm(bridge,1,(1,2),2,None,0,1)
    w=assemble([edge,trail],bridge["views"]["forward"],bridge["graph"],"H2")
    assert check(bridge["graph"],w["labels"])
    assert w["holes"]==[{"frontier":1,"label":3,"label_owner":"l:b1:0","weight":2,"weight_owner":["b1","l:b1:0"]}]
    dead=make(2,(0,),(0,2,1))
    firm(dead,0,U,1,(1,2),4,-1)
    frozen=Frontier(dead["views"]["forward"],"H2",Fixed(),lambda _:None)
    assert frozen.solve(1,(1,2)) is None
    assert (1,(1,2)) in frozen.memo
    frozen.solve(1,(1,2))
    assert frozen.counts["memo_hits"]==1
    carry=make(4,(0,),(0,1,0,1,1))
    a=firm(carry,0,U,1,(2,3),6,-1)
    b=firm(carry,1,(2,3),1,(2,3),4,-1)
    z=firm(carry,2,(2,3),2,None,0,1)
    assert exposed_holes([a],carry["views"]["forward"])==exposed_holes([a,b],carry["views"]["forward"])
    assert check(carry["graph"],assemble([a,b,z],carry["views"]["forward"],carry["graph"])["labels"])
    assert 2 not in palettes(4,(2,3))[0] and 3 not in palettes(4,(2,3))[1]
    hL,hD=map(set,palettes(4,(2,3)))
    assert label_image(hL,palettes(2,(1,3))[0],2,1) is None
    assert not allowed_weights(hD,palettes(3,U)[1])
    equal=make(2,(),(2,1))
    coincident=firm(equal,0,U,1,(1,1),4,-1)
    p=exposed_holes([coincident],equal["views"]["forward"])
    assert p["label"]==3 and p["weight"]==1 and p["label_owner"] not in p["weight_owner"]
    pair=make(2,(0,),(3,2,3))
    suffix=firm(pair,1,U,1,None,0,1)
    first=firm(pair,0,U,1,U,5,1)
    second=firm(pair,0,U,1,U,3,-1)
    wa,wb=(assemble([x,suffix],pair["views"]["forward"],pair["graph"]) for x in (first,second))
    assert wa["labels"]!=wb["labels"] and all(check(pair["graph"],x["labels"]) for x in (wa,wb))
    for change in ("quota","duplicate","bad-state"):
        bad=copy.deepcopy(edge)
        if change=="quota":
            bad["quota"]["b1"]+=1
        if change=="duplicate":
            bad["settled"]["b1"]=0
        if change=="bad-state":
            bad["in"]=(1,2)
        try:
            assemble([bad,trail],bridge["views"]["forward"],bridge["graph"])
        except ValueError:
            pass
        else:
            raise AssertionError("bad backpointer accepted")
    assert not verify_certificate(dead["graph"],w["labels"],bridge["digest"])["valid"]
    counts={}
    for rec in (bridge,dead,path):
        v=rec["views"]["forward"]
        for lane in LANES:
            wins=oracle(rec["graph"],v["spine"],lane)
            path_result=Frontier(v,lane,Fixed(),lambda _:None).solve(0,U)
            assert bool(path_result)==bool(wins)
            counts[rec["digest"][:12]+"/"+lane]=wins
    partial=Frontier(bridge["views"]["forward"],"H2",Fixed(2),lambda _:None)
    try:
        partial.solve(0,U)
    except LimitReached:
        assert not partial.memo and partial.in_progress
    else:
        raise AssertionError("partial incorrectly finished")
    assert not clock((2.1,3),(0,0),{"cpu":2,"wall":3})[1]
    assert not clock((2,3.1),(0,0),{"cpu":2,"wall":3})[1]
    try:
        gate("stale","stale")
    except ValueError:
        pass
    else:
        raise AssertionError("stale release accepted")
    with tempfile.TemporaryDirectory(dir=root/"runs") as temp:
        first=Path(temp)/"unrestricted_fixed"
        run_case("fixed-raw-design",bridge,first,native,caps)
        offset=0
        for line in (first/"EVENTS.jsonl").read_bytes().splitlines(keepends=True):
            if json.loads(line)["event"]=="local_positive":
                break
            offset+=len(line)
        else:
            raise AssertionError("no local positive in fixed raw control")
        rawcap=copy.deepcopy(caps)
        rawcap["job"]["raw"]=2**20+(first/"SEEDS.json").stat().st_size+offset+1
        reuse=Path(temp)/"retained_limit"
        limited=run_case("fixed-raw",bridge,reuse,native,rawcap)
        seal(reuse,"fixed-raw")
        assert any(a.get("reason")=="retained-raw" and a["status"]=="INCOMPLETE"
                   for d in limited["directions"].values() for a in d.values())
        assert all(a["status"] in ("EXHAUSTED","UNVISITED","INCOMPLETE")
                   for d in limited["directions"].values() for a in d.values())
        nofreeze=copy.deepcopy(caps)
        nofreeze["job"]["raw"]=2**20+10
        block=Path(temp)/"seed_freeze_denial"
        stopped=run_case("fixed-seed-freeze",bridge,block,native,nofreeze)
        seal(block,"fixed-seed-freeze")
        assert stopped["baseline"]=="INCOMPLETE" and stopped["counters"]["attempts"]==0
        assert '"seeds_frozen":false' in (block/"EVENTS.jsonl").read_text(encoding="utf8")
        d=Path(temp)/"fixture"
        small=copy.deepcopy(caps)
        small["attempt"]["states"]=1
        result=run_case("fixed",bridge,d,native,small)
        assert all(a["status"]=="INCOMPLETE" for p in result["directions"].values() for a in p.values())
        identity,book=seal(d,"fixed")
        rows=[json.loads(x) for x in (d/"EVENTS.jsonl").read_bytes().splitlines()]
        assert result["counters"]["events"]==sum(e["measurement"]["events"] for e in rows
                                                   if e["event"] in {"baseline_finish","attempt_finish"})
        p={"booked_bytes":0}
        assert pulse(d/"PULSE.json",p,2048)>0 and p["booked_bytes"]==2048
        try:
            pulse(d/"PULSE.json",p,2048)
        except LimitReached:
            pass
        else:
            raise AssertionError("unbounded pulse read")
        try:
            preread(book,1,{"read":0,"write":0},{"read":64*2**20,"write":0})
        except ValueError:
            pass
        else:
            raise AssertionError("unsafe combined reread")
        stream=BytesIO()
        with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED) as arc:
            for file in d.iterdir():
                arc.write(file,file.name)
        with zipfile.ZipFile(stream) as arc:
            assert arc.testzip() is None
            assert all(arc.read(p.name)==p.read_bytes() for p in d.iterdir())
        with (d/"EVENTS.jsonl").open("r+b") as f:
            f.seek(1)
            f.write(b"x")
        def deny(*_):
            raise ArithmeticError("fixed preflight refused before digest")
        try:
            seal(d,"fixed",deny)
        except ArithmeticError:
            pass
        else:
            raise AssertionError("preflight callback order")
        try:
            seal(d,"fixed")
        except ValueError:
            pass
        else:
            raise AssertionError("tampered digest accepted")
    return {"fixed_oracle":counts,"D384_thresholds":True,"D384_path_pair_reflection":True,
            "one_hole_bridge":True,"unchanged_original":True,"both_inherited":True,
            "coincident_normalized_holes":True,"same_suffix_distinct_embeddings":True,
            "local_feasible_dead_suffix":True,"backpointer_corruption":True,"partial_memo":True,
            "bounded_receipt":True,"retained_limit_closed":True,"seed_freeze_denial":True,"repeated_core_corrected":True,
            "unavailable_endpoint_and_weight_denial":True,"poll_preread_time_and_crc":True}
