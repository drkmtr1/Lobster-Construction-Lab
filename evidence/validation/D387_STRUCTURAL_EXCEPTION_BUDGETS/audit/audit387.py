"""Independent retained-only D387 audit. No producer imports or candidate traversal."""

from collections import Counter, deque
from hashlib import sha256
from math import comb, factorial
from pathlib import Path
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS"
SCRATCH = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR")]
from lcl.verify import verify_certificate
from support366 import Native

ISSUED = {
    "A": (6, {"b:u:0": 1, "b:u:1": 1}, ()),
    "B": (6, {"b:u:0": 1, "b:v:0": 1}, ()),
    "C": (6, {"b:u:0": 3}, ()),
    "D": (6, {"b:u:0": 2}, ("l:v:0",)),
    "E": (7, {"b:u:0": 1, "b:u:1": 2}, ()),
    "F": (7, {"b:u:0": 1, "b:v:0": 2}, ()),
}
CASES = [f"{name}-{q}" for name, (k, _, _) in ISSUED.items() for q in (k, 2*k)]
ROSTER_SHA = "0b2466d7a635da989739b3525e7188ba585d7f884120752e5a94161256f9f717"
LANES = ["0", "1", "2"]
MIB, GIB = 2**20, 2**30
RAW_PER_JOB = 64*MIB
LOGICAL_LIMIT = 12*RAW_PER_JOB+16*MIB
OUTPUT_LIMIT = 16*MIB
ATTEMPT = dict(events=12_000_000, states=2_000_000, ops=2_000_000_000, cpu=360, wall=540)
JOB = dict(attempts=3, events=25_000_000, states=6_000_000, ops=4_000_000_000,
           cpu=900, wall=1350, read=512*MIB, write=512*MIB, raw=RAW_PER_JOB)
FILES = {"EVENTS.jsonl", "PULSE.json", "OUTCOME.json"}
GATES = {"SOURCE_FREEZE.json", "CONTROL_RECEIPT.json", "STOP_RECEIPT.json", "ADMISSION.md",
         "MATH_REVIEW.md", "IMPLEMENTATION_REVIEW.md", "ORIGINAL_REVIEW.json"}


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":")).encode("utf-8")


def key_hash(x):
    return sha256(canonical(x)).digest()


def exact_int(x, a, b):
    return type(x) is int and a <= x <= b


def within(record, limits):
    for key, cap in limits.items():
        assert type(record[key]) in (int, float) and 0 <= record[key] <= cap, (key, record, cap)


def hex_digest(x):
    assert isinstance(x, str) and len(x) == 64 and set(x) <= set("0123456789abcdef"), x


class InputAccount:
    def __init__(self):
        self.logical = 0

    def reserve(self, path, ceiling):
        length = path.stat().st_size
        assert 0 < length <= ceiling and length+self.logical <= LOGICAL_LIMIT, (path, length, self.logical)
        self.logical += length
        return length

    def bytes(self, path, ceiling=MIB):
        length = self.reserve(path, ceiling)
        raw = path.read_bytes()
        assert len(raw)==length, path
        return raw

    def json(self, path, ceiling=MIB):
        raw = self.bytes(path, ceiling)
        return json.loads(raw), {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}

    def jsonl(self, path, binding=None, ceiling=MIB):
        length = self.reserve(path, ceiling)
        assert binding is None or binding["bytes"]==length, path
        observed = 0
        digest = sha256()
        with path.open("rb") as stream:
            while raw := stream.readline(MIB+1):
                assert len(raw)<=MIB and raw.endswith(b"\n"), path
                observed += len(raw)
                digest.update(raw)
                yield observed-len(raw), json.loads(raw)
        assert observed==length and (binding is None or digest.hexdigest()==binding["sha256"]), path


def edge(a,b):
    assert a!=b, (a,b)
    return tuple(sorted((a,b)))


