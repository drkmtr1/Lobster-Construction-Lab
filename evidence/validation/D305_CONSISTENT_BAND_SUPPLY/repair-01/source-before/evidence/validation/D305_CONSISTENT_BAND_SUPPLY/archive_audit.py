"""Independent literal D305 archive audit, without project or solver imports."""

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
    active = [i for i, v in enumerate(q) if v]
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
    need(cfg["roster"] == list("JKLM") and cfg["local_events"] == 1_000_000 and
         cfg["local_expanded"] == 20_000, "exact registered allocation caps")
    specs = {
        "J": ("x a b c d", "x:a x:b x:c x:d", "a x b", "a", [0, 86, 2, 2, 2], 6),
        "K": ("x y a b c d", "x:a x:b x:c x:y y:d", "d y x a", "d", [0, 0, 1, 2, 1, 104], 7),
        "L": ("x y a0 a1 a2 b0 b1 b2", "x:y x:a0 x:a1 x:a2 y:b0 y:b1 y:b2", "a0 x y b0",
              "a0", [0, 0, 129, 2, 1, 2, 1, 2], 9),
        "M": ("v0 v1 v2 v3 v4 a0 a1 b0 b1", "v0:v1 v1:v2 v2:v3 v3:v4 v1:a0 v1:a1 v3:b0 v3:b1",
              "v0 v1 v2 v3 v4", "v0", [146, 0, 0, 0, 1, 2, 1, 2, 1], 10),
    }
    need([r["key"] for r in saved] == list(specs), "exact literal roster order")
    for row in saved:
        key = row["key"]
        vertices, raw, spine, r, q, B = specs[key]
        names, edges = vertices.split(), [token.split(":") for token in raw.split()]
        literal_graphs(row, key, names, edges, q)
        degrees = Counter(v for edge in edges for v in edge)
        need(all((qv > 0) == (degrees[v] == 1) and (qv > 0 or degrees[v] % 2 == 0)
                 for v, qv in zip(names, q, strict=True)), "exact noneligible support proof premises")
        need(row["spine"] == spine.split() and row["root"] == r and row["B"] == B == len(edges) + 2
             and row["seam"] == 4 * B, "frozen zero name, band and cut")
        minimum = [(1 if x % 2 else 2) if x else 0 for x in q]
        need(row["minimum"] == minimum and len(edges) + sum(q) == 16 * B + (len(edges) + sum(minimum)) % 2,
             "literal initial size and support parity")
        charge(3 * len(names) + len(edges))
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
    q = E / "qualification-001"
    qual, _ = read(q / "QUALIFIED.json")
    rows, _ = read(q / "ORIGINALS.json")
    cases = {s["key"]: s for s in rows}
    conf, seal = read(q / "FREEZE.json", qual["freeze"])
    need(conf["phase"] == "fixed" and len(cases) == 6, "fixed-only freeze")
    only, acct = artifact(q / "fixed-001", qual["archives"]["fixed"], seal)
    for adverse in ("stale", "interrupted"):
        need(artifact(q / (adverse + "-001"), qual["archives"][adverse], seal) is None, "adverse native control")
    cut, _ = read(q / "interrupted-001" / "unsealed.json")
    need(cut == {"promoted": False}, "literal interruption preservation")
    for k, cert in only["supplied"].items():
        n = 91 if k == "F96" else 92
        literal_graphs(cases[k], k, ["r", "p", "a", "b"], [["r", "p"], ["p", "a"], ["p", "b"]], [n, 0, 1, 1])
        need(cert["core"] == [0, 96, 4, 92] and cert["cut"] == 20 and cert["B"] == 5, "fixed supplied literal")
        affine_audit(cases[k], cert)
    literal_graphs(cases["Fsmall"], "Fsmall", ["r", "p"], [["r", "p"]], [95, 1])
    affine_audit(cases["Fsmall"], only["searched"]["certificate"])
    for k, item in only["arithmetic"].items():
        target = cases[k]
        names = target["core"]
        old = dict(item["coordinates"])
        labels = {tuple_key if isinstance(tuple_key, str) else names[tuple_key]: x for tuple_key, x in old.items()}
        physical = {item["name_map"].get(v, v): x for v, x in labels.items()}
        actual_edges = target["goals"][0]["row"]["graph"]["edges"]
        selected = [edge for edge in actual_edges if all(v in physical for v in edge)]
        charge(len(actual_edges) + len(physical))
        need(len(selected) + 1 == len(physical) and physical["r"] == 0 and
             sorted(abs(physical[u] - physical[v]) for u, v in selected) ==
             sorted(x for x in physical.values() if x) and len(set(physical.values())) == len(physical),
             "independent retained fixture, physical name map and both actual palettes")
        need(item["m"] >= 16 * item["B"] and (item["m"] % 2) == (target["goals"][0]["row"]["order"] - 1) % 2,
             "bounded arithmetic fixture parity and scale without enormous root fill")
        TOTAL["retained_arithmetic_differences"] += len(selected)
    need(len(only["local_depth"]["capped_allocations"]) >= 2 and
         len(only["local_events"]["capped_allocations"]) >= 2 and only["shared_schedule"]["shared_cap"] == "proposals",
         "actual separate local/shared stop fixtures")
    return dict(worker=acct, fixture_groups=only["fixed_groups"], footprint=only["searched"]["counters"],
                scope="fixed arithmetic, full named controls and native adverse lifecycle")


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
        need(n["proposals"] <= 2_000_000 and n["allocations"] <= 50_000 and n["generated"] <= 4_000_000
             and n["expanded"] <= 4_000_000 and n["events"] <= 395_000_000 and worker["events"] <= 399_000_000,
             "literal recorded case ceilings")
        if controller:
            parent = controller["case_checks"][key]
            need(parent["cpu_seconds"] < 1190 and parent["wall_seconds"] < 1790 and
                 worker["events"] + parent["parent"]["events"] <= 400_000_000 and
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
             and all(x["events"] <= 1_000_000 and x["expanded"] <= 20_000 and
                     x["attempt"] <= patterns[x["pattern"]]["attempts"] for x in capped), "literal local-cap dispositions")
        TOTAL["allocation_incomplete"] += len(capped)
        rec = result["certificate"]
        need(result["status"] == ("PROVISIONAL_SUPPLIED" if rec is not None else "INCOMPLETE"),
             "truthful restricted Dispositions")
        if rec is not None:
            affine_audit(spec, rec)
        report[key] = dict(status=result["status"], reason=result["reason"], counters=n,
                           completed_call_misses=sum(p["outcomes"].get("bounded menu allocation absent", 0)
                                                     for p in patterns.values()),
                           local_caps=len(capped), worker=worker,
                           core=None if rec is None else rec["core"],
                           threshold=None if rec is None else rec["threshold"])
    return dict(provisional=report)


def main():
    need(Path.cwd() == ROOT and Path(sys.executable).resolve() == ROOT / ".venv/d269-runtime/python.exe", "actual audit checkout")
    [mode] = sys.argv[1:]
    if mode == "roster":
        cases, seal, method = originals()
        out = dict(keys=list("JKLM"), goals=len(cases), originals=seal, method=method,
                   max_order=max(c["goals"][0]["row"]["order"] for c in cases))
    else:
        need(mode in ("fixed", "results"), "exactly registered audit")
        out = fixed() if mode == "fixed" else results()
    out.update(status="PASS", metrics=dict(TOTAL), cpu_seconds=process_time() - START_CPU,
               wall_seconds=perf_counter() - START_WALL)
    raw = (json.dumps(out, indent=2) + "\n").encode()
    need(len(raw) <= 2 * 1024**2, "bounded audit write")
    with (E / ("AUDIT_" + mode.upper() + ".json")).open("xb") as stream:
        stream.write(raw)
    print(mode, out)


if __name__ == "__main__":
    main()


