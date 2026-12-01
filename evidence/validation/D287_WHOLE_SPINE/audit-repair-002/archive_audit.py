import hashlib,json
from collections import Counter,defaultdict,deque
from itertools import combinations
from pathlib import Path
from time import perf_counter,process_time

time0=perf_counter(); cpu0=process_time()
repo=Path.cwd()
base=repo/"evidence/validation/D287_WHOLE_SPINE"
out=base/"fixed-release-002"; fx=out/"fixed-001"
d285=repo/"evidence/validation/D285_STRUCTURAL_PACKETS"
portable=repo/".venv/d269-runtime"
read_bytes=0; read_files=0
def raw(path):
    global read_bytes,read_files
    data=Path(path).read_bytes(); read_bytes+=len(data);read_files+=1
    return data
def sha(data):
    return hashlib.sha256(data).hexdigest()
def data(path):
    return json.loads(raw(path))
def verified(path,record):
    buf=raw(path)
    assert len(buf)==record["bytes"] and sha(buf)==record["sha256"],str(path)
    return buf
fraw=raw(out/"FREEZE.json");freeze=json.loads(fraw);fs=sha(fraw)
assert fs=="d337b0e0d6dec424c1cb7679755677928e20be43220e8c53d334336b84d81d50"
oraw=raw(out/"ORIGINALS.json");roster=json.loads(oraw);oseal=sha(oraw)
assert oseal==freeze["originals"]
aliases={
"registration":base/"REGISTRATION.md", "acceptance":base/"D286_ACCEPTANCE.md",
"rank_tuple":d285/"release-003/fixed-001/FIXED_EXTRA.json",
"helper_failure":d285/"release-002/failed-sources/run.py",
"legacy_tuple":d285/"release-001/failed-sources/audit.py",
"d286_controls":base.parent/"D286_RANK_PROGRAMS/fixed-release-001/fixed-001/DEFECT_CONTROLS.json",
"failed_d287":base/"fixed-failure-001/failed-sources/fixed.py",
}
for key,b in freeze["source"].items(): verified(aliases.get(key,repo/key),b)
for key,b in freeze["runtime"].items():
    p=Path(key); verified(p if p.is_absolute() else portable/p,b)
qual=data(out/"QUALIFIED.json");assert qual["science_authorized_for_execution"] is False
assert qual["malformed_receipt"]==qual["changed_receipt"]=="REJECTED"
archives={}
for mode,sealed in qual["seals"].items():
    folder=out/(mode+"-001"); a=raw(folder/"archive.json");assert sha(a)==sealed
    record=json.loads(a);archives[mode]=record
    assert record["freeze"]==fs and record["mode"]==mode and record["status"]=="PASS"
    assert record["creation_flags"]==0x8040c and record["job_flags"]==0x230c
    assert record["stats"]["active"]==0 and record["stats"]["lifetime"]==1
    assert record["startup_members"]["reported_assigned"]==len(record["startup_members"]["pids"])==1
    assert record["commit_caps"]==[512*1024**2]*2 and all(0<v<=512*1024**2 for v in record["peak_commit"])
    if mode!="stale":
        mem=data(folder/"admission.json"); assert mem["originals"]==oseal and mem["freeze"]==fs
        assert mem["pid"]==record["startup_members"]["pids"][0]
    else:
        assert not (folder/"admission.json").exists() and "source identity" in record["worker_output"]
    if mode!="fixed": assert record["receipt"] is None and not (folder/"receipt.json").exists()
assert data(out/"interrupted-001/unsealed.json")=={"promoted":False}
rr=raw(fx/"receipt.json"); receipt=json.loads(rr);assert sha(rr)==archives["fixed"]["receipt"]
assert receipt["science_nodes"]==0 and receipt["named_evaluations"]==12 and receipt["freeze"]==fs
payload={n:json.loads(verified(fx/n,b)) for n,b in receipt["bindings"].items()}
certs=payload["NAMED_CERTIFICATES.json"]; controls=payload["CONTROLS.json"]
assert payload["DEFECT_CONTROLS.json"]["d287_syntax"]=="REPRODUCED"
assert payload["FIXED_AUDIT.json"]=={"fixed_labelings":12,"fixed_endpoint_differences":194}
fail=data(base/"fixed-failure-001/FAILURE.json")
assert fail["line"]==212 and fail["source_sha256"]==freeze["source"]["failed_d287"]["sha256"] and fail["no_science"] is True

