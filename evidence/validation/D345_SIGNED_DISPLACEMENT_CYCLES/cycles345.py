"""Bounded named rank, geometry, host-word and cycle traversal."""

from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
from struct import Struct
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "D337_CORE_FIBER_REPAIR"
sys.path.insert(0, str(PRIOR))
from fiber import require, save

KEYS = ("ranks", "frames", "maps", "states", "events")
CASE_CAP = dict(zip(KEYS, (5100, 25000, 3000000, 8000000, 13000000000)))
FIX_CAP = dict(zip(KEYS, (200, 500, 2000, 10000, 10000000)))
PHASE = dict(zip(KEYS, (12400, 101000, 6800000, 19000000, 30000000000)))
TRACE = Struct("<HHHB")
N, B, K, OWN = 1, 2, 4, 8


class Capped(Exception):
    pass


class Meter:
    def __init__(self, limits, out):
        self.limits = limits
        self.stop = out / "stop.request"
        self.counts = dict.fromkeys(KEYS, 0)
        self.poll = 0

    def add(self, key, events):
        self.poll += 1
        if (key in ("ranks", "frames") or not self.poll % 256) and self.stop.exists():
            raise Capped("native_stop")
        if self.counts[key] >= self.limits[key]:
            raise Capped(key)
        if self.counts["events"] + events > self.limits["events"]:
            raise Capped("events")
        self.counts[key] += 1
        self.counts["events"] += events


def graph_data(row, checker, *, max_pendants=5):
    neighbors = {}
    for side in ("original", "reverse"):
        graph = row[side]
        checked = checker.verify_graph(graph)
        require(checked["valid"] and 3 <= checked["n"] <= 12, "ORIGINAL_TREE")
        adj = {v: set() for v in graph["vertices"]}
        for u, v in graph["edges"]:
            adj[u].add(v)
            adj[v].add(u)
        spine = graph["spine"]
        require(spine and len(spine) == len(set(spine)) and all(v in adj for v in spine)
                and all(v in adj[u] for u, v in zip(spine, spine[1:])), "SPINE")
        radius = set(spine)
        for _ in range(2):
            radius |= {v for u in radius for v in adj[u]}
        require(radius == set(adj), "LOBSTER_RADIUS")
        neighbors[side] = adj
    old = neighbors["original"]
    names = tuple(row["core"])
    rev = row["reversal"]
    require(set(rev) == set(old) and set(rev.values()) == set(neighbors["reverse"])
            and len(rev) == len(neighbors["reverse"])
            and {frozenset((rev[u], rev[v])) for u, v in row["original"]["edges"]}
            == {frozenset(edge) for edge in row["reverse"]["edges"]}
            and [rev[u] for u in reversed(row["original"]["spine"])] == row["reverse"]["spine"],
            "LITERAL_REVERSAL")
    require(1 <= len(names) <= 7 and len(names) == len(set(names))
            and set(names) == {v for v in old if len(old[v]) > 1}, "ACTUAL_CORE")
    pos = {v: i for i, v in enumerate(names)}
    require({frozenset(e) for e in row["core_edges"]} ==
            {frozenset((u, v)) for u in names for v in old[u] if v in pos}, "CORE_INCIDENCES")
    leaves = [sorted(old[u] - set(names)) for u in names]
    require(all(type(q) is int for q in row["quota"]) and row["quota"] == list(map(len, leaves))
            and sum(row["quota"]) <= max_pendants, "ACTUAL_QUOTAS")
    edges = [(pos[u], pos[v]) for u, v in row["core_edges"]]
    return names, edges, leaves, len(old) - 1


def nested_edges(rank, core_edges):
    intervals = sorted((tuple(sorted((rank[u], rank[v]))) for u, v in core_edges),
                       key=lambda pair: pair[1] - pair[0])
    return intervals if all(a <= c and b >= d and (a, b) != (c, d)
                            for (c, d), (a, b) in zip(intervals, intervals[1:])) else None


