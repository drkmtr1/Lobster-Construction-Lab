"""Independent retained-only D372 audit. No gap/menu generation or coefficient traversal."""
from collections import Counter
from hashlib import sha256
from math import comb, isclose
from pathlib import Path
import json
import shutil
import sys

ROOT = Path.cwd()
D = ROOT / "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY"
RUN = ROOT / "runs/d372-initial-v1"
SUPPORT = D.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
sys.path[:0] = [str(ROOT), str(SUPPORT)]
from lcl.verify import verify_certificate, verify_graph
from support366 import Native

MIB = 1 << 20
CAPS = dict(geometry=16000, transfer=320000, ops=200000000, counted=24, prefixes=2700000,
            options=22000000, raw=128*MIB, cpu=600, wall=900, read=256*MIB, write=256*MIB)
CLOSURE = dict(cpu=.75, wall=.75, read=2*MIB, write=2*MIB)
ORIGINALS = {
    "C1-A":"f45c886c56a8739ee76c50b75cecdda25aee3b7a999a565f97eb5eaf70d91473",
    "C1-B":"8bdbcb0312497fab93caa7c49a3d6f4273fda7a71210ed8a7077e2564661dc83",
    "C2-A":"5fecee8e3145a286d071c1c754fffb407f6c42f43d50d73349ca234971de440b",
    "C2-B":"dc225209e72168c50205e450bfddb7827e7b20ad53a4150e0339c820e1b0d0fa",
    "C3-A":"dde5df31c56a2a23ce9da1e59dd6e1c9b33e69030481828d69d5f1e4251ba044",
    "C3-B":"111df5b7acc40436afb6e80939faa905a764d8bafdbb8f6fafdfb610b7d6522c",
}


def need(v, detail):
    if not v:
        raise ValueError(detail)


def key(raw):
    return raw[0], tuple(raw[1])


def triples(raw):
    out = set(map(tuple, raw))
    need(len(out)==len(raw), "duplicated literal triple")
    return out


def closure(edges, x):
    pending = [x]
    seen = {x}
    while pending:
        for y in edges[pending.pop()] - seen:
            pending.append(y)
            seen.add(y)
    return seen


def match_components(T, R, Df, match, recorded):
    cells = {(x,d) for x,d,_ in T}
    owner = {d:x for x,d in match}
    need(len(match)==len(R) and set(owner)==Df and set(owner.values())==R and
         all(tuple(md) in cells for md in match), "invalid projected perfect matching")
    arcs = {x:{owner[d] for y,d in cells if y==x} for x in R}
    reach = {x:closure(arcs,x) for x in R}
    same = lambda x,y: y in reach[x] and x in reach[y]
    actual = {frozenset(y for y in R if same(x,y)) for x in R}
    need(len(recorded)==len(actual) and {frozenset(part) for part in recorded}==actual,
         "invalid contracted matching SCC receipt")
    return {t for t in T if not same(t[0],owner[t[1]])}


def check_factors(T, R, Df, Q, factors):
    rows, cols = set(), set()
    for factor in factors:
        aa,bb = map(triples, factor["options"])
        xs, ds = {x for x,_,_ in aa}, {d for _,d,_ in aa}
        need(len(aa)==len(bb)==len(xs)==len(ds) and {x for x,_,_ in bb}==xs and {d for _,d,_ in bb}==ds
             and not rows & xs and not cols & ds and not aa & bb and
             {t for t in T if t[0] in xs or t[1] in ds} == aa | bb,
             "invalid literal binary choices or components")
        # A single connected alternating cycle including a pair of parallel host options.
        adj = {x:{y for y,dy,_ in aa|bb for z,dz,_ in aa|bb if z==x and dz==dy} for x in xs}
        need(closure(adj, min(xs))==xs, "disconnected binary factor")
        rows |= xs
        cols |= ds
        la = [sum(u==v for _,_,u in aa) for v in range(len(Q))]
        lb = [sum(u==v for _,_,u in bb) for v in range(len(Q))]
        need(factor["loads"]==[la,lb] and factor["switch"]==[b-a for a,b in zip(la,lb)],
             "binary host loads or switch")
    need(rows==R and cols==Df, "binary factor inventories")


