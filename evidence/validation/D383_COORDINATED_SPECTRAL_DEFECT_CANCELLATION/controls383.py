"""Fixed-only qualification with a separate literal snapshot oracle."""
from collections import Counter
from io import BytesIO
from itertools import permutations
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile
from lcl.verify import verify_certificate
from core383 import LANES,Search,certificate,digest,literal_mask,prepare,reachable


def fixture(names,spine):
    return {"vertices":sorted(names),"edges":sorted(sorted(e) for e in zip(names,names[1:])),
            "spine":spine}


def literal_cuts(graph,root,labels):
    names=graph["vertices"]
    adj={x:set() for x in names}
    for x,y in graph["edges"]:
        adj[x].add(y)
        adj[y].add(x)
    core=sorted(x for x in names if len(adj[x])>1)
    if len(names)==1:
        core=names[:]
    parent={root:None}
    stack=[root]
    while stack:
        u=stack.pop()
        for v in adj[u]-parent.keys():
            parent[v]=u
            stack.append(v)
    snapshots={}
    for bits in range(1<<len(core)):
        active=frozenset(u for i,u in enumerate(core) if bits>>i&1)
        if root not in active or any(u!=root and parent[u] not in active for u in active):
            continue
        pairs=[]
        for x in names:
            if x!=root:
                u=parent[x]
                while u not in active:
                    u=parent[u]
                pairs.append(tuple(sorted((x,u))))
        ds=[abs(labels[x]-labels[y]) for x,y in pairs if x in labels and y in labels]
        snapshots[active]=(set(pairs),len(ds)==len(set(ds)))
    return snapshots,parent,core


def routes(graph,root,labels):
    data,parent,core=literal_cuts(graph,root,labels)
    zeros={a for a,(_,ok) in data.items() if ok}
    first=frozenset({root})
    target=frozenset(core)
    answer={}
    for lane in LANES:
        seen={first}
        def walk(a):
            if a==target:
                return True
            for b in zeros:
                if not a<b or b in seen:
                    continue
                extra=b-a
                if lane=="I" and len(extra)!=1:
                    continue
                if lane=="B3" and len(extra)>3:
                    continue
                if lane=="S" and not any(extra=={y for y in core if parent[y]==u} for u in a):
                    continue
                seen.add(b)
                if walk(b):
                    return True
            return False
        answer[lane]=first in zeros and walk(first)
    return answer


def check_word(graph,root,labels,minimum,expect):
    p=prepare(graph,root)
    v=[labels[x] for x in p["names"]]
    known,pd,core=literal_cuts(graph,root,labels)
    assert len(p["cuts"])==len(known)
    for cut in p["cuts"]:
        a=frozenset(core[i] for i in range(len(core)) if cut["mask"]>>i&1)
        assert known[a][0]=={tuple(sorted((p["names"][x],p["names"][y]))) for x,y in cut["edges"]}
    assert routes(graph,root,labels)==expect
    assert verify_certificate(graph,labels,digest(graph))["valid"]
    cert=certificate(p,v,"O",lambda n:None)
    assert cert["minimum_width"]==minimum
    for active,(edges,_) in known.items():
        base=Counter(range(1,len(labels)))
        for u in active-{root}:
            for d,c in cert["defects"][u]:
                base[d]+=c
        assert Counter({d:n for d,n in base.items() if n})==Counter(abs(labels[x]-labels[y]) for x,y in edges)
    return cert


