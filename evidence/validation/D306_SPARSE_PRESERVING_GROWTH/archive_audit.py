"""Independent literal D306 archive audit, without project or solver imports."""

from collections import Counter
from hashlib import sha256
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
    need(TOTAL["events"] <= 2_000_000 and perf_counter() - START_WALL < 200
         and process_time() - START_CPU < 100, "independent audit bound")


def read(path, expected=None, size=None):
    n = path.stat().st_size
    TOTAL["input_bytes"] += n
    need(TOTAL["input_bytes"] <= 64 * 1024**2, "audit input budget")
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


def thresholds(case, receipt):
    [g] = case["goals"]
    m = len(g["row"]["graph"]["edges"])
    q = g["quota"]
    roles = [slot(x, m) for x in receipt["core"]]
    a = case["core"].index(case["root"])
    need((receipt["root"], receipt["cut"], receipt["B"]) == (case["root"], case["seam"], case["B"]),
         "literal claimed anchor, cut and band width")
    active = [i for i, v in enumerate(case["core"]) if v in case["growing"] and q[i] > 0]
    opposite = [i for i in active if roles[i][0] != roles[a][0]]
    same = [i for i in active if i != a and i not in opposite]
    need(bool(opposite), "actual mixed active support")
    w = opposite[0]
    B = case["B"]
    p = [0] * len(roles)
    delta = abs(roles[a][1] - roles[w][1])
    p[a] = 2 * B + sum(abs(roles[a][1] - roles[i][1]) for i in opposite) + delta * len(same)
    p[w] = sum(abs(roles[w][1] - roles[i][1]) + delta + 1 for i in same)
    need(receipt["threshold"] == [x + 2 * z for x, z in zip(q, p, strict=True)] and receipt["overhead"] == p
         and receipt["buffer"] == case["core"][w] and receipt["columns_at_zero_increment"] == sum(p)
         and [tuple(x) for x in receipt["types"]] == roles, "literal threshold vector and actual opposite buffer")


def originals():
    saved, orig = read(E / "ORIGINALS.json")
    cfg, method = read(E / "CONFIG.json")
    specs = {
        "N1": ("v0 v1 v2 v3 v4 v5 a b", "v2:a v3:b", 6, (1,0,1,0,0,2,1,2), ("v0","v5"), 256),
        "N2": ("v0 v1 v2 v3 v4 v5 v6 a0 a1 b", "v2:a0 v2:a1 v4:b", 7, (2,0,0,1,0,0,1,2,1,1), ("v0","v6"), 321),
        "N3": ("v0 v1 v2 v3 v4 v5 v6 v7 a0 a1 b0", "v2:a0 v2:a1 v5:b0", 8,
               (2,0,0,1,0,0,0,1,2,1,2), ("v0","v7","a0"), 353),
        "N4": ("v0 v1 v2 v3 v4 v5 v6 a0 a1 b0 b1", "v2:a0 v2:a1 v4:b0 v4:b1", 7,
               (1,0,0,2,0,0,2,1,1,2,3), ("v0","v6","a0","b0"), 352),
    }
    need(cfg["roster"] == [r["key"] for r in saved] == list(specs) and cfg["local_events"] == 5_000_000 and
         cfg["local_expanded"] == 100_000, "exact frozen method")
    for face in saved:
        key = face["key"]
        names, extras, n, listed, roots, m = specs[key]
        names = names.split()
        edges = [[names[i], names[i+1]] for i in range(n - 1)] + [x.split(":") for x in extras.split()]
        s, B = len(edges), 2 * len(edges) + 2
        degrees = Counter(u for e in edges for u in e)
        need(m == 16 * B + (s + sum(listed)) % 2 and face["listed"] == list(listed) and
             face["growing"] == [r["root"] for r in face["branches"]] == list(roots) and
             all(listed[i] > 0 for i, u in enumerate(names) if degrees[u] == 1), "registered physical support")
        for row in face["branches"]:
            r = row["root"]
            neighbor, = (v if u == r else u for u, v in edges if r in (u, v))
            need(degrees[r] == 1 and degrees[neighbor] % 2 == 0 and listed[names.index(neighbor)] == 0,
                 "literal first high neighbor lacks required midpoint")
            q = list(listed)
            q[names.index(r)] += m - s - sum(q)
            literal_graphs(row, key + "-" + r, names, edges, q)
            need(row["B"] == B and row["seam"] == 4*B and row["spine"] == names[:n] and
                 row["growing"] == list(roots), "registered literal grow set, width, cut and spine")
            charge(4 * len(names) + len(edges))
    return saved, orig, method

