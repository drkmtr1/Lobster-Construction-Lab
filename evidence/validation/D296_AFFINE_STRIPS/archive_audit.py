"""Independent literal affine and boundary audit. No solver, checker, or native imports."""

from hashlib import sha256
from collections import Counter
from math import comb
import json
from pathlib import Path
import sys
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNTIME = ROOT / ".venv/d269-runtime"
READS = [0, 0]


def require(ok, text):
    if not ok:
        raise ValueError(text)


def raw(path, seal=None, size=None):
    data = path.read_bytes()
    READS[0] += 1
    READS[1] += len(data)
    require(READS[1] <= 22*1024**2, "independent audit read reserve")
    require(size is None or len(data) == size, f"actual bytes at {path.name}")
    require(seal is None or sha256(data).hexdigest() == seal, f"actual digest at {path.name}")
    return data


def read(path, seal=None, size=None):
    return json.loads(raw(path, seal, size))


def digest(graph):
    canonical = dict(vertices=sorted(graph["vertices"]), edges=sorted(sorted(e) for e in graph["edges"]))
    canonical.update({key: graph[key] for key in ("profile","spine","roles") if key in graph})
    return sha256(json.dumps(canonical, sort_keys=True, separators=(",",":"), ensure_ascii=False).encode()).hexdigest()


def literal(row, values, final=False):
    graph = row["graph"]
    names = graph["vertices"]
    require(len(values) == len(names) == len(set(values)) and all(type(x) is int for x in values), "literal integer palette")
    require(values and min(values) == 0 and max(values) <= row["cap"], "literal span cap")
    labels = dict(zip(names, values))
    n = len(graph["edges"])
    differences = [abs(labels[u]-labels[v]) for u,v in graph["edges"]]
    require(sorted(differences) == list(range(1,n+1)), "actual full spectrum")
    if final:
        require(sorted(values) == list(range(n+1)), "ordinary final palette")
        inv = {row["reverse_map"][u]: x for u,x in labels.items()}
        require(set(inv) == set(row["reversed"]["vertices"]) and sorted(abs(inv[u]-inv[v]) for u,v in row["reversed"]["edges"]) == sorted(differences), "literal reversal spectrum")
    return differences


def independently_group(row):
    graph = row["graph"]
    neighbors = {v: [] for v in graph["vertices"]}
    for u,v in graph["edges"]:
        neighbors[u].append(v)
        neighbors[v].append(u)
    core = {v for v in neighbors if len(neighbors[v]) > 1} if len(neighbors) > 2 else set(neighbors)
    core_edges = [e for e in graph["edges"] if set(e) <= core]
    pools = {u: set(neighbors[u])-core for u in core}
    require(core == set(row["core"]) and core_edges == row["core_edges"]
            and pools == {k:set(v) for k,v in row["leaf_pools"].items()}
            and row["cap"] == len(core_edges)+len(graph["edges"]), "actual core and cap")
    require(digest(graph)==row["digest"] and digest(row["reversed"])==row["reverse_digest"], "actual graph seals")
    reverse = row["reverse_map"]
    require({frozenset(reverse[v] for v in e) for e in graph["edges"]} == {frozenset(e) for e in row["reversed"]["edges"]}, "actual reverse edge map")
    return pools, core_edges


def freeze_audit(folder):
    data = raw(folder/"FREEZE.json")
    freeze = json.loads(data)
    require(freeze["source_paths"].keys()==freeze["source"].keys(), "complete source paths")
    for label, record in freeze["source"].items():
        raw(ROOT/freeze["source_paths"][label],record["sha256"],record["bytes"])
    for name, record in freeze["runtime"].items():
        raw(RUNTIME/name,record["sha256"],record["bytes"])
    return freeze, sha256(data).hexdigest()


