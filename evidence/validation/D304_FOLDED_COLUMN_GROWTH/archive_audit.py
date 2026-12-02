"""Independent literal D304 archive audit, without project or solver imports."""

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


def from_descending_weights(core, edges, spine):
    f = {spine[0]: 0}
    pool = set(range(1, len(core)))
    distance = len(core) - 1
    path = set(spine)
    edge_set = set(map(frozenset, edges))
    for k, u in enumerate(spine):
        outgoing = [v for v in core if v not in path and frozenset((u, v)) in edge_set]
        if k + 1 < len(spine):
            outgoing.append(spine[k + 1])
        charge(len(core) + len(outgoing))
        for v in outgoing:
            within = pool.intersection({f[u] + distance, f[u] - distance})
            need(len(within) == 1 and v not in f and frozenset((u, v)) in edge_set, "independent forced sweep")
            f[v] = within.pop()
            pool.remove(f[v])
            distance -= 1
    need(not pool and distance == 0 and len(edges) == len(core) - 1, "full independently swept source")
    need(sorted(abs(f[u] - f[v]) for u, v in edges) == list(range(1, len(core))), "exact source differences")
    TOTAL["source_differences"] += len(edges)
    return [f[v] for v in core]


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


def originals():
    cases, orig = read(E / "ORIGINALS.json")
    seeds, seed = read(E / "SEEDS.json")
    previous, _ = read(ROOT / "evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/ORIGINALS.json")
    inherited = {a["key"]: a for a in previous}
    rows = (
        ("B", 128, 3, "v0-a0 v0-a1 v1-b0 v2-c0", (0, 1, 0, 2, 2, 2, 1), "c0"),
        ("D", 176, 6, "v1-a0 v1-a1 v4-b0 v3-c0", (1, 0, 0, 1, 0, 1, 2, 1, 1, 2), "v5"),
        ("E", 193, 7, "v1-a v3-b0 v3-b1 v5-c", (1, 0, 1, 0, 0, 0, 1, 2, 1, 1, 2), "v6"),
        ("H", 240, 8, "v1-a0 v1-a1 v3-b0 v5-c0 v5-c1 v6-d0", (1, 0, 2, 0, 1, 0, 0, 2, 1, 2, 1, 2, 1, 2), "b0"),
    )
    need([a["key"] for a in cases] == list(seeds) == list("BDEH"), "actual four-case identity")
    for case, (key, m, width, br, low, anchor) in zip(cases, rows, strict=True):
        P = [f"v{i}" for i in range(width)]
        rest = [x.split("-") for x in br.split()]
        names = P + [v for _, v in rest]
        edges = [list(pair) for pair in zip(P, P[1:])] + rest
        s = len(edges)
        B = s + 2
        q = list(low)
        q[names.index(anchor)] = m - s - sum(q) + q[names.index(anchor)]
        tokens = [f"l{i}" for i in range(1, m - s + 1)]
        need(m == 16 * B + (s + sum(low)) % 2 and case["B"] == B and case["anchor"] == anchor
             and case["minimum"] == list(low) and case["seam"] == 4 * B and case["tokens"] == tokens
             and case["spine"] == P and sum(q) - q[names.index(anchor)] <= 14,
             "literal roster quota parity and prescribed seam")
        literal_graphs(case, key, names, edges, q)
        if key in inherited:
            need(all(case[x] == inherited[key][x] for x in ("core", "edges", "spine")), "retained D303 skeleton")
        L = from_descending_weights(names, edges, P)
        S = from_descending_weights(names + tokens, edges + [[P[0], t] for t in tokens], P[::-1])[:len(names)]
        need(seeds[key] == (dict(L=L) if L == S else dict(L=L, S=S)), "independent raw seed placements")
    return cases, seeds, orig, seed


def slot(x, m):
    return (0, x) if x <= m - x else (1, m - x)


