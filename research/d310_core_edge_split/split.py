"""Bounded quotient DFS, rank insertion, and exact two-host subset allocation."""
from itertools import combinations, permutations
from time import perf_counter, process_time

from lcl.verify import verify_certificate


class Cap(Exception):
    pass


class Guard:
    def __init__(self, meter, limits):
        self.meter = meter
        self.limits = limits
        self.counters = dict(events=0, nodes=0, generated=0, labels=0, pairs=0,
                             allocations=0, gaps=0, admissible=0, fixed_collisions=0,
                             row_rejects=0, completed=0, restricted_yes=0, full_yes=0, full_no=0, contrasts=0)
        self.at = {}
        self.clock_at = 0

    def tick(self, name="events", amount=1):
        cost = amount if name == "events" else amount + 1
        current = self.counters
        if name != "events" and current[name] + amount > self.limits.get(name, 10**15):
            raise Cap(name)
        if current["events"] + cost > self.limits["events"]:
            raise Cap("events")
        if current["events"] >= self.clock_at:
            self.clock_at = current["events"] + 1024
            if process_time() - self.meter.start_cpu >= self.limits["cpu_seconds"]:
                raise Cap("cpu_seconds")
            if perf_counter() - self.meter.start_wall >= self.limits["wall_seconds"]:
                raise Cap("wall_seconds")
        if name != "events":
            current[name] += amount
        current["events"] += cost
        self.meter.charge(cost)


def quotient_labels(g, guard):
    names = g["vertices"]
    n = len(names)
    neighbors = {v: set() for v in names}
    guard.tick(amount=4 * n)
    for u, v in g["edges"]:
        guard.tick(amount=4)
        neighbors[u].add(v)
        neighbors[v].add(u)
    remaining = set(names)
    order = []
    connected = set()
    while remaining:
        guard.tick(amount=4 * len(remaining))
        v = min(remaining, key=lambda x: (x not in connected, -len(neighbors[x]), x))
        remaining.remove(v)
        connected.update(neighbors[v])
        order.append(v)
    parents = {}
    for i, v in enumerate(order):
        guard.tick(amount=3 * i + 2)
        parents[v] = [u for u in order[:i] if u in neighbors[v]]
    labels = {}
    holders = [None] * n

    def dfs(i, used, weights):
        guard.at = {"phase": "quotient", "depth": i, "labels": labels}
        guard.tick("nodes")
        if i == n:
            guard.tick("labels")
            guard.tick(amount=n)
            yield labels.copy()
            return
        v = order[i]
        for x in range(n):
            guard.at = {"phase": "quotient", "depth": i, "vertex": v,
                        "attempt_label": x, "labels": labels}
            guard.tick(amount=4)
            bit = 1 << x
            if used & bit:
                continue
            if x in (0, n - 1) and holders[n - 1 - x] is not None:
                if holders[n - 1 - x] not in neighbors[v]:
                    continue
            new_weights = weights
            for u in parents[v]:
                guard.tick(amount=4)
                difference = 1 << abs(labels[u] - x)
                if difference & new_weights:
                    break
                new_weights |= difference
            else:
                guard.tick("generated")
                labels[v] = x
                holders[x] = v
                yield from dfs(i + 1, used | bit, new_weights)
                holders[x] = None
                del labels[v]

    guard.tick("generated")
    yield from dfs(0, 0, 0)


def gap_menu(stream, labels, guard):
    edge_count = len(labels)
    intervals = {}
    for x, y in stream["quotient"]["edges"]:
        guard.tick(amount=4)
        if stream["w"] in (x, y):
            continue
        lo, hi = sorted((labels[x], labels[y]))
        intervals[hi - lo] = ((1 << (hi - lo)) - 1) << (lo + 1)
    forbidden = 0
    for d, mask in intervals.items():
        guard.tick(amount=4)
        if d + 1 in intervals:
            forbidden |= mask & ~intervals[d + 1]
    return forbidden, edge_count


def allocate(R, D, a, b, qa, guard):
    qb = len(R) - qa
    by_side = ({}, {})
    union = set()
    for x in R:
        guard.tick(amount=9)
        for i, (host, quota) in enumerate(((a, qa), (b, qb))):
            w = abs(x - host)
            if quota and w in D:
                by_side[i][x] = w
                union.add(w)
        if all(x not in side for side in by_side):
            guard.tick("row_rejects")
            return None
    if union != D or len(by_side[0]) < qa or len(by_side[1]) < qb:
        guard.tick("row_rejects")
        return None
    for values in combinations(R, qa):
        guard.at["subset"] = values
        guard.tick("allocations")
        guard.tick(amount=3 * len(R) + 1)
        left = set(values)
        weights = set()
        for x in R:
            w = by_side[0 if x in left else 1].get(x)
            if w is None or w in weights:
                break
            weights.add(w)
        else:
            if weights == D:
                return values
    return None


