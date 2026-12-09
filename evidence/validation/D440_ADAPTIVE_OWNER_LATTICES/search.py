"""Direct exact D440 paired owner comparison on frozen named trees and parity bases."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
import ctypes as C
from ctypes import wintypes as W
from fractions import Fraction
import fractions
from functools import reduce
from hashlib import sha256
from itertools import combinations
import json
from math import ceil, gcd, prod
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))
from lcl.model import graph_digest
from lcl.verify import verify_certificate, verify_graph

LIMITS = {
    "events": 200_000, "matrix": 2_048, "sources": 4_096, "pairs": 20_000,
    "cpu": 120, "elapsed": 300, "memory": 512 * 1024**2, "output": 256 * 1024,
    "coarse": 32, "retained_maps": 256, "holdout_maps": 32, "depth": 2,
    "compact_maps": 4, "beam": 4, "aggregate_events": 35_200_000,
    "aggregate_matrix": 360_448, "aggregate_sources": 720_896,
    "aggregate_pairs": 3_520_000, "aggregate_cpu": 21_120,
    "aggregate_elapsed": 52_800, "aggregate_output": 64 * 1024**2,
}
COUNTERS = ("events", "matrix", "sources", "pairs")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, ensure_ascii=False) + "\n"


def write_once(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(canonical(value))


def adjacent(graph):
    result = {v: set() for v in graph["vertices"]}
    for a, b in graph["edges"]:
        result[a].add(b)
        result[b].add(a)
    return result


def binding():
    return {
        "source_sha256": digest(HERE),
        "model_sha256": digest(REPO / "lcl" / "model.py"),
        "checker_sha256": digest(REPO / "lcl" / "verify.py"),
        "package_sha256": digest(REPO / "lcl" / "__init__.py"),
        "fraction_sha256": digest(fractions.__file__),
        "ctypes_sha256": digest(C.__file__),
        "subprocess_sha256": digest(subprocess.__file__),
        "python_exe_sha256": digest(sys.executable),
        "python_dll_sha256": digest(Path(sys.base_prefix) /
            f"python{sys.version_info.major}{sys.version_info.minor}.dll"),
        "python_version": sys.version,
        "python_isolated": sys.flags.isolated,
        "python_no_bytecode": sys.dont_write_bytecode,
        "platform": sys.platform,
        "architecture_bits": 8 * C.sizeof(C.c_void_p),
        "arithmetic": "python integer and standard-library Fraction",
    }


def rooting(graph, root):
    near = adjacent(graph)
    parent = {root: None}
    depth = {root: 0}
    queue = deque([root])
    while queue:
        vertex = queue.popleft()
        children = near[vertex] - parent.keys()
        for child in sorted(children, key=lambda v: (-len(near[v]), v)):
            parent[child] = vertex
            depth[child] = depth[vertex] + 1
            queue.append(child)
    return parent, depth


def verify_seed(graph, root, h, parent=None, owner=None, levels=None):
    positive = set(h.values()) - {0}
    if not (set(h) == set(graph["vertices"]) and h[root] == 0
            and len(positive) == len(h) - 1 and all(x > 0 for x in positive)):
        return False
    differences = [_difference(h, a, b) for a, b in graph["edges"]]
    if Counter(differences) != Counter(positive):
        return False
    if parent is not None:
        for child, before in parent.items():
            if before is None:
                continue
            sign = 1 if levels[child] > levels[before] else -1
            if h[child] - h[before] != sign * h[owner[child]]:
                return False
    return True


def _difference(h, a, b):
    return abs(h[a] - h[b])


class IO_COUNTERS(C.Structure):
    _fields_ = [(name, C.c_ulonglong) for name in (
        "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
        "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class BASIC_LIMITS(C.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", C.c_longlong), ("PerJobUserTimeLimit", C.c_longlong),
        ("LimitFlags", W.DWORD), ("MinimumWorkingSetSize", C.c_size_t),
        ("MaximumWorkingSetSize", C.c_size_t), ("ActiveProcessLimit", W.DWORD),
        ("Affinity", C.c_size_t), ("PriorityClass", W.DWORD), ("SchedulingClass", W.DWORD),
    ]


class EXTENDED_LIMITS(C.Structure):
    _fields_ = [
        ("BasicLimitInformation", BASIC_LIMITS), ("IoInfo", IO_COUNTERS),
        ("ProcessMemoryLimit", C.c_size_t), ("JobMemoryLimit", C.c_size_t),
        ("PeakProcessMemoryUsed", C.c_size_t), ("PeakJobMemoryUsed", C.c_size_t),
    ]


def native_limits():
    if sys.platform != "win32":
        raise RuntimeError("D440's executed resource-control scope is Windows")
    kernel = C.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateJobObjectW
    create.argtypes = [C.c_void_p, W.LPCWSTR]
    create.restype = W.HANDLE
    configure = kernel.SetInformationJobObject
    configure.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD]
    configure.restype = W.BOOL
    assign = kernel.AssignProcessToJobObject
    assign.argtypes = [W.HANDLE, W.HANDLE]
    assign.restype = W.BOOL
    current = kernel.GetCurrentProcess
    current.argtypes = []
    current.restype = W.HANDLE
    query = kernel.QueryInformationJobObject
    query.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD, C.POINTER(W.DWORD)]
    query.restype = W.BOOL
    job = create(None, None)
    if not job:
        raise C.WinError(C.get_last_error())
    value = EXTENDED_LIMITS()
    # Active process count, per-process user time, process memory and kill on close.
    value.BasicLimitInformation.LimitFlags = 0x8 | 0x2 | 0x100 | 0x2000
    value.BasicLimitInformation.ActiveProcessLimit = 1
    value.BasicLimitInformation.PerProcessUserTimeLimit = LIMITS["cpu"] * 10_000_000
    value.ProcessMemoryLimit = LIMITS["memory"]
    if not configure(job, 9, C.byref(value), C.sizeof(value)):
        raise C.WinError(C.get_last_error())
    if not assign(job, current()):
        raise C.WinError(C.get_last_error())
    result = EXTENDED_LIMITS()
    if not query(job, 9, C.byref(result), C.sizeof(result), None):
        raise C.WinError(C.get_last_error())
    basic = result.BasicLimitInformation
    if ((basic.LimitFlags & value.BasicLimitInformation.LimitFlags)
            != value.BasicLimitInformation.LimitFlags
            or result.ProcessMemoryLimit != LIMITS["memory"]
            or basic.ActiveProcessLimit != 1
            or basic.PerProcessUserTimeLimit != LIMITS["cpu"] * 10_000_000):
        raise RuntimeError("queried containment limits do not match admission")
    return {"memory": result.ProcessMemoryLimit,
            "user_cpu_100ns": basic.PerProcessUserTimeLimit,
            "active_process_limit": basic.ActiveProcessLimit,
            "flags": basic.LimitFlags}


class Incomplete(Exception):
    pass


class Budget:
    def __init__(self, limits=LIMITS):
        self.limits = limits
        self.counts = dict.fromkeys(COUNTERS, 0)
        self.start = time.monotonic()
        self.cpu_start = time.process_time()

    def elapsed(self):
        return time.monotonic() - self.start

    def cpu(self):
        return time.process_time() - self.cpu_start

    def check(self):
        if self.elapsed() >= self.limits["elapsed"] - 2:
            raise Incomplete("elapsed")
        if self.cpu() >= self.limits["cpu"] - 1:
            raise Incomplete("cpu")

    def charge(self, counter="events"):
        self.check()
        counters = ("events",) if counter == "events" else ("events", counter)
        for key in counters:
            if self.counts[key] >= self.limits[key]:
                raise Incomplete(key)
        for key in counters:
            self.counts[key] += 1


def coarse_stream(parent, cap, budget):
    root = next(iter(parent))
    names = list(parent)[1:]
    levels = {root: 0}
    balance = [0] * (cap + 1)

    def assign(i):
        if i == len(names):
            if any(balance):
                raise AssertionError("coarse balance invariant")
            yield levels.copy()
            return
        v = names[i]
        before = levels[parent[v]]
        remaining = len(names) - i - 1
        for level in range(1, cap + 1):
            budget.charge()
            if level == before:
                continue
            difference = abs(level - before)
            balance[level] -= 1
            balance[difference] += 1
            if sum(max(0, delta) for delta in balance) <= remaining:
                levels[v] = level
                yield from assign(i + 1)
                del levels[v]
            balance[difference] -= 1
            balance[level] += 1

    yield from assign(0)


def owner_classes(parent, levels):
    root = next(iter(parent))
    if set(parent) != set(levels) or levels[root] != 0:
        raise ValueError("coarse coordinates do not match actual base")
    fixed = {}
    edges = defaultdict(list)
    stock = defaultdict(list)
    for child in sorted(set(parent) - {root}):
        host = parent[child]
        weight = abs(levels[child] - levels[host])
        if levels[child] <= 0 or weight <= 0:
            raise ValueError("coarse values must be positive and separate actual incidences")
        if host == root:
            fixed[child] = child
        else:
            edges[weight].append(child)
            stock[levels[child]].append(child)
    if {k: len(v) for k, v in edges.items()} != {k: len(v) for k, v in stock.items()}:
        raise ValueError("coarse inventory defects")
    return fixed, edges, stock


def lex_owners(fixed, edges, stock, budget):
    # Edge names, followed by owner names, are the literal lexicographic order.
    order = sorted((child, level) for level, names in edges.items() for child in names)
    owner = fixed.copy()
    occupied = set()

    def assign(i):
        if i == len(order):
            yield owner.copy()
            return
        child, level = order[i]
        for w in stock[level]:
            budget.charge()
            if w in occupied:
                continue
            owner[child] = w
            occupied.add(w)
            yield from assign(i + 1)
            occupied.remove(w)
            del owner[child]

    yield from assign(0)


def reduced_system(parent, levels, owner):
    root = next(iter(parent))
    if (set(owner) != set(parent) - {root} or set(owner.values()) != set(owner)
            or any((parent[v] == root and w != v)
                   or abs(levels[v] - levels[parent[v]]) != levels[w]
                   for v, w in owner.items())):
        raise ValueError("named owner bijection does not match actual coarse differences")
    by_high = defaultdict(list)
    for edge in sorted(owner):
        u = parent[edge]
        if u == root:
            continue
        high, low = (u, edge) if levels[u] > levels[edge] else (edge, u)
        by_high[high].append((edge, low, owner[edge]))
    sources = sorted(set(owner) - by_high.keys())
    positions = {v: i for i, v in enumerate(sources)}
    count = len(sources)
    forms = {}
    definitions = {}
    for high in sorted(owner, key=lambda v: (levels[v], v)):
        if high in positions:
            forms[high] = [int(positions[high] == i) for i in range(count)]
        else:
            edge, low, w = by_high[high][0]
            definitions[high] = edge
            forms[high] = [a + b for a, b in zip(forms[low], forms[w])]
    surplus = []
    for high in sorted(by_high):
        for edge, low, w in by_high[high][1:]:
            row = [a - b - c for a, b, c in zip(forms[high], forms[low], forms[w])]
            surplus.append({"edge": edge, "coefficients": row})
    return sources, forms, definitions, surplus


def echelon_basis(rows, columns):
    """Select literal independent rows and produce a Cramer basis."""
    matrix = [[Fraction(value) for value in row] for row in rows]
    identities = list(range(len(rows)))
    pivots = []
    determinant = Fraction(1)
    for j in range(columns):
        i = len(pivots)
        k = next((k for k in range(i, len(matrix)) if matrix[k][j]), None)
        if k is None:
            continue
        identities[k], identities[i] = identities[i], identities[k]
        matrix[k], matrix[i] = matrix[i], matrix[k]
        pivot = matrix[i][j]
        determinant *= pivot
        matrix[i] = [value / pivot for value in matrix[i]]
        for k in range(i + 1, len(matrix)):
            factor = matrix[k][j]
            if factor:
                matrix[k] = [a - factor * b for a, b in zip(matrix[k], matrix[i])]
        pivots.append(j)
    if determinant.denominator != 1:
        raise AssertionError("nonintegral pivot minor")
    determinant = abs(determinant.numerator)
    free = [j for j in range(columns) if j not in pivots]
    basis = []
    for j in free:
        vector = [Fraction(0)] * columns
        vector[j] = Fraction(determinant)
        for i, pivot in reversed(list(enumerate(pivots))):
            vector[pivot] = -sum(a * b for a, b in zip(matrix[i], vector))
        if any(x.denominator != 1 for x in vector):
            raise AssertionError("Cramer vector does not clear the pivot minor")
        basis.append([x.numerator for x in vector])
    return identities[:len(pivots)], pivots, determinant, free, basis


def column_bound(rows, names, charge):
    """Select row signs and charge exceptional columns by their 1-norms."""
    forest = list(range(len(rows)))
    signs = [1] * len(rows)
    exceptions = []

    def find(i):
        sign = 1
        while forest[i] != i:
            sign *= signs[i]
            i = forest[i]
        return i, sign

    for j, name in enumerate(names):
        charge()
        entries = [(i, row[j]) for i, row in enumerate(rows) if row[j]]
        if len(entries) > 2 or any(abs(value) != 1 for _, value in entries):
            exceptions.append({"column": name, "norm": sum(abs(v) for _, v in entries)})
        elif len(entries) == 2:
            (i, a), (k, b) = entries
            r, s = find(i)
            t, u = find(k)
            relation = -a * b * s * u
            if r != t:
                forest[r] = t
                signs[r] = relation
            elif relation != 1:
                exceptions.append({"column": name, "norm": 2})
    return [find(i)[1] for i in range(len(rows))], exceptions, prod(x["norm"] for x in exceptions)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def lift_exclusions(pairs, projected, constant, dimension):
    """Avoid the affine equality of each pair at its last active coefficient."""
    last = defaultdict(list)
    for u, v in pairs:
        diff = [a - b for a, b in zip(projected[u], projected[v])]
        index = next((i for i in reversed(range(dimension)) if diff[i]), None)
        if index is None:
            if constant[u] == constant[v]:
                raise AssertionError("inseparable affine equality")
            continue
        last[index].append((diff, constant[u] - constant[v]))
    chosen = []
    for i in range(dimension):
        forbidden = {
            Fraction(-offset - sum(x * y for x, y in zip(chosen, diff)), diff[i])
            for diff, offset in last[i]
        }
        chosen.append(next(k for k in range(len(last[i]) + 1) if k not in forbidden))
    return chosen


def seed_metrics(labels, removed, root):
    H = max(labels.values())
    p = min(value for value in labels.values() if value > 0)
    half_quota = {host: len(names) // 2 for host, names in removed.items()
                  if host != root and names}
    load = sum((Fraction(k, labels[u]) for u, k in half_quota.items()), Fraction())
    E = 2 * sum(half_quota.values())
    b = len(labels) - 1
    return {
        "height": H, "minimum": p, "ratio": str(Fraction(H, p)),
        "weighted_reciprocal_height": str(H * load), "reciprocal_load": str(load),
        "sum_reciprocal_height": str(sum(Fraction(H, x) for x in labels.values() if x)),
        "d300_sufficient_height": 2 * H * (ceil(load) + 2) if E else H,
        "reservoir_sufficient_height": ceil(H + Fraction(H, p) * (2 * b + 2 * E + 1))
        if E else H,
    }


def check_basis_bound(raw, determinant, basis, bound):
    if (bound < determinant
            or any(abs(x) > bound for vector in basis for x in vector)
            or any(dot(row, vector) for row in raw for vector in basis)):
        raise AssertionError("independent minor bound or basis check failed")


def evaluate(graph, parent, levels, owner, removed, budget, provenance):
    budget.charge("matrix")
    root = next(iter(parent))
    sources, forms, definitions, surplus = reduced_system(parent, levels, owner)
    positive = sorted(owner)
    source_levels = [levels[u] for u in sources]
    L = max(levels.values())
    raw = [row["coefficients"] for row in surplus]
    if (any(dot(forms[u], source_levels) != levels[u] for u in positive)
            or any(dot(row, source_levels) or sum(abs(x) for x in row) > 2 * L
                   for row in raw)):
        raise AssertionError("invalid additive reduction")
    independent, pivots, determinant, free, basis = echelon_basis(raw, len(sources))
    row_signs, exceptions, bound = column_bound([raw[i] for i in independent], sources,
                                                 budget.charge)
    check_basis_bound(raw, determinant, basis, bound)
    projected = {u: [dot(forms[u], vector) for vector in basis] for u in positive}
    pairs = list(combinations(positive, 2))
    collisions = [(u, v) for u, v in pairs if projected[u] == projected[v]]
    result = {
        "levels": levels, "owner": owner, "provenance": provenance, "sources": sources,
        "definitions": definitions, "forms": forms, "surplus": surplus,
        "independent": independent, "pivots": pivots, "free_indices": free,
        "row_signs": row_signs, "exceptions": exceptions, "minor_bound": bound,
        "pivot_determinant": determinant, "basis": basis, "collisions": collisions,
    }
    if collisions:
        return result
    Q = len(pairs)
    scale = 2 * Q * bound + 1
    intercept = {u: scale * levels[u] for u in positive}
    coefficients = lift_exclusions(pairs, projected, intercept, len(basis))
    theorem = {u: intercept[u] + dot(coefficients, projected[u]) for u in positive}
    theorem[root] = 0
    if (not verify_seed(graph, root, theorem, parent, owner, levels)
            or max(theorem.values()) > (3 * Q * bound + 1) * L
            or min(theorem[u] for u in positive) < Q * bound + 1):
        raise AssertionError("global bounded lift check failed")

    # Also compare shorter attained lifts, keeping the proved bound separate.
    primitive = [[x // reduce(gcd, col) for x in col] for col in basis]
    projected_short = {u: [dot(forms[u], col) for col in primitive] for u in positive}
    tied = [(u, v) for u, v in pairs if levels[u] == levels[v]]
    short = lift_exclusions(tied, projected_short, dict.fromkeys(positive, 0), len(basis))
    z = {u: dot(short, projected_short[u]) for u in positive}
    z[root] = 0
    candidates = [theorem]
    unequal = sorted((u, v) for u in parent for v in parent if levels[u] < levels[v])
    for orientation in (1, -1):
        anchor = 1 + max([0] + [orientation * (z[u] - z[v]) // (levels[v] - levels[u])
                                for u, v in unequal])
        h = {u: anchor * levels[u] + orientation * z[u] for u in parent}
        divisor = reduce(gcd, h.values())
        candidates.append({u: x // divisor for u, x in h.items()})
    selected = min(candidates, key=lambda h: max(h.values()))
    if not verify_seed(graph, root, selected, parent, owner, levels):
        raise AssertionError("shorter attained lift violates physical signed inventories")
    return {**result, "labels": selected, **seed_metrics(selected, removed, root),
            "theorem_lift": {"labels": theorem, "coefficients": coefficients,
                             "scale": scale, "Q": Q, **seed_metrics(theorem, removed, root)}}


def quality(record):
    return (
        record["minor_bound"], record["height"], record["d300_sufficient_height"],
        Fraction(record["weighted_reciprocal_height"]),
        tuple(sorted(record["levels"].items())), tuple(sorted(record["owner"].items())),
    )


def adaptive_quality(record):
    return (len(record["collisions"]), len(record["exceptions"]), record["minor_bound"],
            record.get("height", float("inf")), tuple(sorted(record["owner"].items())))


def swap_moves(edges, parent, current, budget):
    collisions = {u for pair in current["collisions"] for u in pair}
    exceptional = {x["column"] for x in current["exceptions"]}
    implicated = {u for u, vector in current["forms"].items()
                  if any(x and v in exceptional for x, v in zip(vector, current["sources"]))}
    owner = current["owner"]
    scored = []
    for same_class in edges.values():
        for a, b in combinations(same_class, 2):
            budget.charge()
            affected = {owner[a], owner[b], a, b, parent[a], parent[b]}
            score = (-(int(owner[a] in collisions) + int(owner[b] in collisions)),
                     -len(collisions & affected), -len(implicated & affected))
            scored.append((score, a, b))
    return [(a, b) for _, a, b in sorted(scored)]


def swapped(owner, move):
    a, b = move
    new = owner.copy()
    new[a], new[b] = new[b], new[a]
    return new


def owner_menu(graph, parent, levels, removed, mode, control, coarse_index, limit,
               record, budget):
    fixed, edges, stock = owner_classes(parent, levels)
    lex = lex_owners(fixed, edges, stock, budget)
    metadata = {"levels": levels, "maps": 0, "separating": 0,
                "depth_counts": [0, 0, 0], "subcap": limit, "scope": "started"}
    record["coarse"].append(metadata)
    seen = set()

    def visit(owner, moves, origin):
        key = tuple(sorted(owner.items()))
        if key in seen:
            return None
        value = evaluate(graph, parent, levels, owner, removed, budget,
                         {"coarse_index": coarse_index, "swaps": moves, "origin": origin})
        seen.add(key)
        metadata["maps"] += 1
        metadata["depth_counts"][len(moves)] += 1
        bound_min = min(metadata.get("minimum_minor_bound", value["minor_bound"]),
                        value["minor_bound"])
        metadata["minimum_minor_bound"] = bound_min
        if value["collisions"]:
            if record["first_nonseparable"] is None:
                record["first_nonseparable"] = value
        else:
            metadata["separating"] += 1
            best = min(metadata.get("best_height", value["height"]), value["height"])
            metadata["best_height"] = best
            record["promising"].append(value)
            record["promising"].sort(key=quality)
            del record["promising"][LIMITS["compact_maps"]:]
        return value

    initial = next(lex) if control is None else control
    origin = "lex_initial" if control is None else "retained_control"
    first = visit(initial, [], origin)
    metadata["initial_owner"] = initial
    if control is not None:
        record["retained_control"] = first
    if mode == "lex":
        while len(seen) < limit:
            owner = next(lex, None)
            if owner is None:
                metadata["scope"] = "lex_exhausted"
                return
            visit(owner, [], "lex")
        metadata["scope"] = "lex_subcap"
        return

    first_moves = swap_moves(edges, parent, first, budget)
    hop_slots = (limit - 1) // 2
    frontier = []
    for move in first_moves[:hop_slots]:
        candidate = visit(swapped(initial, move), [move], "adaptive")
        if candidate is not None:
            frontier.append(candidate)
    del first
    frontier.sort(key=adaptive_quality)
    metadata["first_hop_options"] = len(first_moves)
    metadata["depth_two_parents"] = min(len(frontier), LIMITS["beam"])
    children = [(node, iter(swap_moves(edges, parent, node, budget)))
                for node in frontier[:LIMITS["beam"]]]
    while children and len(seen) < limit:
        active = []
        for node, moves in children:
            if len(seen) == limit:
                break
            move = next(moves, None)
            if move is None:
                continue
            visit(swapped(node["owner"], move), node["provenance"]["swaps"] + [move],
                  "adaptive")
            active.append((node, moves))
        children = active
    metadata["scope"] = "adaptive_subcap" if len(seen) == limit else "adaptive_beam_finished"


def restore_pairs(original, root, removed, seed, budget):
    """Exact local unscaled pair search, maintaining literal unused ranks."""
    m = len(original["edges"])
    if max(seed.values()) > m:
        return None
    labels = seed.copy()
    used = set(labels.values())
    quotas = [(host, names) for host, names in removed.items() if host != root and names]
    quotas.sort(key=lambda item: (labels[item[0]], item[0]))
    slots = [(host, a, b, i == 0) for host, names in quotas
             for i, (a, b) in enumerate(zip(names[::2], names[1::2], strict=True))]
    pairs = []

    def place(i, lower_min):
        if i == len(slots):
            fill = sorted(set(range(m + 1)) - used)
            certificate = labels | dict(zip(removed.get(root, ()), fill, strict=True))
            if not verify_certificate(original, certificate, graph_digest(original))["valid"]:
                raise AssertionError("unscaled original failed unchanged checker")
            return {"original_labels": certificate, "pair_placement": pairs.copy()}
        host, a, b, first = slots[i]
        center = labels[host]
        for lo in range(1 if first else lower_min, (center + 1) // 2):
            budget.charge("pairs")
            hi = center - lo
            if lo in used or hi in used:
                continue
            labels[a], labels[b] = lo, hi
            used.update((lo, hi))
            pairs.append({"host": host, "names": [a, b], "values": [lo, hi]})
            found = place(i + 1, lo + 1)
            if found:
                return found
            pairs.pop()
            used.difference_update((lo, hi))
            del labels[a], labels[b]
        return None

    return place(0, 1)


def compact_sources(candidate, m, budget):
    """Enumerate the actual integer free coordinates with safe range pruning."""
    positive = sorted(candidate["forms"])
    vectors = candidate["basis"]
    denominator = candidate["pivot_determinant"]
    nums = [[dot(candidate["forms"][u], col) for u in positive] for col in vectors]
    size = len(nums)
    count = len(positive)
    floors = [[0] * count for _ in range(size + 1)]
    ceilings = [[0] * count for _ in range(size + 1)]
    for i in reversed(range(size)):
        floors[i] = [a + min(c, m * c) for a, c in zip(floors[i+1], nums[i])]
        ceilings[i] = [a + max(c, m * c) for a, c in zip(ceilings[i+1], nums[i])]
    source_vector = []

    def select(i, sums):
        if i == size:
            if any(x % denominator for x in sums) or len(set(sums)) != count:
                yield None
                return
            yield dict(zip(positive, (x // denominator for x in sums))), source_vector.copy()
            return
        for x in range(1, m + 1):
            complete = i + 1 == size
            budget.charge("sources" if complete else "events")
            current = [a + c * x for a, c in zip(sums, nums[i])]
            if any(total + lo > m * denominator or total + hi < denominator
                   for total, lo, hi in zip(current, floors[i+1], ceilings[i+1])):
                if complete:
                    yield None
                continue
            source_vector.append(x)
            yield from select(i + 1, current)
            source_vector.pop()

    yield from select(0, [0] * count)


def compact_phase(base, original, root, parent, removed, record, budget):
    m = len(original["edges"])
    record["compact_certificate"] = None
    for i, candidate in enumerate(record["promising"]):
        start = budget.counts["sources"]
        pair_start = budget.counts["pairs"]
        # Split the remaining source-trial allowance over the remaining selected maps.
        cap = ((budget.limits["sources"] - start)
               // (len(record["promising"]) - i))
        info = {"source_slice": cap, "status": "started"}
        candidate["compact"] = info
        if record["compact_certificate"] is not None:
            info["status"] = "unentered_after_positive"
            continue
        try:
            seeds = compact_sources(candidate, m, budget)
            initial = candidate["labels"]
            if max(initial.values()) <= m and cap:
                budget.charge("sources")
                found = restore_pairs(original, root, removed, initial, budget)
                if found:
                    record["compact_certificate"] = {"candidate_index": i, "source_kind": "attained",
                                                      "seed": initial, **found}
                    info["status"] = "positive"
                    continue
            while budget.counts["sources"] - start < cap:
                step = next(seeds, False)
                if step is False:
                    info["status"] = "source_exhausted"
                    break
                if step is None:
                    continue
                seed, free = step
                seed[root] = 0
                if seed == initial:
                    continue
                if not verify_seed(base, root, seed, parent, candidate["owner"],
                                   candidate["levels"]):
                    raise AssertionError("compact search violated signed seed equations")
                if "first_compact_seed" not in info:
                    info["first_compact_seed"] = seed
                found = restore_pairs(original, root, removed, seed, budget)
                if found:
                    record["compact_certificate"] = {
                        "candidate_index": i, "source_kind": "enumerated", "seed": seed,
                        "free_values": free, **found,
                    }
                    info["status"] = "positive"
                    break
            if info["status"] == "started":
                info["status"] = "source_slice"
        except Incomplete:
            info["status"] = "global_interruption"
            raise
        finally:
            info["source_trials"] = budget.counts["sources"] - start
            info["pair_trials"] = budget.counts["pairs"] - pair_start


def search(attempt, original, budget):
    root, graph, removed = attempt["root"], attempt["base"], attempt["removed"]
    parent, _ = rooting(graph, root)
    record = {"status": "MENU_COMPLETE", "limit": None, "coarse": [],
              "coarse_scope": "started", "promising": [], "first_nonseparable": None,
              "retained_control": None, "compact_certificate": None}
    retained = "levels" in attempt
    try:
        if retained:
            owner_menu(graph, parent, attempt["levels"], removed, attempt["mode"],
                       attempt["initial_owner"], 0, LIMITS["retained_maps"], record, budget)
            record["coarse_scope"] = "frozen_retained"
        else:
            level_maps = coarse_stream(parent, attempt["cap"], budget)
            for i in range(LIMITS["coarse"]):
                levels = next(level_maps, None)
                if levels is None:
                    record["coarse_scope"] = "coarse_exhausted"
                    break
                owner_menu(graph, parent, levels, removed, attempt["mode"], None, i,
                           LIMITS["holdout_maps"], record, budget)
            else:
                record["coarse_scope"] = "coarse_cap"
        compact_phase(graph, original, root, parent, removed, record, budget)
        if any(x["compact"]["status"] == "source_slice" for x in record["promising"]):
            record.update(status="INCOMPLETE", limit="compact_source_slice")
    except Incomplete as stopped:
        record.update(status="INCOMPLETE", limit=str(stopped))
    return {**record, **budget.counts}


def frozen_attempt(frozen_path, admission_path, identity):
    frozen_sha = digest(frozen_path)
    frozen = json.loads(Path(frozen_path).read_text(encoding="utf-8"))
    admission = json.loads(Path(admission_path).read_text(encoding="utf-8"))
    if (admission["mode"] != "PROVISIONAL_DISCOVERY"
            or admission["allocation"] not in ("I", "R1", "R2", "R3")
            or admission["frozen_sha256"] != frozen_sha or admission["binding"] != binding()
            or frozen["binding"] != admission["binding"] or frozen["limits"] != LIMITS
            or not sys.flags.isolated or not sys.dont_write_bytecode):
        raise ValueError("actual source, environment or frozen admission identity differs")
    if (len(frozen["cases"]) > 20 or len(frozen["attempts"]) > 176
            or sum("levels" in row for row in frozen["attempts"].values()) > 56
            or sum("levels" not in row for row in frozen["attempts"].values()) > 120):
        raise ValueError("frozen roster exceeds issued envelope")
    attempt = frozen["attempts"][identity]
    case = frozen["cases"][attempt["case"]]
    original, base, removed = case["original"], attempt["base"], attempt["removed"]
    if (len(original["vertices"]) > 20 or not verify_graph(original)["valid"]
            or not verify_graph(base)["valid"]
            or case["original_digest"] != graph_digest(original)
            or attempt["base_digest"] != graph_digest(base)
            or attempt["mode"] not in ("lex", "adaptive")
            or attempt["root"] not in base["vertices"] or not 2 <= attempt["cap"] <= 6
            or ("levels" in attempt and max(attempt["levels"].values()) > attempt["cap"])):
        raise ValueError("invalid frozen base, original, mode or cap")
    root = attempt["root"]
    actual_edges = {frozenset(e) for e in original["edges"]}
    base_edges = {frozenset(e) for e in base["edges"]}
    names = [leaf for group in removed.values() for leaf in group]
    removed_edges = set()
    for host, group in removed.items():
        if host not in base["vertices"] or (host != root and len(group) % 2):
            raise ValueError("wrong surviving host or even remainder")
        removed_edges.update(frozenset((host, leaf)) for leaf in group)
    if (set(names) != set(original["vertices"]) - set(base["vertices"])
            or len(names) != len(set(names)) or base_edges & removed_edges
            or actual_edges != base_edges | removed_edges):
        raise ValueError("frozen reduction did not retain actual named incidences")
    return attempt, case, admission


def worker(args):
    native = native_limits()
    attempt, case, admission = frozen_attempt(args.frozen, args.admission, args.id)
    budget = Budget()
    budget.cpu_start = 0
    try:
        searched = search(attempt, case["original"], budget)
    except MemoryError:
        searched = {"status": "INCOMPLETE", "limit": "memory", **budget.counts}
    result = {"id": args.id, "original_digest": case["original_digest"],
              "base_digest": attempt["base_digest"], "native": native,
              "allocation": admission["allocation"],
              "elapsed_seconds": budget.elapsed(), "cpu_seconds": budget.cpu(), **searched}
    encoded = canonical(result).encode("utf-8")
    if len(encoded) > LIMITS["output"] - 4096:
        # Preserve cap charges and never emit an oversized successful result.
        result = {key: result[key] for key in ("id", "original_digest", "base_digest",
                                               "allocation", "native", "elapsed_seconds",
                                               "cpu_seconds", *COUNTERS)}
        encoded = canonical({**result, "status": "INCOMPLETE", "limit": "output"}).encode("utf-8")
    sys.stdout.buffer.write(encoded)


def child_process(arguments, elapsed):
    return subprocess.run([sys.executable, "-I", "-B", str(HERE), *arguments],
                          capture_output=True, timeout=elapsed, check=False)


def supervisor(args):
    path = Path(args.out)
    if path.name != f"{args.id}.json":
        raise ValueError("output basename must be the frozen attempt ID")
    attempt, case, admission = frozen_attempt(args.frozen, args.admission, args.id)
    if path.parent.resolve() != Path(admission["output_dir"]).resolve():
        raise ValueError("attempt is outside the single admitted result namespace")
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        start = time.monotonic()
        conservative = {"id": args.id, "allocation": admission["allocation"],
                        "original_digest": case["original_digest"],
                        "base_digest": attempt["base_digest"], "cpu_seconds": LIMITS["cpu"],
                        "charges": "conservative reservation", **{k: LIMITS[k] for k in COUNTERS}}
        try:
            outcome = child_process(["worker", "--frozen", args.frozen,
                                     "--admission", args.admission, "--id", args.id],
                                    LIMITS["elapsed"] - 2)
            if outcome.returncode != 0:
                receipt = {**conservative, "status": "FAILED_WORKER",
                           "returncode": outcome.returncode,
                           "stderr": outcome.stderr[:4096].decode("utf-8", errors="replace"),
                           "stdout": outcome.stdout[:4096].decode("utf-8", errors="replace")}
            else:
                receipt = json.loads(outcome.stdout)
                if (receipt["id"] != args.id
                        or receipt["allocation"] != admission["allocation"]):
                    raise ValueError("worker returned wrong attempt identity or allocation")
        except subprocess.TimeoutExpired:
            receipt = {**conservative, "status": "INCOMPLETE", "limit": "elapsed"}
        elapsed = time.monotonic() - start
        receipt["worker_elapsed_seconds"] = receipt.get("elapsed_seconds")
        receipt["elapsed_seconds"] = elapsed
        if receipt["cpu_seconds"] > LIMITS["cpu"] or elapsed > LIMITS["elapsed"]:
            receipt.update(status="FAILED_WORKER", limit="finalization_overrun")
        encoded = canonical(receipt)
        if len(encoded.encode("utf-8")) > LIMITS["output"]:
            raise RuntimeError("receipt would exceed admitted output")
        stream.write(encoded)
    if receipt["status"] == "FAILED_WORKER":
        raise RuntimeError(f"contained worker failed for {args.id}")


def controls():
    budget = Budget()
    centers = list("ABCDE")
    terminals = [f"x{i}" for i in range(1, 7)]
    incidence = [[center, terminal] for center, terminal in zip("ABACDE", terminals)]
    network = {"vertices": ["r", *centers, *terminals],
               "edges": [["r", v] for v in centers] + incidence}
    levels = {"r": 0, **dict.fromkeys(centers, 2), **dict.fromkeys(terminals, 1)}
    owner = {v: v for v in centers}
    owner.update(zip(terminals, terminals[1:] + terminals[:1]))
    parent, _ = rooting(network, "r")
    outcome = evaluate(network, parent, levels, owner, {}, budget, {"fixture": "network"})
    if outcome["minor_bound"] != 1 or outcome["exceptions"] or outcome["collisions"]:
        raise AssertionError("separable nonzero incidence system control failed")
    if len(outcome["pivots"]) != 1:
        raise AssertionError("network fixture must exercise a positive rank")
    _, _, determinant, _, basis = echelon_basis([[2, -1]], 2)
    try:
        check_basis_bound([[2, -1]], determinant, basis, 1)
    except AssertionError:
        false_bound_rejected = True
    else:
        raise AssertionError("false claimed determinant bound passed")

    prior = REPO / "evidence" / "validation" / "D439_HIERARCHICAL_OWNERSHIP"
    B = "B-maximum-c4-unrestricted"
    saved = json.loads((prior / "SELECTED_RECEIPTS.json").read_text(encoding="utf-8"))[B]
    frozen = json.loads((prior / "FROZEN.json").read_text(encoding="utf-8"))
    base, original = frozen["attempts"][B], frozen["cases"]["B"]["original"]
    parent, _ = rooting(base["base"], base["root"])
    levels, old = saved["nonseparable"]["levels"], saved["nonseparable"]["owner"]
    bad = evaluate(base["base"], parent, levels, old, base["removed"], budget, {})
    good_owner = saved["lift"]["owner"]
    good = evaluate(base["base"], parent, levels, good_owner, base["removed"], budget, {})
    collision = sorted(saved["nonseparable"]["equal_names"])
    if (collision not in [list(x) for x in bad["collisions"]] or good["collisions"]
            or not verify_seed(base["base"], base["root"], saved["lift"]["labels"], parent,
                               good_owner, levels)
            or restore_pairs(original, base["root"], base["removed"],
                             saved["lift"]["labels"], budget) is not None):
        raise AssertionError("fixed D439 B rescue or unscaled adverse control failed")
    B_complete = {"b:2:0": 0, "s:1": 1, "l:0:1:0": 3, "b:0:0": 7,
                  "b:1:0": 4, "b:0:1": 10, "s:0": 11, "s:2": 12}
    if not verify_seed(base["base"], base["root"], B_complete, parent, good_owner, levels):
        raise AssertionError("hand-specified compact B alternative fails signed rows")
    compact_B = restore_pairs(original, base["root"], base["removed"], B_complete, budget)
    if compact_B is None:
        raise AssertionError("hand-specified compact B alternative failed pair allocation")

    k = 4
    centers = [f"c{i}" for i in range(k+1)]
    exponential = {"vertices": ["r", *centers], "edges": [["r", v] for v in centers]}
    owner = {v: v for v in centers}
    levels = {"r": 0, **dict.fromkeys(centers, 2)}
    for i in range(1, k):
        leaves = [f"u{i}:{j}" for j in range(4)]
        hosts = [centers[i+1], centers[i], centers[0], centers[i]]
        exponential["vertices"].extend(leaves)
        exponential["edges"].extend([v, w] for v, w in zip(hosts, leaves))
        owner.update(zip(leaves, leaves[1:]+leaves[:1]))
        levels.update(dict.fromkeys(leaves, 1))
    parent, _ = rooting(exponential, "r")
    long_basis = evaluate(exponential, parent, levels, owner, {}, budget, {})
    if long_basis["collisions"] or long_basis["height"] < 2**(k-1):
        raise AssertionError("exponential fixed-owner control failed")

    fixture = {"vertices": ["r", "c", "a", "b", "d", "e"],
               "edges": [["r", "c"], ["r", "a"], ["r", "b"], ["c", "d"], ["c", "e"]]}
    kept = {"vertices": ["r", "c"], "edges": [["r", "c"]]}
    remaining = {"r": ["a", "b"], "c": ["d", "e"]}
    compact = restore_pairs(fixture, "r", remaining, {"r": 0, "c": 5}, budget)
    if not compact or not verify_certificate(fixture, compact["original_labels"])["valid"]:
        raise AssertionError("literal compact fixture failed")
    bad = compact["original_labels"] | {"d": compact["original_labels"]["c"]}
    if verify_certificate(fixture, bad)["valid"]:
        raise AssertionError("unchanged original checker accepted the duplicate")
    trial = {"root": "r", "base": kept, "removed": remaining, "cap": 2, "mode": "adaptive"}
    for cap in ("events", "matrix", "sources", "pairs"):
        result = search(trial, fixture, Budget({**LIMITS, cap: 0}))
        expected = "compact_source_slice" if cap == "sources" else cap
        if result["status"] != "INCOMPLETE" or result["limit"] != expected or result[cap] != 0:
            raise AssertionError(f"incorrect zero cap behavior: {cap}")
    try:
        next(compact_sources({"forms": {"c": [1]}, "basis": [[1]], "pivot_determinant": 1},
                             5, Budget({**LIMITS, "sources": 0})))
    except Incomplete as stop:
        if str(stop) != "sources":
            raise
    else:
        raise AssertionError("complete source assignment exceeded zero hard cap")
    try:
        child_process(["test-native-pause"], 2)
    except subprocess.TimeoutExpired as stopped:
        if b"CONTAINED\n" not in (stopped.output or b""):
            raise AssertionError("interruption child did not reach containment")
    else:
        raise AssertionError("interruption child unexpectedly exited")
    return {
        "checks": "PASS", "incidence_rank": len(outcome["pivots"]),
        "incidence_bound": outcome["minor_bound"], "false_bound_rejected": false_bound_rejected,
        "B_collisions": [collision], "B_unscaled_rank2_adverse": True,
        "B_compact_alternative": compact_B,
        "exponential_height": long_basis["height"], "compact_fixture": compact,
        "interruption_reaped": True,
    }


def run_cli():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("binding", "limits", "controls", "test-native", "test-native-pause"):
        sub.add_parser(action)
    for action in ("attempt", "worker"):
        task = sub.add_parser(action)
        task.add_argument("--frozen", required=True)
        task.add_argument("--admission", required=True)
        task.add_argument("--id", required=True)
        if action == "attempt":
            task.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.action == "binding":
        print(canonical(binding()), end="")
    elif args.action == "limits":
        print(canonical(LIMITS), end="")
    elif args.action == "controls":
        print(canonical(controls()), end="")
    elif args.action == "test-native":
        print(canonical(native_limits()), end="")
    elif args.action == "test-native-pause":
        native_limits()
        sys.stdout.buffer.write(b"CONTAINED\n")
        sys.stdout.buffer.flush()
        time.sleep(10)
    elif args.action == "attempt":
        supervisor(args)
    else:
        worker(args)


if __name__ == "__main__":
    run_cli()


