"""Independent D283 endpoint and archive audit. No solver or checker imports."""

from collections import Counter
from hashlib import sha1, sha256
from itertools import accumulate, product
import json
from math import comb, perm
from pathlib import Path
from time import perf_counter, process_time


BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
RUN = BASE / "release-001"
PRIOR = ROOT / "evidence/validation/D282_WEIGHTED_BLOCKS"
OLD_ARTIFACTS = {"originals": "release-001/ORIGINALS.json",
                 "dispositions": "release-001/science-001/CLASS_DISPOSITIONS.json",
                 "certificates": "release-001/science-001/NAMED_CERTIFICATES.json"}
CHAMBERS = {"one":1,"even":2,"odd":3}
LAYOUTS = [(1,), (2,), (3,), (1,1), (1,2)]
N = Counter()
CPU,WALL = process_time(),perf_counter()


def read(path, expected=None, parse=True):
    raw = path.read_bytes()
    N["bytes_read"] += len(raw)
    assert N["bytes_read"]<32*2**20 and process_time()-CPU<20 and perf_counter()-WALL<60
    sha = sha256(raw).hexdigest()
    if expected is not None:
        if isinstance(expected,dict):
            assert len(raw)==expected["bytes"],path
            if "git_blob" in expected:
                assert sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected["git_blob"],path
                N["prior_git_blobs"] += 1
            expected=expected["sha256"]
        assert sha==expected,path
        N["hash_matches"] += 1
    return (json.loads(raw) if parse else None),sha