def affine_audit(case, rec):
    [goal] = case["goals"]
    m, B = goal["row"]["order"] - 1, case["B"]
    T, eta = divmod(m, 2)
    f, names = rec["core"], case["core"]
    r = names.index(case["root"])
    H = max(f)
    need((rec["T"], rec["eta"]) == (T, eta) and T >= 8 * B and all(type(x) is int for x in f)
         and f[r] == 0 and len(f) == len(set(f)) and any(set(edge) == {names[r], names[f.index(H)]}
                                                         for edge in case["edges"]), "actual scale and maximum-core adjacency")

    def expression(number):
        if number <= 2 * B:
            return (0, number)
        if number <= T + 2 * B + 1:
            return (1, number - T)
        return (2, number - 2 * T)

    core_labels = [expression(x) for x in f]
    location = dict(zip(names, f, strict=True))
    core_weights = [abs(location[u] - location[v]) for u, v in case["edges"]]
    spectrum = [expression(x) for x in core_weights]
    need(list(map(tuple, rec["core_expr"])) == core_labels and list(map(tuple, rec["weight_expr"])) == spectrum
         and rec["weights"] == core_weights and len(set(spectrum)) == len(core_weights)
         and all(x > 0 for x in core_weights), "literal affine core and distinct actual edge magnitudes")
    A, S = set(core_labels) - {(0, 0)}, set(spectrum)
    quota = goal["quota"].copy()
    route = []
    for kind, pivot, lx, dx, host in rec["affine_route"]:
        charge(2 + len(A) + len(S))
        x, d = tuple(lx), tuple(dx)
        need(len(x) == len(d) == 2 and all(type(k) is int for k in (*x, *d)) and type(host) is int
             and 0 <= host < len(f) and host != r and quota[host] > 0, "literal nonroot color and affine types")
        if kind == "label":
            need(x == tuple(pivot) and x in S - A, "literal label-defect branch")
        elif kind == "weight":
            need(d == tuple(pivot) and d in A - S, "literal weight-defect branch")
        else:
            need(kind == "host" and type(pivot) is int and pivot == host and A == S, "equality then host branch")
        y = x[0] * T + x[1]
        w = abs(y - f[host])
        need((x[0] == 0 and 1 <= y <= 2 * B) or (x[0] == 2 and m - 2 * B <= y <= m)
             or (x[0] == 1 and T - 2 * B <= y <= T + 2 * B), "exact nonroot affine source menu")
        need(y > 0 and w > 0 and x not in A and d not in S and expression(w) == d,
             "exact distinct old/new affine palettes and absolute edge magnitude")
        A.add(x)
        S.add(d)
        quota[host] -= 1
        route.append((names[host], y, w))
    byte_route = [(row["host"], row["label"], row["difference"]) for row in rec["allocation"] if row["host"] != names[r]]
    roots = [row for row in rec["allocation"] if row["host"] == names[r]]
    need(A == S and all(k == 0 for i, k in enumerate(quota) if i != r) and route == byte_route
         and len(roots) == quota[r] and all(x["label"] == x["difference"] for x in roots),
         "exact final affine closure and literal remaining root names")
    endpoint(case, f, rec)
    seam(case, rec, True)
    thresholds(case, rec)
    TOTAL["affine_nonroot_receipts"] += len(route)
    TOTAL["root_receipts"] += len(roots)
    TOTAL["thresholds"] += 1