def audit_frame(row, header, record):
    h = row["h"]
    i, g = key(row["key"])
    ranks = header["maps"][i][0]
    need(h==[r+sum(g[:r+1]) for r in ranks], "retained core geometry not implied by rank and gaps")
    hosts = header["hosts"]
    H = dict(zip(hosts,h,strict=True))
    p = record["physical"]
    m = len(p["edges"])
    old = [abs(H[a]-H[b]) for a,b in p["core_edges"]]
    need(len(set(h))==len(hosts) and row["core_weights"]==old and len(set(old))==len(old),
         "selected core labels or spectrum inadmissible")
    R, Df = set(range(m+1))-set(h), set(range(1,m+1))-set(old)
    need(row["R"]==sorted(R) and row["D"]==sorted(Df), "retained initial alphabets")
    Q = [p["quotas"][u] for u in hosts]
    T = {(x,abs(x-h[u]),u) for x in R for u,n in enumerate(Q) if n and abs(x-h[u]) in Df}
    need(triples(row["raw"])==T, "retained eligible named triples")
    red = row["reduction"]
    forced = []
    for kind, *event in red["history"]:
        if kind=="forced":
            axis, value, t, drop = event
            t = tuple(t)
            dim = ("row","column").index(axis)
            need({v for v in T if v[dim]==value}=={t}, "nonforcing singleton")
            x,d,u = t
            need(Q[u]>0, "spent forced host")
            R.remove(x)
            Df.remove(d)
            Q[u] -= 1
            remove = {v for v in T if v[0]==x or v[1]==d or Q[v[2]]==0}
            forced.append(list(t))
        elif kind=="saturated":
            axis,u,values,drop = event
            dim = ("row","column").index(axis)
            owned = {v[dim] for v in T if v[2]==u}
            need(Q[u]>0 and Q[u]==len(owned) and values==sorted(owned), "unproved saturation")
            remove = {v for v in T if v[dim] in owned and v[2]!=u}
        elif kind=="unsupported-scc":
            matching,components,drop = event
            remove = match_components(T,R,Df,matching,components)
        else:
            raise ValueError(f"unknown reduction receipt {kind}")
        need(bool(remove) and triples(drop)==remove, "incorrect removed-triple inventory")
        T -= remove
    need(len(R)==len(Df)==sum(Q) and red["labels"]==sorted(R) and red["differences"]==sorted(Df)
         and red["quotas"]==Q and red["active_hosts"]==sum(n>0 for n in Q)
         and red["forced"]==forced and triples(red["triples"])==T, "final reduced inventories")
    dr = [sum(t[0]==x for t in T) for x in sorted(R)]
    dc = [sum(t[1]==d for t in T) for d in sorted(Df)]
    need(dr==red["degrees"] and dc==red["column_degrees"], "final physical degrees")
    if red["contradiction"]:
        reason = red["contradiction"]
        if reason[0]=="hall":
            xs,ds = map(set,reason[1:])
            need(xs<=R and ds=={d for x,d,_ in T if x in xs} and len(ds)<len(xs), "Hall receipt")
        return
    need(not R or min(dr+dc)>=2, "unapplied singleton or missing support")
    if R:
        C = red["projection"]
        need(not match_components(T,R,Df,C["matching"],C["scc"]), "not a projected support fixed point")
    for u,n in enumerate(Q):
        for dim in (0,1):
            cells = {t[dim] for t in T if t[2]==u}
            need(len(cells)>=n and (len(cells)!=n or not any(t[dim] in cells and t[2]!=u for t in T)),
                 "not a quota-bounds fixed point")
    need(red["binary"] == (bool(R) and max(dr)<=2), "binary versus nonbinary misclassification")
    if red["binary"]:
        check_factors(T,R,Df,Q,red["factors"])
    else:
        need(not red["factors"], "unexpected binary factor")