def seam(case, result, forced):
    f = result["core"]
    m = len(case["goals"][0]["row"]["graph"]["edges"])
    B, cut = case["B"], case["seam"]
    a = case["core"].index(case["anchor"])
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
            need(u == case["anchor"], "literal independent forced source window")
        if (src[1] <= cut) != (dst[1] <= cut):
            need(u == case["anchor"], "only anchor at exact crossing")
            actual.append((src, dst))
    declared = [(tuple(x), tuple(d)) for x, d in result["mask"]]
    need(sorted(actual) == sorted(expected) == declared, "independent exact crossing pattern")
    TOTAL["crossings"] += len(actual)


def edit(case, seeds, receipt):
    f = seeds[receipt["source"]]
    h = receipt["core"]
    names = case["core"]
    edges = case["edges"]
    cuts = receipt["cuts"]
    m = len(case["goals"][0]["row"]["graph"]["edges"])
    need(f == receipt["seed"] and cuts == sorted(set(cuts)) and len(cuts) <= 2
         and all(type(e) is int and 0 <= e < len(edges) for e in cuts), "literal restricted isometries and seed")
    root = names[f.index(0)]
    comp = []
    for u in [root] + names:
        if any(u in group for group in comp):
            continue
        g = {u}
        while True:
            old = len(g)
            for e, (x, y) in enumerate(edges):
                charge()
                if e not in cuts and ({x, y} & g):
                    g.update((x, y))
            if len(g) == old:
                break
        comp.append(g)
    need(receipt["root"] == root and receipt["components"][0]["sign"] == 1
         and receipt["components"][0]["offset"] == 0 and len(comp) == len(receipt["components"]),
         "physical anchor component unchanged")
    for group, table in zip(comp, receipt["components"], strict=True):
        k = min(names.index(v) for v in group)
        need(set(table["names"]) == group and table["reference"] == names[k] and type(table["sign"]) is int
             and table["sign"] in (-1, 1) and type(table["offset"]) is int and 0 <= h[k] <= m,
             "actual indexed component reference")
        for v in group:
            charge()
            i = names.index(v)
            need(h[i] == table["sign"] * f[i] + table["offset"], "independent realized component isometries")
    table = dict(zip(names, h, strict=True))
    need([abs(table[u] - table[v]) for u, v in edges] == receipt["weights"], "actual indexed core weights")