def fixed():
    q = E / "qualification-002"
    qual, _ = read(q / "QUALIFIED.json")
    cases, _ = read(q / "ORIGINALS.json")
    conf, seal = read(q / "FREEZE.json", qual["freeze"])
    need(conf["phase"] == "fixed" and len(cases) == 9, "separate actual fixed freeze")
    repaired, acct = artifact(q / "fixed-002", qual["archives"]["fixed"], seal)
    old = E / "qualification-001"
    first_qual, _ = read(old / "QUALIFIED.json")
    first_rows, _ = read(old / "ORIGINALS.json", conf["originals"])
    need(first_rows == cases and set(repaired["supplied"]) == {"F112"}, "unchanged fixed roster and affected-only rerun")
    only, original_acct = artifact(old / "fixed-001", first_qual["archives"]["fixed"], first_qual["freeze"])
    need(repaired["supplied"]["F112"] == only["supplied"]["F112"], "unchanged literal F112 through fresh admission")
    only["supplied"]["F112"] = repaired["supplied"]["F112"]
    for mode in ("stale", "interrupted"):
        need(artifact(q / (mode + "-002"), qual["archives"][mode], seal) is None, "adverse native lifecycle")
    cut, _ = read(q / "interrupted-002" / "unsealed.json")
    need(cut == {"promoted": False}, "retained interrupted incomplete publication")
    fixtures = {
        "F96": (["r", "p", "w"], [92, 1, 1], [122, 1, 5], [0, 96, 92], [120, 1, 1], 130, {27, 28, 98, 99}),
        "F97": (["r", "p", "w"], [93, 1, 1], [123, 1, 3], [0, 96, 92], [123, 1, 1], 129, {26, 98}),
        "F112": (["r", "p", "w", "z"], [106, 1, 1, 1], [154, 1, 17, 7], [0, 112, 108, 2],
                  [150, 1, 15, 1], 182,
                  {38, 140} | (set(range(43, 53)) - {47, 48, 49}) |
                  {182 - r for r in set(range(47, 57)) - {49, 50, 51}}),
    }
    need(set(only["supplied"]) == set(fixtures), "literal fixed positive roster")
    for key, (names, q0, q1, h0, threshold, size, new_w) in fixtures.items():
        case, big = cases[key], cases[key + "-grown"]
        edges = [[u, v] for u, v in zip(names[:-1], names[1:], strict=True)]
        literal_graphs(case, key, names, edges, q0)
        literal_graphs(big, key + "-grown", names, edges, q1)
        rec = only["supplied"][key]
        base, grown = rec["base"], rec["grown"]
        need(base["core"] == h0 and base["threshold"] == threshold and big["goals"][0]["row"]["order"] == size + 1
             and q0[1] == q1[1] == 1, "literal fixed operand, band threshold and fixed host demand")
        endpoint(case, h0, base)
        seam(case, base, True)
        thresholds(case, base)
        endpoint(big, grown["core"], grown)
        old = case["goals"][0]["pools"]
        by_name = {a["leaf"]: a for a in grown["allocation"]}
        need({a["label"] for a in by_name.values() if a["host"] == "w" and a["leaf"] not in old["w"]} == new_w,
             "independently predicted direct and remaining buffer sources")
        if key == "F112":
            need({a["label"] for a in by_name.values() if a["host"] == "z" and a["leaf"] not in old["z"]} ==
                 {47, 48, 49, 131, 132, 133}, "independent two-stage buffer source inventory")
        cols = (size + 1 - case["goals"][0]["row"]["order"]) // 2
        for arc in base["allocation"]:
            name, label = arc["leaf"], arc["label"]
            lane, radial = slot(label, size - 2 * cols)
            moved = radial + (cols if radial > case["seam"] else 0)
            exact = moved if lane == 0 else size - moved
            need(by_name[name]["host"] == arc["host"] and by_name[name]["label"] == exact,
                 "same actual old leaf and transported source")
        cuts = [case["seam"], case["seam"] + cols]
        need(rec["splice"]["outer_cuts"] == cuts and rec["splice"]["columns"] == cols, "literal guard cuts")
        for at in cuts:
            seam(big | {"seam": at}, grown | {"mask": []}, False)
        item = only["arithmetic"][key]
        f = {(names[v] if type(v) is int else v): x for v, x in item["coordinates"]}
        allowed = big["goals"][0]["row"]["graph"]["edges"]
        used = [e for e in allowed if set(e) <= set(f)]
        charge(len(allowed) + len(f))
        need(len(used) + 1 == len(f) and f["r"] == 0 and len(set(f.values())) == len(f) and
             len([v for v in f if v.startswith("leaf:p:")]) == 1 and item["m"] >= 16 * item["B"] and
             item["m"] % 2 == size % 2 and sorted(abs(f[u]-f[v]) for u, v in used) == sorted(x for x in f.values() if x),
             "independent rational arithmetic on actual retained names, no root expansion")
    small = only["searched"]
    r = next(s for s in cases["Fsmall"]["branches"] if s["key"] == small["winner"])
    affine_audit(r, small["certificate"])
    need(len(only["local_depth"]["capped_allocations"]) >= 2 and
         len(only["local_events"]["capped_allocations"]) >= 2 and
         only["shared_schedule"]["shared_cap"] == "proposals" and
         {p["root"]: p["attempts"] for p in only["shared_schedule"]["patterns"].values()} == {"r": 1, "w": 1},
         "executed local limits and two-root shared continuation")
    return dict(worker=acct, initial_worker=original_acct, fixture_groups=only["fixed_groups"],
                repaired_groups=repaired["fixed_groups"], footprint=small["counters"],
                scope="fixed actual physical splice, rational arithmetic, exact affine and native controls")

