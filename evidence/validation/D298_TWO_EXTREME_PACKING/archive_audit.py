"""Independent named two-reservoir and indexed-packing audit. No solver, protected-checker or native imports."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUNTIME = ROOT / ".venv/d269-runtime"
READS = [0, 0]


def require(ok, text):
    if not ok:
        raise ValueError(text)


def raw(path, seal=None, size=None):
    data = path.read_bytes()
    READS[0] += 1
    READS[1] += len(data)
    require(READS[1] <= 22*1024**2, "independent audit read reserve")
    require(size is None or len(data) == size, f"actual bytes at {path.name}")
    require(seal is None or sha256(data).hexdigest() == seal, f"actual digest at {path.name}")
    return data


def read(path, seal=None, size=None):
    return json.loads(raw(path, seal, size))


def digest(graph):
    canonical = dict(vertices=sorted(graph["vertices"]), edges=sorted(sorted(e) for e in graph["edges"]))
    canonical.update({key: graph[key] for key in ("profile","spine","roles") if key in graph})
    return sha256(json.dumps(canonical, sort_keys=True, separators=(",",":"), ensure_ascii=False).encode()).hexdigest()


def literal(row, values, final=False):
    graph = row["graph"]
    names = graph["vertices"]
    require(len(values) == len(names) == len(set(values)) and all(type(x) is int for x in values), "literal integer palette")
    require(values and min(values) == 0 and max(values) <= row["cap"], "literal span cap")
    labels = dict(zip(names, values))
    n = len(graph["edges"])
    differences = [abs(labels[u]-labels[v]) for u,v in graph["edges"]]
    require(sorted(differences) == list(range(1,n+1)), "actual full spectrum")
    if final:
        require(sorted(values) == list(range(n+1)), "ordinary final palette")
        inv = {row["reverse_map"][u]: x for u,x in labels.items()}
        require(set(inv) == set(row["reversed"]["vertices"]) and sorted(abs(inv[u]-inv[v]) for u,v in row["reversed"]["edges"]) == sorted(differences), "literal reversal spectrum")
    return differences


def independently_group(row):
    graph = row["graph"]
    neighbors = {v: [] for v in graph["vertices"]}
    for u,v in graph["edges"]:
        neighbors[u].append(v)
        neighbors[v].append(u)
    core = {v for v in neighbors if len(neighbors[v]) > 1} if len(neighbors) > 2 else set(neighbors)
    core_edges = [e for e in graph["edges"] if set(e) <= core]
    pools = {u: set(neighbors[u])-core for u in core}
    require(core == set(row["core"]) and core_edges == row["core_edges"]
            and pools == {k:set(v) for k,v in row["leaf_pools"].items()}
            and row["cap"] == len(core_edges)+len(graph["edges"]), "actual core and cap")
    require(digest(graph)==row["digest"] and digest(row["reversed"])==row["reverse_digest"], "actual graph seals")
    reverse = row["reverse_map"]
    require({frozenset(reverse[v] for v in e) for e in graph["edges"]} == {frozenset(e) for e in row["reversed"]["edges"]}, "actual reverse edge map")
    return pools, core_edges


def freeze_audit(folder):
    data = raw(folder/"FREEZE.json")
    freeze = json.loads(data)
    require(freeze["source_paths"].keys()==freeze["source"].keys(), "complete source paths")
    for label, record in freeze["source"].items():
        raw(ROOT/freeze["source_paths"][label],record["sha256"],record["bytes"])
    for name, record in freeze["runtime"].items():
        raw(RUNTIME/name,record["sha256"],record["bytes"])
    return freeze, sha256(data).hexdigest()


def lifecycle(base, mode, seal):
    folder=base/(mode+"-001")
    archived=read(folder/"archive.json")
    require(archived["status"]=="PASS" and archived["freeze"]==seal and archived["mode"]==mode
            and archived["stats"]["active"]==0 and archived["stats"]["lifetime"]==1
            and archived["commit_caps"]==[512*1024**2]*2 and max(archived["peak_commit"])<=512*1024**2,"literal native archive")
    if mode in ("fixed","science"):
        receipt=read(folder/"receipt.json",archived["receipt"])
        require(receipt["status"]=="PASS" and receipt["freeze"]==seal,"literal result receipt")
        for file,info in receipt["bindings"].items():
            raw(folder/file,info["sha256"],info["bytes"])
        return receipt
    require(archived["receipt"] is None and not (folder/"receipt.json").exists(),"no result from adverse native branch")
    return None


def audit_fixture_identity(roster, old_e):
    balanced,gapped = roster["balanced"],roster["gapped"]
    expected = {
        "balanced": (list("01234567"),"01 12 23 14 15 26 37","4","1",(3,37,3,0,38,2,3,3)),
        "gapped": (list("uvw"),"uv vw","u","v",(6,6,3)),
    }
    result = {}
    for key,spec in (("balanced",balanced),("gapped",gapped)):
        core,edges,root,top,counts = expected[key]
        row = spec["row"]
        pools,incidences = independently_group(row)
        require(set(pools)==set(core) and {frozenset(e) for e in incidences}==
                {frozenset(e) for e in edges.split()} and spec["root"]==root and spec["top"]==top,
                "independent actual core and ports")
        for u,n in zip(core,counts):
            require(pools[u]=={f"leaf:{u}:{i+1}" for i in range(n)}
                    and pools[u]==set(spec["pools"][u]),"independent literal attached names")
        old = {u:f"leaf:{u}:1" for u,n in zip(core,counts) if u!=root and n%2}
        base = spec["base"]
        require(spec["retained"]==old and set(base["vertices"])==set(core).union(old.values())
                and {frozenset(e) for e in base["edges"]}==
                    ({frozenset(e) for e in incidences} | {frozenset(e) for e in old.items()})
                and digest(base)==spec["base_digest"],"independent base subset")
        result[key] = [spec["base_digest"],row["digest"],row["reverse_digest"]]
    require(balanced["base_digest"]==old_e["base"],"exact retained input base linkage")
    return result


def audit_certificate(spec, cert):
    row = spec["row"]
    groups,_ = independently_group(row)
    original,same = row["graph"],cert["base_labels"]
    root,top = spec["root"],spec["top"]
    n,d = cert["N"],cert["scale"]
    m = len(original["edges"])
    require(set(spec["base"]["vertices"])==set(same) and same[root]==0 and same[top]==max(same.values())
            and type(d) is int and d%2==0 and 2<=d and n==d*same[top]<=m,"independent actual base extremes")
    base_diffs = sorted(abs(same[u]-same[v]) for u,v in spec["base"]["edges"])
    require(sorted(same.values())==[0]+base_diffs
            and all(type(x) is int for x in same.values()) and len(set(same.values()))==len(same),
            "equal base palettes")
    labels = {u:d*x for u,x in same.items()}
    left = set(range(1,m+1))-set(labels.values())

    def add(host,names):
        actual = []
        for v,x in names:
            require(v in groups[host] and v not in labels and type(x) is int and x in left,
                    "independent exact receipt identity")
            labels[v] = x
            left.remove(x)
            actual.append(x)
        return actual

    tail = list(range(n+1,m+1))
    singles = sorted(x for x in left if x<n and (n-x not in left or 2*x==n))
    require(cert["tail"]==tail and cert["singletons"]==singles
            and add(root,cert["reserved"])==tail+singles,"exact forced tail and interior reservations")
    require(len(cert["packets"])==len(cert["packet_receipts"]),"all packets receipted")
    for (u,mode,j,i,h),receipt in zip(cert["packets"],cert["packet_receipts"]):
        require(u not in (root,top) and mode in ("ROOT","MAX") and 0<i+1<h+1<=same[top]
                and 0<j<d//2,"independent packet coordinates")
        a,b = i*d+j,h*d+j
        named = add(u,receipt[0])
        host = root if mode=="ROOT" else top
        reservoir = add(host,receipt[1])
        require(len(named)==len(reservoir)==2 and set(named+reservoir)=={a,b,n-a,n-b}
                and sorted(abs(labels[v]-x) for v,values in ((u,named),(host,reservoir)) for x in values)
                    ==sorted(named+reservoir),"independent packet spectra")
        require(set(named)==({a,n-b} if mode=="ROOT" else {b,n-a}),"independent mode incidence")
    for u,receipt in cert["pairs"]:
        vals = add(u,receipt)
        require(u in (root,top) and len(vals)==2 and sum(vals)==n,"exact split residual pairs")
    require(not left and labels==cert["labels"],"complete named restored labels")
    diffs = literal(row,[labels[v] for v in original["vertices"]],True)
    reverse = {row["reverse_map"][v]:x for v,x in labels.items()}
    reverse_diffs = sorted(abs(reverse[u]-reverse[v]) for u,v in row["reversed"]["edges"])
    require(reverse==cert["reverse"] and sorted(diffs)==cert["weights"]==cert["reverse_weights"]==reverse_diffs,
            "independent named forward and reverse spectra")
    return dict(L=same[top],order=m+1,base_differences=len(base_diffs),packet_pairs=len(cert["packets"]),
                remaining_pairs=len(cert["pairs"]),reserved=len(singles)+len(tail),differences=2*m)


def independent_profiles(L):
    values = []
    def emit(distances, lo):
        if len(distances)==L//3:
            values.append(dict(key=str(L)+":"+",".join(map(str,distances)),distances=distances))
        else:
            for value in range(lo,L//2+1):
                emit(distances+[value],value)
    emit([],1)
    return values


def audit_registry(registry):
    expected = [(6,6),(9,20),(12,126),(15,462),(18,3003)]
    require(len(registry["groups"])==5,"exact five L values")
    for g,(L,count) in zip(registry["groups"],expected):
        require(g["L"]==L and g["slots"]==list(range(L)) and len(g["profiles"])==count
                and independent_profiles(L)==g["profiles"],"independent exact indexed multiset registry")
    return sum(n for _,n in expected)


def literal_pairs(L,requested,pairs):
    used = [False]*L
    exact = list(requested)
    require(len(pairs)==len(exact),"literal requested pair count")
    for x,y in pairs:
        require(type(x) is type(y) is int and 0<=x<y<L and not used[x] and not used[y]
                and y-x in exact,"literal legal named slot pair")
        used[x] = used[y] = True
        exact.remove(y-x)
    require(not exact,"literal exact multiplicities")


def audit_science(science, freeze, fixed_seal, registry):
    data = raw(science/"FREEZE.json")
    active = json.loads(data)
    require(all(active[k]==freeze[k] for k in ("source","source_paths","runtime","settings","maximum_commit")),
            "exact readiness source and native identity")
    require(read(science/"ORIGINALS.json",active["originals"])==registry,"exact scientific roster freeze")
    read(HERE/"fixed-release-001/QUALIFIED.json",active["qualification"])
    audited = read(HERE/"FIXED_AUDIT.json",active["fixed_audit"])
    require(audited["fixed_freeze"]==fixed_seal and audited["status"]=="PASS","exact fixed audit evidence")
    native = lifecycle(science,"science",sha256(data).hexdigest())
    root = science/"science-001"
    dispositions = read(root/"DISPOSITIONS.json")
    stop = None
    totals = Counter()
    profile_events,group_events,live,pairs,visited = 0,0,0,0,0
    for g,summary in zip(registry["groups"],dispositions,strict=True):
        L = g["L"]
        recorded = read(root/f"L{L}.json")
        require(recorded["L"]==L==summary["L"] and len(recorded["rows"])==len(g["profiles"])
                and 0<=recorded["group_events"]<=16_000_000 and recorded["maximum_live"]<=100_000,"exact group bindings")
        group_events += recorded["group_events"]
        live = max(live,recorded["maximum_live"])
        counts = Counter()
        for profile,row in zip(g["profiles"],recorded["rows"],strict=True):
            status,key = row["status"],profile["key"]
            require(key==row["key"],"literal arithmetic profile ID")
            counts[status] += 1
            if stop is not None:
                require(row==dict(status="UNVISITED",key=key),"exact unvisited suffix")
                continue
            require(status!="UNVISITED" and 0<=row["primary"]["events"]<=200_000,"exact visited primary count")
            visited += 1
            profile_events = max(profile_events,row["primary"]["events"])
            if status=="POSITIVE":
                require(row["primary"]["status"]=="POSITIVE" and "adverse" not in row,
                        "exact approved positive branch")
                literal_pairs(L,profile["distances"],row["primary"]["pairs"])
                pairs += len(profile["distances"])
            else:
                other = row.get("adverse",{})
                require(0<=other.get("events",0)<=32_000_000,"exact adverse allowance")
                if status=="EXCLUDED":
                    require(row["primary"]["status"]==other["status"]=="EXHAUSTED","two exact negative traversals")
                elif status=="CONTRADICTION_REVIEW_REQUIRED":
                    require(row["primary"]["status"]=="EXHAUSTED" and other["status"]=="POSITIVE","exact retained disagreement")
                    literal_pairs(L,profile["distances"],other["pairs"])
                else:
                    require(status=="INCOMPLETE" and "INCOMPLETE" in (row["primary"]["status"],other.get("status")),
                            "exact incomplete boundary")
                stop = key
        require(counts==summary["counts"],"exact group status counts")
        totals.update(counts)
    require(native["report"]["groups"]==dispositions and native["report"]["visited"]==visited
            and native["report"]["stopped"]==stop and native["report"]["primary_starts"]<=5
            and native["report"]["adverse_starts"]<=1 and native["named_evaluations"]==0,
            "literal science receipt disposition and scope")
    return dict(totals=totals,groups=dispositions,pair_certificates=pairs,visited=visited,
                largest_profile_events=profile_events,science_group_events=group_events,largest_live=live,stop=stop)


def main(mode):
    start,cpu = perf_counter(),process_time()
    fixed = HERE/"fixed-release-001"
    freeze,seal = freeze_audit(fixed)
    roster = read(fixed/"ORIGINALS.json",freeze["originals"])
    registry = read(fixed/"REGISTRY.json",freeze["registry"])
    count = audit_registry(registry)
    old = read(ROOT/freeze["source_paths"]["d297_e"],freeze["source"]["d297_e"]["sha256"])
    identities = audit_fixture_identity(roster,old)
    receipt = lifecycle(fixed,"fixed",seal)
    for bad in ("stale","interrupted"):
        lifecycle(fixed,bad,seal)
        require((fixed/(bad+"-001")/"admission.json").exists()==(bad=="interrupted"),"precise adverse boundary")
    qualified = read(fixed/"QUALIFIED.json")
    require(qualified["freeze"]==seal and qualified["registry"]==freeze["registry"]
            and qualified["malformed_receipt"]==qualified["same_length_collision"]=="REJECTED",
            "precise receipt regressions and fixed qualifications")
    traces = read(fixed/"fixed-001/D298_CONTROLS.json")
    require(traces["balanced"]["base_labels"]==old["certificate"]["base_labels"] and traces["balanced"]["scale"]==8
            and traces["gapped"]["scale"]==4 and traces["gapped"]["tail"]==[17]
            and traces["balanced"]["packets"]==[["0","MAX",1,0,1],["2","MAX",1,2,4],
                ["5","MAX",1,5,11],["6","ROOT",1,6,7],["7","ROOT",2,0,3]]
            and traces["gapped"]["packets"]==[["w","MAX",1,0,2]]
            and traces["gapped"]["singletons"]==[12],"exact prescribed constructive operands")
    reports = {k:audit_certificate(roster[k],traces[k]) for k in ("balanced","gapped","empty","midpoint")}
    for index,t in enumerate(traces["arithmetic"]):
        for engine in ("primary","adverse"):
            out = t[engine]
            if index==0:
                literal_pairs(t["L"],t["distances"],out["pairs"])
            else:
                require(t["L"]==5 and t["distances"]==[4,4]
                        and out["status"]=="EXHAUSTED","the only length-four edge cannot repeat")
    require(traces["matching_sizes"]==[5,5,5,4,5] and traces["determinant"]==[1,[1,2,4]]
            and traces["counter"]["events"]==0 and traces["contradiction"]=="CONTRADICTION_REVIEW_REQUIRED"
            and receipt["science_nodes"]==0 and len(traces["refusals"])==8,"fixed arithmetic and branch checks")
    report = dict(status="PASS",registered=count,fixed_freeze=seal,source_bindings=len(freeze["source"]),
                  runtime_bindings=len(freeze["runtime"]),fixed_named=receipt["named_evaluations"],
                  identities=identities,fixed_certificates=reports)
    if mode=="science":
        report.update(audit_science(HERE/"science-release-001",freeze,seal,registry))
    report.update(reads=READS[0],read_bytes=READS[1],cpu_seconds=process_time()-cpu,wall_seconds=perf_counter()-start)
    output = HERE/("FIXED_AUDIT.json" if mode=="fixed" else "ARCHIVE_AUDIT.json")
    with output.open("x",encoding="utf8",newline="\n") as stream:
        json.dump(report,stream,separators=(",",":"))
        stream.write("\n")


if __name__=="__main__":
    require(sys.argv[1:] in (["fixed"],["science"]),"exact audit mode")
    main(sys.argv[1])
