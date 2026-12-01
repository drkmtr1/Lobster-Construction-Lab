"""Independent D282 archive audit. No search, protected checker or project imports."""

from collections import Counter
from hashlib import sha1, sha256
from itertools import accumulate, product
import json
from pathlib import Path
from time import perf_counter, process_time


BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
RELEASE = BASE / "release-001"
PRIOR = ROOT / "evidence/validation/D281_SIBLING_INFLATION"
PRIOR_ARTIFACTS = {
    "accepted_originals": PRIOR / "release-002/ORIGINALS.json",
    "accepted_masks": PRIOR / "release-002/science-001/MASKS.json",
    "accepted_witnesses": PRIOR / "release-002/science-001/WITNESSES.json",
}
LOG = Counter()
CPU, WALL = process_time(), perf_counter()


def read(path, binding=None, *, parse=True):
    data = path.read_bytes()
    LOG["bytes_read"] += len(data)
    assert LOG["bytes_read"] < 16*1024**2 and process_time()-CPU < 10 and perf_counter()-WALL < 30
    seal = sha256(data).hexdigest()
    if isinstance(binding, dict):
        assert len(data) == binding["bytes"] and seal == binding["sha256"], path
        if "git_blob" in binding:
            blob = sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
            assert blob == binding["git_blob"], path
            LOG["prior_git_blob_identities"] += 1
    elif binding is not None:
        assert seal == binding, path
    if binding is not None:
        LOG["hash_matches"] += 1
    return (json.loads(data) if parse else None), seal


def graph(profile):
    spine = [f"s:{i}" for i in range(len(profile))]
    vertices = {v:dict(kind="spine",section=i) for i,v in enumerate(spine)}
    edges = list(zip(spine,spine[1:]))
    for s,quotas in enumerate(profile):
        for j,q in enumerate(quotas):
            assert type(q) is int and q>=0
            branch = f"b:{s}:{j}"
            vertices[branch] = dict(kind="branch",section=s,branch=j)
            edges.append((spine[s],branch))
            for k in range(q):
                child = f"l:{s}:{j}:{k}"
                vertices[child] = dict(kind="leaf",section=s,branch=j,leaf=k)
                edges.append((branch,child))
    record = dict(profile=profile,roles=vertices,spine=spine,vertices=sorted(vertices),
                  edges=sorted(sorted(x) for x in edges))
    seal = sha256(json.dumps(record,sort_keys=True,separators=(",", ":"),allow_nan=False).encode()).hexdigest()
    return vertices,edges,seal


def sibling_groups(profile):
    # Construct groups from actual endpoint incidences and physical depth.
    vertices,edges,_ = graph(profile)
    listed = {}
    parents = dict((v,u) for u,v in edges)
    for v,data in vertices.items():
        if data["kind"]=="leaf" or (data["kind"]=="branch" and profile[data["section"]][data["branch"]]==0):
            listed.setdefault(parents[v],[]).append(v)
    return {p:listed[p] for p in sorted(listed,key=lambda v:(int(v.split(":")[1]),v[0]!="s",
                                                           int(v.split(":")[2]) if v[0]=="b" else -1))}


def increase(profile, increments):
    changed = [part.copy() for part in profile]
    for p,qty in increments.items():
        kind, section, *branch = p.split(":")
        if kind=="s":
            changed[int(section)] += [0]*qty
        else:
            changed[int(section)][int(branch[0])] += qty
    return changed


def check_template(t,key,profile,mask,split=True,override=None):
    siblings=sibling_groups(profile)
    original_nodes,original_edges,_=graph(profile)
    leafs={v for xs in siblings.values() for v in xs}
    structures=[v for v in original_nodes if v not in leafs]
    names=structures.copy()
    structure_indices={v:i for i,v in enumerate(structures)}
    widths=[1]*len(structures)
    edges=[[structure_indices[a],structure_indices[b]] for a,b in original_edges
           if a in structure_indices and b in structure_indices]
    groups=[]
    baseline,extension={},{}
    for position,(p,children) in enumerate(siblings.items()):
        marked=bool(mask & 1<<position)
        local=[1,2] if split and marked and len(children)==1 else [1]*len(children)
        if override:
            local=override.get(p,local)
        slots=list(range(len(names),len(names)+len(local)))
        groups.append([structure_indices[p],slots,marked])
        edges.extend([structure_indices[p],slot] for slot in slots)
        names.extend(f"slot:{position}:{ordinal}" for ordinal in range(len(local)))
        widths.extend(local)
        baseline[p]=sum(local)-len(children)
        extension[p]=2*marked
    base=increase(profile,baseline)
    plus=increase(base,extension)
    expected=dict(key=key,original=profile,mask=mask,names=names,structural=len(structures),widths=widths,
                  edges=edges,groups=groups,base=base,plus=plus,
                  digests=[[graph(p)[2],graph(p[::-1])[2]] for p in (base,plus)])
    assert t==expected, key
    assert sum(widths)==len(graph(base)[0]) and sum(widths)+2*mask.bit_count()==len(graph(plus)[0])
    LOG["frozen_graph_digests"] += 4