def physical_original(case, record):
    family, declared_q = case.split("-")
    k, quotas, directs = ISSUED[family]
    q = int(declared_q)
    assert q in (k, 2*k)
    window = {edge("u","v"),edge("v","w")}
    for branch, demand in quotas.items():
        window.add(edge(branch,branch.split(":")[1]))
        window.update(edge(branch,f"l:{branch}:{i}") for i in range(demand))
    window.update(edge("v",leaf) for leaf in directs)
    names = sorted({name for e in window for name in e})
    assert len(window)==k and len(names)==k+1
    assert [record["k"],record["q"],record["names"],record["window"]]==[
        k,q,names,[list(e) for e in sorted(window)]]
    assert set(record["variants"])=={"S","P"}
    for kind, variant in record["variants"].items():
        if kind=="S":
            tail=[f"l:w:{i}" for i in range(q)]
            whole=window | {edge("w",v) for v in tail}
            spine=["u","v","w"]
        else:
            tail=[f"path:{i}" for i in range(1,q+1)]
            spine=["u","v","w"]+tail
            whole=window | {edge(u,v) for u,v in zip(spine[2:],spine[3:])}
        graph=dict(edges=[list(e) for e in sorted(whole)], spine=spine, vertices=sorted(names+tail))
        assert len(whole)==k+q and len(graph["vertices"])==k+q+1
        assert variant=={"graph":graph, "digest":key_hash(graph).hex(),"tail":tail}, (case,kind)
    return k,q,names,record["window"]


def hull_rank(a, sign, holes, q, j):
    # Count preceding combinatorial positions with coefficients; form no proposal.
    width = q+j-1
    rank, first = 0, 0
    for i,x in enumerate(holes):
        item = x-a-1
        assert first <= item < width
        rank += comb(width-first,j-i)-comb(width-item,j-i)
        first = item+1
    return (2*(a-1)+(sign==-1))*comb(width,j)+rank


def permutation_rank(order, available):
    unused=list(available)
    rank=0
    for value in order:
        index=unused.index(value)
        rank=rank*len(unused)+index
        del unused[index]
    assert not unused
    return rank


def path_values(available):
    """Reconstruct the sole submitted suffix, by alternating extremes of the ordered reserve."""
    remaining=deque(available)
    result=[remaining.popleft()]
    while remaining:
        result.append(remaining.pop())
        if remaining:
            result.append(remaining.popleft())
    return result


def checked_witness(row,j,record,window_data):
    k,q,names,window=window_data
    p=k+q
    floor=q+j+1
    bound=k-j-1
    a,sign=row["a"],row["sign"]
    assert exact_int(a,1,k-j) and type(sign) is int and sign in {-1,1}
    end=a+q+j
    c=a if sign==1 else end
    f=row["window_labels"]
    assert set(f)==set(names) and f["u"]==0 and f["w"]==c, row
    assert all(exact_int(x,0,p) for x in f.values()) and len(set(f.values()))==len(names),row
    physical=row["physical_holes"]
    assert len(physical)==j and physical==sorted(set(physical))
    assert all(exact_int(x,a+1,end-1) for x in physical),row
    S=row["S"]
    assert S==sorted(sign*(x-c) for x in physical),row
    available=sorted(set(range(q+j+1))-set(S))
    image={c+sign*x for x in available}
    owners={x:u for u,x in f.items()}
    assert len(image)==q+1 and image & set(owners)=={c},row
    assert image | set(owners)==set(range(p+1)),row
    assert len(set(physical) & set(owners))==j
    differences=[abs(f[u]-f[v]) for u,v in window]
    assert len(differences)==len(set(differences))==k
    low=[(i,w) for i,w in enumerate(differences) if w<floor]
    G=sorted(w for _,w in low)
    assert len(low)==j and row["G"]==G and all(exact_int(w,1,floor-1) for w in G)
    assert set(differences)==set(range(floor,p+1))|set(G), row

    def band(x):
        return "L" if x<=bound else "H" if x>=floor else "C"
    location="unit" if j==0 else {0:"endpoint",j:"central"}.get(sum(band(x)=="C" for x in physical),"mixed")
    assert row["location"]==location
    signatures=[]
    for i,d in low:
        u,v=window[i]
        signature="".join(sorted((band(f[u]),band(f[v]))))
        signatures.append([i,d,signature])
    assert row["low"]==signatures,row

    offsets=[]
    high_incidence={u:set() for u in names}
    for [u,v],d in zip(window,differences,strict=True):
        if d>=floor:
            lower,upper=sorted((f[u],f[v]))
            assert band(lower)=="L" and band(upper)=="H"
            offsets.append(lower+p-upper)
            high_incidence[u].add(v)
            high_incidence[v].add(u)
    assert sorted(offsets)==list(range(bound+1))
    assert all(not high_incidence[u] for u in names if band(f[u])=="C")
    reached=set()
    components=0
    for root in names:
        if root in reached:
            continue
        reached.add(root)
        queue=[root]
        for node in queue:
            for next_node in high_incidence[node]-reached:
                reached.add(next_node)
                queue.append(next_node)
        components+=1
    assert components==j+1
    if location=="central":
        assert {u for u in names if not high_incidence[u]}=={owners[x] for x in physical}

    path=path_values(available)
    weights=[abs(x-y) for x,y in zip(path,path[1:])]
    assert path[0]==0 and len(weights)==len(set(weights))==q
    path_G=sorted(set(range(1,floor))-set(weights))
    assert path_G==row["path_G"]
    admitted={kind for kind, ok in (("S",S==G),("P",path_G==G)) if ok}
    assert set(row["complete"])==admitted
    for kind, result in row["complete"].items():
        variant=record["variants"][kind]
        relative=available[1:] if kind=="S" else path[1:]
        extension={u:c+sign*x for u,x in zip(variant["tail"],relative,strict=True)}
        assert not (extension.keys() & f.keys())
        assert result=={"labels":f|extension,"digest":variant["digest"]},(kind,row)
        whole=result["labels"]
        assert sorted(whole.values())==list(range(p+1))
        assert sorted(abs(whole[u]-whole[v]) for u,v in variant["graph"]["edges"])==list(range(1,p+1))
        check=verify_certificate(variant["graph"],whole,variant["digest"])
        assert check["valid"],check

    free_assignments=sorted(set(range(p+1))-image-{0})
    order=[f[u] for u in names if u not in {"u","w"}]
    assert sorted(order)==free_assignments
    permutations=factorial(k-1)
    hull=hull_rank(a,sign,physical,q,j)
    trial=permutation_rank(order,free_assignments)
    assert 0<=trial<permutations
    charged_state=hull*(permutations+1)+2+trial
    key=[a,sign,S,G,signatures]
    summary={"a":a,"sign":sign,"S":S,"G":G,"path_G":path_G,
             "complete":"".join(sorted(admitted)), "location":location,
             "label_hole_owners":[[x,owners[x]] for x in physical],
             "difference_hole_owners":[[d,window[i],b] for i,d,b in signatures],
             "charged_state":charged_state}
    return key,summary


