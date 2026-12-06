"""Independent D389 retained-only audit. No producer imports or scientific menus."""

from collections import Counter, defaultdict, deque
from hashlib import sha256
from pathlib import Path
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION"
SCRATCH = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from lcl.verify import verify_certificate
from support366 import Native

CASES = list("ABCDEF")
LANES = ("K0", "G")
SOURCE_SHAS = {
 "A": "89e7043bb6b10f3e3f5301b345b290cc87e571fbe75bb217bfe667cfcaf1eee6",
 "B": "912aec24f5c76d3536c47893bc637192a4b62fea645621221b6516314b9c5e90",
 "C": "50ecff0ba13c11c522f9a5c08debb13c1c4dac682dcf3b8061a71a84e338f077",
 "D": "678ca0793375c0b2fa1e24be0a9c021483238ec6d779c0371a83bf4db8e1b8ea",
 "E": "c91faf3d69dfbfa226070ba26b4331bae6af80700eb082ec63d54b8372b8ff7e",
 "F": "f8836650d18aa3a40ec89660dde9044ae7e8c79a81e5d6c78037678808f750c3",
}
ORDERS = dict(zip(CASES, (7,10,11,12,12,12), strict=True))
ROSTER_SHA = "0477cb5298cffedf4b94f06721105024a26a7dd07eb3e39c5d4385b6bc7b3e23"
MIB, GIB = 2**20, 2**30
RAW_CAP = 64*MIB
INPUT_CAP = 6*RAW_CAP+16*MIB
OUTPUT_CAP = 16*MIB
FILES = {"EVENTS.jsonl","PULSE.json","OUTCOME.json"}
GATES = {"SOURCE_FREEZE.json","CONTROL_RECEIPT.json","STOP_RECEIPT.json","ADMISSION.md",
         "MATH_REVIEW.md","IMPLEMENTATION_REVIEW.md","ORIGINAL_REVIEW.json"}
LIMITS = {
    "K0": dict(attempts=1,events=2_000_000,states=1_000_000,ops=1_000_000_000,cpu=120,wall=180),
    "G": dict(attempts=1,events=498_000_000,states=124_000_000,ops=99_000_000_000,cpu=3480,wall=5220),
    "job": dict(attempts=2,events=500_000_000,states=125_000_000,ops=100_000_000_000,
                cpu=3600,wall=5400,read=512*MIB,write=512*MIB,raw=RAW_CAP),
}


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode("utf-8")


def graph_sha(value):
    return sha256(canonical(value)).hexdigest()


def require_sha(value):
    assert isinstance(value,str) and len(value)==64 and set(value)<=set("0123456789abcdef"),value


def bounded_int(value, lo, hi):
    return type(value) is int and lo<=value<=hi


def check_limits(row, limits):
    for key,cap in limits.items():
        assert type(row[key]) in (int,float) and 0<=row[key]<=cap,(key,row[key],cap)
        if key in {"attempts","events","states","ops","read","write","raw"}:
            assert type(row[key]) is int,(key,row[key])


class ReadAccount:
    def __init__(self):
        self.logical=0

    def reserve(self,path,cap):
        size=path.stat().st_size
        assert 0<size<=cap and self.logical+size<=INPUT_CAP,(path,size,self.logical)
        self.logical+=size
        return size

    def blob(self,path,cap=MIB):
        size=self.reserve(path,cap)
        raw=path.read_bytes()
        assert len(raw)==size,path
        return raw

    def json(self,path,cap=MIB):
        raw=self.blob(path,cap)
        return json.loads(raw),{"bytes":len(raw),"sha256":sha256(raw).hexdigest()}

    def events(self,path,identity):
        size=self.reserve(path,RAW_CAP)
        digest=sha256()
        assert size==identity["bytes"]
        cursor=0
        with path.open("rb") as stream:
            while data:=stream.readline(MIB+1):
                assert data.endswith(b"\n") and len(data)<=MIB,path
                digest.update(data)
                yield cursor,json.loads(data)
                cursor+=len(data)
        assert cursor==size and digest.hexdigest()==identity["sha256"],path


def edge(u,v):
    assert u!=v,(u,v)
    return tuple(sorted((u,v)))


