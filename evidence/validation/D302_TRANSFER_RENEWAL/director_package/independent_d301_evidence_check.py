"""Independent bounded readback of published D301 bytes; no project imports/search."""
from collections import Counter
from hashlib import sha256, sha1
import json
from pathlib import Path
import platform
import sys
from time import process_time, perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE / "live"
E = ROOT / "evidence/validation/D301_RESIDUAL_PATHS"
START_CPU, START_WALL = process_time(), perf_counter()
READS = BYTES = 0
CHECKS = Counter()
CERTS = {"fixed": Counter(), "discovery": Counter(), "holdout": Counter()}


def require(ok, why):
    if not ok:
        raise ValueError(why)
    CHECKS[why.split(":", 1)[0]] += 1


def raw(path):
    global READS, BYTES
    READS += 1
    require(READS <= 1000, "audit file limit")
    b = path.read_bytes()
    BYTES += len(b)
    require(BYTES <= 64 * 1024**2 and process_time() - START_CPU <= 60
            and perf_counter() - START_WALL <= 120, "audit byte/time limit")
    return b


def unique(items):
    answer = dict(items)
    require(len(answer) == len(items), "unique JSON keys")
    return answer


def obj(path):
    return json.loads(raw(path), object_pairs_hook=unique)


def seal(path):
    return sha256(raw(path)).hexdigest()


def blob(b):
    return sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()


def graph_digest(g):
    data = {"vertices": sorted(g["vertices"]), "edges": sorted(sorted(e) for e in g["edges"])}
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_original(spec):
    r = spec["row"]
    g, rev, mapping = r["graph"], r["reversed"], r["reverse_map"]
    V, edges = g["vertices"], g["edges"]
    require(len(set(V)) == len(V) == len(edges)+1 == r["order"], "original order")
    require(all(len(e) == 2 and e[0] != e[1] and set(e) <= set(V) for e in edges)
            and len({frozenset(e) for e in edges}) == len(edges), "simple original edges")
    adjacent = {v: set() for v in V}
    for u, v in edges:
        adjacent[u].add(v)
        adjacent[v].add(u)
    reached, queue = {V[0]}, [V[0]]
    for u in queue:
        for v in adjacent[u] - reached:
            reached.add(v)
            queue.append(v)
    require(reached == set(V), "original connected")
    core = [v for v in V if len(adjacent[v]) > 1 or len(V) <= 2]
    require(core == r["core"] and r["core_edges"] == [e for e in edges if set(e) <= set(core)],
            "physical original core")
    require(set(spec["quotas"]) == set(spec["pools"]) == set(core), "actual quota host roster")
    actual_leaves = []
    for u in core:
        pool = spec["pools"][u]
        require(type(spec["quotas"][u]) is int and spec["quotas"][u] >= 0
                and len(pool) == spec["quotas"][u] and len(set(pool)) == len(pool)
                and all(adjacent[v] == {u} for v in pool), "literal named leaf pool")
        require(set(r["leaf_pools"][u]) == set(pool), "row leaf pool agrees")
        actual_leaves += pool
    require(len(actual_leaves) == len(set(actual_leaves)) and set(actual_leaves) == set(V)-set(core),
            "all leaves covered exactly")
    require(graph_digest(g) == r["digest"] and graph_digest(rev) == r["reverse_digest"],
            "literal original digests")
    require(set(mapping) == set(V) and len(set(mapping.values())) == len(V)
            and set(mapping.values()) == set(rev["vertices"])
            and {frozenset(mapping[v] for v in e) for e in edges} == {frozenset(e) for e in rev["edges"]},
            "same-original reversal bijection")
    require(r["reverse_spine"] == [mapping[v] for v in reversed(r["spine"])], "physical reversed spine")
    return r


