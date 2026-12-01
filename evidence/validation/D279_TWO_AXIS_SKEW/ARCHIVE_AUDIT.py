"""Independent arithmetic and archive audit for D279. No project imports or search."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter, process_time

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[2]
RUN=BASE/"release-001"
FIXED=RUN/"fixed-001"
SCIENCE=RUN/"science-001"
TOTAL=Counter()
START_CPU,START_WALL=process_time(),perf_counter()


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(v):
    return json.dumps(v,separators=(",",":"),sort_keys=True,allow_nan=False).encode()


def read(path,sha=None,size=None,*,data=True):
    raw=path.read_bytes()
    TOTAL["read_bytes"]+=len(raw)
    assert TOTAL["read_bytes"]<64*1024**2
    if sha is not None:
        assert digest(raw)==sha,path
        TOTAL["sha256_seals"]+=1
    assert size is None or len(raw)==size,path
    return json.loads(raw) if data else None


def graph(profile):
    spine=[f"s:{s}" for s in range(4)]
    roles={v:{"kind":"spine","section":i} for i,v in enumerate(spine)}
    edges=[list(pair) for pair in zip(spine[:-1],spine[1:],strict=True)]
    for s,names in enumerate(profile):
        for j,q in enumerate(names):
            assert type(q) is int and q>0
            b=f"b:{s}:{j}"
            roles[b]={"kind":"branch","section":s,"branch":j}
            edges.append([spine[s],b])
            for i in range(q):
                leaf=f"l:{s}:{j}:{i}"
                roles[leaf]={"kind":"leaf","section":s,"branch":j,"leaf":i}
                edges.append([b,leaf])
    ident=digest(canonical({"profile":profile,"spine":spine,"roles":roles,"vertices":sorted(roles),
                            "edges":sorted(sorted(e) for e in edges)}))
    return roles,edges,ident


def reversed_name(v):
    bits=v.split(":")
    bits[1]=str(3-int(bits[1]))
    return ":".join(bits)


def demand(entry):
    return {h:entry["profile"][int(s)][int(j)] for h,(_,s,j) in
            ((h,b.split(":")) for h,b in entry["ports"].items())}


def view(entry):
    h=entry["h"]
    x,z=entry["spec"]["mark"]
    assert entry["spec"]["kind"]=="exchange"
    assert (x,z)==((3,2) if entry["arm"]=="standard" else (2,1))
    b,y,d=h+z,h-1,h-1-x
    left=sorted(entry["left_pairs"])
    free=set(range(1,h))-{x,d,y}
    assert set(left)<=free and len(left)==len(set(left))
    right=[f"H{y}",*(f"L{k}" for k in range(h,h+3) if k!=b),
           *(f"{tag}{k}" for k in sorted(free-set(left)) for tag in "LH")]
    if entry["matched"]:
        assert entry["arm"]=="alternate" and h==10 and not left
        right[0],right[3]=right[3],right[0]
    lanes=((f"L{x}",),(f"H{x}",f"L{d}",*(f"{tag}{k}" for k in left for tag in "LH")),
           right,(f"L{y}",))
    expected={role:f"b:{s}:{i}" for s,lane in enumerate(lanes) for i,role in enumerate(lane)}
    assert expected==entry["ports"]
    p=entry["profile"]
    assert [len(v) for v in p]==[len(v) for v in lanes]
    assert entry["graphs"]==[graph(p)[2],graph(p[::-1])[2]]
    TOTAL["frozen_graph_digests"]+=2
    return d,b


def row_check(rows,skew,pins):
    F=len(rows)
    I,W=skew
    assert type(I) is type(W) is int and 3<=I<F and 2<=W<F
    assert sorted(i for _,i,_,_ in rows)==sorted(w for _,_,w,_ in rows)==list(range(F))
    q=Counter(h for h,_,_,_ in rows)
    assert {(h,j) for h,_,_,j in rows}=={(h,j) for h,v in q.items() for j in range(v)}
    for h,i,w,j in rows:
        assert h[0] in "LH" and all(type(u) is int for u in (i,w,j))
        k=int(h[1:])
        assert (i<I)==(w<W) if h[0]=="L" else (i<I)!=(w<W)
        assert (w-i==3-k if h[0]=="L" else i+w==F-1-k)
    if pins:
        assert {("L3",F-1,F-1,0),("L4",2,1,0)}<={tuple(r) for r in rows}
    TOTAL["row_entries"]+=F
    TOTAL["skews"]+=1
    return (W-I,I+W-F)


def transport(old,skew,new,actual_cut,carry,a,mode):
    F=len(old)
    n,odd=divmod(len(new)-F,2)
    count=2 if mode=="P2" else 1
    assert not odd and n==a*count and carry["mode"]==mode and carry["width"]==a
    I,W=skew
    assert actual_cut==[I+n,W+n-a]
    before=set(map(tuple,old))
    after=set(map(tuple,new))
    pins={("L3",F-1,F-1,0),("L4",2,1,0)}
    assert pins<=before
    shifted={(h[0]+str(int(h[1:])+a),i+n,w+n-a,e) for h,i,w,e in before-pins}
    replaced=set(map(tuple,carry["replacement"]))
    assert len(replaced)==2 and {(h,e) for h,_,_,e in replaced}=={(f"L{a+3}",0),(f"L{a+4}",0)}
    assert shifted|replaced<=after and not shifted&replaced
    fresh=after-shifted-replaced
    assert Counter(h for h,_,_,_ in fresh)=={f"{tag}{k}":count for k in range(1,a+1) for tag in "LH"}
    assert carry["ordinary"]==len(shifted)==F-2
    assert {i for _,i,_,_ in replaced|fresh}==set(range(F+2*n))-{i for _,i,_,_ in shifted}
    assert {w for _,_,w,_ in replaced|fresh}==set(range(F+2*n))-{w for _,_,w,_ in shifted}
    TOTAL["ordinary_carries"]+=len(shifted)
    TOTAL["indexed_replacements"]+=2
    TOTAL["transports"]+=1


def axis(old,skew,new,actual_cut,host,g,j):
    F=len(old)
    I,W=skew
    k=int(host[1:])
    low=host[0]=="L"
    assert 0<=j<=g and len(new)==F+g
    assert W-I==3-k if low else I+W-F==-k
    assert actual_cut==[I+j,W+(j if low else g-j)]
    before=set(map(tuple,old))
    after=set(map(tuple,new))
    shift={(h,i+g*(i>=I),w+g*(w>=W),e) for h,i,w,e in before}
    assert shift<=after
    added=after-shift
    offset=sum(h==host for h,_,_,_ in old)
    assert added=={(host,I+r,W+(r if low else g-1-r),offset+r) for r in range(g)}
    TOTAL["axis_insertions"]+=1


def named(entry,rows,witness):
    quota=Counter(h for h,_,_,_ in rows)
    assert quota==demand(entry)
    h=entry["h"]
    x,z=entry["spec"]["mark"]
    d,b=h-1-x,h+z
    profile=entry["profile"]
    m=2*h+2+len(rows)
    labels={"s:0":m-d,"s:1":0,"s:2":m,"s:3":b}
    for role,branch in entry["ports"].items():
        k=int(role[1:])
        labels[branch]=k if role[0]=="L" else m-k
    for role,i,w,e in rows:
        parent=entry["ports"][role]
        leaf=f"l:{parent[2:]}:{e}"
        assert leaf not in labels and abs(h+3+i-labels[parent])==h+w
        labels[leaf]=h+3+i
    for j,(p,values) in enumerate(((profile,labels),(profile[::-1],{reversed_name(v):a for v,a in labels.items()}))):
        roles,edges,ident=graph(p)
        assert ident==entry["graphs"][j] and len(edges)==m
        assert set(roles)==set(values) and sorted(values.values())==list(range(m+1))
        item=witness[j]
        assert item["labels"]==values and item["graph"]==ident
        actual=[abs(values[u]-values[v]) for u,v in edges]
        fold={"b:0:0":"s:1","b:3:0":"s:2"}
        folded=[abs(values[fold.get(v,u)]-values[v]) if u.startswith("s:") else abs(values[u]-values[v]) for u,v in edges]
        assert sorted(actual)==sorted(folded)==list(range(1,m+1))
        assert item["actual"]==actual and item["folded"]==folded
        TOTAL["original_differences"]+=m
        TOTAL["folded_differences"]+=m
        TOTAL["named_labelings"]+=1


def anchored_case(folder,tag,entry,cut):
    result=read(folder/(tag+".json"))
    raw=read(folder/(tag+"-raw.json"),result["raw_sha256"])
    assert raw["entry"]==entry and raw["cut"]==cut and raw["id"]==entry["id"]
    incoming=raw["incoming"]
    assert Counter(h for h,_,_,_ in incoming)==entry["q"]
    assert list(row_check(incoming,cut,True))==result["state"]
    transport(incoming,cut,result["final"],result["cut"],result["carry"],4,"cap")
    row_check(result["final"],result["cut"],False)
    named(entry,result["final"],result["named"])


def fixed_case(tag,entry):
    result=read(FIXED/(tag+".json"))
    raw=read(FIXED/(tag+"-raw.json"),result["raw_sha256"])
    assert raw["entry"]==entry
    rows,cut=raw["incoming"]["rows"],raw["incoming"]["cut"]
    assert Counter(h for h,_,_,_ in rows)==initial_q(
        entry["arm"],2 if entry["path"].endswith("-even") else 1,
        "H1" if entry["path"].startswith("raised") else None)
    pins=True
    row_check(rows,cut,pins)
    for step,trace in zip(entry["steps"],raw["trace"],strict=True):
        new,new_cut=trace["rows"],trace["cut"]
        if type(step[0]) is int:
            a,mode=step
            pins=mode!="cap"
            transport(rows,cut,new,new_cut,trace["carry"],a,mode)
        else:
            assert trace["carry"] is None
            axis(rows,cut,new,new_cut,*step)
        state=row_check(new,new_cut,pins)
        rows,cut=new,new_cut
    assert list(state)==result["state"]
    named(entry,rows,result["named"])


def initial_q(arm,t,raised):
    low=range(1,8) if arm=="standard" else (*range(1,7),8)
    high=(1,3,4,5) if arm=="standard" else (1,2,4,5)
    q={f"L{k}":1 for k in low}|{f"H{k}":1 for k in high}
    q["L5"]=t
    if raised:
        assert raised in q and raised[0]=="H"
        q[raised]=3
    return q


def register_cuts(q,arm):
    F=sum(q.values())
    highs={int(k[1:]):v for k,v in q.items() if k[0]=="H"}
    H=sum(highs.values())
    root=3 if arm=="standard" else 2
    result=[]
    for I in range(3,F):
        for W in range(2,F):
            D,A=W-I,I+W-F
            if 0<=D<=H and D%2==H%2 and (A>=0 or -A in highs or 7-root<=D<=10-root):
                result.append([I,W])
    return result


def obstruction_check(entry,cut,reason):
    q=entry["q"]
    F=sum(q.values())
    I,W=cut
    highs=[h for h in q if h[0]=="H"]
    ins,wts=set(range(F))-{2,F-1},set(range(F))-{1,F-1}
    paths={}
    for h in q.keys()-{"L3","L4"}:
        k=int(h[1:])
        paths[h]=[(i,w) for i,w in product(sorted(ins),sorted(wts))
                  if (w-i==3-k and ((i<I)==(w<W)) if h[0]=="L"
                      else i+w==F-1-k and ((i<I)!=(w<W)))]
    if reason.startswith("HOST_SLOT_"):
        h=reason[len("HOST_SLOT_"):]
        assert len(paths[h])<q[h]
        return
    if reason=="UNREACHABLE_RESOURCE":
        assert {i for r in paths.values() for i,_ in r}!=ins or {w for r in paths.values() for _,w in r}!=wts
        return
    H=sum(q[h] for h in highs)
    D=W-I
    C=sum((F-1-int(h[1:]))*q[h] for h in highs)
    L=sum((3-int(h[1:]))*v for h,v in q.items() if h[0]=="L")
    A=(C+L)//2
    lu,ul=(H-D)//2,(H+D)//2
    assert lu>=0 and ul>=0
    if reason=="HIGH_SUM_PARITY":
        assert (C+L)%2
        return
    if reason=="HIGH_LANE_CAPACITY":
        assert any(sum(min(q[h],sum((i<I)==early for i,_ in paths[h])) for h in highs)<need
                   for early,need in ((True,lu),(False,ul)))
        return
    if reason in {"HIGH_SUM_SLOT_COUNT","HIGH_SUM_BOUNDS"}:
        failed=False
        for slots,threshold,a,b,target in ((ins,I,lu,ul,A),(wts,W,ul,lu,C-A)):
            lo=sorted(v for v in slots if v<threshold)
            hi=sorted(slots-set(lo))
            if a>len(lo) or b>len(hi):
                failed|=reason=="HIGH_SUM_SLOT_COUNT"
            else:
                minimum=sum(lo[:a])+sum(hi[:b])
                maximum=sum(lo[::-1][:a])+sum(hi[::-1][:b])
                failed|=reason=="HIGH_SUM_BOUNDS" and not minimum<=target<=maximum
        assert failed
        return
    if reason=="LOWER_PREFIX_MOMENT":
        def envelope(roles,before,desired):
            choices=[]
            for h in roles:
                capacity={flag:sum((i<I)==flag for i,_ in paths[h]) for flag in (True,False)}
                choices.append(range(max(0,q[h]-capacity[not before]),min(q[h],capacity[before])+1))
            coeff=[3-int(h[1:]) if h[0]=="L" else F-1-int(h[1:]) for h in roles]
            # Integer host-count lists only; no labelled row allocations.
            sums=[sum(a*b for a,b in zip(values,coeff,strict=True)) for values in product(*choices)
                  if sum(values)==desired]
            return [min(sums),max(sums)] if sums else []
        low=envelope(sorted(h for h in paths if h[0]=="L"),True,I-lu-1)
        upper=envelope(sorted(highs),False,ul)
        target=A+sum(range(W))-sum(range(I))+1
        assert not low or not upper or not low[0]+upper[0]<=target<=low[1]+upper[1]
        return
    if reason=="STANDARD_4_4_EXACT":
        assert F==11 and cut==[4,4] and set(highs)=={"H1","H3","H4","H5"}
        assert I-lu-1==1 and A==10
        candidates={h for h,r in paths.items() if h[0]=="L" and any(i<I for i,_ in r)}
        assert candidates=={"L1","L2","L6"}
        assert [r for r in paths["H5"] if r[0]>=I]==[(5,0)]
        assert [r for r in paths["L6"] if r[0]<I]==[(3,0)]
        return
    raise AssertionError(reason)


def main():
    qualification=read(RUN/"QUALIFIED.json")
    archives={mode:read(RUN/(mode+"-001")/"archive.json",qualification.get(mode))
              for mode in ("fixed","stale","interrupted","science")}
    freeze_id=archives["fixed"]["freeze"]
    assert all(r["status"]=="PASS" and r["mode"]==mode and r["freeze"]==freeze_id for mode,r in archives.items())
    frozen=read(RUN/"FREEZE.json",freeze_id)
    roster=read(RUN/"ORIGINALS.json",frozen["originals"])
    bindings={"watchdog":ROOT/"research/d279_two_axis_skew/launch.ps1","registration":BASE/"REGISTRATION.md"}
    for name,row in frozen["sources"].items():
        read(bindings.get(name,ROOT/name),row["sha256"],row["bytes"],data=False)
        TOTAL["source_bindings"]+=1
    for name,row in frozen["runtime"].items():
        p=Path(name)
        read(p if p.is_absolute() else ROOT/".venv/d269-runtime"/p,row["sha256"],row["bytes"],data=False)
        TOTAL["runtime_bindings"]+=1
    assert not (RUN/"stale-001"/"admission.json").exists()
    assert not (RUN/"interrupted-001"/"receipt.json").exists()
    assert read(RUN/"interrupted-001"/"unsealed.json",archives["interrupted"]["candidate"])=={
        "state":"raw-only","promoted":False}
    for mode in ("fixed","interrupted","science"):
        a=read(RUN/(mode+"-001")/"admission.json")
        assert (a["mode"],a["freeze"],a["originals"])==(mode,freeze_id,frozen["originals"])
        assert a["member"]=={"reported_assigned":1,"pids":[a["pid"]]}
    f=read(FIXED/"receipt.json",archives["fixed"]["receipt"])
    s=read(SCIENCE/"receipt.json",archives["science"]["receipt"])
    fx=f["records"]["crosswalk"]
    assert fx["sha256"]==qualification["crosswalk_sha256"] and f["science_nodes"]==0
    cross=read(FIXED/"crosswalk.json",fx["sha256"],fx["bytes"])
    sz=s["records"]["coverage"]
    final=read(SCIENCE/"coverage.json",sz["sha256"],sz["bytes"])
    cases=roster["cases"]
    assert len(cases)==20 and len(roster["fixed"])==15
    expected_ids={f"{arm}-{t}-{raise_ or 'unit'}" for arm in ("standard","alternate") for t in (1,2)
                  for raise_ in (None,*(k for k in initial_q(arm,t,None) if k.startswith("H")))}
    assert {e["id"] for e in cases}==expected_ids
    statuses=Counter()
    limits=Counter()
    tags=set()
    census=Counter()
    raw_labels={FIXED:set(roster["fixed"]),SCIENCE:set()}
    for entry in cases:
        view(entry)
        arm,t,raised=entry["arm"],entry["t"],entry["raised"]
        q=initial_q(arm,t,raised)
        assert entry["q"]==q
        assert len(graph(entry["profile"])[0])<=45 and entry["h"]==10
        assert demand(entry)=={h[0]+str(int(h[1:])+4):v for h,v in q.items()}|{
            f"{a}{k}":1 for a in "LH" for k in range(1,5)}
        assert entry["cuts"]==register_cuts(q,arm)
        census[arm]+=len(entry["cuts"])
        for cut in entry["cuts"]:
            tag=f"{entry['id']}-{cut[0]}-{cut[1]}"
            assert tag not in tags
            tags.add(tag)
            first,result=cross["labels"][tag],final["labels"][tag]
            mode=result["status"]
            statuses[mode]+=1
            if first["status"]=="RESIDUAL":
                assert result==read(SCIENCE/(tag+"-terminal.json"))
                assert mode in {"SUPPLIED","JOINTLY_EXHAUSTED","INCOMPLETE_PRIMARY","INCOMPLETE_CORROBORATION"}
                for engine,limit in (("primary",50_000),("independent",100_000)):
                    if engine in result:
                        assert 0<=result[engine]<=limit
                        limits[engine+"_visits"]+=1
                        limits[engine+"_nodes"]+=result[engine]
            else:
                assert first==result
                if mode!="CONSTRUCTIVE":
                    obstruction_check(entry,cut,mode)
            if mode in {"CONSTRUCTIVE","SUPPLIED"}:
                folder=FIXED if mode=="CONSTRUCTIVE" else SCIENCE
                raw_labels[folder].add(tag)
                anchored_case(folder,tag,entry,cut)
    assert tags==set(cross["labels"])==set(final["labels"]) and len(tags)==cross["cut_checks"]==final["cut_checks"]==500
    assert census==roster["census"]=={"standard":252,"alternate":248}
    assert f["symbolic"]==statuses["CONSTRUCTIVE"]
    assert dict(limits)==final["science"] and all(s[k]==v for k,v in limits.items())
    assert all(limits[k+"_nodes"]<=2_000_000 and limits[k+"_visits"]<=500 for k in ("primary","independent"))
    for tag,entry in roster["fixed"].items():
        view(entry)
        assert len(graph(entry["profile"])[0])<=256
        fixed_case(tag,entry)
    for folder,receipt in ((FIXED,f),(SCIENCE,s)):
        assert {p.name[:-len("-raw.json")] for p in folder.glob("*-raw.json")}==raw_labels[folder]
        assert receipt["named_evaluations"]==2*len(raw_labels[folder])
    assert TOTAL["named_labelings"]==f["named_evaluations"]+s["named_evaluations"]
    result={"status":"PASS","checker_calls":0,"search_nodes":0,"ordered_registry":len(tags),
            "fixed_profiles":len(roster["fixed"]),"dispositions":statuses,"receipt_counts":limits,**TOTAL,
            "cpu_seconds":process_time()-START_CPU,"wall_seconds":perf_counter()-START_WALL}
    with (BASE/"ARCHIVE_AUDIT.json").open("x",encoding="utf-8",newline="\n") as out:
        out.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    main()