def cut_distance(rank,c):
    return c-1-rank if rank<c else rank-c


def literal_graph(case,frozen):
    source=frozen["Q"]
    order=ORDERS[case]
    names=source["vertices"]
    es=source["edges"]
    assert order==len(names)==len(set(names)) and len(es)==order-1
    assert names==sorted(names) and es==sorted(es) and all(e==sorted(e) for e in es)
    assert graph_sha(source)==frozen["digest"]==SOURCE_SHAS[case]
    assert frozen["excluded_hosts"]==[] and set(frozen["targets"])==set(names)
    adj={v:set() for v in names}
    for u,v in es:
        assert u!=v and u not in adj[v]
        adj[u].add(v)
        adj[v].add(u)
    reachable={names[0]}
    queue=[names[0]]
    for here in queue:
        for nxt in adj[here]-reachable:
            queue.append(nxt)
            reachable.add(nxt)
    assert reachable==set(names)
    for host, row in frozen["targets"].items():
        leaf=f"x:{host}"
        assert leaf not in adj and row["new_leaf"]==leaf
        expected={"vertices":sorted(names+[leaf]),"edges":sorted(es+[list(edge(host,leaf))])}
        assert row["graph"]==expected and row["digest"]==graph_sha(expected)
    return adj


def forest_components(names, edges):
    representative={v:v for v in names}

    def find(name):
        while representative[name]!=name:
            name=representative[name]
        return name

    for u,v in edges:
        a,b=find(u),find(v)
        assert a!=b,(u,v,edges)
        representative[b]=a
    groups=defaultdict(list)
    for v in names:
        groups[find(v)].append(v)
    return sorted(sorted(part) for part in groups.values())


def natively_graceful(graph, identity, f):
    m=len(graph["edges"])
    assert set(f)==set(graph["vertices"]) and all(type(x) is int for x in f.values())
    assert sorted(f.values())==list(range(m+1)),f
    assert sorted(abs(f[u]-f[v]) for u,v in graph["edges"])==list(range(1,m+1)),f
    check=verify_certificate(graph,f,identity)
    assert check["valid"],check
    return m


def prefix_quotient(ranks, c, leaves, low, host, actual_edges, adjacency):
    if any((u in leaves)==(v in leaves) for u,v in low):
        return None
    removed={u if u in leaves else v for u,v in low}
    if len(removed)!=len(low) or host in removed:
        return None
    left=list(v for v in removed if ranks[v]<c)
    right=list(removed-set(left))
    a,d=len(left),len(right)
    if [sorted(cut_distance(ranks[v],c) for v in side) for side in (left,right)]!=[
            list(range(a)),list(range(d))]:
        return None
    kept=set(ranks)-removed
    if not kept or any(not adjacency[v] <= kept for v in removed):
        return None
    revised={v:x if x<c else x-(a+d) for v,x in ranks.items() if v in kept}
    new_cut=c-a
    assert sorted(revised.values())==list(range(len(kept)))
    es=[(u,v) for u,v in actual_edges if u in kept and v in kept]
    assert len(es)==len(kept)-1
    assert all((revised[u]<new_cut)!=(revised[v]<new_cut) for u,v in es)
    assert sorted(abs(revised[u]-revised[v]) for u,v in es)==list(range(1,len(kept)))
    if host is not None:
        target_offset=d if revised[host]<new_cut else a
        assert cut_distance(revised[host],new_cut)==target_offset
    post_sum=sum(cut_distance(revised[next(iter(adjacency[v]))],new_cut) for v in removed)
    assert post_sum==a*d
    return dict(removed=sorted(removed),labels=revised,cut=new_cut,lower=a,upper=d,
                kernel_order=len(kept),offset_moment=post_sum)


