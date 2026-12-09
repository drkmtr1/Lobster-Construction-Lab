"""Freeze the D436 named reconstruction comparisons without testing allocations."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from d422_inputs import base_graph, require, write
from d428_inputs import digest, links
from d433_inputs import edge, shape, transport, tree_shape, verify_transport
from d434_inputs import identity, load
from d435_inputs import compositions, graft, literal_shell, parameters, stock_operand
from lcl.verify import verify_certificate


DOCS = ROOT / "evidence/validation"
DOC = DOCS / "D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS"
D435 = DOCS / "D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT"
D434 = DOCS / "D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY"
D433 = DOCS / "D433_NQLS_COMPENSATED_SHELL_SUPPLY"
RUN = ROOT / "runs/d436-movable-a936"
HELD = ("M02:z0:N2", "M02:z0:N3", "M02:z0:N4", "M03:z0:N3", "M03:z0:N4", "H2:N2")
ORDER_HOLD = "M05:z0:N4"
CONTROLS = ("M02:z0:N1", "H2:N1", "M06:z0:N2", "H4:N2")
HOLDOUTS = (
    ("H7", ((1, 2), (2,), (), (1,)), (0, 0, 0, 0)),
    ("H8", ((2,), (), (1, 1), (2,)), (0, 1, 0, 0)),
)


def relative(path):
    return path.relative_to(ROOT).as_posix()


def pinned(path, record):
    raw = path.read_bytes()
    require(identity(raw) == {k: record[k] for k in ("sha256", "bytes")}, f"Changed retained bytes: {path}")
    return raw


def history(directory, expected):
    record = load(directory / "CUSTODY_I.json")
    require(record["archive"]["sha256"] == expected, "Retained archive does not have its expected identity")
    freeze = json.loads(pinned(ROOT / record["private_freeze"]["path"], record["private_freeze"]))
    return record, freeze, load(directory / "RESULTS.json")


def induced(adjacency, vertices):
    return base_graph(set(vertices), [edge(x, y) for x in vertices for y in adjacency[x] & vertices if x < y])


def component(adjacency, root, parent):
    answer, todo = {root}, [root]
    while todo:
        x = todo.pop()
        for y in adjacency[x] - answer - {parent}:
            answer.add(y)
            todo.append(y)
    return answer


def star_supply(graph, port, rank):
    n = len(graph["vertices"])
    if not 0 <= rank < n:
        return None
    if n == 1:
        return {port: 0}
    adjacency = links(graph)
    hubs = sorted(x for x, nbrs in adjacency.items() if len(nbrs) == n - 1)
    require(hubs, "Named inner operand must be a literal star")
    hub = hubs[0]
    if n > 2 and port == hub and rank not in (0, n - 1):
        return None
    top = rank == n - 1 if port == hub else rank == 0
    labels = {hub: n - 1 if top else 0, port: rank}
    unused = sorted(set(range(n)) - set(labels.values()))
    labels.update(zip(sorted(set(adjacency) - labels.keys()), unused, strict=True))
    require(verify_certificate(graph, labels)["valid"], "Independent exact port labeling is not graceful")
    return labels


def donor_aperture(stock, donor):
    """Supply only a necessary physical rank domain. Allocation still pins the name."""
    for bank in stock["shell"]["banks"]:
        if donor == bank["host"]:
            return [bank["h"]]
        if donor in bank["branches"] or donor in bank["directs"]:
            return sorted(bank["ranks"].values())
    require(donor in stock["source_host_of"], "Actual donor has no physical rank role")
    # The temporary bank of that name imposes no final rank restriction. Every positive
    # source bank can contribute a residual slot after its actual center/direct fills.
    return sorted(x for b in stock["shell"]["banks"] if b["source_count"] for x in b["ranks"].values())


def gates(stock, donor, inner, port):
    m = len(stock["shell"]["graph"]["edges"])
    n = len(inner["vertices"])
    domains = defaultdict(set)
    maps = {j: star_supply(inner, port, j) for j in range(n)}
    for a in donor_aperture(stock, donor):
        for j, labels in maps.items():
            if labels is None:
                continue
            for p in (a + n - j, a - j):
                if 0 <= p <= m + 1:
                    domains[p, j].add(a)
    return [(p, j, sorted(domains[p, j]), maps[j]) for p, j in sorted(domains)]


def all_paths(adjacency):
    for start in sorted(adjacency):
        todo = [(start,)]
        while todo:
            path = todo.pop()
            if path <= path[::-1]:
                yield path
            parent = set(path[-2:-1])
            todo.extend(path + (x,) for x in sorted(adjacency[path[-1]] - parent, reverse=True))


def path_banks(graph, path):
    adjacency = links(graph)
    banks = []
    for host in path:
        direct, branches = [], {}
        for nbr in sorted(adjacency[host] - set(path)):
            leaves = sorted(adjacency[nbr] - {host})
            if any(adjacency[x] != {nbr} for x in leaves):
                return None
            if leaves:
                branches[nbr] = leaves
            else:
                direct.append(nbr)
        banks.append(dict(host=host, branches=branches, directs=direct))
    named = set(path) | {x for b in banks for x in b["directs"]} | {x for b in banks for x in b["branches"]}
    named |= {x for b in banks for v in b["branches"].values() for x in v}
    if named != set(adjacency):
        return None
    return dict(graph=graph, spine=list(path), banks=banks)


def witnessed_shell(graph, donor):
    candidates = []
    for p in all_paths(links(graph)):
        shell = path_banks(graph, p)
        if shell is not None:
            priority = (any(b["branches"] for b in shell["banks"]), donor not in (p[0], p[-1]), len(p), p)
            candidates.append((priority, shell))
    require(candidates, "No literal path witness for an outer component of this original")
    return min(candidates, key=lambda x: x[0])[1]


def selected_vectors(shell):
    _, _, q = parameters(shell)
    vectors = [("PHYSICAL", q)]
    # The tau of each bank equals +1 exactly when the final host has its parity.
    plus = [i for i in range(len(q)) if i % 2 == (len(q) - 1) % 2]
    minus = [i for i in range(len(q)) if i not in plus]
    pos, neg = sum(q[i] for i in minus), sum(q[i] for i in plus)
    if (plus or not pos) and (minus or not neg):
        balanced = [0] * len(q)
        if pos:
            balanced[plus[0]] = pos
        if neg:
            balanced[minus[0]] = neg
        vectors.append(("SIDE_BALANCED", balanced))
    zero = next((i for i, d in enumerate(q) if not d), None)
    if zero is not None:
        empty = [0] * len(q)
        empty[zero] = sum(q)
        vectors.append(("ZERO_DEMAND", empty))
    seen = set()
    for selection, vector in vectors:
        key = tuple(vector)
        if key not in seen:
            seen.add(key)
            yield selection, vector


def alternatives(graph, registered_bridge):
    adjacency = links(graph)
    for u, v in sorted(edge(*e) for e in graph["edges"]):
        if edge(u, v) == edge(*registered_bridge):
            continue
        for donor, port in ((u, v), (v, u)):
            inner_names = component(adjacency, port, donor)
            n = len(inner_names)
            if n < 2 or not any(len(adjacency[x] & inner_names) == n - 1 for x in inner_names):
                continue
            inner = induced(adjacency, inner_names)
            outer = induced(adjacency, set(adjacency) - inner_names)
            yield donor, port, witnessed_shell(outer, donor), inner


def frame(lane, graph, inner, donor, port, stock, p, j, ranks, labels, orientation, selection):
    require(set(graph["vertices"]) == set(stock["sweep"]["labels"]), "Auxiliary labels omit literal outer names")
    require(sorted(stock["sweep"]["labels"].values()) == list(range(len(graph["vertices"]))), "Outer sweep inventory differs")
    data = dict(lane=lane, outer_graph=graph, inner_graph=inner, donor=donor, port=port,
                bridge=list(edge(donor, port)), spine=stock["shell"]["spine"], banks=stock["shell"]["banks"],
                stock=stock["vector"], gap=p, port_rank=j, donor_ranks=ranks, inner_labels=labels,
                orientation=orientation, selection=selection, aux_labels=stock["sweep"]["labels"],
                source_names=stock["source_names"], auxiliary_graph=stock["sweep"]["graph"],
                auxiliary_cut=stock["sweep"]["cut"], stock_identity=stock["identity"])
    return data | dict(id=digest(data), prior=None)


def stock_of(row):
    fixed = row["fixed"]
    return [fixed, *[s for s in row["stocks"] if not s["fixed"]]]


def old_frame(row, stock):
    original = row["originals"][str(row["n"])]
    inner = original["inner"]
    donor, port, n = original["donor"], inner["center"], row["n"]
    a = stock["sweep"]["labels"][donor]
    return frame("A", row["shell"]["graph"], inner["graph"], donor, port, stock,
                 a + 1, n - 1, [a], inner["labels"], "RETAINED", "RETAINED")


def rank_colors(f, reflected):
    m, n = len(f["outer_graph"]["edges"]), len(f["inner_graph"]["vertices"])

    def transform(x):
        return m - x if reflected else x

    colors = {x: ("terminal",) for x in f["outer_graph"]["vertices"]}
    for bank in f["banks"]:
        colors[bank["host"]] = ("spine", transform(bank["h"]))
        ranks = tuple(sorted(map(transform, bank["ranks"].values())))
        for x in bank["branches"]:
            colors[x] = ("center", ranks)
        for x in bank["directs"]:
            colors[x] = ("direct", ranks)
    p, j = f["gap"], f["port_rank"]
    return colors, m + 1 - p if reflected else p, n - 1 - j if reflected else j


def colored_code(adjacency, colors, root, parent=None):
    return colors[root], tuple(sorted(colored_code(adjacency, colors, v, root) for v in adjacency[root] if v != parent))


def scope_key(f):
    adjacency = links(f["outer_graph"])
    inner = shape(links(f["inner_graph"]), f["port"])
    options = []
    for reflected in (False, True):
        colors, p, j = rank_colors(f, reflected)
        outer = colored_code(adjacency, colors, f["donor"])
        options.append(((outer, inner, p, j), reflected))
    return min(options)


def bank_transport(old, new, reflected):
    a, b = old["outer_graph"], new["outer_graph"]
    x, y = links(a), links(b)
    c, p, j = rank_colors(old, reflected)
    d, q, k = rank_colors(new, False)
    require((p, j) == (q, k), "Rank complement changed the physical gap or port")
    answer = {}

    def visit(u, v, uu=None, vv=None):
        require(c[u] == d[v], "Rank transport changed a physical bank role")
        answer[u] = v
        left = sorted((colored_code(x, c, t, u), t) for t in x[u] if t != uu)
        right = sorted((colored_code(y, d, t, v), t) for t in y[v] if t != vv)
        for (first, s), (second, t) in zip(left, right, strict=True):
            require(first == second, "Explicit named bank transport changed a subtree")
            visit(s, t, u, v)

    visit(old["donor"], new["donor"])
    verify_transport(a, b, answer)
    answer.update(transport(old["inner_graph"], new["inner_graph"], old["port"], new["port"]))
    return dict(names=answer, complement=reflected)


def historical_435(custody, freeze, results):
    native = ROOT / custody["archive"]["path"]
    pinned(native, custody["archive"])
    index = load(ROOT / custody["inventory"]["path"])["files"]
    public = load(D435 / "FROZEN.json")
    witnesses = load(D435 / "WITNESS_INDEX.json")
    rows = {r["key"]: r for r in public["rows"]} if isinstance(public["rows"], list) else public["rows"]
    source = f"{relative(D435)}/RESULTS.json#originals"
    all_scopes, originals = [], []
    with ZipFile(native) as archive:
        require(set(index) == set(archive.namelist()) and len(index) == len(archive.namelist()) == 165 and
                archive.testzip() is None, "D435 native members, uniqueness or CRC changed")
        for row in freeze["rows"]:
            key = row["key"]
            pos = results["originals"][key]
            original = row["originals"][str(row["n"])]
            require(row["identity"] == rows[key]["identity"] == pos["freeze_identity"] and
                    original["identity"] == pos["original"], "D435 public, private and result identities disagree")
            location = f"{source}.{key}"
            tape = None
            if key in results["jobs"]:
                job = results["jobs"][key]
                member = f"{job['path']}/RESULT.json"
                raw = archive.read(member)
                require(identity(raw) == index[member] and identity(raw)["sha256"] == job["result_sha256"],
                        "D435 per-role stock tape changed")
                tape = json.loads(raw)
                require(tape["key"] == key and tape["original_identity"] == row["identity"], "D435 tape's frozen role key changed")
            for stock in stock_of(row):
                projection = None
                exact = location
                if stock["fixed"]:
                    projection = pos["fixed"]
                    exact += ".fixed"
                elif tape is not None:
                    projection = tape["stocks"].get(stock["key"])
                    if projection is not None:
                        require(projection["stock_identity"] == stock["identity"], "Native stock identity differs")
                        exact = f"{relative(native)}!/{member}#/stocks/{stock['key']}"
                elif pos["flexible"].get("stock_identity") == stock["identity"]:
                    projection = pos["flexible"]
                    exact += ".flexible"
                if projection is None:
                    status = pos["flexible"]["status"]
                    projection = {"status": status if status == "UNENTERED_ORDER_CAP" else "UNVISITED"}
                all_scopes.append((old_frame(row, stock), dict(status=projection["status"],
                    classification=projection.get("evidence", pos["flexible"].get("evidence", "HISTORICAL_SCOPE")),
                    evidence=exact, scope="D435 registered stock, facing gap and extreme inner port", original=key,
                    stock_identity=stock["identity"], witness=key if projection["status"] == "POSITIVE" else None)))
            originals.append((f"D435/{key}", original["graph"], original["donor"], original["inner"]["graph"],
                              original["inner"]["center"], row["shell"]["graph"]))
    return all_scopes, originals, witnesses


def historical_434(freeze, results):
    all_scopes, originals = [], []
    for row in freeze["rows"]:
        for original in row["originals"].values():
            key, n = original["key"], original["n"]
            stock = stock_operand(row["key"], row["shell"], parameters(row["shell"])[2], n)
            require(stock["sweep"] == row["sweep"], "Regenerated D434 fixed geometry differs")
            f = old_frame(row | dict(n=n), stock)
            lane = "M" if len(f["spine"]) == 1 else "G"
            prior = results["originals"][key]["lanes"][lane]
            if prior["status"] != "INAPPLICABLE":
                all_scopes.append((f, dict(status=prior["status"], classification=prior["evidence"],
                    evidence=f"{relative(D434)}/RESULTS.json#originals.{key}.lanes.{lane}",
                    scope="D434 fixed-bank facing reconstruction", original=key, witness=prior.get("witness"))))
            originals.append((f"D434/{key}", original["graph"], original["donor"], original["inner"]["graph"],
                              original["inner"]["center"], row["shell"]["graph"]))
    return all_scopes, originals


def historical_433(freeze, results):
    facial, originals = defaultdict(list), []
    for k, original in freeze["originals"].items():
        n = original["n"]
        a = freeze["shells"][original["shell"]]["graph"]
        b = original["inner"]["graph"]
        u, v = original["donor"], original["inner"]["center"]
        root = (shape(links(a), u), shape(links(b), v), n)
        alpha, strict = (results["originals"][k][lane] for lane in ("alpha", "compensated"))
        if alpha["status"] == strict["status"] == "EXHAUSTED":
            facial[root].append((k, a, b, u, v, alpha["evidence"], strict["evidence"]))
        originals.append((f"D433/{k}", original["graph"], u, b, v, a))
    return facial, originals


def decide_prior(f, row_key, exact, facing):
    key, reflected = scope_key(f)
    if key in exact:
        found = exact[key]
        # Keep literal retained occurrences where there are several exact aliases.
        # Transfer a decided sibling first for other aliases, never converting an unvisited status.
        hist, orientation, prior = min(found, key=lambda x: (x[2]["original"] != row_key,
            x[2]["status"] not in ("POSITIVE", "EXHAUSTED"), x[2]["evidence"]))
        return prior | dict(transport=bank_transport(hist, f, orientation != reflected),
                            matched_alternatives=len(found))
    # Both historical D433 branches must exhaust, since either could witness this facing frame.
    n = len(f["inner_graph"]["vertices"])
    gap, rank = f["gap"], f["port_rank"]
    if not ((rank == n - 1 and f["donor_ranks"] == [gap - 1]) or
            (rank == 0 and f["donor_ranks"] == [gap])):
        return None
    a, b = f["outer_graph"], f["inner_graph"]
    u, v = f["donor"], f["port"]
    root = (shape(links(a), u), shape(links(b), v), n)
    if root not in facing:
        return None
    orig, aa, bb, uu, vv, alpha, strict = facing[root][0]
    names = transport(aa, a, uu, u) | transport(bb, b, vv, v)
    return dict(status="EXHAUSTED", classification=f"D433_ALPHA_{alpha}_AND_STRICT_{strict}",
                evidence=f"{relative(D433)}/RESULTS.json#originals.{orig}", original=orig,
                scope="D433 independently supplied facing alpha and strict compensated donor scopes both exhausted",
                transport=dict(names=names, complement=rank == 0))


def role_frames(row, exact, facing):
    key = row["key"]
    original = row["originals"][str(row["n"])]
    graph, inner, donor, port = original["graph"], original["inner"]["graph"], row["donor"], original["inner"]["center"]
    outer = row["shell"]["graph"]
    frames = {"A": [], "B": []}
    counts = Counter()
    historic = {}

    def append(lane, a, b, u, v, stock, orientation, selection):
        actual_gaps = gates(stock, u, b, v)
        ceiling = 4 if lane == "A" else 17
        require(len({p for p, j, *_ in actual_gaps}) <= ceiling, "Per-sweep numerical gap count exceeds issued ceiling")
        if lane == "A":
            require(len(actual_gaps) <= 4, "Each registered center port must produce at most four gap/rank pairs")
        for p, j, domain, labels in actual_gaps:
            item = frame(lane, a, b, u, v, stock, p, j, domain, labels, orientation, selection)
            counts[f"{lane}_gross"] += 1
            prior = decide_prior(item, key, exact, facing)
            if prior is not None:
                counts[f"{lane}_prior"] += 1
                item["prior"] = prior
            frames[lane].append(item)

    for source in stock_of(row):
        append("A", outer, inner, donor, port, source, "REGISTERED", "COMPLETE_REGISTERED_STOCK_MENU")
    cuts = list(alternatives(graph, original["bridge"]))
    require(len(cuts) <= 32, "Oriented inner-star decomposition count exceeds ceiling")
    for u, v, child, b in cuts:
        for index, path in enumerate(dict.fromkeys((tuple(child["spine"]), tuple(reversed(child["spine"]))))):
            a = path_banks(child["graph"], path)
            require(a is not None, "Reversing the selected path witness changed literal roles")
            for selection, vector in selected_vectors(a):
                source = stock_operand(f"{key}:D:{u}>{v}:R{index}", a, vector, len(b["vertices"]))
                append("B", child["graph"], b, u, v, source, f"R{index}", selection)
    ids = {item["id"] for lane in frames.values() for item in lane}
    require(len(ids) == sum(map(len, frames.values())) <= 3600, "Role duplicate frame or actual total ceiling exceeded")
    aliases = []
    for lane, all_items in frames.items():
        distinct = {}
        for f in all_items:
            s, complement = scope_key(f)
            if s in distinct:
                prior_frame, prior_complement = distinct[s]
                # Same-lane exact aliases inherit only from their referenced canonical frame.
                if f["prior"] is None:
                    mapping = bank_transport(prior_frame, f, complement != prior_complement)
                    f["prior"] = dict(status="ALIAS", classification="FROZEN_SAME_LANE_GEOMETRY_ALIAS",
                                      evidence=f"D436/{key}/{lane}/{prior_frame['id']}", scope="Literal bank/bridge transport",
                                      transport=mapping, canonical_frame=prior_frame["id"])
                    aliases.append([f["id"], prior_frame["id"]])
            else:
                distinct[s] = f, complement
    for tag in ("A", "B"):
        counts[f"{tag}_aliased"] = sum(f["prior"] is not None and f["prior"]["status"] == "ALIAS" for f in frames[tag])
        counts[f"{tag}_eligible"] = sum(f["prior"] is None for f in frames[tag])
    # This call independently authenticates the graph and produces its unchanged checker identity.
    # It inspects no candidate labeling.
    dg = verify_certificate(graph, {})["graph_digest"]
    return dict(key=key, original_graph=graph, original_digest=dg, d435_identity=original["identity"],
                historical=historic, registered=dict(bridge=original["bridge"], donor=donor, port=port, n=row["n"],
                shell=outer, spine=row["shell"]["spine"], stock_count=len(stock_of(row))), lanes=frames,
                counts=dict(counts), oriented_cuts=len(cuts), aliases=aliases)


def holdouts():
    for key, quotas, directs in HOLDOUTS:
        shell = literal_shell(quotas, directs)
        n = 2
        g = graft(key, shell, n)
        actual = parameters(shell)[2]
        vectors = list(compositions(sum(actual), len(actual)))
        fixed = stock_operand(key, shell, actual, n)
        others = [stock_operand(key, shell, r, n) for r in vectors if list(r) != actual]
        yield dict(key=g["key"], n=n, donor=g["donor"], shell=shell, originals={str(n): g},
                   fixed=fixed, stocks=others)


def brief(row):
    compact = {k: v for k, v in row.items() if k != "lanes"}
    compact["lane_bindings"] = {lane: dict(sha256=digest(items), frames=len(items), exact_prior=sum(
        f["prior"] is not None and f["prior"]["status"] != "ALIAS" for f in items)) for lane, items in row["lanes"].items()}
    return compact | dict(row_identity=digest(row))


def freeze():
    c435, h435, r435 = history(D435, "3a311d6cd669a0fa6e3eba83b29ee5d7c065aa06f64a51c22fa29a7ae5f91afc")
    c434, h434, r434 = history(D434, "99ba60fb1138f7646c1226e9753f52f6568d19d2d365434d0d3bdb628f79e2fe")
    c433, h433, r433 = history(D433, "d197988f8a36520fbb1652629ddedf4d0745d00b2762b5cca216fe671f427957")
    scopes_435, all_435, witnesses = historical_435(c435, h435, r435)
    scopes_434, all_434 = historical_434(h434, r434)
    facing, all_433 = historical_433(h433, r433)
    exact = defaultdict(list)
    for f, prior in scopes_435 + scopes_434:
        s, complement = scope_key(f)
        exact[s].append((f, complement, prior))
    historical_shapes = defaultdict(list)
    historical_decomposition = defaultdict(list)
    for key, g, u, b, v, a in all_435 + all_434 + all_433:
        historical_shapes[tree_shape(g)].append(key)
        historical_decomposition[shape(links(a), u), shape(links(b), v)].append(key)
    by_key = {r["key"]: r for r in h435["rows"]}
    require(tuple(r435["categories"]["exhausted"]) == HELD and r435["categories"]["unentered_order"] == [ORDER_HOLD],
            "D435 selected restricted disposition roster changed")
    selected = [by_key[k] for k in (*HELD, ORDER_HOLD, *CONTROLS)]
    future = list(holdouts())
    require(sum(len(stock_of(r)) for r in selected) == 267 and sum(len(stock_of(r)) for r in future) == 168,
            "Official distinct Lane A stock menu count changed")
    rows = []
    for old in selected + future:
        rr = role_frames(old, exact, facing)
        key = rr["key"]
        g = rr["original_graph"]
        o = old["originals"][str(old["n"])]
        u, v = old["donor"], o["inner"]["center"]
        a, b = old["shell"]["graph"], o["inner"]["graph"]
        historic = dict(roster="HELD" if key in HELD else "ORDER_HOLD" if key == ORDER_HOLD else "CONTROL" if key in CONTROLS else "HOLDOUT",
                        predecessor=r435["originals"].get(key), prior_literal_scope=f"{relative(D435)}/RESULTS.json#originals.{key}" if key in by_key else None,
                        prior_original_shape=sorted(historical_shapes[tree_shape(g)]),
                        prior_registered_rooted=sorted(historical_decomposition[shape(links(a), u), shape(links(b), v)]))
        if key in CONTROLS:
            historic["retained_control"] = witnesses["witnesses"][key]
        rr["historical"] = historic
        rows.append(rr)
    require(len(rows) == len({r["original_digest"] for r in rows}) == 13 and max(map(lambda r: len(r["original_graph"]["vertices"]), rows)) == 17,
            "Literal roster size or names differ")
    tallies = sum((Counter(row["counts"]) for row in rows), Counter())
    require(tallies["A_gross"] + tallies["B_gross"] <= 44172, "Combined freeze exceeds scientific frame reservation")
    bound = {}
    for d in (D433, D434, D435):
        for k in ("FROZEN.json", "RESULTS.json", "PROOFS.md", "CUSTODY_I.json", "SYNTHESIS.md", "SYNTHESIS_REVIEW.md"):
            p = d / k
            bound[relative(p)] = identity(p.read_bytes())
    for p in (ROOT / "tools/d435_inputs.py", ROOT / "tools/d436_freeze.py", ROOT / "lcl/verify.py"):
        bound[relative(p)] = identity(p.read_bytes())
    return dict(schema=1, purpose="D436 named movable gap and bridge comparison with independent source operands",
                rows=rows, counts=dict(tallies), bindings=bound, limits=dict(rows=13, order=17, frames=44172, per_original=3600),
                ordering="Issued roster. Registered stocks fixed followed by retained deterministic order. B edges literal lexical, both directions, witnessed path then reverse, physical/balanced/zero-demand. Gaps and port ranks lexical.",
                science_traversal=False)


def main():
    frozen = freeze()
    RUN.mkdir(parents=True, exist_ok=True)
    private = RUN / "FROZEN.json"
    public = DOC / "FROZEN.json"
    require(not private.exists() and not public.exists(), "Freeze uses exclusive fresh paths")
    write(private, frozen)
    summary = {k: v for k, v in frozen.items() if k != "rows"}
    summary |= dict(rows=list(map(brief, frozen["rows"])), private={"path": relative(private), **identity(private.read_bytes())})
    write(public, summary)
    print(json.dumps(summary["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