def colors(t):
    marks={v:int(marked) for _,slots,marked in t["groups"] for v in slots}
    return [(int(v in marks),w,marks.get(v,0)) for v,w in enumerate(t["widths"])]


def tree_code(t):
    """An independent unrooted isomorphism code rooted only at tree centers."""
    adj=[set() for _ in t["names"]]
    for a,b in t["edges"]:
        adj[a].add(b)
        adj[b].add(a)
    deg=[len(n) for n in adj]
    active=set(range(len(adj)))
    while len(active)>2:
        peel={v for v in active if deg[v]<=1}
        assert peel
        for v in peel:
            for u in adj[v]:
                deg[u]-=1
        active-=peel
    tags=colors(t)
    def rooted(v,prev):
        return tags[v],tuple(sorted(rooted(u,v) for u in adj[v] if u!=prev))
    centers=sorted(active)
    if len(centers)==1:
        return (rooted(centers[0],None),)
    left,right=centers
    assert right in adj[left]
    return tuple(sorted((rooted(left,right),rooted(right,left))))


def check_map(a,b,permutation):
    assert sorted(permutation)==list(range(len(a["names"])))==list(range(len(b["names"])))
    ca,cb=colors(a),colors(b)
    assert all(ca[i]==cb[j] for i,j in enumerate(permutation))
    translated={frozenset((permutation[x],permutation[y])) for x,y in a["edges"]}
    assert translated=={frozenset(e) for e in b["edges"]}
    attached={(permutation[p],frozenset(permutation[x] for x in leaves),m) for p,leaves,m in a["groups"]}
    assert attached=={(p,frozenset(leaves),m) for p,leaves,m in b["groups"]}
    LOG["colored_maps"] += 1
    LOG["mapped_slots"] += len(permutation)


def intervals(t,order,widths):
    palette=dict(zip(order,accumulate([0]+[widths[i] for i in order]),strict=False))
    edge_slots=[]
    for u,v in t["edges"]:
        assert widths[u]==1 or widths[v]==1
        p,q=palette[u],palette[v]
        lo,hi=(u,v) if p<q else (v,u)
        edge_slots.append((palette[hi]-palette[lo]-widths[lo]+1,palette[hi]-palette[lo]+widths[hi]-1))
    return palette,edge_slots


def contiguous(edges,rank):
    ends=0
    for edge in rank:
        lo,hi=edges[edge]
        if lo!=ends+1 or hi<lo:
            return False
        ends=hi
    return True


def assign(t,profile,order,widths):
    placement,_=intervals(t,order,widths)
    on_slot={i:[t["names"][i]] for i in range(t["structural"])}
    base_groups,new_groups=sibling_groups(t["base"]),sibling_groups(profile)
    added_edges=set()
    for p,slots,_ in t["groups"]:
        p_name=t["names"][p]
        old=base_groups[p_name]
        real=new_groups[p_name]
        assert real[:len(old)]==old
        breaks=list(accumulate([0]+[t["widths"][i] for i in slots]))
        extra_cuts=list(accumulate([len(old)]+[widths[i]-t["widths"][i] for i in slots]))
        assert breaks[-1]==len(old) and extra_cuts[-1]==len(real)
        for sx,i in enumerate(slots):
            assert extra_cuts[sx]<=extra_cuts[sx+1]
            original_names=old[breaks[sx]:breaks[sx+1]]
            fresh_names=real[extra_cuts[sx]:extra_cuts[sx+1]]
            on_slot[i]=original_names+fresh_names
            assert len(on_slot[i])==widths[i]
            added_edges.update((p_name,leaf) for leaf in fresh_names)
            LOG["retained_slot_name_checks"] += len(original_names)
            LOG["new_sibling_name_checks"] += len(fresh_names)
    assert set(on_slot)==set(order)
    out={name:placement[i]+j for i,names in on_slot.items() for j,name in enumerate(names)}
    for i,names in on_slot.items():
        assert len(names)==sum(name in out for name in names)==widths[i]
    actual_nodes,actual_edges,_=graph(profile)
    assert out.keys()==actual_nodes.keys() and set(out.values())==set(range(len(actual_nodes)))
    assert set(graph(t["base"])[1]) | added_edges == set(actual_edges)
    return out