def checked_k0(kernel, prefix, adjacency):
    assert prefix is not None and kernel["removed"]==prefix["removed"]
    f,cut=prefix["labels"],prefix["cut"]
    kept=set(f)
    assert kernel["alpha"]==f and kernel["alpha_cut"]==cut
    direction=kernel["direction"]
    assert bounded_int(direction,0,1)
    induced={v:adjacency[v]&kept for v in kept}
    internal={v for v,n in induced.items() if len(n)>1}
    if not internal:
        path=sorted(kept)
    else:
        endpoints=sorted(v for v in internal if len(induced[v]&internal)<=1)
        assert 1<=len(endpoints)<=2
        assert all(len(induced[v]&internal)<=2 for v in internal)
        queue=deque([endpoints[0]])
        depth={endpoints[0]:0}
        while queue:
            v=queue.popleft()
            for u in (induced[v]&internal)-depth.keys():
                depth[u]=depth[v]+1
                queue.append(u)
        assert set(depth)==internal and len(set(depth.values()))==len(internal)
        path=sorted(internal,key=depth.__getitem__)
    if direction:
        path.reverse()
    assert kernel["spine"]==path
    # Verify the retained D290 sweep as two ordered banks, without invoking its generator.
    bank_lower,bank_upper=[path[0]],[]
    for i,v in enumerate(path):
        group=sorted(induced[v]-set(path))
        if i+1<len(path):
            group.append(path[i+1])
        (bank_upper if i%2==0 else bank_lower).extend(group)
    assert len(bank_lower)+len(bank_upper)==len(kept)
    assert set(bank_lower)|set(bank_upper)==kept and not (set(bank_lower)&set(bank_upper))
    assert cut==len(bank_lower)
    low={v:i for i,v in enumerate(bank_lower)}
    high={v:len(kept)-i-1 for i,v in enumerate(bank_upper)}
    assert f==low|high
    return {"removed":prefix["removed"],"kernel_order":prefix["kernel_order"],
            "bank_shifts":[prefix["lower"],prefix["upper"]],
            "cut":cut,"direction":direction,"offset_moment":prefix["offset_moment"]}


def witness(row, frozen, adj, lane):
    graph=frozen["Q"]
    names=graph["vertices"]
    es=[tuple(v) for v in graph["edges"]]
    m=len(es)
    leaves={v for v in names if len(adj[v])==1}
    f=row["f"]
    assert set(f)==set(names) and all(type(x) is int for x in f.values())
    checked_source=natively_graceful(graph,frozen["digest"],f)
    c=row["c"]
    assert bounded_int(c,0,m+1)
    cut=[(u,v) for u,v in es if (f[u]<c)!=(f[v]<c)]
    stay=[(u,v) for u,v in es if (f[u]<c)==(f[v]<c)]
    subject=sum(abs(f[u]-f[v])-1 for u,v in cut)
    assert row["F"]==[list(e) for e in stay]
    ell=len(stay)
    assert type(row["ell"]) is int and row["ell"]==ell
    assert sorted(abs(f[u]-f[v]) for u,v in stay)==list(range(1,ell+1))
    assert sorted(abs(f[u]-f[v]) for u,v in cut)==list(range(ell+1,m+1))
    assert row["components"]==forest_components(names,stay)
    assert row["bank_sizes"]==[sum(x<c for x in f.values()),sum(x>=c for x in f.values())]
    offsets={v:cut_distance(x,c) for v,x in f.items()}
    assert row["offsets"]==offsets
    assert sum(offsets[u]+offsets[v] for u,v in cut)==subject
    facing=sorted(v for v in names if offsets[v]==ell)
    eligible=set(facing)&frozen["targets"].keys()
    assert row["facing"]==facing
    host=row["host"]
    assert (host in eligible) if eligible else (host is None),(host,eligible)
    core=sum(u not in leaves and v not in leaves for u,v in stay)
    assert type(row["core_edges"]) is int and row["core_edges"]==core
    assert row["pendant_only"] is (core==0)
    prefix=prefix_quotient(f,c,leaves,stay,host,es,adj)
    assert row["prefix"] is (prefix is not None)
    complete=row["complete"]
    target_edges=0
    if host is None:
        assert complete is None
    else:
        target=frozen["targets"][host]
        derived={v:x+int(x>=c) for v,x in f.items()}|{target["new_leaf"]:c}
        assert complete==dict(digest=target["digest"],labels=derived)
        assert abs(derived[host]-derived[target["new_leaf"]])==ell+1
        target_edges=natively_graceful(target["graph"],target["digest"],complete["labels"])

    extension=None
    if lane=="K0":
        assert host is not None and "kernel" in row
        extension=checked_k0(row["kernel"],prefix,adj)
        assert row["kernel"]["removed"]==prefix["removed"] and ell==len(prefix["removed"])
        key=[extension["removed"],extension["direction"],host]
    else:
        assert lane=="G" and "kernel" not in row
        maximum,=[(u,v) for u,v in es if abs(f[u]-f[v])==m]
        assert (f[maximum[0]],f[maximum[1]])==(0,m)
        key=[stay,c,host,row["prefix"]]
    note={"host":host,"c":c,"F":row["F"],"ell":ell,"core_edges":core,
          "prefix":prefix is not None,"pendant_only":core==0,"facing":facing,
          "label_sha256":graph_sha(f),"final_sha256":graph_sha(complete["labels"]) if complete else None}
    if extension:
        note["kernel"]=extension
    return key,note,checked_source,target_edges

