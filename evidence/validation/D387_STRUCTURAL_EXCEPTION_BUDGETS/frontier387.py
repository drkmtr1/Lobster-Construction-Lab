"""Literal registered windows and fixed star/zigzag suppliers."""
from itertools import combinations, permutations
from math import comb, factorial
from lcl.verify import verify_certificate, verify_graph
from frontier385 import digest, pack

SHAPES = {
    "A": ((1, 1), (), 0, 6),
    "B": ((1,), (1,), 0, 6),
    "C": ((3,), (), 0, 6),
    "D": ((2,), (), 1, 6),
    "E": ((1, 2), (), 0, 7),
    "F": ((1,), (2,), 0, 7),
}
CASES = tuple(f"{key}-{q}" for key, (_, _, _, k) in SHAPES.items() for q in (k, 2 * k))
LANES = ("0", "1", "2")


def original(case):
    key, size = case.split("-")
    q = int(size)
    at_u, at_v, directs, k = SHAPES[key]
    if q not in (k, 2*k):
        raise ValueError("unregistered local magnitude")
    edges = [("u", "v"), ("v", "w")]
    for host, quotas in (("u", at_u), ("v", at_v)):
        for index, quota in enumerate(quotas):
            branch = f"b:{host}:{index}"
            edges.append((host, branch))
            edges.extend((branch, f"l:{branch}:{i}") for i in range(quota))
    edges.extend(("v", f"l:v:{i}") for i in range(directs))
    window = sorted(sorted(edge) for edge in edges)
    names = sorted({x for edge in edges for x in edge})
    if len(edges) != k or len(names) != k+1:
        raise ValueError("actual window size")
    variants = {}
    for suffix in ("S", "P"):
        if suffix == "S":
            suffix_names = [f"l:w:{i}" for i in range(q)]
            tail = [("w", x) for x in suffix_names]
            spine = ["u", "v", "w"]
        else:
            suffix_names = [f"path:{i}" for i in range(1, q+1)]
            path = ["w", *suffix_names]
            tail = list(zip(path, path[1:]))
            spine = ["u", "v", *path]
        graph = {"vertices": sorted(names + suffix_names),
                 "edges": sorted(sorted(edge) for edge in [*edges, *tail]),
                 "spine": spine}
        identity = digest(graph)
        check = verify_graph(graph)
        if not check["valid"] or check["graph_digest"] != identity or check["n"] != k+q+1:
            raise ValueError("named original or actual order")
        variants[suffix] = {"graph": graph, "digest": identity, "tail": suffix_names}
    return {"k": k, "q": q, "names": names, "window": window, "variants": variants}


def path_completion(q, holes):
    j = len(holes)
    unavailable = set(holes)
    available = [x for x in range(q+j+1) if x not in unavailable]
    zigzag = [i//2 if i%2 == 0 else q-i//2 for i in range(q+1)]
    labels = [available[i] for i in zigzag]
    differences = {abs(x-y) for x, y in zip(labels, labels[1:])}
    if len(differences) != q:
        raise ValueError("nested zigzag spectrum")
    gap = sorted(set(range(1, q+j+1))-differences)
    return labels[1:], gap


def local_receipt(coords, edges, p, floor, j):
    bits = 0
    low = []
    for index, (x, y) in enumerate(edges):
        weight = abs(coords[x]-coords[y])
        flag = 1 << weight
        if not 1 <= weight <= p or bits & flag:
            return None
        bits |= flag
        if weight < floor:
            low.append((index, weight))
            if len(low) > j:
                return None
    high = (1 << (p+1)) - (1 << floor)
    if len(low) != j or bits & high != high:
        return None
    return low


def traverse(rec, j, meter, emit):
    k, q = rec["k"], rec["q"]
    p, floor, bound = k+q, q+j+1, k-j-1
    meter.event("setup", 768, (k, q, j))
    names = rec["names"]
    wi, ui = names.index("w"), names.index("u")
    remaining = [i for i in range(len(names)) if i not in (ui, wi)]
    edges = [(names.index(x), names.index(y)) for x, y in rec["window"]]
    coords = [None]*len(names)
    coords[ui] = 0
    retained = set()
    tally = {}
    hole_count = comb(q+j-1, j)
    assignments_count = factorial(k-1)
    for start in range(1, k-j+1):
        meter.event("start", 160, start)
        end = start+q+j
        outside = tuple(range(1, start))+tuple(range(end+1, p+1))
        for sign, c in ((1, start), (-1, end)):
            coords[wi] = c
            holes_at_start = combinations(range(start+1, end), j)
            for hull_index in range(hole_count):
                meter.frontier.pending = (start, sign, hull_index)
                meter.state("hull", (start, sign, hull_index))
                physical = next(holes_at_start)
                meter.event("positions", 160, physical)
                holes = sorted(sign*(x-c) for x in physical)
                central = sum(bound < x < floor for x in physical)
                location = ("unit" if j == 0 else "central" if central == j
                            else "endpoint" if central == 0 else "mixed")
                positions = tuple(sorted(outside+physical))
                if len(positions) != k-1:
                    raise ValueError("actual settled inventory")
                assignments = permutations(positions)
                for trial_index in range(assignments_count):
                    meter.state("assignment", trial_index)
                    # Prebook all coordinate stores, weight/bitset tests, and classification probes,
                    # including comparisons skipped by a duplicate or too many low weights.
                    meter.ops(64+24*k)
                    values = next(assignments)
                    for i, x in zip(remaining, values, strict=True):
                        coords[i] = x
                    low = local_receipt(coords, edges, p, floor, j)
                    if low is None:
                        continue
                    g = sorted(d for _, d in low)
                    def band(x):
                        return "L" if x <= bound else "H" if x >= floor else "C"
                    signature = tuple((i, d, "".join(sorted((band(coords[edges[i][0]]),
                                                              band(coords[edges[i][1]])))))
                                      for i, d in low)
                    key = (start, sign, tuple(holes), tuple(g), signature)
                    meter.event("local", 160+32*k, key)
                    if key in retained:
                        continue
                    meter.event("suppliers", 4096+128*q, key)
                    path_values, path_g = path_completion(q, holes)
                    row = {"event": "witness", "lane": str(j), "a": start, "sign": sign,
                           "S": holes, "G": g, "window_labels": dict(zip(names, coords, strict=True)),
                           "physical_holes": physical, "location": location,
                           "low": signature, "path_G": path_g, "complete": {}}
                    for suffix, admitted, values_suffix in (
                        ("S", holes == g, [x for x in range(1, q+j+1) if x not in holes]),
                        ("P", path_g == g, path_values),
                    ):
                        if not admitted:
                            continue
                        meter.event("checker", 8192+192*(k+q)**2, (suffix, key))
                        variant = rec["variants"][suffix]
                        labels = row["window_labels"] | {
                            n: c+sign*x for n, x in zip(variant["tail"], values_suffix, strict=True)}
                        if not verify_certificate(variant["graph"], labels, variant["digest"])["valid"]:
                            raise ValueError("frozen original checker rejection")
                        row["complete"][suffix] = {"digest": variant["digest"], "labels": labels}
                    meter.event("retain", 4096, key)
                    emit(row)
                    retained.add(key)
                    group = tally.setdefault(location, {"representatives": 0, "S": 0, "P": 0})
                    group["representatives"] += 1
                    for suffix in row["complete"]:
                        group[suffix] += 1
    meter.frontier.pending = None
    return tally