def coordinate_sets(m, n):
    # All subsets starting at zero precede all subsets that only include m.
    for rest in combinations(range(1, m + 1), n - 1):
        yield (0, *rest)
    for rest in combinations(range(1, m), n - 1):
        yield (*rest, m)


def geometry(intervals, levels, m):
    core = set(levels)
    free = sorted(set(range(m + 1)) - core)
    cells = {}
    inverse = {}
    previous = None
    for j, (lo, hi) in enumerate(intervals):
        a, b = levels[lo], levels[hi]
        if previous is None:
            start, end, host = a, b, a
        elif a < previous[0]:
            start, end, host = a, previous[0], b
        else:
            start, end, host = previous[1], b, a
        for x in range(start + 1, end):
            d = abs(x - host)
            cells[x] = (j, host, d - (previous[1] - previous[0] if previous else 0))
            inverse[d] = x
        previous = (a, b)
    host = levels[-1] if levels[0] else levels[0]
    for x in range(levels[0]):
        cells[x] = (len(intervals), host, x)
        inverse[host - x] = x
    for x in range(levels[-1] + 1, m + 1):
        cells[x] = (len(intervals), host, x)
        inverse[x - host] = x
    expected = set(range(1, m + 1)) - {levels[r] - levels[l] for l, r in intervals}
    require(set(cells) == set(free) and set(inverse) == expected and len(inverse) == len(free),
            "CANONICAL_RESOURCE_INVENTORY")
    return free, cells, inverse


def greedy_signature(steps):
    """One declared greedy word, preserving the actual host-order colors."""
    if not steps or sum(d for d, _ in steps) or any(d == 0 for d, _ in steps):
        return None
    for mask in range(1, (1 << len(steps)) - 1):
        if sum(d for i, (d, _) in enumerate(steps) if mask & (1 << i)) == 0:
            return None
    pending = sorted(steps, key=lambda item: item[1])
    position = 0
    ordered = []
    while pending:
        i = next(i for i, (d, _) in enumerate(pending) if (d > 0) == (position <= 0))
        step = pending.pop(i)
        ordered.append(step)
        position += step[0]
    return tuple(ordered)


def classify(free, cells, inverse, coords, hosts):
    arcs = {x: (inverse[abs(x - coords[u])], u) for x, u in zip(free, hosts)}
    cycles = []
    k_ok, b_ok = True, True
    visited = set()
    for start in free:
        if start in visited:
            continue
        word, x = [], start
        while x not in visited:
            visited.add(x)
            y, u = arcs[x]
            j, anchor, t = cells[x]
            l, _, t_next = cells[y]
            word.append((x, y, u, j, l, t_next - t, (x > anchor) == (x > coords[u])))
            x = y
        require(x == start, "RESOURCE_NOT_PERMUTATION")
        own = all(j == l for _, _, _, j, l, _, _ in word)
        b_ok &= own
        if len(word) > 3:
            steps = tuple((d, u) for _, _, u, _, _, d, _ in word)
            sign_ok = own and all(pure for *_, pure in word)
            expected = greedy_signature(steps) if sign_ok else None
            k_ok &= expected is not None and any(steps == expected[i:] + expected[:i]
                                                for i in range(len(word)))
        cycles.append(word)
    return N | (B if b_ok else 0) | (K if k_ok else 0) | (OWN if k_ok and b_ok else 0), cycles


def witness(row, checker, names, leaves, coords, free, hosts, cycles, cursor):
    labels = dict(zip(names, coords))
    used = [0] * len(names)
    for x, host in zip(free, hosts):
        labels[leaves[host][used[host]]] = x
        used[host] += 1
    reverse = {row["reversal"][u]: x for u, x in labels.items()}
    require(checker.verify_certificate(row["original"], labels)["valid"] and
            checker.verify_certificate(row["reverse"], reverse)["valid"], "NAMED_WITNESS")
    weights = [abs(labels[u] - labels[v]) for u, v in row["original"]["edges"]]
    named_cycles = [[(x, y, names[u], j, l, d, pure) for x, y, u, j, l, d, pure in word]
                    for word in cycles]
    return {"labels": labels, "reverse": reverse, "weights": weights, "cursor": dict(cursor),
            "coordinates": coords, "free": free, "hosts": [names[u] for u in hosts], "cycles": named_cycles}