def graph(profile):
    n=len(profile)
    spine=[f"s:{i}" for i in range(n)]
    roles={v:dict(kind="spine",section=i) for i,v in enumerate(spine)}
    edges=list(zip(spine,spine[1:]))
    for i,section in enumerate(profile):
        for j,q in enumerate(section):
            assert type(q) is int and q>=0
            v=f"b:{i}:{j}"
            roles[v]=dict(kind="branch",section=i,branch=j)
            edges.append((spine[i],v))
            for k in range(q):
                w=f"l:{i}:{j}:{k}"
                roles[w]=dict(kind="leaf",section=i,branch=j,leaf=k)
                edges.append((v,w))
    body=dict(profile=profile,spine=spine,roles=roles,vertices=sorted(roles),
              edges=sorted(sorted(e) for e in edges))
    ident=sha256(json.dumps(body,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
    return roles,edges,ident


def move(name,f):
    kind,section,*suffix=name.split(":")
    return ":".join([kind,str(f(int(section))),*suffix])


def groups(profile):
    siblings={}
    for i,section in enumerate(profile):
        leaves=[f"b:{i}:{j}" for j,q in enumerate(section) if q==0]
        if leaves:
            siblings[f"s:{i}"]=leaves
        for j,q in enumerate(section):
            if q:
                siblings[f"b:{i}:{j}"]=[f"l:{i}:{j}:{k}" for k in range(q)]
    return siblings


def grow(profile,by_parent):
    out=[section.copy() for section in profile]
    for parent,extra in by_parent.items():
        kind,section,*branch=parent.split(":")
        row=out[int(section)]
        if kind=="s":
            row.extend([0]*extra)
        else:
            row[int(branch[0])] += extra
    return out


def rank_blocks(edges, word, sizes, rank, formal=False):
    starts={v:x for v,x in zip(word,accumulate([0]+[sizes[v] for v in word]))}
    cursor=1
    for e in rank:
        u,v=sorted(edges[e],key=lambda v:starts[v])
        # Formal empty blocks require their position order, since starts can tie.
        if formal and starts[u]==starts[v] and word.index(u)>word.index(v):
            u,v=v,u
        lo=starts[v]-starts[u]-sizes[u]+1
        length=(sizes[v] if sizes[u]==1 else sizes[u]) if formal else max(sizes[u],sizes[v])
        assert sizes[u]==1 or sizes[v]==1
        assert lo==cursor,(e,word,sizes,rank,lo,cursor)
        cursor+=length
        N["rank_block_checks"] += 1
    assert cursor==sum(sizes)
    return starts


def leaf_at(t):
    return [next((v for v in e if v>=t["structural"]),None) for e in t["edges"]]


def program(raw,witness):
    t=raw|{"leaf_at_edge":leaf_at(raw)}
    n=len(t["widths"])
    word,order=witness["order"],witness["edge_order"]
    assert sorted(word)==list(range(n)) and sorted(order)==list(range(n-1))
    expected={frozenset(leaves) for _,leaves,mark in t["groups"] if mark}
    vectors=[]
    for u,a,v,b in witness["directions"]:
        assert a+b==2 and a>=0 and b>=0 and frozenset((u,v)) in expected
        expected.remove(frozenset((u,v)))
        moves=[0]*n
        moves[u],moves[v]=a,b
        vectors.append(moves)
    assert not expected
    rank_blocks(t["edges"],word,t["widths"],order)
    for step in vectors:
        rank_blocks(t["edges"],word,[a+b for a,b in zip(t["widths"],step,strict=True)],order)
    return t,dict(order=word,edge_order=order,vectors=vectors)


def check_mapping(a,b,m,pa,pb):
    n=len(a["widths"])
    assert len(b["widths"])==n and sorted(m)==list(range(n))
    assert all((i<a["structural"],a["widths"][i])==(j<b["structural"],b["widths"][j]) for i,j in enumerate(m))
    assert {(m[p],frozenset(m[x] for x in leafs),mark) for p,leafs,mark in a["groups"]}=={
        (p,frozenset(leafs),mark) for p,leafs,mark in b["groups"]}
    indices={frozenset(e):i for i,e in enumerate(b["edges"])}
    edge_map=[indices[frozenset(m[x] for x in e)] for e in a["edges"]]
    assert sorted(edge_map)==list(range(len(indices)))
    assert pb["order"]==[m[i] for i in pa["order"]]
    assert pb["edge_order"]==[edge_map[i] for i in pa["edge_order"]]
    assert {tuple(v[m[i]] for i in range(n)) for v in pb["vectors"]}=={tuple(v) for v in pa["vectors"]}
    N["prior_colored_maps"] += 1
    N["prior_mapped_slots"] += n
    N["prior_mapped_edges"] += len(edge_map)
    return edge_map


def contraction(t,p,expected,base_witness):
    w=t["widths"].copy()
    steps=Counter()
    for vector in p["vectors"]:
        active=[i for i,d in enumerate(vector) if d]
        assert len(active) in (1,2)
        unit=1 if len(active)==1 else min(w[i]//vector[i] for i in active)
        if len(active)==1:
            w[active[0]]=0
            steps["single"]+=1
        else:
            for i in active:
                w[i]-=unit*vector[i]
            steps["paired"]+=1
    word=[v for v in p["order"] if w[v]]
    rank=[e for e in p["edge_order"] if t["leaf_at_edge"][e] is None or w[t["leaf_at_edge"][e]]]
    assert expected==dict(widths=w,kept_vertices=word,kept_edges=rank,paired=steps["paired"],single=steps["single"],
                          emptied=w.count(0),core_order=sum(w))
    rank_blocks(t["edges"],p["order"],w,p["edge_order"],formal=True)
    starts=rank_blocks(t["edges"],word,w,rank)
    labels={t["names"][v]:starts[v] for v in range(t["structural"])}
    siblings=groups(t["base"])
    for parent,leafs,_ in t["groups"]:
        actual=siblings[t["names"][parent]]
        old_cuts=list(accumulate([0]+[t["widths"][v] for v in leafs]))
        for i,v in enumerate(leafs):
            for j,name in enumerate(actual[old_cuts[i]:old_cuts[i]+w[v]]):
                labels[name]=starts[v]+j
    assert set(labels)<=base_witness["labels"].keys() and sorted(labels.values())==list(range(sum(w)))
    actual_edges=[(u,v) for u,v in graph(t["base"])[1] if u in labels and v in labels]
    assert sorted(abs(labels[u]-labels[v]) for u,v in actual_edges)==list(range(1,sum(w)))
    N["contracted_original_differences"] += len(actual_edges)
    N["zero_slots"] += w.count(0)
    N.update({"single_retractions":steps["single"],"paired_retractions":steps["paired"]})


def named_target(t,section,op,end,chamber):
    old=t["base"]
    base=[row.copy() for row in old]
    shift=int(op=="B" and end=="left")
    if op=="A":
        assert end=="here"
        loc=section
    elif shift:
        assert section==0
        base.insert(0,[])
        loc=0
    else:
        assert op=="B" and end=="right" and section==len(old)-1
        loc=len(old)
        base.append([])
    q=CHAMBERS[chamber]
    branch=len(base[loc])
    center=f"b:{loc}:{branch}"
    base[loc].append(q)
    host,frontier=f"s:{section+shift}",f"s:{loc}"
    rename={v:move(v,lambda s:s+shift) for v in graph(old)[0]}
    plus_steps={rename[t["names"][p]]:2 for p,_,mark in t["groups"] if mark}
    if chamber!="one":
        plus_steps[center]=2
    plus=grow(base,plus_steps)
    old_edges={frozenset(rename[v] for v in e) for e in graph(old)[1]}
    extra={frozenset((frontier,center)),*(frozenset((center,f"l:{loc}:{branch}:{i}")) for i in range(q))}
    if op=="B":
        extra.add(frozenset((host,frontier)))
    assert not old_edges&extra and old_edges|extra=={frozenset(e) for e in graph(base)[1]}
    N["frozen_target_digests"] += 4
    N["named_physical_old_incidence_checks"] += len(old_edges)
    return dict(base=base,plus=plus,digests=[[graph(p)[2],graph(p[::-1])[2]] for p in (base,plus)],
                old_map=rename,host=host,frontier=frontier,center=center,shift=shift,end=end,chamber=chamber)


def template(t,op,host,size):
    start=len(t["widths"])
    bridge=op=="B"
    spine=start if bridge else host
    center=start+bridge
    leaves=list(range(center+1,center+1+size))
    new_edges=([(host,spine)] if bridge else [])+[(spine,center)]+[(center,i) for i in leaves]
    return spine,center,leaves,[*map(tuple,t["edges"]),*new_edges]


def label_named(t,target,spine,center,leaves,starts,widths,profile):
    labels={target["old_map"][t["names"][i]]:starts[i] for i in range(t["structural"])}
    labels[target["frontier"]]=starts[spine]
    labels[target["center"]]=starts[center]
    all_groups=groups(profile)
    old_groups=groups(t["base"])
    for p,ids,_ in t["groups"]:
        actual=t["names"][p]
        base=[target["old_map"][v] for v in old_groups[actual]]
        goal=all_groups[target["old_map"][actual]]
        assert goal[:len(base)]==base
        extra=goal[len(base):]
        split=list(accumulate([0]+[t["widths"][i] for i in ids]))
        added=list(accumulate([0]+[widths[i]-t["widths"][i] for i in ids]))
        assert split[-1]==len(base) and added[-1]==len(extra)
        for j,v in enumerate(ids):
            names=base[split[j]:split[j+1]]+extra[added[j]:added[j+1]]
            assert len(names)==widths[v] and not set(names)&labels.keys()
            labels.update((name,starts[v]+i) for i,name in enumerate(names))
            N["old_sibling_slot_name_checks"] += t["widths"][v]
    tokens=all_groups[target["center"]]
    cursor=0
    for v in leaves:
        for i in range(widths[v]):
            name=tokens[cursor+i]
            assert name not in labels
            labels[name]=starts[v]+i
        cursor+=widths[v]
    assert cursor==len(tokens)
    return labels


def spectra(profile,labels,expected=None,archived=None):
    kind="archived" if archived is not None else "isolated_growth"
    for rev in (0,1):
        local=profile[::-1] if rev else profile
        names,edges,digest=graph(local)
        view={move(v,lambda i:len(local)-1-i):value for v,value in labels.items()} if rev else labels
        assert names.keys()==view.keys() and all(type(a) is int for a in view.values())
        assert sorted(view.values())==list(range(len(names)))
        diffs=[abs(view[u]-view[v]) for u,v in edges]
        assert sorted(diffs)==list(range(1,len(names)))
        if expected is not None:
            assert digest==expected[rev]
        if archived is not None:
            assert archived[rev]==dict(labels=view,differences=diffs,digest=digest)
        N[kind+"_labelings"]+=1
        N[kind+"_differences"]+=len(diffs)


def cert(t,p,op,host,target,witness,archive):
    base_width,target_width=target["base"],target["plus"]
    layout=witness["layout"]
    direction=witness["direction"]
    chamber=target["chamber"]
    q=CHAMBERS[chamber]
    assert (direction is None)==(chamber=="one")
    if direction is not None:
        assert len(direction)==len(layout) and all(type(d) is int and d>=0 for d in direction) and sum(direction)==2
    deficit=q-sum(layout)
    assert deficit in (0,2) and (not deficit or (layout==[1] and direction==[2] and chamber=="odd"))
    spine,center,leaves,edges=template(t,op,host,len(layout))
    base=t["widths"]+[1]*(1+(op=="B"))+[v+deficit//2*d for v,d in zip(layout,direction or [0]*len(layout),strict=True)]
    vector_parents={i:target["old_map"][t["names"][p]]] for p,leafs,_ in t["groups"] for i in leafs}
    vector_parents.update((i,target["center"]) for i in leaves)
    vectors=[v+[0]*(len(base)-len(v)) for v in p["vectors"]]
    if direction is not None:
        vectors.append([0]*(len(base)-len(leaves))+direction)
    word,rank=witness["order"],witness["edge_order"]
    assert archive["vertex_order"]==word and archive["edge_order"]==rank
    assert archive["widths"]==base and archive["vectors"]==vectors
    assert sorted(word)==list(range(len(base))) and sorted(rank)==list(range(len(edges)))
    assert [i for i in word if i<len(t["widths"])]==p["order"]
    assert [i for i in rank if i<len(t["edges"])]==p["edge_order"]
    starts=rank_blocks(edges,word,base,rank)
    labels=label_named(t,target,spine,center,leaves,starts,base,base_width)
    spectra(base_width,labels,target["digests"][0],archive["base"])
    combined=base.copy()
    grew=Counter()
    for v in vectors:
        assert sum(v)==2
        parent={vector_parents[i] for i,amount in enumerate(v) if amount}
        assert len(parent)==1
        owner=parent.pop()
        grew[owner]+=2
        trial=[a+b for a,b in zip(base,v,strict=True)]
        combined=[a+b for a,b in zip(combined,v,strict=True)]
        one=grow(base_width,{owner:2})
        st=rank_blocks(edges,word,trial,rank)
        labs=label_named(t,target,spine,center,leaves,st,trial,one)
        spectra(one,labs)
        N["independent_exact_growth_directions"] += 1
    assert grow(base_width,grew)==target_width and all(a==2 for a in grew.values())
    starts=rank_blocks(edges,word,combined,rank)
    labels=label_named(t,target,spine,center,leaves,starts,combined,target_width)
    spectra(target_width,labels,target["digests"][1],archive["expanded"])
    N["certificates"]+=1


def custody():
    freeze,seal=read(RUN/"FREEZE.json")
    frozen,_=read(RUN/"ORIGINALS.json",freeze["originals"])
    previous,_=read(PRIOR/"MANIFEST.json","17455e9cf36538f8e604ed3ef79bc931947a32d227a3df03cda6eeaca16322a4")
    old={}
    aliases={"registration":BASE/"REGISTRATION.md","acceptance":BASE/"D282_ACCEPTANCE.md"}
    for key,binding in freeze["source"].items():
        if key in OLD_ARTIFACTS:
            path=PRIOR/OLD_ARTIFACTS[key]
            prior=previous["artifacts"][path.relative_to(ROOT).as_posix()]
            assert binding=={k:v for k,v in prior.items() if k!="git_blob"}
            old[key]=read(path,prior)[0]
        else:
            read(aliases.get(key,ROOT/key),binding,False)
        N["source_bindings"]+=1
    assert old.keys()==OLD_ARTIFACTS.keys()
    for key,binding in freeze["runtime"].items():
        p=Path(key)
        read(p if p.is_absolute() else ROOT/".venv/d269-runtime"/p,binding,False)
        N["runtime_bindings"]+=1
    cfg=freeze["config"]
    assert cfg["registered_counts"]==[53,159,546,130] and cfg["maximum_slots"]==16 and cfg["commit"]==2**29
    qual,_=read(RUN/"QUALIFIED.json")
    assert qual.keys()=={"fixed","stale","interrupted"}
    receipts={}
    for mode in ("fixed","stale","interrupted","science"):
        folder=RUN/(mode+"-001")
        archive,_=read(folder/"archive.json",qual.get(mode))
        assert (archive["status"],archive["mode"],archive["freeze"])==("PASS",mode,seal)
        assert archive["creation_flags"]==0x8040C and archive["job_flags"]==0x230C
        assert archive["commit_caps"]==[2**29]*2 and all(0<x<=2**29 for x in archive["peak_commit"])
        assert archive["stats"]["active"]==0 and archive["stats"]["lifetime"]==1
        member=archive["startup_members"]
        pid,=member["pids"]
        assert member["reported_assigned"]==1
        ticks=archive["process_times"]
        assert ticks["end"]>ticks["born"]>0
        control=cfg["science_control" if mode=="science" else "fixed_control"]
        assert (ticks["user"]+ticks["kernel"])/10**7+archive["supervisor_cpu"]<control["cpu_seconds"]
        assert archive["wall_seconds"]<control["wall_seconds"]
        if mode=="stale":
            assert not (folder/"admission.json").exists() and "source identity" in archive["worker_output"]
        else:
            admitted,_=read(folder/"admission.json")
            assert admitted==dict(pid=pid,freeze=seal,mode=mode,originals=freeze["originals"])
            obs=read(folder/"native-admission-observations.json")[0][-1]
            assert obs["list"]==member and obs["ticks"]["born"]==ticks["born"]
            assert obs["counts"]["lifetime"]==obs["counts"]["active"]==1 and obs["in_job"] is True and obs["exited"] is False
        if mode in ("fixed","science"):
            r,_=read(folder/"receipt.json",archive["receipt"])
            assert (r["status"],r["freeze"])==("PASS",seal)
            assert r["bindings"].keys()=={p.name for p in folder.glob("*.json")}-{"archive.json","receipt.json"}
            for name,binding in r["bindings"].items():
                read(folder/name,binding,False)
            receipts[mode]=r
        else:
            assert archive["receipt"] is None and not (folder/"receipt.json").exists()
            if mode=="interrupted":
                assert read(folder/"unsealed.json")[0]=={"promoted":False}
    for k,f in (("fixed_control","PREPARATION.json"),("science_control","SCIENCE_WRAPPER.json")):
        receipts[k]=read(RUN/f)[0]
    for k,r in receipts.items():
        c=cfg[k]
        for metric in ("events","cpu_seconds","wall_seconds","named_evaluations"):
            assert 0<=r[metric]<=c[metric]
        assert r["input_bytes"]<=c["input_mib"]*2**20 and r["output_bytes"]<=c["output_mib"]*2**20
    assert receipts["fixed"]["named_evaluations"]==24 and receipts["fixed"]["science_nodes"]==0
    assert [sum(cfg[x][k] for x in ("science","science_control")) for k in ("events","input_mib","output_mib","named_evaluations")]==[580_000_000,108,56,2500]
    return frozen,old,cfg,receipts


def eligible(layout):
    return {"one","odd"} if layout==(1,) else {"even"} if sum(layout)==2 else {"odd"}


def fixed_deficit_chambers(p,t,host,op):
    if host in (p["order"][0],p["order"][-1]):
        return {q:"EXTREME" for q in CHAMBERS}
    if op!="B":
        return {}
    index=p["order"].index(host)
    out={}
    for tail in (p["order"][:index],p["order"][index+1:]):
        if any(any(v[i] for i in tail) for v in p["vectors"]):
            continue
        d=sum(t["widths"][i] for i in tail)
        for q,b in CHAMBERS.items():
            if d>b or (q!="one" and d>=b):
                continue
            needed=sorted(v for v in (b-d,d) if v)
            if any(sorted(layout)==needed for layout in LAYOUTS):
                out[q]="FIXED_END_DEFICIT"
    return out


def main():
    frozen,prior,cfg,receipt=custody()
    positions={}
    prior_members=set()
    occupancy=Counter()
    for c in prior["originals"]["classes"]:
        raw=c["rep"]
        rep,rp=program(raw,prior["certificates"][raw["key"]])
        assert prior["dispositions"][raw["key"]]["status"]=="SUPPLIED"
        assert prior["dispositions"][raw["key"]]["members"]==[r["key"] for r,_ in c["members"]]
        active=all(m for _,_,m in raw["groups"])
        N["full_marked_classes"]+=active
        for raw_t,mapping in c["members"]:
            key=raw_t["key"]
            saved=prior["certificates"][key]
            t,p=program(raw_t,saved)
            emap=check_mapping(rep,t,mapping,rp,p)
            contraction(t,p,frozen["contraction"][key],saved["base"][0])
            if not active:
                continue
            prior_members.add(key)
            n=len(t["base"])
            placements=[("A",i,"here") for i in range(n)]+[("B",n-1,"right")]
            if n>1:
                placements.append(("B",0,"left"))
            for op,i,end in placements:
                host=t["names"].index(f"s:{i}")
                rh=mapping.index(host)
                tag=f"{rep['key']}:{op}:{rh}"
                pack=positions.setdefault(tag, [rep,rp,op,rh,[]])
                assert pack[:4]==[rep,rp,op,rh]
                pack[4].append(dict(template=t,program=p,map=mapping,emap=emap,host=host,
                                    named=[named_target(t,i,op,end,q) for q in CHAMBERS]))
                occupancy[op]+=1
    assert len(positions)==53 and len(prior_members)==39 and len(frozen["contraction"])==75
    assert occupancy=={"A":107,"B":75} and N["zero_slots"]==200 and N["full_marked_classes"]==8
    fixed,_=read(RUN/"fixed-001/FIXED_CERTIFICATES.json")
    assert fixed.keys()==frozen["controls"].keys() and len(fixed)==4
    for key,row in frozen["controls"].items():
        t,p,op,h,target=(row[k] for k in ("template","program","operation","host","named"))
        center=t["names"][h]
        assert center.startswith("s:")
        assert target==named_target(t,int(center[2:]),op,target["end"],target["chamber"])
        rec=fixed[key]
        num=len(t["widths"])
        layout=rec["widths"][num+1+(op=="B"):]
        direction=rec["vectors"][-1][-len(layout):] if target["chamber"]!="one" else None
        cert(t,p,op,h,target,dict(order=rec["vertex_order"],edge_order=rec["edge_order"],layout=layout,direction=direction),rec)
    results,_=read(RUN/"science-001/DISPOSITIONS.json")
    archives,_=read(RUN/"science-001/NAMED_CERTIFICATES.json")
    assert results.keys()==positions.keys()=={i["id"] for i in frozen["positions"]}
    census,named_count,origins=Counter(),Counter(),Counter()
    bounds=[]
    recorded={"primary":Counter(),"independent":Counter()}
    used=set()
    for line in frozen["positions"]:
        tag=line["id"]
        rep,rp,op,rh,members=positions[tag]
        assert [line[k] for k in ("representative","program","operation","host","members")]==[rep,rp,op,rh,members]
        assert line["extreme"] is (rh in (rp["order"][0],rp["order"][-1]))
        here=results[tag]
        deduction=fixed_deficit_chambers(rp,rep,rh,op)
        assert deduction=={c:v["source"] for c,v in line["deductions"].items()}
        available=set(CHAMBERS)-deduction.keys()
        visited=set()
        recovered={}
        for layout in LAYOUTS:
            label=",".join(map(str,layout))
            r=len(rep["widths"])
            k=1+(op=="B")+len(layout)
            leaf=perm(r+k,k)
            prefix=sum(perm(r+i,i) for i in range(k+1))
            if not line["extreme"]:
                bounds.append([leaf,prefix])
            need=available&eligible(layout)
            if not need:
                continue
            visited.add(label)
            state=here["layouts"][label]
            primary=state["primary"]
            assert primary["status"].keys()==need
            required=need-primary["witnesses"].keys()
            assert (state["independent"] is not None)==bool(required)
            for engine,maximum,status_needed in (("primary",prefix,need),("independent",leaf,required)):
                actual=state[engine]
                if actual is None:
                    continue
                statuses=actual["status"]
                assert statuses.keys()==status_needed and set(statuses.values())<={"EXHAUSTED","SUPPLIED"}
                assert {q for q,s in statuses.items() if s=="SUPPLIED"}==actual["witnesses"].keys()
                assert 0<actual["nodes"]<=maximum
                recorded[engine].update(nodes=actual["nodes"],visits=1)
                if "EXHAUSTED" in statuses.values():
                    assert actual["nodes"]==maximum
                    N[engine+"_full_layouts"]+=1
                    if engine=="independent":
                        recorded[engine]["generator"]+=comb(r+k,k)
                for chamber,w in actual["witnesses"].items():
                    assert chamber in available and chamber not in recovered
                    if engine=="independent":
                        assert primary["status"][chamber]!="EXHAUSTED"
                    recovered[chamber]=w|dict(layout=list(layout),source="SCIENCE")
                    available.remove(chamber)
        assert visited==here["layouts"].keys()
        supplies=line["deductions"]|recovered
        for chamber,outcome in here["chambers"].items():
            keys=[]
            for member in members:
                t=member["template"]
                target=next(x for x in member["named"] if x["chamber"]==chamber)
                key=f"{t['key']}:{op}:{target['end']}:{target['host']}:{chamber}"
                keys.append(key)
                if chamber in supplies:
                    assert key not in used
                    used.add(key)
                    w=supplies[chamber]
                    slots=member["map"]
                    edge_map=member["emap"]
                    def mapped(ids,table):
                        return [table[i] if i<len(table) else i for i in ids]
                    local=w|dict(order=mapped(w["order"],slots),edge_order=mapped(w["edge_order"],edge_map))
                    cert(t,member["program"],op,member["host"],target,local,archives[key])
                    N["attachment_colored_maps"]+=1
                    N["attachment_mapped_slots"]+=len(slots)
                    N["attachment_mapped_edges"]+=len(edge_map)
            assert sorted(keys)==outcome["members"]
            if chamber in supplies:
                assert outcome["status"]=="SUPPLIED" and outcome["operand"]==supplies[chamber]
                assert outcome["source"]==supplies[chamber]["source"]
                origins[outcome["source"]]+=1
            else:
                assert outcome["status"]=="JOINTLY_EXHAUSTED"
                for layout in LAYOUTS:
                    if chamber in eligible(layout):
                        row=here["layouts"][",".join(map(str,layout))]
                        assert row["primary"]["status"][chamber]==row["independent"]["status"][chamber]=="EXHAUSTED"
            census[outcome["status"]]+=1
            named_count[outcome["status"]]+=len(keys)
    assert used==archives.keys() and bounds==frozen["bounds"]
    assert [len(bounds),sum(x for x,_ in bounds),sum(y for _,y in bounds),*max(bounds)]==[130,893484,959956,43680,46606]
    sci=receipt["science"]
    assert sci["named_evaluations"]==4*len(used) and len(used)==396
    assert sci["representative_census"]==census and sci["named_census"]==named_count and sci["sources"]==origins
    assert N["archived_labelings"]==4*(len(used)+len(fixed))
    for engine in recorded:
        recorded[engine].setdefault("generator",0)
        assert sci[engine]==recorded[engine] and sci[engine]["visits"]<=130
    result=dict(status="PASS",fixed_controls=len(fixed),representative_census=census,named_census=named_count,
                source_census=origins,archived_engine_counts=recorded,checker_calls=0,search_nodes=0,
                limitation="Regenerated endpoints, named spectra and combinatorial exhaustion counts. Did not replay discovery or native execution.",
                **N,cpu_seconds=process_time()-CPU,wall_seconds=perf_counter()-WALL)
    text=json.dumps(result,indent=2,sort_keys=True)+"\n"
    assert len(text.encode())<=8192
    with (BASE/"ARCHIVE_AUDIT.json").open("x",encoding="utf-8",newline="\n") as out:
        out.write(text)
    print(text,end="")


if __name__=="__main__":
    main()