def literal(spec, c, group):
    r = verify_original(spec)
    g, m = r["graph"], r["order"]-1
    f, h = c["labels"], c["core"]
    require(set(f) == set(g["vertices"]) and all(type(v) is int for v in f.values())
            and sorted(f.values()) == list(range(m+1)), "stored original bijection")
    differences = [abs(f[u]-f[v]) for u,v in g["edges"]]
    require(differences == c["weights"] and sorted(differences) == list(range(1,m+1)), "stored exact spectrum")
    f_rev = {r["reverse_map"][v]: value for v,value in f.items()}
    diff_rev = [abs(f_rev[u]-f_rev[v]) for u,v in r["reversed"]["edges"]]
    require(f_rev == c["reverse"] and diff_rev == c["reverse_weights"]
            and sorted(diff_rev) == list(range(1,m+1)), "transported reverse spectrum")
    require(h == {v:f[v] for v in r["core"]} and 0 in h.values(), "actual stored core positions")
    A, S = set(h.values())-{0}, {abs(h[u]-h[v]) for u,v in r["core_edges"]}
    R, D = set(range(1,m+1))-A, set(range(1,m+1))-S
    require(len(S) == len(r["core_edges"]) and all(c[name] == sorted(vals)
            for name,vals in (("A",A),("S",S),("R",R),("D",D))), "separate exact inventories")
    arcs = []
    for kind in ("paths", "cycles"):
        for comp in c[kind]:
            require(bool(comp), "nonempty stored component")
            require(all(len(e) == 3 and type(e[0]) is type(e[1]) is int and e[2] in h
                        and abs(e[0]-h[e[2]]) == e[1] for e in comp), "typed physical colored arcs")
            require(all(a[1] == b[0] for a,b in zip(comp,comp[1:])), "directed component continuity")
            if kind == "paths":
                require(comp[0][0] in R-D and comp[-1][1] in D-R, "directed residual path endpoints")
            else:
                require(comp[0][0] == comp[-1][1] and all(e[0] in R&D for e in comp), "residual cycle closure")
            arcs.extend(tuple(e) for e in comp)
    actual = {(f[v],abs(f[v]-h[u]),u) for u,pool in spec["pools"].items() for v in pool}
    require(len(arcs) == len(actual) == len(R) == len(D) and set(arcs) == actual,
            "literal colored pendant incidence")
    require(Counter(x for x,_,_ in arcs) == Counter(R) and Counter(y for _,y,_ in arcs) == Counter(D),
            "exact input and output ports")
    require(Counter(u for _,_,u in arcs) == Counter({u:q for u,q in spec["quotas"].items() if q}),
            "exact host color quotas")
    require(len(c["paths"]) == len(S-A), "path defect count")
    CERTS[group].update(certificates=1,labelings=2,differences=2*m,arcs=len(arcs),paths=len(c["paths"]),cycles=len(c["cycles"]))
    root = next(u for u in h if h[u] == 0)
    CERTS[group]["zero_quota_hosts"] += int(spec["quotas"][root] == 0)


def native_archive(folder, expected, freeze, origseal, mode, receipt=True):
    require(seal(folder/"archive.json") == expected, "immutable native archive binding")
    a = obj(folder/"archive.json")
    require(a["status"] == "PASS" and a["mode"] == mode and a["freeze"] == freeze
            and a["stats"]["active"] == 0 and a["stats"]["lifetime"] == 1, "archived terminal worker lifetime")
    require(a["commit_caps"] == [512*1024**2]*2 and all(0 < v <= 512*1024**2 for v in a["peak_commit"])
            and a["creation_flags"] == 525324 and a["job_flags"] == 8972, "archived native process caps")
    require(a["process_times"]["user"] == a["stats"]["user"]
            and a["process_times"]["kernel"] == a["stats"]["kernel"]
            and a["process_times"]["born"] < a["process_times"]["end"], "archived native CPU correspondence")
    if not receipt:
        require(a["receipt"] is None and not (folder/"receipt.json").exists(), "adverse path unreleased")
        if mode == "stale":
            require(not (folder/"admission.json").exists() and "source identity" in a["worker_output"], "stale rejection before admission")
        else:
            require(obj(folder/"unsealed.json") == {"promoted":False}, "interrupted output remains unpromoted")
        return a, None, None
    require(seal(folder/"receipt.json") == a["receipt"], "native receipt digest")
    r = obj(folder/"receipt.json")
    require(r["status"] == "PASS" and r["freeze"] == freeze
            and set(r["bindings"]) == {"RESULT.json","admission.json","native-admission-observations.json"},
            "released receipt exact roster")
    for name,s in r["bindings"].items():
        b=raw(folder/name)
        require(len(b)==s["bytes"] and sha256(b).hexdigest()==s["sha256"], "receipt actual bytes")
    adm=obj(folder/"admission.json")
    require(adm == {"pid":a["startup_members"]["pids"][0],"mode":mode,"freeze":freeze,"originals":origseal}
            and a["startup_members"]["reported_assigned"] == 1, "same admitted original and process")
    observations=obj(folder/"native-admission-observations.json")
    good=observations[-1]
    require(good["list"] == a["startup_members"] and good["counts"]["active"] == 1
            and good["counts"]["lifetime"] == 1 and good["in_job"] and not good["exited"]
            and good["ticks"]["born"] == a["process_times"]["born"], "archived same-worker admission")
    return a, r, obj(folder/"RESULT.json")


