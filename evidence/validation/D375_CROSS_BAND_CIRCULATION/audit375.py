"""Independent retained-only D375 verifier. Never generates a width menu or counts allocations."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT=Path.cwd()
D=ROOT/"evidence"/"validation"/"D375_CROSS_BAND_CIRCULATION"
SUPPORT=D.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
sys.path[:0]=[str(ROOT),str(SUPPORT)]
from lcl.verify import verify_certificate, verify_graph
from support366 import Native

ORIGINALS={
 "A1":"f411ea1bbe87bd7592300e2d6be45148df33c02c99b8ad2c92de0289f231d72d",
 "A2":"5307b0cb14ea6316afbc11bf19b6102aece8591b259d4250ac71c77fc5d15214",
 "B1":"4d20d17be42627d369ecbea164c6f2fa1b283daf669e3a6aad1080155f0467bb",
 "B2":"7c8c0551485e8da02a60c48a8d8ac3daa00baa264d59ed99f1d81c15aeb31d5c",
 "C1":"97436ae8b94c99904d9f00cb35a0790bdd22eb397bbc94a15889249075974bcf",
 "D1":"abc1d74e38f0e35bc7099462476c12df1928628cdbe4a9b5e4c5dba1a1d892a1",
}
MIB=1<<20
CAPS=dict(geometry=26_000,comparisons=500_000,ops=500_000_000,counted=16,prefixes=20_000_000,
          options=140_000_000,raw=128*MIB,cpu=900,wall=1200,read=512*MIB,write=512*MIB)

def need(value, detail):
    if not value:
        raise ValueError(detail)

def packed(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")

def derive_geometry(physical,endpoint,recipe,widths):
    core=sorted(physical["quotas"])
    spine=physical["spine"]
    need(endpoint in (spine[0],spine[-1]),"original named endpoint")
    v0=f"l:{endpoint}:0"
    need(physical["quotas"][endpoint]>0 and sorted((v0,endpoint)) in physical["edges"],"original named maximum debit")
    adj={u:set() for u in core+[v0]}
    bedges=physical["core_edges"]+[sorted((v0,endpoint))]
    for u,v in bedges:
        adj[u].add(v)
        adj[v].add(u)
    need(len(widths)==9 and all(type(a) is int and a>=0 for a in widths) and sum(widths)==7,"width vector")
    tail=spine if endpoint==spine[0] else spine[::-1]
    path=[v0]+tail
    if recipe=="D290":
        s=set(path)
        g={v0:0}
        available=list(range(1,10))
        for i,u in enumerate(path):
            # Low active vertex is even in the path from v0.
            children=sorted(adj[u]-s)+path[i+1:i+2]
            for v in children:
                g[v]=available.pop(-1 if i%2==0 else 0)
        need(g[endpoint]==9 and not available,"sweep boundaries")
    elif recipe=="comparison":
        dist={v0:0}
        todo=[v0]
        while todo:
            u=todo.pop()
            for v in adj[u]:
                if v not in dist:
                    dist[v]=dist[u]+1
                    todo.append(v)
        rest=sorted((u for u in core if u!=endpoint),key=lambda u:(dist[u]%2,physical["quotas"][u],u))
        g={u:i for i,u in enumerate([v0,*rest,endpoint])}
    else:
        raise ValueError(f"unknown recipe {recipe}")
    need(sorted(g.values())==list(range(10)),"raw rank map")
    h={u:g[u]+sum(widths[:g[u]]) for u in g}
    need(h[v0]==0 and h[endpoint]==16 and len(set(h.values()))==10,"stretched rank labels")
    bdiff=[abs(h[u]-h[v]) for u,v in bedges]
    need(len(bdiff)==len(set(bdiff)),"counted frame B spectrum")
    R=sorted(set(range(17)).difference(h.values()))
    Df=sorted(set(range(1,17))-set(bdiff))
    Q=dict(physical["quotas"])
    Q[endpoint]-=1
    need(len(R)==len(Df)==sum(Q.values())==7,"post-debit inventories")
    triples={(x,d,u) for x in R for u in core if Q[u]
             for d in [abs(x-h[u])] if d in Df}
    bands={}
    rawD={abs(g[u]-g[v]) for u,v in bedges}
    crossed={r:sorted(abs(g[u]-g[v]) for u,v in bedges if min(g[u],g[v])<r<=max(g[u],g[v]))
             for r in range(1,10)}
    nested=rawD==set(range(1,10)) and all(xs and xs==list(range(xs[0],10)) for xs in crossed.values())
    if recipe=="D290":
        need(nested,"non-nested D290 layout")
    if nested:
        for r,w in enumerate(widths,1):
            X=crossed[r]
            need(X and X==list(range(X[0],10)),"crossed threshold is not a suffix")
            bands[r]={"w":w,"d":X[0],"x_start":r+sum(widths[:r-1])}
        for row in bands.values():
            row["d_start"]=row["d"]+sum(a["w"] for a in bands.values() if a["d"]<row["d"])
        bands={r:row for r,row in bands.items() if row["w"]}
        need(sorted(x for v in bands.values() for x in range(v["x_start"],v["x_start"]+v["w"]))==R
             and sorted(x for v in bands.values() for x in range(v["d_start"],v["d_start"]+v["w"]))==Df,
             "own-band resources do not partition exact residual")
    return {"g":g,"h":h,"R":R,"D":Df,"Q":Q,"triples":triples,"bands":bands,"endpoint":endpoint,"v0":v0,"threshold":[crossed[r][0] for r in range(1,10)] if nested else None,"b_weights":bdiff}

def scc_groups(vertices,arcs):
    connectivity={i:{j for a,j in arcs if a==i} for i in vertices}
    reach={}
    for start in vertices:
        seen={start}
        stack=[start]
        while stack:
            add=connectivity[stack.pop()]-seen
            stack.extend(add)
            seen|=add
        reach[start]=seen
    groups={tuple(sorted(j for j in reach[i] if i in reach[j])) for i in vertices}
    return sorted(groups)

def witness_stats(physical,graph,geom,labels):
    h,v0=geom["h"],geom["v0"]
    need(set(labels)==set(graph["vertices"]) and all(type(x) is int for x in labels.values())
         and sorted(labels.values())==list(range(17)),"literal original label spectrum")
    need(all(labels[u]==x for u,x in h.items()),"witness changed core rank or maximum debit")
    diff=[abs(labels[u]-labels[v]) for u,v in physical["edges"]]
    need(sorted(diff)==list(range(1,17)),"literal original weight spectrum")
    need(verify_certificate(graph,labels,verify_graph(graph)["graph_digest"])["valid"],"unchanged original-target check")
    chosen={}
    for u,q in physical["quotas"].items():
        for i in range(q):
            lv=f"l:{u}:{i}"
            if lv==v0:
                continue
            x=labels[lv]
            actual=(x,abs(x-labels[u]),u)
            need(actual in geom["triples"],"literal witness host/difference option")
            chosen[x]=actual
    need(set(chosen)==set(geom["R"]) and {d for _,d,_ in chosen.values()}==set(geom["D"]),"residual receipt inventories")
    if not geom["bands"]:
        return {"allocated":sorted(chosen.values()),"checker_difference_count":len(diff)}
    xband,dband,mapping={},{},{}
    for band,r in geom["bands"].items():
        for j in range(r["w"]):
            x,d=r["x_start"]+j,r["d_start"]+j
            xband[x]=band
            dband[d]=band
            mapping[d]=x
    edges=[(xband[x],dband[d]) for x,d,_ in chosen.values()]
    cycles=[]
    unseen=set(chosen)
    while unseen:
        smallest=min(unseen)
        visit=[]
        x=smallest
        while x in unseen:
            unseen.remove(x)
            visit.append(x)
            x=mapping[chosen[x][1]]
        need(x==smallest,"not a slot permutation")
        cycles.append(visit)
    load=Counter((u,1 if x>labels[u] else -1) for x,_,u in chosen.values())
    net=Counter()
    for x,d,u in chosen.values():
        a,b=xband[x],dband[d]
        if a!=b:
            net[u,a]-=1
            net[u,b]+=1
    return {"allocated":sorted(chosen.values()),"checker_difference_count":len(diff),
            "crossing":sum(i!=j for i,j in edges),
            "arcs":[[a,b,n] for (a,b),n in sorted(Counter(edges).items())],
            "used_scc":[list(group) for group in scc_groups(set(xband.values()),edges)],"cycles":cycles,
            "signed_loads":[[u,sign,n] for (u,sign),n in sorted(load.items())],
            "net_cross_load":[[u,b,n] for (u,b),n in sorted(net.items()) if n],
            "literal_weights":[chosen[x][1] for x in geom["R"]]}

def key(raw):
    return raw[0],tuple(raw[1])

def project_receipt(projection,T,R,Df):
    possible={(x,d) for x,d,_ in T}
    if "hall" in projection:
        xs,ys=map(set,projection["hall"])
        need(bool(xs) and xs<=set(R) and ys=={d for x,d in possible if x in xs} and len(ys)<len(xs),
             "literal deficient Hall witness")
        return False, []
    m=[tuple(p) for p in projection["matching"]]
    need(len(m)==len(R) and set(x for x,_ in m)==set(R) and set(d for _,d in m)==set(Df)
         and set(m)<=possible,"literal projected matching")
    owner={d:x for x,d in m}
    components=scc_groups(R,[(x,owner[d]) for x,d in possible])
    need(components==sorted(map(tuple,projection["scc"])),"alternating projected SCC receipt")
    return True, components

def check_reduction(red,T,R,Df,q):
    T=set(T)
    R=set(R)
    Df=set(Df)
    q=list(q)
    forced=[]
    for kind,*parts in red["history"]:
        if kind=="forced":
            axis,value,receipt,drop=parts
            chosen=tuple(receipt)
            dim=("row","column").index(axis)
            need({v for v in T if v[dim]==value}=={chosen},"invalid recorded singleton")
            x,d,u=chosen
            need(q[u]>0,"spent recorded quota")
            forced.append(receipt)
            R.remove(x)
            Df.remove(d)
            q[u]-=1
            remove={a for a in T if a[0]==x or a[1]==d or not q[a[2]]}
        elif kind=="saturated":
            axis,u,values,drop=parts
            dim=("row","column").index(axis)
            available={t[dim] for t in T if t[2]==u}
            need(q[u]>0 and q[u]==len(available) and set(values)==available,"invalid recorded quota saturation")
            remove={v for v in T if v[dim] in available and v[2]!=u}
        elif kind=="unsupported-scc":
            matching,components,drop=parts
            ok,expected=project_receipt({"matching":matching,"scc":components},T,R,Df)
            need(ok,"missing SCC matching")
            c={x:i for i,group in enumerate(expected) for x in group}
            owner={d:x for x,d in matching}
            remove={t for t in T if c[t[0]]!=c[owner[t[1]]]}
        else:
            raise ValueError(("unknown typed reduction receipt",kind))
        need(bool(remove) and set(map(tuple,drop))==remove and len(drop)==len(remove),"typed removed inventory")
        T-=remove
    need(sorted(R)==red["labels"] and sorted(Df)==red["differences"] and red["quotas"]==q
         and red["forced"]==forced and set(map(tuple,red["triples"]))==T,
         "reduced exact state")
    if red.get("projection"):
        project_receipt(red["projection"],T,R,Df)

def check_frame(row,layout,physical):
    _,w=key(row["key"])
    geom=derive_geometry(physical,layout["host"],layout["recipe"],w)
    hosts=layout["hosts"]
    need(hosts==sorted(physical["quotas"]) and layout["v0"]==geom["v0"]
         and layout["g"]==[geom["g"][u] for u in hosts]
         and layout["q"]==[geom["Q"][u] for u in hosts]
         and layout["threshold"]==geom["threshold"],"retained rank recipe or quota not literal")
    need(row["h"]==[geom["h"][u] for u in hosts]
         and row["weights"]==geom["b_weights"] and row["R"]==geom["R"] and row["D"]==geom["D"],
         "retained inverse frame resource identity")
    raw={(x,d,hosts.index(u)) for x,d,u in geom["triples"]}
    need(len(raw)==len(row["raw"]) and set(map(tuple,row["raw"]))==raw,"raw actual host-distance triples")
    full,_=project_receipt(row["raw_projection"],raw,row["R"],row["D"])
    need(row["full"] is full,"full projected matching flag")
    check_reduction(row["reduction"],raw,row["R"],row["D"],layout["q"])
    if full:
        need(row["necessary"]==row["reduction"]["contradiction"],"not the physical reduction disposition")
    else:
        need(row["necessary"]==["raw-full-Hall",*row["raw_projection"]["hall"]],"not the raw Hall disposition")
    slots=[hosts.index(u) for u in sorted(hosts,key=geom["h"].__getitem__) for _ in range(geom["Q"][u])]
    for j,word in enumerate(row["extremes"]):
        monotone=slots if j==0 else slots[::-1]
        expects_extension=sorted(abs(x-row["h"][u]) for x,u in zip(row["R"],monotone,strict=True))==row["D"]
        need((word==monotone if expects_extension else word is None),"retained polar extrema identity")
    if geom["bands"]:
        expect=[[i,v["w"],v["x_start"],v["d_start"]] for i,v in sorted(geom["bands"].items())]
        need(row["bands"]==expect,"named nested band inventory")
        ba={x:i for i,w,r,d in expect for x in range(r,r+w)}
        bd={x:i for i,w,r,d in expect for x in range(d,d+w)}
        a=Counter((ba[x],bd[d]) for x,d,_ in raw)
        need(row["band_arcs"]==[[x,d,n] for (x,d),n in sorted(a.items())]
             and list(map(tuple,row["band_scc"]))==scc_groups(sorted(set(ba.values())),a),"raw band graph receipts")
        own,_=project_receipt(row["own_projection"],{t for t in raw if ba[t[0]]==bd[t[1]]},row["R"],row["D"])
        need(row["own"] is own,"own-band projected flag")
    else:
        need(not ({"bands","own","own_projection","band_arcs","band_scc"}&row.keys()),"fictitious bands on nonnested frame")
    return geom

def metric(row):
    return tuple(w is not None for w in row["extremes"]), max(map(len,row.get("band_scc",[])),default=0)

def check_pair(a,z,kind):
    k,w=key(a["key"])
    l,t=key(z["key"])
    if kind in "AB":
        delta=[u-v for u,v in zip(w,t,strict=True)]
        at=[i for i,v in enumerate(delta) if v]
        need(k==l and "bands" in a and "bands" in z and len(at)==2 and at[1]==at[0]+1
             and tuple(delta[i] for i in at)==(-1,1),"selected adjacent nested contrast identity")
        moved=[y-x for x,y in zip(a["h"],z["h"],strict=True)]
        need(sum(v==1 for v in moved)==1 and sum(v==0 for v in moved)==len(moved)-1,
             "not one literal adjacent core-host unit change")
    if kind=="A":
        need(a["full"] and z["full"] and a["own"]!=z["own"],"A observed predicate")
    elif kind=="B":
        need(a["necessary"] is None and z["necessary"] is None and metric(a)!=metric(z),"B observed predicate")
    elif kind=="C":
        need(k%2==0 and l==k+1 and t==w and a["full"] and z["full"]
             and (metric(a)[0],a["D"])!=(metric(z)[0],z["D"]),"C same-endpoint same-width contrast")
    else:
        raise ValueError(kind)

def check_payload(payload,row,geom,record):
    N=payload["N_h"]
    need(type(N) is int and N>=0 and N%2==payload["parity"],"recorded pool count or parity")
    reps=payload["representatives"]
    if any(x is not None for x in row["extremes"]):
        need(N==1,"extreme-implied unique reported count")
    need(N or not reps,"zero result carries positive witness")
    need(sum(x["count"] for x in reps)==N and all(type(x["count"]) is int and x["count"]>0 for x in reps),
         "reported stratum counts")
    layer=Counter()
    signatures=set()
    host_index={u:i for i,u in enumerate(sorted(geom["Q"]))}
    for rep in reps:
        phys=witness_stats(record["physical"],record["graph"],geom,rep["named_labels"])
        allocated=phys.pop("allocated")
        word=[host_index[u] for _,_,u in allocated]
        need(word==rep["host_word"],"stored witness physical host word")
        need(phys.pop("checker_difference_count")==16,"literal witness weight count")
        if geom["bands"]:
            phys["signed_loads"] = sorted([[host_index[u],sign,n] for u,sign,n in phys["signed_loads"]])
            phys["net_cross_load"] = sorted([[host_index[u],b,n] for u,b,n in phys["net_cross_load"]])
            need(phys==rep["statistics"],"representative named circulation receipts differ")
            c=phys["crossing"]
            sig=(c,tuple(map(tuple,phys["used_scc"])),tuple(sorted(map(len,phys["cycles"]))),
                 tuple(map(tuple,phys["signed_loads"])),tuple(map(tuple,phys["net_cross_load"])))
            need(sig not in signatures,"duplicate recorded stratum signature")
            signatures.add(sig)
            layer[c]+=rep["count"]
        else:
            need(rep["statistics"] is None,"fictitious comparator circulation")
    if geom["bands"]:
        need({str(k):v for k,v in layer.items()}==payload["crossings"] and not layer[1]
             and (row["own"] or not layer[0]),"reported crossing counts / own-band implication")
    else:
        need(payload["crossings"] is None and len(reps)<=1,"nonnested count witness strata")
    return len(reps),dict(sorted(layer.items()))

RUN=ROOT/"runs"/"d375-initial-v1"
CLOSURE={"read":2*MIB,"write":2*MIB,"cpu":0.75,"wall":0.75}

def receipt(path):
    if path.stat().st_size>4*MIB:
        raise ValueError(("oversized compact evidence",path))
    raw=path.read_bytes()
    return json.loads(raw),sha256(raw).hexdigest(),len(raw)

def account(terminal,seal,summary,sizes,total):
    s=seal["preseal"]
    need(s["memory_limit"]==1<<30 and s["active_process_limit"]==1 and 0 < s["peak_commit"]<=1<<30,
         "native committed limit or process containment")
    actual=dict(summary["counters"])
    need(all(type(v) is int for v in actual.values()),"scientific counter not integer")
    actual["raw"]=total
    actual.update({k:s[k]+v for k,v in CLOSURE.items()})
    actual["read"]+=total
    actual["wall"]=max(actual["wall"],terminal["controller_wall_s"])
    need(set(actual)==set(terminal["charged"])==set(CAPS) and
         all((actual[k]==terminal["charged"][k] if k not in ("cpu","wall") else
              abs(actual[k]-terminal["charged"][k])<1e-8) and 0<=actual[k]<=CAPS[k] for k in CAPS),
         "actual native/counter charge differs or exceeds individual envelope")
    return actual

def audit_case(record,terminal,freeze_sha,release_sha):
    P=record["physical"]
    G=record["graph"]
    c=P["case"]
    need(sha256(packed(P)).hexdigest()==record["digest"]==ORIGINALS[c],"independent given original hash")
    check=verify_graph(G)
    need(check["valid"] and G["edges"]==P["edges"] and G["spine"]==P["spine"],"original physical identities")
    root=RUN/c
    start,startsha,startn=receipt(root/"START.json")
    summary,summarysha,summaryn=receipt(root/"SUMMARY.json")
    seal,sealsha,sealn=receipt(root/"SEAL.json")
    need(c==start["case"]==summary["case"]==seal["case"]==terminal["case"] and
         summary["status"]==terminal["status"] and not terminal["worker_exit"] and
         summary["status"] in ("PROVISIONAL","INCOMPLETE") and not seal["excess"],"exact final case status")
    need(seal["summary_sha256"]==summarysha and start["digest"]==summary["physical_digest"]==record["digest"] and
         start["graph_digest"]==summary["graph_digest"]==check["graph_digest"] and
         start["freeze"]==seal["freeze"]==freeze_sha and start["release"]==seal["release"]==release_sha,
         "case receipt identity/freeze/release")
    panel=summary["panel"]
    panelsha=None
    paneln=0
    if (root/"PANEL.json").is_file():
        saved,panelsha,paneln=receipt(root/"PANEL.json")
        need(saved==panel,"frozen panel summary mismatch")
    else:
        need(summary["status"]=="INCOMPLETE","missing completed case panel")
    keys=list(map(key,panel["keys"])) if panel else []
    need(len(keys)<=16 and keys==sorted(set(keys)),"panel key order and cap")
    wanted=set(keys)
    selected,offsets={},{}
    retained_results=[]
    found_panel=None
    previous=None
    lastkey=None
    layout=None
    bytecount=0
    counts=Counter()
    summaries=Counter()
    pending=None
    trace_digest=sha256()
    with (root/"TRACE.jsonl").open("rb") as f:
        for blob in iter(lambda:f.readline(8*MIB+1),b""):
            n=len(blob)
            need(n<=8*MIB and blob.endswith(b"\n"),"compact trace line limit or incomplete row")
            at=bytecount
            bytecount+=n
            need(bytecount<=CAPS["raw"],"case trace exceeds retained cap")
            trace_digest.update(blob)
            row=json.loads(blob)
            event=row["event"]
            if event=="maps":
                need(previous is None and row["menu"]==6435,"layout header")
                layout=row["layouts"]
                expected=[(i,endpoint,kind) for i,endpoint in enumerate((P["spine"][0],P["spine"][-1]))
                          for kind in ("D290","comparison")]
                need([(x["endpoint"],x["host"],x["recipe"]) for x in layout]==expected,"four exact ordered rank recipes")
            elif event=="frame":
                need(previous in ("maps","frame"),"frame appeared after frozen panel")
                fkey=key(row["key"])
                i,w=fkey
                need(0<=i<4 and len(w)==9 and sum(w)==7 and all(type(v) is int and v>=0 for v in w)
                     and (lastkey is None or lastkey<fkey),"trace identity/order/issued geometry")
                counts[i]+=1
                lastkey=fkey
                if "R" in row:
                    summaries["admissible"]+=1
                    summaries[layout[i]["recipe"]+"-admissible"]+=1
                    if row["necessary"]: summaries["necessary-rejection"]+=1
                    if row["full"]: summaries["full-projected"]+=1
                    if "bands" in row:
                        summaries["nested"]+=1
                        summaries["own-projected" if row["own"] else "own-projected-negative"]+=1
                    if any(w is not None for w in row["extremes"]): summaries["extremal-success"]+=1
                else:
                    need(row["reason"]=="duplicate-stretched-spectrum","unrecognized uncounted rejection")
                    summaries["inadmissible"]+=1
                if fkey in wanted:
                    selected[fkey]=row
                    offsets[fkey]=at
            elif event=="panel-freeze":
                need(previous in ("maps","frame") and found_panel is None and
                     row["panel"]==panel and row["sha256"]==panelsha,
                     "panel freeze event after all geometry and before counts")
                found_panel=row
            elif event=="count-begin":
                pending=key(row["key"])
                need(previous in ("panel-freeze","count-result") and len(retained_results)<len(keys) and
                     pending==keys[len(retained_results)],"unexpected unfrozen count")
            elif event=="count-result":
                need(previous=="count-begin" and key(row["key"])==pending,"mismatched count-result")
                retained_results.append(row)
                pending=None
            else:
                raise ValueError(("unknown trace event",event))
            previous=event
    raw_sha=trace_digest.hexdigest()
    need(raw_sha==seal["trace_sha256"],"exact sealed trace digest")
    sizes={"START.json":startn,"SUMMARY.json":summaryn,"TRACE.jsonl":bytecount}
    if panelsha:
        sizes["PANEL.json"]=paneln
    need(seal["files"]==sizes and set(sizes)|{"SEAL.json"}=={p.name for p in root.iterdir()},"sealed retained bytes")
    need(sum(counts.values())<=summary["counters"]["geometry"] and bytecount<=summary["counters"]["raw"]
         and len(retained_results)<=summary["counters"]["counted"],"audited work exceeds counters")
    if summary["status"]=="PROVISIONAL":
        need(not summary["error"] and summary["stopped_at"] is None and found_panel and
             counts==Counter({i:6435 for i in range(4)}) and sum(counts.values())==summary["counters"]["geometry"]
             and len(retained_results)==len(keys)==summary["counters"]["counted"] and pending is None
             and dict(summaries)==summary["statistics"] and bytecount==summary["counters"]["raw"],
             "completed recorded registered scope")
    if panel:
        need(set(selected)==wanted and [offsets[k] for k in keys]==panel["offsets"],"frozen trace offsets")
        geometries={k:check_frame(selected[k],layout[k[0]],P) for k in keys}
        covered=set()
        paircounts={}
        for kind in "ABC":
            info=panel["pairs"][kind]
            pairs=[tuple(map(key,p)) for p in info["selected"]]
            need(len(pairs)<=min(2,info["qualifying"]) and pairs==sorted(set(pairs)),
                 "panel pair category and lexical order")
            for a,z in pairs:
                need(a!=z and not covered.intersection((a,z)) and {a,z}<=wanted,"panel endpoint reuse or scope")
                check_pair(selected[a],selected[z],kind)
                covered.update((a,z))
            paircounts[kind]=len(pairs)
        extra={}
        for kind in ("extremal","cross-required"):
            info=panel["additional"][kind]
            targets=list(map(key,info["selected"]))
            need(len(targets)<=min(2,info["qualifying"]) and targets==sorted(set(targets)),"additional frozen order/category")
            for k in targets:
                need(k in wanted-covered,"additional duplicated or outside panel")
                row=selected[k]
                extreme=any(w is not None for w in row["extremes"])
                need("bands" in row and (extreme if kind=="extremal" else
                     not extreme and row["full"] and not row["own"]),"additional category predicate")
                covered.add(k)
            extra[kind]=len(targets)
        need(covered==wanted,"frozen keys do not equal selected pair and additional identities")
    else:
        geometries,paircounts,extra={},{},{}
    witnesses=0
    distinct_named={}
    totals=Counter()
    layers=Counter()
    audited_results=[]
    for row in retained_results:
        k=key(row["key"])
        payload=row["result"]
        n,weighted=check_payload(payload,selected[k],geometries[k],record)
        for rep in payload["representatives"]:
            signature=sha256(packed(rep["named_labels"])).hexdigest()
            distinct_named[signature]=1
        witnesses+=n
        totals["zero" if not payload["N_h"] else "odd" if payload["parity"] else "positive-even"]+=1
        layers.update(weighted)
        audited_results.append({"key":row["key"],"N_h":payload["N_h"],"parity":payload["parity"],
                                "crossings":payload["crossings"],"representatives":n})
    need(summary["completed"]==audited_results,"compact complete count identity")
    total=sum(sizes.values())+sealn
    charged=account(terminal,seal,summary,sizes,total)
    return {"status":summary["status"],"frame_rows":sum(counts.values()),"panel_frames":len(keys),
            "actual_results":len(retained_results),"pairs":paircounts,"extra":extra,"outcomes":dict(totals),
            "crossing_word_layers":dict(sorted(layers.items())),"named_positive_representatives":witnesses,
            "distinct_named_positive_representatives":len(distinct_named),
            "literal_original_differences_checked":witnesses*16,"charged":charged,"raw_bytes":total,
            "raw_sha256":{"START.json":startsha,"SUMMARY.json":summarysha,"SEAL.json":sealsha,
                          "TRACE.jsonl":raw_sha,**({"PANEL.json":panelsha} if panelsha else {})}}

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==2,
         "exact native -I -S -B and one output")
    output=Path(sys.argv[1]).resolve()
    scope=(ROOT/"runs"/"d375-independent-audit").resolve()
    need(output.parent==scope and not output.exists(),"fresh isolated audit receipt")
    native=Native()
    before=native.sample()
    sourcehash=sha256(Path(__file__).read_bytes()).hexdigest()
    roster,rosterhash,rostern=receipt(D/"FROZEN_ROSTER.json")
    freeze,fsha,fn=receipt(D/"SOURCE_FREEZE.json")
    release,rsha,rn=receipt(D/"RELEASE.json")
    need([r["physical"]["case"] for r in roster]==list(ORIGINALS) and
         freeze["cases"]==release["cases"]==ORIGINALS,"freeze and original register identity")
    ledger_raw=(RUN/"CONTROLLER.jsonl").read_bytes()
    events=[json.loads(line) for line in ledger_raw.splitlines()]
    drain=events.pop() if events and events[-1]["event"]=="stopped-and-drained" else None
    report={}
    aggregate=dict.fromkeys(CAPS,0)
    need(len(events)%2==0 and len(events)<=12,"bounded actual serial controller ledger")
    for i in range(len(events)//2):
        record=roster[i]
        case=record["physical"]["case"]
        booking,terminal=events[2*i:2*i+2]
        need(booking=={"event":"booked","case":case,"freeze":fsha,"release":rsha} and terminal["case"]==case,
             ("wrong serial case/booking",case))
        if terminal["event"]=="sealed":
            findings=audit_case(record,terminal,fsha,rsha)
        else:
            need(i==len(events)//2-1 and terminal["event"]=="uncertain-or-invalidated" and terminal["charged"]==CAPS,
                 "uncertain release without entire conservative charge")
            need(drain is None or drain["case"]==case,"worker drain wrong original")
            findings={"status":"UNCERTAIN_OR_INVALIDATED","charged":terminal["charged"],"drain":drain}
        for field,v in findings["charged"].items():
            aggregate[field]+=v
        need(set(aggregate)==set(terminal["used"]) and all(abs(v-terminal["used"][k])<1e-7 and v<=6*CAPS[k]
             for k,v in aggregate.items()),"initial-envelope aggregate charge")
        report[case]=findings
    after=native.sample()
    verdict="PASS_RETAINED_ONLY" if len(report)==6 and all(v["status"]=="PROVISIONAL" for v in report.values()) \
        else "PASS_RETAINED_ONLY_WITH_UNFINISHED_OR_UNCERTAIN_SCOPE"
    result={"status":verdict,"scope":"Retained literal records, seal preflight and witness reconciliation only; no geometry-menu generation, pair-menu search, new frame or coefficient recount.",
            "source_sha256":sourcehash,"roster_sha256":rosterhash,"freeze_sha256":fsha,"release_sha256":rsha,
            "ledger_sha256":sha256(ledger_raw).hexdigest(),"cases":report,"aggregate":aggregate,
            "unvisited":[c for c in ORIGINALS if c not in report],
            "native_start":before,"native_prewrite":after,
            "logical_evidence_bytes_read":sum(v.get("raw_bytes",0) for v in report.values())+rostern+fn+rn+len(ledger_raw)}
    payload=json.dumps(result,indent=2,sort_keys=True).encode("utf-8")+b"\n"
    with output.open("xb") as file:
        file.write(payload)
    print(verdict,sha256(payload).hexdigest(),len(payload),flush=True)

if __name__=="__main__":
    main()
