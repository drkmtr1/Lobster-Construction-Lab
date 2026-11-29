"""Read-only independent arithmetic and exact-byte audit of a completed D253 archive."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import process_time, perf_counter

from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse


EVIDENCE = Path(__file__).resolve().parent
ARCHIVE = Path("evidence/runs/d253-size-six-cap-001")
RUNS = Path("runs")
HOSTS = ("L1","L2","L4","L5","L6","H1","H2","H3","H4","H5","H6")
PAIRS = (("L1","H1"),("L2","H2"),("L4","H4"),("L5","H5"),("L6","H6"))


def check(condition,message):
    if not condition:
        raise ValueError(message)


def cap_positive(candidate,used_marks):
    v=candidate["vector"]
    quotas=dict(zip(HOSTS,v,strict=True))|{"L3":1,"L9":1,"L10":1}
    n=(sum(v)+1)//2
    f=17
    hi=f+2*n-6
    old_input=set(range(n,n+f))-{n+2,n+f-1}
    old_weight=set(range(n-6,n-6+f))-{n-5,n+f-7}
    unused=set(range(f+2*n))
    si,sw=unused-old_input,unused-old_weight
    ins,outs=set(),set()
    counts=Counter()
    for h,a,x,b,y in candidate["rows"]:
        check(type(a) is type(b) is type(x) is type(y) is int and a in (0,1) and b in (0,1), "exact tags")
        i,w=(hi-x if a else x),(hi-y if b else y)
        k=int(h[1:])
        if h[0]=="L":
            check(a==b and w-i==3-k,"actual low condition")
        else:
            check(a!=b and i+w==f+2*n-1-k,"actual high condition")
        check(i in si-ins and w in sw-outs,"duplicate or illegal endpoint")
        ins.add(i)
        outs.add(w)
        counts[h]+=1
    check(ins==si and outs==sw and counts==Counter(quotas),"full cap palettes and demands")
    # Use actual raw output complement, tagged only for the cut check.
    outputs={(0,w) if w<f+n-7 else (1,hi-w) for w in sw}
    required={(3 if h[0]=="L" else 5)-int(h[1:]) for h in HOSTS if quotas[h]==5}
    marks={int(s):c for s,c in used_marks.items()}
    check(required<=marks.keys(),"all required marks")
    for s,c in marks.items():
        check(0<=c<=n-6,"actual splice boundary")
        lane=int(s<0)
        p={(1-lane,y) for y in range(c-abs(s),c)}
        r={(lane,y) for y in range(c,c+abs(s))}
        check(p|r<=outputs,"actual required tagged slots")
        used=({(a,y) for a,y in outputs if y<c}-p)|r
        check(all((i<c)==((b,w) in used) for _,_,i,b,w in candidate["rows"]),"actual mark incidence")
    return quotas,n


def variant(target,stage,result,row_quota):
    profile=target["profiles"][stage]
    rows=result["rows"]
    names=result["role_names"]
    g=original(profile)
    h=(len(profile[1])+len(profile[2])+3)//2
    m=len(g["edges"])
    f=len(rows)
    labs=result["original"]["labels"]
    revlabs=result["reverse"]["labels"]
    check(m==2*h+2+f,"original order")
    check(sorted(r[1] for r in rows)==sorted(r[2] for r in rows)==list(range(f)),"final exact palettes")
    check(set(names.values())=={v for v in g["vertices"] if v.startswith("b:")},"exact named roles")
    for slot,x,y,e in rows:
        name=names[slot]
        leaf="l:"+name[2:]+f":{e}"
        check(labs[leaf]==h+3+x and abs(labs[name]-labs[leaf])==h+y,"actual named terminal difference")
    check({(r[0],r[3]) for r in result["cap_replacements"]}=={("L9",0),("L10",0)},
          "both actual incoming anchor indices")
    advance=(profile[0][0]-1)//2
    for slot,x,y,e in result["cap_replacements"]:
        check([slot,x+advance,y+advance,e] in rows,"final cap replacement carries")
    if target["restore"]:
        check({(r[0],r[3]) for r in result["return_replacements"]}=={("L7",0),("L8",0)},
              "restoration anchor indices")
    for s in HOSTS:
        _,a,b=names[s].split(":")
        expected=row_quota[s]+(2+2*(row_quota[s]==5) if stage else 0)
        check(profile[int(a)][int(b)]==expected,"actual cap assignment")
    check(names["H3"].startswith("b:1:") and
          all(names[x].split(":")[1]==names[y].split(":")[1] for x,y in PAIRS),"physical side integrity")
    check(revlabs=={reverse(k):v for k,v in labs.items()},"literal reversal")
    for i,(tree,labels,kind) in enumerate(((g,labs,"original"),(original(profile[::-1]),revlabs,"reverse"))):
        check(identity(tree)==target["graph_digests"][stage][i] and set(labels)==set(tree["vertices"])
              and sorted(labels.values())==list(range(m+1)),"frozen graph and vertex spectrum")
        outside={frozenset((f"b:{s}:0",f"s:{s}")):[f"b:{s}:0",f"s:{1 if s==0 else 2}"] for s in (0,3)}
        diff0=[abs(labels[f"b:{s}:0"]-labels[f"s:{s}"]) for s in (0,3)]
        diff1=[abs(labels[a]-labels[b]) for a,b in outside.values()]
        check(diff0==diff1[::-1] and sorted(diff0)==[3,m-h+1],"literal outside exchange")
        fold=[outside.get(frozenset(e),e) for e in tree["edges"]]
        for edges,record in zip((tree["edges"],fold),result[kind]["spectra"],strict=True):
            diffs=[abs(labels[a]-labels[b]) for a,b in edges]
            check(diffs==record["differences"] and sorted(diffs)==list(range(1,m+1)),"full actual edge spectrum")
            ld=sha256(canonical([labels,sorted(sorted(e) for e in edges)])).hexdigest()
            check(ld==record["labeled"] and identity(dict(tree,edges=edges))==record["identity"],"fold/graph digest")
    return 4*m, f


def main():
    start,cpu=perf_counter(),process_time()
    input_bytes=0

    def raw(path):
        nonlocal input_bytes
        with path.open("rb") as stream:
            data=stream.read(2_000_001)
        input_bytes+=len(data)
        check(input_bytes<=240*1024**2 and len(data)<=2_000_000,"post audit input cap")
        check(process_time()-cpu<=150 and perf_counter()-start<=240,"post audit reserve")
        return data

    inventory=json.loads(raw(ARCHIVE/"INVENTORY.json"))
    for name,expected in inventory.items():
        saved=raw(ARCHIVE/name)
        check({"bytes":len(saved),"sha256":sha256(saved).hexdigest()}==expected,"immutable archive identity")
        original_path=(RUNS/ARCHIVE.name/name if (RUNS/ARCHIVE.name/name).exists() else RUNS/name)
        check(raw(original_path)==saved,"exact original and archived bytes")
    targets=json.loads(raw(EVIDENCE/"ORIGINALS.json"))
    terminal=json.loads(raw(ARCHIVE/"terminal.json"))
    restored=outputs=checked=marks=0
    normalized={}
    splits=Counter()
    supplied=[]
    for name in sorted(inventory):
        if not name.startswith("type-"):
            continue
        doc=json.loads(raw(ARCHIVE/name))
        t=targets["types"][doc["id"]]
        candidate=doc["candidate"]
        if candidate not in normalized:
            rows=json.loads(raw(ARCHIVE/candidate))
            q,n=cap_positive(rows,doc["marks"])
            normalized[candidate]=(q,n,doc["marks"])
            marks+=len(doc["marks"])
        q,n,mark_map=normalized[candidate]
        check(doc["marks"]==mark_map,"repeated candidate mark identity")
        mask=doc["mask"]
        check(type(mask) is int and 0<=mask<32,"exact physical mask")
        cap=[[],[]]
        cap[0].append(q["H3"])
        for i,(low,high) in enumerate(PAIRS):
            cap[0 if mask>>i&1 else 1].extend((q[low],q[high]))
        check([sorted(side) for side in cap]==t["cap"],"independent physical crosswalk")
        splits[len(cap[0])]+=1
        check(name==f"type-{doc['id']:03}.json" and len(doc["variants"])==2,"unique exact type record")
        for stage,result in enumerate(doc["variants"]):
            edges,num_rows=variant(t,stage,result,q)
            outputs+=edges
            restored+=num_rows
            checked+=2
        supplied.append(t["id"])
    for t in targets["controls"]:
        q={h:1 for h in HOSTS}
        controls=json.loads(raw(ARCHIVE/(t["id"]+".json")))
        for stage,result in enumerate(controls):
            edges,num_rows=variant(t,stage,result,q)
            outputs+=edges
            restored+=num_rows
            checked+=2
    check(supplied==terminal["covered"] and sorted(set(range(2002))-set(supplied))==terminal["unresolved"],
          "actual exact coverage partition")
    check(checked==terminal["checker_calls"] and set(targets["hard"]+targets["units"])<=set(supplied),
          "observed required controls")
    report={"accepted_widened_types":len(supplied),"unresolved":terminal["unresolved"],
            "coverage_by_left_count":dict(sorted(splits.items())),
            "normalized_candidates":len(normalized),"normalized_rows":sum(2*n+2 for _,n,_ in normalized.values()),
            "verified_candidate_marks":marks,"full_named_row_count":restored,"named_evaluations":checked,"verified_endpoint_differences":outputs,
            "spectra":2*checked,"immutable_raw_records":len(inventory),
            "archive_raw_bytes":sum(x["bytes"] for x in inventory.values()),"input_bytes":input_bytes,
            "protected_calls_this_audit":0,"events_reserved":5_000_000,
            "worker_cpu_seconds":process_time()-cpu,"worker_wall_seconds":perf_counter()-start}
    with (EVIDENCE/"SCIENCE_AUDIT.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(report,f,indent=2)
        f.write("\n")
    print(json.dumps(report))


if __name__=="__main__":
    main()
