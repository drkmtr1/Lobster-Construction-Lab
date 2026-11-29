"""Verify frozen D251 named controls by explicit constructive transports only."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter, process_time

from research.d242_binary_interior_kernel import originals
from research.d242_binary_interior_kernel.originals import canonical, identity, original, reverse
from research.d244_terminal_cap import audit, model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
D246 = "evidence/validation/D246_FREE_PAIR_AND_COMPULSORY_SINGLE/fixed_check.py"
D248 = "evidence/validation/D248_BALANCED_RESERVOIR/fixed_check.py"
D249 = "evidence/validation/D249_ANCHOR_RELOCATION/fixed_check.py"
CAP_RECORDS = "evidence/runs/d244-terminal-cap-kernel-001/"
CAP_TARGETS = "evidence/validation/D244_ARBITRARY_ODD_TERMINAL_CAP/ORIGINALS.json"
CHECKER = "lcl/verify.py"
FREE = (("L1", "H1"), ("L3", "H3"), ("L4", "H4"))
COMPULSORY = ("L2", "H5", "L6", "L7", "L5")
REPAIR = (("H1", 0, 2), ("L4", 1, 0), ("L4", 2, 1), ("L3", 3, 3))
NEUTRAL = (("L1", 4, 6), ("L2", 3, 4), ("L4", 6, 5), ("H1", 5, 0),
           ("H2", 1, 3), ("H3", 2, 1), ("H4", 0, 2))
PACKET_TRIPLE = (
    ("L1", "LL", 0, 2), ("L2", "LL", 3, 4), ("L3", "LL", 5, 5), ("L4", "LL", 7, 6),
    ("L1", "UU", 18, 20), ("L1", "UU", 16, 18), ("L2", "UU", 20, 21), ("L2", "UU", 21, 22),
    ("L3", "UU", 12, 12), ("L4", "UU", 15, 14), ("L7", "UU", 11, 7), ("L8", "UU", 22, 17),
    ("H1", "LU", 14, 8), ("H1", "LU", 11, 11), ("H2", "LU", 6, 15), ("H2", "LU", 8, 13),
    ("H3", "LU", 1, 19), ("H3", "LU", 4, 16), ("H4", "LU", 9, 10), ("H4", "LU", 10, 9),
    ("H1", "UL", 13, 9), ("H2", "UL", 14, 7), ("H3", "UL", 17, 3), ("H4", "UL", 19, 0),
    ("L4", "LL", 2, 1), ("L3", "UU", 23, 23),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Meter:
    def __init__(self):
        self.wall = perf_counter()
        self.cpu = process_time()
        self.events = 0
        self.input_bytes = 0
        self.checks = 0

    def charge(self, events=1):
        self.events += events
        require(self.events <= 1_000_000 and process_time()-self.cpu <= 90 and
                perf_counter()-self.wall <= 300, "fixed work limit")

    def read(self, path):
        with (ROOT / path).open("rb") as stream:
            data = stream.read(1_100_001)
        self.input_bytes += len(data)
        require(len(data) <= 1_100_000 and self.input_bytes <= 8_000_000, "fixed input limit")
        self.charge(1 + len(data)//32)
        return data

    def summary(self, size):
        return {"events": self.events, "read_bytes": self.input_bytes, "output_bytes": size,
                "protected_calls": self.checks, "cpu_seconds": process_time()-self.cpu,
                "wall_seconds": perf_counter()-self.wall, "scientific_search_states": 0}


def digest(raw):
    return sha256(raw).hexdigest()


def json_source(raw):
    def distinct(pairs):
        values = dict(pairs)
        require(len(values) == len(pairs), "duplicate JSON field")
        return values
    return json.loads(raw, object_pairs_hook=distinct)


def namespace(path, raw, meter):
    location = str(ROOT / path)
    module = {"__name__": "d251_bound_helper", "__file__": location}
    exec(compile(raw, location, "exec"), module)
    module["charge"] = meter.charge
    return module


def allocation(rows, demands, charge, *, anchored=False):
    f = len(rows)
    charge(8*f)
    require(Counter(h for h, *_ in rows) == Counter(demands), "exact host counts")
    require(sorted(i for _, i, _, _ in rows) == sorted(w for _, _, w, _ in rows) == list(range(f)),
            "two raw palettes")
    by_host = defaultdict(list)
    for h, i, w, e in rows:
        k = int(h[1:])
        require((w-i == 3-k if h.startswith("L") else i+w == f-1-k), "raw affine equation")
        by_host[h].append(e)
    require(all(sorted(ids) == list(range(demands[h])) for h, ids in by_host.items()), "host terminal indices")
    if anchored:
        require({("L4", 2, 1, 0), ("L3", f-1, f-1, 0)} <= set(rows), "designated anchors")


def append_rows(old, fresh):
    counts = Counter(h for h, *_ in old)
    joined = list(old)
    for h, i, w in fresh:
        joined.append((h, i, w, counts[h]))
        counts[h] += 1
    return joined


def high_growth(old, k, u):
    if u == 0:
        return old
    f = len(old)
    require({("L3", i, i) for i in range(f-k, f)} <= {(h, i, w) for h, i, w, _ in old},
            "missing top identity bank")
    shifted = [(h, i+(2*u if i >= f-k else u), w+(2*u if i >= f-k else u), e)
               for h, i, w, e in old]
    new_inputs = (*range(u), *range(f+u-k, f+2*u-k))
    return append_rows(shifted, ((f"H{k}", i, f+2*u-1-k-i) for i in new_inputs))


def negative_growth(old, d, u, host):
    if u == 0:
        return old
    f = len(old)
    require({("H1", i, f-2-i) for i in range(d)} | {("L3",f-1,f-1)}
            <= {(h, i, w) for h, i, w, _ in old}, "missing extreme H1 or identity bank")
    shifted = []
    for h, i, w, e in old:
        if i < d:
            shifted.append((h, i, w+2*u, e))
        elif i == f-1:
            shifted.append((h, i+2*u, w+2*u, e))
        else:
            shifted.append((h, i+u, w+u, e))
    return append_rows(shifted, ((host, i, i-d) for i in
                                (*range(d,d+u), *range(f+u-1,f+2*u-1))))


def transpose(rows):
    return [(h, w, i, e) for h, i, w, e in rows]


def identity_growth(old, host, r):
    f = len(old)
    shifted = [(h, i+r, w+r, e) for h, i, w, e in old]
    return append_rows(shifted, ((host, i, i) for i in (*range(r), *range(f+r,f+2*r))))


def reanchor(old):
    f = len(old)
    replacements = {("L4", 2, 1), ("L3", f-1, f-1)}
    fresh_index = {h: e for h, i, w, e in old if (h,i,w) in replacements}
    require(set(fresh_index) == {"L3","L4"} and min(fresh_index.values()) > 0, "fresh anchor positions")
    return [(h, i, w, 0 if (h,i,w) in replacements else
             fresh_index[h] if h in fresh_index and e == 0 else e) for h,i,w,e in old]


def bank(old, demands, charge):
    require(demands["H1"] >= 9 and demands["L3"] >= 9 and demands["L4"] >= 5, "bank guard")
    q = demands.copy()
    for h, count in (("H1",2), ("L3",2), ("L4",4)):
        q[h] -= count
    charge(24*sum(q.values()))
    rows = identity_growth(old, "L3", (q["L3"]-1)//2)
    for k in (4,3):
        rows = high_growth(rows, k, (q[f"H{k}"]-1)//2)
    reserve = 2 if q["L1"] > 1 else 0
    rows = high_growth(rows, 1, reserve)
    rows = transpose(negative_growth(transpose(rows), 2, (q["L1"]-1)//2, "L1"))
    rows = high_growth(rows, 1, (q["H1"]-1)//2-reserve)
    rows = negative_growth(rows, 1, (q["L4"]-1)//2, "L4")
    allocation(rows, q, charge)
    outer = len(rows)+4
    extra = [(h, x, y+outer*(h=="H1")) for h,x,y in REPAIR]
    extra += [(h, x+outer, y+outer*(h!="H1")) for h,x,y in REPAIR]
    return reanchor(append_rows([(h,i+4,w+4,e) for h,i,w,e in rows], extra)), rows


def shift(h):
    return f"{h[0]}{int(h[1:])+4}"


def attach(old, packet, n, *, returns):
    f = len(old)
    inherited = {"L7": ("L3",f-1,f-1,0), "L8": ("L4",2,1,0)}
    require(set(inherited.values()) <= set(old), "anchor identity at insertion")
    kept = [(shift(h),i+n,w+n-4,e) for h,i,w,e in old if (h,i,w,e) not in inherited.values()]
    fresh = defaultdict(list)
    for h,x,y in packet:
        fresh[h].append((x,y))
    added = []
    for h, positions in fresh.items():
        if h in inherited:
            require(len(positions) == 1, "exact inherited replacement")
            added.append((h,*positions[0],inherited[h][3]))
            continue
        anchor = (2,1) if h=="L4" else (f+2*n-1,)*2 if h=="L3" else None
        ordered = sorted(positions,key=lambda pos: (not (returns and pos==anchor),pos))
        added.extend((h,x,y,e) for e,(x,y) in enumerate(ordered))
    require({h for h in inherited if h in fresh} == set(inherited), "missing replacements")
    return kept+added, [row for row in added if row[0] in inherited]


def named_quota(graph, name):
    _, side, idx = name.split(":")
    return graph["profile"][int(side)][int(idx)]


def fresh_roles_from_cap(selected, graph, q, mask, normalized):
    roles = {0: ["H3"], 1: []}
    for k, pair in enumerate(model.PAIRS):
        roles[0 if mask & 1<<k else 1].extend(pair)
    names = {}
    actual = q.copy()
    for side, available in enumerate(selected):
        by_quota = defaultdict(list)
        for name in sorted(available, reverse=True):
            by_quota[normalized(name)].append(name)
        for host in roles[side]:
            require(by_quota[q[host]], "D244 cap side/demand binding")
            name = by_quota[q[host]].pop()
            names[host] = name
            actual[host] = named_quota(graph, name)
        require(not any(by_quota.values()), "D244 unmatched cap name")
    return names, actual


def reflected_packet(rows, n, old_width):
    upper = old_width+2*n-4
    return [(h,upper-x if a else x,upper-y if b else y) for h,a,x,b,y in rows]


def cap(case, catalog, archive, meter):
    graph, names = case["original"], case["cap_names"]
    minimum = min(named_quota(graph, name) for side in names for name in side)

    def normalized(name):
        return min(5, named_quota(graph,name)-minimum+1)

    key = tuple(tuple(sorted(map(normalized, side))) for side in names)
    record_id = catalog[key]
    source = f"type-{record_id:03}.json"
    record = archive(source)
    require(record["type"] == record_id, "D244 frozen type identity")
    candidate = archive(record["candidate"])
    require(record_id in candidate["related_types"], "D244 candidate crosswalk")
    q = model.demands(candidate["vector"])
    require(model.shape(q,record["side_mask"]) == key, "D244 physical shape")
    assigned, actual = fresh_roles_from_cap(names, graph, q, record["side_mask"], normalized)
    rows = [tuple(row) for row in candidate["rows"]]
    _, cuts = audit.verify(rows,q,meter.charge)
    for host in model.INTERIOR:
        excess = actual[host]-minimum+1-q[host]
        require(excess >= 0 and excess % 2 == 0, "D244 mark increment")
        for _ in range(excess//2):
            s = 3-int(host[1:])
            c = cuts[s]
            n = model.size(q)
            audit.at_mark(rows,audit.coordinates(n)[1],n,c,s,meter.charge)
            fresh = [(host,a,c,*model.destination(host,a,c)) for a in (0,1)]
            rows = [(h,a,x+(x>=c),b,y+(x>=c)) for h,a,x,b,y in rows] + fresh
            q[host] += 2
            cuts = {t: x+(x>c) for t,x in cuts.items()}
            audit.verify(rows,q,meter.charge,need=False)
    for _ in range((minimum-1)//2):
        rows = [(h,a,x+7,b,y+7) for h,a,x,b,y in rows]
        for h,x,y in NEUTRAL:
            if h.startswith("L"):
                rows.extend(((h,0,x,0,y),(h,1,3-x,1,3-y)))
            else:
                rows.extend(((h,0,x,1,3-y),(h,1,3-x,0,y)))
            q[h] += 2
        audit.verify(rows,q,meter.charge,need=False)
    require(q == actual, "D244 lifted cap quota binding")
    n,_ = audit.verify(rows,actual,meter.charge,need=False)
    return rows, assigned, n, [source,record["candidate"]]


def lift_original(case, rows, roles, checker, meter):
    graph, rev = case["original"],case["reversal"]
    require([identity(graph),identity(rev)] == case["identities"], "original identities")
    require(graph==original(graph["profile"]) and rev==original(graph["profile"][::-1]), "actual original generator")
    h = (len(graph["profile"][1])+len(graph["profile"][2])+3)//2
    m, f = len(graph["edges"]),len(rows)
    require(m == 2*h+2+f and m+1 <= 512, "exact physical width")
    require(set(roles.values()) == {v for v in graph["vertices"] if v.startswith("b:")} and
            len(set(roles.values())) == len(roles), "actual centers bijection")
    demands = {h_:named_quota(graph, name) for h_,name in roles.items()}
    allocation(rows, demands, meter.charge)
    labels = {"s:0":m-h+4,"s:1":0,"s:2":m,"s:3":h+2}
    for key,name in roles.items():
        k = int(key[1:])
        labels[name] = k if key.startswith("L") else m-k
    for key,x,w,e in rows:
        branch = roles[key]
        labels["l:"+branch[2:]+f":{e}"] = h+3+x
        require(abs(h+3+x-labels[branch]) == h+w, "actual terminal endpoint")
    rev_labels = {reverse(v): z for v,z in labels.items()}
    require({frozenset(reverse(v) for v in edge) for edge in graph["edges"]} ==
            {frozenset(edge) for edge in rev["edges"]}, "literal reversed edges")
    spectra = {}
    for tag, target, lab, outside in (("original",graph,labels,(0,3)),("reversal",rev,rev_labels,(3,0))):
        require(set(lab)==set(target["vertices"]) and sorted(lab.values())==list(range(m+1)), "vertex bijection")
        exterior = {frozenset((f"s:{s}",f"b:{s}:0")):
                    (f"s:{1 if s==0 else 2}",f"b:{s}:0") for s in outside}
        folded = [exterior.get(frozenset(edge),edge) for edge in target["edges"]]
        before = [abs(lab[f"s:{s}"]-lab[f"b:{s}:0"]) for s in outside]
        after = [abs(lab[a]-lab[b]) for a,b in exterior.values()]
        require(before == after[::-1] and sorted(before)==[3,m-h+1], "literal exterior differences")
        for mode, edges in ((tag,target["edges"]),(f"fold-{tag}",folded)):
            meter.charge(10*m)
            differences = [abs(lab[a]-lab[b]) for a,b in edges]
            require(sorted(differences)==list(range(1,m+1)), "complete endpoint spectrum")
            key = identity(dict(target,edges=edges))
            if mode==tag:
                meter.checks += 1
                require(meter.checks <= 36, "protected checker count")
                observed = checker(target,lab,key)
                require(observed["valid"] and observed["edge_differences"]==differences, "protected verifier")
            spectra[mode] = {"graph": key, "differences": differences,
                             "labeled_graph": digest(canonical([lab, sorted(sorted(e) for e in edges)]))}
    return {"labels":labels,"reverse_labels":rev_labels,"spectra":spectra}


def side_counts(case, assigned):
    require(len({name for name in case["core_roles"].values()})==11, "distinct core names")
    for a,b in FREE:
        require(case["core_roles"][a].split(":")[1] == case["core_roles"][b].split(":")[1], "core pair split")
    for a,b in model.PAIRS:
        require(assigned[a].split(":")[1] == assigned[b].split(":")[1], "cap pair split")
    require(assigned["H3"].startswith("b:1:") and case["core_roles"]["L2"].startswith("b:1:")
            and all(case["core_roles"][h].startswith("b:2:") for h in ("H5","L6","L7")), "compulsory sides")


def construct(case, api, d248, d249, catalog, archive, checker, meter):
    g = case["original"]
    roles = case["core_roles"].copy()
    demands = {h:named_quota(g,name) for h,name in roles.items()}
    comp = tuple(demands[h] for h in COMPULSORY)
    base_demands = {h: demands[h] if h in COMPULSORY else 1 for h in roles}
    pairs = d248["packed_map"](comp[:4], "odd")
    base, cut = d248["reservoir"](api,comp[:4],"odd",pairs)
    base = d249["index_rows"](api["add_right"](base,cut,comp[4]-1))
    allocation(base,base_demands,meter.charge,anchored=True)
    prefinal = None
    if case["route"] == "bank":
        core,prefinal = bank(base,demands,meter.charge)
    else:
        require(case["route"] == "adjacent", "unknown fixed route")
        free_values = [demands[h] for pair in FREE for h in pair]
        minimum = min(free_values)
        reduced = [value-minimum+1 for value in free_values]
        mask = "".join("1" if value==3 else "0" for value in reduced)
        require(set(reduced) <= {1,3} and mask in ("000000","011010"), "frozen retained shell mask")
        core = d249["relocate"](api,base,mask)
        for _ in range((minimum-1)//2):
            core = d249["relocate"](api,core,"111111")
    allocation(core,demands,meter.charge,anchored=True)
    old = core
    returning = []
    if case["restore"]:
        names = case["restore"]
        q = named_quota(g,names[0][0])
        require(len(names)==4 and q in (1,3) and all(a.split(":")[1]==b.split(":")[1]
                and named_quota(g,a)==named_quota(g,b)==q for a,b in names), "admitted fixed return group")
        if q==1:
            raw = reflected_packet(archive("candidate-0000.json")["rows"],4,len(core))
        else:
            raw = [(h,i+len(core)*(tags[0]=="U"),w+len(core)*(tags[1]=="U"))
                   for h,tags,i,w in PACKET_TRIPLE]
        old,replacements = attach(core,raw,4*q,returns=True)
        roles = {shift(h):name for h,name in roles.items()}
        for k,(a,b) in enumerate(names,1):
            roles[f"L{k}"],roles[f"H{k}"] = a,b
        allocation(old,{h:named_quota(g,name) for h,name in roles.items()},meter.charge,anchored=True)
        returning = [{"rows":old,"replacements":replacements,"deletion_named_pairs":names}]
    cap_rows,names,n,sources = cap(case,catalog,archive,meter)
    side_counts(case,names)
    joined,replacements = attach(old,reflected_packet(cap_rows,n,len(old)),n,returns=False)
    final_roles = {shift(h):name for h,name in roles.items()} | names | {"L3":"b:0:0"}
    final = identity_growth(joined,"L3",(g["profile"][0][0]-1)//2)
    result = lift_original(case,final,final_roles,checker,meter)
    return result | {"core":core,"prefinal_bank":prefinal,"returning":returning,"cap":cap_rows,
                     "cap_sources":sources,"joined":final,"roles":final_roles,"cap_replacements_before_left_growth":replacements}


def adverse(base, charge):
    demands = Counter(h for h,*_ in base)
    demands["H1"], demands["L3"], demands["L4"] = 9, 9, 5
    outcomes = []
    for host in ("H1","L3","L4"):
        low = demands.copy()
        low[host] -= 2
        try:
            bank(base,low,charge)
        except ValueError as exc:
            require(str(exc)=="bank guard", "wrong adverse refusal")
            outcomes.append(host)
        else:
            raise ValueError("unguarded bank input accepted")
    require(high_growth(base,4,0)==base and negative_growth(base,2,0,"L1")==base, "zero growth identity")
    try:
        high_growth(base,4,1)
    except ValueError as exc:
        require(str(exc)=="missing top identity bank", "wrong absent bank refusal")
        outcomes.append("missing-top-bank")
    else:
        raise ValueError("missing bank was accepted")
    try:
        attach([row for row in base if row[:3] != ("L4",2,1)], (), 4, returns=False)
    except ValueError as exc:
        require(str(exc)=="anchor identity at insertion", "wrong displaced anchor refusal")
        outcomes.append("missing-anchor-at-interface")
    else:
        raise ValueError("missing anchor was accepted")
    return outcomes + ["zero-width-identity"]


def main():
    meter = Meter()
    scope_name = "evidence/validation/D251_ADAPTIVE_BANKS/FIXED_SCOPE.json"
    scope = json_source(meter.read(scope_name))
    require(sys.dont_write_bytecode and sys.version_info[:2] in ((3,12),(3,13)) and
            Path(sys.executable).resolve()==(ROOT/".venv/Scripts/python.exe").resolve(), "local frozen Python")
    require(sys.version == scope["python_version"], "runtime version identity")
    require(not (HERE/"FIXED_001.json").exists(), "occupied fixed evidence destination")
    for module in (audit, model, originals, sys.modules[__name__]):
        location = Path(module.__file__).resolve()
        cache = location.parent / "__pycache__"
        require(location.is_relative_to(ROOT) and location.relative_to(ROOT).as_posix() in scope["sources"],
                "actual project module origin")
        require(not any(cache.glob(f"{location.stem}.*.pyc")) and
                not location.with_suffix(".pyc").exists(), "relevant project bytecode cache")
    raw = {path:meter.read(path) for path in scope["sources"]}
    require({path:digest(data) for path,data in raw.items()}==scope["sources"], "frozen actual source hashes")
    api,d248,d249,verifier = [namespace(path,raw[path],meter) for path in (D246,D248,D249,CHECKER)]
    originals_name = "evidence/validation/D251_ADAPTIVE_BANKS/ORIGINALS.json"
    frozen = json_source(raw[originals_name])
    require(frozen["schema"]=="lcl.d251.fixed-originals.v1" and len(frozen["cases"])==18, "fixed roster")
    registry = json_source(raw[CAP_TARGETS])["types"]
    catalog = {tuple(tuple(sorted(side)) for side in entry["cap"]):entry["id"] for entry in registry}
    require(len(catalog)==336, "archived cap identity map")
    inventory = json_source(raw[CAP_RECORDS+"INVENTORY.json"])
    opened = {}

    def archive(name):
        require(name in inventory and Path(name).name==name, "archived cap path")
        path = CAP_RECORDS+name
        if path not in opened:
            body = meter.read(path)
            binding = {"bytes":len(body),"sha256":digest(body)}
            require(binding==inventory[name], "archived cap record raw identity")
            opened[path] = binding
            return json_source(body)
        body = meter.read(path)
        require(digest(body)==opened[path]["sha256"], "stable archived cap bytes")
        return json_source(body)

    fixture = d249["index_rows"](api["UNIT_SHARED"])
    adverse_results = adverse(fixture,meter.charge)
    result = {}
    for case in frozen["cases"]:
        require(case["id"] not in result, "duplicate case ID")
        result[case["id"]] = construct(case,api,d248,d249,catalog,archive,verifier["verify_certificate"],meter)
    require(meter.checks==36, "complete fixed identity checks")
    payload = canonical({"schema":"lcl.d251.fixed-verification.v1", "cases":result,
                         "adverse":adverse_results, "archive_bindings":opened, "frozen_originals":digest(raw[originals_name]),
                         "scope_sha256":digest(meter.read(scope_name))})+b"\n"
    require(len(payload) <= 10_000_000, "fixed output ceiling")
    meter.charge(1+len(payload)//32)
    with (HERE/"FIXED_001.json").open("xb") as stream:
        stream.write(payload)
    print(json.dumps(meter.summary(len(payload)) | {"sha256":digest(payload),"cases":len(result)}))


if __name__ == "__main__":
    main()