def thresholds(case, receipt):
    [g] = case["goals"]
    m = len(g["row"]["graph"]["edges"])
    q = g["quota"]
    roles = [slot(x, m) for x in receipt["core"]]
    a = case["core"].index(case["anchor"])
    need((receipt["anchor"], receipt["cut"], receipt["B"]) == (case["anchor"], case["seam"], case["B"]),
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


def fixed():
    q = E / "qualification-001"
    gate, _ = read(q / "QUALIFIED.json")
    bound, _ = read(q / "FREEZE.json", gate["freeze"])
    fixtures, _ = read(q / "ORIGINALS.json", bound["originals"])
    read(q / "SEEDS.json", bound["seeds"])
    launch, _ = read(E / "OUTER-QUALIFY.json")
    prepare, _ = read(E / "OUTER-PREPARE.json")
    need(gate["status"] == launch["status"] == prepare["status"] == "PASS" and
         launch["native"]["lifetime"] == 4 and prepare["native"]["lifetime"] == 1 and
         launch["native"]["active"] == prepare["native"]["active"] == 0, "exact fixed group lifecycle")
    for kind in ("stale", "interrupted"):
        need(artifact(q / (kind + "-001"), gate["archives"][kind], gate["freeze"]) is None, "fixed adverse archive")
    result, account = artifact(q / "fixed-001", gate["archives"]["fixed"], gate["freeze"])
    expected = {"F31": (2, 2, 25), "F32": (2, 2, 26), "F43": (2, 6, 33), "F55": (6, 8, 39),
                "F50": (4, 10, 34), "P5zero": (1, 0, 1), "Singleton": (0,)}
    by_name = {a["key"]: a for a in fixtures}
    records = result["certificates"]
    need(list(by_name) == list(expected) == list(records), "disjoint fixed named case roster")
    for name, case in by_name.items():
        n = len(expected[name])
        names = [f"v{i}" for i in range(n)]
        literal_graphs(case, name, names, [list(e) for e in zip(names, names[1:])], expected[name])
        receipt = records[name]
        endpoint(case, receipt["core"], receipt)
        if name in ("F31", "F32"):
            m = sum(expected[name]) + 2
            need(receipt["core"] == [0, m, 1], "independent supplied affine base")
            actual = {a["label"]: a["host"] for a in receipt["allocation"]}
            for x in range(2, m):
                charge()
                host = "v0" if x in (3, m - 3) else "v1" if x in (4, m - 2) else "v2"
                need(actual[x] == host, "independent literal base ownership")
            seam(case, receipt, False)
            endpoint(case, receipt["solver"]["core"], receipt["solver"])
            seam(case, receipt["solver"], True)
        if "origin" in receipt:
            old = records[receipt["origin"]]
            older = sum(expected[receipt["origin"]]) + 2
            wider = sum(expected[name]) + 2
            d = (wider - older) // 2
            need(receipt["plan"]["columns"] == d and receipt["core"] == [0, wider, 1] and
                 d == 6 + sum(receipt["increments"]) and receipt["plan"]["overhead"] == [0, 2, 4],
                 "literal original growth count")
            physical = {t["leaf"]: t for t in receipt["allocation"]}
            for arc in old["allocation"]:
                a = physical[arc["leaf"]]
                x = arc["label"]
                fold = min(x, older - x)
                base = x + d if fold > 8 else x + 2 * d if x > older - x else x
                need(a["host"] == arc["host"] and a["label"] == base, "independent retention of old named sources")
                charge()
    check = result["probe"]
    endpoint(by_name["F31"], check["core"], check)
    seam(by_name["F31"], check, True)
    thresholds(by_name["F31"], check)
    need(result["one_two_counts"] == [16, 64] and
         [r["proposed"] for r in result["schedule"]["0"].values()] == [1, 1], "literal fixed scheduling and cut counts")
    base = records["F31"]
    damaged = base | {"allocation": [base["allocation"][0] | {"host": "wrong"}] + base["allocation"][1:]}
    try:
        endpoint(by_name["F31"], base["core"], damaged)
    except ValueError as err:
        need(str(err) == "literal original leaf host/weight receipt", "fixed wrong host guard")
    else:
        raise ValueError("fixed wrong target accepted")
    return dict(worker=account, footprint=result["fixed_costs"], fixture_groups=result["fixed_fixture_groups"],
                fixed_growth_orders=[44, 56, 51])


def results():
    originals_rows, seeds, _, _ = originals()
    stage = E / "science-001"
    seal, freeze = read(stage / "FREEZE.json")
    need(read(stage / "ORIGINALS.json", seal["originals"])[0] == originals_rows and
         read(stage / "SEEDS.json", seal["seeds"])[0] == seeds, "exact science freeze")
    controller, _ = read(stage / "CONTROLLER.json") if (stage / "CONTROLLER.json").is_file() else (None, None)
    outer, _ = read(E / "OUTER-SCIENCE.json")
    if controller:
        need(controller["starts"] == 4 and controller["freeze"] == freeze and outer["native"]["lifetime"] == 5
             and outer["native"]["active"] == 0 and outer["commit_caps"] == [512 * 1024**2, 1024**3],
             "exact native batch and drain")
    rows = {}
    for case in originals_rows:
        key = case["key"]
        result_folder = stage / ("science-" + key)
        if not (result_folder / "archive.json").is_file():
            rows[key] = dict(status="INCOMPLETE" if result_folder.exists() else "UNVISITED")
            continue
        record, worker = artifact(result_folder, controller["archives"][key] if controller else None, freeze)
        n = record["counters"]
        need(n["proposals"] <= 700_000 and n["allocations"] <= 6_000 and n["generated"] <= 2_000_000 and
             n["expanded"] <= 2_000_000 and n["events"] <= 395_000_000 and worker["events"] <= 399_000_000,
             "literal recorded work ceilings")
        if controller:
            parent = controller["case_checks"][key]
            need(parent["cpu_seconds"] < 1190 and parent["wall_seconds"] < 1790 and
                 worker["events"] + parent["parent"]["events"] <= 400_000_000 and
                 worker["input_bytes"] + parent["parent"]["input_bytes"] <= 512 * 1024**2 and
                 worker["output_bytes"] + parent["parent"]["output_bytes"] <= 32 * 1024**2,
                 "actual combined recorded case ceilings")
        stats = record["strata"]
        need(list(stats) == ["0", "1", "2"] and all(list(s) == list(seeds[key]) for s in stats.values()),
             "actual seed-stratum orders")
        attempts = sum(s["proposed"] for by_seed in stats.values() for s in by_seed.values())
        complete = sum(sum(s["outcomes"].values()) for by_seed in stats.values() for s in by_seed.values())
        need(0 <= n["proposals"] - attempts <= 1 and 0 <= n["proposals"] - complete <= 1,
             "exact proposed including at most one capped pre-yield or in-flight charge")
        for radius, by_seed in stats.items():
            if radius != "0" and any(s["proposed"] for s in by_seed.values()):
                need(all(s["done"] for s in stats[str(int(radius) - 1)].values()), "prior strata ended")
            live = [s["proposed"] for s in by_seed.values() if not s["done"]]
            need(len(live) < 2 or max(live) - min(live) <= 1, "prospective fairness by attempted signed candidate")
        s, b, z = len(case["edges"]), case["B"], record["certificate"]
        width = 4 * (b + 1)
        ceiling = len(seeds[key]) * (1 + s * width + s * (s - 1) // 2 * width**2)
        need(record["proposal_bound"] == ceiling and n["proposals"] <= ceiling and
             record["status"] == ("INCOMPLETE" if z is None else "PROVISIONAL_SUPPLIED"),
             "exact analytic candidate bound and truthful provisional status")
        if z is not None:
            edit(case, seeds[key], z)
            endpoint(case, z["core"], z)
            seam(case, z, True)
            thresholds(case, z)
        rows[key] = {a: record[a] for a in ("status", "reason", "strata", "counters", "retained_distinct", "proposal_bound")}
        rows[key].update(worker=worker, source=None if z is None else z["source"], cuts=None if z is None else z["cuts"],
                         threshold=None if z is None else z["threshold"])
    return dict(provisional=rows)


def main():
    need(Path.cwd() == ROOT and Path(sys.executable).resolve() == ROOT / ".venv/d269-runtime/python.exe",
         "actual audit workspace")
    [mode] = sys.argv[1:]
    if mode == "roster":
        cases, _, orig, seeds = originals()
        out = dict(keys=list("BDEH"), goals=len(cases), originals=orig, seeds=seeds,
                   max_order=max(c["goals"][0]["row"]["order"] for c in cases))
    elif mode == "fixed":
        out = fixed()
    else:
        need(mode == "results", "exact registered audit mode")
        out = results()
    out.update(status="PASS", metrics=dict(TOTAL), cpu_seconds=process_time() - START_CPU,
               wall_seconds=perf_counter() - START_WALL)
    raw = (json.dumps(out, indent=2) + "\n").encode()
    need(len(raw) <= 2 * 1024**2, "bounded audit write")
    with (E / ("AUDIT_" + mode.upper() + ".json")).open("xb") as stream:
        stream.write(raw)
    print(mode, out)


if __name__ == "__main__":
    main()


