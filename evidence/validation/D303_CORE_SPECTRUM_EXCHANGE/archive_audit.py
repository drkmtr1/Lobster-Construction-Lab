"""Independent literal D303 archive audit, without project or solver imports."""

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


def originals():
    cases, original_sha = read(E / "ORIGINALS.json")
    seeds, seeds_sha = read(E / "SEEDS.json")
    prior, _ = read(ROOT / "evidence/validation/D302_TRANSFER_RENEWAL/ORIGINALS.json")
    rows = (
        ("A23", 4, "v1-a v2-b", (2, 0, 0, 1, 2, 3)),
        ("B23", 3, "v0-a0 v0-a1 v1-b0 v2-c0", (0, 1, 0, 2, 2, 2, 3)),
        ("C30", 5, "v1-a0 v1-a1 v3-b0 v3-b1", (3, 1, 0, 1, 1, 1, 1, 1, 1)),
        ("D", 6, "v1-a0 v1-a1 v4-b0 v3-c0", (1, 0, 0, 1, 0, 1, 2, 3, 1, 2)),
        ("E", 7, "v1-a v3-b0 v3-b1 v5-c", (1, 0, 1, 0, 0, 0, 1, 2, 1, 3, 2)),
    )
    need([c["key"] for c in cases] == list(seeds) == list("ABCDE"), "exact five original roster")
    for i, (case, (key, k, tail, q)) in enumerate(zip(cases, rows, strict=True)):
        spine = [f"v{j}" for j in range(k)]
        branches = [s.split("-") for s in tail.split()]
        names = spine + [v for _, v in branches]
        edges = [list(e) for e in zip(spine, spine[1:])] + branches
        tokens = [f"l{j}" for j in range(1, sum(q) + 1)]
        need(case["spine"] == spine and case["tokens"] == tokens, "exact spine and source token identity")
        literal_graphs(case, key, names, edges, q)
        if i < 3:
            match = [g for g in prior[i]["goals"] if g["row"]["case"] == key]
            need(case == (prior[i] | {"goals": match}), "literal frozen D302 identity")
        L = from_descending_weights(names, edges, spine)
        aux = edges + [[spine[0], v] for v in tokens]
        S = from_descending_weights(names + tokens, aux, spine[::-1])[:len(names)]
        need(seeds[case["key"]] == (dict(L=L) if L == S else dict(L=L, S=S)), "independent restricted seed")
    return cases, seeds, original_sha, seeds_sha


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


def exchange(case, source, cuts, eps, signed, shifts, target):
    names, edges = case["core"], case["edges"]
    need(len(eps) == len(shifts) == len(cuts) + 1 and len(cuts) <= 2 and eps[0] == 1 and shifts[0] == 0
         and all(type(z) is int for z in (*source, *cuts, *eps, *signed, *shifts, *target))
         and all(z in (-1, 1) for z in eps) and len(signed) == len(cuts)
         and list(cuts) == sorted(set(cuts)) and all(0 <= z < len(edges) for z in cuts), "typed actual core edit")
    components = []
    for n in [names[source.index(0)]] + names:
        if any(n in c for c in components):
            continue
        group = {n}
        more = True
        while more:
            old = len(group)
            for e, (u, v) in enumerate(edges):
                charge()
                if e not in cuts and (u in group or v in group):
                    group.update((u, v))
            more = old != len(group)
        components.append(group)
    need(len(components) == len(eps), "independent actual components")
    a, b = [dict(zip(names, f, strict=True)) for f in (source, target)]
    declared = {u: sign * a[u] + h for block, sign, h in zip(components, eps, shifts, strict=True) for u in block}
    need(declared == b, "independent coordinate isometries")
    old, new = [], []
    for e, (u, v) in enumerate(edges):
        charge()
        old.append(abs(a[u] - a[v]))
        new.append(abs(b[u] - b[v]))
        need(b[v] - b[u] == signed[cuts.index(e)] if e in cuts else old[-1] == new[-1],
             "literal cut direction and uncut ownership")
    need(len(set(new)) == len(edges) and all(1 <= w <= len(case["goals"][0]["row"]["graph"]["edges"]) for w in new),
         "exact replacement spectrum")
    TOTAL["exchanges"] += 1
    return old, new, components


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