def reverse(v,n):
    parts=v.split(":")
    parts[1]=str(n-1-int(parts[1]))
    return ":".join(parts)


def spectra(profile,labels,expected=None,archive=None,subset=False):
    for rev in (0,1):
        p=profile[::-1] if rev else profile
        actual={reverse(v,len(p)):q for v,q in labels.items()} if rev else labels
        roles,edges,seal=graph(p)
        assert actual.keys()==roles.keys() and all(type(a) is int for a in actual.values())
        assert set(actual.values())==set(range(len(roles)))
        weights=[abs(actual[u]-actual[v]) for u,v in edges]
        assert sorted(weights)==list(range(1,len(roles)))
        if expected is not None:
            assert seal==expected[rev]
        if archive is not None:
            assert archive[rev]==dict(labels=actual,differences=weights,digest=seal)
        prefix="exact_d281_subset" if subset else "archived"
        LOG[prefix+"_named_labelings"] += 1
        LOG[prefix+"_endpoint_differences"] += len(weights)


def verify_certificate(t,record,old_target=None):
    order,rank=record["order"],record["edge_order"]
    assert sorted(order)==list(range(len(t["names"])))
    assert sorted(rank)==list(range(len(t["edges"])))
    widths=t["widths"]
    _,before=intervals(t,order,widths)
    assert contiguous(before,rank) and before[rank[-1]][1]==sum(widths)-1
    if "before" in record:
        assert record["before"]==[[left,right-left+1] for left,right in before]
    new=widths.copy()
    selective=widths.copy()
    old_groups=sibling_groups(t["original"])
    if t["key"]=="weighted":
        unit=[1]*len(widths)
        assert sorted(lo for lo,hi in intervals(t,order,unit)[1])==[1,2,2,4,5,6]
    if t["key"]=="coupled":
        assert "directions" not in record
        for _,leaves,mark in t["groups"]:
            if mark:
                p,=leaves
                trial=widths.copy()
                trial[p]+=2
                assert not contiguous(intervals(t,order,trial)[1],rank)
                new[p]+=2
        assert new==record["widths"]
    else:
        owner = {frozenset(leaves):p for p,leaves,mark in t["groups"] if mark}
        used = set()
        e_rank={e:i for i,e in enumerate(rank)}
        position={v:i for i,v in enumerate(order)}
        incident={slot:e for e,edge in enumerate(t["edges"]) for slot in edge if slot>=t["structural"]}
        for u,a,v,b in record["directions"]:
            mark=frozenset((u,v))
            assert mark in owner and mark not in used and u!=v
            assert type(a) is type(b) is int and a>=0 and b>=0 and a+b==2
            used.add(mark)
            trial=widths.copy()
            trial[u]+=a
            trial[v]+=b
            assert contiguous(intervals(t,order,trial)[1],rank)
            for edge,(lo,hi) in enumerate(t["edges"]):
                left,right=sorted((position[lo],position[hi]))
                slope=a*(int(left<position[u]<right)-int(e_rank[incident[u]]<e_rank[edge]))
                slope+=b*(int(left<position[v]<right)-int(e_rank[incident[v]]<e_rank[edge]))
                assert slope==0
                LOG["coefficient_entries"] += 1
            new[u]+=a
            new[v]+=b
            if len(old_groups[t["names"][owner[mark]]])==2:
                selective[u]+=a
                selective[v]+=b
            LOG["independent_growth_directions"] += 1
        assert used==owner.keys()
    _,after=intervals(t,order,new)
    assert contiguous(after,rank) and after[rank[-1]][1]==sum(new)-1
    for j,(p,w) in enumerate(((t["base"],widths),(t["plus"],new))):
        labels=assign(t,p,order,w)
        spectra(p,labels,t["digests"][j],record["base" if j==0 else "expanded"])
    if old_target is not None:
        desired,old_seals=old_target
        assert contiguous(intervals(t,order,selective)[1],rank)
        spectra(desired,assign(t,desired,order,selective),old_seals,subset=True)
    LOG["certificates_reconstructed"] += 1


