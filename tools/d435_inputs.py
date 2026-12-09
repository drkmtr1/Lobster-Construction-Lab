"""Freeze named D435 originals and independent auxiliary D330 stocks."""

from collections import Counter, defaultdict
from itertools import chain
from math import comb
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from d422_inputs import base_graph, require, write
from d428_inputs import digest, links
from d433_inputs import edge, shape, tree_shape
from d433_verify import graft_certificate
from d434_inputs import identity, load
from lcl.verify import verify_certificate

DOC = ROOT / "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT"
PREVIOUS = ROOT / "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY"
ALLOC = ROOT / "runs/d435-stock-a935"
AUTHORITY = "fe252eefc20193d9d537e732f7665591672f2e83"
PACKET = "f164279b43e4ee692cb5be23c6a16a51b4d2ad51fa6d5562b045e83aef4db773"
PURPOSE = "D435 independent source-stock transport comparison"
HOLDOUTS = (
    ("H1", ((1,), (2,), (1,), (2,)), (0, 0, 0, 0)),
    ("H2", ((2,), (), (1,), (2,)), (0, 1, 0, 0)),
    ("H3", ((1, 2), (), (), (2,)), (0, 0, 0, 0)),
    ("H4", ((1,), (), (2,), (), (1,)), (0, 0, 0, 0, 0)),
    ("H5", ((1, 1), (1,), (), (2,)), (0, 0, 0, 0)),
    ("H6", ((2,), (1,), (), (1, 2)), (0, 0, 0, 0)),
)


def literal_shell(profiles, directs):
    spine = [f"s{i}" for i in range(len(profiles))]
    banks = []
    edges = list(zip(spine, spine[1:]))
    names = list(spine)
    for i, (host, quotas, z) in enumerate(zip(spine, profiles, directs, strict=True)):
        direct_names = [f"d:{i}:{j}" for j in range(z)]
        branches = {}
        for j, q in enumerate(quotas):
            center = f"b:{i}:{j}"
            terminals = [f"t:{i}:{j}:{k}" for k in range(q)]
            branches[center] = terminals
            edges.extend([(host, center), *((center, t) for t in terminals)])
            names.extend((center, *terminals))
        names.extend(direct_names)
        edges.extend((host, d) for d in direct_names)
        banks.append(dict(host=host, branches=branches, directs=direct_names))
    return dict(graph=base_graph(names, edges), spine=spine, banks=banks)


def parameters(shell):
    centers, directs, terminal = [], [], []
    for host, bank in zip(shell["spine"], shell["banks"], strict=True):
        require(host == bank["host"], "Wrong actual section host")
        centers.append(len(bank["branches"]))
        directs.append(len(bank["directs"]))
        terminal.append(sum(map(len, bank["branches"].values())))
    return centers, directs, terminal


def graft(context, shell, n):
    key = f"{context}:N{n}"
    donor = shell["spine"][-1]
    center = f"inner:{key}:hub"
    leaves = [f"inner:{key}:leaf:{i}" for i in range(n-1)]
    inner_graph = base_graph([center, *leaves], [(center, leaf) for leaf in leaves])
    labels = {leaf: i for i, leaf in enumerate(leaves)} | {center: n-1}
    require(verify_certificate(inner_graph, labels)["valid"], "Independent inner star failed")
    outer = shell["graph"]
    bridge = edge(donor, center)
    graph = base_graph(outer["vertices"] + inner_graph["vertices"], outer["edges"] + inner_graph["edges"] + [bridge])
    return dict(key=key, shell=context, donor=donor, n=n, graph=graph, bridge=list(bridge),
                inner=dict(graph=inner_graph, center=center, terminals=leaves, labels=labels), identity=digest(graph))