def flatten(program,word,params):
    slots={}
    for pos,t in enumerate(word):
        for role,row in program["types"][t]["width"].items():
            slots[pos,role]=sum(a*b for a,b in zip(row,[1,*params[pos]],strict=True))
    order=[]
    for direction,by_type in program["classes"]:
        tmp=[[(i,r) for r in by_type.get(t,[])] for i,t in enumerate(word)]
        for roles in tmp[::direction]:order.extend(roles)
    assert len(order)==len(set(order))==len(slots) and set(order)==slots.keys()
    starts={}; start=0
    for key in order:starts[key]=start;start+=slots[key]
    return starts,slots

def graph(profile):
    spine=[f"s:{i}" for i in range(len(profile))]
    roles={s:{"kind":"spine","section":i} for i,s in enumerate(spine)}
    edges=list(zip(spine,spine[1:]))
    for i,sec in enumerate(profile):
        for j,q in enumerate(sec):
            b=f"b:{i}:{j}";roles[b]={"kind":"branch","section":i,"branch":j};edges.append((spine[i],b))
            for k in range(q):
                leaf=f"l:{i}:{j}:{k}";roles[leaf]={"kind":"leaf","section":i,"branch":j,"leaf":k}
                edges.append((b,leaf))
    spec={"profile":profile,"spine":spine,"roles":roles,"vertices":sorted(roles),"edges":sorted(sorted(e) for e in edges)}
    return set(roles),edges,sha(json.dumps(spec,sort_keys=True,separators=(",",":"),allow_nan=False).encode())

orders={}; deviations=0; labels_count=0
for row in roster["cases"]:
    p,w,ps=(row[k] for k in ("program","word","params")); starts,width=flatten(p,w,ps)
    assigned={}; pieces=[]
    for i,t in enumerate(w):
        for sym,roles in p["types"][t]["parts"]:
            q=0
            if sym=="S":
                section=len(pieces);pieces.append([])
                assigned[f"s:{section}"]=starts[i,roles[0]]
                continue
            branch=len(pieces[section]);assigned[f"b:{section}:{branch}"]=starts[i,roles[0]]
            for slot in roles[1:]:
                for off in range(width[i,slot]):
                    assigned[f"l:{section}:{branch}:{q}"]=starts[i,slot]+off;q+=1
            chamber={0:"D",1:"U"}.get(q,"EO"[q%2])
            assert sym==chamber
            pieces[section].append(q)
    assert pieces==row["profile"]
    for side,piece in enumerate([pieces,pieces[::-1]]):
        actual=assigned if side==0 else {f"{k.split(':')[0]}:{len(pieces)-1-int(k.split(':')[1])}"+(":"+":".join(k.split(":")[2:]) if len(k.split(":"))>2 else ""):v for k,v in assigned.items()}
        names,edges,digest=graph(piece);n=len(names)
        weights=[abs(actual[a]-actual[b]) for a,b in edges]
        assert names==actual.keys() and set(actual.values())==set(range(n)) and sorted(weights)==list(range(1,n))
        assert certs[row["id"]][side]=={"labels":actual,"differences":weights,"digest":digest} and digest==row["digests"][side]
        deviations+=len(weights);labels_count+=1
    orders[row["id"]]=starts
assert (labels_count,deviations)==(12,194)