def bindings():
    frozen,freeze=read(RELEASE/"FREEZE.json")
    roster,_=read(RELEASE/"ORIGINALS.json",frozen["originals"])
    accepted,_=read(PRIOR/"MANIFEST.json","809d515379ef961d4492726e26ebe3b0a7dc999677362ed67a9d3c0b77f9b199")
    prior_data={}
    for k,info in frozen["source"].items():
        path=BASE/"REGISTRATION.md" if k=="registration" else PRIOR_ARTIFACTS.get(k,ROOT/k)
        if k in PRIOR_ARTIFACTS:
            old=accepted["artifacts"][path.relative_to(ROOT).as_posix()]
            assert {a:v for a,v in old.items() if a!="git_blob"}==info
            prior_data[k]=read(path,old)[0]
        else:
            read(path,info,parse=False)
        LOG["source_bindings"]+=1
    assert prior_data.keys()==PRIOR_ARTIFACTS.keys()
    for k,info in frozen["runtime"].items():
        path=Path(k)
        read(path if path.is_absolute() else ROOT/".venv/d269-runtime"/path,info,parse=False)
        LOG["runtime_bindings"]+=1
    cfg=frozen["config"]
    assert cfg["fixed_registry"]==[75,13] and cfg["maximum_slots"]==12 and cfg["commit"]==512*2**20
    qual,_=read(RELEASE/"QUALIFIED.json")
    assert qual.keys()=={"fixed","stale","interrupted"}
    receipts={}
    for mode in ("fixed","interrupted","stale","science"):
        folder=RELEASE/(mode+"-001")
        actual,_=read(folder/"archive.json",qual.get(mode))
        assert (actual["mode"],actual["status"],actual["freeze"])==(mode,"PASS",freeze)
        assert actual["creation_flags"]==0x8040C and actual["job_flags"]==0x230C
        assert actual["commit_caps"]==[cfg["commit"]]*2 and all(0<v<=cfg["commit"] for v in actual["peak_commit"])
        assert actual["stats"]["lifetime"]==1 and actual["stats"]["active"]==0
        pid,=actual["startup_members"]["pids"]
        assert actual["startup_members"]["reported_assigned"]==1
        timing=actual["process_times"]
        assert timing["end"]>timing["born"]>0
        cap=cfg["science_control" if mode=="science" else "fixed_control"]
        assert (timing["user"]+timing["kernel"])/10**7+actual["supervisor_cpu"]<cap["cpu_seconds"]
        assert actual["wall_seconds"]<cap["wall_seconds"]
        if mode=="stale":
            assert not (folder/"admission.json").exists() and "source identity" in actual["worker_output"]
        else:
            admission,_=read(folder/"admission.json")
            assert admission==dict(mode=mode,freeze=freeze,pid=pid,originals=frozen["originals"])
            observations,_=read(folder/"native-admission-observations.json")
            o=observations[-1]
            assert o["ticks"]["born"]==timing["born"] and o["in_job"] is True and o["exited"] is False
            assert o["list"]==actual["startup_members"] and o["counts"]["active"]==o["counts"]["lifetime"]==1
        if mode in ("stale","interrupted"):
            assert actual["receipt"] is None and not (folder/"receipt.json").exists()
            if mode=="interrupted":
                assert read(folder/"unsealed.json")[0]=={"promoted":False}
        else:
            rec,_=read(folder/"receipt.json",actual["receipt"])
            assert rec["status"]=="PASS" and rec["freeze"]==freeze
            assert rec["bindings"].keys()=={p.name for p in folder.glob("*.json")}-{"receipt.json","archive.json"}
            for name,info in rec["bindings"].items():
                read(folder/name,info,parse=False)
            receipts[mode]=rec
    assert receipts["fixed"]["science_nodes"]==0
    assert receipts["fixed"]["tests"]==[dict(visits=1,nodes=4)]*2 and receipts["fixed"]["named_evaluations"]==24
    for name,key in (("PREPARATION","fixed_control"),("SCIENCE_WRAPPER","science_control")):
        receipts[key]=read(RELEASE/(name+".json"))[0]
    for key,row in receipts.items():
        c=cfg[key]
        assert row["events"]<=c["events"] and row["named_evaluations"]<=c["named_evaluations"]
        assert row["input_bytes"]<=c["input_mib"]*2**20 and row["output_bytes"]<=c["output_mib"]*2**20
        assert row["cpu_seconds"]<=c["cpu_seconds"] and row["wall_seconds"]<=c["wall_seconds"]
    assert sum(receipts[k]["events"] for k in ("science","science_control"))<=600_000_000
    return roster,prior_data,cfg,receipts


