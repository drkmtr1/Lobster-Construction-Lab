"""Freeze literal D433 shell grafts and exact topology-preserving transports."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from d422_inputs import base_graph, require, write
from d428_inputs import digest, links
from lcl.verify import verify_certificate

DOC = ROOT / "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY"
PREVIOUS = ROOT / "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT"
ALLOC = ROOT / "runs/d433-shell-a933"
AUTHORITY = "1d9dbcebc78c37f2a867da3d945db1bbca8a4d74"
PACKET = "0783fed2205e19a25d2f043d09bff6f252445481b1a8d97ebf0777c7a994ef54"
PURPOSE = "D433 compensated shell and facing alpha comparison"
SIZES = (2, 3, 4, 6)
SOURCES = (
    "research/D282_WEIGHTED_BLOCK_RECONSTRUCTION.md",
    "research/D283_AFFINE_STRUCTURE_ATTACHMENT.md",
    "evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/PROOFS.md",
    "evidence/validation/D336_TAIL_DEFECT_TRANSPORT/PROOFS.md",
    "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md",
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/PROOFS.md",
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/PROOFS.md",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/PROOFS.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/PROOFS.md",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/PROOFS.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/PROOFS.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/SYNTHESIS.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/SYNTHESIS_REVIEW.md",
)


def identity(raw):
    return dict(bytes=len(raw), sha256=sha256(raw).hexdigest())


def load(path):
    return json.loads(path.read_bytes())


def edge(u, v):
    return tuple(sorted((u, v)))


def edges(graph):
    return {edge(u, v) for u, v in graph["edges"]}


def shape(adj, v, parent=None):
    return tuple(sorted(shape(adj, u, v) for u in adj[v] if u != parent))


def tree_shape(graph):
    adj = links(graph)
    return min(shape(adj, v) for v in adj)


def verify_transport(a, b, actual):
    require(set(actual) == set(a["vertices"]) and len(set(actual.values())) == len(actual) and
            set(actual.values()) == set(b["vertices"]) and
            {edge(actual[u], actual[v]) for u, v in a["edges"]} == edges(b), "Non-bijective or false graph transport")


def transport(a, b, root_a, root_b):
    before, after = links(a), links(b)
    require(shape(before, root_a) == shape(after, root_b), "Different rooted structural types")
    actual = {}

    def descend(v, w, parent_v=None, parent_w=None):
        actual[v] = w
        x = sorted((shape(before, u, v), u) for u in before[v] if u != parent_v)
        y = sorted((shape(after, u, w), u) for u in after[w] if u != parent_w)
        for (first, u), (second, z) in zip(x, y, strict=True):
            require(first == second, "Centered tree codes disagree on explicitly matched children")
            descend(u, z, v, w)

    descend(root_a, root_b)
    verify_transport(a, b, actual)
    return actual


def profiles():
    yield "P1-A", [[1, 1, 1]], [0]
    yield "P1-B", [[1, 1, 1, 1]], [0]
    yield "P1-C", [[1, 1, 1, 1, 1]], [0]
    yield "P1-D", [[1, 1, 2]], [0]
    yield "P1-E", [[1, 1, 1]], [2]
    yield "P3-A", [[1], [], [1]], [0, 0, 0]
    yield "P3-B", [[], [1, 1], []], [0, 0, 0]
    yield "P3-C", [[1], [1], [1]], [0, 0, 0]
    yield "P3-D", [[], [1, 1, 2], []], [0, 0, 0]
    yield "P3-E", [[1], [1, 1], [1]], [0, 0, 0]
    yield "P5-A", [[], [1], [], [1], []], [0, 0, 0, 0, 0]
    yield "P5-B", [[], [], [1, 1], [], []], [0, 0, 0, 0, 0]
    yield "P5-C", [[1], [], [1], [], [1]], [0, 0, 0, 0, 0]
    yield "P5-D", [[], [], [1, 1], [], []], [1, 0, 0, 0, 1]


def shell(key, sections, direct):
    path = [f"s{i}" for i in range(len(sections))]
    pairs = list(zip(path[:-1], path[1:]))
    branch, terminal, direct_hosts = {}, {}, {}
    for i, (host, quotas, count) in enumerate(zip(path, sections, direct, strict=True)):
        for j, q in enumerate(quotas):
            b = f"b:{i}:{j}"
            branch[b] = host
            for k in range(q):
                terminal[f"t:{i}:{j}:{k}"] = b
        for k in range(count):
            direct_hosts[f"d:{i}:{k}"] = host
    graph = base_graph(set(path) | set(branch) | set(terminal) | set(direct_hosts),
                       pairs + list(branch.items()) + list(terminal.items()) + list(direct_hosts.items()))
    require(len(graph["vertices"]) == 1 + len(graph["edges"]) <= 11, "Unexpected outer tree extent")
    adj = links(graph)
    depth = {v: 0 for v in path}
    queue = list(path)
    for v in queue:
        for u in sorted(adj[v] - depth.keys()):
            depth[u] = depth[v] + 1
            queue.append(u)
    require(set(depth) == set(adj) and max(depth.values()) <= 2, "Not an actual witnessed lobster shell")
    return dict(key=key, graph=graph, identity=digest(graph), spine=path, section_quotas=sections, direct=direct,
                branch_hosts=branch, terminal_hosts=terminal, direct_hosts=direct_hosts, radius_depth=depth)


def graft(s, host, n):
    key = f"{s['key']}:{host}:N{n}"
    inner_host = f"inner:{key}:hub"
    terminals = [f"inner:{key}:leaf:{i}" for i in range(n - 1)]
    inner = base_graph({inner_host, *terminals}, [(inner_host, t) for t in terminals])
    labels = dict(zip(terminals, range(n - 1), strict=True)) | {inner_host: n - 1}
    require(verify_certificate(inner, labels)["valid"], "Independent literal inner-star supplier fails")
    bridge = edge(host, inner_host)
    graph = base_graph(s["graph"]["vertices"] + inner["vertices"], s["graph"]["edges"] + inner["edges"] + [bridge])
    require(len(graph["vertices"]) <= 17 and len(graph["vertices"]) == len(graph["edges"]) + 1,
            "Grafted target size or count violates the freeze")
    return dict(key=key, shell=s["key"], donor=host, n=n, graph=graph,
                inner=dict(graph=inner, center=inner_host, labels=labels, terminals=terminals),
                bridge=list(bridge), identity=digest(graph))


def canonical_roster():
    shells = {key: shell(key, qs, d) for key, qs, d in profiles()}
    original_bank, donors = {}, {}
    shell_class, donor_class = {}, {}
    shell_links, donor_links, original_links = {}, {}, {}
    # Shell equivalence is unrooted. Donor equivalence always preserves the actual attachment vertex.
    for key, s in shells.items():
        graph, adj = s["graph"], links(s["graph"])
        root = min(adj, key=lambda v: (shape(adj, v), v))
        cls = shape(adj, root)
        rep_key, rep_root = shell_class.setdefault(cls, (key, root))
        rep = shells[rep_key]
        shell_links[key] = dict(representative=rep_key,
                                transport=transport(rep["graph"], graph, rep_root, root))
        for host in s["spine"]:
            donor = f"{key}:{host}"
            rooted = shape(adj, host)
            c_rep = donor_class.setdefault(rooted, donor)
            c_shell, c_host = c_rep.rsplit(":", 1)
            # A representatives may need a physical mark outside the representative profile's listed spine.
            a_adj = links(rep["graph"])
            a_host = min(v for v in a_adj if shape(a_adj, v) == rooted)
            a_pull = transport(rep["graph"], graph, a_host, host)
            c_pull = transport(shells[c_shell]["graph"], graph, c_host, host)
            targets = {}
            for n in SIZES:
                target = graft(s, host, n)
                targets[str(n)] = target["key"]
                original_bank[target["key"]] = target
            donors[donor] = dict(key=donor, shell=key, host=host, identity=digest({"graph": graph, "host": host}), originals=targets)
            donor_links[donor] = dict(a_shell=rep_key, a_host=a_host, a_transport=a_pull, c_donor=c_rep, c_transport=c_pull)
    for key, target in original_bank.items():
        donor_key = f"{target['shell']}:{target['donor']}"
        ctx = donor_links[donor_key]
        rep_key = donors[ctx["c_donor"]]["originals"][str(target["n"])]
        origin = original_bank[rep_key]
        actual = ctx["c_transport"] | {origin["inner"]["center"]: target["inner"]["center"]}
        actual.update(zip(origin["inner"]["terminals"], target["inner"]["terminals"], strict=True))
        verify_transport(origin["graph"], target["graph"], actual)
        require(edge(*(actual[v] for v in origin["bridge"])) == edge(*target["bridge"]) and
                {actual[v] for v in origin["inner"]["graph"]["vertices"]} == set(target["inner"]["graph"]["vertices"]) and
                {actual[v]: q for v,q in origin["inner"]["labels"].items()} == target["inner"]["labels"],
                "Original graft transport changed the actual bridge or independent donor labels")
        original_links[key] = dict(representative=rep_key, transport=actual)
    require((len(shells), len(donors), len(original_bank)) == (14, 40, 160), "Literal named roster changed")
    return shells, donors, original_bank, shell_links, donor_links, original_links


def comparison_cells(shells, donors, originals, shell_aliases, donor_aliases):
    grouped = defaultdict(lambda: defaultdict(list))
    for key, ctx in donor_aliases.items():
        grouped[ctx["a_shell"]][ctx["a_host"]].append(key)
    a_cells, c_cells = [], []
    for key, by_host in sorted(grouped.items()):
        clean = {}
        for host, keys in sorted(by_host.items()):
            chosen = min(keys, key=lambda d: (d != f"{key}:{host}", d))
            clean[host] = {str(n): originals[donors[chosen]["originals"][str(n)]] |
                           {"outer_transport": donor_aliases[chosen]["a_transport"]} for n in SIZES}
        a_cells.append(dict(key=f"A:{key}", branch="A", shell=shells[key], requested=sorted(by_host),
                            donor_contexts=by_host, clean_originals=clean,
                            shell_contexts=sorted(k for k,v in shell_aliases.items() if v["representative"] == key)))
    for key, d in sorted(donors.items()):
        if donor_aliases[key]["c_donor"] != key:
            continue
        c_cells.append(dict(key=f"C:{key}", branch="C", shell=shells[d["shell"]], donor=d["host"], donor_key=key,
                            originals={n: originals[p] for n,p in d["originals"].items()},
                            donor_contexts=sorted(a for a,b in donor_aliases.items() if b["c_donor"] == key)))
    require(sum(len(a["requested"]) for a in a_cells) == len(c_cells), "Unmatched actual donor orbits between A and C")
    return [dict(r, identity=digest(r)) for r in a_cells + c_cells]


def historical(shells, originals):
    """Read D432 custody and compare topology only, never supplied target labels."""
    bindings = {p: identity((ROOT / p).read_bytes()) for p in SOURCES}
    custody = load(PREVIOUS / "CUSTODY_I.json")
    expected_sha = "ea91d3640afb88fa1833bb3f216c4e8418ba4dc8b7c60e888e46c8a83b00d6be"
    require(custody["archive"]["sha256"] == expected_sha and custody["members"] == 3114, "D432 accepted custody identity differs")
    for p in ("CUSTODY_I.json", "RESULTS.json", "WITNESS_INDEX.json", "AUDIT.md"):
        doc = PREVIOUS / p
        bindings[doc.relative_to(ROOT).as_posix()] = identity(doc.read_bytes())
    records = [r for r in custody.values() if isinstance(r, dict)] + custody["phase_receipts"]
    for record in records:
        data = (ROOT / record["path"]).read_bytes()
        expect = {k: record[k] for k in ("bytes", "sha256")}
        require(identity(data) == expect, "Accepted D432 file diverges from custody")
        bindings[record["path"]] = expect
    inventory = load(ROOT / custody["inventory"]["path"])["files"]
    retained_run = (ROOT / custody["native_final"]["path"]).parent
    before_shapes = defaultdict(list)
    raw_cells = 0
    named_points = 0
    with ZipFile(ROOT / custody["archive"]["path"]) as z:
        members = z.namelist()
        require(len(members) == len(set(members)) == len(inventory) == 3114 and
                set(members) == set(inventory) and z.testzip() is None, "D432 archive census or CRC differs")
        for path in members:
            data = z.read(path)
            require(data == (retained_run / path).read_bytes() and identity(data) == inventory[path], "D432 archived member bytes changed")
            if path.endswith("/RESULT.json"):
                row = json.loads(data)
                raw_cells += 1
                if row["status"] in ("POSITIVE", "DERIVED"):
                    for point in row["witness"]["materializations"]:
                        graph = point["graph"]
                        named_points += 1
                        if len(graph["vertices"]) <= 17:
                            before_shapes[tree_shape(graph)].append(dict(cell=row["key"], parameters=point["parameters"],
                                                                         tape=path, topology=digest(graph)))
    require((raw_cells, named_points) == (518, 294), "D432 retained scientific scope differs")
    graph_overlap = {k: before_shapes[tree_shape(v["graph"])] for k,v in (shells | originals).items()
                     if tree_shape(v["graph"]) in before_shapes}
    return dict(archive=expected_sha, archive_members=3114, prior_cells=raw_cells, prior_named_points=named_points,
                graph_overlaps=graph_overlap, exact_prior_predicate_matches=[]), bindings


def freeze():
    issue = (DOC / "ISSUED_PACKET.txt").read_bytes()
    require(identity(issue)["sha256"] == PACKET, "D433 exact issued contract differs")
    shells, donors, originals, a_iso, c_iso, o_iso = canonical_roster()
    cells = comparison_cells(shells, donors, originals, a_iso, c_iso)
    prior, bindings = historical(shells, originals)
    bindings[f"{DOC.relative_to(ROOT).as_posix()}/ISSUED_PACKET.txt"] = identity(issue)
    return dict(purpose=PURPOSE, authority=AUTHORITY, shells=shells, donors=donors, originals=originals,
                shell_aliases=a_iso, donor_aliases=c_iso, original_aliases=o_iso, cells=cells,
                historical=prior, bindings=bindings)


def main():
    data = freeze()
    private, public = ALLOC / "FROZEN.json", DOC / "FROZEN.json"
    require(not private.exists() and not public.exists(), "D433 freeze outputs already exist")
    private.parent.mkdir(parents=True, exist_ok=True)
    write(private, data)
    compact = dict(authority=AUTHORITY, purpose=PURPOSE, private=identity(private.read_bytes()), bindings=data["bindings"],
        historical=data["historical"], shells=data["shells"], donors=data["donors"],
        originals={k: {f: a[f] for f in ("shell", "donor", "n", "bridge", "identity")} |
                   dict(inner_identity=digest(a["inner"])) for k,a in data["originals"].items()},
        shell_aliases={k: {"representative":v["representative"], "transport_identity":digest(v["transport"])}
                       for k,v in data["shell_aliases"].items()},
        donor_aliases={k: {f:v[f] for f in ("a_shell", "a_host", "c_donor")} |
                       {"a_transport_identity":digest(v["a_transport"]), "c_transport_identity":digest(v["c_transport"])}
                       for k,v in data["donor_aliases"].items()},
        original_aliases={k: {"representative":v["representative"], "transport_identity":digest(v["transport"])}
                          for k,v in data["original_aliases"].items()},
        cells=[{f:r[f] for f in r if f not in ("shell", "clean_originals", "originals")} |
               dict(shell=r["shell"]["key"]) for r in data["cells"]])
    write(public, compact)
    print(json.dumps(dict(private=identity(private.read_bytes()), public=identity(public.read_bytes()),
                          original_count=len(data["originals"]), c_graphs=len({tree_shape(x["graph"]) for x in data["originals"].values()}),
                          native=Counter(r["branch"] for r in data["cells"]),
                          historical_graph_overlaps=len(data["historical"]["graph_overlaps"])), sort_keys=True))


if __name__ == "__main__":
    main()