def endpoint_projection(key,k,q,j,change):
    """Map only retained key coordinates, without evaluating a new assignment."""
    a,sign,S,_,low=key
    c=a if sign==1 else a+q+j
    physical=[c+sign*x for x in S]
    floor=q+j+1
    bound=k-j-1
    assert all(x<=bound or x>=floor for x in physical)
    projected_c=c if sign==1 else c+change
    transported=[x if x<=bound else x+change for x in physical]
    holes=sorted(sign*(x-projected_c) for x in transported)
    changes=[[i,d+change if ("H" in t and t!="HH") else d,t] for i,d,t in low]
    weights=sorted(d for _,d,_ in changes)
    if len(set(holes))!=j or any(not 1<=x<q+change+j for x in holes):
        return None
    if len(set(weights))!=j or any(not 1<=d<=q+change+j for d in weights):
        return None
    return key_hash([a,sign,holes,weights,changes])

def classify_lane(lane, final, observed, record, last_state):
    j=int(lane)
    k,q=record["k"],record["q"]
    measurements=final["measurement"]
    within(measurements,ATTEMPT)
    assert measurements["within_time"] is True and measurements["state_stack"]==[]
    hex_digest(measurements["digest"])
    expected=2*(k-j)*comb(q+j-1,j)*(factorial(k-1)+1)
    states=measurements["states"]
    assert exact_int(states,last_state,expected),final
    tally=final["tally"]
    state=final["status"]
    assert measurements["events"] >= states+sum(group["representatives"] for group in observed.values())
    if state=="COMPLETE":
        assert tally==observed and states==expected and final["reason"] is None
        assert measurements["pending"] is None
    else:
        assert state=="INCOMPLETE" and tally is None and isinstance(final["reason"],str)
        pending=measurements["pending"]
        if pending is not None:
            a,sign,index=pending
            hull_menu=comb(q+j-1,j)
            assert exact_int(a,1,k-j) and type(sign) is int and sign in {-1,1}
            assert exact_int(index,0,hull_menu-1)
            order=(2*(a-1)+(sign==-1))*hull_menu+index
            previous=order*(factorial(k-1)+1)
            assert previous<=states<=previous+factorial(k-1)+1,(lane,final)
        else:
            assert states==0
    return expected