def main():
    roster,prior,cfg,receipts=bindings()
    older={e["key"]:e for e in prior["accepted_originals"]["cases"]}
    masks=prior["accepted_masks"]
    witnesses=prior["accepted_witnesses"]
    assert older.keys()==masks.keys()==witnesses.keys() and len(older)==324
    assert sum(len(row["masks"]) for row in masks.values())==1776 and sum(map(len,witnesses.values()))==395
    registry={}
    for key,report in masks.items():
        assert sorted(w["mask"] for w in witnesses[key])==report["maxima"]
        entry=older[key]
        assert sibling_groups(entry["profile"])==dict(entry["groups"])
        for mask,status in enumerate(report["masks"]):
            if status!="SUPPORTED":
                assert status in {"ANALYTICAL_STAR","JOINTLY_EXHAUSTED"}
                registry[f"{key}-{mask}"]=(entry,mask,status)
    assert len(registry)==75 and roster["dispositions"]==Counter(v[2] for v in registry.values())
    control_expect={"weighted":([[1,2,0]],0,True,{"b:0:0":[2]}),"direct":([[0]],1,True,None),
                    "opposite":([[2],[2]],3,True,None),"coupled":([[1],[1],[1],[1]],6,False,None)}
    fixed,_=read(RELEASE/"fixed-001/FIXED_CERTIFICATES.json")
    assert fixed.keys()==roster["controls"].keys()==control_expect.keys()
    for key,t in roster["controls"].items():
        check_template(t,key,*control_expect[key])
        verify_certificate(t,fixed[key])
    folder=RELEASE/"science-001"
    dispositions,_=read(folder/"CLASS_DISPOSITIONS.json")
    named,_=read(folder/"NAMED_CERTIFICATES.json")
    assert len(dispositions)==len(roster["classes"])==13 and named.keys()==registry.keys()
    used=set()
    seen_codes=set()
    slots=Counter()
    totals=Counter()
    for c in roster["classes"]:
        rep=c["rep"]
        tag=rep["key"]
        code=tree_code(rep)
        assert code not in seen_codes
        seen_codes.add(code)
        slots[len(rep["names"])]+=1
        d=dispositions[tag]
        assert d["status"]==d["primary"]["status"]=="SUPPLIED" and d["independent"] is None
        assert d["members"]==[member["key"] for member,_ in c["members"]]
        assert rep==c["members"][0][0]
        assert 0<d["primary"]["nodes"]<=cfg["engines"][0]["local"]
        totals["primary_nodes"]+=d["primary"]["nodes"]
        for t,mapping in c["members"]:
            key=t["key"]
            assert key not in used
            used.add(key)
            entry,mask,_=registry[key]
            profile=entry["profile"]
            check_template(t,key,profile,mask)
            assert len(t["names"])<=12 and sum(t["widths"])<=16 and len(graph(t["plus"])[0])<=24
            assert tree_code(t)==code
            check_map(rep,t,mapping)
            cert=named[key]
            assert cert["order"]==[mapping[q] for q in d["primary"]["order"]]
            assert cert["directions"]==[[mapping[u],a,mapping[v],b] for u,a,v,b in d["primary"]["directions"]]
            parents=sibling_groups(profile)
            actual_mask=increase(profile,{p:2 for i,p in enumerate(parents) if mask & (1<<i)})
            verify_certificate(t,cert,(actual_mask,entry["targets"][mask]))
    assert used==registry.keys() and slots=={9:2,10:4,11:6,12:1}
    sci=receipts["science"]
    assert sci["primary"]==dict(visits=13,nodes=totals["primary_nodes"])
    assert sci["primary"]["nodes"]<=cfg["engines"][0]["total"] and sci["independent"]==dict(visits=0,nodes=0)
    assert sci["class_census"]=={"SUPPLIED":13} and sci["named_census"]=={"SUPPLIED":75}
    assert sci["named_evaluations"]==4*75 and LOG["archived_named_labelings"]==4*(75+len(fixed))
    result=dict(status="PASS",templates=75,classes=13,fixed_controls=len(fixed),class_slot_counts=slots,
                charged_search_nodes=0,protected_checker_calls=0,recorded_science_nodes=totals["primary_nodes"],
                limits="Native execution and archived solver traces were inspected through seals and receipts. No scientific traversal or native run was replayed. Pure two-row slope and exact subsets were checked by endpoint arithmetic.",
                **LOG,cpu_seconds=process_time()-CPU,wall_seconds=perf_counter()-WALL)
    data=json.dumps(result,sort_keys=True,indent=2)+"\n"
    assert len(data.encode())<8192
    with (BASE/"ARCHIVE_AUDIT.json").open("x",encoding="utf-8",newline="\n") as out:
        out.write(data)
    print(data,end="")


if __name__=="__main__":
    main()
