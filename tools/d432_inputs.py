"""Authenticate the D431 source bank and freeze literal D432 structural edits."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from d422_inputs import base_graph, encode, require, write
from d428_inputs import digest, links
from lcl.verify import verify_certificate

DOC = ROOT / "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT"
OLD = ROOT / "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION"
ALLOC = ROOT / "runs/d432-plateau-a932"
AUTHORITY = "48da05adeb7ddfcb2000862b9e4e5151b62ae095"
PACKET = "e15f8cbc8f4610653e96ef832fee9fcd7a72c1396bcf5160e98fb0bb0cb060cb"
PURPOSE = "D432 exact affine plateau surgery and conditional activation"
ARCHIVE = "048aefb0dba8b79017351ea85f37609adc7cab2684b4305c38883fdd5ac860a3"
EXTRA = ["P3:A:M:Far:A:1", "P5:C:O:Far:A:0", "P7:B:O:Near:A:0"]


def identity(content):
    return dict(bytes=len(content), sha256=sha256(content).hexdigest())


def load(path):
    return json.loads(path.read_bytes())


def edge(u, v):
    return tuple(sorted((u, v)))


def edges(graph):
    return {edge(u, v) for u, v in graph["edges"]}


def direct_check(cert, expected, materials):
    """Independent literal rows and point checks, separate from the affine instrument."""
    graph, widths = cert["graph"], cert["widths"]
    order, spectral = cert["object_order"], cert["edge_order"]
    owners = cert["host_of"]
    d = len(cert["directions"]) + 1
    unit = [1] + [0] * (d - 1)
    marked, names = set(cert["core"]), set(order)
    expected_edges = edges(expected["graph"])
    require(all(cert[k] == expected[k] for k in ("graph", "core", "host_of", "baseline", "directions")),
            "Retained certificate changed its frozen original or quota vectors")
    require(names == set(graph["vertices"]) == set(widths) == marked | set(owners) and
            marked.isdisjoint(owners) and len(names) == len(order), "Wrong actual source names")
    require({edge(*e) for e in spectral} == expected_edges and len(spectral) == len(expected_edges), "Wrong exact edge permutation")
    require(all(len(w) == d and sum(w) == 1 and all(type(x) is int and x >= 0 for x in w) for w in widths.values()) and
            all(widths[v] == unit for v in marked), "Unexpected non-unit slot in issued retained bank")
    core_edges = {e for e in expected_edges if set(e) <= marked}
    require(len(core_edges) == len(marked) - 1 and expected_edges == core_edges | {edge(v, h) for v, h in owners.items()},
            "Retained source changes actual physical pendant ownership")
    for i, quota in enumerate([cert["baseline"], *cert["directions"]]):
        have = Counter()
        for v, h in owners.items():
            have[h] += widths[v][i]
        require(all(have[h] == quota.get(h, 0) for h in marked), "Wrong source quota coefficients")
    rank = {v: i for i, v in enumerate(order)}
    paid = [0] * d
    for u, v in spectral:
        lo, hi = sorted((rank[u], rank[v]))
        actual = [sum(widths[x][i] for x in order[lo + 1:hi]) for i in range(d)]
        require(actual == paid, "Independent literal affine row differs")
        owner = u if u in owners else v if v in owners else None
        width = widths[owner] if owner else unit
        paid = [a + b for a, b in zip(paid, width)]
    points = [[0] * (d - 1), [1] * (d - 1), [2 if i % 2 == 0 else 0 for i in range(d - 1)]]
    require([p["parameters"] for p in materials] == points, "Source literal validation points differ")
    for point in materials:
        params = point["parameters"]
        labels, incidence, have = {}, set(core_edges), Counter()
        for j, v in enumerate(order):
            size = sum(a * b for a, b in zip(widths[v], [1, *params]))
            for i in range(size):
                name = v if i == 0 else f"@D428:{j}:{i}"
                require(name not in labels, "Retained point reuses an actual name")
                labels[name] = len(labels)
                if v in owners:
                    incidence.add(edge(name, owners[v]))
                    have[owners[v]] += 1
        actual_graph = base_graph(labels, incidence)
        require(actual_graph == point["graph"] and labels == point["labels"] and
                sorted(abs(labels[u] - labels[v]) for u, v in incidence) == list(range(1, len(labels))) and
                verify_certificate(actual_graph, labels)["valid"], "Independent named materialization differs")
        require(all(have[h] == cert["baseline"][h] + sum(a * v.get(h, 0) for a, v in zip(params, cert["directions"]))
                    for h in marked), "Named point violates its physical source quotas")
        if all(params):
            require(actual_graph == graph, "Unit point is not the selected source")
    return dict(rows=len(spectral), coefficients=len(spectral) * d, point_orders=[len(x["labels"]) for x in materials])


def source_bank():
    custody = load(OLD / "CUSTODY_I.json")
    require(custody["archive"]["sha256"] == ARCHIVE and custody["members"] == 1168, "D431 accepted archive differs")
    bindings = {}
    for a in (v for v in custody.values() if isinstance(v, dict)):
        raw = (ROOT / a["path"]).read_bytes()
        require(identity(raw) == {k: a[k] for k in ("bytes", "sha256")}, "D431 file identity differs")
        bindings[a["path"]] = identity(raw)
    for doc in [OLD / p for p in ("CUSTODY_I.json", "ANCHOR_COVERAGE.json", "WITNESS_INDEX.json", "RESULTS.json",
                                "PROOFS.md", "SYNTHESIS.md", "SYNTHESIS_REVIEW.md", "MANIFEST.json")]:
        bindings[doc.relative_to(ROOT).as_posix()] = identity(doc.read_bytes())
    inventory = load(ROOT / custody["inventory"]["path"])["files"]
    anchor = load(OLD / "ANCHOR_COVERAGE.json")
    locator = {x["key"]: x for x in load(OLD / "WITNESS_INDEX.json")["witnesses"]}
    pub_results = {x["key"]: x for x in load(OLD / "RESULTS.json")["cells"]}
    require(len(anchor["canonical"]) == 12 and len(locator) == 70, "Wrong exact D431 source roster")
    desired = anchor["canonical"] + EXTRA
    require(len(set(desired)) == 15, "Duplicate requested source")
    sources = {}
    with ZipFile(ROOT / custody["archive"]["path"]) as z:
        members = z.namelist()
        require(len(members) == len(set(members)) == len(inventory) == 1168 and
                set(members) == set(inventory) and z.testzip() is None, "D431 sealed census or CRC differs")
        for p in members:
            raw = z.read(p)
            require(raw == (ROOT / p).read_bytes() and identity(raw) == inventory[p], "D431 archived source was altered")
        before = json.loads(z.read(custody["private_freeze"]["path"]))
        rows = {x["key"]: x for x in before["cells"]}
        native = json.loads(z.read(custody["native_final"]["path"]))
        a_selected = {a["cell"]: a for a in anchor["selected"]}
        require(len(rows) == 222 and len(native["results"]) == 194 and not native["final_native"]["active_processes"],
                "D431 original roster or final native records changed")
        for key in desired:
            item, row, actual = locator[key], rows[key], native["results"][key]
            require(item["alias_of"] is None and row["branch"] == "A" and item["pointer"] == "/witness/certificate" and
                    pub_results[key]["status"] == "POSITIVE" and pub_results[key]["identity"] == row["identity"] and
                    actual["authenticated"] and actual["classifier"] == "SEALED", "Source is not a fresh exact D431 positive")
            raw = z.read(item["path"])
            result = json.loads(raw)
            require(result["key"] == key and result["status"] == "POSITIVE" and
                    actual["receipt"]["files"]["RESULT.json"] == identity(raw)["sha256"], "D431 result locator differs")
            witness = result["witness"]
            cert = witness["certificate"]
            require(identity(encode(cert)) == item["certificate"], "Complete source certificate differs from exact witness hash")
            if key in anchor["canonical"]:
                require(a_selected[key]["order"] == row["order"] and
                        a_selected[key]["source"]["certificate"] == item["certificate"] and
                        a_selected[key]["larger_at_near_port"] == "w1", "D431 canonical anchor source binding differs")
            verified = direct_check(cert, row["target"], witness["materializations"])
            require((verified["rows"], verified["coefficients"]) == (item["rows"], item["coordinates"]),
                    "D431 reviewed affine counts differ")
            config = before["configs"][row["config"]]
            sources[key] = dict(key=key, identity=digest(cert), certificate=cert, spine=config["spine"],
                  order=row["order"], guard=row["target"]["width_domain"], config=row["config"],
                  donors=config["donors"], promoted=row["promoted"], old_hosts=config["old_hosts"],
                  locator=dict(path=item["path"], pointer=item["pointer"], identity=item["certificate"],
                               result=identity(raw), operand=row["identity"]), verified=verified)
    return sources, bindings, before


def edit_pair(source, kind, anchor, amount):
    cert = source["certificate"]
    spine = list(source["spine"])
    prefix = f"D432:{source['key']}:{kind}:{'-'.join(anchor)}:{amount}"
    new = [f"{prefix}:{i}" for i in range(amount)]
    core, host_of, baseline = set(cert["core"]), dict(cert["host_of"]), dict(cert["baseline"])
    old_guard = source["guard"]
    width_domain = dict(lower=old_guard["lower"], quota_lower=dict(old_guard["quota_lower"]))
    removed, new_host, mandatory = [], None, None
    if kind == "subdivide":
        a, b = anchor
        start = spine.index(a)
        require(spine[start + 1] == b and edge(a, b) in edges(cert["graph"]), "Not a consecutive actual spine edge")
        removed = [edge(a, b)]
        path = [a, *new, b]
        additions = [edge(u, v) for u, v in zip(path[:-1], path[1:])]
        spine[start + 1:start + 1] = new
        core.update(new)
        baseline.update(dict.fromkeys(new, 0))
    else:
        u, = anchor
        new_host, mandatory = new
        core.add(new_host)
        host_of[mandatory] = new_host
        baseline[new_host] = 1
        width_domain["quota_lower"][new_host] = 1
        additions = [edge(u, new_host), edge(new_host, mandatory)]
        if kind == "endpoint":
            require(u == spine[0] or u == spine[-1], "Selected name is not an actual endpoint of the issued spine")
            if u == spine[0]:
                spine.insert(0, new_host)
            else:
                spine.append(new_host)
    names = set(cert["graph"]["vertices"])
    require(names.isdisjoint(new), "Structural edit reused an old actual name")
    payments = (edges(cert["graph"]) - set(removed)) | set(additions)
    graph = base_graph(names | set(new), payments)
    require(len(additions) == len(removed) + len(new) and len(payments) == len(names) + len(new) - 1,
            "Edit fails exact named tree counts")
    unit = [1] + [0] * len(cert["directions"])
    widths = dict(cert["widths"]) | dict.fromkeys(new, unit)
    target = dict(graph=graph, core=sorted(core), host_of=host_of, baseline=baseline, widths=widths,
                  directions=cert["directions"], width_domain=width_domain)
    marked_graph = base_graph(core, [e for e in payments if set(e) <= core])
    adjacency = links(marked_graph)
    require(all(b in adjacency[a] for a, b in zip(spine[:-1], spine[1:])) and
            all(h in spine for h, adj in adjacency.items() if len(adj) > 1), "Edited spine does not witness actual caterpillar core")
    unit_quota = Counter(host_of.values())
    require(all(len(adj) + unit_quota[h] >= 2 for h, adj in adjacency.items()) and
            all(baseline[h] >= 1 or width_domain["quota_lower"].get(h, 0) >= 1
                for h, adj in adjacency.items() if len(adj) == 1), "Edited nonleaf-core guards are incomplete")
    activation = None
    if new_host is not None:
        pure = {new_host: 1}
        mixed = cert["directions"][0] | pure
        pools = {h: [f"{prefix}:grow:{h}:{i}" for i in range(q)] for h, q in sorted(mixed.items())}
        flat = {v for x in pools.values() for v in x}
        require(len(flat) == sum(mixed.values()) and flat.isdisjoint(graph["vertices"]), "Invalid literal growth names")
        activation = dict(host=new_host, mandatory_leaf=mandatory, pure_names={new_host: pools[new_host]},
                          mixed_names=pools, demand_pure=pure, demand_mixed=mixed,
                          width_domain=dict(lower=old_guard["lower"] + [0], quota_lower=width_domain["quota_lower"]),
                          normalized_order=[new_host, *source["order"]], old_first_column=0)
    edit = dict(kind=kind, inserted=new, deleted_edges=[list(e) for e in removed],
                added_edges=[list(e) for e in sorted(additions)], new_host=new_host, mandatory_leaf=mandatory,
                spine=spine, anchor=anchor)
    key = prefix.removeprefix("D432:")
    return dict(key=key, source=source["key"], target=target, edit=edit, activation=activation,
                identity=digest({"source": source["identity"], "edit": edit, "target": target, "activation": activation}))


def rename(mapping, demand):
    return {mapping[v]: x for v, x in demand.items()}


def source_map(a, b, reflected):
    x, y = a["certificate"], b["certificate"]
    old, current = x["object_order"], y["object_order"]
    if len(old) != len(current) or len(x["directions"]) != len(y["directions"]):
        return None
    right = list(reversed(current)) if reflected else current
    m = dict(zip(old, right, strict=True))
    if ({m[v] for v in x["core"]} != set(y["core"]) or rename(m, x["widths"]) != y["widths"] or
            {m[v]: m[h] for v, h in x["host_of"].items()} != y["host_of"] or
            [edge(m[u], m[v]) for u, v in x["edge_order"]] != [edge(*e) for e in y["edge_order"]] or
            [m[v] for v in a["order"]] != b["order"] or rename(m, a["guard"]["quota_lower"]) != b["guard"]["quota_lower"] or
            a["guard"]["lower"] != b["guard"]["lower"]):
        return None
    return m


def aliases(sources, pairs, cells):
    """Check ordered primitive source identities and record the context-distinct append aliases."""
    same = []
    for a in sources.values():
        for b in sources.values():
            if a["key"] < b["key"]:
                for rev in (False, True):
                    m = source_map(a, b, rev)
                    if m is not None:
                        same.append(dict(from_=a["key"], to=b["key"], reflected=rev, transport=m))
    require(not same, "Cross-source exact overlap requires a separately reviewed edit transport")
    old_branches = {(p["source"], tuple(p["edit"]["anchor"])): p for p in pairs.values() if p["edit"]["kind"] == "branch"}
    by_pair = {(r["pair"], r["branch"]): r for r in cells}
    physical, lane_aliases = [], []
    for alias in pairs.values():
        if alias["edit"]["kind"] != "endpoint":
            continue
        rep = old_branches[alias["source"], tuple(alias["edit"]["anchor"])]
        m = dict(zip(rep["edit"]["inserted"], alias["edit"]["inserted"], strict=True))
        x, y = rep["target"], alias["target"]
        m.update({v: v for v in x["graph"]["vertices"] if v not in m})
        require({edge(m[u], m[v]) for u, v in x["graph"]["edges"]} == edges(y["graph"]) and
                {m[v] for v in x["core"]} == set(y["core"]) and rename(m, x["widths"]) == y["widths"] and
                {m[v]: m[h] for v, h in x["host_of"].items()} == y["host_of"] and
                rename(m, x["baseline"]) == y["baseline"] and [rename(m, d) for d in x["directions"]] == y["directions"] and
                rename(m, x["width_domain"]["quota_lower"]) == y["width_domain"]["quota_lower"] and
                [m[v] for v in sorted(m)] == sorted(m.values()), "False structural endpoint/branch transport")
        g = {}
        l, r = rep["activation"], alias["activation"]
        for mode in ("pure", "mixed"):
            require(rename(m, l[f"demand_{mode}"]) == r[f"demand_{mode}"], "Alias changes G physical demand")
            g[mode] = m | {u: v for h, names in l[f"{mode}_names"].items()
                           for u, v in zip(names, r[f"{mode}_names"][m[h]], strict=True)}
            require([g[mode][v] for v in sorted(g[mode])] == sorted(g[mode].values()), "G name ordering is not equivariant")
        a = dict(removed=alias["key"], kept=rep["key"], transport=m, reflected=False, activation_transport=g,
                 context_distinct=True)
        physical.append(a)
        for branch in ("F", "P"):
            q, p = by_pair[alias["key"], branch], by_pair[rep["key"], branch]
            lane_aliases.append(dict(a, removed=q["key"], kept=p["key"], removed_identity=q["identity"], kept_identity=p["identity"]))
    return physical, lane_aliases


def prior_profiles(pairs, previous):
    """Compare actual marked-core edge and quota profiles without testing old predicates."""
    def profile(target):
        core = set(target["core"])
        adj = links(base_graph(core, [e for e in target["graph"]["edges"] if set(e) <= core]))
        colors = {v: (target["baseline"][v], *(d.get(v, 0) for d in target["directions"])) for v in core}

        def rooted(u, parent):
            return colors[u], tuple(sorted(rooted(v, u) for v in adj[u] if v != parent))

        return min(rooted(v, None) for v in core)

    historical = defaultdict(list)
    for row in previous["cells"]:
        historical[profile(row["target"])].append(row["key"])
    found = {p["key"]: historical[profile(p["target"])] for p in pairs.values() if profile(p["target"]) in historical}
    require(not found, "Potential exact prior D431 target profile requires literal archive transport")
    return dict(earlier_source="D431 full 222-cell target roster", equal_marked_profile=found)


def roster():
    issued = (DOC / "ISSUED_PACKET.txt").read_bytes()
    require(identity(issued)["sha256"] == PACKET, "D432 exact issued contract differs")
    sources, bindings, previous = source_bank()
    bindings[f"{DOC.relative_to(ROOT).as_posix()}/ISSUED_PACKET.txt"] = identity(issued)
    pairs = {}
    for source in sources.values():
        s = source["spine"]
        offers = [("subdivide", [a, b], k) for a, b in zip(s[:-1], s[1:]) for k in (1, 2)]
        offers.extend(("branch", [u], 2) for u in s)
        offers.extend(("endpoint", [u], 2) for u in (s[0], s[-1]))
        require(len(offers) == 3 * len(s), "Wrong exact structural edit formula")
        for kind, anchor, amount in offers:
            p = edit_pair(source, kind, anchor, amount)
            require(p["key"] not in pairs, "Duplicate literal edit key")
            pairs[p["key"]] = p
    cells = []
    for p in pairs.values():
        for lane in ("F", "P"):
            row = dict(key=f"{lane}:{p['key']}", branch=lane, pair=p["key"], source=p["source"])
            cells.append(dict(row, identity=digest({"branch": lane, "pair": p["identity"]})))
    require(len(sources) == 15 and len(pairs) == 225 and len(cells) == 450 and sum(p["activation"] is not None for p in pairs.values()) == 105,
            "Issued exact D432 roster changed")
    pair_aliases, cell_aliases = aliases(sources, pairs, cells)
    sizes = []
    for p in pairs.values():
        t = p["target"]
        for growth in ([None, p["activation"]["demand_mixed"]] if p["activation"] else [None]):
            dirs = t["directions"] + ([growth] if growth else [])
            constant = sum(w[0] for w in t["widths"].values())
            formal = len(t["graph"]["vertices"]) + sum(growth.values() if growth else [])
            mixed = constant + sum(2 * sum(a.values()) for i, a in enumerate(dirs) if i % 2 == 0)
            sizes.append((constant, formal, len(dirs), max(mixed, formal, constant)))
    maxima = dict(zip(("constant", "formal", "growth", "point"), map(max, zip(*sizes)), strict=True))
    require(all(n <= bound for n, bound in zip(maxima.values(), (17, 49, 6, 98))), "D432 maxima exceed envelope")
    return dict(purpose=PURPOSE, authority=AUTHORITY, sources=sources, pairs=pairs, cells=cells, aliases=cell_aliases,
                pair_aliases=pair_aliases, historical=prior_profiles(pairs, previous), maxima=maxima, bindings=bindings)


def main():
    data = roster()
    private, public = ALLOC / "FROZEN.json", DOC / "FROZEN.json"
    require(not private.exists() and not public.exists(), "D432 freeze outputs already exist")
    private.parent.mkdir(exist_ok=True, parents=True)
    write(private, data)
    compact = dict(authority=AUTHORITY, purpose=PURPOSE, private=identity(private.read_bytes()), bindings=data["bindings"],
        maxima=data["maxima"], historical=data["historical"], cells=data["cells"],
        sources={k: {f: x[f] for f in ("identity", "spine", "order", "guard", "config", "locator", "verified")}
                 for k, x in data["sources"].items()},
        pairs={k: {"identity": p["identity"], "source": p["source"], "kind": p["edit"]["kind"], "anchor": p["edit"]["anchor"],
                   "original": digest(p["target"]["graph"]), "growth_scope": digest(p["activation"]),
                   "mandatory": p["edit"]["mandatory_leaf"], "spine": p["edit"]["spine"]} for k, p in data["pairs"].items()},
        aliases=[{k: v for k, v in a.items() if k not in ("transport", "activation_transport")} |
                 dict(transport_identity=digest(a["transport"]), activation_identity=digest(a["activation_transport"]))
                 for a in data["aliases"]])
    write(public, compact)
    print(json.dumps(dict(private=identity(private.read_bytes()), public=identity(public.read_bytes()), sources=len(data["sources"]),
                          pairs=len(data["pairs"]), pair_aliases=len(data["pair_aliases"]), cell_aliases=len(data["aliases"]),
                          max_sizes=data["maxima"], historical_equal_marked_profiles=len(data["historical"]["equal_marked_profile"])),
                     sort_keys=True))


if __name__ == "__main__":
    main()
