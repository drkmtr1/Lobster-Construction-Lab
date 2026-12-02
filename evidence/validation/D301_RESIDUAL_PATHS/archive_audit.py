"""Independent D301 archive checker, standard library only. Never searches."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter, process_time
import sys

E=Path(__file__).resolve().parent
ROOT=E.parents[2]
EXE=ROOT/".venv/d269-runtime/python.exe"
START_CPU=process_time()
START_WALL=perf_counter()
COUNTS=Counter()


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def charge(n=1):
    COUNTS["events"]+=n
    need(COUNTS["events"]<=800_000 and process_time()-START_CPU<=90 and perf_counter()-START_WALL<=160,
         "independent audit counters")


def read(path,hash_=None,length=None):
    n=path.stat().st_size
    COUNTS["bytes_read"]+=n
    need(COUNTS["bytes_read"]<=64*1024**2,"independent audit input")
    data=path.read_bytes()
    charge(n//64+1)
    got=sha256(data).hexdigest()
    need(len(data)==n and (hash_ is None or got==hash_) and (length is None or length==n),"exact raw audit source: "+path.name)
    return json.loads(data),got


def digest(graph):
    obj={"vertices":sorted(graph["vertices"]),"edges":sorted(sorted(e) for e in graph["edges"])}
    return sha256(json.dumps(obj,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def check_graph(spec):
    row=spec["row"]
    vertices,edges=row["graph"]["vertices"],row["graph"]["edges"]
    core=row["core"]
    charge(len(vertices)+len(edges))
    degree=Counter(v for e in edges for v in e)
    need(len(set(vertices))==len(vertices)==len(edges)+1 and len(set(map(frozenset,edges)))==len(edges)
         and set(core)=={v for v in vertices if degree[v]>1},"actual graph/physical nonleaf core")
    need(row["core_edges"]==[e for e in edges if all(v in core for v in e)],"actual core incidences")
    remaining=set(vertices)-set(core)
    for u,vs in spec["pools"].items():
        need(len(set(vs))==len(vs)==spec["quotas"][u]
             and all(v in remaining and frozenset((u,v)) in set(map(frozenset,edges)) for v in vs),
             "actual unique leaf-parent incidence")
        remaining.difference_update(vs)
    need(not remaining and digest(row["graph"])==row["digest"],"named original digest")
    r=row["reverse_map"]
    need(set(r)==set(vertices) and set(r.values())==set(row["reversed"]["vertices"])
         and len(set(r.values()))==len(vertices)==row["order"]
         and {frozenset(r[v] for v in e) for e in edges}==set(map(frozenset,row["reversed"]["edges"]))
         and digest(row["reversed"])==row["reverse_digest"],"literal reverse")
    if row["spine"]:
        need(row["reverse_spine"]==[r[v] for v in reversed(row["spine"])],"actual reverse spine")
    return row


def registry():
    roster,seal=read(E/"ORIGINALS.json")
    expected={
      "A22":(2,0,0,1,2,2),"A32":(2,0,0,1,3,2),"A23":(2,0,0,1,2,3),
      "B22":(0,1,0,2,2,2,2),"B32":(0,1,0,2,3,2,2),"B23":(0,1,0,2,2,2,3),
      "A33":(2,0,0,1,3,3),"A42":(2,0,0,1,4,2),
      "B33":(0,1,0,2,3,2,3),"B24":(0,1,0,2,2,2,4),
      "C0":(1,0,0,0,1,2,2,2,2),"C1":(1,1,0,0,1,2,2,2,2),
    }
    skeletons={
      "A":("v0 v1 v2 v3 a b","v0-v1 v1-v2 v2-v3 v1-a v2-b"),
      "B":("v0 v1 v2 a0 a1 b0 c0","v0-v1 v1-v2 v0-a0 v0-a1 v1-b0 v2-c0"),
      "C":("v0 v1 v2 v3 v4 a0 a1 b0 b1","v0-v1 v1-v2 v2-v3 v3-v4 v1-a0 v1-a1 v3-b0 v3-b1"),
    }
    got={}
    for spec in roster:
        row=check_graph(spec)
        key=row["case"]
        names,edge_text=skeletons[key[0]]
        core=names.split()
        edges=[e.split("-") for e in edge_text.split()]
        quotas=dict(zip(core,expected[key],strict=True))
        pools={u:[f"leaf:{u}:{i+1}" for i in range(q)] for u,q in quotas.items()}
        vertices=core+[v for u in core for v in pools[u]]
        actual=edges+[[u,v] for u in core for v in pools[u]]
        need(key not in got and quotas==spec["quotas"] and pools==spec["pools"]
             and row["graph"]=={"vertices":vertices,"edges":actual} and row["core"]==core,
             "independently regenerated roster")
        expected_stage="discovery" if key in ("A22","A32","A23","B22","B32","B23") else "holdout"
        spine=[v for v in core if v.startswith("v")]
        need(expected_stage==spec["stage"] and row["spine"]==spine,"stage and physical spine")
        got[key]=spec
    need(set(got)==set(expected),"exact twelve")
    return got,seal


def literal(spec,cert):
    row=check_graph(spec)
    g=row["graph"]
    values=cert["labels"]
    m=len(g["edges"])
    need(set(values)==set(g["vertices"]) and all(type(x) is int for x in values.values())
         and set(values.values())==set(range(m+1)), "original bijection")
    weights=[abs(values[u]-values[v]) for u,v in g["edges"]]
    need(weights==cert["weights"] and sorted(weights)==list(range(1,m+1)),"original differences")
    reverse={row["reverse_map"][v]:x for v,x in values.items()}
    rev_weights=[abs(reverse[u]-reverse[v]) for u,v in row["reversed"]["edges"]]
    need(reverse==cert["reverse"] and rev_weights==cert["reverse_weights"]
         and sorted(rev_weights)==list(range(1,m+1)),"transported reverse differences")
    h={u:values[u] for u in row["core"]}
    A=set(h.values())-{0}
    S={abs(h[u]-h[v]) for u,v in row["core_edges"]}
    R=set(range(1,m+1))-A
    D=set(range(1,m+1))-S
    need(h==cert["core"] and 0 in h.values() and all(cert[k]==sorted(v) for k,v in (
        ("A",A),("S",S),("R",R),("D",D))),"literal palettes")
    arcs=[]
    for kind in ("paths","cycles"):
        for comp in cert[kind]:
            need(bool(comp) and all(len(e)==3 for e in comp),"nonempty typed component")
            first,last=comp[0][0],comp[-1][1]
            if kind=="paths":
                need(first in R-D and last in D-R,"path endpoints")
            else:
                need(first==last and first in R&D,"cycle closure")
            need(all(a[1]==b[0] for a,b in zip(comp,comp[1:])),"directed order")
            arcs.extend(tuple(e) for e in comp)
    expected={(values[v],abs(values[v]-h[u]),u) for u,vs in spec["pools"].items() for v in vs}
    need(len(arcs)==len(R)==len(D) and set(arcs)==expected and len(cert["paths"])==len(S-A),
         "actual full colored port coverage")
    charge(4*m+len(arcs))
    COUNTS["labelings"]+=2
    COUNTS["differences"]+=2*m
    COUNTS["arcs"]+=len(arcs)


def artifact(folder,archive_hash,freeze=None):
    arch,_=read(folder/"archive.json",archive_hash)
    need(arch["status"]=="PASS" and arch["stats"]["active"]==0 and arch["stats"]["lifetime"]==1
         and arch["commit_caps"]==[512*1024**2]*2
         and (freeze is None or arch["freeze"]==freeze),"native lifetime and admitted freeze")
    if arch["receipt"] is None:
        need(not (folder/"receipt.json").exists(),"adverse branch has no release")
        return None
    rec,_=read(folder/"receipt.json",arch["receipt"])
    for name,seal in rec["bindings"].items():
        read(folder/name,seal["sha256"],seal["bytes"])
    return read(folder/"RESULT.json",rec["bindings"]["RESULT.json"]["sha256"])[0]


def invalid(action,wanted):
    try:
        action()
    except ValueError as error:
        need(wanted in str(error),"wrong fixed rejection: "+str(error))
    else:
        raise ValueError("missing fixed rejection")


def fixed():
    from copy import deepcopy
    q=E/"qualification-001"
    gate,_=read(q/"QUALIFIED.json")
    fixedset,_=read(q/"ORIGINALS.json")
    for mode in ("stale","interrupted"):
        need(artifact(q/(mode+"-001"),gate["archives"][mode]) is None,"adverse lifecycle closure")
    evidence=artifact(q/"fixed-001",gate["archives"]["fixed"])
    for key,node in evidence["observations"].items():
        literal(fixedset[key],node)
    scl=evidence["selector_control"]
    need(scl["case"]=="fixed-uniform" and len(scl["observations"])==1 and scl["placements"]<=8,
         "actual deterministic fixed selector execution")
    literal(fixedset["uniform"],scl["observations"][0])
    source=evidence["observations"]["path-source"]
    malformed=deepcopy(source)
    malformed["paths"][0][0][0]=2
    invalid(lambda:literal(fixedset["path-source"],malformed),"path endpoints")
    invalid(lambda:literal(fixedset["uniform"],source),"original bijection")
    return {"checks":"literal independent fixed audit, wrong original and reversed path rejection"}


def results():
    roster,_=registry()
    dispositions={}
    for label,outer_phase in (("discovery","DISCOVERY"),("holdout","HOLDOUTS")):
        stage=E/(label+"-001")
        if not stage.is_dir():
            continue
        freeze,seal=read(stage/"FREEZE.json")
        rows,_=read(stage/"ORIGINALS.json",freeze["originals"])
        allowed={k:s for k,s in roster.items() if s["stage"]==label}
        need(freeze["phase"]==label and rows==list(allowed.values()),"literal frozen stage roster")
        terminal=stage/"CONTROLLER.json"
        parent=read(terminal)[0] if terminal.is_file() else None
        if parent:
            outer,_=read(E/f"OUTER-{outer_phase}.json")
            need(parent["status"]=="PASS" and parent["phase"]==label and parent["freeze"]==seal
                 and set(parent["archives"])==set(allowed) and outer["status"]=="PASS"
                 and outer["native"]["lifetime"]==1+len(allowed) and outer["native"]["active"]==0
                 and outer["commit_caps"]==[512*1024**2,1024**3],"exact stage lifecycle")
        for key,spec in allowed.items():
            path=stage/(label+"-"+key)
            if not (path/"archive.json").is_file():
                dispositions[key]=dict(status="INCOMPLETE" if path.is_dir() else "UNVISITED",positives=0)
                continue
            x=artifact(path,parent["archives"][key] if parent else None,seal)
            need(x["case"]==key and x["original_digest"]==spec["row"]["digest"],
                 "exact frozen named target")
            need(0<=x["placements"]<=100_000 and 0<=x["generated"]<=1_000_000
                 and 0<=x["expanded"]<=1_000_000 and 0<=x["events"]<=5_450_000
                 and 0<=x["cpu_seconds"]<=300 and 0<=x["wall_seconds"]<=600,"literal case counters")
            for cert in x["observations"]:
                literal(spec,cert)
                if label=="holdout":
                    need(cert["core"] in x["derived"] and len(x["derived"])<=8,"literal selector proposal receipt")
            dispositions[key]=dict(status=x["status"],positives=len(x["observations"]))
    return {"provisional":dispositions}


def main():
    need(Path.cwd()==ROOT and Path(sys.executable).resolve()==EXE,"exact audit workspace")
    mode,=sys.argv[1:]
    if mode=="roster":
        got,seal=registry()
        report=dict(originals=seal,keys=list(got),max_order=max(s["row"]["order"] for s in got.values()))
    elif mode=="fixed":
        report=fixed()
    else:
        need(mode=="results","non-search audit scope")
        report=results()
    report.update(status="PASS",metrics=dict(COUNTS),cpu_seconds=process_time()-START_CPU,
                  wall_seconds=perf_counter()-START_WALL)
    payload=(json.dumps(report,indent=2)+"\n").encode()
    with (E/("AUDIT_"+mode.upper()+".json")).open("xb") as f:
        f.write(payload)
    print(mode,report)


if __name__=="__main__":
    main()