def audit_job(case,record,job,controller,input_account):
    window=physical_original(case,record)
    k,q,_,_=window
    paired_q=2*k if q==k else k
    bindings={kind:variant["digest"] for kind,variant in record["variants"].items()}
    seal,seal_identity=input_account.json(job/"SEAL.json")
    out,out_identity=input_account.json(job/"OUTCOME.json")
    pulse,pulse_identity=input_account.json(job/"PULSE.json",2048)
    assert seal["case"]==out["case"]==case and out["original_digests"]==bindings
    assert controller["seal"]==seal_identity["sha256"]
    assert set(seal["files"])==FILES
    assert seal["files"]["OUTCOME.json"]==out_identity and seal["files"]["PULSE.json"]==pulse_identity
    raw_science=sum(x["bytes"] for x in seal["files"].values())
    raw_total=raw_science+seal_identity["bytes"]
    assert raw_total<=RAW_PER_JOB,(case,raw_total)
    observed,booked=seal["native"],seal["booked"]
    within(observed,{name:JOB[name] for name in ("cpu","wall","read","write")})
    within(booked,{name:JOB[name] for name in ("cpu","wall","read","write")})
    assert observed["memory_limit"]==GIB and observed["active_process_limit"]==1
    assert booked["memory_limit"]==GIB and booked["active_process_limit"]==1
    assert 0<observed["peak_commit"]==booked["peak_commit"]<=GIB
    assert booked["read"]==observed["read"]+raw_science+MIB
    assert booked["write"]==observed["write"]+MIB
    assert all(abs(booked[x]-observed[x]-1)<1e-7 for x in ("cpu","wall"))
    assert controller["event"]=="sealed" and controller["case"]==case
    for name in ("read","write"):
        toll=controller["controller_io"][name]
        assert exact_int(toll,0,RAW_PER_JOB) and toll+booked[name]<=JOB[name]
    assert type(controller["poll"]["booked_bytes"]) is int and controller["poll"]["booked_bytes"]>=0
    assert pulse["mode"] is None and pulse["lane"] is None and pulse["job"]==out["counters"]
    assert pulse["candidate_digest"] is None and pulse["state_stack" if "state_stack" in pulse else "prefix_stack"]==[]
    assert set(out["lanes"])==set(out["lane_counters"])==set(LANES)
    stream=input_account.jsonl(job/"EVENTS.jsonl",seal["files"]["EVENTS.jsonl"],RAW_PER_JOB)
    offset,first=next(stream)
    assert offset==0 and first==dict(event="frozen_window",case=case,k=k,q=q,original_digests=bindings)
    active=None
    seen=set()
    endpoint={}
    completed={}
    totals=[]
    samples={}
    census=None
    last_state=0
    nrows=1
    for offset,row in stream:
        nrows+=1
        event=row["event"]
        lane=row["lane"]
        assert lane in LANES
        if event=="attempt_start":
            assert active is None and (not completed or int(lane)>max(map(int,completed)))
            active=lane
            census={}
            seen=set()
            last_state=0
        elif event=="witness":
            assert active==lane
            key,brief=checked_witness(row,int(lane),record,window)
            ident=key_hash(key)
            assert ident not in seen and brief["charged_state"]>last_state, (case,lane,offset)
            seen.add(ident)
            last_state=brief["charged_state"]
            group=census.setdefault(brief["location"],{"representatives":0,"S":0,"P":0})
            group["representatives"]+=1
            complete=brief["complete"]
            for kind in complete:
                group[kind]+=1
            if complete:
                totals.extend([k+q]*len(complete))
            sample=f"{lane}/{brief['location']}/{complete or 'local-only'}"
            if sample not in samples:
                samples[sample]={"raw_event_offset":offset,"witness_key_sha256":ident.hex(),**brief}
            if brief["location"]=="endpoint":
                target=endpoint_projection(key,k,q,int(lane),paired_q-q)
                local_ident=(lane,ident)
                assert local_ident not in endpoint
                endpoint[local_ident]=(target,complete,offset)
        elif event=="attempt_finish":
            assert active==lane
            end={name:v for name,v in row.items() if name not in {"event","lane"}}
            expected=classify_lane(lane,end,census,record,last_state)
            assert end==out["lanes"][lane]
            completed[lane]={"status":end["status"],"tally_checked":census,"charged_menu_bound":expected,
                             "attempt_finish_raw_offset":offset,"measurement":end["measurement"]}
            active=None
        else:
            raise ValueError((case,offset,event))
    assert active is None
    expected_counter=dict(attempts=len(completed),events=0,ops=0,states=0)
    for lane in LANES:
        declared=out["lane_counters"][lane]
        if lane in completed:
            actual=completed[lane]["measurement"]
            assert declared=={"attempts":1,**{x:actual[x] for x in ("events","ops","states","cpu","wall")}}
            for metric in ("events","ops","states"):
                expected_counter[metric]+=actual[metric]
        else:
            assert out["lanes"][lane]["status"]=="UNVISITED" and all(v==0 for v in declared.values())
            assert isinstance(out["lanes"][lane]["reason"],str)
    assert out["counters"]==expected_counter
    within(expected_counter,{x:JOB[x] for x in expected_counter})
    absences=[lane for lane in LANES if lane not in completed]
    result={"case":case,"original_digests":bindings,"seal_sha256":seal_identity["sha256"],"status":"SEALED",
            "raw_bytes":raw_total,"event_rows":nrows,"ordered_counts":expected_counter,
            "lane_scopes":completed,"unvisited_lanes":absences,"sample_receipts":samples,
            "certificates_checked":len(totals),"original_differences_checked":sum(totals),
            "worker_native":observed,"worker_booked":booked,"controller":controller}
    return result,endpoint