def category(row):
    red = row["reduction"]
    need(red["contradiction"] is None, "contradicted panel frame")
    return "forced" if not red["labels"] else "binary" if red["binary"] else "nonbinary"


def check_pair(a,b,cat,header,record):
    i,g = key(a["key"])
    j,z = key(b["key"])
    delta = [u-v for u,v in zip(g,z,strict=True)]
    nonzero = [x for x,t in enumerate(delta) if t]
    need(i==j and len(nonzero)==2 and nonzero[1]==nonzero[0]+1 and
         delta[nonzero[0]]==-1 and delta[nonzero[1]]==1, "not a canonical adjacent-unit transfer")
    # Right-to-left record ordering: right has one more at gap j and one less at j+1.
    rank = nonzero[0]
    moving = header["maps"][i][0].index(rank)
    step = [x-y for x,y in zip(a["h"],b["h"],strict=True)]
    need(step==[-int(u==moving) for u in range(len(step))], "more than one moved core label")
    x = b["h"][moving]
    need(set(a["R"]) == (set(b["R"])-{x-1})|{x}, "adjacent reserve-label exchange")
    name = header["hosts"][moving]
    need(all((u==name or v==name or a["core_weights"][n]==b["core_weights"][n])
             for n,(u,v) in enumerate(record["physical"]["core_edges"])), "moved nonincident core edge")
    ca,cb = category(a),category(b)
    ra,rb = a["reduction"],b["reduction"]
    need(min(ra["active_hosts"],rb["active_hosts"])>=3, "paired endpoint has fewer than three hosts")
    if cat=="A":
        need({ca,cb}=={"binary","nonbinary"},"invalid contrast A")
    elif cat=="B":
        zero = lambda r:any(not any(f["switch"]) for f in r["factors"])
        need(ca==cb=="binary" and zero(ra)!=zero(rb),"invalid contrast B")
    elif cat=="C":
        shape = lambda r: sorted(map(len,r["projection"]["scc"]))
        need(ca==cb=="nonbinary" and shape(ra)!=shape(rb),"invalid contrast C")
    else:
        raise ValueError(cat)


def check_witness(result, row, header, record, graph_digest):
    N = result["N_h"]
    need(type(N) is int and N>=0 and N%2==result["parity"], "reported count/parity mismatch")
    pred = result["binary_prediction"]
    red = row["reduction"]
    if red["binary"]:
        need(type(pred) is int and pred==N,"binary prediction disagrees with recorded raw count")
        if any(not any(f["switch"]) for f in red["factors"]):
            need(N%2==0, "zero-change cycle and odd count")
    elif not red["labels"]:
        need(pred==N==1, "forced prediction")
    else:
        need(pred is None, "unjustified nonbinary prediction")
    labels = result["named_labels"]
    if not N:
        need(labels is None and result["allocation"] is None and result["checker"] is None,
             "zero count retained an inconsistent witness")
        return 0
    graph = record["graph"]
    m = len(graph["edges"])
    H = header["hosts"]
    need(set(labels)==set(graph["vertices"]) and set(labels.values())==set(range(m+1))
         and all(type(v) is int for v in labels.values()), "literal positive label inventory")
    need([labels[u] for u in H]==row["h"], "positive changed core identity")
    pools = {x:u for u in H for x in [labels[v] for v in record["leaves"][u]]}
    need(set(pools)==set(row["R"]) and [H[result["allocation"][i]] for i in range(len(row["R"]))]==[pools[x] for x in row["R"]],
         "positive allocation did not retain actual host")
    need(sorted(abs(labels[u]-labels[v]) for u,v in graph["edges"])==list(range(1,m+1)),
         "literal positive spectrum")
    actual = verify_certificate(graph,labels,graph_digest)
    need(actual==result["checker"] and actual["valid"],"unchanged checker disagrees")
    return m


