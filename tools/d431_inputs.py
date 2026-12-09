"""Freeze exact D431 scaffold geometries, named affine faces and structural transports."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from d422_inputs import base_graph, require, write
from d428_inputs import digest, links
from d430_inputs import certificate, nested_directions

DOC = ROOT / "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION"
ALLOC = ROOT / "runs/d431-scaffold-a931"
AUTHORITY = "20e7c1f2f15f986a99b521c3ece2cd1338684a3c"
PACKET = "14286aad12f267a066de27cf8aa4a1f8943b3ba49b48eae28077422c694a288f"
PURPOSE = "D431 exact literal scaffold promotion and common faces"
OLDER = {
    428: ("D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE", 699, "2e4484b6edd399f231a4c51ad3a21eacd4e5662950a260977186a97df4be8e36"),
    429: ("D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS", 197, "d8bcb310546d25334d855c74d74a5d3e5af69610e82d416e5d67254468d9868c"),
    430: ("D430_NQLS_AFFINE_FACE_RENEWAL", 1384, "90f07bebfafd5a26ad3419c4526940416c648574581484a4f895fdf3209bf07d"),
}
SOURCES = [
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/PROOFS.md",
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/PROOFS.md",
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/D362_ACCEPTANCE.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/PROOFS.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/SYNTHESIS.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/SYNTHESIS_REVIEW.md",
    "research/D282_WEIGHTED_BLOCK_RECONSTRUCTION.md",
    "research/D283_AFFINE_STRUCTURE_ATTACHMENT.md",
    "research/D284_DORMANT_BANK_COMPATIBILITY.md",
    "evidence/validation/D309_COMMON_CENTER_EXCHANGE/PROOFS.md",
    "evidence/validation/D335_CERTIFICATION_RECOVERY/PROOFS.md",
    "evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/PROOFS.md",
    "evidence/validation/D419_GROWTH_CIRCULATION/PROOFS.md",
]


def identity(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def edge(u, v):
    return tuple(sorted((u, v)))


def graph_edges(graph):
    return {edge(u, v) for u, v in graph["edges"]}


def history():
    """Read sealed prior evidence as immutable bytes. No historical predicate is executed."""
    source_rows = {}
    bindings = {p: identity((ROOT / p).read_bytes()) for p in SOURCES}
    summary = {}
    for old, (relative, n, archive_sha) in OLDER.items():
        path = f"evidence/validation/{relative}/CUSTODY_I.json"
        raw = (ROOT / path).read_bytes()
        bindings[path] = identity(raw)
        custody = json.loads(raw)
        require(custody["archive"]["sha256"] == archive_sha and custody["members"] == n,
                f"D{old} previously accepted local custody identity drift")
        for item in (v for v in custody.values() if isinstance(v, dict)):
            expected = {k: item[k] for k in ("bytes", "sha256")}
            require(identity((ROOT / item["path"]).read_bytes()) == expected, "Historical custody bytes drifted")
            bindings[item["path"]] = expected
        inventory = json.loads((ROOT / custody["inventory"]["path"]).read_bytes())["files"]
        with ZipFile(ROOT / custody["archive"]["path"]) as z:
            actual = z.namelist()
            require(len(actual) == len(set(actual)) == n and set(actual) == set(inventory) and z.testzip() is None,
                    f"D{old} historical ZIP member list or CRC differs")
            for member in actual:
                content = z.read(member)
                require(identity(content) == inventory[member] and content == (ROOT / member).read_bytes(),
                        f"D{old} raw historical member or retained loose bytes differ")
            source_rows[old] = json.loads(z.read(custody["private_freeze"]["path"]))
        summary[str(old)] = {"members": n, "archive": archive_sha, "freeze": custody["private_freeze"]["sha256"]}
    return source_rows, bindings, summary


def configurations():
    for n in (3, 5, 7):
        spine = [f"s{i}" for i in range(n)]
        c, o1, o2 = spine[n // 2], spine[0], spine[-1]
        path = base_graph(spine, list(zip(spine[:-1], spine[1:])))
        for pattern, parents in (("A", [c, c]), ("B", [o1, o2]), ("C", [c, c, o1])):
            owner = {f"w{i}": donor for i, donor in enumerate(parents, 1)}
            marked = base_graph(set(spine) | set(owner), path["edges"] + list(owner.items()))
            adj = links(marked)
            require(all(h in spine for h, linked in adj.items() if len(linked) >= 2) and
                    all(tuple(adj[w]) == (u,) for w, u in owner.items()), "Not a legal literal marked scaffold")
            for stratum in ("O", "M"):
                old_constant = dict.fromkeys(spine, 0) | ({o1: 1, o2: 1} if stratum == "O" else {o1: 2, o2: 1, c: 2})
                expanded = old_constant | dict.fromkeys(owner, 0)
                scaffold = old_constant.copy()
                for u in owner.values():
                    scaffold[u] += 1
                require(all(q >= 1 for s, q in scaffold.items() if s in (o1, o2)), "Path scaffold endpoint demoted")
                require(all(expanded[h] >= 1 for h in spine if len(adj[h]) == 1), "Actual target core endpoint demoted")
                require(all(scaffold[h] == expanded[h] + list(owner.values()).count(h) for h in spine),
                        "Reserved physical quota debit disagrees")
                yield dict(key=f"P{n}:{pattern}:{stratum}", n=n, pattern=pattern, stratum=stratum,
                           path=path, spine=spine, marked=marked, promoted=list(owner), donors=owner,
                           old_hosts=[o1, o2], constant=expanded, scaffold_constant=scaffold,
                           anchor=(n, pattern, stratum) == (5, "A", "O"))


def chamber_orders(c):
    w = c["promoted"]
    a, b = c["old_hosts"]
    if c["anchor"]:
        return [list(p) for p in permutations([a, b] + w)]
    return [w + [a, b], [a, b] + w, [a, w[0], b] + w[1:], [w[0], a] + w[1:] + [b]]


def path_geometry(c, sense, old_order):
    path, n = c["spine"], c["n"]
    ranks = dict(zip(path, [i // 2 if i % 2 == 0 else n - 1 - i // 2 for i in range(n)]))
    by_rank = sorted(path, key=ranks.__getitem__)
    d = nested_directions(old_order, dict.fromkeys(old_order, 2))
    widths = {v: [1, 0, 0] for v in [*path, *c["promoted"]]}
    owners = dict(c["donors"])
    order, blocks = [], {}
    for position, v in enumerate(by_rank):
        order.append(v)
        host = by_rank[n - 1 - position]
        reserved = sorted(w for w, parent in c["donors"].items() if parent == host)
        stock = []
        colors = [0] * c["constant"][host] + [i + 1 for i, demand in enumerate(d) for _ in range(demand.get(host, 0))]
        for i, color in enumerate(colors, 1):
            leaf = f"leaf:{host}:{i:02}"
            widths[leaf] = [int(j == color) for j in range(3)]
            owners[leaf] = host
            stock.append(leaf)
        # Near to far is opposite numerical order precisely when the host is to the right.
        near_to_far = reserved + stock if sense == "Near" else stock + list(reversed(reserved))
        literal = near_to_far if ranks[host] <= position else list(reversed(near_to_far))
        order.extend(literal)
        blocks[host] = dict(gap=position + 1, near_to_far=near_to_far, literal=literal)
    labels = {v: i for i, v in enumerate(order)}
    edges = sorted(base_graph(order, c["path"]["edges"] + list(owners.items()))["edges"],
                   key=lambda uv: abs(labels[uv[0]] - labels[uv[1]]))
    scaffold = certificate(c["path"]["vertices"], owners, order, edges, widths)
    require(scaffold["baseline"] == c["scaffold_constant"] and scaffold["directions"] == d,
            "D360 scaffold width vector changes the actual construction domain")
    promoted = certificate(c["marked"]["vertices"], {v: u for v, u in owners.items() if v not in c["donors"]},
                           order, edges, widths)
    require(promoted["baseline"] == c["constant"] and promoted["directions"] == d and
            scaffold["labels"] == promoted["labels"] and scaffold["graph"] == promoted["graph"],
            "Simultaneous reclassification changed an actual retained label or edge")
    key = f"{c['key']}:{sense}:{'-'.join(old_order)}"
    return dict(key=key, config=c["key"], geometry=sense, order=old_order, identity=digest(promoted),
                scaffold=scaffold, certificate=promoted, ranks=ranks, blocks=blocks,
                provenance={"kind": "independent D360/D362 alternating-extreme reverse gap",
                            "sources": SOURCES[:3], "spine_orientation": list(path)})


def common_face(parent, mapping):
    cert = parent["certificate"]
    source = sorted(mapping, key=mapping.__getitem__)
    widths = {v: [w[0], *(w[j + 1] for j in source)] for v, w in cert["widths"].items()}
    vertex = [v for v in cert["object_order"] if any(widths[v])]
    active = set(vertex)
    edges = [e for e in cert["edge_order"] if set(e) <= active]
    owners = {v: h for v, h in cert["host_of"].items() if v in active}
    return certificate(cert["core"], owners, vertex, edges, {v: widths[v] for v in vertex})


def assemble(c, parent, branch, mode, order, directions, retained, ordinal):
    face = common_face(parent, retained)
    kept = sorted(retained.values())
    require(face["directions"] == [directions[j] for j in kept] and face["baseline"] == c["constant"],
            "Misbound old suffix under exact common face projection")
    owners = dict(face["host_of"])
    active = set(face["graph"]["vertices"])
    add = []
    for j, demand in enumerate(directions):
        if j in kept:
            continue
        names = {}
        for h, count in sorted(demand.items()):
            names[h] = []
            i = 0
            while len(names[h]) < count:
                i += 1
                leaf = f"leaf:{h}:{i:02}"
                if leaf in active:
                    continue
                active.add(leaf)
                owners[leaf] = h
                names[h].append(leaf)
        add.append(dict(color=j, demand=demand, names=names))
    lower = dict.fromkeys(c["promoted"], 1)
    target = dict(graph=base_graph(active, c["marked"]["edges"] + list(owners.items())), core=face["core"],
                  host_of=owners, baseline=face["baseline"], directions=directions,
                  width_domain=dict(lower=[0] * len(directions), quota_lower=lower))
    q = Counter(owners.values())
    degrees = links(c["marked"])
    require(all(q[v] + len(neighbor) >= 2 for v, neighbor in degrees.items()) and
            all(q[w] >= 1 for w in lower), "Unit target does not have exactly its declared actual nonleaf core")
    full = len(kept) == 2
    row = dict(key=f"{c['key']}:{parent['geometry']}:{branch}:{ordinal}", config=c["key"],
               branch=branch, mode=mode, geometry=parent["geometry"], order=order, parent=parent["key"],
               parent_identity=parent["identity"], site=c["key"], face=face, retained_colors=kept,
               parent_to_target=retained, additions=add, target=target, prior=[],
               promoted=c["promoted"], full_parent=full)
    return dict(row, identity=digest({k: row[k] for k in ("parent_identity", "face", "retained_colors", "additions", "target")}))


def rename_demand(mapping, demand):
    return {mapping[h]: q for h, q in demand.items()}


def exact_transport(rep, alias, reflected=False):
    """Construct a complete rank-forced graph, order, coefficient and physical slot bijection."""
    a, b = rep["face"], alias["face"]
    if (rep["branch"], rep["retained_colors"], rep["full_parent"]) != (
            alias["branch"], alias["retained_colors"], alias["full_parent"]):
        return None
    if len(a["object_order"]) != len(b["object_order"]) or len(rep["additions"]) != len(alias["additions"]):
        return None
    right = list(reversed(b["object_order"])) if reflected else b["object_order"]
    pull = dict(zip(a["object_order"], right))
    if ({pull[v] for v in a["core"]} != set(b["core"]) or
            {pull[v]: pull[h] for v, h in a["host_of"].items()} != b["host_of"] or
            {pull[v]: w for v, w in a["widths"].items()} != b["widths"] or
            [edge(pull[u], pull[v]) for u, v in a["edge_order"]] != [edge(*e) for e in b["edge_order"]]):
        return None
    left_order = rep["order"] if rep["branch"] == "A" else [u for u in rep["order"] if u not in rep["promoted"]]
    right_order = alias["order"] if alias["branch"] == "A" else [u for u in alias["order"] if u not in alias["promoted"]]
    if [pull[u] for u in left_order] != right_order or {pull[u] for u in rep["promoted"]} != set(alias["promoted"]):
        return None
    for x, y in zip(rep["additions"], alias["additions"]):
        if x["color"] != y["color"] or rename_demand(pull, x["demand"]) != y["demand"]:
            return None
        for h, names in sorted(x["names"].items()):
            pull.update(zip(sorted(names), sorted(y["names"][pull[h]]), strict=True))
    left, right_target = rep["target"], alias["target"]
    if (set(pull) != set(left["graph"]["vertices"]) or set(pull.values()) != set(right_target["graph"]["vertices"]) or
            {edge(pull[u], pull[v]) for u, v in left["graph"]["edges"]} != graph_edges(right_target["graph"]) or
            {pull[v]: pull[h] for v, h in left["host_of"].items()} != right_target["host_of"] or
            rename_demand(pull, left["baseline"]) != right_target["baseline"] or
            [rename_demand(pull, d) for d in left["directions"]] != right_target["directions"] or
            left["width_domain"]["lower"] != right_target["width_domain"]["lower"] or
            rename_demand(pull, left["width_domain"]["quota_lower"]) != right_target["width_domain"]["quota_lower"]):
        return None
    return pull


def aliases_for(rows):
    reps = []
    aliases = []
    for row in rows:
        found = None
        for rep in reps:
            for reflected in (False, True):
                transform = exact_transport(rep, row, reflected)
                if transform is not None:
                    found = dict(removed=row["key"], kept=rep["key"], transport=transform, reflected=reflected,
                                 removed_identity=row["identity"], kept_identity=rep["identity"])
                    break
            if found:
                break
        if found:
            aliases.append(found)
        else:
            reps.append(row)
    return aliases


def old_exact_exclusion(rows, previous):
    """Prove no previous exact architecture match using marked physical quota invariants."""
    def zero_marked_leaves(core, quotas, graph=None):
        marked = set(core if isinstance(core, list) else core["vertices"])
        edges = graph["edges"] if graph is not None else core["edges"]
        d = Counter(v for edge_ in edges if set(edge_) <= marked for v in edge_)
        return sum(d[h] == 1 and quotas[h] == 0 for h in marked)

    old428 = [a for r in previous[428]["rows"] for a in [r["parent"], *r["children"]]]
    old429 = previous[429]["rows"]
    old430 = previous[430]["cells"]
    current = Counter(zero_marked_leaves(r["face"]["core"], r["face"]["baseline"], r["face"]["graph"]) for r in rows)
    prior = {"428": Counter(zero_marked_leaves(r["core"], r["constant"]) for r in old428),
             "429": Counter(zero_marked_leaves(r["core"], r["constant"]) for r in old429),
             "430": Counter(zero_marked_leaves(r["face"]["core"], r["face"]["baseline"], r["face"]["graph"]) for r in old430)}
    require(all(set(histo).isdisjoint(current) for histo in prior.values()),
            "Exact old marked-face replay needs a rank/edge/owner/width crosswalk")
    missing = {r["key"]: sum(x == 1 for x in r["additions"][0]["demand"].values()) for r in rows}
    past_single = [sum(x == 1 for x in o["demand"].values()) for r in old430 for o in r["additions"]]
    require(min(missing.values()) > max(past_single), "Prior D430 single-color demand crosswalk needs explicit audit")
    return dict(invariant="number of literal marked degree-one vertices with zero constant pendant quota", current=current,
                historical=prior, d430_missing_first_ones=dict(current_min=min(missing.values()),
                historical_max=max(past_single)), exact_historical_matches=[])


def roster():
    packet = (DOC / "ISSUED_PACKET.txt").read_bytes()
    require(identity(packet)["sha256"] == PACKET, "D431 issued packet differs")
    previous, bindings, custody = history()
    bindings[f"{DOC.relative_to(ROOT).as_posix()}/ISSUED_PACKET.txt"] = identity(packet)
    configurations_by_key = {c["key"]: c for c in configurations()}
    parents, rows = {}, []
    for c in configurations_by_key.values():
        for sense in ("Near", "Far"):
            control = defaultdict(list)
            for j, order in enumerate(chamber_orders(c)):
                old_order = [v for v in order if v in c["old_hosts"]]
                key = f"{c['key']}:{sense}:{'-'.join(old_order)}"
                if key not in parents:
                    parents[key] = path_geometry(c, sense, old_order)
                parent = parents[key]
                cut = max(order.index(w) for w in c["promoted"]) + 1
                keep = {old_order.index(v): j + cut for j, v in enumerate(order[cut:])}
                steps = dict.fromkeys(c["old_hosts"], 2) | dict.fromkeys(c["promoted"], 1)
                row = assemble(c, parent, "A", "simultaneous", order, nested_directions(order, steps), keep, j)
                rows.append(row)
                if row["full_parent"]:
                    control[key].append(row)
            for key, paired in sorted(control.items()):
                p = parents[key]
                order = list(p["order"]) + list(c["promoted"])
                add = dict.fromkeys(c["promoted"], 1)
                row = assemble(c, p, "B", "batch", order, p["certificate"]["directions"] + [add], {0: 0, 1: 1},
                               "-".join(p["order"]))
                first = paired[0]["additions"][0]
                require(all(a["face"] == row["face"] and a["additions"][0] == first for a in paired),
                        "B matched comparison changed inherited parent or first mixed predicate")
                require(first["demand"] == add | dict.fromkeys(c["old_hosts"], 2), "B mixed contrast changed actual quotas")
                row.update(matched_A=[a["key"] for a in paired], first_mixed=dict(face=digest(row["face"]),
                    identity=digest({"face": row["face"], "addition": first}), demand=first["demand"]))
                rows.append(row)
    counts = Counter(r["branch"] for r in rows)
    require(len(configurations_by_key) == 18 and len(parents) == 38 and counts == {"A": 184, "B": 38}
            and len({r["key"].casefold() for r in rows}) == len(rows), "Wrong D431 issued roster")
    require(all(len(r["additions"]) <= 5 and len(r["face"]["core"]) <= 10 and
                len(r["face"]["core"]) + sum(r["face"]["baseline"].values()) <= 15 and
                len(r["target"]["graph"]["vertices"]) <= 39 for r in rows), "D431 frozen dimensions exceed authority")
    aliases = aliases_for(rows)
    older = old_exact_exclusion(rows, previous)
    return dict(authority=AUTHORITY, purpose=PURPOSE, configs=configurations_by_key, parents=parents, cells=rows,
                aliases=aliases, historical=older | {"custody": custody}, bindings=bindings)


def main():
    data = roster()
    private = ALLOC / "FROZEN.json"
    public = DOC / "FROZEN.json"
    require(not private.exists() and not public.exists(), "D431 frozen output already exists")
    private.parent.mkdir(exist_ok=True, parents=True)
    write(private, data)
    compact = dict(authority=AUTHORITY, purpose=PURPOSE, private=identity(private.read_bytes()), bindings=data["bindings"],
        historical=data["historical"], configs=data["configs"], parents={k: {"identity": p["identity"], "order": p["order"],
            "scaffold_identity": digest(p["scaffold"])} for k, p in data["parents"].items()},
        aliases=[{k: v for k, v in alias.items() if k != "transport"} | {"transport_identity": digest(alias["transport"])}
                 for alias in data["aliases"]],
        cells=[{k: r[k] for k in ("key", "config", "branch", "mode", "geometry", "parent", "order", "identity",
                                 "full_parent", "retained_colors")} |
               {"depth": len(r["additions"]), "target_identity": digest(r["target"]["graph"]),
                "vertices": len(r["target"]["graph"]["vertices"]), "matched_A": r.get("matched_A", []),
                "first_mixed": r.get("first_mixed")} for r in data["cells"]])
    write(public, compact)
    alias_keys = {a["removed"] for a in data["aliases"]}
    print(json.dumps(dict(private=identity(private.read_bytes()), public=identity(public.read_bytes()),
                          configs=len(data["configs"]), parents=len(data["parents"]), total=len(data["cells"]),
                          aliases=len(alias_keys), fresh=Counter(r["branch"] for r in data["cells"] if r["key"] not in alias_keys),
                          historical=data["historical"]), sort_keys=True))


if __name__ == "__main__":
    main()
