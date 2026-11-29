"""Independent actual-endpoint and growth-cut audit for D235."""

from collections import Counter, defaultdict
from hashlib import sha256
import json

from lcl.model import build_graph, graph_digest
from lcl.verify import verify_certificate

OLD = (
    ("L1", 5, 7), ("L2", 7, 8), ("L3", 10, 10), ("L4", 2, 1),
    ("L5", 8, 6), ("L6", 3, 0), ("L8", 9, 4), ("H1", 0, 9),
    ("H2", 6, 2), ("H3", 4, 3), ("H4", 1, 5),
)
SECTIONS = (
    ("L1",),
    ("H1", "L9"),
    ("L2", "L3", "L4", "H2", "H3", "H4", "L5", "L6", "L7",
     "L8", "L12", "H5", "H6", "H7", "H8"),
    ("L10",),
)
FOLD = {("s:0", "b:0:0"): ("s:1", "b:0:0"), ("s:3", "b:3:0"): ("s:2", "b:3:0")}


def profile_of(placement):
    low, high = placement
    return [[low[0]], [high[0], 1], list(low[1:]) + list(high[1:]) + [1] * 9, [1]]


def center(host, m):
    k = int(host[1:])
    return k if host[0] == "L" else m - k


def endpoint(host, i, m):
    return abs(center(host, m) - (13 + i)) - 10


def problem(placement, poll):
    profile = profile_of(placement)
    quotas = {
        host: q for hosts, row in zip(SECTIONS, profile, strict=True)
        for host, q in zip(hosts, row, strict=True)
    }
    size = sum(quotas.values())
    n = (size - 11) // 2
    if size != 11 + 2 * n or not 8 <= n <= 15:
        raise ValueError("unregistered audit width")
    m = size + 22
    if sorted(i for _, i, _ in OLD) != list(range(11)) or sorted(w for _, _, w in OLD) != list(range(11)):
        raise ValueError("retained source resource mismatch")
    carried = []
    for host, i, w in OLD:
        poll()
        k = int(host[1:])
        original_difference = abs(9+i - (k if host[0] == "L" else 25-k))
        if original_difference != 6+w:
            raise ValueError("retained source endpoint mismatch")
        if host not in ("L3", "L4"):
            carried.append((host[0] + str(k + 4), i+n, w+n-4))
    carried += [("L3", size-1, size-1), ("L4", 2, 1)]
    fixed_i = {i for _, i, _ in carried}
    fixed_w = {w for _, _, w in carried}
    if len(fixed_i) != 11 or len(fixed_w) != 11:
        raise ValueError("transport/anchor collision")
    demands = dict(quotas)
    for host, _, _ in carried:
        demands[host] -= 1
    inputs, outputs = {}, {}
    for value in range(size):
        if value not in fixed_i:
            tag = int(value >= 11+n-1)
            inputs[tag, size-4-value if tag else value] = value
        if value not in fixed_w:
            tag = int(value >= 11+n-5)
            outputs[tag, size-4-value if tag else value] = value
    if min(demands.values()) < 0 or sum(demands.values()) != len(inputs) or len(inputs) != len(outputs):
        raise ValueError("audit vacancy mismatch")
    return n, m, profile, demands, inputs, outputs, carried


def cuts(placement, n, rows, poll):
    low, high = placement
    requested = {k for k in range(1, 5) if 5 in (low[k-1], high[k-1])}
    found = {}
    for c in range(3, n-3):
        poll()
        free = {(out, y-c) for _, _, x, out, y in rows if y < c <= x}
        scheduled = {(out, y-c) for _, _, x, out, y in rows if x < c <= y}
        for k in requested - found.keys():
            shift = 3-k
            d = abs(shift)
            dest = int(shift < 0)
            if (free == {(1-dest, j) for j in range(-d,0)}
                    and scheduled == {(dest, j) for j in range(d)}):
                found[k] = c
    return found if found.keys() == requested else None


def reverse_name(name):
    kind, section, *rest = name.split(":")
    return ":".join([kind, str(3-int(section)), *rest])