def lifecycle(base, mode, seal):
    folder=base/(mode+"-001")
    archived=read(folder/"archive.json")
    require(archived["status"]=="PASS" and archived["freeze"]==seal and archived["mode"]==mode
            and archived["stats"]["active"]==0 and archived["stats"]["lifetime"]==1
            and archived["commit_caps"]==[512*1024**2]*2 and max(archived["peak_commit"])<=512*1024**2,"literal native archive")
    if mode in ("fixed","science"):
        receipt=read(folder/"receipt.json",archived["receipt"])
        require(receipt["status"]=="PASS" and receipt["freeze"]==seal,"literal result receipt")
        for file,info in receipt["bindings"].items():
            raw(folder/file,info["sha256"],info["bytes"])
        return receipt
    require(archived["receipt"] is None and not (folder/"receipt.json").exists(),"no result from adverse native branch")
    return None


def audit_lift(case, record):
    row=case["row"]
    graph=row["graph"]
    independently_group(row)
    values=record["labels"]
    differences=literal(row,values,True)
    labels=dict(zip(graph["vertices"],values))
    base=case["base"]
    d=case["stride"]
    M=len(base)-1
    old_edges=[e for e in graph["edges"] if set(e)<=set(base)]
    require(record["base"]==base and record["stride"]==d and values==case["labels"]
            and record["hosts"]==case["hosts"] and sorted(base.values())==list(range(M+1))
            and sorted(abs(base[u]-base[v]) for u,v in old_edges)==list(range(1,M+1))
            and all(labels[v]==d*g for v,g in base.items()),"fixed independent base and exact scale")
    edge_id={frozenset(e):i for i,e in enumerate(graph["edges"])}
    added={t["leaf"]:t for t in record["physical"]}
    require(len(added)==len(record["physical"]) and set(added)==set(labels)-set(base),"exact actual leaf names")
    tail=[]
    paired=[{} for _ in range((d-1)//2)]
    self_row={}
    for leaf,t in added.items():
        x=labels[leaf]
        u=t["host"]
        w=abs(x-labels[u])
        require(u in case["hosts"] and t["label"]==x and t["weight"]==w
                and sum(leaf in e for e in graph["edges"])==1 and edge_id[frozenset((leaf,u))]==t["edge"],
                "exact named old host and edge")
        color=base[u]
        if x>d*M:
            require(x==w and color==0,"exact forced tail")
            tail.append(x)
            continue
        xres=x%d
        wres=w%d
        rank=min(xres,d-xres)
        require(rank>0 and rank==min(wres,d-wres),"literal residue pair")
        if xres==d-xres:
            self_row[x//d]=[w//d,color]
        else:
            source=x//d+M*(xres!=rank)
            target=w//d+M*(wres!=rank)
            paired[rank-1][source]=[target,color]
    require(record["tail"]==sorted(tail)==list(range(d*M+1,len(values))),"complete tail inventory")
    recomputed=[[layer[q] for q in range(2*M)] for layer in paired]
    central=[self_row[q] for q in range(M)] if d%2==0 else []
    require(record["pair_layers"]==recomputed and record["central"]==central,"exact independent layer reconstruction")
    before=Counter((source,*arc) for layer in recomputed for source,arc in enumerate(layer))
    after=Counter((source,*arc) for layer in record["pooled_matchings"] for source,arc in enumerate(layer))
    require(before==after and all(sorted(target for target,_ in layer)==list(range(2*M))
                                  for layer in record["pooled_matchings"]),"exact Hall extraction with color custody")
    return dict(stride=d,retained_edges=M,pendants=len(added),layer_arcs=sum(map(len,recomputed))+len(central),
                pairs=len(paired),self_row=bool(central),tail=len(tail),spectrum=differences)


def coordinate(d,x):
    residue=x%d
    if residue<=d-residue:
        return min(residue,d-residue), (x-residue)//d, 1
    return d-residue,(x+d-residue)//d,-1


def tables_literal(spec,d):
    m=spec["M"]*d+spec["c"]
    h={u:a*d+b for u,(a,b) in spec["terms"].items()}
    D=set(range(1,m+1))-{abs(h[u]-h[v]) for u,v in spec["edges"]}
    R=set(range(m+1))-set(h.values())
    records=[dict(labels=[],weights=[],arcs=[]) for _ in range(d//2+1)]
    for v in R:
        r,q,s=coordinate(d,v)
        records[r]["labels"].append([q,s])
    for v in D:
        r,q,s=coordinate(d,v)
        records[r]["weights"].append([q,s])
    legal=[]
    for x in sorted(R):
        r,q,s=coordinate(d,x)
        for u in spec["hosts"]:
            y=abs(x-h[u])
            if y in D:
                rr,qq,ss=coordinate(d,y)
                first=min(r,rr)
                require(max(r,rr)-first<=spec["K"],"literal exact bandwidth")
                records[first]["arcs"].append([r-first,q,s,rr-first,qq,ss,u])
                legal.append((x,y,u))
    for item in records:
        for values in item.values():
            values.sort()
    require(all(item==records[7] for item in records[7:len(records)-7]),"literal homogeneous interior")
    return dict(prefix=records[:7],interior=records[7],suffix=records[-7:]),legal


def registry_audit(rows,tables):
    actual=[]
    expected=[("A",3,{"r":[0,0],"a":[1,0],"b":[2,2],"c":[3,0]},
               [["r","a"],["r","b"],["r","c"]],["a","b","c"],["r"]),
              ("B",5,{"r":[0,0],"t":[3,0],"a":[5,0],"b":[4,2],"c":[1,0],"e":[2,0]},
               [["r","t"],["r","a"],["r","b"],["t","c"],["t","e"]],["a","b","c","e"],["r","t"])]
    require(len(rows)==2 and set(tables)=={"A","B"},"exact symbolic registry")
    for item,(key,M,terms,edges,hosts,spine) in zip(rows,expected):
        require((item["case"],item["M"],item["terms"],item["edges"],item["hosts"],item["spine"])==
                (key,M,terms,edges,hosts,spine) and item["c"]==0 and item["K"]==2
                and item["minimum_scale"]==32 and item["parity"]==0 and item["side_extra"]==4
                and item["base_interior"]==[3,8] and item["walk_lengths"]==[1,4],"exact frozen parameters and bounds")
        mapping=item["reverse_map"]
        require({frozenset(mapping[u] for u in edge) for edge in edges}=={frozenset(edge) for edge in item["reflected_edges"]}
                and item["reverse_spine"]==[mapping[u] for u in reversed(spine)],"actual reverse original family construction")
        scales=[]
        for d in (32,34):
            profile,legal=tables_literal(item,d)
            require(profile==tables[key],"independent literal table matches closed formulas")
            heavy=[(x,u) for x,y,u in legal if y==M*d-2]
            shifted=[(x,u) for x,y,u in legal if y==(M-1)*d]
            require(heavy==[(2,"c" if key=="A" else "a")] and shifted==[(2,"b")],"literal forced collision")
            scales.append(dict(scale=d,legal_arcs=len(legal),forced_weights=[M*d-2,(M-1)*d],shared_label=2))
        actual.append(dict(case=key,tables_checked=scales,proof="SYMBOLIC_FORCED_LABEL_COLLISION"))
    return actual


def audit_strip(case,record):
    row=case["row"]
    spec=case["spec"]
    d=case["d"]
    values=case["labels"]
    ordinary=literal(row,values,True)
    graph=row["graph"]
    mapping=dict(zip(graph["vertices"],values))
    pool,actual_core_edges=independently_group(row)
    terms=spec["terms"]
    require(set(pool)==set(terms) and {frozenset(x) for x in spec["edges"]}=={frozenset(x) for x in actual_core_edges}
            and all(mapping[u]==a*d+b for u,(a,b) in terms.items()) and d==record["d"],"literal affine original core")
    expected={(mapping[v],abs(mapping[v]-mapping[u]),u) for u,group in pool.items() for v in group}
    require(expected=={tuple(edge) for edge in record["edges"]} and len(expected)==len(record["edges"]),"literal exact residual host assignments")
    check=[]
    for r in range(d//2+1):
        selected=0
        future=[]
        for x,y,u in expected:
            left=(0,*coordinate(d,x))
            right=(1,*coordinate(d,y))
            first=min(left[1],right[1])
            selected+=first==r
            if first<=r:
                future.extend(list(cell) for cell in (left,right) if cell[1]>r)
        check.append(dict(column=r,selected=selected,future=sorted(future)))
    require(record["trace"]["columns"]==check and record["trace"]["counts"]==dict(Counter(u for _,_,u in expected)),"exact literal frontier and counts")
    return dict(scale=d,placements=len(expected),count_vector=record["trace"]["counts"],spectrum=ordinary)


def main():
    start=perf_counter()
    cpu=process_time()
    fixed=HERE/"fixed-release-001"
    freeze,seal=freeze_audit(fixed)
    roster=read(fixed/"ORIGINALS.json",freeze["originals"])
    rows=read(fixed/"REGISTRY.json",freeze["registry"])
    ready=read(fixed/"QUALIFIED.json")
    require(ready["freeze"]==seal and ready["registry"]==freeze["registry"],"native fixed qualification identity")
    receipt=lifecycle(fixed,"fixed",seal)
    for state in ("stale","interrupted"):
        lifecycle(fixed,state,seal)
    folder=fixed/"fixed-001"
    inputs=read(folder/"CONTROL_RESULTS.json")
    tables=registry_audit(rows,read(folder/"TABLES.json"))
    strips={}
    residues={}
    for key,record in inputs["operands"].items():
        case=roster[key]
        if "spec" in case:
            strips[key]=audit_strip(case,record)
        else:
            residues[key]=audit_lift(case,record)
    require(len(strips)==8 and len(residues)==2,"all named constructive controls")
    for d in (5,6):
        count=Counter()
        pair=(d-1)//2
        for j in range(pair+1):
            for center in (0,1) if d%2==0 else (0,):
                q=2*j+center
                count[q,d-1-q]+=comb(pair,j)
        expected=[[*key,v] for key,v in sorted(count.items())]
        require(inputs["small_profiles"][str(d)]==expected,"literal tiny exact count vectors")
    require(inputs["sign_cases"]==[False,False,False,True,True,True] and inputs["d295_rank_trials"]==32,"fixed valid and adverse scope")
    check=0
    for case in roster.values():
        if "labels" in case:
            check+=len(literal(case["row"],case["labels"],True))
    check+=len(literal(roster["d294-regression"]["row"],inputs["d294_labels"],True))
    check+=len(literal(roster["n159"]["row"],inputs["history"]["shifted_residues"],True))
    end=inputs["history"]["n225_history"][-1]
    check+=len(literal(roster["n225"]["row"],[x-min(end) for x in end],True))
    require(receipt["science_nodes"]==0 and not list(HERE.glob("science-release-*")),"closed scientific gate")
    record=dict(status="PASS",registered=len(rows),scientific_starts=0,fixed_freeze=seal,source_bindings=len(freeze["source"]),
                runtime_bindings=len(freeze["runtime"]),fixed_named=receipt["named_evaluations"],strip_controls=strips,
                retained_residue_controls=residues,registered_tables=tables,original_and_reverse_differences=2*check,
                reads=READS[0],read_bytes=READS[1],cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start)
    with (HERE/"ARCHIVE_AUDIT.json").open("x",encoding="utf8",newline="\n") as stream:
        json.dump(record,stream,separators=(",",":"))
        stream.write("\n")


if __name__=="__main__":
    require(not sys.argv[1:],"fixed-only independent audit")
    main()