def split(row, stream, labels, guard, mode, forbidden, only_gap=None):
    """A full all-gap pass is called only after exact restricted failure."""
    guard.at = {"phase": mode, "step": "fixed-edge prelude",
                "ordinal": guard.counters["labels"], "quotient": labels}
    u, v = stream["hosts"]
    w = stream["w"]
    merged = stream["merged_leaves"]
    released = {w, *merged}
    n = len(labels)
    guard.tick(amount=5 * n)
    fixed_edges = [edge for edge in row["original"]["edges"] if not released.intersection(edge)]
    # w is fresh; only the merged leaves occur in the original edge filter.
    for p in (range(n + 1) if only_gap is None else (only_gap,)):
        guard.at = {"phase": mode, "ordinal": guard.counters["labels"],
                    "quotient": labels, "gap": p}
        guard.tick("gaps")
        if (forbidden >> p) & 1:
            continue
        guard.tick("admissible")
        guard.tick(amount=5 * n)
        shifted = {x: y + (y >= p) for x, y in labels.items()}
        base = {x: y for x, y in shifted.items() if x not in released}
        pool = tuple(sorted((p, *(shifted[x] for x in (w, *merged)))))
        pinned = ((p, shifted[w]), (shifted[w], p))
        pairs = pinned if mode == "restricted" else permutations(pool, 2)
        for a, b in pairs:
            guard.at.pop("subset", None)
            guard.at["pair"] = (a, b)
            # The full pass follows an exactly completed restricted failure.
            if mode == "full" and (a, b) in pinned and only_gap is None:
                guard.tick()
                continue
            guard.tick("pairs")
            guard.tick(amount=4 * len(fixed_edges) + n)
            base[u], base[v] = a, b
            weights = {abs(base[x] - base[y]) for x, y in fixed_edges}
            if len(weights) != len(fixed_edges):
                guard.tick("fixed_collisions")
                continue
            labels_left = tuple(x for x in pool if x not in (a, b))
            D = set(range(1, n + 1)) - weights
            left = allocate(labels_left, D, a, b, len(row["pools"][u]), guard)
            if left is None:
                continue
            guard.tick(amount=5 * n)
            cert = base | dict(zip(row["pools"][u], left, strict=True))
            cert.update(zip(row["pools"][v], (x for x in labels_left if x not in left), strict=True))
            return {"gap": p, "pair": [a, b], "residual_labels": list(labels_left),
                    "residual_differences": sorted(D), "u_labels": list(left),
                    "fixed_differences": sorted(weights), "labels": cert}
    return None


def checked(graph, labels, digest, guard):
    guard.tick(amount=30 * len(graph["vertices"]) + 50)
    guard.meter.named += 1
    if not verify_certificate(graph, labels, digest)["valid"]:
        raise ValueError("protected checker rejected an exact named certificate")


def search(row, stream, meter, limits):
    guard = Guard(meter, limits)
    kept = {}
    result = {"original": row["id"], "original_digest": row["original_digest"],
              "stream": stream["id"], "quotient_digest": stream["digest"], "records": kept}
    source = quotient_labels(stream["quotient"], guard)
    try:
        for f in source:
            guard.at = {"phase": "gap-screen", "ordinal": guard.counters["labels"], "quotient": f}
            start = dict(guard.counters)
            forbidden, n = gap_menu(stream, f, guard)
            r = split(row, stream, f, guard, "restricted", forbidden)
            full = r if r is not None else split(row, stream, f, guard, "full", forbidden)
            scope = "positive" if full is not None else "negative"
            new = scope not in kept or (r is None and full is not None and "contrast" not in kept)
            if new:
                guard.at = {"phase": "checking selected record", "ordinal": guard.counters["labels"],
                            "quotient": f, "scope": scope,
                            "gap": None if full is None else full["gap"],
                            "pair": None if full is None else full["pair"]}
                checked(stream["quotient"], f, stream["digest"], guard)
                if full is not None:
                    cert = full["labels"]
                    reverse = {row["reverse_map"][v]: n - x for v, x in cert.items()}
                    checked(row["original"], cert, row["original_digest"], guard)
                    checked(row["reverse"], reverse, row["reverse_digest"], guard)
                    full["reverse_labels"] = reverse
                ev = {"ordinal": guard.counters["labels"], "quotient": f,
                      "restricted": r is not None, "full": full, "forbidden_mask": forbidden,
                      "counts": {k: guard.counters[k] - start[k] for k in start}}
                kept.setdefault(scope, ev)
                if r is None and full is not None:
                    kept.setdefault("contrast", ev)
            guard.counters["completed"] += 1
            guard.counters["restricted_yes"] += r is not None
            guard.counters["full_yes"] += full is not None
            guard.counters["full_no"] += full is None
            guard.counters["contrasts"] += r is None and full is not None
            if "positive" in kept and "negative" in kept:
                result["termination"] = "both retained"
                break
        else:
            result["termination"] = "quotient traversal returned"
    except Cap as cap:
        result["termination"] = "INCOMPLETE"
        result["cap"] = str(cap)
        result["interrupted"] = guard.at
    result["counters"] = guard.counters
    return result
