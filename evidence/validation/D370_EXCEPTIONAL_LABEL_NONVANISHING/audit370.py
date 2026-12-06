"""Independent readback of the retained D370 rows; no frame or DFS generation."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(HERE.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR"))]
from support366 import Native
from lcl.verify import verify_graph, verify_certificate
from collections import Counter, defaultdict
from hashlib import sha256
from math import prod
import json


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(blob):
    return sha256(blob).hexdigest()


def parity(labels, differences, q, h):
    a = sum(x % 2 for x in labels)
    b = sum(x % 2 for x in differences)
    odd = sum(n for u, n in q.items() if h[u] % 2)
    even = sum(q.values()) - odd
    k = b + a - odd
    lo, hi = max(0, a - odd), min(a, even)
    return a, b, even, odd, k, lo, hi, not (k % 2) and 2 * lo <= k <= 2 * hi


def recorded_parity(doc, observed, label):
    names = ("a", "b", "q0", "q1", "twice_t", "lower", "upper", "passes") if "passes" in doc else (
        "a", "b", "q0", "q1", "numerator", "low", "high", "pass")
    require(tuple(doc[k] for k in names) == observed, (label, "parity table"))
    require(doc["t"] == (None if observed[4] % 2 else observed[4] // 2), (label, "t"))


def scalar(row, goal, label):
    h, R, q = row["h"], row["R"], row["quota"]
    z = row["z"]
    I = [x for x in R if x != z]
    require(not I or I == list(range(I[0], I[0] + len(I))), (label, "consecutive"))
    known = []
    totals = set()
    for host in ([None] if z is None else [u for u in q if q[u]]):
        r = dict(q)
        diff = None if host is None else abs(z - h[host])
        if host is not None:
            r[host] -= 1
        left = [u for u in r if I and h[u] < I[0]]
        c = sum(r[u] for u in left)
        v = len(I) - c
        lower = sum(r[u] * h[u] for u in left)
        upper = sum(r[u] * h[u] for u in r if u not in left)
        fixed = row["core_total"] + (diff or 0) - sum(I) - lower + upper
        lo, hi = fixed + 2 * sum(I[:c]), fixed + 2 * sum(I[len(I)-c:])
        totals.update(range(lo, hi+1, 2))
        known.append({"host":host,"difference":diff,"c":c,"v":v,"L":lower,"U":upper,
                      "low":lo,"high":hi,"step":2})
    sc = row["scalar"]
    require(sorted(sc["progressions"],key=lambda x:str(x["host"])) ==
            sorted(known,key=lambda x:str(x["host"])), (label, "scalar progressions"))
    nearest = min(totals, key=lambda n:(abs(n-goal),n))
    require((sc["exact"],sc["nearest"],sc["deficit"],sc["min_total"],sc["max_total"],sc["K"],sc["I"]) ==
            (goal in totals,nearest,goal-nearest,min(totals),max(totals),goal,I), (label, "scalar scope"))
    parities = {i % 2 for i in totals}
    require(parities == {sc["parity"]} and sc["residue"] == (goal-sc["parity"])%2, (label, "scalar residue"))
    canonical = None
    if z is None and goal in totals:
        c = known[0]["c"]
        target_excess = (goal-known[0]["low"])//2
        a,b = divmod(target_excess,c) if c else (0,0)
        canonical = [I[i]+a+(i>=c-b) for i in range(c)]
    require(sc["canonical_lower"] == canonical, (label,"canonical geometry subset"))


def audit_screens(row,label):
    h, R, D, q = (row[k] for k in ("h","R","D","quota"))
    z = row["z"]
    checks = row["screens"]
    hosts = [u for u in q if q[u]]
    triples = {(x,abs(x-h[u]),u) for x in R for u in hosts if abs(x-h[u]) in D}
    sets = {tuple(x) for x in checks["triples"]}
    require(sets == triples and len(sets) == len(checks["triples"]), (label,"actual arcs"))
    by_r = {x:{(d,u) for i,d,u in triples if i==x} for x in R}
    by_d = {d:{(x,u) for x,j,u in triples if j==d} for d in D}
    unsupported = checks["unsupported"]
    require(unsupported == {"labels":[x for x in R if not by_r[x]],
                            "differences":[d for d in D if not by_d[d]]}, (label,"unsupported inventory"))
    cap = {}
    for u in hosts:
        rows = {x for x,d,v in triples if u==v}
        diffs = {d for x,d,v in triples if u==v}
        forced_r = sum({v for d,v in by_r[x]}=={u} for x in R)
        forced_d = sum({v for x,v in by_d[d]}=={u} for d in D)
        low, high = max(forced_r,forced_d),min(len(rows),len(diffs))
        cap[u]={"quota":q[u],"labels":len(rows),"differences":len(diffs),
                "mandatory_labels":forced_r,"mandatory_differences":forced_d,
                "low":low,"high":high,"pass":low<=q[u]<=high}
    require(checks["capacity"] == cap,(label,"host bounds"))
    observed = parity(R,D,q,h)
    recorded_parity(checks["parity"],observed,label)
    matching = checks["matching"]
    pairs = matching["matching"]
    require(all(any((x,d,u) in triples for u in hosts) for x,d in pairs) and
            len({x for x,d in pairs}) == len({d for x,d in pairs}) == len(pairs),
            (label,"matching"))
    hall = False
    if matching["pass"]:
        require(len(pairs)==len(R) and not matching["rows"] and not matching["neighbors"],(label,"perfect matching"))
    else:
        rows, cols = set(matching["rows"]),set(matching["neighbors"])
        require(rows <= set(R) and cols == {d for x,d,u in triples if x in rows} and
                len(rows)>len(cols),(label,"Hall witness"))
        hall = True
    require(checks["pass"]==(observed[-1] and matching["pass"] and
            not any(unsupported.values()) and all(c["pass"] for c in cap.values())),
            (label,"conjunction of screens"))
    rows = checks["conditioned"]
    require({c["host"] for c in rows} == (set(hosts) if z is not None else set()) and
            len(rows)==(len(hosts) if z is not None else 0), (label,"geometry conditioned host set"))
    for c in rows:
        u = c["host"]
        diff = abs(z-h[u])
        require(c["difference"]==diff and c["eligible"]==(diff in D),(label,"geometry exceptional difference",u))
        if c["eligible"]:
            q1 = dict(q)
            q1[u] -= 1
            r1, d1 = [x for x in R if x!=z],[d for d in D if d!=diff]
            require(c["quota"]==q1 and c["R"]==r1 and c["D"]==d1,(label,"geometry host debit",u))
            recorded_parity(c["parity"],parity(r1,d1,q1,h),(label,u))
    return hall


def check_frame(row, fixture, recipes, sources, goal):
    h, q = row["h"],row["quota"]
    label = (fixture["case"],row["id"])
    s,N,edges = fixture["s"],fixture["N"],fixture["core_edges"]
    m = s+N
    require(set(h)==set(fixture["core"]) and all(type(x) is int and 0<=x<=m for x in h.values()) and
            len(set(h.values()))==len(h),(label,"named coordinates"))
    require(q=={u:len(xs) for u,xs in fixture["pendants"].items()},(label,"physical inventory"))
    w = [abs(h[u]-h[v]) for u,v in edges]
    require(w==row["weights"] and sum(w)==row["core_total"] and
            row["admissible"]==(len(set(w))==len(edges)),(label,"actual core differences"))
    require(row["R"]==sorted(set(range(m+1))-set(h.values())) and
            row["D"]==sorted(set(range(1,m+1))-set(w)),(label,"residual inventories"))
    p = row["provenance"]
    require(p and all(row[k]==p[0][k] for k in ("primary","secondary","recipe","recipe_ordinal","z")),
            (label,"first recipe ownership"))
    order = []
    for src in p:
        r,zcut,i = (src[k] for k in ("primary","secondary","recipe_ordinal"))
        require(i in recipes and 0<=r<=s+1 and (zcut is None or 0<=zcut<=s+1 and zcut!=r), (label,"legal cuts"))
        lane = "G0" if zcut is None else "G1" if abs(r-zcut)==1 else "G2"
        order.append((i,r,-1 if zcut is None else zcut))
        require(lane==row["lane"] and src["recipe"]==recipes[i]["name"] and
                (i,r,zcut) not in sources,(label,"retained lane and unique provenance"))
        sources.add((i,r,zcut))
        g = recipes[i]["g"]
        restored = {u:a + (N if zcut is None else N-1)*(r<=a) +
                    (zcut is not None and zcut<=a) for u,a in g.items()}
        z = None if zcut is None else zcut+(N-1)*(r<zcut)
        require(restored==h and src["z"]==z==row["z"],(label,"literal insertion"))
    require(order==sorted(order),(label,"stable provenance order"))
    scalar(row,goal,label)
    if not row["admissible"]:
        require(row["screens"] is None,(label,"no spectra for repeated core weights"))
        return False
    return audit_screens(row,label)


def check_mechanism(record,row,n,label):
    R,D,h = set(row["R"]),set(row["D"]),row["h"]
    q = {u:v for u,v in row["quota"].items() if v}
    status = record["status"]
    for x,d,u in record["forced"]:
        t = {(a,abs(a-h[b]),b) for a in R for b in q if abs(a-h[b]) in D}
        require((x,d,u) in t and
                (sum(a==x for a,_,_ in t)==1 or sum(b==d for _,b,_ in t)==1),
                (label,"literal forced triple",x,d,u))
        R.remove(x)
        D.remove(d)
        q[u]-=1
        if not q[u]:
            del q[u]
    if status=="FORCED_WORD":
        require(n==1 and not (R or D or q or record["components"]),(label,"forced completion"))
    if status=="FORCING_CONTRADICTION":
        require(n==0 and not record["components"],(label,"forcing contradiction"))
        fail=record["failure"]
        choices={(x,abs(x-h[u]),u) for x in R for u in q if abs(x-h[u]) in D}
        if "unsupported" in fail:
            pool = R if fail["unsupported"]=="labels" else D
            have = {t[0 if fail["unsupported"]=="labels" else 1] for t in choices}
            require(set(fail["values"])==pool-have and bool(pool-have),(label,"forced unsupported"))
        else:
            for u,(capacity,rows,columns) in fail["remaining_host_capacities"].items():
                require((capacity,rows,columns)==(q[u],len({x for x,d,v in choices if v==u}),
                         len({d for x,d,v in choices if v==u})) and capacity>min(rows,columns),
                         (label,"forced infeasible remaining capacity",u))
    if record["components"]:
        require([sorted(v for c in record["components"] for v in c[k]) for k in
                 ("labels","differences","hosts")]==[sorted(R),sorted(D),sorted(q)],(label,"component partition"))
        choices={(x,abs(x-h[u]),u) for x in R for u in q if abs(x-h[u]) in D}
        for x,d,u in choices:
            c = next(c for c in record["components"] if x in c["labels"])
            require(d in c["differences"] and u in c["hosts"],(label,"component coupling"))
        for c in record["components"]:
            A,B = c["labels"],c["differences"]
            require(c["quota"]=={u:q[u] for u in c["hosts"]},(label,"component quota"))
            slots = sorted(h[u] for u in c["hosts"] for _ in range(q[u]))
            info = c["status"]
            if len(A)!=len(B) or len(A)!=len(slots):
                require(info=="UNBALANCED_COMPONENT" and n==0,(label,"component balance"))
                continue
            lo=2*sum(x*y for x,y in zip(A,reversed(slots),strict=True))
            hi=2*sum(x*y for x,y in zip(A,slots,strict=True))
            target=sum(x*x for x in A)+sum(s*s for s in slots)-sum(d*d for d in B)
            require((c["twice_required"],c["twice_minimum"],c["twice_maximum"])==(target,lo,hi),
                    (label,"moment"))
            if target%2 or not lo<=target<=hi:
                require(info=="IMPOSSIBLE_MOMENT" and n==0,(label,"impossible component moment"))
            elif lo<target<hi:
                require(info=="INTERIOR_MOMENT",(label,"interior"))
            else:
                coords=list(reversed(slots)) if target==lo else slots
                word=c["extremal_host_word"]
                actual = [abs(x-h[word[str(x)]]) for x in A]
                require([h[word[str(x)]] for x in A]==coords and
                        actual==c["extremal_weights"] and
                        info==("EXTREMAL_EXACT" if sorted(actual)==B else "EXTREMAL_WRONG_WEIGHTS"),
                        (label,"literal extremum"))
        if n:
            require(prod(c["count_from_full_pool_projections"] for c in record["components"])==n,
                    (label,"complete component product receipt"))
        else:
            require(all(c["count_from_full_pool_projections"] is None for c in record["components"]),
                    (label,"negative component counts unavailable"))


def audit_count(result, row, fixture):
    label = (fixture["case"],row["id"])
    h,R,D,z = (row[k] for k in ("h","R","D","z"))
    q = {u:n for u,n in row["quota"].items() if n}
    n=result["N_h"]
    require(type(n) is int and n>=0 and result["complete"] and
            result["A_h"]==result["parity"]==n%2 and
            result["status"]==("ZERO" if not n else "ODD" if n%2 else "POSITIVE_EVEN"),
            (label,"status and parity"))
    if z is None:
        require(not result["B_u"] and not result["conditioned"] and
                result["canonical_subset"]==row["scalar"]["canonical_lower"] and
                0<=result["canonical_count"]<=n,(label,"canonical filter"))
    else:
        require(result["canonical_count"] is None and result["canonical_subset"] is None and
                set(result["B_u"])==set(result["conditioned"])==set(q) and
                sum(result["B_u"].values())==n,(label,"conditional count ledger"))
        for u,sub in result["conditioned"].items():
            diff=abs(z-h[u])
            debited=dict(q)
            debited[u]-=1
            r1,d1=[x for x in R if x!=z],[d for d in D if d!=diff]
            require(sub["debited_quota"]==debited,
                    (label,"named host debit",u))
            require(sub["d_z"]==diff and sub["eligible"]==(diff in D) and sub["residual_R"]==r1,
                    (label,"exceptional ledger",u))
            if diff in D:
                require(sub["residual_D"]==d1,(label,"conditional palette",u))
                recorded_parity(sub["parity"],parity(r1,d1,debited,h),(label,u))
            else:
                require(sub["residual_D"] is None and sub["parity"] is None,(label,"ineligible result",u))
            v=result["B_u"][u]
            require(type(v) is int and v>=0 and (not v or sub["eligible"] and sub["parity"]["passes"]),
                    (label,"exceptional host impossible positive",u))
    require(1<=result["prefixes"]<=110000 and 0<=result["options"]<=880000,
            (label,"frame counter limit"))
    w=result["witnesses"]
    require((w["first"] is not None)==bool(n) and
            (w["canonical"] is not None)==bool(result["canonical_count"]) and
            set(w["by_exceptional_host"])=={u for u,v in result["B_u"].items() if v},
            (label,"representatives required"))
    checks=[]
    for typ, item in [("first",w["first"]),("canonical",w["canonical"]),*w["by_exceptional_host"].items()]:
        if item is None:
            continue
        labels=item["labels"]
        require(all(labels[u]==h[u] for u in h),(label,"retained witness h",typ))
        pools={u:sorted(labels[v] for v in fixture["pendants"][u]) for u in q}
        require(pools==item["pools"] and sorted(x for pool in pools.values() for x in pool)==R,
                (label,"literal pools",typ))
        if typ=="canonical":
            require(sorted(x for u in pools if h[u]<R[0] for x in pools[u])==result["canonical_subset"],
                    (label,"canonical witness"))
        elif typ!="first":
            require(z in pools[typ],(label,"exceptional witness",typ))
        verified=verify_certificate(fixture["graph"],labels,fixture["graph_digest"])
        require(verified["valid"] and verified==item["checker"],(label,"unchanged checker",typ))
        checks.append(typ)
    check_mechanism(result["mechanisms"],row,n,label)
    return checks


def panel_expected(frames, lane, order, excludes, need_screen):
    queues={i:[] for i in order}
    for row in frames.values():
        if row["id"] in excludes or row["lane"]!=lane or not row["admissible"] or not row["scalar"]["exact"]:
            continue
        if need_screen and not row["screens"]["pass"]:
            continue
        queues[row["recipe_ordinal"]].append(row)
    for q in queues.values():
        q.sort(key=lambda f:(f["primary"],-1 if f["secondary"] is None else f["secondary"]))
    return [queue[depth]["id"] for depth in range(max(map(len,queues.values()),default=0))
            for queue in queues.values() if depth<len(queue)][:6]


def main():
    native=Native()
    started=native.sample()
    total_bytes=0
    def fetch(p):
        nonlocal total_bytes
        raw=p.read_bytes()
        total_bytes+=len(raw)
        return raw
    roster=json.loads(fetch(HERE/"FROZEN_ROSTER.json"))
    freeze_bytes=fetch(HERE/"SOURCE_FREEZE.json")
    release_bytes=fetch(HERE/"RELEASE.json")
    freeze=json.loads(freeze_bytes)
    release=json.loads(release_bytes)
    for path,expected in release["files"].items():
        require(digest(fetch(HERE/path))==expected,("release",path))
    for path,expected in freeze["sources"].items():
        require(digest(fetch(ROOT/path))==expected,("frozen source",path))
    root=ROOT/"runs"/"d370-initial-v1"
    raw_controller=fetch(root/"CONTROLLER.jsonl")
    ledger=[json.loads(s) for s in raw_controller.decode("utf-8-sig").splitlines()]
    require(len(ledger)==2*len(roster["entries"]),"complete controller ledger")
    report={}
    charges=Counter()
    native_sums=Counter()
    for i,fixture in enumerate(roster["entries"]):
        case=fixture["case"]
        booked,sealed=ledger[2*i:2*i+2]
        require(booked["event"]=="booked" and booked["case"]==case and booked["release"]==digest(release_bytes)
                and booked["envelope"]=="INITIAL" and sealed["event"]=="sealed" and sealed["case"]==case,
                (case,"serial booking"))
        checked=verify_graph(fixture["graph"])
        require(checked["valid"] and checked["graph_digest"]==fixture["graph_digest"],(case,"frozen graph"))
        adjacency=Counter(u for edge in fixture["graph"]["edges"] for u in edge)
        actual_core={u for u in adjacency if adjacency[u]>1}
        require(actual_core==set(fixture["core"]) and
                [e for e in fixture["graph"]["edges"] if set(e)<=actual_core]==fixture["core_edges"] and
                {u:sorted(v for e in fixture["graph"]["edges"] if u in e for v in e if v not in actual_core)
                 for u in actual_core}==fixture["pendants"],(case,"actual class/slots"))
        local=root/case
        raw={n:fetch(local/n) for n in ("START.json","SUMMARY.json","TRACE.jsonl","SEAL.json")}
        start,summary,seal=(json.loads(raw[n+".json"]) for n in ("START","SUMMARY","SEAL"))
        trace=[json.loads(x) for x in raw["TRACE.jsonl"].splitlines()]
        require(release["cases"][i]==case and start["case"]==summary["case"]==seal["case"]==case and
                start["freeze"]==digest(freeze_bytes) and start["release"]==digest(release_bytes) and
                start["graph_digest"]==summary["graph_digest"]==fixture["graph_digest"] and
                seal["summary_sha256"]==digest(raw["SUMMARY.json"]) and seal["trace_sha256"]==digest(raw["TRACE.jsonl"]) and
                seal["raw_before_seal"]==sum(len(raw[n]) for n in raw if n!="SEAL.json") and
                summary["status"]==sealed["status"]=="PROVISIONAL" and not (sealed["excess"] or seal["observed_excess"])
                and not summary["error"] and not summary["unfinished_frame"],(case,"sealed identities"))
        require(trace[0]["kind"]=="scaffolds" and trace[0]["core"]==fixture["core"] and
                trace[0]["core_edges"]==fixture["core_edges"] and trace[0]["spine"]==fixture["graph"]["spine"],
                (case,"retained scaffold operands"))
        recipes={g["ordinal"]:g for g in trace[0]["recipes"]}
        require(all(sorted(f["g"].values())==list(range(fixture["s"]+1)) and
                    set(f["g"])==actual_core for f in recipes.values()),(case,"actual independent maps"))
        frames={}
        sources=set()
        maps=set()
        deficient=0
        m=checked["m"]
        goal=m*(m+1)//2
        k=1
        while trace[k].get("kind")=="frame":
            curr=trace[k]
            k+=1
            key=(curr["lane"],tuple(sorted(curr["h"].items())))
            require(key not in maps and curr["id"] not in frames,(case,"deduplicated geometry"))
            maps.add(key)
            deficient+=check_frame(curr,fixture,recipes,sources,goal)
            frames[curr["id"]]=curr
        nc=fixture["s"]+2
        require(len(sources)==len(recipes)*nc*nc and len(frames)==summary["counters"]["geometry"],
                (case,"closed retained geometry provenance"))
        panel,release_record=trace[k:k+2]
        require(panel["kind"]=="panels" and release_record["event"]=="spectral_release",(case,"precount freeze"))
        order=list(recipes)
        expected={}
        ordered=[]
        for lane in ("G0","G1","G2"):
            a=panel_expected(frames,lane,order,(),False)
            b=panel_expected(frames,lane,order,set(a),True)
            for tag,groups in (("A",a),("B",b)):
                ordered.extend((u,tag,lane) for u in groups)
            expected[lane]={"A":a,"B":b,"geometry_count":sum(f["lane"]==lane for f in frames.values())}
        choice=[t[0] for t in ordered]
        require(expected==panel["panels"] and summary["selected"]==release_record["frames"]==choice and
                len(trace)==k+2+2*len(choice),(case,"locked ordered panels"))
        by_outcome=Counter()
        options=prefixes=witnesses=0
        for j,(key,tag,lane) in enumerate(ordered):
            begin,end=trace[k+2+2*j:k+4+2*j]
            require(begin=={"event":"spectral_begin","id":key} and
                    end["event"]=="spectral_result" and end["id"]==key and
                    end["panel"]==tag and end["lane"]==lane,(case,"bound count row",key))
            result=end["result"]
            witnesses+=len(audit_count(result,frames[key],fixture))
            prefixes+=result["prefixes"]
            options+=result["options"]
            by_outcome[result["status"]]+=1
            require(summary["complete"][j]==dict(id=key,lane=lane,panel=tag,
                                                 N_h=result["N_h"],parity=result["parity"]),(case,"summary count",key))
        met=summary["counters"]
        require((met["prefixes"],met["options"],met["spectral"],met["raw"])==
                (prefixes,options,len(choice),len(raw["TRACE.jsonl"])) and
                all(met[x]<=freeze["counts"][x] for x in met),(case,"measured counts"))
        sample=seal["preseal_sample"]
        require(sample["peak_commit"]<=1<<30 and sample["memory_limit"]==1<<30 and
                sample["active_process_limit"]==1 and
                all(sample[a]<=freeze["limits"][a] for a in ("cpu","read","write")) and
                seal["wall_s"]<=freeze["limits"]["wall"],(case,"native science caps"))
        charged=sealed["charged"]
        accounted={"raw":sum(map(len,raw.values())),"cpu":min(1200,sample["cpu"]+.25),
                   "wall":min(1800,seal["wall_s"]+.25),"read":min(1<<30,sample["read"]+(1<<20)),
                   "write":min(1<<30,sample["write"]+(1<<20))}
        require(charged==({a:b for a,b in met.items() if a!="raw"}|accounted),(case,"charged tail handling"))
        charges.update(charged)
        require(set(charges)==set(sealed["used"]) and
                all(abs(v-sealed["used"][a])<1e-7 for a,v in charges.items()),(case,"aggregate ledger"))
        native_sums.update({"read":sample["read"],"write":sample["write"],"cpu":sample["cpu"],"wall":seal["wall_s"]})
        report[case]={"geometry_frames":len(frames),"provenance_entries":len(sources),
                      "spectral_frames":len(choice),"hall_deficiencies":deficient,"witness_receipts":witnesses,
                      "prefixes":prefixes,"host_options":options,"spectral_outcomes":dict(by_outcome),
                      "preseal_native":sample,"raw_identity":{k:digest(v) for k,v in raw.items()}}
    require(all(charges[k]<=6*({**freeze["counts"],**freeze["limits"]})[k] for k in charges),"initial aggregate")
    end=native.sample()
    doc={"status":"PASS","scope":"independent retained-only audit; no generation of gap frames or replay of spectral DFS",
         "controller_sha256":digest(raw_controller),"release_sha256":digest(release_bytes),
         "source_freeze_sha256":digest(freeze_bytes),"cases":report,"charged_initial":dict(charges),
         "native_worker_preseal_totals":dict(native_sums),"audit_observation":{"retained_bytes_read":total_bytes,
         "native_read_delta":end["read"]-started["read"],"cpu_s":end["cpu"]-started["cpu"],
         "wall_s":end["wall"]-started["wall"],"peak_commit":end["peak_commit"],
         "memory_limit":end["memory_limit"],"active_process_limit":end["active_process_limit"]}}
    raw=(json.dumps(doc,indent=2,sort_keys=True)+"\n").encode()
    with (HERE/"AUDIT.json").open("xb") as file:
        file.write(raw)
    print(len(raw),digest(raw),json.dumps(doc["audit_observation"]))


if __name__=="__main__":
    main()