row=next(x for x in roster["cases"] if x["id"]=="mixed")
p,w,ps=(row[k] for k in ("program","word","params"))
def physical(t): return "".join(entries[0] for entries in p["types"][t]["parts"])
def zpar(t): return [0]*p["types"][t]["parameters"]
prefixes=0; terms=0; coeff_probes=0
for rec in controls["marked"]:
    marks=rec["marks"]; mt=[w[i] for i in marks]
    pieces=[list(range(a+1,b)) for a,b in zip([-1,*marks],[*marks,len(w)])]
    assert rec["segments"]==["".join(physical(w[i]) for i in ix) for ix in pieces]
    starts=orders["mixed"]
    def endpoint_coeff(index,role):
        global coeff_probes
        def observe(markparams,synthetic=None):
            global coeff_probes
            ww=[]; pp=[]; mx=[]
            for j in range(len(mt)+1):
                if synthetic and synthetic[0]==j:
                    _,t,param=synthetic;ww.append(t);pp.append(param)
                if j<len(mt):mx.append(len(ww));ww.append(mt[j]);pp.append(markparams[j])
            coeff_probes+=1
            return flatten(p,ww,pp)[0][mx[marks.index(index)],role]
        o=observe([zpar(t) for t in mt]); terms={("constant",0,"",0):o}
        for s,t in sorted(set((s,w[i]) for s,ix in enumerate(pieces) for i in ix)):
            neutral=zpar(t); base_n=observe([zpar(a) for a in mt],(s,t,neutral))
            terms["n",s,t,0]=base_n-o
            for j in range(len(neutral)):
                one=neutral.copy();one[j]=1
                terms["s",s,t,j]=observe([zpar(a) for a in mt],(s,t,one))-base_n
        for s,t in enumerate(mt):
            for j in range(len(zpar(t))):
                probe=[zpar(a) for a in mt];probe[s][j]=1
                terms["m",s,t,j]=observe(probe)-o
        return {k:v for k,v in terms.items() if v}
    rebuilt=[]
    diffs=[]
    for e in rec["edges"]:
        (a,k),(b,l)=e
        assert b==a+1 and (k,l)==("j","r")
        left,right=[p["types"][w[i]]["parts"] for i in (a,b)]
        pa=next(j for j,(_,roles) in enumerate(left) if roles[0]==k)
        pb=next(j for j,(_,roles) in enumerate(right) if roles[0]==l)
        assert left[pa][0]==right[pb][0]=="S"
        between=left[pa+1:]+[atom for i in range(a+1,b) for atom in p["types"][w[i]]["parts"]]+right[:pb]
        assert all(atom[0]!="S" for atom in between)
        rebuilt.extend(endpoint_coeff(i,r) for i,r in e)
        diffs.append(abs(starts[a,k]-starts[b,l]))
    assert len(diffs)==2 and diffs[0]!=diffs[1] and diffs==rec["differences"]
    for rebuilt_row,archive_row in zip(rebuilt,rec["coefficients"],strict=True):
        assert rebuilt_row=={tuple(x[:-1]):x[-1] for x in archive_row}
        prefixes+=1;terms+=len(archive_row)

forward=[(0,"D",0),(0,"S",1),(1,"D",1),(1,"D",0)]
walk=controls["flow"]; cur=0
for edge in walk:
    a,_,b=forward[edge];assert a==cur;cur=b
assert cur==1 and Counter(walk)==dict(enumerate([2,2,2,1]))
assert controls["integer"]["negative_coordinate_bound"]==3*6 and controls["integer"]["states"]==19**2
assert sum(x==1 and y==1 and x+y==1 for x in range(19) for y in range(19))==0
x,y=controls["integer"]["positive_point"];assert (x,y,x+y)==(1,1,2)

def type_rows(word):
    assert word[0]=="S"
    sections=word.split("S")[1:]; assert len(sections)%2==0
    kind=[]
    for left,right in zip(sections[::2],sections[1::2],strict=True):
        if (left,right)==("OO",""):kind.append("B")
        else:assert len(left)==len(right)==1 and left+right in ["".join(x) for x in __import__("itertools").product("UEO",repeat=2)];kind.append("A")
    return kind
for key in ("missing","noninitial_B_example"):
    assert type_rows(controls["projection"][key])==["A","B"]
assert controls["projection"]["unequal_parameter_counterexample"]==[0,1]
assert controls["same_role_collision"]==1
assert controls["classes"]==[2,244,8592] and 4*sum(controls["classes"])==35352
assert controls["systems"]==[496,9216,768,6144,128,1024] and sum(controls["systems"])==17776
assert controls["registered_views"]==192 and roster["science"]["traversals"]==0
assert len(roster["fixtures"])==16
print(json.dumps({"result":"PASS","source_bindings":len(freeze["source"]),"runtime":len(freeze["runtime"]),
    "graph_digests":labels_count,"named_labels":labels_count,"differences":deviations,
    "marked_pairs":len(controls["marked"]),"prefixes":prefixes,"nonzero_archived_terms":terms,"literal_unit_queries":coeff_probes,
    "euler_multiplicity":dict(Counter(walk)),"coverage_missing_AB":[controls["projection"][k] for k in ("missing","noninitial_B_example")],
    "files_read":read_files,"bytes_read":read_bytes,"cpu_seconds":process_time()-cpu0,"wall_seconds":perf_counter()-time0}))