def run(root,here,run_case,check_seal,gate,exact_boundary,pulse_deadline,*,limits,native):
    path=fixture(["x","r","u","v","y"],["r","u","v"])
    star_core=fixture(["x","v","r","w","y"],["v","r","w"])
    identity=dict(zip(["x","r","u","v","y"],[4,0,3,1,2],strict=True))
    chain=dict(zip(["x","r","u","v","y"],[3,0,4,2,1],strict=True))
    siblings=dict(zip(["x","v","r","w","y"],[3,2,0,4,1],strict=True))
    check_word(path,"r",identity,1,dict.fromkeys(LANES,True))
    check_word(path,"r",chain,2,{"I":False,"S":False,"B3":True,"O":True})
    check_word(star_core,"r",siblings,2,{"I":False,"S":True,"B3":True,"O":True})
    elementary={"vertices":["a","b","c","r"],"edges":[["a","r"],["b","r"],["c","r"]]}
    check_word(elementary,"r",{"r":0,"a":1,"b":2,"c":3},0,dict.fromkeys(LANES,True))
    refinements=0
    for graph in (path,star_core):
        model=prepare(graph,"r")
        others=[v for v in graph["vertices"] if v!="r"]
        for word in permutations(range(1,len(others)+1)):
            for n in range(len(others)+1):
                lab={"r":0,**dict(zip(others[:n],word[:n],strict=True))}
                survivors=literal_mask(model,[lab.get(x,-1) for x in model["names"]])
                expected=routes(graph,"r",lab)
                for lane,arcs in model["predecessors"].items():
                    assert reachable(survivors,arcs)==expected[lane]
                assert bool(survivors&(1<<(len(model["cuts"])-1)))==expected["O"]
                refinements+=1
    pred=here.with_name("D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS")
    direct=here.with_name("D381_QUOTA_FIRST_ARITHMETIC_TRACK_GEOMETRY")
    compact=json.loads((pred/"RETAINED_BINDINGS.json").read_bytes())["records"]
    roster=json.loads((direct/"FROZEN_ROSTER.json").read_bytes())
    comp=[]
    for tag in ("C399","F6081"):
        graph=roster[tag[0]]["graph"]
        word=compact[tag]["record"]["comparator"]["row"]["result"]["labels"]
        for reflected in (False,True):
            w={u:len(word)-1-x for u,x in word.items()} if reflected else word
            r=next(u for u in w if w[u]==0)
            scope=routes(graph,r,w)
            assert scope["O"] and not scope["I"] and not scope["B3"]
            comp.append({"id":tag,"root":r,"lanes":scope,
                         "checked":check_word(graph,r,w,5,scope)["minimum_width"]})
    invalid={**identity,"x":identity["y"]}
    assert not verify_certificate(path,invalid,digest(path))["valid"]
    assert not verify_certificate(star_core,siblings,digest(path))["valid"]
    p=prepare(path,"r")
    assert len(p["cuts"])==3 and p["cuts"][0]["mask"].bit_count()==1
    bad=prepare(path,"r")
    bad["cuts"][1]["edges"][0]=bad["cuts"][0]["edges"][1]
    assert bad["cuts"][1]["edges"]!=p["cuts"][1]["edges"]
    try:
        certificate(p,[chain[x] for x in p["names"]],"I",lambda n:None)
    except KeyError:
        pass
    else:
        raise AssertionError("wrong intermediate schedule accepted")
    try:
        gate("stale","stale")
    except ValueError:
        pass
    else:
        raise AssertionError("stale release accepted")
    fixed={"graph":path,"digest":digest(path),"roots":{"r":p}}
    small={j:d.copy() for j,d in limits.items()}
    small["root"]["tests"]=3
    with tempfile.TemporaryDirectory(dir=root/"runs") as temp:
        folder=Path(temp)/"fixed"
        answer=run_case("fixed",fixed,folder,native,small)
        check_seal(folder,"fixed")
        assert exact_boundary((10,20),(0,0),{"cpu":10,"wall":20})[1]
        assert not exact_boundary((10.01,20),(0,0),{"cpu":10,"wall":20})[1]
        assert not exact_boundary((10,20.01),(0,0),{"cpu":10,"wall":20})[1]
        poll={"booked_bytes":0}
        assert pulse_deadline(folder/"PULSE.json",poll,2048)>0 and poll["booked_bytes"]==2048
        try:
            pulse_deadline(folder/"PULSE.json",poll,2048)
        except Exception as exc:
            assert str(exc)=="bounded watchdog receipt read"
        else:
            raise AssertionError("watchdog poll unbounded")
        rows=[json.loads(x) for x in (folder/"EVENTS.jsonl").read_bytes().splitlines()]
        assert answer["lanes"]["I"]["roots"]["r"]=="INCOMPLETE"
        assert sum(row["used"]["tests"] for row in rows if row["event"]=="root_finish")==answer["counters"]["tests"]
        assert any(row.get("why")=="root-tests" and row["trace"]["done"]==3 for row in rows)
        buffer=BytesIO()
        with zipfile.ZipFile(buffer,"w",zipfile.ZIP_DEFLATED) as archive:
            for member in sorted(folder.iterdir()):
                archive.write(member,member.name)
        with zipfile.ZipFile(buffer) as archive:
            assert archive.testzip() is None
            for member in folder.iterdir():
                assert archive.read(member.name)==member.read_bytes()
        with (folder/"EVENTS.jsonl").open("ab") as f:
            f.write(b"corruption")
        def deny_before_hash(_seal,_bytes):
            raise ArithmeticError("fixed prospective I/O refusal")
        # The same-size corruption below passes metadata and must reach preflight
        # before any digest comparison can reject it.
        stream=folder/"EVENTS.jsonl"
        with stream.open("r+b") as f:
            f.seek(-len(b"corruption"),2)
            f.truncate()
            f.seek(1)
            f.write(b"X")
        try:
            check_seal(folder,"fixed",preflight=deny_before_hash)
        except ArithmeticError as exc:
            assert str(exc)=="fixed prospective I/O refusal"
        else:
            raise AssertionError("seal hash preceded denied preflight")
        try:
            check_seal(folder,"fixed")
        except ValueError:
            pass
        else:
            raise AssertionError("tampered seal accepted")
    return {"oracle_prefixes":refinements,"retained":comp,"path_I":True,"sibling_nontrivial":True,
            "literal_defects_and_edges":True,"wrong_original_label_schedule":True,"stale":True,
            "cap_receipts_reconciled":True,"fixed_archive_crc":True,"seal_tamper_rejected":True,
            "late_cpu_and_wall_boundary_rejected":True,"poll_bound_preflight":True,
            "before_digest_native_IO_preflight":True}