def check_recipes(header, physical):
    names = header["hosts"]
    spine = physical["spine"]
    banks, todo = {spine[0]: 0}, [spine[0]]
    adj = {u: set() for u in names}
    for u,v in physical["core_edges"]:
        adj[u].add(v)
        adj[v].add(u)
    while todo:
        u = todo.pop()
        for v in adj[u]:
            if v not in banks:
                banks[v] = 1-banks[u]
                todo.append(v)
    need(set(banks)==set(names),"failed topology parity banks")
    for ranks,recipes in header["maps"]:
        labels = dict(zip(names,ranks,strict=True))
        for recipe in recipes:
            if recipe.startswith("banks-"):
                sign = 1 if recipe=="banks-quota-up" else -1
                keys = [(banks[u],sign*physical["quotas"][u],u) for u in sorted(names,key=labels.get)]
                need(keys==sorted(keys),"retained quota-bank order")
                continue
            path = spine if recipe=="sweep-first" else spine[::-1]
            need(labels[path[0]]==0,"retained sweep false starting endpoint")
            available = set(range(1,len(names)))
            for index,u in enumerate(path):
                after = sorted(adj[u]-set(path))+path[index+1:index+2]
                for v in after:
                    low,high = min(available),max(available)
                    need((labels[u]==low-1 and labels[v]==high) or
                         (labels[u]==high+1 and labels[v]==low),"retained sweep non-extreme step")
                    available.remove(labels[v])
            need(not available,"retained sweep lost a core vertex")


def read_receipt(path):
    b = path.read_bytes()
    return json.loads(b),sha256(b).hexdigest(),len(b)


def close(a,b):
    return isclose(a,b,abs_tol=1e-9,rel_tol=1e-12)


