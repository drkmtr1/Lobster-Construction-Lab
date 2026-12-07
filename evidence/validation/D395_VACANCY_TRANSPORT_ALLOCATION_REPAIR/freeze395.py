"""Independent topology, formula-source, and descriptor freeze for D395."""
from collections import Counter, deque
from hashlib import sha1, sha256
from math import comb, prod
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
SCRATCH=Path(__file__).resolve().parent
CHECKER="d008f35f0843e1a5c770db3e7f42ed7d987360d7"
CASES={
    "A":(4,{},2,0,"p2",13),
    "B":(3,{"p1":("a","b")},2,0,"a",16),
    "C":(4,{"p1":("a",),"p2":("b",)},2,1,"a",20),
    "D":(5,{"p1":("a",),"p2":("b",),"p3":("c",)},1,1,"b",18),
    "E":(5,{"p1":("a",),"p3":("b",)},1,2,"l:p2:0",17),
    "F":(6,{"p1":("a",),"p2":("b",),"p4":("c",)},1,1,"l:p3:0",20),
}
sys.path[:0]=[str(ROOT),str(ROOT/"evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from support366 import Native


def encode(x,lf=True):
    return (json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)+("\n" if lf else "")).encode()


def info(data):
    return {"bytes":len(data),"sha256":sha256(data).hexdigest(),
            "git_blob":sha1(f"blob {len(data)}\0".encode()+data).hexdigest()}


def graph(names,edges):
    return {"vertices":sorted(names),"edges":sorted(sorted(edge) for edge in edges)}


def adjacency(g):
    assert g["vertices"]==sorted(set(g["vertices"])) and g["vertices"]
    assert g["edges"]==sorted(g["edges"]) and len(g["edges"])==len(g["vertices"])-1
    adj={name:set() for name in g["vertices"]}
    for u,v in g["edges"]:
        assert u<v and v not in adj[u] and u not in adj[v]
        adj[u].add(v)
        adj[v].add(u)
    starting=g["vertices"][0]
    reached={starting}
    pending=deque(reached)
    while pending:
        new=adj[pending.popleft()]-reached
        reached|=new
        pending.extend(new)
    assert reached==adj.keys()
    return adj


def checked(g,labels,checker):
    assert labels.keys()==set(g["vertices"])
    assert all(type(x) is int for x in labels.values())
    assert sorted(labels.values())==list(range(len(labels)))
    actual=[abs(labels[u]-labels[v]) for u,v in g["edges"]]
    assert sorted(actual)==list(range(1,len(labels)))
    result=checker(g,labels,info(encode(g,False))["sha256"])
    assert result["valid"] and result["edge_differences"]==actual
    return len(actual)


def d290(spine,off_path):
    order=len(spine)+sum(len(v) for v in off_path.values())
    labels={spine[0]:0}
    remaining=deque(range(1,order))
    current_near_low=True
    for i,u in enumerate(spine):
        next_names=sorted(off_path.get(u,()))
        if i+1<len(spine):
            next_names.append(spine[i+1])
        for name in next_names:
            labels[name]=remaining.pop() if current_near_low else remaining.popleft()
        current_near_low=not current_near_low
    assert not remaining and labels[spine[0]]==0
    return labels


def structures(spec,checker):
    spine_size,off_path,q,t,attachment,order=spec
    spine=[f"p{i}" for i in range(spine_size)]
    roots=set(spine)|{child for children in off_path.values() for child in children}
    H=graph(roots,list(zip(spine,spine[1:]))+[(u,v) for u,children in off_path.items() for v in children])
    f=d290(spine,off_path)
    base_checked=checked(H,f,checker)
    K=len(roots)
    d=q+1
    M=d*K-1
    h={u:d*x for u,x in f.items()}
    source_edges=list(H["edges"])
    for u,g in f.items():
        for j in range(q):
            name=f"l:{u}:{j}"
            h[name]=M-d*g-j
            source_edges.append((u,name))
    for j in range(t):
        name=f"l:p0:{q+j}"
        h[name]=M+1+j
        source_edges.append(("p0",name))
    Q=graph(h,source_edges)
    source_checked=checked(Q,h,checker)
    assert attachment in h and "z" not in h and len(Q["vertices"])+1==order
    T=graph(set(h)|{"z"},Q["edges"]+[(attachment,"z")])
    assert T["edges"] and len(T["vertices"])==order
    source_adj=adjacency(Q)
    target_adj=adjacency(T)
    core=sorted(u for u,ns in target_adj.items() if len(ns)>1)
    assert set(core)==roots|{attachment}
    one_away=set(spine)|{v for u in spine for v in target_adj[u]}
    assert one_away|{v for u in one_away for v in target_adj[u]}==target_adj.keys()
    retained_core={u for u,ns in source_adj.items() if len(ns)>1}
    assert retained_core==roots
    marked=sorted(core,key=h.__getitem__)
    values=[h[u] for u in marked]
    b=len(Q["edges"])
    gaps=[values[0],*[y-x-1 for x,y in zip(values,values[1:])],b-values[-1]]
    assert all(x>=0 for x in gaps) and len(gaps)==len(marked)+1
    assert sum(gaps)==len(Q["vertices"])-len(core)

    singles=[]
    for u in T["vertices"]:
        if len(target_adj[u])!=1:
            continue
        (host,)=target_adj[u]
        reduced=graph(set(T["vertices"])-{u},[e for e in T["edges"] if u not in e])
        reduced_adj=adjacency(reduced)
        assert host in core and all(name in reduced_adj for name in core)
        quotas={v:len(reduced_adj[v]-set(core)) for v in core}
        assert sum(quotas.values())==len(reduced["vertices"])-len(core)
        assert all(len(reduced_adj[v])==1 for v in reduced_adj.keys()-set(core))
        singles.append({
            "removed":[u],"kind":"single","graph":reduced,"digest":info(encode(reduced))["sha256"],
            "skeleton":core,"quotas":quotas,"restored_edges":[sorted((host,u))],
            "boundary":[{"host":host,"removed":u}],
        })
        if u=="z":
            assert reduced==Q
    assert sum(s["removed"]==["z"] for s in singles)==1
    target_quotas={u:len(target_adj[u]-set(core)) for u in core}
    return {
        "H":H,"base_labels":f,"source":Q,"source_labels":h,"target":T,
        "digest":info(encode(T))["sha256"],"H_digest":info(encode(H))["sha256"],
        "source_digest":info(encode(Q))["sha256"],"spine":spine,
        "core":core,"marks":{u:h[u] for u in core},"mark_order":marked,"gaps":gaps,
        "deleted":"z","attachment":attachment,"q":q,"t":t,"d":d,"M":M,"singles":singles,
        "target_quotas":target_quotas,
    },(base_checked,source_checked)


def change(start,delta):
    ans=list(start)
    for i,x in delta:
        ans[i]+=x
    return tuple(ans)


def deficit(base,other):
    return sum(max(0,x-y) for x,y in zip(base,other,strict=True))


GRAMMAR={
    "gap_alphabet":"Q1 alphabet [0,b]; all k+1 gaps before, between and after inherited actual C marks sorted by rank",
    "L0":"G=g+e_j for ascending j; predecessor g; each actual slot in added gap; every actual single deletion",
    "L1":"positive donor i ascending and receivers j<=l in ascending lexicographic order; G=g-e_i+e_j+e_l "
         "nonnegative with D(g,G)=1; deduplicate exact vectors, keeping earliest lineage. For each positive gap "
         "j with D(g,G-e_j)<=1, admit its actual slots and every actual single deletion",
    "deficit":"D(g,v)=sum(max(g_i-v_i,0))",
    "lineage_digest":"SHA256 over streaming canonical sorted-key compact UTF-8 JSON plus LF per accepted distinct "
                     "G in its lane's generation order: {lineage,G,predecessors}. Predecessor entry [gap index, "
                     "actual slot count, predecessor gap vector]. No target coordinates are constructed.",
}


def topology_counts(record):
    g=tuple(record["gaps"])
    n=len(g)
    donors=sum(x>0 for x in g)
    source_residual=sum(g)
    expected_l1=donors*comb(n,2)
    counters=Counter()
    hashes={name:sha256() for name in ("L0","L1")}
    seen={name:set() for name in ("L0","L1")}
    steps=[]
    for j in range(n):
        new=change(g,((j,1),))
        steps.append(("L0",[j],new))
        counters["L0_generation_attempts"]+=1
    for i in range(n):
        if g[i]==0:
            continue
        for j in range(n):
            for l in range(j,n):
                counters["L1_generation_attempts"]+=1
                new=change(g,((i,-1),(j,1),(l,1)))
                if min(new)<0 or deficit(g,new)!=1:
                    counters["L1_guarded_geometry_descriptors_omitted_by_grammar"]+=1
                    continue
                steps.append(("L1",[i,j,l],new))

    for lane,lineage,new in steps:
        if new in seen[lane]:
            counters[lane+"_duplicates"]+=1
            continue
        seen[lane].add(new)
        assert sum(new)==source_residual+1
        if lane=="L0":
            (j,)=lineage
            predecessors=[[j,new[j],g]]
        else:
            predecessors=[]
            for gap,width in enumerate(new):
                if width<=0:
                    continue
                before=change(new,((gap,-1),))
                if deficit(g,before)<=1:
                    predecessors.append([gap,width,before])
            assert {p[0] for p in predecessors}==set(lineage[1:])
        hashes[lane].update(encode({"lineage":lineage,"G":new,"predecessors":predecessors}))
        counters[lane+"_unique_geometries"]+=1
        counters[lane+"_predecessor_gaps"]+=len(predecessors)
        slots=sum(p[1] for p in predecessors)
        counters[lane+"_holes_before_log_replication"]+=slots
        counters[lane+"_unguarded_source_frames_before_guards"]+=len(record["singles"])*len(predecessors)
        counters[lane+"_guarded_hole_log_slots_before_guards"]+=len(record["singles"])*slots
    assert counters["L0_unique_geometries"]==n and counters["L1_unique_geometries"]==expected_l1
    assert counters["L1_generation_attempts"]==donors*comb(n+1,2)
    assert counters["L1_guarded_geometry_descriptors_omitted_by_grammar"]==donors*n
    assert sum(counters[k] for k in ("L0_duplicates","L1_duplicates"))==0
    sizes={
        "original_order":len(record["target"]["vertices"]),
        "source_order":len(record["source"]["vertices"]),
        "actual_mark_count":len(record["core"]),"positive_gaps":donors,
        "single_logs":len(record["singles"]),"residual_source_rows":source_residual,
        "residual_target_rows":source_residual+1,
        "coarse_source_dp_key_bound":max((1<<source_residual)*prod(q+1 for q in row["quotas"].values())
                                         for row in record["singles"]),
        "coarse_target_dp_key_bound":(1<<(source_residual+1))*prod(q+1 for q in record["target_quotas"].values()),
    }
    return {"counts":{**sizes,**counters},"lineage_sha256":{lane:h.hexdigest() for lane,h in hashes.items()}}


def save(name,raw):
    where=SCRATCH/name
    assert not where.exists() and 0<len(raw)<=1<<20
    with where.open("xb") as f:
        assert f.write(raw)==len(raw)


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert all(not (SCRATCH/x).exists() for x in ("FROZEN_ROSTER.json","FREEZE_RECEIPT.json"))
    native=Native(); before=native.sample()
    from lcl.verify import verify_certificate
    checker_id=info((ROOT/"lcl/verify.py").read_bytes())
    assert checker_id["git_blob"]==CHECKER
    roster={}; report={}; maxima=Counter()
    totals=Counter()
    differences=Counter()
    for name,spec in CASES.items():
        rec,(base_n,source_n)=structures(spec,verify_certificate)
        rec.update(topology_counts(rec))
        rec["grammar"]=GRAMMAR
        differences.update(H=base_n,Q1=source_n)
        for key,value in rec["counts"].items():
            totals[key]+=value
            maxima[key]=max(value,maxima[key])
        report[name]={"digest":rec["digest"],"H_digest":rec["H_digest"],"source_digest":rec["source_digest"],
                      "mark_order":rec["mark_order"],"gaps":rec["gaps"],"counts":rec["counts"],
                      "lineage_sha256":rec["lineage_sha256"],"attachment":rec["attachment"],
                      "literal_H_differences":base_n,"literal_Q1_differences":source_n}
        roster[name]=rec
    roster_raw=encode(roster)
    save("FROZEN_ROSTER.json",roster_raw)
    receipt={"status":"PASS","checker":checker_id,"source":info(Path(__file__).read_bytes()),
             "frozen":info(roster_raw),"receipt_scope":"Six literal constructed H and Q1 sources were independently "
             "verified by the unchanged checker. T, each actual deletion, inherited marks and gap descriptor counts use "
             "topology and lengths only. No target rank construction, target admissibility, allocation, alternate source search "
             "or evaluation of a registered target formula.","verification_differences":differences,
             "total_descriptor_counts":totals,"max_per_original":maxima,"cases":report,
             "native_before":before,"native_before_receipt":native.sample()}
    receipt_raw=encode(receipt)
    save("FREEZE_RECEIPT.json",receipt_raw)
    print(json.dumps({**receipt,"receipt":info(receipt_raw),"native_after":native.sample()},sort_keys=True))


if __name__=="__main__":
    main()
