"""D396 independent receipt audit. No V5 imports, database, search, or comparator replay."""
from collections import Counter, defaultdict
from hashlib import sha256, sha1
import io
import json
from pathlib import Path
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/"evidence/validation/D396_GUARDED_RECEIPT_CYCLES"
OUT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT),str(ROOT/"evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from support366 import Native

CHECKER="d008f35f0843e1a5c770db3e7f42ed7d987360d7"
ROSTER="37844023b8d35787e68ec0ba21ded00119f42899bc1dfb90cba0379484e7e5fd"
ORIGINAL_REVIEW="353c0e57eb60938f53613989bcc5433219e5970eb35d0338d7cae73d4b203c63"
MIB=1<<20
STAGES="sources source_only starts repair direct lifts screens fixed free count".split()


def pack(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def sha(raw):
    return sha256(raw).hexdigest()


def identity(value):
    return sha(pack(value))


def canonical(graph):
    return {**{k:graph[k] for k in ("names","spine")},"edges":sorted(sorted(e) for e in graph["edges"])}


def name_id(graph):
    return identity(canonical(graph))


def edges(graph):
    return {tuple(sorted(e)) for e in graph["edges"]}


def first_graph(graph):
    return {"vertices":graph["names"],"edges":graph["edges"],"spine":graph["spine"]}


def adj(graph):
    result={v:set() for v in graph["names"]}
    for u,v in graph["edges"]:
        assert u!=v and u in result and v in result and u not in result[v]
        result[u].add(v); result[v].add(u)
    return result


class Reader:
    def __init__(self):
        self.compressed=0
        self.logical=0

    def data(self,path,limit=MIB):
        n=path.stat().st_size
        assert 0<n<=limit
        b=path.read_bytes()
        assert len(b)==n
        self.compressed+=len(b)
        return b

    def case(self,path,index):
        raw=self.data(path,64*MIB)
        assert len(raw)==index["bytes"] and sha(raw)==index["sha256"],path
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            info=archive.infolist()
            exact={"job.json","charges.jsonl","records.jsonl"}
            assert len(info)==len(exact) and {p.filename for p in info}==exact
            assert sum(p.file_size for p in info)<=65*MIB
            content={p.filename:archive.read(p) for p in info}
        self.logical+=sum(map(len,content.values()))
        assert self.logical<=576*MIB
        count=len(content["records.jsonl"])+len(content["charges.jsonl"])
        assert count==index["raw_bytes"]
        assert all(not content[n] or content[n].endswith(b"\n") for n in ("charges.jsonl","records.jsonl"))
        records=[json.loads(row) for row in content["records.jsonl"].splitlines()]
        charges=[json.loads(row) for row in content["charges.jsonl"].splitlines()]
        assert len(records)+len(charges)==index["rows"]
        job=json.loads(content["job.json"])
        assert job["status"]==index["job_status"]
        return job,records,charges


def actual_weights(graph,labels):
    n=len(graph["names"])
    assert labels.keys()==set(graph["names"])
    assert all(type(x) is int for x in labels.values()) and sorted(labels.values())==list(range(n))
    values=[abs(labels[u]-labels[v]) for u,v in graph["edges"]]
    absent=sorted(set(range(1,n))-set(values))
    return values,absent


def inventories(graph,f,row,checker=None):
    values,absent=actual_weights(graph,f)
    repeated={str(d):n for d,n in Counter(values).items() if n>1}
    for field,value in (("weights",values),("missing",absent),("repeated",repeated),("defect",len(absent)),
                        ("graceful",not absent)):
        assert field not in row or row[field]==value,(field,row.get(field),value)
    if "alpha" in row:
        all_cross=lambda cut: all(min(f[u],f[v])<=cut<max(f[u],f[v]) for u,v in graph["edges"])
        assert row["alpha"] is (not absent and any(all_cross(cut) for cut in range(len(f))))
    if checker:
        result=checker(first_graph(graph),f)
        assert result["valid"] is (not absent),result
    return values,absent


def rank(x,cuts):
    return x+sum(c<=x for c in cuts)


def edge_receipt(graph,labels,cert):
    pair=cert["edges"]
    assert len(pair)==2
    which={tuple(sorted(e)) for e in pair}
    assert len(which)==2 and which<=edges(graph)
    coords=[[labels[u],labels[v]] for u,v in pair]
    assert type(cert["weight"]) is int and cert["weight"]>0
    assert all(abs(x-y)==cert["weight"] for x,y in coords)
    for name in ("labels","endpoint_labels"):
        assert name not in cert or cert[name]==coords


def induced(target,source,map_,removed):
    kept=set(target["names"])-set(removed)
    assert len(kept)+len(removed)==len(target["names"])
    assert map_.keys()==set(source["names"]) and set(map_.values())==kept and len(map_)==len(kept)
    mapped={tuple(sorted((map_[u],map_[v]))) for u,v in source["edges"]}
    assert mapped=={e for e in edges(target) if set(e)<=kept}


def cuts_and_names(row,n,removed):
    cuts,order=row["cuts"],row["assignment"]
    assert len(cuts)==len(order)==len(removed) and set(order)==set(removed)
    assert cuts==sorted(cuts) and all(type(x) is int and 0<=x<=n for x in cuts)
    return cuts,order


def lift(target,row,source,operand,checker):
    removed=row["removed"]; m=row["mapping"]
    assert len(set(removed))==len(removed) in (1,2)
    induced(target,operand,m,removed)
    f={m[v]:y for v,y in source["labels"].items()}
    cuts,order=cuts_and_names(row,len(f),removed)
    put={u:rank(x,cuts) for u,x in f.items()}
    put.update({name:cuts[i]+i for i,name in enumerate(order)})
    assert put==row["labels"] and f==row.get("source_labels",f)
    state,_=inventories(target,put,row,checker if row["kind"]=="lift" else None)
    w={tuple(sorted(e)):d for e,d in zip(target["edges"],state)}
    for key,old in (("old_edges",True),("new_edges",False)):
        if key not in row:
            continue
        receipts=row[key]
        expected={e for e in w if (set(e)<=f.keys())==old}
        seen=set()
        for r in receipts:
            u,v=r["edge"]
            q=tuple(sorted((u,v)))
            assert q in expected-seen and r["labels"]==[put[u],put[v]] and r["weight"]==w[q]
            seen.add(q)
            if old:
                before=abs(f[u]-f[v])
                assert r["old_weight"]==before and r["stretch"]==w[q]-before
        assert seen==expected
    if row["kind"]=="collision":
        edge_receipt(target,put,row["collision"])
    else:
        assert sorted(state)==list(range(1,len(put)))
    for key in ("marks","placement"):
        assert all(u in f and f[u]==x for u,x in (row.get(key) or {}).items())
    if row.get("fixed_pairs") is not None:
        assert row["fixed_pairs"]=={str(x):d for x,(d,_) in triplets(operand,row["placement"],f).items()}
    return f


def check_repair(row,g,checker):
    f=row["start_labels"].copy()
    _,missing=actual_weights(g,f)
    for step in row.get("moves",row.get("path",[])):
        if isinstance(step,dict):
            cycles=step["cycles"]
            assert step.get("before_defect",len(missing))==len(missing)
        else:
            cycles=[step]
        assert cycles
        seen=set(); active=f.copy()
        for c in cycles:
            assert len(c)>=2 and len(set(c))==len(c) and set(c)<=f.keys() and not (set(c)&seen)
            seen.update(c)
            for u,v in zip(c,c[1:]+c[:1]):
                active[v]=f[u]
        f=active
        _,missing=actual_weights(g,f)
        if isinstance(step,dict):
            assert step.get("defect",len(missing))==len(missing)
    assert f==row["labels"] and bool(missing)==(row["kind"]=="near_miss")
    inventories(g,f,row,checker if not missing else None)


def check_screen(row,target,q):
    removed=row["removed"]
    induced(target,q,{u:u for u in q["names"]},removed)
    cuts,order=cuts_and_names(row,len(q["names"]),removed)
    marks=row["marks"]
    assert marks.keys()<=set(q["names"]) and len(set(marks.values()))==len(marks)
    assert all(type(x) is int and 0<=x<len(q["names"]) for x in marks.values())
    old={abs(marks[u]-marks[v]) for u,v in q["edges"] if u in marks and v in marks}
    high={u:rank(x,cuts) for u,x in marks.items()}|{u:cuts[i]+i for i,u in enumerate(order)}
    if row["kind"]=="screen":
        assert row["problem"] in {"source","restoration"}
        edge_receipt(q if row["problem"]=="source" else target,
                     marks if row["problem"]=="source" else high,row["collision"])
        return
    assert row["kind"]=="capacity"
    host=row["host"]
    a=adj(q)
    assert host in marks and len(a[host]-marks.keys())==row["quota"]
    spent={abs(high[u]-high[v]) for u,v in target["edges"] if u in high and v in high}
    fixed={int(x):d for x,d in (row.get("fixed_pairs") or {}).items()}
    good=[]
    for x in sorted(set(range(len(a)))-set(marks.values())):
        d=abs(x-marks[host]); D=abs(rank(x,cuts)-rank(marks[host],cuts))
        if d not in old and fixed.get(x,d)==d and (row["problem"]=="source" or D not in spent):
            good.append(x)
    assert row["eligible_rows"]==good and len(good)<row["quota"]


def triplets(graph,marks,labels):
    a=adj(graph); b={}
    for u in graph["names"]:
        if u not in marks:
            (host,)=a[u]
            assert host in marks
            x=labels[u]
            b[x]=(abs(x-labels[host]),host)
    return b


def old_map(source,q):
    """Derive deterministic frozen source-only name transport, not label search."""
    if set(source["names"])==set(q["names"]) and edges(source)==edges(q):
        return {u:u for u in source["names"]}
    def rooted_graph(g):
        order={u:[] for u in g["names"]}
        for u,v in g["edges"]:
            order[u].append(v); order[v].append(u)
        def last(u):
            route=[u]; pred={u:None}
            for v in route:
                for w in order[v]:
                    if w not in pred:
                        route.append(w); pred[w]=v
            return route[-1],pred
        a,_=last(g["names"][0]); b,pred=last(a)
        path=[]
        while b is not None:
            path.append(b); b=pred[b]
        path.reverse()
        def code(u,p):
            return tuple(sorted(code(v,u) for v in order[u] if v!=p))
        def branches(u,p):
            return sorted((code(v,u),v) for v in order[u] if v!=p)
        return path[(len(path)-1)//2:len(path)//2+1],code,branches
    L,lc,lb=rooted_graph(source); R,rc,rb=rooted_graph(q)
    for u in L:
        for v in R:
            if lc(u,None)!=rc(v,None):
                continue
            mapping={}
            def place(a,b,ap,bp):
                mapping[a]=b
                for (x,u),(y,v) in zip(lb(a,ap),rb(b,bp),strict=True):
                    assert x==y
                    place(u,v,a,b)
            place(u,v,None,None)
            induced(q,source,mapping,[])
            return mapping
    raise AssertionError("No actual rooted anchor transport")


def context(row,sources,positive):
    rid=sources[row["source_id"]]["original_id"] if positive else row["source_original"]
    h=row["placement"] if positive else row["marks"]
    return (row["original_id"],tuple(row["removed"]),rid,tuple(sorted(h.items())),row["omitted"],
            tuple(row["cuts"]),tuple(row["assignment"]),tuple(row.get("anchor_ids",())),row.get("context_index"),row["arm"])


def factor_receipt(target,row,source):
    order=row["assignment"]; cuts=row["cuts"]
    assert len(order)==len(cuts)==2
    old_edges=[e for e in target["edges"] if set(e)<=source.keys()]
    grades={abs(source[u]-source[v]):abs(rank(source[u],cuts)-rank(source[v],cuts))-abs(source[u]-source[v])
            for u,v in old_edges}
    word=[grades[d] for d in sorted(grades)]
    phases=[]
    for at,first in enumerate(order):
        second=order[1-at]
        cut=cuts[at]
        intermediate={"names":[u for u in target["names"] if u!=second],
                      "edges":[e for e in target["edges"] if second not in e]}
        nbr=[v if u==first else u for u,v in intermediate["edges"] if first in (u,v)]
        if len(nbr)!=1:
            phases.append({"first":first,"second":second,"status":"nonphysical"})
            continue
        parent=nbr[0]
        mid={u:rank(x,[cut]) for u,x in source.items()}|{first:cut}
        hi=row["labels"]
        assert mid=={u:x-int(x>hi[second]) for u,x in hi.items() if u!=second}
        w,missing=actual_weights(intermediate,mid)
        noncross=sorted(abs(source[u]-source[v]) for u,v in old_edges if (source[u]<cut)==(source[v]<cut))
        clean=noncross==list(range(1,len(noncross)+1))
        paid=abs(mid[parent]-cut)
        phases.append({"first":first,"second":second,"cut":cut,"parent":parent,
                       "parent_old_rank":source[parent],"actual_paid":paid,"noncrossing":noncross,
                       "clean":clean,"required":len(noncross)+1 if clean else None,
                       "status":"positive" if not missing else "collision","literal_weights":w})
    missing_old=sorted(set(range(1,len(target["names"])))-{d+grades[d] for d in grades})
    return {"record":row["id"],"cuts":cuts,"removed":row["removed"],
            "word_has_20":any((a,b)==(2,0) for a,b in zip(word,word[1:])),
            "restored_weights":missing_old,"orders":phases,"factors":any(s["status"]=="positive" for s in phases)}


def receipt_cycles(prior,now,delta,cuts,marks):
    inv={d:x for x,(d,u) in prior.items()}
    assert set(prior)==set(now) and set(inv)=={d for d,u in now.values()}
    changed={x:inv[d] for x,(d,_) in now.items()}
    remaining=set(prior); total=Counter(); cycles=[]
    while remaining:
        x=min(remaining); orbit=[x]; remaining.remove(x)
        next_=changed[x]
        while next_!=x:
            assert next_ in remaining
            orbit.append(next_); remaining.remove(next_)
            next_=changed[next_]
        if len(orbit)==1 and prior[x]==now[x]:
            continue
        host_change=Counter()
        for y in orbit:
            before,after=prior[y][1],now[y][1]
            host_change.subtract([before]); host_change.update([after])
            d,new_host=now[y]
            assert abs(rank(y,cuts)-rank(marks[new_host],cuts))==d+delta[d]
        total.update(host_change)
        cycles.append({"rows":orbit,"old":[prior[y] for y in orbit],"new":[now[y] for y in orbit],
                       "signed_quota":{u:n for u,n in host_change.items() if n}})
    assert not any(total.values())
    return cycles


def exact_contrasts(target,graphs,by_id,positions,by_context):
    answer=[]
    for key,rows in by_context.items():
        if len(key[7])!=1 or key[4] is not None or type(key[8]) is not int:
            continue
        anchor=by_id[key[7][0]]
        assert anchor["kind"]=="source" and anchor["origin"]=="independent-search"
        assert anchor["selected_before_target"] is True and not anchor["parents"]
        assert positions[anchor["id"]][1] in ("sources","source_only")
        q=graphs[key[2]]
        mapping=old_map(graphs[anchor["original_id"]],q)
        base={mapping[u]:x for u,x in anchor["labels"].items()}
        marks=dict(key[3])
        assert all(base[u]==x for u,x in marks.items())
        b=triplets(q,marks,base)
        fixed=[]; reports=[]; free=[]
        for row,f in rows:
            assert positions[anchor["id"]][0]<positions[row["id"]][0]
            if row["kind"]!="lift":
                assert row["fixed_pairs"]=={str(x):d for x,(d,u) in b.items()}
                reports.append(row)
            else:
                assert row["mapping"]=={u:u for u in q["names"]}
                joint=by_id[row["source_id"]]
                assert joint["origin"]=="joint-allocation" and joint["parents"]==[anchor["id"]]
                assert joint["selected_before_target"] is False
                if row["method"]=="fixed paired allocation":
                    assert row["fixed_pairs"]=={str(x):d for x,(d,u) in b.items()}
                    fixed.append(row)
                else:
                    assert row["method"]=="free paired allocation"
                    free.append((row,f))
        for row,f in free:
            n=triplets(q,marks,f)
            cuts=key[5]
            delta={abs(f[u]-f[v]):abs(rank(f[u],cuts)-rank(f[v],cuts))-abs(f[u]-f[v])
                   for u,v in q["edges"]}
            const={u:rank(x,cuts) for u,x in marks.items()}
            const.update({u:cuts[i]+i for i,u in enumerate(key[6])})
            blocked={abs(const[u]-const[v]) for u,v in target["edges"] if u in const and v in const}
            host_set=set(u for d,u in b.values())
            unavailable={}
            for x,(d,_) in b.items():
                eligible={u:abs(rank(x,cuts)-rank(marks[u],cuts))
                          for u in host_set if abs(x-marks[u])==d}
                assert eligible
                if all(y in blocked for y in eligible.values()):
                    unavailable[x]=eligible
            if unavailable:
                assert not fixed
            cycles=receipt_cycles(b,n,delta,cuts,marks)
            if unavailable:
                assert any(len(c["rows"])>1 for c in cycles)
            answer.append({"context":key,"free":row["id"],"anchor":anchor["id"],"anchor_map":mapping,
                           "fixed_success":[r["id"] for r in fixed],
                           "fixed_outcomes":[{"id":r["id"],"kind":r["kind"],"visited":r["visited"],
                                              "pool_witnesses":r["pool_witnesses"]} for r in reports],
                           "empty_fixed_rows":{str(x):opts for x,opts in unavailable.items()},
                           "fixed_weight_owners":sorted(blocked),"guarded_crossing_word":delta,"cycles":cycles,
                           "raw_sequence":positions[row["id"]][0]})
    return answer


def account(job,records,charges,manifest,campaign):
    keys={"campaign","job","seq","state","reserved","used","at","detail"}
    assert all(c.keys()==keys for c in charges)
    cby={c["seq"]:c for c in charges}
    assert len(cby)==len(charges) and list(cby)==sorted(cby)
    totals=Counter(); receipts=Counter(); byte_counts=Counter()
    charged_stages={}
    for ch in charges:
        assert ch["campaign"]==campaign and ch["job"]==job["id"]
        k,n,allow=ch["state"],ch["used"],ch["reserved"]
        assert k in ("committed","uncertain","reserved") and type(n) is type(allow) is int
        assert 0<=n<=allow<=manifest["chunk_units"] and allow>0
        if k=="uncertain":
            assert n==allow and "lost after reservation" in json.loads(ch["detail"])["reason"]
        if k=="reserved":
            assert n==0
        totals[k]+=n
    assert sum(totals.values())==job["spent"]
    assert job["spent"]+sum(c["reserved"] for c in charges if c["state"]=="reserved")<=job["cap"]
    assert job["ticks"]==sum(c["state"]=="committed" for c in charges)
    previous=0
    for sql in records:
        assert sql["campaign"]==campaign and sql["job"]==job["id"] and type(sql["seq"]) is int
        assert previous<sql["seq"]; previous=sql["seq"]
        assert cby[sql["attempt"]]["state"]=="committed"
        byte_counts[sql["attempt"]]+=len(sql["body"].encode())
        body=json.loads(sql["body"])
        assert "stage" in body or body["data"]["kind"] in ("incomplete","unvisited")
        if "stage" not in body:
            continue
        s=body["stage"]; a,b=body["first_unit"],body["last_unit"]
        assert s in STAGES and type(a) is type(b) is int and 0<=a<=b<manifest["budget"][s]
        receipts[s]+=1
        charged_stages[s]=max(charged_stages.get(s,0),b+1)
    for ch in charges:
        if ch["state"]=="committed":
            d=json.loads(ch["detail"])
            assert byte_counts[ch["seq"]]==d["evidence_bytes"]
            assert all(not d.get(x) for x in ("gpu_batches","gpu_candidates","gpu_profiled_batches","gpu_shared_buffer_peak"))
    cursor=json.loads(job["cursor"])
    st=cursor.get("account",{})
    assert receipts=={k:val["retained_frames"] for k,val in st.items() if val["retained_frames"]}
    assert sum(val["charged"] for val in st.values())==totals["committed"]
    assert all(charged_stages.get(k,0)<=v["charged"]<=manifest["budget"][k] for k,v in st.items())
    if job["status"]=="done":
        assert cursor["stage"]==len(STAGES)
    return totals,receipts,byte_counts,cursor


def one_case(frozen,path,index,menu,read,checker,graph_checker,manifest,cid,global_seq):
    target=frozen["payload"]["original"]["graph"]
    oid=frozen["payload"]["original"]["id"]
    assert oid==name_id(target)
    job,raw,charges=read.case(path,index)
    assert job["id"]==frozen["id"] and job["campaign"]==cid and job["cap"]==frozen["limit"]
    assert json.loads(job["payload"])==frozen["payload"] and job["ordinal"]==frozen["payload"]["ordinal"]
    for group,seqs in (("charges",{r["seq"] for r in charges}),("records",{r["seq"] for r in raw})):
        assert not (global_seq[group]&seqs)
        global_seq[group].update(seqs)
    totals,lanes,_bytes,cursor=account(job,raw,charges,manifest,cid)
    accepted={tuple(d["removed"]):d for d in menu["available_first_eight"]}
    if "deletions" in cursor:
        assert [tuple(x) for x in cursor["deletions"]]==list(accepted)
        assert cursor["eligible_deletion_count"]==len(menu["deletion_order"])
    graphs={oid:target}; by_id={}; positions={}; events=[]
    counts=Counter(); scopes=Counter(); witnessed=Counter()
    for sql in raw:
        body=json.loads(sql["body"]); item=body["data"]
        if body["table"]=="originals":
            gid=item["id"]; g=item["graph"]
            assert gid==name_id(g) and graph_checker(first_graph(g))["valid"]
            assert graphs.get(gid,g)==g
            graphs[gid]=g
            if gid!=oid:
                assert any(x["actual_source_named_id"]==gid for x in accepted.values())
            continue
        assert body["table"]=="records"
        rid=item["id"]
        assert rid==identity({k:v for k,v in item.items() if k!="id"})
        assert by_id.get(rid,item)==item
        assert item["status"]=="PROVISIONAL" and item["target_id"]==oid and item["arm"]==frozen["payload"]["arm"]
        assert item["cohort"]==frozen["payload"]["cohort"]
        assert item["original_id"] in graphs
        by_id[rid]=item
        positions.setdefault(rid,(sql["seq"],body.get("stage"),sql["attempt"]))
        events.append((sql["seq"],body.get("stage"),item))
    by_context=defaultdict(list)
    plain=defaultdict(dict)
    factor_counts=Counter()
    fixed_factor=None
    for seq,stage,item in events:
        kind=item["kind"]
        counts[kind]+=1
        g=graphs[item["original_id"]]
        for dep in item.get("parents",[]):
            assert dep in by_id and positions[dep][0]<seq
        if kind in ("source","witness","start"):
            w,missing=inventories(g,item["labels"],item,checker if kind in ("source","witness") else None)
            if kind in ("source","witness"):
                assert not missing
                witnessed[kind]+=1
                witnessed["positive_differences"]+=len(w)
            if kind=="source":
                if item["origin"]=="independent-search":
                    assert stage in ("sources","source_only") and not item["parents"] and item["selected_before_target"] is True
                    witnessed["independent_sources"]+=1
                elif item["origin"]=="joint-allocation":
                    assert stage in ("fixed","free") and item["selected_before_target"] is False
                else:
                    assert stage=="source_only" and item["origin"]=="derived-source-only"
            elif kind=="witness":
                witnessed[(stage or "unknown")+"_target"]+=1
        elif kind in ("repair","near_miss"):
            check_repair(item,g,checker)
            if kind=="repair":
                witnessed["repair"]+=1
                witnessed["positive_differences"]+=len(g["edges"])
        elif kind in ("lift","collision","screen","capacity"):
            removed=tuple(item["removed"])
            assert removed in accepted,(item["id"],removed)
            context_spec=accepted[removed]
            if kind in ("screen","capacity"):
                assert item["source_original"]==context_spec["actual_source_named_id"]
                check_screen(item,target,graphs[item["source_original"]])
                continue
            sid=item["source_id"]; source=by_id[sid]
            assert source["kind"]=="source" and positions[sid][0]<seq
            f=lift(target,item,source,graphs[source["original_id"]],checker)
            assert set(item["marks"]).issubset(f)
            if kind=="lift":
                witnessed["lift"]+=1
                witnessed["positive_differences"]+=len(target["edges"])
                witnessed["lift_"+context_spec["kind"]]+=1
                if len(removed)==2:
                    witnessed["lift_coincident" if item["cuts"][0]==item["cuts"][1] else "lift_distinct"]+=1
                    factor=factor_receipt(target,item,f)
                    label=("coincident" if item["cuts"][0]==item["cuts"][1] else "distinct")+":"+context_spec["kind"]
                    factor_counts[label+(":factor" if factor["factors"] else ":nonfactor")]+=1
                    factor_counts["word_has_20"]+=factor["word_has_20"]
                    if item["id"]=="3b2fc17a7cd4e68b60a9bb63d08821b6fdf6204481e982495c29a328eae95c90":
                        fixed_factor=factor
                if item["method"] in ("fixed paired allocation","free paired allocation"):
                    assert source["original_id"]==context_spec["actual_source_named_id"]
                    by_context[context(item,by_id,True)].append((item,f))
            if item["method"]=="fixed-source cut":
                held={k:item.get(k) for k in ("source_id","removed","assignment","mapping","marks","placement",
                                              "arm","host_map","required_interface")}
                plain[identity(held)].setdefault(kind,item)
        elif kind in ("unvisited","incomplete","exhausted"):
            assert not item.get("proof") and not item.get("falsifier") and item.get("parity") in (None,"unknown")
            scopes[kind]+=1
            if item.get("fixed_pairs") is not None:
                assert tuple(item["removed"]) in accepted
                assert item["source_original"]==accepted[tuple(item["removed"])]["actual_source_named_id"]
                assert item["solver_reported"] is True
                by_context[context(item,by_id,False)].append((item,None))
        else:
            raise AssertionError(("unexpected kind, count must remain zero",kind))
    plain_pairs=[]
    for h,r in plain.items():
        if set(r)=={"lift","collision"}:
            assert r["lift"]["cuts"]!=r["collision"]["cuts"]
            plain_pairs.append({"held":h,"lift":r["lift"]["id"],"collision":r["collision"]["id"],
                                "cuts":[r["collision"]["cuts"],r["lift"]["cuts"]]})
    return {"spent":job["spent"],"status":job["status"],"charge_totals":totals,"charge_rows":len(charges),
            "raw_records":len(raw),"logical_record_B":sum(_bytes.values()),"runtime_stages":cursor.get("account",{}),
            "frames_at_stage":lanes,"record_kinds":counts,"witnessed":witnessed,"scopes":scopes,
            "factorization_counts":factor_counts,"fixed_factor_example":fixed_factor,
            "exact_anchor_frames":exact_contrasts(target,graphs,by_id,positions,by_context),
            "exact_plain_cut_pairs":plain_pairs}


def main(folder):
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert folder.resolve().is_relative_to((ROOT/"runs").resolve()) or folder.resolve().is_relative_to(DOC)
    private=OUT/"AUDIT.json"; assert not private.exists()
    native=Native(); before=native.sample()
    from lcl.verify import verify_certificate,verify_graph
    reader=Reader()
    checker=reader.data(ROOT/"lcl/verify.py")
    assert sha1(f"blob {len(checker)}\0".encode()+checker).hexdigest()==CHECKER
    rr=reader.data(DOC/"FROZEN_ROSTER.json")
    orig=reader.data(DOC/"ORIGINAL_REVIEW.json")
    assert sha(rr)==ROSTER and sha(orig)==ORIGINAL_REVIEW
    f=json.loads(rr); menu=json.loads(orig)
    ix=reader.data(folder/"INDEX.json")
    index=json.loads(ix)
    current=reader.data(folder/"CAMPAIGN.json")
    payload=json.loads(current)
    campaign=payload["campaign"]; cid=campaign["id"]
    release=json.loads(reader.data(DOC/"I_RELEASE.json"))
    disposition_raw=reader.data(ROOT/"runs/d396-I/launch-0001/DISPOSITION.json")
    assert sha(disposition_raw)=="2c0adf51fcf8b11db9014456f8a060ea21c03f7182ea768a2d1507fd687d1dab"
    disposition=json.loads(disposition_raw)
    measured=disposition["native"]["measured"]
    assert disposition["status"]=="COMPLETE" and disposition["native"]["exit_code"]==0
    assert disposition["native"]["stop"] is None and measured["active_processes"]==0
    assert measured["total_processes"]<=release["limits"]["processes"]
    assert measured["peak_tree_commit"]<=release["limits"]["memory_bytes"]
    assert measured["read_bytes"]<=release["limits"]["read_bytes"] and measured["write_bytes"]<=release["limits"]["write_bytes"]
    assert (measured["user_100ns"]+measured["kernel_100ns"])/10000<=release["limits"]["cpu_ms"]
    assert disposition["native"]["wall_ms"]<=release["limits"]["wall_ms"]
    assert cid==disposition["after"]["id"]==disposition["before"]["id"]==disposition["v5"]["id"]
    assert campaign["started"] is None and campaign["status"] in ("complete","limited","paused")
    mf=json.loads(campaign["manifest"])
    assert all(mf.get(k)==v for k,v in f["manifest"].items())
    assert not mf["gpu"] and mf["workers"]==1 and mf["budget"]["count"]==0
    assert len(f["jobs"])==len(index)==len(menu["originals"])==24
    assert set(index)=={x["id"] for x in f["jobs"]}
    sequence=defaultdict(set); reports={}; kinds=Counter(); cursors=Counter(); witnessed=Counter(); charged=Counter()
    factors=Counter()
    for j,o in zip(f["jobs"],menu["originals"],strict=True):
        case=j["id"]; assert o["job"]==case
        r=one_case(j,folder/(case+".zip"),index[case],o,reader,verify_certificate,verify_graph,mf,cid,sequence)
        reports[case]=r
        kinds.update(r["record_kinds"]); cursors.update(r["scopes"]); witnessed.update(r["witnessed"])
        charged.update(r["charge_totals"])
        factors.update(r["factorization_counts"])
    assert sum(charged.values())<=mf["max_units"]==52416
    assert campaign["status"]!="complete" or all(r["status"]=="done" for r in reports.values())
    exact=[(k,x) for k,r in reports.items() for x in r["exact_anchor_frames"]]
    selected=[(k,x) for k,x in exact if x["empty_fixed_rows"]]
    summary={"record_kinds":kinds,"witnessed":witnessed,"scopes":cursors,"charged":charged,
             "charge_rows":len(sequence["charges"]),"record_rows":len(sequence["records"]),
             "logical_science_B":sum(r["logical_record_B"] for r in reports.values()),
             "matched_anchor_free":len(exact),"anchor_empty_rows":len(selected),
             "matched_anchor_empty_rows":sum(bool(x["fixed_outcomes"]) for _,x in selected),
             "cut_only_pairs":sum(len(r["exact_plain_cut_pairs"]) for r in reports.values()),
             "two_gap_factorization":factors}
    example=reports["00000-single"]["fixed_factor_example"]
    assert example["restored_weights"]==[4,5] and example["cuts"]==[1,1] and not example["factors"]
    assert sorted((r["parent_old_rank"],r["required"],r["actual_paid"]) for r in example["orders"])==[(3,4,3),(5,4,5)]
    assert all(r["noncrossing"]==[1,2,3] for r in example["orders"])
    assert summary["logical_science_B"]==disposition["after"]["retained_record_bytes"]
    assert summary["charge_rows"]==disposition["v5"]["metrics"]["committed_chunks"]
    source=reader.data(Path(__file__))
    result={"status":"PASS_RETAINED_SCOPE","scope":"Sealed D396 shard identities, bounded evidence reads, named receipts, "
            "screens, literal matched contrasts, and recorded budget accounting. No candidate generation, allocation enumeration, "
            "solver, legacy data, DB opening, device, or independent exhaustion.",
            "campaign":cid,"campaign_state":campaign["status"],"index_sha256":sha(ix),"campaign_sha256":sha(current),
            "native_science_disposition_sha256":sha(disposition_raw),"native_science_measurement":disposition["native"],
            "roster_sha256":ROSTER,"original_review_sha256":ORIGINAL_REVIEW,"source_sha256":sha(source),
            "summary":summary,"jobs":reports,"native_before":before,"native_before_receipt":native.sample(),
            "compressed_input_bytes":reader.compressed,"shard_member_logical_bytes":reader.logical}
    data=pack(result)+b"\n"
    assert len(data)<=16*MIB
    with private.open("xb") as out:
        assert out.write(data)==len(data)
    print(json.dumps({"summary":summary,"source_sha256":sha(source),"receipt_sha256":sha(data),"receipt_B":len(data),
                      "native_start":before,"native_end":native.sample(),"compressed":reader.compressed,
                      "logical_members":reader.logical,
                      "exact_hard_examples":selected[:8]},sort_keys=True))


if __name__=="__main__":
    assert len(sys.argv)==2
    main(Path(sys.argv[1]).resolve())