def aggregate(banks, m, p, n, vector, terminal):
    source_hi = sum(r for b, r in zip(banks, vector, strict=True) if b["tau"] == 1)
    target_hi = sum(q for b, q in zip(banks, terminal, strict=True) if b["tau"] == 1)
    total = sum(vector)
    source_lo, target_lo = total-source_hi, total-target_hi
    d = source_hi-target_lo
    hi, lo = max(0, m-p-n), max(0, p-1-n)
    lb = max(0, d)
    ub = min(source_hi, target_hi, hi, d+lo, (max(hi, lo)+d)//2)
    return dict(source_hi=source_hi, source_lo=source_lo, target_hi=target_hi, target_lo=target_lo,
                difference=d, high_capacity=hi, low_capacity=lo,
                same_high_min=lb, same_high_max=ub, feasible=lb <= ub)


def stock_operand(context, shell, vector, n):
    """Allocate actual terminal names before evaluating any numerical predicate."""
    spine, banks = shell["spine"], shell["banks"]
    m = len(shell["graph"]["edges"])
    k, z, actual = parameters(shell)
    vector = list(vector)
    require(len(vector) == len(spine) and all(type(r) is int and r >= 0 for r in vector)
            and sum(vector) == sum(actual), "Incorrect auxiliary stock vector")
    fixed = vector == actual
    center_of = {leaf: center for b in banks for center, leaves in b["branches"].items() for leaf in leaves}
    ordered = sorted(center_of)
    require(len(ordered) == sum(actual), "Original terminal names are not unique")
    source_names, source_host_of = {}, {}
    collapsed = list(zip(spine, spine[1:]))
    words, new_banks, logs = [], [], []
    cursor = 0
    for i, bank in enumerate(banks):
        host = spine[i]
        if fixed:
            names = sorted(chain.from_iterable(bank["branches"].values()))
        else:
            names = ordered[cursor:cursor+vector[i]]
        cursor += vector[i]
        source_names[host] = names
        source_host_of.update((v, host) for v in names)
        logs.extend([host, center_of[v], v] for v in names)
        word = sorted([*bank["branches"], *bank["directs"], *names])
        words.append(word)
        collapsed.extend((host, v) for v in word)
        new_banks.append(dict(host=host, branches=bank["branches"], directs=bank["directs"],
                              stock=len(word), source_count=len(names), source_names=names))
    require(set(source_host_of) == set(ordered) and all(len(w) == k[i]+z[i]+vector[i] for i, w in enumerate(words)),
            "Auxiliary named stock differs from its vector")
    graph = base_graph(shell["graph"]["vertices"], collapsed)
    original = {tuple(e) for e in shell["graph"]["edges"]}
    for host, center, leaf in logs:
        original.remove(tuple(edge(center, leaf)))
        original.add(tuple(edge(host, leaf)))
    require(original == {tuple(e) for e in graph["edges"]}, "Auxiliary changes a nonterminal original incidence")
    raw = {spine[0]: 0}
    low, high = 1, m
    L = len(spine)-1
    for i, word in enumerate(words):
        following = [spine[i+1]] if i < L else []
        for name in [*word, *following]:
            if i%2 == 0:
                raw[name] = high
                high -= 1
            else:
                raw[name] = low
                low += 1
    labels = {u: m-r for u,r in raw.items()} if L%2 else raw.copy()
    donor = spine[-1]
    p = labels[donor]+1
    low_names = sorted(v for v in labels if labels[v] < p)
    checked = verify_certificate(graph, labels)
    require(checked["valid"] and all((labels[u] < p) != (labels[v] < p) for u,v in graph["edges"]),
            "Auxiliary caterpillar fails independent facing-alpha sweep")
    payments = [[u, v, abs(labels[u]-labels[v])] for u,v in zip(spine, spine[1:])]
    weights = [pay for _,_,pay in payments]
    for i, (bank, word) in enumerate(zip(new_banks, words, strict=True)):
        h = labels[spine[i]]
        tau = 1 if h < p else -1
        offset = L-i+sum(b["stock"] for b in new_banks[i+1:])
        coords = list(range(1, bank["stock"]+1))
        ranks = {str(x): h+tau*(offset+x) for x in coords}
        require(set(ranks.values()) == {labels[v] for v in word}, "Sweep bank does not equal independently labeled names")
        bank.update(h=h, tau=tau, M=offset, coords=coords, ranks=ranks)
        weights.extend(offset+x for x in coords)
    require(sorted(weights) == list(range(1, m+1)), "Auxiliary corrected bank partition fails")
    counted_p = sum(labels[u] < p for u in spine)+sum(b["stock"] for b in new_banks if b["tau"] == -1)
    require(p == counted_p, "Independent cut does not count all actual low resources")
    sweep = dict(graph=graph, labels=labels, pre_complement_labels=raw, complemented=bool(L%2), cut=p,
                 low=low_names, collapse=logs, spine_payments=payments, changed_flatten_inputs_only=True,
                 verified=checked["graph_digest"])
    shape = dict(key=f"{context}:r{','.join(map(str, vector))}", vector=vector,
                 shell=dict(graph=shell["graph"], spine=spine, banks=new_banks), donor=donor, sweep=sweep,
                 source_names=source_names, source_host_of=source_host_of, fixed=fixed)
    return shape | dict(identity=digest(shape), aggregate=aggregate(new_banks,m,p,n,vector,actual))


def compositions(total, sites):
    if sites == 1:
        yield (total,)
        return
    for first in range(total+1):
        for suffix in compositions(total-first, sites-1):
            yield (first, *suffix)


def triple_preferences(shell, actual):
    answer = set()
    for i in range(len(actual)-2):
        a,b,c = actual[i:i+3]
        if b or not (a and c) or shell["banks"][i+1]["branches"]:
            continue
        vector = list(actual)
        vector[i:i+3] = 0,a+c,0
        answer.add(tuple(vector))
    return answer


def ordered_stocks(context, shell, n, include_fixed):
    _, _, physical = parameters(shell)
    fixed = stock_operand(context,shell,physical,n)
    preferred = triple_preferences(shell, physical)
    result = []
    for vector in compositions(sum(physical),len(physical)):
        if vector == tuple(physical):
            continue
        stock = stock_operand(context,shell,vector,n)
        screen = stock["aggregate"]
        rank = [not screen["feasible"], vector not in preferred, abs(screen["difference"]), list(vector)]
        result.append(stock | dict(priority=rank, triple_preferred=vector in preferred))
    result.sort(key=lambda s: s["priority"])
    require(len(result)+1 == comb(sum(physical)+len(physical)-1,len(physical)-1), "Weak composition census differs")
    if include_fixed:
        result.insert(0,fixed | dict(priority=["FIXED_FIRST"], triple_preferred=False))
    return fixed, result


def custody(doc, expected_archive, members):
    path = doc/"CUSTODY_I.json"
    data = load(path)
    require(data["archive"]["sha256"] == expected_archive and data["members"] == members,
            "Previously verified retained archive identity changed")
    bindings = {path.relative_to(ROOT).as_posix(): identity(path.read_bytes())}
    for record in (v for v in data.values() if isinstance(v,dict)):
        payload = ROOT/record["path"]
        exact = identity(payload.read_bytes())
        require(exact == {key:record[key] for key in ("bytes","sha256")}, "Retained artifact identity changed")
        bindings[record["path"]] = exact
    inv = load(ROOT/data["inventory"]["path"])["files"]
    native_dir = (ROOT/data["native_final"]["path"]).parent
    with ZipFile(ROOT/data["archive"]["path"]) as archive:
        entries = archive.namelist()
        require(len(entries) == len(set(entries)) == len(inv) == members and set(entries) == set(inv)
                and archive.testzip() is None, "Retained archive membership or CRC changed")
        for name in entries:
            raw = archive.read(name)
            require(identity(raw) == inv[name] and raw == (native_dir/name).read_bytes(),
                    "Archived and loose retained identities differ")
    return data,bindings


def ordered_spine_signature(shell):
    """Physical section identity, ignoring only interchangeable literal sibling names."""
    return tuple((tuple(sorted(map(len,b["branches"].values()))),len(b["directs"])) for b in shell["banks"])


def history():
    previous,four = custody(PREVIOUS,"99ba60fb1138f7646c1226e9753f52f6568d19d2d365434d0d3bdb628f79e2fe",117)
    old_doc = ROOT/"evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY"
    old,three = custody(old_doc,"d197988f8a36520fbb1652629ddedf4d0745d00b2762b5cca216fe671f427957",183)
    frozen = load(ROOT/previous["private_freeze"]["path"])
    results = load(PREVIOUS/"RESULTS.json")
    witnesses = load(ROOT/previous["named_witnesses"]["path"])["witnesses"]
    require(len(frozen["rows"]) == 44 and len(results["originals"]) == 176 and len(witnesses) == 100,
            "Accepted D434 comparison census changed")
    ancestor = load(ROOT/old["private_freeze"]["path"])
    require(len(ancestor["originals"]) == 160 and len(ancestor["donors"]) == 40,"D433 exact topology scope changed")
    paths = [
        DOC/"ISSUED_PACKET.txt", DOC/"D434_ACCEPTANCE.md", PREVIOUS/"RESULTS.json", PREVIOUS/"FROZEN.json",
        PREVIOUS/"PROOFS.md", PREVIOUS/"SYNTHESIS.md", PREVIOUS/"SYNTHESIS_REVIEW.md", PREVIOUS/"OVERLAP.md",
        old_doc/"PROOFS.md", old_doc/"SYNTHESIS.md",
    ]
    for directory in (
        "D330_CROSS_SECTION_RESOURCE_TRANSPORT","D357_ALGEBRAIC_QUOTA_NONVANISHING",
        "D336_TAIL_DEFECT_TRANSPORT","D384_SPARSE_DEFECT_COORDINATED_RELABELING",
        "D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE","D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS",
        "D430_NQLS_AFFINE_FACE_RENEWAL","D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION",
        "D432_NQLS_AFFINE_PLATEAU_TRANSPORT",
    ):
        paths.append(ROOT/"evidence/validation"/directory/"PROOFS.md")
    bindings = four | three | {p.relative_to(ROOT).as_posix():identity(p.read_bytes()) for p in paths}
    return frozen,results,ancestor,bindings


def historical_overlap(rows, previous, ancestor):
    """Use exact graph structure to screen for historical bank transports."""
    prior_roots, prior_shapes, target_shapes = defaultdict(list),defaultdict(list),defaultdict(list)
    d434_spines = {}
    for r in previous["rows"]:
        graph = r["shell"]["graph"]
        prior_roots[shape(links(graph),r["donor"])].append("D434/"+r["key"])
        prior_shapes[tree_shape(graph)].append("D434/"+r["key"])
        for o in r["originals"].values():
            target_shapes[tree_shape(o["graph"])].append("D434/"+o["key"])
        d434_spines[r["key"]] = ordered_spine_signature(r["shell"])
    for key,donor in ancestor["donors"].items():
        graph = ancestor["shells"][donor["shell"]]["graph"]
        prior_roots[shape(links(graph),donor["host"])].append("D433/"+key)
    for key,shell in ancestor["shells"].items():
        prior_shapes[tree_shape(shell["graph"])].append("D433/"+key)
    for key,o in ancestor["originals"].items():
        target_shapes[tree_shape(o["graph"])].append("D433/"+key)
    crosswalk = {}
    for row in rows:
        if row["origin"] != "HOLDOUT":
            continue
        graph = row["shell"]["graph"]
        same_rooted = prior_roots[shape(links(graph),row["donor"])]
        same_outer = prior_shapes[tree_shape(graph)]
        same_target = target_shapes[tree_shape(row["originals"][str(row["n"])]["graph"])]
        require(not same_rooted and ordered_spine_signature(row["shell"]) not in d434_spines.values(),
                "Potential earlier fixed-bank predicate must be reviewed and carried before freeze")
        crosswalk[row["key"]] = dict(prior_outer_shape_matches=same_outer,prior_rooted_outer_matches=same_rooted,
                                     prior_final_shape_matches=same_target,exact_prior_stock_matches=[])
    return crosswalk


def held_row(outer, original, prior):
    n, context, donor = original["n"],outer["key"],outer["donor"]
    shell = outer["shell"]
    fixed,stocks = ordered_stocks(context,shell,n,False)
    require(fixed["sweep"] == outer["sweep"] and fixed["shell"]["graph"] == shell["graph"]
            and all({k:b[k] for k in old} == old for b,old in zip(fixed["shell"]["banks"],shell["banks"],strict=True)),
            "D435 fixed exclusion does not reproduce the literal D434 scope")
    require(prior["status"] == "EXHAUSTED", "D434 actual fixed-stock G scope is not exhausted")
    return dict(key=original["key"],context=context,n=n,donor=donor,origin="D434_HELD_G",
                shell=shell,sweep=outer["sweep"],originals={str(n):original},fixed=fixed,stocks=stocks,
                prior=dict(purpose="same named graph, log, n and fixed D330 stock",
                           fixed=prior,original=original["key"],original_identity=original["identity"],
                           original_record_identity=digest(original)))


def holdout_row(context, profiles, z, n):
    shell = literal_shell(profiles,z)
    original = graft(context,shell,n)
    fixed,stocks = ordered_stocks(context,shell,n,True)
    return dict(key=original["key"],context=context,n=n,donor=original["donor"],origin="HOLDOUT",
                shell=fixed["shell"],sweep=fixed["sweep"],originals={str(n):original},fixed=fixed,stocks=stocks,
                prior=dict(fixed=None),profiles=profiles,directs=z)


def freeze():
    require(identity((DOC/"ISSUED_PACKET.txt").read_bytes())["sha256"] == PACKET, "Exact D435 issued contract differs")
    previous,results,ancestor,bindings = history()
    by_key = {r["key"]:r for r in previous["rows"]}
    held = []
    for name,result in sorted(results["originals"].items()):
        prior = result["lanes"]["G"]
        if prior["status"] != "EXHAUSTED":
            continue
        row = by_key[result["cell"]]
        require(len(row["shell"]["spine"]) > 1, "Found historically exhausted nonmultisection G")
        original = row["originals"][str(result["n"])]
        require(original["key"] == name, "D434 named result different from frozen graft")
        held.append(held_row(row,original,prior))
    holdouts = [holdout_row(context,profile,z,n) for context,profile,z in HOLDOUTS for n in (1,2)]
    rows = held+holdouts
    counts = dict(held=len(held),holdouts=len(holdouts),gross_grafts=len(rows),
                  held_stocks=sum(len(r["stocks"]) for r in held),holdout_stocks=sum(len(r["stocks"]) for r in holdouts),
                  gross_stocks=sum(len(r["stocks"]) for r in rows),max_stocks=max(len(r["stocks"]) for r in rows))
    require(counts == dict(held=26,holdouts=12,gross_grafts=38,held_stocks=350,holdout_stocks=812,
                           gross_stocks=1162,max_stocks=84), "Exact expected D435 menu footprint differs")
    originals = [r["originals"][str(r["n"])] for r in rows]
    require(len({r["key"] for r in rows}) == len({o["identity"] for o in originals}) == 38 and
            all(len(r["shell"]["graph"]["edges"]) <= 13 and len(r["shell"]["spine"]) <= 5
                and sum(r["fixed"]["vector"]) <= 6 for r in rows), "Literal roster exceeds issued structural limits")
    order_exclusions = {}
    for r,o in zip(rows,originals,strict=True):
        order = len(o["graph"]["vertices"])
        if order > 16:
            order_exclusions[r["key"]] = dict(status="UNENTERED_ORDER_CAP",order=order,ceiling=16,
                                              original_identity=o["identity"],stock_requests=len(r["stocks"]))
    require(set(order_exclusions) == {"M05:z0:N4"} and order_exclusions["M05:z0:N4"]["order"] == 17,
            "Literal retained order discrepancy is different from the exact documented obstruction")
    require(len({shape(links(r["shell"]["graph"]),r["donor"]) for r in holdouts}) == 6,
            "Equivalent named holdout shell needs transport before release")
    overlaps = historical_overlap(rows,previous,ancestor)
    prepared = [r | dict(order_gate=order_exclusions.get(r["key"],{"status":"ELIGIBLE"})) for r in rows]
    return dict(purpose=PURPOSE,authority=AUTHORITY,rows=[r|dict(identity=digest(r)) for r in prepared],
                counts=counts,bindings=bindings,historical=overlaps,order_exclusions=order_exclusions,
                order="held original key order; H1--H6,n=1,2; holdout fixed first; other stocks by aggregate rejection, "
                      "single-triple moves into a center-free middle, |side imbalance|, lexicographic literal vector")


def clean_transport(row, expected_vector, labels, source):
    eligible = [s for s in row["stocks"] if s["vector"] == expected_vector]
    require(len(eligible) == 1, "Symbolic stock is not the exact frozen comparison operand")
    stock = eligible[0]
    n = row["n"]
    graph = row["shell"]["graph"]
    born = row["originals"][str(n)]
    cut = stock["sweep"]["cut"]
    require(cut == labels[row["donor"]]+1 and set(graph["vertices"]) == set(labels) and
            sorted(labels.values()) == list(range(len(labels))) and
            all(labels[u] == stock["sweep"]["labels"][u] for u in row["shell"]["spine"]),
            "Named symbolic shell rank, actual spine or cut differs")
    source_inventory = set()
    for bank in stock["shell"]["banks"]:
        fixed_names = [*bank["branches"],*bank["directs"]]
        fixed_positions = {labels[v] for v in fixed_names}
        available = set(bank["ranks"].values())
        require(fixed_positions <= available, "Symbolic center or direct outside its assigned bank")
        source_inventory.update(available - fixed_positions)
    terminal_names = {v for b in row["shell"]["banks"] for vs in b["branches"].values() for v in vs}
    require(source_inventory == {labels[v] for v in terminal_names}, "Unconsumed symbolic source stock")
    require(all((labels[u] < cut) != (labels[v] < cut) for u,v in graph["edges"]),
            "Purported clean carry contains a noncrossing edge")
    checked = graft_certificate(graph,row["donor"],n,born,labels,strict=False)
    return dict(status="POSITIVE",evidence="SYMBOLIC",reason=source,source_stock=stock["vector"],
                stock_key=stock["key"],stock_identity=stock["identity"],cut=cut,labels=labels,
                original_identity=born["identity"],certificate=checked)


def carries(scope, freeze_sha):
    rows = {}
    for row in scope["rows"]:
        key,context = row["key"],row["context"]
        if context in ("M04:z0","M04:z1"):
            direct = int(context[-1])
            middle = 7+direct
            labels = {"s0":0,"s1":middle,"s2":5,"b:0:0":middle+1,"b:2:0":middle-1,
                      "t:0:0:0":2,"t:0:0:1":4,"t:2:0:0":1,"t:2:0:1":3}
            if direct:
                labels.update({"d:0:0":middle+2,"d:2:0":middle-2})
            positive = clean_transport(row,[0,4,0],labels,"D435 exact equal-quota opposite signed displacement triple")
            fixed = row["prior"]["fixed"]
        elif context == "H4":
            labels = {"s0":0,"s1":10,"s2":3,"s3":8,"s4":6,"b:0:0":11,"b:2:0":9,"b:4:0":7,
                      "t:0:0:0":2,"t:2:0:0":1,"t:2:0:1":5,"t:4:0:0":4}
            base = row["fixed"]
            first,second,third,*_ = base["shell"]["banks"]
            require(first["h"] == 0 and len(first["branches"]) == 1 and not first["directs"] and
                    second["stock"] == 0 and third["h"] == 1 and
                    base["sweep"]["spine_payments"][0][2] <= len(labels)-3,
                    "D434 top-two obstruction premises do not transport to H4 fixed stock")
            fixed = dict(status="EXHAUSTED",evidence="SYMBOLIC",
                         reason="D434 forced top-two edge obstruction on exact fixed stock and sweep",
                         stock_key=base["key"],stock_identity=base["identity"])
            positive = clean_transport(row,[0,2,0,2,0],labels,
                                       "D435 two unit displacement triples sharing one actual center and disjoint resources")
        else:
            continue
        rows[key] = dict(action="SKIP_GRAFT",original_identity=row["originals"][str(row["n"])]["identity"],
                         row_identity=row["identity"],fixed=fixed,flexible=positive)
    require(len(rows) == 10, "Wrong D435 independently supplied reconstruction count")
    omitted = sum(len(r["stocks"]) for r in scope["rows"] if r["key"] in rows)
    return dict(freeze_sha=freeze_sha,rows=rows,order_exclusions=scope["order_exclusions"],
                scope=dict(full_symbolic_grafts=len(rows),precarry_stocks=scope["counts"]["gross_stocks"],
                           unvisited_symbolic_stock_requests=omitted,
                           order_gated_grafts=len(scope["order_exclusions"]),
                           order_gated_stock_requests=sum(r["stock_requests"] for r in scope["order_exclusions"].values()),
                           remaining_grafts=scope["counts"]["gross_grafts"]-len(rows)-len(scope["order_exclusions"]),
                           remaining_stocks=scope["counts"]["gross_stocks"]-omitted-
                               sum(r["stock_requests"] for r in scope["order_exclusions"].values())))


def compact(scope, private):
    rows = []
    for r in scope["rows"]:
        original = r["originals"][str(r["n"])]
        fixed = r["fixed"]
        rows.append({k:r[k] for k in ("key","context","n","donor","origin","identity","prior","order_gate")} |
                    dict(original=dict(identity=original["identity"], bridge=original["bridge"],
                                       inner=digest(original["inner"]), order=len(original["graph"]["vertices"])),
                         fixed=dict(vector=fixed["vector"],key=fixed["key"],identity=fixed["identity"],
                                    cut=fixed["sweep"]["cut"],sweep=digest(fixed["sweep"])),
                         stocks=[dict(vector=s["vector"],key=s["key"],identity=s["identity"],
                                      cut=s["sweep"]["cut"],sweep=digest(s["sweep"]),
                                      banks=[[b[k] for k in ("h","tau","M","stock")] for b in s["shell"]["banks"]],
                                      aggregate=s["aggregate"]["feasible"],priority=s["priority"])
                                 for s in r["stocks"]]))
    return scope | dict(rows=rows,private=private)


def main():
    scope = freeze()
    private,public,carry = ALLOC/"FROZEN.json",DOC/"FROZEN.json",DOC/"SYMBOLIC_CARRY.json"
    require(not any(p.exists() for p in (private,public,carry)), "D435 frozen outputs must be fresh")
    private.parent.mkdir(parents=True,exist_ok=True)
    write(private,scope)
    bound = identity(private.read_bytes())
    write(public,compact(scope,bound))
    carried = carries(scope,bound["sha256"])
    write(carry,carried)
    print(private, bound)
    print(public, identity(public.read_bytes()))
    print(carry, identity(carry.read_bytes()), carried["scope"])
    print("historical final graph matches", {k:v for k,v in scope["historical"].items() if any(v.values())})


if __name__ == "__main__":
    main()