def audit_case(record, ledger, freeze_sha, release_sha, native):
    case = record["physical"]["case"]
    physical = record["physical"]
    graph = record["graph"]
    canonical = json.dumps(physical,sort_keys=True,separators=(",",":")).encode()
    need(sha256(canonical).hexdigest()==record["digest"]==ORIGINALS[case], (case,"independent frozen original"))
    inspected = verify_graph(graph)
    gd = inspected["graph_digest"]
    need(inspected["valid"] and graph["edges"]==physical["edges"] and graph["spine"]==physical["spine"],
         (case,"original graph"))
    where = RUN / case
    summary,summary_sha,summary_n = read_receipt(where/"SUMMARY.json")
    start,start_sha,start_n = read_receipt(where/"START.json")
    seal,seal_sha,seal_n = read_receipt(where/"SEAL.json")
    need(all(x["case"]==case for x in (summary,start,seal,ledger)) and
         all(x["freeze"]==freeze_sha and x["release"]==release_sha for x in (start,seal)) and
         summary["physical_digest"]==start["digest"]==record["digest"] and
         summary["graph_digest"]==start["graph_digest"]==gd and
         seal["summary_sha256"]==summary_sha and not seal["excess"], (case,"START/SUMMARY/SEAL identity"))
    panel = summary["panel"]
    targets = [] if panel is None else list(map(key,panel["keys"]))
    need(len(targets)<=24 and targets==sorted(set(targets)), (case,"frozen targets"))
    if (where/"PANEL.json").exists():
        panel_doc,panel_sha,panel_n = read_receipt(where/"PANEL.json")
        need(panel_doc==panel, (case,"PANEL.json does not bind summary"))
    else:
        panel_sha,panel_n = None,0
        need(panel is None or summary["status"]=="INCOMPLETE", (case,"missing PANEL.json"))
    catalog = Counter()
    kept, kept_offsets, hall_sample, header, freeze_event = {}, {}, None, None, None
    seen_maps = Counter()
    starts, results = [], []
    meter_bytes = 0
    trace_sha = sha256()
    prior = None
    previous_event = None
    requested = set(targets)
    with (where/"TRACE.jsonl").open("rb") as lines:
        for raw in iter(lambda: lines.readline(65537), b""):
            need(len(raw)<=65536 and raw.endswith(b"\n"), (case,"oversized or unsealed trace row"))
            offset = meter_bytes
            meter_bytes += len(raw)
            need(meter_bytes<=CAPS["raw"], (case,"oversized retained trace"))
            trace_sha.update(raw)
            line = json.loads(raw)
            event = line["event"]
            if event=="rank-maps":
                need(previous_event is None and header is None,(case,"rank header order"))
                header = line
                names = sorted(physical["quotas"])
                k = len(names)
                gaps = k+1
                need(header["hosts"]==names and header["quota"]==[physical["quotas"][u] for u in names] and
                     header["gap_menu_size"]==gaps+7*comb(gaps,2)+21*comb(gaps,3) and
                     1<=len(header["maps"])<=4 and len({tuple(g) for g,_ in header["maps"]})==len(header["maps"]) and
                     all(sorted(g)==list(range(k)) for g,_ in header["maps"]), (case,"rank identities or menu bounds"))
                namesets = [recipe for _,recipes in header["maps"] for recipe in recipes]
                need(sorted(namesets)==sorted(("sweep-first","sweep-last","banks-quota-up","banks-quota-down")),
                     (case,"recipe provenance"))
                original_order = ("sweep-first","sweep-last","banks-quota-up","banks-quota-down")
                firsts = [original_order.index(recipes[0]) for _,recipes in header["maps"]]
                need(firsts==sorted(firsts) and all(
                    [original_order.index(r) for r in recipes]==sorted(original_order.index(r) for r in recipes)
                    for _,recipes in header["maps"]), (case,"recipe order"))
                check_recipes(header,physical)
            elif event=="frame":
                need(previous_event in ("rank-maps","frame"), (case,"frame after panel"))
                f = key(line["key"])
                i,g = f
                need(0<=i<len(header["maps"]) and len(g)==len(header["hosts"])+1 and
                     sum(g)==8 and min(g)>=0 and 1<=sum(x>0 for x in g)<=3 and
                     (prior is None or prior < f),(case,"retained frame identity or order"))
                prior = f
                seen_maps[i] += 1
                if "contradiction" in line:
                    cat = "core"
                elif line["reduction"]["contradiction"]:
                    cat = line["reduction"]["contradiction"][0]
                    if cat=="hall" and hall_sample is None:
                        hall_sample = line
                elif not line["reduction"]["labels"]:
                    cat = "forced"
                else:
                    cat = "binary" if line["reduction"]["binary"] else "nonbinary"
                catalog[cat] += 1
                if f in requested:
                    kept[f]=line
                    kept_offsets[f]=offset
            elif event=="panel-freeze":
                need(previous_event in ("rank-maps","frame") and freeze_event is None and
                     line["panel"]==panel and line["sha256"]==panel_sha,
                     (case,"panel freeze identity and recorded before counts"))
                freeze_event = line
            elif event=="count-begin":
                need(previous_event in ("panel-freeze","count-result") and
                     len(starts)<len(targets) and key(line["key"])==targets[len(starts)],
                     (case,"unfrozen or out-of-order count"))
                starts.append(key(line["key"]))
            elif event=="count-result":
                need(previous_event=="count-begin" and key(line["key"])==starts[-1], (case,"count/result identity"))
                results.append(line)
            else:
                raise ValueError((case,"unknown trace event",event))
            previous_event = event
    need(trace_sha.hexdigest()==seal["trace_sha256"], (case,"trace digest"))
    counters = summary["counters"]
    sizes = {"START.json":start_n,"TRACE.jsonl":meter_bytes,"SUMMARY.json":summary_n}
    if panel_n:
        sizes["PANEL.json"]=panel_n
    need(seal["files"]==sizes and set(sizes)|{"SEAL.json"}=={p.name for p in where.iterdir()} and
         sum(seen_maps.values())<=counters["geometry"] and len(starts)<=counters["counted"] and
         meter_bytes<=counters["raw"],(case,"raw files and charged counters"))
    need(summary["status"]==ledger["status"] and ledger["worker_exit"]==0 and
         summary["status"] in ("PROVISIONAL","INCOMPLETE"), (case,"terminal status"))
    if summary["status"]=="PROVISIONAL":
        need(summary["error"] is None and summary["stopped_at"] is None and freeze_event and
             all(seen_maps[i]==header["gap_menu_size"] for i in range(len(header["maps"]))) and
             sum(seen_maps.values())==counters["geometry"] and
             len(starts)==len(results)==len(targets)==counters["counted"] and counters["raw"]==meter_bytes and
             summary["statistics"]==dict(catalog), (case,"completed geometry/count custody"))
    need(summary["completed"]==[{"key":r["key"],"N_h":r["result"]["N_h"],"parity":r["result"]["parity"]}
                               for r in results], (case,"spectral results omitted or changed"))
    sample = seal["preseal"]
    need(sample["memory_limit"]==1<<30 and sample["active_process_limit"]==1 and
         0<sample["peak_commit"]<=1<<30, (case,"native containment"))
    exact = dict(counters)
    exact["raw"] = sum(sizes.values())+seal_n
    exact.update({n:sample[n]+c for n,c in CLOSURE.items()})
    exact["read"] += exact["raw"]  # Includes controller's conservatively charged receipt pass.
    exact["wall"] = max(exact["wall"],ledger["controller_wall_s"])
    need(set(exact)==set(CAPS)==set(ledger["charged"]) and
         all(close(exact[k],ledger["charged"][k]) and 0<=exact[k]<=c for k,c in CAPS.items()), (case,"case charge"))
    for row in kept.values():
        audit_frame(row,header,record)
    if hall_sample:
        audit_frame(hall_sample,header,record)
    pairs = {}
    if panel is not None:
        need(set(kept)==requested, (case,"selected retained rows missing"))
        need(panel["offsets"]==[kept_offsets[k] for k in targets], (case,"selected physical trace offsets"))
        used = set()
        for name, contrast in sorted(panel["pairs"].items()):
            selected = [tuple(map(key,p)) for p in contrast["selected"]]
            endpoints = [i for pair in selected for i in pair]
            need(len(selected)<=min(2,contrast["eligible_pairs"]) and len(endpoints)==len(set(endpoints))
                 and selected==sorted(selected),(case,"selected pairs duplicate, unordered, or outside cardinality"))
            for a,b in selected:
                check_pair(kept[a],kept[b],name,header,record)
            used.update(endpoints)
            pairs[name]=len(selected)
        for cat, identities in sorted(panel["additional"].items()):
            extras = list(map(key,identities))
            need(len(extras)<=2 and sorted(set(extras))==extras and not used.intersection(extras),
                 (case,"supplemental panel ordering or overlap"))
            for extra in extras:
                fr = kept[extra]
                need(category(fr)==cat and (cat=="forced" or fr["reduction"]["active_hosts"]>=3),
                     (case,"supplemental class"))
            used.update(extras)
        need(used==requested, (case,"counter panel targets differ from selected endpoints"))
    outcome = Counter()
    diffs = 0
    for result in results:
        framed = kept[key(result["key"])]
        payload = result["result"]
        diffs += check_witness(payload,framed,header,record,gd)
        outcome["zero" if not payload["N_h"] else "odd" if payload["parity"] else "positive-even"] += 1
    return {"status":summary["status"],"trace_frames":sum(seen_maps.values()),"panel_targets":len(targets),
            "checked_results":len(results),"retained_selected_scc_or_reduction_checks":len(kept),
            "sampled_hall":int(hall_sample is not None),"exact_named_edge_differences":diffs,"pairs":pairs,
            "outcomes":dict(outcome),"charged":exact,"raw_artifacts":{
               "START.json":start_sha,"SUMMARY.json":summary_sha,"TRACE.jsonl":trace_sha.hexdigest(),
               "SEAL.json":seal_sha, **({"PANEL.json":panel_sha} if panel_sha else {})},
            "bytes_reviewed":sum(sizes.values())+seal_n,"audit_native_so_far":native.sample()}