def compare_endpoint_keys(first,second):
    summary={}
    for lane in ("1","2"):
        for direction,(origin,target) in zip(("q_to_2q","2q_to_q"),((first,second),(second,first)),strict=True):
            stats=Counter()
            examples={}
            for (current,ident),(mate,admitted,offset) in origin.items():
                if current!=lane:
                    continue
                stats["retained_endpoint_keys"]+=1
                if mate is None:
                    stats["transport_key_fails_range_or_distinctness"]+=1
                    continue
                other=target.get((lane,mate))
                if other is None:
                    stats["no_matched_retained_key"]+=1
                    examples.setdefault("no_matched_retained_key",dict(key_sha256=ident.hex(),raw_offset=offset,
                                                                       transported_sha256=mate.hex()))
                    continue
                stats["matched_retained_key"]+=1
                if other[0]==ident:
                    stats["matched_and_inverse_key_exact"]+=1
                if admitted!=other[1]:
                    stats["supplier_status_changes"]+=1
                    examples.setdefault("supplier_status_changes",dict(key_sha256=ident.hex(),raw_offset=offset,
                                                                        transported_sha256=mate.hex(),
                                                                        target_raw_offset=other[2],
                                                                        suffix_status=[admitted,other[1]]))
            summary[f"{lane}/{direction}"]={"counts":dict(stats),"first_examples":examples}
    return summary


