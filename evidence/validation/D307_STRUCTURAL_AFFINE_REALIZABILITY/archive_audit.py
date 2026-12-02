"""Independent literal D307 archive audit, without project or solver imports."""

from collections import Counter
from hashlib import sha256
from fractions import Fraction
import json
from pathlib import Path
import sys
from time import perf_counter, process_time


E = Path(__file__).resolve().parent
ROOT = E.parents[2]
START_WALL, START_CPU = perf_counter(), process_time()
TOTAL = Counter()


def need(ok, why):
    if not ok:
        raise ValueError(why)


def charge(n=1):
    TOTAL["events"] += n
    need(TOTAL["events"] <= 12_000_000 and perf_counter() - START_WALL < 600
         and process_time() - START_CPU < 400, "independent audit bound")


def read(path, expected=None, size=None):
    n = path.stat().st_size
    TOTAL["input_bytes"] += n
    need(TOTAL["input_bytes"] <= 512 * 1024**2, "audit input budget")
    charge(1 + n // 64)
    raw = path.read_bytes()
    h = sha256(raw).hexdigest()
    need(n == len(raw) and (expected is None or expected == h) and (size is None or size == n),
         "exact raw archive identity: " + str(path))
    return json.loads(raw), h


def digest(graph):
    stable = dict(vertices=sorted(graph["vertices"]), edges=sorted(sorted(e) for e in graph["edges"]))
    return sha256(json.dumps(stable, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def literal_graphs(case, name, names, edges, q):
    [g] = case["goals"]
    row = g["row"]
    pools = {u: [f"leaf:{u}:{i}" for i in range(1, 1 + k)] for u, k in zip(names, q, strict=True)}
    vertices = names + [a for u in names for a in pools[u]]
    links = edges + [[u, a] for u in names for a in pools[u]]
    spectrum = dict(vertices=vertices, edges=links)
    charge(len(vertices) + len(links))
    need(case["core"] == names and case["edges"] == edges and g["quota"] == list(q) and g["pools"] == pools
         and row["graph"] == spectrum and row["digest"] == digest(spectrum) and row["case"] == name,
         "literal original and named host pools")
    p = row["reverse_map"]
    r = row["reversed"]
    need(set(p) == set(vertices) and len(set(p.values())) == len(vertices) and set(p.values()) == set(r["vertices"])
         and {frozenset(p[u] for u in a) for a in links} == set(map(frozenset, r["edges"]))
         and row["reverse_spine"] == [p[u] for u in reversed(case["spine"])] and digest(r) == row["reverse_digest"],
         "literal original reversal and actual incidences")


def endpoint(case, h, certificate):
    [g] = case["goals"]
    row = g["row"]
    actual = row["graph"]
    m = len(actual["edges"])
    core = case["core"]
    need(certificate["case"] == row["case"] and certificate["original_digest"] == row["digest"]
         and certificate["reverse_digest"] == row["reverse_digest"], "certificate actual original identity")
    result = dict(zip(core, h, strict=True))
    old = {abs(result[u] - result[v]) for u, v in case["edges"]}
    charge(len(core) + len(old))
    for item in certificate["allocation"]:
        charge()
        u, v, x, d = (item[k] for k in ("host", "leaf", "label", "difference"))
        need(u in g["pools"] and v in g["pools"][u] and v not in result and type(x) is type(d) is int
             and d == abs(result[u] - x) and d not in old, "literal original leaf host/weight receipt")
        result[v] = x
        old.add(d)
    rev = {row["reverse_map"][v]: m - f for v, f in result.items()}
    need(result == certificate["labels"] and rev == certificate["reversed_complement"], "exact original mapping")
    for graph, labels in ((actual, result), (row["reversed"], rev)):
        charge(2 * m + 1)
        need(set(labels) == set(graph["vertices"]) and len(labels) == m + 1 and
             all(type(x) is int for x in labels.values()) and set(labels.values()) == set(range(m + 1)) and
             sorted(abs(labels[u] - labels[v]) for u, v in graph["edges"]) == list(range(1, m + 1)),
             "ordinary exact palettes on literal original/reversal")
        TOTAL["named_labelings"] += 1
        TOTAL["named_differences"] += m


def artifact(folder, expected, freeze):
    a, _ = read(folder / "archive.json", expected)
    need(a["status"] == "PASS" and a["freeze"] == freeze and a["stats"]["active"] == 0
         and a["stats"]["lifetime"] == 1 and a["commit_caps"] == [512 * 1024**2] * 2, "native archive closure")
    path = folder / "receipt.json"
    if a["receipt"] is None:
        need(not path.exists(), "unsealed adverse native lifecycle")
        return None
    r, _ = read(path, a["receipt"])
    need(r["status"] == "PASS" and r["freeze"] == freeze and set(r["bindings"]) ==
         {"admission.json", "native-admission-observations.json", "RESULT.json"} and
         r["accounting_scope"] == "snapshot before this final receipt write", "exact receipt scope")
    outputs = {n: read(folder / n, rec["sha256"], rec["bytes"])[0] for n, rec in r["bindings"].items()}
    last = path.stat().st_size
    return outputs["RESULT.json"], dict(events=r["events"] + 1 + last // 64,
                                        input_bytes=r["input_bytes"], output_bytes=r["output_bytes"] + last,
                                        receipt_write_events=1 + last // 64, protected_calls=r["named_evaluations"],
                                        native_cpu=(a["stats"]["user"] + a["stats"]["kernel"]) / 10**7 + a["supervisor_cpu"],
                                        native_wall=a["wall_seconds"], peak_process=a["peak_commit"][0])


def slot(x, m):
    return (0, x) if x <= m - x else (1, m - x)


def seam(case, result, forced):
    f = result["core"]
    m = len(case["goals"][0]["row"]["graph"]["edges"])
    B, cut = case["B"], case["seam"]
    a = case["core"].index(case["root"])
    need(all(type(x) is int and min(x, m - x) <= B for x in f) and 0 in f, "independent endpoint band")
    expected = []
    for x in range(1, m + 1):
        charge()
        r = min(x, m - x)
        if cut - B < r <= cut + B:
            d = abs(x - f[a])
            dr = min(d, m - d)
            if (r <= cut) != (dr <= cut):
                expected.append((slot(x, m), slot(d, m)))
    actual = []
    for entry in result["allocation"]:
        charge()
        x, d, u = (entry[z] for z in ("label", "difference", "host"))
        src, dst = slot(x, m), slot(d, m)
        need(abs(src[1] - dst[1]) <= B, "literal folded arc bound")
        if forced and cut - B < src[1] <= cut + B:
            need(u == case["root"], "literal independent forced source window")
        if (src[1] <= cut) != (dst[1] <= cut):
            need(u == case["root"], "only anchor at exact crossing")
            actual.append((src, dst))
    declared = [(tuple(x), tuple(d)) for x, d in result["mask"]]
    need(sorted(actual) == sorted(expected) == declared, "independent exact crossing pattern")
    TOTAL["crossings"] += len(actual)


def originals():
    rows, orig = read(E / "ORIGINALS.json")
    cfg, method = read(E / "CONFIG.json")
    need(cfg["roster"] == [r["key"] for r in rows] == ["X1", "X2", "X3", "X4"] and
         cfg["literal_width"] == 64 and cfg["system"] == dict(events=2_000_000, rows=100_000, live=20_000, bits=4096),
         "exact frozen method/ceilings")
    geometry = (
        ("", [], [2, 0, 0, 0, 2], ["v0", "v4"], 1024, [6, 6]),
        ("", [], [2, 0, 1, 0, 2], ["v0", "v4"], 1025, [7, 7]),
        ("a", [["v2", "a"]], [2, 0, 0, 0, 2, 1], ["v0", "v4"], 1024, [8, 8]),
        ("a0 a1", [["v2", "a0"], ["v2", "a1"]], [1, 0, 0, 0, 2, 1, 2], ["v0", "v4", "a0"], 1024, [11, 10, 11]),
    )
    for face, (extra, children, listed, roots, m, demands) in zip(rows, geometry, strict=True):
        spine = "v0 v1 v2 v3 v4".split()
        core = spine + extra.split()
        edges = [["v0", "v1"], ["v1", "v2"], ["v2", "v3"], ["v3", "v4"], *children]
        deg = Counter(v for pair in edges for v in pair)
        blocked = {v for v, quota in zip(core, listed, strict=True) if quota == 0 and deg[v] % 2 == 0}
        need([a["root"] for a in face["branches"]] == roots and m == 1024 + (len(edges) + sum(listed)) % 2,
             "registry and root parity")
        for spec, r, b in zip(face["branches"], roots, demands, strict=True):
            q = listed.copy()
            i = core.index(r)
            q[i] = m - b
            literal_graphs(spec, face["key"] + "-" + r, core, edges, q)
            neighbor, = (next(v for v in edge if v != r) for edge in edges if r in edge)
            need(deg[r] == 1 and neighbor in blocked and spec["growing"] == roots and spec["listed"] == listed
                 and spec["spine"] == spine, "no marked path between any actual grow pair")
            retained_graph(spec, b)
    return rows, orig, method


def retained_graph(spec, b):
    [goal] = spec["goals"]
    root_pool = set(goal["pools"][spec["root"]])
    graph = goal["row"]["graph"]
    kept = [v for v in graph["vertices"] if v not in root_pool]
    edges = [edge for edge in graph["edges"] if all(v not in root_pool for v in edge)]
    charge(len(graph["vertices"]) + len(graph["edges"]))
    need(spec["retained"] == dict(vertices=kept, edges=edges, b=b) and len(edges) == b and len(kept) == b+1,
         "separate literal retained tree by removing root leaf names only")


def formal(spec, obj):
    book = spec["retained"]
    r = spec["root"]
    names = obj["retained_names"]
    n = len(names)
    need(obj["branch"] == spec["key"] and names[0] == r and set(names) == set(book["vertices"]) and len(set(names)) == n,
         "formal physical identity and root first")
    K, z = obj["slopes"], obj["offsets"]
    W = 1 + max(map(abs, z))
    eta = (book["b"] + spec["listed"][spec["core"].index(r)]) % 2
    minimum = max(16 * W, book["b"] + spec["listed"][spec["core"].index(r)])
    minimum += (eta-minimum) % 2
    [goal] = spec["goals"]
    m = goal["row"]["order"] - 1
    evaluated = m if W <= 64 else minimum
    need(0 == K[0] == z[0] and obj["B"] == W and obj["eta"] == eta == m % 2
         and obj["minimum_m"] == minimum and obj["threshold_m"] == evaluated
         and all(type(k) is type(t) is int and k in (0, 1, 2) and (k != 2 or t <= 0)
                 and (k != 0 or i == 0 or t > 0) for i, (k,t) in enumerate(zip(K,z,strict=True)))
         and len(K) == len(z) == n and len(set(zip(K,z,strict=True))) == n,
         "formal affine normal form and exact evaluated scale")
    ix = {v:i for i,v in enumerate(names)}
    need(all(K[ix[v]] in (0,2) for v in spec["core"]) and any(K[ix[v]] == 2 for v in spec["growing"]),
         "actual core slopes and available marked buffer")
    signed = obj["assignment"]
    owners = set()
    T = evaluated // 2
    h = [s*T+v for s,v in zip(K,z,strict=True)]
    weights = []
    for e, (u,v,p) in zip(book["edges"], signed, strict=True):
        charge(4)
        need(all(type(i) is int and 0 <= i < n for i in (u,v,p)) and {names[u],names[v]} == set(e)
             and p not in owners and p > 0 and v > 0 and (u > 0 or p == v)
             and K[v]-K[u] == K[p] and z[v]-z[u] == z[p] and h[v]-h[u] == h[p] > 0,
             "separately checked signed coefficient and actual named edge")
        owners.add(p)
        weights.append(h[v]-h[u])
    need(owners == set(range(1,n)) and set(weights) == set(h[1:]) and len(set(h)) == n,
         "exact retained equal palettes")
    lin = obj["linear"]
    if not lin.get("given"):
        d = lin["dimension"]
        forms = [[Fraction(num,den) for num,den in row] for row in lin["kernel"]]
        x = [Fraction(a,b) for a,b in lin["low_point"]]
        t, eps, shift = lin["direction_t"], Fraction(*lin["epsilon"]), Fraction(*lin["high_shift"])
        need(type(t) is int and t >= 0 and len(x) == d and len(forms) == n and all(len(row)==d for row in forms),
             "exact rational receipt dimensions")
        combo = [a + eps*t**i for i,a in enumerate(x)]
        for u,v,p in signed:
            charge(d)
            need(all(a-b == c for a,b,c in zip(forms[v],forms[u],forms[p],strict=True)), "receipt kernel in nullspace")
        for i, row in enumerate(forms):
            charge(d)
            y = sum(a*b for a,b in zip(row,combo,strict=True)) + shift*K[i]
            need(y * lin["denominator"] == z[i] * lin["common_factor"], "replayed rational perturbation, scale and primitive integer")
        need(all(sum(a*b for a,b in zip(row,x,strict=True)) >= 1
                 for i,row in enumerate(forms) if i and K[i] == 0), "actual feasible low point")
    core = [slot(h[ix[v]], evaluated) for v in spec["core"]]
    rpos = spec["core"].index(r)
    growers = {spec["core"].index(v) for v in spec["growing"]}
    high = [i for i,role in enumerate(core) if i in growers and role[0] == 1]
    buffer = high[0]
    op = [i for i in growers if i != rpos and i not in high]
    c = [0]*len(core)
    c[rpos] = 2*W + sum(core[i][1] for i in high) + len(op)*core[buffer][1]
    c[buffer] = sum(abs(core[buffer][1]-core[i][1]) + 1 + core[buffer][1] for i in op)
    q = goal["quota"].copy()
    q[rpos] = evaluated-book["b"]
    need(c == obj["overhead"] and obj["threshold"] == [q0+2*x for q0,x in zip(q,c,strict=True)]
         and obj["buffer"] == spec["core"][buffer] and not any(c[i] for i in range(len(c)) if i not in growers),
         "selected growth retaining every fixed quota")
    cert = obj["literal"]
    if W <= 64:
        adapted = spec | {"B": W, "seam": 4*W}
        need(cert["core"] == [h[ix[v]] for v in spec["core"]] and
             all(cert["labels"][name] == h[i] for i,name in enumerate(names)),
             "original label receipt preserves every affine retained name")
        endpoint(adapted, cert["core"], cert)
        seam(adapted, cert, True)
        need(obj["threshold"] == cert["threshold"] and cert["mask"] == [], "independent threshold and empty seam")
    else:
        need(cert is None, "wide formal positive has no enlarged original")
    TOTAL["retained_edges"] += len(weights)
    TOTAL["formal_systems"] += 1


def fixed():
    path = E / "qualification-001"
    qual,_ = read(path / "QUALIFIED.json")
    rows,_ = read(path / "ORIGINALS.json")
    binding, seal = read(path / "FREEZE.json", qual["freeze"])
    need(binding["phase"] == "fixed" and len(rows) == 8, "disjoint fixed freeze")
    results, accounts = artifact(path / "fixed-001", qual["archives"]["fixed"], seal)
    for mode in ("stale", "interrupted"):
        need(artifact(path / (mode + "-001"), qual["archives"][mode], seal) is None, "native adverse lifecycle")
    obs,_ = read(path / "interrupted-001/unsealed.json")
    need(obs == {"promoted":False}, "unsealed interrupted output preserved")
    for start, end, quotas, old, grown, new_t in (
        ("F96","F126",[117,0,0,6],96,126,{27,28,97,96}),
        ("F97","F129",[120,0,0,6],97,129,{27,28,99,98}),
    ):
        ctrl = results["supplied"][start]
        small, large = rows[start], rows[end]
        core = ["r","p","u","t"]
        edges = [["r","p"],["p","u"],["u","t"]]
        literal_graphs(small,start,core,edges,[old-5,0,0,2])
        literal_graphs(large,end,core,edges,quotas)
        formal(small,ctrl["begin"])
        c = ctrl["grown"]
        endpoint(large,c["core"],c)
        got = {a["label"] for a in c["allocation"] if a["host"] == "t" and a["leaf"] not in ("leaf:t:1","leaf:t:2")}
        need(got == new_t and c["labels"]["leaf:t:1"] == c["core"][-1] - 2 and
             c["labels"]["leaf:t:2"] == (c["core"][-1] // 2), "independent physical growth receipts")
        for cut in ctrl["splice"]["outer_cuts"]:
            seam(large | {"seam":cut}, c | {"mask":[]}, False)
    wide = results["formal_wide"]
    formal(rows["F1024"],wide)
    need(wide["B"] == 401 and wide["literal"] is None, "independent fixed formal outside literal width")
    formal(rows["F1024"],results["production"]["certificate"])
    need(results["arithmetic"]["reverse_point"] == [[1,1],[3,2]] and results["structure"]["P3"]["marked"] is False
         and all(results["structure"][k]["marked"] is True for k in ("OddPath","TwoOffPath"))
         and len(results["capped"]["capped_systems"]) == 4 and results["shared"]["shared_cap"] == "proposals",
         "actual exact arithmetic, structural and prospective stop results")
    return dict(fixed_groups=results["fixed_groups"], worker=accounts, production=results["production"]["counters"])


def results():
    rows, orig, method = originals()
    stage = E / "science-001"
    cfg, freeze = read(stage / "FREEZE.json")
    need(cfg["originals"] == orig and cfg["method"] == method, "exact original and method admitted")
    read(stage / "ORIGINALS.json", orig)
    read(stage / "CONFIG.json", method)
    outer,_ = read(E/"OUTER-SCIENCE.json")
    ctl,_ = read(stage/"CONTROLLER.json")
    need(ctl["starts"] == 4 and ctl["freeze"] == freeze and outer["native"]["lifetime"] == 5
         and outer["native"]["active"] == 0 and outer["commit_caps"] == [512*1024**2,1024**3], "native batch and drain")
    out = {}
    for spec in rows:
        key = spec["key"]
        response, worker = artifact(stage/("science-"+key),ctl["archives"][key],freeze)
        counter = response["counters"]
        cap = dict(events=795_000_000,proposals=2_000_000,systems=500_000,rows=5_000_000,generated=8_000_000,expanded=8_000_000)
        need(all(0 <= counter[k] <= n for k,n in cap.items()), "actual face counters")
        pat = response["streams"]
        size = sum(r.get("patterns",0) for r in response["roots"].values())
        steps = sum(v[0] for v in pat.values())
        sys_seen = sum(r.get("system",0) for r in response["roots"].values())
        need(0 <= counter["systems"]-sys_seen <= 1 and counter["proposals"]+counter["systems"] >= size+steps,
             "charged pattern and suspended signed stream counts")
        capped = [json.loads(x) for x in response["capped_systems"]]
        need(all(c["pattern"] in pat and c["rows"] <= 100_000 and c["events"] <= 2_000_000 and
                 c["peak_rows"] <= 20_000 for c in capped), "literal capped local systems")
        parent = ctl["case_checks"][key]
        need(parent["cpu_seconds"] < 3590 and parent["wall_seconds"] < 7190 and worker["events"]+parent["parent"]["events"] <= 800_000_000
             and worker["input_bytes"]+parent["parent"]["input_bytes"] <= 512*1024**2
             and worker["output_bytes"]+parent["parent"]["output_bytes"] <= 64*1024**2,
             "combined measured native case limits")
        obj = response["certificate"]
        need(response["status"] == ("PROVISIONAL_SUPPLIED" if obj is not None else "INCOMPLETE"), "actual disposition")
        if obj is not None:
            branch = next(b for b in spec["branches"] if b["key"] == obj["branch"])
            formal(branch, obj)
        out[key] = dict(status=response["status"], scope=response["scope"], cap=response["shared_cap"], counters=counter,
                        roots=response["roots"], capped=len(capped), worker=worker,
                        branch=None if obj is None else obj["branch"],
                        width=None if obj is None else obj["B"],
                        literal=obj is not None and obj["literal"] is not None,
                        threshold=None if obj is None else obj["threshold"],
                        threshold_m=None if obj is None else obj["threshold_m"])
    return dict(provisional=out)


def main():
    need(Path.cwd() == ROOT and Path(sys.executable).resolve() == ROOT / ".venv/d269-runtime/python.exe", "actual audit checkout")
    [mode] = sys.argv[1:]
    if mode == "roster":
        rows, seal, method = originals()
        branches = [b for obj in rows for b in obj["branches"]]
        out = dict(keys=[r["key"] for r in rows], goals=len(rows), branches=len(branches), originals=seal, method=method,
                   max_order=max(b["goals"][0]["row"]["order"] for b in branches),
                   retained_max=max(b["retained"]["b"] for b in branches))
    else:
        need(mode in ("fixed", "results"), "exact audit scope")
        out = fixed() if mode == "fixed" else results()
    out.update(status="PASS", metrics=dict(TOTAL), cpu_seconds=process_time()-START_CPU,
               wall_seconds=perf_counter()-START_WALL)
    data = (json.dumps(out, indent=2) + "\n").encode()
    need(len(data) <= 2*1024**2, "bounded audit write")
    with (E/("AUDIT_"+mode.upper()+".json")).open("xb") as dest:
        dest.write(data)
    print(mode, out["status"], out["metrics"])


if __name__ == "__main__":
    main()