def update_support(host_stats, notes, note, lane, offset, row):
    host=note["host"]
    if host is None:
        return
    filters=["unrestricted"]
    if note["pendant_only"]:
        filters.append("pendant")
    if note["prefix"]:
        filters.append("prefix")
    if lane=="K0":
        filters.append("K0")
    for name in filters:
        slot=host_stats.setdefault(host,{}).setdefault(name,{"min_ell":None,"min_core":None,"representatives":0})
        slot["representatives"]+=1
        selected=notes.setdefault(host,{}).setdefault(name,{})
        new_ell,new_core=note["ell"],note["core_edges"]
        def sample():
            return dict(raw_offset=offset,**note,f=row["f"])
        if slot["min_ell"] is None or (new_ell,new_core)<(
                selected["ell_first"]["ell"],selected["ell_first"]["core_edges"]):
            slot["min_ell"]=new_ell
            selected["ell_first"]=sample()
        if slot["min_core"] is None or (new_core,new_ell)<(
                selected["core_first"]["core_edges"],selected["core_first"]["ell"]):
            slot["min_core"]=new_core
            selected["core_first"]=sample()


def validate_lane(final, expected, tally, count, b, original_edges, original_leaves, state_scope):
    assert final==expected
    lane=state_scope
    receipt=final["measurement"]
    check_limits(receipt,{k:v for k,v in LIMITS[lane].items() if k!="attempts"})
    require_sha(receipt["digest"])
    assert receipt["within_time"] is True and receipt["state_stack"]==[]
    assert receipt["events"]>=receipt["states"] and receipt["events"]>=count
    if final["status"]=="COMPLETE":
        assert final["reason"] is None and receipt["pending"] is None
        assert final["tally"]=={"hosts":tally,"representatives":count}
    else:
        assert final["status"]=="INCOMPLETE" and isinstance(final["reason"],str) and final["tally"] is None
        pending=receipt["pending"]
        if pending is not None:
            if lane=="K0":
                assert set(pending)=={"leaf_subset"} and bounded_int(pending["leaf_subset"],0,(1<<len(original_leaves))-1)
            else:
                assert set(pending)=={"anchor"} and pending["anchor"] in original_edges


def projections(frozen, lane_reports):
    targets=frozen["targets"]
    g=lane_reports.get("G",{}).get("support",{})
    k=lane_reports.get("K0",{}).get("support",{})
    observed={label:sorted(host for host in targets if predicate in scope.get(host,{})) for label,scope,predicate in (
        ("G_any",g,"unrestricted"),("G_pendant",g,"pendant"),("G_prefix",g,"prefix"),("K0",k,"K0"))}
    A,P,R,K=(set(observed[s]) for s in ("G_any","G_pendant","G_prefix","K0"))
    separate={
        "G_seen_without_pendant":sorted(A-P),
        "G_pendant_without_prefix":sorted(P-R),
        "G_prefix_without_K0_seen":sorted(R-K),
        "K0_seen_without_G_prefix":sorted(K-R),
        "not_seen_on_either_lane":sorted(set(targets)-(A|K)),
    }
    differences={}
    for host in R&K:
        p=g[host]["prefix"]
        k0=k[host]["K0"]
        if p["min_ell"]!=k0["min_ell"]:
            differences[host]=dict(G_prefix_ell=p["min_ell"],K0_ell=k0["min_ell"])
    return dict(eligible_hosts=len(targets),observed_support=observed,scope_differences=separate,
                prefix_vs_K0_observed_ell_differences=differences)