def main(group_id, receipt_path, expected_freeze, expected_release):
    assert not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert group_id.startswith("d387-") and all(c.isalnum() or c=="-" for c in group_id)
    assert not receipt_path.exists() and receipt_path.resolve().parent==SCRATCH
    group=(ROOT/"runs"/group_id).resolve()
    assert group.is_dir() and group.is_relative_to(ROOT/"runs")
    assert shutil.disk_usage(ROOT).free>=24*GIB
    native=Native()
    before=native.sample()
    inputs=InputAccount()
    roster,roster_identity=inputs.json(DOC/"FROZEN_ROSTER.json")
    assert roster_identity=={"bytes":18700,"sha256":ROSTER_SHA} and set(roster)==set(CASES)
    freeze,fid=inputs.json(DOC/"SOURCE_FREEZE.json")
    release,rid=inputs.json(DOC/"RELEASE.json")
    assert (fid["sha256"],rid["sha256"])==(expected_freeze,expected_release)
    assert freeze["group"]==release["group"]==group_id
    assert freeze["limits"]["job"]==JOB and freeze["limits"]["attempt"]==ATTEMPT
    assert freeze["limits"]["lane"]=={"attempts":1,**ATTEMPT}
    assert freeze["environment"]["sources"][(DOC/"FROZEN_ROSTER.json").relative_to(ROOT).as_posix()]==ROSTER_SHA
    assert release["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED" and release["cases"]==CASES and release["envelope"]=="I"
    assert set(release["files"])==GATES and release["files"]["SOURCE_FREEZE.json"]==expected_freeze
    for name,sha in release["files"].items():
        if name!="SOURCE_FREEZE.json":
            assert sha256(inputs.bytes(DOC/name)).hexdigest()==sha,name

    journal_bytes=inputs.bytes(group/"JOURNAL.jsonl")
    assert journal_bytes.endswith(b"\n")
    journal=[json.loads(line) for line in journal_bytes.splitlines()]
    assert 0<len(journal)<=2*len(CASES)
    cases={}
    contrasts={}
    first_q_endpoint=None
    unsealed=None
    for i in range(0,len(journal),2):
        case_id=CASES[i//2]
        assert journal[i]==dict(event="book",case=case_id,freeze=expected_freeze,release=expected_release)
        if i+1==len(journal):
            unsealed=dict(event="missing_close_book",case=case_id)
            break
        close=journal[i+1]
        assert close["case"]==case_id
        if close["event"]=="unsealed":
            assert i+2==len(journal)
            unsealed=close
            break
        case_root=(group/case_id).resolve()
        assert close["event"]=="sealed" and case_root.is_relative_to(group)
        for name in (*FILES,"SEAL.json"):
            assert (case_root/name).resolve().is_relative_to(case_root)
        case_report,endpoint=audit_job(case_id,roster[case_id],case_root,close,inputs)
        cases[case_id]=case_report
        if i%4==0:
            first_q_endpoint=endpoint
        else:
            contrasts[case_id[0]]=compare_endpoint_keys(first_q_endpoint,endpoint)
            first_q_endpoint=None
    unvisited=[name for name in CASES if name not in cases and (unsealed is None or name!=unsealed["case"])]
    dispositions=Counter()
    counts=Counter()
    totals=Counter()
    for row in cases.values():
        dispositions.update(x["status"] for x in row["lane_scopes"].values())
        dispositions["UNVISITED"]+=len(row["unvisited_lanes"])
        totals.update(row["ordered_counts"])
        for k in ("raw_bytes","certificates_checked","original_differences_checked","event_rows"):
            counts[k]+=row[k]
    assert totals["attempts"]<=36 and totals["events"]<=300_000_000 and totals["ops"]<=48_000_000_000
    assert totals["states"]<=72_000_000 and counts["raw_bytes"]<=12*RAW_PER_JOB
    result={"status":"PASS_RETAINED_SCOPE" if unsealed is None else "UNSEALED_PREFIX_ONLY",
            "scope":"Actual frozen originals and literal retained receipts only. Recorded traversal counts are not independent exhaustion. Path is the sole registered supplier.",
            "release":expected_release,"freeze":expected_freeze,"roster":roster_identity,
            "ordered_journal_sha256":sha256(journal_bytes).hexdigest(),
            "source_sha256":sha256(inputs.bytes(Path(__file__))).hexdigest(),
            "reviewed_cases":cases,"local_retained_endpoint_key_transport":contrasts,
            "endpoint_note":"Comparison of analytically transported retained keys only. A missing mate is not an exclusion, and suffix statuses are recorded separately.",
            "unsealed":unsealed,"unvisited":unvisited,"dispositions":dict(dispositions),"totals":dict(totals|Counter()),
            "aggregate_receipts":dict(counts),"logical_inputs":inputs.logical,
            "native_before":before,"native_before_output":native.sample()}
    raw=json.dumps(result,sort_keys=True,indent=2).encode("utf-8")+b"\n"
    assert len(raw)<=OUTPUT_LIMIT
    with receipt_path.open("xb") as stream:
        assert stream.write(raw)==len(raw)
    print(json.dumps({"receipt":str(receipt_path),"receipt_bytes":len(raw),"receipt_sha256":sha256(raw).hexdigest(),
                      "source_sha256":result["source_sha256"],"dispositions":result["dispositions"],"totals":result["totals"],
                      "aggregate_receipts":result["aggregate_receipts"],"logical_inputs":inputs.logical,
                      "native_before":before,"native_after_output":native.sample()},sort_keys=True))


if __name__=="__main__":
    assert len(sys.argv)==5
    main(sys.argv[1],Path(sys.argv[2]),sys.argv[3],sys.argv[4])