def check_result(case, seeds, result):
    inv = result["strata"]
    n = result["counters"]
    need(set(inv) == {"0", "1", "2"} and all(list(s) == list(seeds) for s in inv.values()), "registered streams")
    attempt = sum(s["proposed"] for ss in inv.values() for s in ss.values())
    sealed = sum(sum(s["outcomes"].values()) for ss in inv.values() for s in ss.values())
    need(attempt == n["proposals"] and 0 <= attempt - sealed <= 1, "attempt-level counter readback")
    for radius, streams in inv.items():
        if int(radius) and any(s["proposed"] for s in streams.values()):
            need(all(s["done"] for s in inv[str(int(radius) - 1)].values()), "prior stratum completed")
        active = [s["proposed"] for s in streams.values() if not s["done"]]
        need(len(active) < 2 or max(active) - min(active) <= 1, "fair actual seed attempts")
    c = result["certificate"]
    need(result["status"] == ("INCOMPLETE" if c is None else "PROVISIONAL_SUPPLIED"), "exact terminal disposition")
    if c is None:
        return None
    h = seeds[c["source"]]
    maps = c["components"]
    need(h == c["seed"] and c["root"] == case["core"][h.index(0)], "independent seed anchor")
    old, new, groups = exchange(case, h, c["cuts"], [a["epsilon"] for a in maps], c["signed"],
                                [a["offset"] for a in maps], c["core"])
    need(old == c["old_weights"] and new == c["weights"] and
         [set(a["names"]) for a in maps] == groups, "exact changed weight ownership and component maps")
    endpoint(case, c["core"], c)
    return dict(source=c["source"], cuts=c["cuts"], old=old, weights=new)


def fixed():
    q = E / "qualification-002"
    gate, _ = read(q / "QUALIFIED.json")
    freeze, _ = read(q / "FREEZE.json", gate["freeze"])
    fixtures, _ = read(q / "ORIGINALS.json", freeze["originals"])
    seeds, _ = read(q / "SEEDS.json", freeze["seeds"])
    former, _ = read(E / "OUTER-PREPARE-002.json")
    latter, _ = read(E / "OUTER-QUALIFY-002.json")
    need(former["status"] == latter["status"] == "PASS" and gate["status"] == "PASS" and
         former["native"]["lifetime"] == 1 and latter["native"]["lifetime"] == 4 and
         former["native"]["active"] == latter["native"]["active"] == 0, "exact fixed group lifecycle")
    for kind in ("stale", "interrupted"):
        need(artifact(q / f"{kind}-002", gate["archives"][kind], gate["freeze"]) is None, "adverse lifecycle")
    result, account = artifact(q / "fixed-002", gate["archives"]["fixed"], gate["freeze"])
    known = {f["key"]: f for f in fixtures}
    need(list(known) == ["P4", "P3core", "A12fixed", "P5root", "Star", "Edge", "Singleton"], "exact fixed roster")
    for name, item in result["endpoints"].items():
        for k in ("supplied", "primary"):
            endpoint(known[name], item["coords"], item[k])
    for item in result["exchanges"]:
        exchange(known[item["case"]], item["seed"], item["cuts"], item["eps"], item["signed"],
                 item["offsets"], item["core"])
    check_result(known["P4"], seeds["P4"], result["shared_schedule"])
    c = result["endpoints"]["P4"]["supplied"]
    wrong = c | {"allocation": [c["allocation"][0] | {"host": "invalid"}] + c["allocation"][1:]}
    try:
        endpoint(known["P4"], (0, 2), wrong)
    except ValueError as ex:
        need(str(ex) == "literal original leaf host/weight receipt", "wrong-name adverse reason")
    else:
        raise ValueError("wrong actual host passed archive audit")
    return dict(worker=account, fixed_fixture_groups=result["fixed_fixture_groups"], schedule=result["shared_schedule"]["strata"],
                fixed_costs={name: item["solver_cost"] for name, item in result["endpoints"].items()})