def contrast_receipts(reports, comparison):
    selections={}
    def pick(lane,host,predicate,order):
        item=reports[lane]["minimum_receipts"][host][predicate][order]
        return {k:item[k] for k in ("raw_offset","host","c","F","ell","core_edges","label_sha256")}
    scopes=comparison["scope_differences"]
    for difference,lane,predicate in (
        ("G_seen_without_pendant","G","unrestricted"),
        ("G_pendant_without_prefix","G","pendant"),
        ("G_prefix_without_K0_seen","G","prefix"),
        ("K0_seen_without_G_prefix","K0","K0"),
    ):
        if scopes[difference]:
            host=scopes[difference][0]
            selections[difference]={order:pick(lane,host,predicate,order)
                                    for order in ("ell_first","core_first")}
    gaps=comparison["prefix_vs_K0_observed_ell_differences"]
    if gaps:
        host=min(gaps)
        selections["different_prefix_and_K0_minimum"]={
            lane:pick(lane,host,predicate,"ell_first")
            for lane,predicate in (("G","prefix"),("K0","K0"))
        }
    return selections


def audit_case(case,frozen,directory,controller,reads):
    adj=literal_graph(case,frozen)
    es=frozen["Q"]["edges"]
    leaves={v for v,x in adj.items() if len(x)==1}
    b=len(es)
    targets={host:row["digest"] for host,row in frozen["targets"].items()}
    bindings={"Q":frozen["digest"],"targets":targets}
    seal,seal_id=reads.json(directory/"SEAL.json")
    out,out_id=reads.json(directory/"OUTCOME.json")
    pulse,pulse_id=reads.json(directory/"PULSE.json",2048)
    assert seal["case"]==out["case"]==case and out["original_digests"]==bindings
    assert controller["seal"]==seal_id["sha256"]
    assert set(seal["files"])==FILES
    assert seal["files"]["OUTCOME.json"]==out_id and seal["files"]["PULSE.json"]==pulse_id
    mixed_size=sum(row["bytes"] for row in seal["files"].values())
    raw_total=mixed_size+seal_id["bytes"]
    assert raw_total<=RAW_CAP
    actual,booked=seal["native"],seal["booked"]
    native_limits={k:LIMITS["job"][k] for k in ("cpu","wall","read","write")}
    check_limits(actual,native_limits)
    check_limits(booked,native_limits)
    for cap in (actual,booked):
        assert cap["memory_limit"]==GIB and cap["active_process_limit"]==1
    assert 0<actual["peak_commit"]==booked["peak_commit"]<=GIB
    assert booked["read"]==actual["read"]+mixed_size+MIB
    assert booked["write"]==actual["write"]+MIB
    assert all(abs(booked[key]-actual[key]-1)<1e-7 for key in ("cpu","wall"))
    assert controller["case"]==case and controller["event"]=="sealed"
    for key in ("read","write"):
        extra=controller["controller_io"][key]
        assert bounded_int(extra,0,RAW_CAP) and booked[key]+extra<=LIMITS["job"][key]
    assert type(controller["poll"]["booked_bytes"]) is int and controller["poll"]["booked_bytes"]>=0
    assert pulse["job"]==out["counters"]
    assert all(pulse[key] is None for key in ("mode","lane","used","pending","candidate_digest")) and pulse["prefix_stack"]==[]
    assert set(out["lanes"])==set(out["lane_counters"])==set(LANES)
    stream=reads.events(directory/"EVENTS.jsonl",seal["files"]["EVENTS.jsonl"])
    offset,first=next(stream)
    assert offset==0 and first==dict(event="frozen_original",case=case,original_digests=bindings)
    lane_in_progress=None
    reports={}
    counts=Counter()
    nrows=1
    for offset,row in stream:
        nrows+=1
        kind,lane=row["event"],row["lane"]
        assert lane in LANES
        if kind=="attempt_start":
            assert lane_in_progress is None and lane not in reports
            assert not reports or LANES.index(lane)>max(LANES.index(v) for v in reports)
            lane_in_progress=lane
            keys=set()
            support={}
            minima={}
            examples={}
        elif kind=="witness":
            assert lane==lane_in_progress
            key,note,source_edges,target_edges=witness(row,frozen,adj,lane)
            hashed=bytes.fromhex(graph_sha(key))
            assert hashed not in keys,(case,lane,key)
            keys.add(hashed)
            counts.update(source_certificates=1,source_differences=source_edges,
                          target_certificates=int(note["host"] is not None),target_differences=target_edges)
            if note["host"] is None:
                counts["source_only_representatives"]+=1
            update_support(support,minima,note,lane,offset,row)
            if note["host"] is not None:
                pattern=("unit" if note["ell"]==0 else "actual-core" if note["core_edges"]
                         else "prefix-pendant" if note["prefix"] else "nonprefix-pendant")
                leaf_kind="leaf-host" if note["host"] in leaves else "nonleaf-host"
                example_key=f"{pattern}/{leaf_kind}"
            else:
                example_key="source-only"
            if example_key not in examples:
                examples[example_key]=dict(raw_offset=offset,f=row["f"],**note)
        elif kind=="attempt_finish":
            assert lane==lane_in_progress
            final={k:v for k,v in row.items() if k not in {"event","lane"}}
            validate_lane(final,out["lanes"][lane],support,len(keys),b,es,leaves,lane)
            reports[lane]={"status":final["status"],"reason":final["reason"],"support":support,
                           "observed_representatives":len(keys),"minimum_receipts":minima,"examples":examples,
                           "finish_raw_offset":offset,"measurement":final["measurement"]}
            lane_in_progress=None
        else:
            raise ValueError(("unknown retained frame",case,offset,row))
    assert lane_in_progress is None
    unvisited=[]
    expected_counter=dict(attempts=len(reports),events=0,states=0,ops=0)
    for lane in LANES:
        ledger=out["lane_counters"][lane]
        if lane in reports:
            measurement=reports[lane]["measurement"]
            assert ledger=={"attempts":1,**{key:measurement[key] for key in ("events","states","ops","cpu","wall")}}
            for key in ("events","states","ops"):
                expected_counter[key]+=measurement[key]
        else:
            disposition=out["lanes"][lane]
            assert disposition["status"]=="UNVISITED" and isinstance(disposition["reason"],str)
            assert all(x==0 for x in ledger.values())
            unvisited.append(lane)
    assert expected_counter==out["counters"]
    check_limits(expected_counter,{k:LIMITS["job"][k] for k in expected_counter})
    comparisons=projections(frozen,reports)
    return {
        "case":case,"seal":seal_id,"bindings":bindings,"raw_bytes":raw_total,
        "event_rows":nrows,"counts":dict(counts),"lane_reports":reports,"unvisited_lanes":unvisited,
        "ordered_counts":expected_counter,"support_contrasts":comparisons,
        "selected_comparison_receipts":contrast_receipts(reports,comparisons),
        "native":actual,"booked":booked,"controller":controller,
    }


