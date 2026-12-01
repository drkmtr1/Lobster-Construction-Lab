"""Independent exact arithmetic on the D278 archives. No project imports or traversal."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter, process_time

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
RUN = BASE / "release-001"
FIXED = RUN / "fixed-001"
SCIENCE = RUN / "science-001"
ROLES = tuple(f"{tag}{k}" for k in range(1, 5) for tag in "LH")
TOTAL = Counter()
CPU, WALL = process_time(), perf_counter()


def digest(data):
    return sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def bound(path, expected=None, size=None):
    raw = path.read_bytes()
    TOTAL["read_bytes"] += len(raw)
    assert TOTAL["read_bytes"] < 64 * 1024**2, "bounded independent audit reads"
    if expected is not None:
        assert digest(raw) == expected, path
        TOTAL["sha256_seals"] += 1
    assert size is None or len(raw) == size, path
    return raw


def read(path, expected=None, size=None):
    return json.loads(bound(path, expected, size))


def graph(profile):
    spine = [f"s:{s}" for s in range(4)]
    roles = {v: {"kind": "spine", "section": s} for s, v in enumerate(spine)}
    edges = [list(edge) for edge in zip(spine[:-1], spine[1:], strict=True)]
    for s, section in enumerate(profile):
        for branch, quota in enumerate(section):
            center = f"b:{s}:{branch}"
            roles[center] = {"kind": "branch", "section": s, "branch": branch}
            edges.append([spine[s], center])
            for index in range(quota):
                leaf = f"l:{s}:{branch}:{index}"
                roles[leaf] = {"kind": "leaf", "section": s, "branch": branch, "leaf": index}
                edges.append([center, leaf])
    body = {"profile": profile, "spine": spine, "roles": roles, "vertices": sorted(roles),
            "edges": sorted(sorted(edge) for edge in edges)}
    return roles, edges, digest(canonical(body))


def reverse(label):
    kind, s, *rest = label.split(":")
    return ":".join([kind, str(3-int(s)), *rest])


def roster_view(q, x, t, matched=False):
    y, b, d = 9, 9+x, 9-x
    free = [k for k in range(1, 10) if k not in (x, y, d)]
    if matched and x == 2:
        j = free.index(4)
        free[j], free[0] = free[0], free[j]
    right = ("H9", *(f"L{k}" for k in range(10, 13) if k != b),
             *(f"{tag}{k}" for k in free for tag in "LH"))
    sides = ((f"L{x}",), (f"H{x}", f"L{d}"), right, ("L9",))
    ports = {h:f"b:{s}:{j}" for s,lane in enumerate(sides) for j,h in enumerate(lane)}
    quota = dict(zip(ROLES, q, strict=True)) | {"L9": t}
    profile = [[quota.get(h, 1) for h in lane] for lane in sides]
    return ports, profile


def roster_marks(q, x):
    del x
    return tuple(sorted({3-int(h[1:]) for h,v in zip(ROLES,q,strict=True) if v>2 and h!="L3"}))


def check_view(entry, matched=False):
    q, x, t = entry["q"], entry["x"], entry["t"]
    ports, profile = roster_view(q,x,t,matched)
    assert entry["arm"] == ("standard" if x==3 else "alternate") and x in (2,3)
    assert entry["ports"] == ports and entry["profile"] == profile
    assert entry["spec"] == {"kind":"exchange", "mark":[x,x-1]}
    assert entry["required"] == list(roster_marks(q,x))
    assert entry["graphs"] == [graph(profile)[2], graph(profile[::-1])[2]]
    TOTAL["frozen_graph_digests"] += 2


def token(items):
    return "".join(map(str,items))


def physical(q,x):
    pair = q[2*x-2:2*x]
    free = sorted(tuple(sorted(q[k:k+2])) for k in range(0,8,2) if k != 2*x-2)
    return token((*pair,*(v for p in free for v in p)))


def registry_expected(x):
    result = {}
    for a,b in combinations(range(8),2):
        if a%2 != b%2 or (a//2-b//2)%2 or (x==2 and (a,b)!=(2,6)):
            continue
        base = [1+int(j in (a,b)) for j in range(8)]
        options = [(v,) if x==3 and j==4 else (v,v+2) for j,v in enumerate(base)]
        active = [j for j,p in enumerate(options) if len(p)>1]
        for q in product(*options):
            if all(q[j]>base[j] for j in active):
                continue
            result.setdefault(physical(q,x),set()).add(token(q))
    return result


def raw_complement(F,n,input_lane):
    shift = n if input_lane else n-4
    pin = 2 if input_lane else 1
    missing = set(range(F+2*n))-{shift+i for i in range(F) if i not in (pin,F-1)}
    border = F+shift-1
    axis = F+2*n-4
    return {(int(i>=border),axis-i if i>=border else i):i for i in missing}


def cut_table(n):
    B = n-4
    return {s:{c:{(0,i) for i in range(c+s)} | {(1,i) for i in range(-3,c-s)}
               for c in range(B+1) if 0<=c+s<=B} for s in (-1,0,1,2)}


def has_nesting(n,states):
    tables = cut_table(n)
    for comb in product(*(list(tables[s].items()) for s in states)):
        chain = sorted(comb,key=lambda p:p[0])
        if all(a<b and A<=B for (a,A),(b,B) in zip(chain,chain[1:])):
            return True
    return False


def audit_block(entry, raw, certificate):
    assert raw["entry"] == entry
    q, x, profile, ports = entry["q"], entry["x"], entry["profile"], entry["ports"]
    n = sum(q)//2
    source, cap, whole = certificate["incoming"], raw["rows"], certificate["combined"]
    F = len(source)
    assert F==10+entry["t"] and len(whole)==F+2*n and len(cap)==2*n+2
    want = Counter(dict(zip(ROLES, q, strict=True))|{"L7":1,"L8":1})
    assert Counter(row[0] for row in cap) == want
    ri, rw = raw_complement(F,n,True),raw_complement(F,n,False)
    assert Counter((a,i) for _,a,i,b,w in cap) == Counter(ri.keys())
    assert Counter((b,w) for _,a,i,b,w in cap) == Counter(rw.keys())
    decoded = set()
    for h,a,i,b,w in cap:
        assert all(type(v) is int for v in (a,i,b,w))
        assert bool(a^b)==(h[0]=="H")
        I,W,k = ri[a,i], rw[b,w],int(h[1:])
        assert W-I==3-k if h[0]=="L" else I+W==F+2*n-1-k
        decoded.add((h,I,W))
    tables = cut_table(n)
    observed = {str(s): cs for s,table in tables.items() if (cs:= [
        c for c,prefix in table.items() if {(b,w) for _,a,i,b,w in cap if i<c} == prefix])}
    assert observed == certificate["marks"]
    assert set(map(str,raw["required"]))<=observed.keys()
    TOTAL["required_marks"] += len(raw["required"])
    TOTAL["all_mark_cuts"] += sum(map(len,observed.values()))
    assert {("L4",2,1,0),("L3",F-1,F-1,0)} <= {tuple(r) for r in source}
    for rows in (source, whole):
        width = len(rows)
        assert sorted(r[1] for r in rows)==sorted(r[2] for r in rows)==list(range(width))
        counts = Counter(r[0] for r in rows)
        assert {(h,e) for h,i,w,e in rows}=={(h,e) for h,c in counts.items() for e in range(c)}
        for h,i,w,e in rows:
            assert all(type(v) is int for v in (i,w,e))
            k=int(h[1:])
            assert w-i==3-k if h[0]=="L" else i+w==width-1-k
    shift=lambda h: h[0]+str(int(h[1:])+4)
    carried = {(shift(h),i+n,w+n-4,e) for h,i,w,e in source if (h,e) not in {("L3",0),("L4",0)}}
    inserted = {r for r in map(tuple,whole) if r not in carried}
    assert {row[:3] for row in inserted}==decoded and len(inserted)==len(cap)
    replacements={tuple(r) for r in certificate["replacements"]}
    assert len(replacements)==2 and {(h,e) for h,_,_,e in replacements}=={("L7",0),("L8",0)}
    assert replacements<=inserted and len(carried)==certificate["ordinary"]==F-2
    labels = {"s:0":22+len(whole)-(9-x), "s:1":0, "s:2":22+len(whole), "s:3":9+x}
    m = labels["s:2"]
    for h,v in ports.items():
        labels[v]=int(h[1:]) if h[0]=="L" else m-int(h[1:])
    for h,i,w,e in whole:
        parent = ports[h]
        child = f"l:{parent[2:]}:{e}"
        assert child not in labels and abs(13+i-labels[parent])==10+w
        labels[child]=13+i
    for j,(p,values) in enumerate(((profile,labels),(profile[::-1],{reverse(k):v for k,v in labels.items()}))):
        roles,edges,ident=graph(p)
        assert ident==entry["graphs"][j] and len(edges)==m
        assert set(roles)==set(values) and sorted(values.values())==list(range(m+1))
        item=certificate["named"][j]
        assert item["labels"]==values and item["graph"]==ident
        actual=[abs(values[u]-values[v]) for u,v in edges]
        flap={"b:0:0":"s:1","b:3:0":"s:2"}
        folded=[abs(values[flap.get(v,u)]-values[v]) if u.startswith("s:") else abs(values[u]-values[v])
                for u,v in edges]
        assert sorted(actual)==sorted(folded)==list(range(1,m+1))
        assert item["actual"]==actual and item["folded"]==folded
        TOTAL["original_differences"]+=len(actual)
        TOTAL["folded_differences"]+=len(folded)
        TOTAL["named_labelings"]+=1
    TOTAL["row_entries"]+=len(source)+len(whole)+len(cap)
    TOTAL["ordinary_carries"]+=len(carried)
    TOTAL["indexed_replacements"]+=2


def main():
    qualification = read(RUN/"QUALIFIED.json")
    stages = {mode:read(RUN/(mode+"-001")/"archive.json",qualification.get(mode))
              for mode in ("fixed","stale","interrupted","science")}
    freeze_id = stages["fixed"]["freeze"]
    assert all(archive["status"]=="PASS" and archive["mode"]==k and archive["freeze"]==freeze_id
               for k,archive in stages.items())
    frozen = read(RUN/"FREEZE.json",freeze_id)
    roster = read(RUN/"ORIGINALS.json",frozen["originals"])
    bindings = {"watchdog":ROOT/"research/d278_terminal_defects/launch.ps1","registration":BASE/"REGISTRATION.md"}
    for name,row in frozen["sources"].items():
        bound(bindings.get(name,ROOT/name),row["sha256"],row["bytes"])
        TOTAL["source_bindings"]+=1
    for name,row in frozen["runtime"].items():
        p = Path(name)
        path = p if p.is_absolute() else ROOT/".venv/d269-runtime"/p
        bound(path,row["sha256"],row["bytes"])
        TOTAL["runtime_bindings"]+=1
    assert not (RUN/"stale-001"/"admission.json").exists()
    assert not (RUN/"interrupted-001"/"receipt.json").exists()
    assert read(RUN/"interrupted-001"/"unsealed.json",stages["interrupted"]["candidate"]) == {
        "state":"raw-only","promoted":False}
    for mode in ("fixed","interrupted","science"):
        gate = read(RUN/(mode+"-001")/"admission.json")
        assert (gate["mode"],gate["freeze"],gate["originals"])==(mode,freeze_id,frozen["originals"])
        assert gate["member"]=={"reported_assigned":1,"pids":[gate["pid"]]}
    f = read(FIXED/"receipt.json",stages["fixed"]["receipt"])
    cross_seal = f["records"]["crosswalk"]
    assert cross_seal["sha256"]==qualification["crosswalk_sha256"] and f["science_nodes"]==0
    cross = read(FIXED/"crosswalk.json",cross_seal["sha256"],cross_seal["bytes"])
    s = read(SCIENCE/"receipt.json",stages["science"]["receipt"])
    science_seal = s["records"]["coverage"]
    coverage = read(SCIENCE/"coverage.json",science_seal["sha256"],science_seal["bytes"])
    for k,v in coverage["science"].items():
        assert s[k]==v
    allgroups={}
    for arm,groups in roster["cases"].items():
        x = 3 if arm=="standard" else 2
        assert {p:{token(entry["q"]) for entry in entries} for p,entries in groups.items()}==registry_expected(x)
        for p,entries in groups.items():
            label=arm+"-"+p
            assert len(entries)==len({token(entry["q"]) for entry in entries})
            for entry in entries:
                check_view(entry)
                q=entry["q"]
                n=sum(q)//2
                assert 5<=n<=12 and has_nesting(n,entry["required"])
                assert sum(q)%2==sum(q[1::2])%2==sum((j//2+1)*v for j,v in enumerate(q))%2==0
            allgroups[label]=entries
            TOTAL["ordered_registry"]+=len(entries)
    assert TOTAL["ordered_registry"]==763 and len(allgroups)==248
    for n,record in roster["masks"].items():
        n=int(n)
        assert [set(map(tuple,p)) for p in record["palettes"]] == [
            set(raw_complement(11,n,True)),set(raw_complement(11,n,False))]
        assert {int(k):{int(c):set(map(tuple,p)) for c,p in cuts.items()} for k,cuts in record["prefix"].items()}==cut_table(n)
    for entry in roster["matched_adverse"].values():
        check_view(entry,True)
        assert entry["q"][1::2]==[1,1,1,1]
        q=entry["q"]
        assert 2*q[0]+q[2]-q[6]>6
    assert len({tuple(e["graphs"]) for e in roster["matched_adverse"].values()})==1
    assert set(cross["restricted"])==set(allgroups)
    assert not set(cross["supplied"]) & set(coverage["physical"])
    assert set(cross["supplied"]) | set(coverage["physical"]) == set(allgroups)
    dispositions=Counter()
    census=Counter()
    selected={}

    def check_disposition(d,entry):
        q,states=entry["q"],entry["required"]
        if d=="LL_CLIPPED_MOMENT":
            assert q[1::2]==[1,1,1,1] and 2*q[0]+q[2]-q[6]>6
        elif d=="HIGH_MARK_INVENTORY":
            assert sum(q[1::2])<4+2*max((0,*states))
        elif d=="ABSENT_JOINT_CUT":
            assert not has_nesting(sum(q)//2,states)
        else:
            assert d in {"SUPPLIED","JOINTLY_EXHAUSTED","INCOMPLETE_PRIMARY","INCOMPLETE_CORROBORATION"}

    for label,entries in allgroups.items():
        by_key={token(entry["q"]):entry for entry in entries}
        arm=entries[0]["arm"]
        for k,d in cross["restricted"][label].items():
            check_disposition(d,by_key[k])
        if label in cross["supplied"]:
            k=cross["supplied"][label]["key"]
            selected[FIXED,label]=by_key[k]
            census[f"{arm}_constructive"]+=1
            continue
        item=coverage["physical"][label]
        assert item==read(SCIENCE/(label+"-terminal.json"))
        if item["supplied"] is not None:
            k=item["supplied"]
            assert list(item["ordered"])[-1]==k and item["ordered"][k]["disposition"]=="SUPPLIED"
            selected[SCIENCE,label]=by_key[k]
            census[f"{arm}_science"]+=1
        else:
            census[f"{arm}_residual"]+=1
        assert list(item["ordered"])==list(by_key)[:len(item["ordered"])]
        if item["supplied"] is None:
            assert set(item["ordered"])==set(by_key)
        for k,record in item["ordered"].items():
            d=record["disposition"]
            check_disposition(d,by_key[k])
            dispositions[d]+=1
            for k2,limit in (("primary",250_000),("independent",500_000)):
                nodes=k2+"_nodes"
                if nodes in record:
                    assert 0<=record[nodes]<=limit
                    TOTAL[nodes]+=record[nodes]
                    TOTAL[k2+"_visits"]+=1
    for k,v in coverage["science"].items():
        assert TOTAL[k]==v
    for label,entry in roster["fixed"].items():
        check_view(entry)
        selected[FIXED,label]=entry
    assert len(cross["supplied"])==f["symbolic"]
    assert 2*sum(p==FIXED for p,label in selected)==f["named_evaluations"]
    assert 2*sum(p==SCIENCE for p,label in selected)==s["named_evaluations"]
    for (folder,label),entry in selected.items():
        cert=read(folder/(label+".json"))
        raw=read(folder/(label+"-raw.json"),cert["raw_sha256"])
        if folder==SCIENCE:
            assert raw["required"]==entry["required"]
        audit_block(entry,raw,cert)
    for folder in (FIXED,SCIENCE):
        assert {p.name[:-len("-raw.json")] for p in folder.glob("*-raw.json")} == {
            label for where,label in selected if where==folder}
    result={"status":"PASS","checker_calls":0,"search_nodes":0,"certificate_count":len(selected),
            "physical_arms":census,"science_dispositions":dispositions,**TOTAL,
            "cpu_seconds":process_time()-CPU,"wall_seconds":perf_counter()-WALL}
    with (BASE/"ARCHIVE_AUDIT.json").open("x",encoding="utf-8",newline="\n") as out:
        out.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    main()