def results():
    originals_rows, orig, method = originals()
    stage = E / "science-001"
    conf, freeze = read(stage / "FREEZE.json")
    need(conf["originals"] == orig and conf["method"] == method, "exact admitted roster and method")
    read(stage / "ORIGINALS.json", orig)
    read(stage / "CONFIG.json", method)
    controller, _ = read(stage / "CONTROLLER.json") if (stage / "CONTROLLER.json").is_file() else (None, None)
    outer, _ = read(E / "OUTER-SCIENCE.json")
    if controller:
        need(controller["starts"] == 4 and controller["freeze"] == freeze and outer["native"]["lifetime"] == 5
             and outer["native"]["active"] == 0 and outer["commit_caps"] == [512 * 1024**2, 1024**3],
             "exact native batch and drain")
    report = {}
    for spec in originals_rows:
        key = spec["key"]
        folder = stage / ("science-" + key)
        if not (folder / "archive.json").is_file():
            report[key] = dict(status="INCOMPLETE" if folder.exists() else "UNVISITED")
            continue
        result, worker = artifact(folder, controller["archives"][key] if controller else None, freeze)
        n = result["counters"]
        need(n["proposals"] <= 4_000_000 and n["allocations"] <= 80_000 and n["generated"] <= 8_000_000
             and n["expanded"] <= 8_000_000 and n["events"] <= 595_000_000 and worker["events"] <= 599_000_000,
             "literal recorded case ceilings")
        if controller:
            parent = controller["case_checks"][key]
            need(parent["cpu_seconds"] < 1790 and parent["wall_seconds"] < 2690 and
                 worker["events"] + parent["parent"]["events"] <= 600_000_000 and
                 worker["input_bytes"] + parent["parent"]["input_bytes"] <= 512 * 1024**2 and
                 worker["output_bytes"] + parent["parent"]["output_bytes"] <= 32 * 1024**2, "observed combined limits")
        patterns = result["patterns"]
        visited = sum(x["attempts"] for x in patterns.values())
        resolved = sum(sum(x["outcomes"].values()) for x in patterns.values())
        need(0 <= n["proposals"] - len(patterns) - visited <= 1 and 0 <= visited - resolved <= 1,
             "literal proposal accounting and at most one hot in-flight placement")
        running = [p["attempts"] for p in patterns.values() if not p["done"]]
        need(not running or max(running) - min(running) <= 1, "recorded fair offset-attempt interleaving")
        capped = result["capped_allocations"]
        need(len(capped) == sum(p["outcomes"].get("allocation INCOMPLETE", 0) for p in patterns.values())
             and all(x["events"] <= 5_000_000 and x["expanded"] <= 100_000 and
                     x["attempt"] <= patterns[x["pattern"]]["attempts"] for x in capped), "literal local-cap dispositions")
        TOTAL["allocation_incomplete"] += len(capped)
        rec = result["certificate"]
        need(result["status"] == ("PROVISIONAL_SUPPLIED" if rec is not None else "INCOMPLETE"),
             "truthful restricted Dispositions")
        if rec is not None:
            branch = next(r for r in spec["branches"] if r["key"] == result["winner"] and r["root"] == rec["root"])
            affine_audit(branch, rec)
        report[key] = dict(status=result["status"], reason=result["reason"], counters=n,
                           completed_call_misses=sum(p["outcomes"].get("bounded menu allocation absent", 0)
                                                     for p in patterns.values()),
                           local_caps=len(capped), worker=worker, winner=result["winner"],
                           core=None if rec is None else rec["core"],
                           threshold=None if rec is None else rec["threshold"])
    return dict(provisional=report)


def main():
    need(Path.cwd() == ROOT and Path(sys.executable).resolve() == ROOT / ".venv/d269-runtime/python.exe", "actual audit checkout")
    [mode] = sys.argv[1:]
    if mode == "roster":
        cases, seal, method = originals()
        out = dict(keys=[f["key"] for f in cases], goals=len(cases), branches=sum(len(f["branches"]) for f in cases),
                   originals=seal, method=method,
                   max_order=max(r["goals"][0]["row"]["order"] for c in cases for r in c["branches"]))
    else:
        need(mode in ("fixed", "results"), "exactly registered audit")
        out = fixed() if mode == "fixed" else results()
    out.update(status="PASS", metrics=dict(TOTAL), cpu_seconds=process_time() - START_CPU,
               wall_seconds=perf_counter() - START_WALL)
    raw = (json.dumps(out, indent=2) + "\n").encode()
    need(len(raw) <= 2 * 1024**2, "bounded audit write")
    with (E / ("AUDIT_" + mode.upper() + ".json")).open("xb") as stream:
        stream.write(raw)
    print(mode, out["status"], out["metrics"])


if __name__ == "__main__":
    main()


