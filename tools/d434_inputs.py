"""Freeze D434 named originals and independently supplied D330 sweep banks."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from d422_inputs import base_graph, write, require
from d428_inputs import digest, links
from d433_inputs import tree_shape, shape, transport, verify_transport, edge
from lcl.verify import verify_certificate

DOC = ROOT / "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY"
PREVIOUS = ROOT / "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY"
ALLOC = ROOT / "runs/d434-quota-a934"
AUTHORITY = "4092e7004b8da6f5b2f558086d0ee1c252c8ecbd"
PACKET = "fa3e41e60fbdf70268cab2d65ee3af9a069ea0a0a0828d9c5bf8b6477023e7cb"
PURPOSE = "D434 adaptive quota permutation and cross-section comparison"
QUOTAS = [(2,2), (2,3), (2,4), (3,3), (3,4), (4,4), (1,2,2), (1,2,3), (2,2,2), (2,2,3), (1,1,2,2), (1,2,2,3)]
MULTI = [([2],[2]), ([2,2],[1]), ([1,2],[2]), ([2],[],[2]), ([1],[2,2],[1]), ([2],[1],[2])]


def identity(data):
    return dict(bytes=len(data), sha256=sha256(data).hexdigest())


def load(path):
    return json.loads(path.read_bytes())


def topology(profiles, z):
    spine = [f"s{i}" for i in range(len(profiles))]
    spine_edges = list(zip(spine[:-1], spine[1:]))
    original, flattened, logs = list(spine_edges), list(spine_edges), []
    names = set(spine)
    words = []
    sections = []
    for i, (host, quotas) in enumerate(zip(spine, profiles, strict=True)):
        branches = {}
        directs = [f"d:{i}:{j}" for j in range(z if quotas else 0)]
        for j, q in enumerate(quotas):
            center = f"b:{i}:{j}"
            terms = [f"t:{i}:{j}:{t}" for t in range(q)]
            branches[center] = terms
            original.extend([(host, center), *((center, leaf) for leaf in terms)])
            flattened.extend((host, leaf) for leaf in [center, *terms])
            logs.extend([host, center, leaf] for leaf in terms)
        original.extend((host, d) for d in directs)
        flattened.extend((host, d) for d in directs)
        word = sorted([*branches, *[leaf for terms in branches.values() for leaf in terms], *directs])
        words.append(word)
        names.update(word)
        sections.append(dict(host=host, branches=branches, directs=directs, stock=len(word)))
    graph, collapsed = base_graph(names, original), base_graph(names, flattened)
    m = len(graph["edges"])
    require(len(names) == m+1 and len(collapsed["edges"]) == m, "Literal shell or collapse edge count changed")
    expected = {edge(*e) for e in original}
    for host, center, leaf in logs:
        expected.remove(edge(center, leaf))
        expected.add(edge(host, leaf))
    require(expected == {edge(*e) for e in flattened}, "Named terminal collapse differs")
    return spine, sections, words, graph, collapsed, logs


def independent_sweep(key, profiles, direct):
    spine, sections, words, graph, flattened, logs = topology(profiles, direct)
    m = len(graph["edges"])
    L = len(spine) - 1
    available_low, available_high = 1, m
    labels = {spine[0]: 0}
    for i, (host, names) in enumerate(zip(spine, words, strict=True)):
        low_host = i % 2 == 0
        section = names + ([spine[i+1]] if i < L else [])
        for vertex in section:
            if low_host:
                labels[vertex] = available_high
                available_high -= 1
            else:
                labels[vertex] = available_low
                available_low += 1
    raw = labels.copy()
    if L % 2:
        labels = {v: m-x for v,x in labels.items()}
    donor = spine[-1]
    cut = labels[donor] + 1
    current_low = {v for v in labels if labels[v] < cut}
    checked = verify_certificate(flattened, labels)
    require(checked["valid"] and all((u in current_low) != (v in current_low) for u,v in flattened["edges"]),
            "Deterministic D330 sweep fails its actual facing-alpha collapsed graph")
    total = []
    for i, (bank, word) in enumerate(zip(sections, words, strict=True)):
        h = labels[bank["host"]]
        tau = 1 if h < cut else -1
        tail = (L-i) + sum(b["stock"] for b in sections[i+1:])
        b = bank["stock"]
        coords = list(range(1, b+1))
        ranks = {str(j): h + tau*(tail+j) for j in coords}
        require(set(ranks.values()) == {labels[v] for v in word} and
                all((x < cut) != (h < cut) for x in ranks.values()), "Prescribed section bank is not the exact sweep palette")
        bank.update(h=h, tau=tau, M=tail, coords=coords, ranks=ranks)
        total.extend(tail+j for j in coords)
    payments = [(u,v,abs(labels[u]-labels[v])) for u,v in zip(spine[:-1],spine[1:])]
    require(sorted(total+[d for _,_,d in payments]) == list(range(1,m+1)), "Spine and banks exhaust wrong corrected stock")
    sweep = dict(graph=flattened, labels=labels, pre_complement_labels=raw, complemented=bool(L%2), cut=cut,
                 low=sorted(current_low), collapse=logs, spine_payments=payments, changed_flatten_inputs_only=True,
                 verified=checked["graph_digest"])
    return dict(key=key, shell=dict(graph=graph, spine=spine, banks=sections), sweep=sweep, donor=donor,
                profiles=profiles, direct_variant=direct, m=m)


def graft(row, n):
    key = f"{row['key']}:N{n}"
    center = f"inner:{key}:hub"
    leaves = [f"inner:{key}:leaf:{i}" for i in range(n-1)]
    inner_graph = base_graph([center, *leaves], [(center,v) for v in leaves])
    labels = {v:i for i,v in enumerate(leaves)} | {center:n-1}
    require(verify_certificate(inner_graph, labels)["valid"], "Independent extreme inner star failed")
    outer = row["shell"]["graph"]
    bridge = edge(row["donor"], center)
    graph = base_graph(outer["vertices"] + inner_graph["vertices"], outer["edges"] + inner_graph["edges"] + [bridge])
    require(len(graph["vertices"]) <= 17 and len(graph["edges"]) == len(graph["vertices"])-1,
            "Actual registered target exceeds issued structural envelope")
    return dict(key=key, shell=row["key"], donor=row["donor"], n=n, graph=graph, bridge=list(bridge),
                inner=dict(graph=inner_graph, center=center, terminals=leaves, labels=labels), identity=digest(graph))


def offered_rows():
    single = [(f"B{i:02}:z{z}", [q], z) for i,q in enumerate(QUOTAS, 1) for z in range(3)]
    multi = [(f"M{i:02}:z{z}", q, z) for i,q in enumerate(MULTI, 1) for z in range(2)]
    rejected, rows = {}, {}
    for key, profiles, direct in single + multi:
        m = len(profiles)-1 + sum(len(q)+sum(q)+(direct if q else 0) for q in profiles)
        if m > 12:
            rejected[key] = m
            continue
        row = independent_sweep(key, profiles, direct)
        require(row["m"] == m, "Named graph does not reflect issued quota calculation")
        originals = {str(n):graft(row,n) for n in (1,2,3,4)}
        rows[key] = row | dict(originals=originals, identity=digest(row | dict(originals=originals)))
    require(len(rows) == 44 and sum(len(r["shell"]["spine"]) == 1 for r in rows.values()) == 34,
            "Literal quota roster count differs")
    return rows, rejected


def bank_type(row):
    """Necessary invariants of any from-final-donor sweep bank identity."""
    return row["sweep"]["cut"], tuple((b["h"], b["tau"], b["M"], b["stock"],
        tuple(sorted(map(len,b["branches"].values()))), len(b["directs"])) for b in row["shell"]["banks"])


def checked_history(rows):
    """Reconcile the accepted D433 scope without extracting solved-target labels."""
    docs = ["CUSTODY_I.json", "RESULTS.json", "PROOFS.md", "SYNTHESIS.md", "SYNTHESIS_REVIEW.md", "DECISION.md"]
    sources = [PREVIOUS / name for name in docs]
    appendix = [
        "evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/PROOFS.md",
        "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md",
        "evidence/validation/D336_TAIL_DEFECT_TRANSPORT/PROOFS.md",
        "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/PROOFS.md",
        "evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/DECISION.md",
        "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/PROOFS.md",
        "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/PROOFS.md",
        "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/PROOFS.md",
        "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/PROOFS.md",
        "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/PROOFS.md",
    ]
    sources.extend(ROOT / name for name in appendix)
    bindings = {p.relative_to(ROOT).as_posix(): identity(p.read_bytes()) for p in sources}
    custody = load(PREVIOUS/"CUSTODY_I.json")
    expected = "d197988f8a36520fbb1652629ddedf4d0745d00b2762b5cca216fe671f427957"
    require(custody["archive"]["sha256"] == expected and custody["members"] == 183, "D433 accepted custody differs")
    for item in (x for x in custody.values() if isinstance(x,dict)):
        exact = identity((ROOT/item["path"]).read_bytes())
        require(exact == {k:item[k] for k in ("bytes","sha256")}, "D433 bound artifact changed")
        bindings[item["path"]] = exact
    roster = load(ROOT/custody["private_freeze"]["path"])
    inv = load(ROOT/custody["inventory"]["path"])["files"]
    run = (ROOT/custody["native_final"]["path"]).parent
    raw_count = 0
    with ZipFile(ROOT/custody["archive"]["path"]) as z:
        paths = z.namelist()
        require(len(paths) == len(set(paths)) == len(inv) == 183 and set(paths) == set(inv) and
                z.testzip() is None, "D433 member census or CRC differs")
        for p in paths:
            raw = z.read(p)
            require(raw == (run/p).read_bytes() and identity(raw) == inv[p], "D433 archive or exact loose byte drift")
            if p.endswith("/RESULT.json"):
                raw_count += 1
    result = load(PREVIOUS/"RESULTS.json")
    require(raw_count == 30 and len(result["originals"]) == len(roster["originals"]) == 160 and
            len(roster["donors"]) == 40, "D433 historical entered footprint differs")
    rooted, unrooted, target_old = defaultdict(list), defaultdict(list), defaultdict(list)
    for key, d in roster["donors"].items():
        rooted[shape(links(roster["shells"][d["shell"]]["graph"]),d["host"])].append(key)
    for key,s in roster["shells"].items():
        unrooted[tree_shape(s["graph"])].append(key)
    for key,t in roster["originals"].items():
        target_old[tree_shape(t["graph"])].append(key)
    rooted_hit, unrooted_hit, target_hit = {}, {}, {}
    current_targets = defaultdict(list)
    for key,row in rows.items():
        graph, donor = row["shell"]["graph"], row["donor"]
        r = shape(links(graph),donor)
        if r in rooted:
            matches = []
            for alias in rooted[r]:
                old = roster["donors"][alias]
                mapping = transport(roster["shells"][old["shell"]]["graph"],graph,old["host"],donor)
                matches.append(dict(role=alias, transport=mapping))
            rooted_hit[key] = matches
        s = tree_shape(graph)
        if s in unrooted:
            unrooted_hit[key] = unrooted[s]
        for v in row["originals"].values():
            c = tree_shape(v["graph"])
            current_targets[c].append(v["key"])
            if c in target_old:
                target_hit[v["key"]] = target_old[c]
    require(not rooted_hit, "Potential historical A/C overlap needs exact matched bank disposition")
    return dict(archive=expected, members=183, entered=raw_count, registered_originals=160,
                prior_rooted_shell_match=rooted_hit, prior_unrooted_shell_match=unrooted_hit,
                prior_final_graph_match=target_hit, prior_exact_scope_matches=[],
                distinct_new_final_shapes=len(current_targets)), bindings


def freeze():
    packet = (DOC/"ISSUED_PACKET.txt").read_bytes()
    require(identity(packet)["sha256"] == PACKET, "Exact D434 issued contract differs")
    rows, rejected = offered_rows()
    aliases = defaultdict(list)
    outer_shapes = defaultdict(list)
    for key,row in rows.items():
        aliases[bank_type(row)].append(key)
        outer_shapes[tree_shape(row["shell"]["graph"])].append(key)
    require(all(len(keys) == 1 for keys in aliases.values()), "Equal bank roles require explicit numerical transport before deduplication")
    history, bindings = checked_history(rows)
    bindings[f"{DOC.relative_to(ROOT).as_posix()}/ISSUED_PACKET.txt"] = identity(packet)
    return dict(purpose=PURPOSE, authority=AUTHORITY, rows=list(rows.values()), aliases=[], m_rejections=rejected,
                historical=history, bindings=bindings, shell_uncolored_shapes=len(outer_shapes),
                uncolored_shell_groups=[keys for keys in outer_shapes.values() if len(keys)>1])


def main():
    data = freeze()
    private, public = ALLOC/"FROZEN.json", DOC/"FROZEN.json"
    require(not private.exists() and not public.exists(), "D434 original freeze outputs already exist")
    private.parent.mkdir(parents=True, exist_ok=True)
    write(private,data)
    compact = data | dict(private=identity(private.read_bytes()), rows=[
        {f:r[f] for f in ("key","donor","profiles","direct_variant","m","identity")} |
        dict(shell_identity=digest(r["shell"]["graph"]), sweep_identity=digest(r["sweep"]),
             banks=[{f:b[f] for f in ("host","h","tau","M","stock")} for b in r["shell"]["banks"]],
             originals={n:{"key":q["key"],"identity":q["identity"],"inner":digest(q["inner"]),"bridge":q["bridge"]}
                        for n,q in r["originals"].items()}) for r in data["rows"]])
    write(public,compact)
    print(json.dumps(dict(private=identity(private.read_bytes()), public=identity(public.read_bytes()), roles=len(data["rows"]),
        shape_only=data["uncolored_shell_groups"], rejected=data["m_rejections"], historical=data["historical"]),sort_keys=True))


if __name__ == "__main__":
    main()
