"""Authenticate retained D429 parents and freeze literal D430 faces, without placement search."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from d422_inputs import base_graph, encode, require, write
from d428_inputs import digest, links
from d428_kernel import check_affine
from lcl.verify import verify_certificate

OLD = "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS"
DOC = ROOT / "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL"
ALLOC = ROOT / "runs/d430-face-a930"
ACCEPTANCE = "092d5839a343977642392d9725ea16d06b8f9ac9"
PACKET = "65c8d020ddbacb045800e07b4eb5651c8c45293a5adeab9b28e672b9f8cf6087"
PATH_PROOFS = [
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/PROOFS.md",
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/PROOFS.md",
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/D362_ACCEPTANCE.md",
]


def identity(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def retained_d429():
    custody_path = f"{OLD}/CUSTODY_I.json"
    custody_bytes = (ROOT / custody_path).read_bytes()
    custody = json.loads(custody_bytes)
    for record in (value for value in custody.values() if isinstance(value, dict)):
        require(identity((ROOT / record["path"]).read_bytes()) ==
                {k: record[k] for k in ("bytes", "sha256")}, "D429 custody identity mismatch")
    archive = ROOT / custody["archive"]["path"]
    inventory = json.loads((ROOT / custody["inventory"]["path"]).read_bytes())["files"]
    by_path = {}
    with ZipFile(archive) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == len(inventory) == custody["members"] == 197 and
                set(names) == set(inventory) and z.testzip() is None, "D429 archive roster or CRC mismatch")
        for path in names:
            raw = z.read(path)
            require(identity(raw) == inventory[path] and raw == (ROOT / path).read_bytes(),
                    "D429 archive member differs from inventory or sealed loose byte identity")
            by_path[path] = raw
    frozen = json.loads(by_path[custody["private_freeze"]["path"]])
    known = json.loads(by_path[custody["known_sheets"]["path"]])["suppliers"]
    index_path = f"{OLD}/WITNESS_INDEX.json"
    index_bytes = (ROOT / index_path).read_bytes()
    locators = json.loads(index_bytes)["witnesses"]
    require(len(locators) == 28 and len(known) == 12 and len(frozen["rows"]) == 36,
            "Unexpected retained D429 parent denominator")
    prior_rows = {r["key"]: r for r in frozen["rows"]}
    results = {r["key"]: r for path, raw in by_path.items() if path.endswith("/RESULT.json")
               for r in [json.loads(raw)]}
    require(len(results) == 24, "D429 receipt roster is incomplete")
    joint_parents = []
    for item in locators:
        role, index = item["role"], item["baseline"]
        result = json.loads(by_path[item["path"]])
        comparison = result["comparisons"][index]
        joint = comparison["joint"]
        require(result["key"] == role and item["json_pointer"] == f"/comparisons/{index}/joint" and
                comparison["seed"] == item["seed"] and joint["status"] == "POSITIVE" and
                joint["comparison_P"]["result"]["status"] == item["disposition_P"],
                "D429 witness locator does not identify the recorded positive")
        cert = joint["certificate"]
        require(identity(encode(cert)) == item["certificate"], "D429 literal certificate differs from locator")
        joint_parents.append(make_parent(prior_rows[role], cert, f"D429:{role}:{index}", {
            "kind": "D429_RETAINED_PROVISIONAL", "role": role, "baseline_ordinal": index,
            "seed": item["seed"], "P": item["disposition_P"], "receipt": item["path"],
            "pointer": item["json_pointer"], "source_certificate": item["certificate"],
        }))
    known_parents = []
    for role, record in sorted(known.items()):
        known_parents.append(make_parent(prior_rows[role], record["certificate"], f"D429:KNOWN:{role}", {
            "kind": "D429_INHERITED_EXACT", "role": role, "origin": record["origin"],
            "scope": record["scope"], "receipt": custody["known_sheets"]["path"],
            "source_certificate": identity(encode(record["certificate"])),
        }))
    bindings = {custody_path: identity(custody_bytes), index_path: identity(index_bytes)}
    bindings.update({p: identity((ROOT / p).read_bytes()) for p in PATH_PROOFS})
    bindings.update({c["path"]: {k: c[k] for k in ("bytes", "sha256")}
                     for c in custody.values() if isinstance(c, dict)})
    return joint_parents, known_parents, prior_rows, results, bindings


def nested_directions(order, steps):
    return [{h: steps[h] for h in order[i:]} for i in range(len(order))]


def certificate(core, host_of, vertices, edges, widths):
    graph = base_graph(set(core) | set(host_of), edges)
    quota = {h: [0] * len(next(iter(widths.values()))) for h in core}
    for name, host in host_of.items():
        quota[host] = [x + y for x, y in zip(quota[host], widths[name])]
    baseline = {h: q[0] for h, q in quota.items()}
    d = len(next(iter(widths.values()))) - 1
    directions = [{h: q[i + 1] for h, q in quota.items() if q[i + 1]} for i in range(d)]
    require(check_affine(graph, core, host_of, vertices, edges, widths, baseline, directions,
                         lambda *_: None)["valid"], "Frozen or projected exact affine coefficients fail")
    require(all(sum(w) == 1 for w in widths.values()), "D430 certified roster requires literal unit objects")
    labels = {v: i for i, v in enumerate(vertices)}
    require(verify_certificate(graph, labels)["valid"], "Frozen materialized unit original is nongraceful")
    return dict(graph=graph, core=list(core), host_of=host_of, object_order=list(vertices),
                edge_order=list(edges), widths=widths, baseline=baseline, directions=directions, labels=labels)


def make_parent(row, raw, key, provenance):
    core = list(row["core"]["vertices"])
    cert = certificate(core, raw["host_of"], raw["object_order"], raw["edge_order"], raw["widths"])
    steps = dict.fromkeys(row["order"], 2)
    require(cert["baseline"] == row["constant"] and cert["directions"] == nested_directions(row["order"], steps) and
            cert["graph"] == row["original"], "Retained D429 affine sheet changed original or quotas")
    return dict(key=key, identity=digest(cert), provenance=provenance, core=row["core"], spine=row["spine"],
                order=row["order"], constant=cert["baseline"], steps=steps, sheet=row["sheet"], certificate=cert)


def path_parent(n):
    path = [f"s{i}" for i in range(n)]
    core = base_graph(path, list(zip(path[:-1], path[1:])))
    order = [path[i] for i in [0, 1, n - 2, n - 1]]
    steps = dict.fromkeys(order, 2)
    directions = nested_directions(order, steps)
    ranks = [i // 2 if i % 2 == 0 else n - 1 - i // 2 for i in range(n)]
    by_rank = sorted(path, key=dict(zip(path, ranks)).__getitem__)
    widths = {h: [1, 0, 0, 0, 0] for h in path}
    owner = {}
    vertices = []
    for i, h in enumerate(by_rank):
        vertices.append(h)
        opposite = by_rank[n - i - 1]
        colors = ([0] if opposite in order else []) + [j + 1 for j, d in enumerate(directions)
                                                        for _ in range(d.get(opposite, 0))]
        for ordinal, color in enumerate(colors, 1):
            name = f"leaf:{opposite}:{ordinal:02}"
            widths[name] = [int(j == color) for j in range(5)]
            owner[name] = opposite
            vertices.append(name)
    labels = {v: i for i, v in enumerate(vertices)}
    edges = sorted(base_graph(vertices, core["edges"] + list(owner.items()))["edges"],
                   key=lambda e: abs(labels[e[0]] - labels[e[1]]))
    cert = certificate(core["vertices"], owner, vertices, edges, widths)
    return dict(key=f"D362:P{n}", identity=digest(cert), provenance={"kind": "D362_EXACT_PATH_CONTROL",
                "sources": PATH_PROOFS, "construction": "alternating extremes and reverse gaps"},
                core=core, spine=path, order=order, constant=cert["baseline"], steps=steps,
                sheet="full", certificate=cert)


def project(parent, parent_to_target, promoted=None):
    c = parent["certificate"]
    core = list(c["core"])
    hosts = dict(c["host_of"])
    source = sorted(parent_to_target, key=parent_to_target.__getitem__)
    widths = {v: [w[0], *(w[i + 1] for i in source)] for v, w in c["widths"].items()}
    if promoted is not None:
        require(c["widths"][promoted] == [1] + [0] * len(c["directions"]),
                "Promoted actual name is not a fixed width-one pendant singleton")
        del hosts[promoted]
        core.append(promoted)
    vertices = [v for v in c["object_order"] if any(widths[v])]
    active = set(vertices)
    edges = [e for e in c["edge_order"] if set(e) <= active]
    return certificate(sorted(core), {v: h for v, h in hosts.items() if v in active}, vertices, edges,
                       {v: widths[v] for v in vertices})


def paths_through_internal(core):
    """List witnessing paths by physical endpoint order only, without labels."""
    adj = links(core)
    required = {v for v, neighbors in adj.items() if len(neighbors) >= 2}
    endpoints = sorted(v for v, neighbors in adj.items() if len(neighbors) <= 1)
    out = []
    for i, a in enumerate(endpoints):
        pending = [(a, [a])]
        visited = {a}
        for v, path in pending:
            if v in endpoints[i + 1:] and required <= set(path):
                out.append(path)
            for next_v in sorted(adj[v] - visited):
                pending.append((next_v, path + [next_v]))
                visited.add(next_v)
    return sorted(out, key=lambda p: (-len(p), p))


def promotion_sites(parent):
    cert = parent["certificate"]
    old_spine = parent["spine"]
    candidates = {"internal": [], "endpoint_or_alternate": []}
    for name, host in sorted(cert["host_of"].items(), key=lambda pair: pair[::-1]):
        if cert["widths"][name] != [1] + [0] * len(cert["directions"]):
            continue
        core = base_graph(set(cert["core"]) | {name}, parent["core"]["edges"] + [[host, name]])
        witnesses = paths_through_internal(core)
        if not witnesses:
            continue
        slot = "internal" if host in old_spine[1:-1] else "endpoint_or_alternate"
        if slot == "endpoint_or_alternate":
            witnesses = [path for path in witnesses if name in (path[0], path[-1])]
            if not witnesses:
                continue
        baseline = cert["baseline"] | {host: cert["baseline"][host] - 1, name: 0}
        degrees = links(core)
        require(all(baseline[v] + int(v == name) >= 1 for v, adj in degrees.items() if len(adj) == 1),
                "Full marked target would demote a required actual core leaf")
        candidates[slot].append(dict(parent=parent["key"], host=host, promoted=name, kind=slot,
                                     spine=witnesses[0], core=core, constant=baseline,
                                     lower_quota={name: 1}, face_demotions=[name]))
    return [dict(values[0], key=f"{parent['key']}:{kind}")
            for kind, values in candidates.items() if values]


def materialize_cell(parent, mode, order, directions, old_to_new, *, site=None, prior=None, suffix=None):
    lifted = site is not None
    face = project(parent, old_to_new, site["promoted"] if lifted else None)
    retained = sorted(old_to_new.values())
    require(len(set(retained)) == len(retained) and all(directions[j] == d for j, d in
            zip(retained, face["directions"])), "Retained color changed actual physical demand")
    graph_core = site["core"] if lifted else parent["core"]
    require(face["baseline"] == (site["constant"] if lifted else parent["constant"]),
            "Projected face changed its constant physical quota")
    owner = dict(face["host_of"])
    all_names = set(face["graph"]["vertices"])
    additions = []
    for j, demand in enumerate(directions):
        if j in retained:
            continue
        names = {}
        for host, q in sorted(demand.items()):
            names[host] = []
            ordinal = 1
            while len(names[host]) < q:
                v = f"leaf:{host}:{ordinal:02}"
                ordinal += 1
                if v in all_names:
                    continue
                names[host].append(v)
                all_names.add(v)
                owner[v] = host
        additions.append(dict(color=j, demand=demand, names=names))
    target_graph = base_graph(all_names, graph_core["edges"] + list(owner.items()))
    target = dict(graph=target_graph, core=face["core"], host_of=owner, baseline=face["baseline"],
                  directions=directions, width_domain={"lower": [0] * len(directions),
                      "quota_lower": site["lower_quota"] if lifted else {}})
    name = (site["key"] if lifted else parent["key"]) + f":{mode}"
    if suffix is not None:
        name += f":{suffix}"
    row = dict(key=name, branch="B" if lifted else "A", mode=mode, parent=parent["key"],
               parent_identity=parent["identity"], site=site["key"] if lifted else None,
               order=order, face=face, retained_colors=retained, parent_to_target=old_to_new,
               additions=additions, target=target, prior=prior or [])
    return dict(row, identity=digest({k: row[k] for k in ("parent_identity", "face", "retained_colors", "additions", "target")}))


def compare_prior(parent, order, previous, results):
    source = previous[parent["provenance"]["role"]]
    matches = [r for r in previous.values() if all(r[k] == source[k] for k in ("core", "constant", "p", "a"))
               and r["order"] == order]
    for r in matches:
        require(r["key"] in results, "Potential exact inherited target is outside D429 result scope")
    require(not matches, "Unexpected D429 adjacent-target overlap requires exact same-base receipt crosswalk")
    return []


def admitted_roster():
    require(identity((DOC / "ISSUED_PACKET.txt").read_bytes())["sha256"] == PACKET, "D430 issued packet differs")
    fresh, inherited, old_rows, results, bindings = retained_d429()
    bindings[f"{DOC.relative_to(ROOT).as_posix()}/ISSUED_PACKET.txt"] = identity((DOC / "ISSUED_PACKET.txt").read_bytes())
    a_parents = [p for p in fresh if p["sheet"] == "full"]
    chosen = []
    for case in ("A3", "A4", "B", "D"):
        offers = [p for p in fresh if p["provenance"]["role"].split(":")[0] == case]
        chosen.append(min(offers, key=lambda p: (p["provenance"]["P"] != "EXHAUSTED", p["provenance"]["role"],
                                                p["provenance"]["baseline_ordinal"])))
    b_parents = inherited + chosen + [path_parent(n) for n in (4, 6, 8)]
    parents = {p["key"]: p for p in a_parents + b_parents}
    trials = []
    for p in a_parents:
        for i in range(len(p["order"]) - 1):
            order = list(p["order"])
            order[i], order[i + 1] = order[i + 1], order[i]
            keep = {j: j for j in range(len(order)) if j != i + 1}
            trials.append(materialize_cell(p, "exchange", order, nested_directions(order, p["steps"]), keep,
                                           prior=compare_prior(p, order, old_rows, results), suffix=i))
    sites = [s for p in b_parents for s in promotion_sites(p)]
    for site in sites:
        p = parents[site["parent"]]
        w = site["promoted"]
        existing = p["certificate"]["directions"]
        for amount, mode in [(1, "single"), (2, "double")]:
            trials.append(materialize_cell(p, mode, p["order"] + [w], existing + [{w: amount}],
                                           {j: j for j in range(len(existing))}, site=site))
        for i in range(len(existing) + 1):
            order = p["order"][:i] + [w] + p["order"][i:]
            dirs = nested_directions(order, p["steps"] | {w: 1})
            keep = {j: j + 1 for j in range(i, len(existing))}
            trials.append(materialize_cell(p, "mixed", order, dirs, keep, site=site, suffix=i))
    unique = {}
    aliases = []
    for row in trials:
        same = unique.setdefault(row["identity"], row)
        if row is not same:
            aliases.append(dict(removed=row["key"], kept=same["key"], identity=row["identity"]))
    cells = list(unique.values())
    counts = dict(Counter(r["mode"] for r in cells))
    require(len(a_parents) == 21 and counts.get("exchange") <= 53 and len(b_parents) == 19 and len(sites) <= 38 and
            len(cells) <= 350 and len({r["key"] for r in cells}) == len(cells), "D430 roster exceeds issued bounds")
    require(all(len(r["additions"]) <= 5 and len(r["target"]["graph"]["vertices"]) <= 45 and
                len(r["face"]["core"]) <= 9 and sum(r["face"]["baseline"].values()) + len(r["face"]["core"]) <= 16
                for r in cells), "D430 target violates dimension or allocation bounds")
    return dict(authority=ACCEPTANCE, purpose="D430 literal affine renewal and chamber exchange", bindings=bindings,
                parents=parents, a_parents=[p["key"] for p in a_parents], b_parents=[p["key"] for p in b_parents],
                sites=sites, cells=cells, aliases=aliases, counts=counts)


def main():
    data = admitted_roster()
    private = ALLOC / "FROZEN.json"
    public = DOC / "FROZEN.json"
    require(not private.exists() and not public.exists(), "D430 freeze outputs already exist")
    private.parent.mkdir(parents=True, exist_ok=True)
    write(private, data)
    compact = dict(authority=data["authority"], purpose=data["purpose"], private=identity(private.read_bytes()),
                   bindings=data["bindings"], counts=data["counts"], aliases=data["aliases"],
                   a_parent_count=len(data["a_parents"]), b_parent_count=len(data["b_parents"]),
                   parents={k: {"identity": p["identity"], "provenance": p["provenance"]}
                            for k, p in data["parents"].items()},
                   sites=[{k: s[k] for k in ("key", "parent", "kind", "host", "promoted", "spine")} for s in data["sites"]],
                   cells=[dict(key=r["key"], identity=r["identity"], parent=r["parent"], site=r["site"],
                               mode=r["mode"], branch=r["branch"], retained_colors=r["retained_colors"],
                               depth=len(r["additions"]), vertices=len(r["target"]["graph"]["vertices"]),
                               graph_identity=digest(r["target"]["graph"]), prior=r["prior"]) for r in data["cells"]])
    write(public, compact)
    print(json.dumps(dict(counts=data["counts"], aliases=len(data["aliases"]), sites=len(data["sites"]),
                          parents=len(data["parents"]), private=identity(private.read_bytes()),
                          public=identity(public.read_bytes()), max_target=max(x["vertices"] for x in compact["cells"])),
                     sort_keys=True))


if __name__ == "__main__":
    main()