def main():
    need(len(sys.argv)==2 and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run isolated as python -I -S -B auditor <fresh receipt>")
    target = Path(sys.argv[1]).resolve()
    need(target.parent==Path(__file__).resolve().parent and not target.exists(),"exclusive audit output path")
    need(shutil.disk_usage(ROOT).free>=8*(1<<30), "retain 8 GiB headroom")
    native = Native()
    start = native.sample()
    source_sha = sha256(Path(__file__).read_bytes()).hexdigest()
    figures, roster_sha, roster_n = read_receipt(D/"FROZEN_ROSTER.json")
    frozen, freeze_sha, frozen_n = read_receipt(D/"SOURCE_FREEZE.json")
    release, release_sha, release_n = read_receipt(D/"RELEASE.json")
    need(list(e["physical"]["case"] for e in figures)==list(ORIGINALS) and
         frozen["cases"]==release["cases"]==ORIGINALS, "frozen roster and release bindings")
    ledger_bytes = (RUN/"CONTROLLER.jsonl").read_bytes()
    ledger = [json.loads(line) for line in ledger_bytes.splitlines()]
    drain = None
    if ledger and ledger[-1]["event"]=="stopped-and-drained":
        drain = ledger.pop()
    report = {}
    used = dict.fromkeys(CAPS,0)
    n = len(ledger)//2
    need(len(ledger)==2*n and n<=6 and n>0,"ledger booking/seal count")
    for i in range(n):
        record = figures[i]
        case = record["physical"]["case"]
        book,terminal = ledger[2*i:2*i+2]
        need(book=={"event":"booked","case":case,"freeze":freeze_sha,"release":release_sha} and
             terminal["case"]==case, (case,"serial booking identity"))
        if terminal["event"]!="sealed":
            need(i==n-1 and terminal["event"]=="uncertain-or-invalidated" and terminal["charged"]==CAPS,
                 (case,"unresolved worker must have a full individual charge"))
            need(drain is None or drain["case"]==case, (case,"drain identity"))
            for k,v in CAPS.items():
                used[k] += v
            need(set(terminal["used"])==set(used) and all(close(v,terminal["used"][k]) for k,v in used.items()),
                 (case,"unresolved worker aggregate charge"))
            report[case]={"status":"UNCERTAIN_OR_INVALIDATED","charged":dict(CAPS),"receipt":terminal,"drain":drain}
            break
        result = audit_case(record,terminal,freeze_sha,release_sha,native)
        for k,v in result["charged"].items():
            used[k] += v
        need(set(terminal["used"])==set(used) and
             all(close(v,terminal["used"][k]) and v<=6*CAPS[k] for k,v in used.items()), (case,"aggregate charge"))
        report[case]=result
    native_end = native.sample()
    doc = {"status":"PASS_RETAINED_ONLY" if len(report)==6 and all(d["status"]=="PROVISIONAL" for d in report.values())
           else "PASS_RETAINED_CUSTODY_ONLY_WITH_UNVISITED_OR_INCOMPLETE_SCOPE",
           "scope":"Streamed sealed recorded identities and charges; independently checked only retained selected and one Hall sample per case, without generating gap vectors, pair menus or counts.",
           "source_sha256":source_sha,"roster_sha256":roster_sha,"freeze_sha256":freeze_sha,
           "release_sha256":release_sha,"ledger_sha256":sha256(ledger_bytes).hexdigest(),
           "cases":report,"unvisited":[c for c in ORIGINALS if c not in report],"aggregate":used,
           "observed_support":{"native_start":start,"native_prewrite":native_end,
               "logical_case_and_control_bytes_read":sum(d.get("bytes_reviewed",0) for d in report.values())+
                   frozen_n+release_n+roster_n+len(ledger_bytes),"stdout_and_audit_output_after_sample":True}}
    receipt = (json.dumps(doc,sort_keys=True,indent=2)+"\n").encode()
    with target.open("xb") as stream:
        stream.write(receipt)
    print(doc["status"],sha256(receipt).hexdigest(),len(receipt),native.sample(),flush=True)


if __name__=="__main__":
    main()