def results():
    cases, seeds, _, _ = originals()
    stage = E / "science-001"
    sealed, freeze = read(stage / "FREEZE.json")
    need(read(stage / "ORIGINALS.json", sealed["originals"])[0] == cases and
         read(stage / "SEEDS.json", sealed["seeds"])[0] == seeds, "actual frozen science inputs")
    header, _ = read(stage / "CONTROLLER.json") if (stage / "CONTROLLER.json").is_file() else (None, None)
    outer, _ = read(E / "OUTER-SCIENCE.json")
    if header:
        need(header["starts"] == 5 and list(header["archives"]) == list("ABCDE") and header["freeze"] == freeze
             and outer["native"]["active"] == 0 and outer["native"]["lifetime"] == 6
             and outer["commit_caps"] == [512 * 1024**2, 1024**3], "exact full native case count and drain")
    retained = {}
    for case in cases:
        key = case["key"]
        directory = stage / ("science-" + key)
        if not (directory / "archive.json").is_file():
            retained[key] = dict(status="INCOMPLETE" if directory.exists() else "UNVISITED")
            continue
        r, worker = artifact(directory, header["archives"][key] if header else None, freeze)
        n = r["counters"]
        need(n["proposals"] <= 1_000_000 and n["allocations"] <= 5_000 and
             n["generated"] <= 2_000_000 and n["expanded"] <= 2_000_000 and n["events"] <= 244_000_000
             and worker["events"] <= 249_000_000 and worker["native_cpu"] < 900 and worker["native_wall"] < 1200
             and worker["input_bytes"] <= 512 * 1024**2 and worker["output_bytes"] <= 32 * 1024**2,
             "registered recorded case limits")
        if header:
            cb = header["case_checks"][key]
            need(cb["cpu_seconds"] < 895 and cb["wall_seconds"] < 1195 and
                 worker["events"] + cb["parent"]["events"] < 250_000_000 and
                 worker["input_bytes"] + cb["parent"]["input_bytes"] <= 512 * 1024**2 and
                 worker["output_bytes"] + cb["parent"]["output_bytes"] <= 32 * 1024**2,
                 "combined drain and controller tail margins")
        review = check_result(case, seeds[key], r)
        retained[key] = dict(status=r["status"], reason=r["reason"], counters=n, worker=worker, strata=r["strata"],
                             retained_distinct=r["retained_distinct"], exchange=review)
    return dict(provisional=retained)


def main():
    need(Path.cwd() == ROOT and Path(sys.executable).resolve() == ROOT / ".venv/d269-runtime/python.exe",
         "actual audit workspace")
    [mode] = sys.argv[1:]
    if mode == "roster":
        cases, _, orig, seeds = originals()
        output = dict(keys=list("ABCDE"), goals=len(cases), originals=orig, seeds=seeds,
                      max_order=max(c["goals"][0]["row"]["order"] for c in cases))
    elif mode == "fixed":
        output = fixed()
    else:
        need(mode == "results", "registered audit mode")
        output = results()
    output.update(status="PASS", metrics=dict(TOTAL), cpu_seconds=process_time() - START_CPU,
                  wall_seconds=perf_counter() - START_WALL)
    raw = (json.dumps(output, indent=2) + "\n").encode()
    need(len(raw) <= 2 * 1024**2, "audit output")
    with (E / ("AUDIT_" + mode.upper() + ".json")).open("xb") as file:
        file.write(raw)
    print(mode, output)


if __name__ == "__main__":
    main()