def run_case(row, out, checker, meter, *, mode="science", fixture_prefix=None):
    require(mode in ("science", "fixture") and (fixture_prefix is None or mode == "fixture"),
            "FIXTURE_PREFIX_SCIENCE")
    names, edges, leaves, m = graph_data(row, checker)
    classes = dict.fromkeys((0, 1, 3, 5, 15), 0)
    frame_classes = dict.fromkeys((0, 1, 3, 5, 7, 15), 0)
    witnesses = {}
    cursor = {"rank": 0, "frame": 0, "map": 0}
    n_internal, complete = 0, 0
    frame_digest, rank_digest = sha256(), sha256()
    status = "PROVISIONAL_COMPLETE" if mode == "science" else "FIXTURE_COMPLETE"
    reason = None
    with (out / "primary.bin").open("xb") as trace, (out / "ranks.bin").open("xb") as ranks:
        try:
            for ri, rank in enumerate(permutations(range(len(names)))):
                cursor.update(rank=ri, frame=0, map=0)
                if fixture_prefix is not None and ri >= fixture_prefix:
                    status = "FIXTURE_PREFIX"
                    break
                meter.add("ranks", 1000)
                intervals = nested_edges(rank, edges)
                rb = bytes([intervals is not None])
                ranks.write(rb)
                rank_digest.update(rb)
                if intervals is None:
                    continue
                n_internal += 1
                for fi, levels in enumerate(coordinate_sets(m, len(names))):
                    cursor.update(frame=fi, map=0)
                    meter.add("frames", 2400)
                    coords = tuple(levels[i] for i in rank)
                    free, cells, inverse = geometry(intervals, levels, m)
                    table = [[1 << abs(x - h) for h in coords] for x in free]
                    full = sum(1 << d for d in inverse)
                    remaining = row["quota"].copy()
                    active = [i for i, q in enumerate(remaining) if q]
                    hosts = []
                    flags = bytearray()
                    frame = 0

                    def explore(depth):
                        nonlocal frame
                        meter.add("states", 120)
                        if depth == len(free):
                            cursor["map"] = len(flags)
                            meter.add("maps", 3000)
                            mask = 0
                            for t, u in enumerate(hosts):
                                mask |= table[t][u]
                            flag = 0
                            if mask == full:
                                flag, words = classify(free, cells, inverse, coords, hosts)
                                if flag not in witnesses:
                                    witnesses[flag] = witness(row, checker, names, leaves, coords, free,
                                                              hosts, words, cursor)
                            classes[flag] += 1
                            frame |= flag
                            flags.append(flag)
                            return
                        for u in active:
                            if remaining[u]:
                                remaining[u] -= 1
                                hosts.append(u)
                                explore(depth + 1)
                                hosts.pop()
                                remaining[u] += 1

                    partial = False
                    try:
                        explore(0)
                    except Capped:
                        partial = True
                        cursor["map"] = len(flags)
                        raise
                    finally:
                        record = TRACE.pack(ri, fi, len(flags), frame | (128 if partial else 0)) + flags
                        trace.write(record)
                        frame_digest.update(record)
                    frame_classes[frame] += 1
                    complete += 1
        except Capped as error:
            status, reason = "INCOMPLETE", str(error)
    trace = out / "primary.bin"
    result = {"id": row["id"], "status": status, "counts": meter.counts,
              "nested_ranks": n_internal, "complete_frames": complete, "frame_classes": frame_classes,
              "classification": classes, "cursor": cursor if status == "INCOMPLETE" else None,
              "reason": reason, "trace_bytes": trace.stat().st_size, "trace_sha256": frame_digest.hexdigest(),
              "rank_sha256": rank_digest.hexdigest(), "witnesses": witnesses}
    save(out / "result.json", result)
    return result
