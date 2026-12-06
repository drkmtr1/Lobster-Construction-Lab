"""Independent retained-only D368 audit; no worker, solver or candidate replay."""
import base64
from collections import Counter, defaultdict
from hashlib import sha256
from math import comb
from pathlib import Path
from struct import Struct
import json
import sys
import time

D = Path(__file__).resolve().parent
ROOT = D.parents[2]
sys.path.insert(0, str(ROOT))
from lcl.verify import verify_graph, verify_certificate

CASES = ("S1", "S2", "S3", "S4", "S5", "S6", "U3")
PACKED = Struct("<HHhHBBH")


def digest(raw):
    return sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def only(rows, event):
    matching = [row for row in rows if row["event"] == event]
    assert len(matching) == 1, (event, len(matching))
    return matching[0]


def weights(labels, edges):
    assert all(type(x) is int for x in labels) and sorted(labels) == list(range(len(labels)))
    return [abs(labels[u] - labels[v]) for u, v in edges]


def ramps(ws):
    return [sum(max(0,k-w) for w in ws)-k*(k-1)//2 for k in range(len(ws)+1)]


def subset(values, edge_ids):
    return [values[j] for j in edge_ids]


def move(labels, switches):
    result = list(labels)
    used = [v for swap in switches for v in swap]
    assert len(set(used)) == len(used)
    for a,b in switches:
        result[a],result[b] = labels[b],labels[a]
    return result


def selected_transition(desc, state, swaps, edges):
    ids = desc["swaps"]
    pieces = [swaps[j]["move"] for j in ids]
    assert pieces == desc["moves"]
    start, before, prev = state["labels"], state["weights"], state["lambda"]
    end = move(start,pieces)
    actual = weights(end,edges)
    after = ramps(actual)
    assert end == desc["labels"] and sum(actual) == desc["S"]
    assert after == desc["lambda"] and sum(map(abs,after)) == desc["P"]
    assert desc["delta_s"] == sum(actual)-sum(before)
    assert desc["delta_lambda"] == [b-a for a,b in zip(prev,after,strict=True)]
    affected = [{j for j,e in enumerate(edges) if any(u in p for u in e)} for p in pieces]
    union = set.union(*affected)
    exact_rows = {j: [j,before[j],actual[j]] for j in union}
    assert len(desc["union"]) == len(union)
    assert {r[0]:r for r in desc["union"]} == exact_rows
    singles = [weights(move(start,[p]),edges) for p in pieces]
    ds = sum(sum(w)-sum(before) for w in singles)
    dl = [sum(r[k]-prev[k] for r in map(ramps,singles)) for k in range(len(prev))]
    assert ds == desc["predicted_delta_s"] and dl == desc["predicted_delta_lambda"]
    if len(pieces) == 1:
        assert desc["class"] == "S"
    elif affected[0] & affected[1]:
        assert desc["class"] == "C"
        assert bool(desc["flags"] & 256) == (ds != desc["delta_s"])
        assert bool(desc["flags"] & 512) == (dl != desc["delta_lambda"])
    elif sum(actual) != sum(before):
        assert desc["class"] == "E"
    elif any(sum(w) != sum(before) for w in singles):
        assert desc["class"] == "B"
    else:
        assert desc["class"] == "A"
        l,r = [[b-a for a,b in zip(prev,ramps(w),strict=True)] for w in singles]
        overlaps = {x*y for x,y in zip(l,r,strict=True) if x and y}
        assert desc["flags"] & 7 == (4 if any(x<0 for x in overlaps) else 2 if overlaps else 1)
        p,q = (sum(map(abs,ramps(w))) for w in singles)
        total, current = desc["P"], state["P"]
        flags = (8 if p<=current else 0)|(16 if q<=current else 0)
        flags |= (32 if total<=p<=current else 0)|(64 if total<=q<=current else 0)
        assert desc["flags"] & 248 == flags | (0 if flags & 96 else 128)


def entry_checks(rows, named_edges, record, summary):
    scope = only(rows,"entry_scope")
    ns = sorted(record["graph"]["vertices"])
    core, pendants = record["core"], record["pendants"]
    ce = record["core_edges"]
    counts = summary["counters"]
    assert (ns,core,ce,pendants)==(scope["names"],scope["core"],scope["core_edges"],scope["pendants"])
    n,N,s,K = len(ns),record["N"],len(ce),comb(len(ns),2)
    assert scope["goal"] == K
    scaffolds = dict(scope["planned_scaffolds"])
    frozen = [scaffolds[k] for k in scope["distinct_scaffolds"]]
    assert len(frozen) == len({tuple(p) for p in scaffolds.values()})
    one = [r for r in rows if r["event"]=="single"]
    twostarts = {r["frame"]:r for r in rows if r["event"]=="two_begin"}
    twodone = {r["frame"]:r for r in rows if r["event"]=="two_done"}
    assert len(one)==counts["single"]==len(frozen)*(s+2)
    assert len(twostarts)==len(twodone)==counts["twogap"]
    assert list(twostarts)==list(twodone)==list(range(counts["twogap"]))
    assert [[r["scaffold"],r["primary"]] for r in one]==[[i,r] for i in range(len(frozen)) for r in range(s+2)]
    # Check the narrow retained successful witness bind, without evaluating any missing frame.
    selected = {}
    for key, frames in (("one",one),("two",list(twodone.values()))):
        first = next((r for r in frames if r["exact"]),None)
        selected[key] = first["witness"] if first else None
        assert [r for r in frames if r["selected"]] == ([first] if first else [])
        if first is None or key != "one":
            continue
        g = dict(zip(core,frozen[first["scaffold"]],strict=True))
        r = first["primary"]
        actual = dict(zip(ns,first["witness"],strict=True))
        assert all(actual[v] == k+N*(k>=r) for v,k in g.items())
        assert sum(abs(actual[a]-actual[b]) for a,b in named_edges)==K
        assert sorted(actual.values())==list(range(n))
        assert sorted(actual[x] for u,vs in pendants.items() if g[u]<r for x in vs)==first["low_subset"]
    assert selected == summary["results"]["entry"]
    layers = defaultdict(dict)
    for e in rows:
        if e["event"] == "dp_layer":
            assert e["layer"] not in layers[e["frame"]]
            layers[e["frame"]][e["layer"]] = {tuple(p):int(bits,16) for p,bits in e["states"]}
    assert set(layers)==set(twostarts)
    assert sum(len(layer) for frame in layers.values() for layer in frame.values()) == counts["dp_states"]
    passed=ptrs=0
    for frame, close in twodone.items():
        start = twostarts[frame]
        q = start["quota"]
        hosts, free = start["hosts"],start["free"]
        assert q == [len(pendants[u]) for u in hosts] and sum(q)==N
        assert sorted(start["core_labels"]+free)==list(range(n))
        assert start["target_pendant"]==K-start["core_total"]
        b = layers[frame]
        assert set(b)==set(range(N+1)) and b[0]=={(0,)*len(q):1}
        reachable = b[N][tuple(q)]
        requested = start["target_pendant"]
        assert close["exact"] == (requested>=0 and bool(reachable>>requested&1))
        assert close["state_count"]==sum(map(len,b.values()))
        if not close["exact"]:
            assert close["witness"] is None and close["pointers"]==[]
            continue
        g = dict(zip(core,frozen[start["scaffold"]],strict=True))
        r,z,moved=(start[k] for k in ("primary","secondary","moved"))
        h=dict(zip(core,start["core_labels"],strict=True))
        assert all(h[v] == k+(N-moved)*(k>=r)+moved*(k>=z) for v,k in g.items())
        assert sum(abs(h[a]-h[b]) for a,b in ce)==start["core_total"]
        actual=dict(zip(ns,close["witness"],strict=True))
        assert sorted(actual.values())==list(range(n)) and all(actual[u]==k for u,k in h.items())
        assert sum(abs(actual[a]-actual[b]) for a,b in named_edges)==K
        assert len(close["pointers"])==N
        reconstructed=defaultdict(list)
        cap,val=q,requested
        for k,p in zip(range(N,0,-1),close["pointers"],strict=True):
            l,t,v,j,pre,last = p
            assert (l,t,v)==(k,cap,val)
            assert pre==[c-(i==j) for i,c in enumerate(t)] and min(pre)>=0
            assert last==v-abs(free[k-1]-h[hosts[j]])
            assert last>=0 and b[k-1][tuple(pre)]>>last&1
            assert b[k][tuple(t)]>>v&1
            reconstructed[hosts[j]].append(free[k-1])
            cap,val=pre,last
        assert (cap,val) == ([0]*len(q),0)
        for u in hosts:
            assert sorted(reconstructed[u]) == [actual[x] for x in pendants[u]]
        passed+=1
        ptrs+=N
    return selected,passed,ptrs


def correction_checks(rows,graph,digest_id,selected,retained,summary):
    ns=sorted(graph["vertices"])
    ix = {v:i for i,v in enumerate(ns)}
    edges=[(ix[u],ix[v]) for u,v in graph["edges"]]
    n=len(ns)
    target=comb(n,2)
    states={x["id"]:x for x in rows if x["event"]=="correction_state"}
    menus={x["id"]:x for x in rows if x["event"]=="correction_menu_complete"}
    swaps={x["id"]:x["swaps"] for x in rows if x["event"]=="correction_constituents"}
    parsed=summary["results"]["correction"]
    assert len(states)==len(menus)==len(swaps)==parsed["distinct_expansions"]==summary["counters"]["expansions"]
    assert set(states)==set(menus)==set(swaps)
    checked=certificates=0
    for i,row in states.items():
        ws=weights(row["labels"],edges)
        lam=ramps(ws)
        assert (ws,sum(ws),lam,sum(map(abs,lam)))==(row["weights"],row["S"],row["lambda"],row["P"])
        assert row["S"]==target
        for key in menus[i]["best"].values():
            selected_transition(key,row,swaps[i],edges)
            assert key["S"]==target and key["P"]<row["P"] and key in menus[i]["contrasts"] or (
                key["S"]==target and key["P"]<row["P"])
            checked+=1
        for key in menus[i]["contrasts"]:
            selected_transition(key,row,swaps[i],edges)
            assert key["S"]==target and key["P"]<row["P"]
            checked+=1
    for seed in parsed["seeds"]:
        tag=seed["seed"]
        if tag=="D366-C-57":
            assert retained is not None
            expect=retained
        else:
            expect=selected[tag]
        assert expect==states[seed["first_menu"]["id"]]["labels"]
        assert seed["first_menu"]["best"]==menus[seed["first_menu"]["id"]]["best"]
        for cls,follow in seed["successors"].items():
            best=seed["first_menu"]["best"].get(cls)
            if best is None:
                assert follow["status"]=="no_strict_first"
            elif best["P"]==0:
                assert follow["status"]=="checked_zero" and follow["first"]==best
            else:
                assert follow["status"]=="complete_second_menu" and follow["first"]==best
                assert states[follow["id"]]["labels"]==best["labels"]
                assert follow["best"]==menus[follow["id"]]["best"]
                assert follow["strict"]==bool(follow["best"])
    assert [x["seed"] for x in parsed["seeds"]]==summary["results"]["seed_tags"]
    receipt_counts=Counter()
    for z in rows:
        if z["event"]!="correction_zero":
            continue
        t=states[z["parent"]]
        assert move(t["labels"],[swaps[z["parent"]][i]["move"] for i in z["swaps"]])==z["labels"]
        actual=weights(z["labels"],edges)
        assert sorted(actual)==list(range(1,n))
        cert=verify_certificate(graph,dict(zip(ns,z["labels"],strict=True)), digest_id)
        assert cert==z["checker"] and cert["valid"]
        certificates+=1
        receipt_counts[z["parent"]]+=1

    # Parse retained compact receipts structurally and reconcile ledgers. No summary
    # or full-menu endpoint is recomputed from an unretained candidate.
    decoded=Counter()
    classes=only(rows,"correction_codec")["classes"]
    totals=defaultdict(Counter)
    for block in rows:
        if block["event"]!="correction_move_block":
            continue
        i=block["id"]
        assert block["first"]==decoded[i]
        data=base64.b64decode(block["packed"],validate=True)
        at=0
        for _ in range(block["count"]):
            l,r,t,p,disp,cls,flags=PACKED.unpack_from(data,at)
            at+=PACKED.size
            k=data[at]
            at+=1+2*k
            assert l<len(swaps[i]) and (r==65535 or r<len(swaps[i]))
            assert cls in classes.values() and disp in (0,1,2)
            assert (t!=0)==(disp==0)
            assert (cls==classes["S"])==(r==65535)
            assert (k>0)==(cls==classes["C"])
            totals[i][cls,disp]+=1
        assert at==len(data)
        decoded[i]+=block["count"]
    assert sum(decoded.values())==summary["counters"]["moves"]
    for i,menu in menus.items():
        assert decoded[i]==menu["proposals"]==comb(n,2)+3*comb(n,4)
        assert menu["zero_occurrences"]==receipt_counts[i]
        for name,a in menu["counts"].items():
            assert a==[totals[i][classes[name],j] for j in range(3)]
    return checked,certificates


def main():
    wall_start, cpu_start = time.perf_counter(), time.process_time()
    run = ROOT/"runs"/"d368-initial-v1"
    cp = run/"CONTROLLER.jsonl"
    rawctrl = cp.read_bytes()
    controller = [json.loads(line) for line in rawctrl.splitlines()]
    assert [(r["case"],r["event"]) for r in controller]==[(case,k) for case in CASES for k in ("booked","sealed")]
    freeze_raw = (D/"SOURCE_FREEZE.json").read_bytes()
    roster_raw = (D/"FROZEN_ROSTER.json").read_bytes()
    release_raw = (D/"RELEASE.json").read_bytes()
    freeze = digest(freeze_raw)
    release = digest(release_raw)
    rows = json.loads(roster_raw)["entries"]
    assert [e["case"] for e in rows]==list(CASES)
    capsule = D.with_name("D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT")/"RETAINED_SELECTION.json"
    capsule_raw=capsule.read_bytes()
    u3=json.loads(capsule_raw)["cases"]["U3"]
    results={}
    sumcharges=Counter()
    raw_read = len(rawctrl)+len(capsule_raw)+len(roster_raw)+len(release_raw)+len(freeze_raw)
    for i,record in enumerate(rows):
        case,graph=record["case"],record["graph"]
        graph_id=record["graph_digest"]
        assert verify_graph(graph)["graph_digest"]==graph_id
        assert verify_graph(graph)["valid"]
        retained=None
        if case=="U3":
            assert u3["graph"]==graph and u3["graph_digest"]==graph_id
            row=u3["retained"]["C"]["row"]
            assert row["id"]==57 and row["S"]==210 and row["P"]==3
            assert not u3["retained"]["C"]["expanded"]
            retained=row["labels"]
        path=run/case
        raws={p.name:p.read_bytes() for p in path.iterdir()}
        assert set(raws)=={"START.json","TRACE.jsonl","SUMMARY.json","SEAL.json"}
        raw_read+=sum(map(len,raws.values()))
        first,summary,seal = [json.loads(raws[k+".json"]) for k in ("START","SUMMARY","SEAL")]
        assert first["graph_digest"]==summary["graph_digest"]==graph_id
        assert first["case"]==summary["case"]==seal["case"]==case
        assert first["scope"]=="INITIAL" and first["release"]==release and first["source_freeze"]==freeze
        assert summary["status"]=="PROVISIONAL" and summary["error"] is None and not seal["observed_excess"]
        assert digest(raws["SUMMARY.json"])==seal["summary_sha256"]
        assert digest(raws["TRACE.jsonl"])==seal["trace_sha256"]
        count=summary["counters"]
        assert count["raw"]==len(raws["TRACE.jsonl"])
        assert seal["raw_before_seal"]==sum(len(v) for k,v in raws.items() if k!="SEAL.json")
        a,b=controller[2*i:2*i+2]
        assert a["envelope"]=="INITIAL" and a["release"]==release
        assert b["worker_exit"]==0 and not b["excess"] and b["status"]=="PROVISIONAL"
        assert all(count[k]==b["charged"][k] for k in count if k!="raw")
        assert b["charged"]["raw"]==sum(map(len,raws.values()))
        pre=seal["preseal_sample"]
        assert pre["active_process_limit"]==1 and pre["memory_limit"]==1<<30
        assert pre["peak_commit"]<=1<<30
        assert b["charged"]["read"]==pre["read"]+2**20 and b["charged"]["write"]==pre["write"]+2**20
        assert abs(b["charged"]["cpu"]-(pre["cpu"]+0.25))<1e-10
        assert abs(b["charged"]["wall"]-(seal["wall_s"]+0.25))<1e-10
        sumcharges.update(b["charged"])
        assert all(abs(sumcharges[k]-v)<1e-9 for k,v in b["used"].items())
        tr=[json.loads(line) for line in raws["TRACE.jsonl"].splitlines()]
        selected,passed,ptrs=entry_checks(tr,graph["edges"],record,summary)
        transitions,zeros=correction_checks(tr,graph,graph_id,selected,retained,summary)
        results[case]={"graph_digest":graph_id,"trace_sha256":seal["trace_sha256"],"members_sha256":{k:digest(v) for k,v in raws.items()},"selected_one":selected["one"] is not None,"selected_two":selected["two"] is not None,"two_gap_witnesses":passed,"dp_pointers":ptrs,"named_transitions":transitions,"zero_occurrences":zeros,"menu_headers":count["moves"],"expanded_states":count["expansions"]}
    report={"scope":"retained-only independent audit; no search, unseen candidate reevaluation, DP recurrence replay or scientific promotion",
            "status":"PASS","roster_sha256":digest(roster_raw),"freeze_sha256":freeze,"release_sha256":release,
            "D367_capsule_sha256":digest(capsule_raw),"controller_sha256":digest(rawctrl),
            "cases":results,"observed_charged_totals":dict(sumcharges),
            "audit_observation":{"retained_bytes_read":raw_read,"wall_s":time.perf_counter()-wall_start,"cpu_s":time.process_time()-cpu_start,"process_count":1}}
    with (D/"AUDIT.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(report,f,sort_keys=True,indent=2)
        f.write("\n")
    print("Retained audit PASS",len(results),sum(v["zero_occurrences"] for v in results.values()))


if __name__=="__main__":
    main()
