"""Exact named tail seeds, discrepancy, flux, and certificate-only checker bridge."""
from hashlib import file_digest, sha256
from itertools import combinations
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHECKER = ROOT/"lcl/verify.py"
CHECKER_SHA = "230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909"


def require(test, why):
    if not test:
        raise ValueError(why)


def unique_pairs(pairs):
    result = {}
    for key, val in pairs:
        require(key not in result, f"DUPLICATE_KEY {key}")
        result[key] = val
    return result


def load(path):
    def invalid(value):
        raise ValueError(f"NONFINITE_JSON {value}")
    return json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=unique_pairs, parse_constant=invalid)


def row_bytes(row):
    return (json.dumps(row, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def save(path, row):
    blob = row_bytes(row)
    with path.open("xb") as stream:
        stream.write(blob)
    require(path.read_bytes() == blob, f"WRITE_MISMATCH {path}")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def checker():
    source = CHECKER.read_bytes()
    require(sha256(source).hexdigest() == CHECKER_SHA, "STALE_ORIGINAL_CHECKER")
    module = types.ModuleType("unchanged_lcl_verify")
    exec(compile(source, str(CHECKER), "exec"), module.__dict__)
    return module


def weights(edges, labels):
    return tuple(abs(labels[u] - labels[v]) for u, v in edges)


def validated_labels(labels, n):
    require(len(labels) == n and all(type(x) is int for x in labels) and set(labels) == set(range(n)),
            "INVALID_VERTEX_BIJECTION")
    return tuple(labels)


def discrepancy(edge_weights, m):
    require(len(edge_weights) == m, "INVALID_WEIGHT_COUNT")
    occurrences = [0]*(m+1)
    for w in edge_weights:
        require(type(w) is int and 1 <= w <= m, "INVALID_WEIGHT")
        occurrences[w] += 1
    running = 0
    result = []
    for w in range(1, m+1):
        running += occurrences[w]-1
        result.append(running)
    return tuple(result)


def energy(d):
    return sum(abs(x) for x in d)


def indexed(graph):
    vertices = tuple(graph["vertices"])
    position = {v: i for i, v in enumerate(vertices)}
    edges = tuple((position[u], position[v]) for u, v in graph["edges"])
    return vertices, edges


def witnesses(row, labels, verify):
    names = row["original"]["vertices"]
    actual = dict(zip(names, labels, strict=True))
    reversed_map = {row["reversal"][name]: value for name, value in actual.items()}
    endpoint = verify.verify_certificate(row["original"], actual, row["digest"])
    reverse = verify.verify_certificate(row["reverse"], reversed_map, row["reverse_digest"])
    require(endpoint["valid"] and reverse["valid"], "UNVERIFIED_ORDINARY_ENDPOINT")
    return {"endpoint": endpoint, "reverse": reverse, "named_labels": actual, "reverse_labels": reversed_map}


class Moves:
    def __init__(self, edges, n):
        self.edges = edges
        self.pairs = tuple(combinations(range(n), 2))
        incident = [{i for i, edge in enumerate(edges) if v in edge} for v in range(n)]
        # Symmetric difference omits the shared edge, whose absolute weight is unchanged.
        self.affected = tuple(tuple(sorted(incident[x] ^ incident[y])) for x, y in self.pairs)

    def swap(self, labels, old, d, pair):
        x, y = self.pairs[pair]
        after = list(labels)
        after[x], after[y] = after[y], after[x]
        new = list(old)
        flux_delta = [0]*(len(old)+1)
        for edge_id in self.affected[pair]:
            u, v = self.edges[edge_id]
            w, w2 = old[edge_id], abs(after[u] - after[v])
            new[edge_id] = w2
            # D' − D adds one starting at w2 and subtracts one starting at w.
            flux_delta[w2-1] += 1
            flux_delta[w-1] -= 1
        scan = 0
        result = []
        for k, entry in enumerate(d):
            scan += flux_delta[k]
            result.append(entry+scan)
        return tuple(after), tuple(new), tuple(result)


def adjacency(graph):
    adj = {v: set() for v in graph["vertices"]}
    for u, v in graph["edges"]:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def core_sweep(graph):
    adj = adjacency(graph)
    core = {v for v, neighbors in adj.items() if len(neighbors) > 1}
    if not core:
        return {}
    branch = {v for v in core if len(adj[v] & core) > 1}
    spine_set = branch or {min(core)}
    ends = sorted(v for v in spine_set if len(adj[v] & spine_set) <= 1)
    require(bool(ends), "DISCONNECTED_CORE_SPINE")
    spine = []
    current = ends[0]
    while True:
        spine.append(current)
        more = adj[current] & (spine_set - set(spine))
        require(len(more) <= 1, "CORE_NOT_CATERPILLAR")
        if not more:
            break
        current = more.pop()
    require(set(spine) == spine_set, "INCOMPLETE_CORE_SPINE")
    s = len(core)-1
    labels = {spine[0]: 0}
    low, high = 1, s
    for j, host in enumerate(spine):
        neighbors = sorted((adj[host] & core) - spine_set)
        if j+1 < len(spine):
            neighbors.append(spine[j+1])
        for neighbor in neighbors:
            require(neighbor not in labels and low <= high, "CORE_SWEEP_REPEAT")
            if j % 2 == 0:
                labels[neighbor] = high
                high -= 1
            else:
                labels[neighbor] = low
                low += 1
    require(set(labels) == core and set(labels.values()) == set(range(s+1)), "INCOMPLETE_CORE_SWEEP")
    require(sorted(abs(labels[u]-labels[v]) for u, v in graph["edges"] if u in core and v in core)
            == list(range(1, s+1)), "CORE_SWEEP_NOT_GRACEFUL")
    return labels


def seed(graph, complement):
    names, edges = indexed(graph)
    g = core_sweep(graph)
    if not g:
        vector = tuple(range(len(names)))
        return {"core": {}, "groups": [], "labels": vector, "source_potentials": vector,
                "weights": weights(edges, vector), "discrepancy": (0,)*(len(names)-1),
                "H": 0, "delta": 0, "phi": 0}
    s = len(g)-1
    if complement:
        g = {v: s-k for v, k in g.items()}
    h, p = dict(g), dict(g)
    start = s+1
    groups = []
    adj = adjacency(graph)
    for host in sorted(g, key=g.get):
        leaves = sorted(adj[host] - g.keys())
        if leaves:
            groups.append({"host": host, "names": leaves, "start": start, "end": start+len(leaves)-1})
        for leaf in leaves:
            h[leaf], p[leaf] = start, start+g[host]
            start += 1
    vector = validated_labels([h[v] for v in names], len(names))
    potential = tuple(p[v] for v in names)
    m = len(edges)
    require(sorted(weights(edges, potential)) == list(range(1, m+1)), "SRC_NOT_EXACT_SPECTRUM")
    require(assigned_ranks(potential) == vector, "RANK_MISMATCH")
    ws = weights(edges, vector)
    d = discrepancy(ws, m)
    peak = m-max(ws)
    require(set(ws) == set(range(1, m-peak+1)) and max(d) == peak, "TAIL_IDENTITY_MISMATCH")
    require(energy(d) == sum(len(row["names"])*g[row["host"]] for row in groups), "SEED_ENERGY_MISMATCH")
    return {"core": g, "groups": groups, "labels": vector, "source_potentials": potential,
            "weights": ws, "discrepancy": d, "H": max(potential)-m, "delta": peak, "phi": energy(d)}


def assigned_ranks(potentials):
    require(len(set(potentials)) == len(potentials), "NONDISTINCT_SOURCE")
    ranks = {value: j for j, value in enumerate(sorted(potentials))}
    return tuple(ranks[x] for x in potentials)