def graph_and_label_digest(edges, labels):
    serialized = json.dumps({"edges": edges, "labels": labels}, sort_keys=True,
                            separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return sha256(serialized.encode("utf-8")).hexdigest()


def reconstruct(placement, rows, poll):
    n, m, profile, demands, inputs, outputs, complete = problem(placement, poll)
    originals = (build_graph(profile), build_graph(profile[::-1]))
    targets = tuple(map(graph_digest, originals))
    seen_i, seen_w, count = set(), set(), Counter()
    for host, lane, x, dest, y in rows:
        poll()
        if type(host) is not str or any(type(z) is not int for z in (lane,x,dest,y)):
            raise ValueError("invalid typed row")
        a, b = (lane,x), (dest,y)
        if not demands.get(host) or a not in inputs or b not in outputs or a in seen_i or b in seen_w:
            raise ValueError("illegal or repeated tagged resource")
        i, w = inputs[a], outputs[b]
        if endpoint(host,i,m) != w:
            raise ValueError("actual endpoint difference mismatch")
        complete.append((host,i,w))
        seen_i.add(a)
        seen_w.add(b)
        count[host] += 1
    if seen_i != inputs.keys() or seen_w != outputs.keys() or count != Counter(demands):
        raise ValueError("wrong exact quotas or residual inventories")
    cut_records = cuts(placement, n, rows, poll)
    if cut_records is None:
        raise ValueError("unverified growth mark")
    if (sorted(i for _,i,_ in complete) != list(range(m-22))
            or sorted(w for _,_,w in complete) != list(range(m-22))):
        raise ValueError("incorrect full inventories")
    by_host = defaultdict(list)
    for host,i,w in complete:
        poll()
        if endpoint(host,i,m) != w:
            raise ValueError("inherited replacement or anchor difference")
        by_host[host].append(i+13)
    labels = dict(zip(("s:0","s:1","s:2","s:3"),(m-9,0,m,11),strict=True))
    for s,(hosts, row) in enumerate(zip(SECTIONS,profile,strict=True)):
        for k,(host,q) in enumerate(zip(hosts,row,strict=True)):
            labels[f"b:{s}:{k}"] = center(host,m)
            if len(by_host[host]) != q:
                raise ValueError("named host quota mismatch")
            for r,value in enumerate(sorted(by_host[host])):
                labels[f"l:{s}:{k}:{r}"] = value
    reverse = {reverse_name(name): value for name,value in labels.items()}
    digests, checked = [], []
    for graph, graph_labels, expected in zip(originals,(labels,reverse),targets,strict=True):
        edges = [tuple(e) for e in graph["edges"]]
        folded = [FOLD.get(edge,edge) for edge in edges]
        if not set(FOLD) <= set(edges) or sorted(graph_labels.values()) != list(range(m+1)):
            raise ValueError("named graph or label inventory")
        for incidence in (edges,folded):
            differences = []
            for a,b in incidence:
                poll()
                differences.append(abs(graph_labels[a]-graph_labels[b]))
            if sorted(differences) != list(range(1,m+1)):
                raise ValueError("named edge spectrum")
            digests.append(graph_and_label_digest(incidence,graph_labels))
        fn = [abs(graph_labels[a]-graph_labels[b]) for a,b in FOLD.values()]
        restored = [abs(graph_labels[a]-graph_labels[b]) for a,b in FOLD]
        if fn[::-1] != restored or set(fn) != {1,m-10}:
            raise ValueError("literal exterior exchange")
        result = verify_certificate(graph, graph_labels, expected_graph_digest=expected)
        if not result["valid"]:
            raise ValueError("unchanged original-target checker rejected certificate")
        checked.append(result["graph_digest"])
    return {"profile":profile,"labels":labels,"growth_cuts":cut_records,
            "graph_and_label_digests":digests,"protected_original_digests":checked,"m":m}


def exhaust(placement, budget):
    n, m, _, demands, inputs, outputs, _ = problem(placement, budget.poll)
    by_weight = {value: tag for tag,value in outputs.items()}
    choices = {i: [] for i in inputs}
    active = tuple(host for host,q in demands.items() if q)
    for (lane,x), i in inputs.items():
        for host in active:
            budget.row_attempt("audit")
            end = by_weight.get(endpoint(host,i,m))
            if end is not None:
                choices[lane,x].append((host,lane,x,*end))
    selected = []

    def visit(rem_i, rem_w):
        budget.charge()
        if not rem_i:
            if not rem_w and not any(demands.values()) and cuts(placement,n,selected,budget.poll) is not None:
                return tuple(selected)
            return None
        pivot, candidates = None, None
        for key in sorted(rem_i):
            eligible = []
            for row in choices[key]:
                budget.poll()
                if demands[row[0]] and row[-2:] in rem_w:
                    eligible.append(row)
            if candidates is None or len(eligible) < len(candidates):
                pivot, candidates = key, eligible
        for row in candidates:
            host, dest = row[0], row[-2:]
            demands[host] -= 1
            selected.append(row)
            found = visit(rem_i - {pivot}, rem_w - {dest})
            if found is not None:
                return found
            selected.pop()
            demands[host] += 1
        return None

    return visit(set(inputs),set(outputs))