def main(group_id,output,freeze_id,release_id):
    assert not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert group_id.startswith("d389-") and all(c.isalnum() or c=="-" for c in group_id)
    assert output.resolve().parent==SCRATCH and not output.exists()
    group=(ROOT/"runs"/group_id).resolve()
    assert group.is_relative_to(ROOT/"runs") and group.is_dir()
    assert shutil.disk_usage(ROOT).free>=24*GIB
    native=Native()
    before=native.sample()
    reads=ReadAccount()
    roster,roster_id=reads.json(DOC/"FROZEN_ROSTER.json")
    assert roster_id=={"bytes":26078,"sha256":ROSTER_SHA} and set(roster)==set(CASES)
    assert sum(len(row["targets"]) for row in roster.values())==64
    freeze,frozen_identity=reads.json(DOC/"SOURCE_FREEZE.json")
    release,release_identity=reads.json(DOC/"RELEASE.json")
    assert (frozen_identity["sha256"],release_identity["sha256"])==(freeze_id,release_id)
    assert freeze["group"]==release["group"]==group_id and freeze["limits"]==LIMITS
    assert freeze["environment"]["sources"][(DOC/"FROZEN_ROSTER.json").relative_to(ROOT).as_posix()]==ROSTER_SHA
    assert release["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED" and release["envelope"]=="I"
    assert release["cases"]==CASES and set(release["files"])==GATES
    assert release["files"]["SOURCE_FREEZE.json"]==freeze_id
    for doc,expected in release["files"].items():
        if doc!="SOURCE_FREEZE.json":
            assert sha256(reads.blob(DOC/doc)).hexdigest()==expected,doc
    journal_raw=reads.blob(group/"JOURNAL.jsonl")
    assert journal_raw.endswith(b"\n")
    journal=[json.loads(line) for line in journal_raw.splitlines()]
    assert 0<len(journal)<=2*len(CASES)
    reports={}
    possibly_unsealed=None
    for i in range(0,len(journal),2):
        case=CASES[i//2]
        assert journal[i]==dict(event="book",case=case,freeze=freeze_id,release=release_id)
        if i+1==len(journal):
            possibly_unsealed={"event":"missing_close_book","case":case}
            break
        close=journal[i+1]
        assert close["case"]==case
        if close["event"]=="unsealed":
            assert i+2==len(journal)
            possibly_unsealed=close
            break
        case_dir=(group/case).resolve()
        assert close["event"]=="sealed" and case_dir.is_relative_to(group)
        assert all((case_dir/name).resolve().is_relative_to(case_dir) for name in (*FILES,"SEAL.json"))
        reports[case]=audit_case(case,roster[case],case_dir,close,reads)
    unvisited=[v for v in CASES if v not in reports and (possibly_unsealed is None or possibly_unsealed["case"]!=v)]
    dispositions=Counter()
    counts=Counter()
    amounts=Counter()
    for report in reports.values():
        dispositions.update(lane["status"] for lane in report["lane_reports"].values())
        dispositions["UNVISITED"]+=len(report["unvisited_lanes"])
        counts.update(report["counts"])
        counts.update(raw_bytes=report["raw_bytes"],event_rows=report["event_rows"])
        amounts.update(report["ordered_counts"])
    assert amounts["attempts"]<=12 and amounts["events"]<=3_000_000_000 and amounts["ops"]<=600_000_000_000
    assert amounts["states"]<=750_000_000 and counts["raw_bytes"]<=6*RAW_CAP
    marked={
        "status":"PASS_RETAINED_SCOPE" if possibly_unsealed is None else "UNSEALED_PREFIX_ONLY",
        "scope":"Independent literal arithmetic on retained source and one-leaf lift evidence, not a generation, cut or candidate menu replay.",
        "roster_identity":roster_id,"source_sha256":sha256(reads.blob(Path(__file__))).hexdigest(),
        "journal_sha256":sha256(journal_raw).hexdigest(),"freeze":freeze_id,"release":release_id,
        "cases":reports,"dispositions":dict(dispositions),"unsealed":possibly_unsealed,"unvisited":unvisited,
        "representative_notes":"All support and minima are recomputed from observed retained keys. Absence has no stronger claim. G anchors one complement orientation.",
        "accounted":dict(amounts),"audit_checks":dict(counts),
        "logical_input_bytes":reads.logical,"native_before":before,"native_before_output":native.sample(),
    }
    body=json.dumps(marked,sort_keys=True,indent=2).encode("utf-8")+b"\n"
    assert len(body)<=OUTPUT_CAP
    with output.open("xb") as file:
        assert file.write(body)==len(body)
    structural={}
    for name,r in reports.items():
        contrast=r["support_contrasts"]
        structural[name]={"supports":{x:len(y) for x,y in contrast["observed_support"].items()},
                          "separations":contrast["scope_differences"],
                          "statuses":{k:v["status"] for k,v in r["lane_reports"].items()},
                          "prefix_K0_minima_differences":contrast["prefix_vs_K0_observed_ell_differences"],
                          "first_comparisons":r["selected_comparison_receipts"]}
    print(json.dumps({"receipt":str(output),"receipt_bytes":len(body),"receipt_sha256":sha256(body).hexdigest(),
                      "source_sha256":marked["source_sha256"],"accounted":marked["accounted"],
                      "checks":marked["audit_checks"],"dispositions":marked["dispositions"],"structural":structural,
                      "native_before":before,"native_after_output":native.sample()},sort_keys=True))


if __name__=="__main__":
    assert len(sys.argv)==5
    main(sys.argv[1],Path(sys.argv[2]),sys.argv[3],sys.argv[4])