def screen(spec, h):
    # Necessary arithmetic over an ALREADY STORED proposal. Never allocate/rematch.
    m=spec["row"]["order"]-1
    z=next(u for u in h if h[u]==0)
    tail=set(range(max(h.values())+1,m+1))
    if len(tail) > spec["quotas"][z]:
        return "forced_tail_exceeds_quota"
    S={abs(h[u]-h[v]) for u,v in spec["row"]["core_edges"]}
    R=set(range(1,m+1))-set(h.values())
    D=set(range(1,m+1))-S
    # Descending largest differences force each tail x to the actual zero host.
    # Remove those mandatory arcs and their consumed quota before availability.
    remaining_quotas=dict(spec["quotas"])
    remaining_quotas[z]-=len(tail)
    available={abs(x-h[u]) for x in R-tail for u,q in remaining_quotas.items() if q}
    if (D-tail)-available:
        return "absent_available_difference"
    if (sum(R)-sum(D)-sum(h[u]*q for u,q in spec["quotas"].items())) % 2:
        return "parity_mismatch"
    return "remaining_joint_allocation_return"


def main():
    custody=obj(HERE/"D301_FETCH_CUSTODY.json")
    manifest=obj(E/"MANIFEST.json")
    require(blob(raw(E/"MANIFEST.json")) == custody["manifest"]["git_blob"], "manifest connector blob")
    require(custody["commit"] == "65259603b77160bfb7a67d38cdcfbeb02c3805bf", "pinned checkpoint")
    fetched={x["path"]:x["git_blob"] for x in custody["artifacts"]}
    for a in manifest["artifacts"]:
        b=raw(ROOT/a["path"])
        require(len(b)==a["bytes"] and sha256(b).hexdigest()==a["sha256"]
                and blob(b)==a["git_blob"]==fetched[a["path"]], "manifest exact bytes and connector blob")
    published={x["path"]:x["sha"] for x in custody["root_listing"] if x["type"]=="file"}
    for tree in custody["subtrees"]:
        require(not tree["truncated"], "complete archive subtree")
        published.update({tree["path"]+"/"+x["path"]:x["sha"] for x in tree["tree"] if x["type"]=="blob"})
    expected={a["path"]:a["git_blob"] for a in manifest["artifacts"] if a["path"].startswith("evidence/validation/D301_RESIDUAL_PATHS/")}
    expected[custody["manifest"]["path"]]=custody["manifest"]["git_blob"]
    require(published == expected, "published archive has no unmanifested files")
    for path,s in manifest["protected_blobs"].items():
        require(blob(raw(ROOT/path))==s, "protected file unchanged")
    freezes={phase:obj(E/(phase+"-001")/"FREEZE.json") for phase in ("qualification","discovery","holdout")}
    hashes={phase:seal(E/(phase+"-001")/"FREEZE.json") for phase in freezes}
    reference=freezes["qualification"]
    for phase,f in freezes.items():
        require(all(f[k]==reference[k] for k in ("source","source_paths","runtime","limits","case","seeds","worker_commit")),
                "same qualified closure across stages")
        require(seal(E/(phase+"-001")/"ORIGINALS.json")==f["originals"], "frozen original byte seal")
    for key,s in reference["source"].items():
        p=E/"FROZEN_STAGE1_PROOF.md" if key=="proof" else ROOT/reference["source_paths"][key]
        b=raw(p)
        require(len(b)==s["bytes"] and sha256(b).hexdigest()==s["sha256"], "frozen source exact identity")
    before=raw(E/"FROZEN_STAGE1_PROOF.md")
    after=raw(ROOT/"research/D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md")
    require(before.replace(b"D282_WEIGHTED_BLOCKS.md",b"D282_WEIGHTED_BLOCK_RECONSTRUCTION.md")==after,
            "sole post-run proof citation correction")
    originals=obj(E/"ORIGINALS.json")
    roster={s["row"]["case"]:s for s in originals}
    quotas={"A22":(2,0,0,1,2,2),"A32":(2,0,0,1,3,2),"A23":(2,0,0,1,2,3),
            "B22":(0,1,0,2,2,2,2),"B32":(0,1,0,2,3,2,2),"B23":(0,1,0,2,2,2,3),
            "A33":(2,0,0,1,3,3),"A42":(2,0,0,1,4,2),"B33":(0,1,0,2,3,2,3),
            "B24":(0,1,0,2,2,2,4),"C0":(1,0,0,0,1,2,2,2,2),"C1":(1,1,0,0,1,2,2,2,2)}
    structures={"A":("v0 v1 v2 v3 a b", "v0-v1 v1-v2 v2-v3 v1-a v2-b"),
                "B":("v0 v1 v2 a0 a1 b0 c0", "v0-v1 v1-v2 v0-a0 v0-a1 v1-b0 v2-c0"),
                "C":("v0 v1 v2 v3 v4 a0 a1 b0 b1", "v0-v1 v1-v2 v2-v3 v3-v4 v1-a0 v1-a1 v3-b0 v3-b1")}
    require(len(originals)==len(roster)==12 and set(roster)==set(quotas), "exact registered twelve originals")
    for key,spec in roster.items():
        row=verify_original(spec)
        names,edges=structures[key[0]]
        core=names.split(); quotas_named=dict(zip(core,quotas[key],strict=True))
        pools={u:[f"leaf:{u}:{i}" for i in range(1,q+1)] for u,q in quotas_named.items()}
        graph={"vertices":core+[v for u in core for v in pools[u]],
               "edges":[x.split("-") for x in edges.split()]+[[u,v] for u in core for v in pools[u]]}
        require(spec["quotas"]==quotas_named and spec["pools"]==pools and row["graph"]==graph,
                "independent written cohort reconstruction")
        require(row["order"]<=20 and max(quotas[key])<len(row["core_edges"]), "registered order and canonical capacity exclusion")
    ready=obj(E/"DISCOVERY_READY.json"); qualified=obj(E/"qualification-001/QUALIFIED.json")
    selector=obj(E/"SELECTOR_FREEZE.json"); accounting=obj(E/"ACCOUNTING.json")
    for k,p in (("qualified",E/"qualification-001/QUALIFIED.json"),("fixed_audit",E/"AUDIT_FIXED.json"),
                ("roster_audit",E/"AUDIT_ROSTER.json"),("originals",E/"ORIGINALS.json"),("reviews",E/"D1_REVIEWS.md")):
        require(ready[k]==seal(p), "readiness exact dependency")
    require(ready["status"]==ready["scope"]==ready["implementation"]==qualified["status"]=="PASS"
            and qualified["science_starts"]==0 and qualified["freeze"]==hashes["qualification"], "qualification and separate readiness gate")
    for k,p in (("specification",E/"SELECTOR.md"),("method",ROOT/"research/d301_residual_paths/selectors.py"),
                ("runtime_runner",ROOT/"research/d301_residual_paths/run.py"),("discovery_archive",E/"discovery-001/CONTROLLER.json")):
        require(selector[k]==seal(p), "pre-holdout selector dependency")
    require(selector["scope"]==selector["implementation"]=="PASS" and selector["no_retune"]
            and selector["unrestricted_controls_granted"]==0, "pre-holdout selector fixed scope")
    qfixed=obj(E/"qualification-001/ORIGINALS.json")
    require(not ({s["row"]["digest"] for s in qfixed.values()} & {s["row"]["digest"] for s in originals}), "fixed and science originals disjoint")
    for mode in ("stale","interrupted"):
        native_archive(E/"qualification-001"/(mode+"-001"),qualified["archives"][mode],hashes["qualification"],reference["originals"],mode,False)
    _,fixed_receipt,fixed_result=native_archive(E/"qualification-001/fixed-001",qualified["archives"]["fixed"],hashes["qualification"],reference["originals"],"fixed")
    for key,c in fixed_result["observations"].items():
        literal(qfixed[key],c,"fixed")
    for c in fixed_result["selector_control"]["observations"]:
        literal(qfixed["uniform"],c,"fixed")
    require(fixed_receipt["named_evaluations"]==26 and fixed_result["selector_control"]["placements"]<=8, "fixed selector actually recorded")
    totals={}; case_rows=[]; screen_counts=Counter(); receipts=[]
    expected_discovery={"A22","A32","A23","B22","B32","B23"}
    for stage in ("discovery","holdout"):
        folder=E/(stage+"-001"); f=freezes[stage]; ctl=obj(folder/"CONTROLLER.json")
        rows=obj(folder/"ORIGINALS.json")
        expected_rows=[s for s in originals if s["stage"]==stage]
        require(rows==expected_rows and {s["row"]["case"] for s in rows}==(expected_discovery if stage=="discovery" else set(roster)-expected_discovery), "frozen exact stage partition")
        require(ctl["status"]=="PASS" and ctl["phase"]==stage and ctl["freeze"]==hashes[stage]
                and ctl["starts"]==6 and set(ctl["archives"])=={s["row"]["case"] for s in rows}, "exact six completed stage releases")
        require(f["readiness"]==seal(E/"DISCOVERY_READY.json") and f["qualified"]==seal(E/"qualification-001/QUALIFIED.json")
                and f["selectors"]==(None if stage=="discovery" else seal(E/"SELECTOR_FREEZE.json")), "stage execution gates sealed")
        if stage=="holdout":
            require(selector["targets"]==[s["row"]["case"] for s in rows], "entire frozen holdout target domain")
        tally=Counter()
        for spec in rows:
            key=spec["row"]["case"]; sub=folder/(stage+"-"+key)
            archive,receipt,result=native_archive(sub,ctl["archives"][key],hashes[stage],f["originals"],"science")
            require(result["case"]==key and result["original_digest"]==spec["row"]["digest"]
                    and result["status"]=="BOUNDED_OBSERVATION", "same named provisional result")
            require(all(0<=result[k]<f["case"][k] for k in ("events","generated","expanded","placements","cpu_seconds","wall_seconds")), "recorded science counters below caps")
            require(len(result["observations"])==(4 if stage=="discovery" else 0), "four discovery and zero holdout certificates")
            positions=[tuple(c["core"][v] for v in spec["row"]["core"]) for c in result["observations"]]
            require(len(positions)==len(set(positions)), "distinct stored successful positions")
            for c in result["observations"]:
                literal(spec,c,stage)
            necessary=Counter()
            if stage=="holdout":
                require(len(result["derived"])==result["placements"]<=8 and len({tuple(h[v] for v in spec["row"]["core"]) for h in result["derived"]})==len(result["derived"]), "only existing distinct held-out proposals")
                necessary.update(screen(spec,h) for h in result["derived"])
                screen_counts.update(necessary)
            raw_receipt=raw(sub/"receipt.json"); write_events=1+len(raw_receipt)//64
            worker={"input_bytes":receipt["input_bytes"],"output_bytes":receipt["output_bytes"]+len(raw_receipt),
                    "metered_events":receipt["events"],"protected_checks":receipt["named_evaluations"]}
            require(receipt["events"]+write_events<=f["limits"]["science"]["events"]
                    and worker["input_bytes"]<=48*1024**2 and worker["output_bytes"]<=3*1024**2,
                    "completed worker counters below tighter caps")
            charge_cpu=(archive["stats"]["user"]+archive["stats"]["kernel"])/10**7+archive["supervisor_cpu"]
            require(charge_cpu<300 and archive["wall_seconds"]<600 and receipt["named_evaluations"]==2*len(result["observations"]), "literal protected calls and lifetime case limits")
            row=next(x for x in accounting["case_rows"] if x["case"]==key)
            require(row["stage"]==stage and row["status"]==result["status"] and row["worker"]==worker
                    and row["analytical_screens"]==dict(necessary)
                    and all(row[k]==result[k] for k in ("placements","events","generated","expanded","cpu_seconds","wall_seconds")),
                    "accounting literal recorded counters: "+key+"; derived screens="+str(dict(necessary))+"; stored="+str(row["analytical_screens"])+"; worker="+str(worker))
            zcount=sum(spec["quotas"][next(v for v,n in c["core"].items() if n==0)]==0 for c in result["observations"])
            require(row["provisional_observations"]==len(result["observations"]) and row["zero_quota_hosts"]==zcount, "accounting provisional observations")
            tally.update({k:result[k] for k in ("placements","events","generated","expanded")})
            tally.update(input_bytes=worker["input_bytes"],output_bytes=worker["output_bytes"],protected_checks=receipt["named_evaluations"],
                         receipt_snapshot_events=receipt["events"],final_write_events=write_events,completed_worker_events=receipt["events"]+write_events,evaluations=1)
            receipts.append({"case":key,"stage":stage,"receipt_bytes":len(raw_receipt),"receipt_snapshot_events":receipt["events"],
                             "final_write_events":write_events,"completed_worker_events":receipt["events"]+write_events})
            case_rows.append({"case":key,"stage":stage,"provisional_certificates":len(result["observations"]),"placements":result["placements"],"necessary_screens":dict(necessary)})
        totals[stage]=dict(tally)
    outer=[]
    for phase,lifetime,cpucap,wallcap in (("PREPARE",1,160,230),("QUALIFY",4,340,400),("DISCOVERY",7,1800,3600),("HOLDOUTS",7,3600,7200)):
        x=obj(E/("OUTER-"+phase+".json"));cpu=(x["native"]["user"]+x["native"]["kernel"])/10**7
        require(x["status"]=="PASS" and x["native"]["active"]==0 and x["native"]["lifetime"]==lifetime
                and x["commit_caps"]==[512*1024**2,1024**3]
                and all(0<v<=lim for v,lim in zip(x["peak_commit"],x["commit_caps"]))
                and cpu<cpucap and x["wall_seconds"]<wallcap, "archived combined outer lifecycle caps")
        a=accounting["outer"][phase]
        require(a["cpu_seconds"]==cpu and a["wall_seconds"]==x["wall_seconds"] and a["commit"]==x["peak_commit"]
                and a["lifetime"]==lifetime and a["active"]==0 and a["bootstrap"]==x["bootstrap"], "outer accounting exact correspondence")
        outer.append({"phase":phase,"cpu_seconds":cpu,"wall_seconds":x["wall_seconds"],"lifetime":lifetime,"final_active":0,"peak_commit":x["peak_commit"]})
    require(CERTS["fixed"]["labelings"]==12 and CERTS["fixed"]["differences"]==96 and CERTS["fixed"]["arcs"]==35, "independent fixed literal totals")
    require(CERTS["discovery"]["certificates"]==24 and CERTS["discovery"]["labelings"]==48
            and CERTS["discovery"]["differences"]==680 and CERTS["discovery"]["arcs"]==208
            and CERTS["discovery"]["zero_quota_hosts"]==8 and not CERTS["holdout"]["certificates"], "independent provisional literal totals")
    require(screen_counts==Counter(forced_tail_exceeds_quota=10,absent_available_difference=18,parity_mismatch=2,remaining_joint_allocation_return=4), "existing holdout screen crosswalk")
    report={"status":"PASS_WITH_NONBLOCKING_ACCOUNTING_ERRATUM","checkpoint":custody["commit"],
            "mode_preserved":"Discovery; this readback is not Certification and does not certify software negatives",
            "manifest_artifacts":len(manifest["artifacts"]),"frozen_sources":len(reference["source"]),
            "archived_runtime_identities_not_reexecuted":len(reference["runtime"]),"protected_files":len(manifest["protected_blobs"]),
            "certificate_counts":{k:dict(v) for k,v in CERTS.items()},"stage_counters":totals,"case_rows":case_rows,
            "necessary_screens_over_existing_proposals":dict(screen_counts),"outer_archived_observations":outer,
            "accounting_erratum":{"reason":"Receipt events are measured before own final write; completed worker total adds ten per receipt.","receipt_rows":receipts,
                                  "scientific_effect":"none","rerun_needed":False,"repair_reserve_consumed":False},
            "checks":dict(CHECKS),"input_files_read":READS,"input_bytes_read":BYTES,
            "local_runtime":{"python":sys.version,"platform":platform.platform()},
            "cpu_seconds":process_time()-START_CPU,"wall_seconds":perf_counter()-START_WALL}
    output=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
    require(len(output)<=8*1024**2, "audit output cap")
    (HERE/"D301_INDEPENDENT_EVIDENCE_CHECK.json").write_bytes(output)
    print(json.dumps({k:report[k] for k in ("status","manifest_artifacts","frozen_sources","certificate_counts","stage_counters","necessary_screens_over_existing_proposals","cpu_seconds","wall_seconds")},indent=2))


if __name__ == "__main__":
    main()
