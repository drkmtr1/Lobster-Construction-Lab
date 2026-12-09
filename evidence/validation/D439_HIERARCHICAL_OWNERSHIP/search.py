"""Direct exact D439 comparison on a frozen roster of named trees."""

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
from math import ceil, gcd, lcm
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))
from lcl.model import build_graph, graph_digest
from lcl.verify import verify_certificate, verify_graph

PROFILES = {
    "A": [[1], [], [2]],
    "B": [[2, 1], [0], [3]],
    "C": [[1], [1, 0], [2], []],
    "D": [[1, 0], [], [1, 2], [0], [1]],
    "E": [[2, 2], [1, 0], [2, 1]],
    "F": [[0, 0], [2], [], [1, 0], [0]],
    "G": [[1], [1], [1], [1]],
    "H": [[2, 0], [], [], [1, 1]],
}
LIMITS = {"events": 50_000, "kernels": 256, "cpu": 120, "elapsed": 300,
          "memory": 512 * 1024**2, "output": 256 * 1024**2,
          "aggregate_events": 14_000_000, "aggregate_kernels": 71_680,
          "aggregate_cpu": 33_600, "aggregate_elapsed": 84_000}
MODES = ("restricted", "unrestricted")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def write_once(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(canonical(value))


def adjacent(graph):
    result = {v: set() for v in graph["vertices"]}
    for a, b in graph["edges"]:
        result[a].add(b)
        result[b].add(a)
    return result


def path_graph(edges):
    names = [f"v{i:02}" for i in range(edges + 1)]
    return {"vertices": names, "edges": [list(pair) for pair in zip(names, names[1:])]}


def parity_base(graph, root):
    matrix = adjacent(graph)
    core = {v for v, neighbors in matrix.items() if len(neighbors) > 1}
    host_leaves = {v: sorted(matrix[v] - core) for v in sorted(core)}
    keep = {v for v in core}
    for host, leaves in host_leaves.items():
        if host != root and len(leaves) % 2:
            keep.add(leaves[0])
    return {"vertices": sorted(keep),
            "edges": [edge for edge in graph["edges"] if set(edge) <= keep]}, {
                host: [leaf for leaf in leaves if leaf not in keep]
                for host, leaves in host_leaves.items()
            }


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


def roster():
    cases = {}
    for edges in range(4, 10):
        original = path_graph(edges)
        cases[f"P{edges:02}"] = {
            "original": original,
            "roots": {"endpoint": original["vertices"][0],
                      "central": original["vertices"][edges // 2]},
        }
    for name, profile in PROFILES.items():
        original = build_graph(profile)
        links = adjacent(original)
        core = {v for v, ns in links.items() if len(ns) > 1}
        positive = sorted((-len(links[v] - core), v) for v in core if links[v] - core)
        roots = {"maximum": positive[0][1]}
        if len(positive) > 1:
            roots["contrast"] = next((name for quota, name in positive
                                      if quota != positive[0][0]), positive[1][1])
        cases[name] = {"original": original, "roots": roots}
    attempts = {}
    for case, row in cases.items():
        graph = row["original"]
        graph_check = verify_graph(graph)
        if not graph_check["valid"] or len(graph["vertices"]) > 18:
            raise ValueError(f"invalid original in {case}")
        row["original_digest"] = graph_digest(graph)
        for kind, root in row["roots"].items():
            base, removed = ((graph, {}) if case.startswith("P") else parity_base(graph, root))
            if not verify_graph(base)["valid"]:
                raise ValueError(f"invalid base in {case}")
            for cap in range(2, 7):
                for mode in MODES:
                    identity = f"{case}-{kind}-c{cap}-{mode}"
                    attempts[identity] = {"case": case, "root": root,
                                          "base": base, "base_digest": graph_digest(base),
                                          "removed": removed, "cap": cap, "mode": mode}
    if len(cases) != 14 or len(attempts) > 280:
        raise ValueError("frozen roster exceeds authority")
    return {"binding": binding(), "limits": LIMITS, "cases": cases, "attempts": attempts}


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


class Incomplete(Exception):
    pass


class Budget:
    def __init__(self, limits=LIMITS):
        self.limits = limits
        self.events = self.kernels = 0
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

    def event(self):
        self.check()
        if self.events >= self.limits["events"]:
            raise Incomplete("events")
        self.events += 1

    def kernel(self):
        self.check()
        if self.kernels >= self.limits["kernels"]:
            raise Incomplete("kernels")
        self.kernels += 1


def exact_basis(rows, columns):
    matrix = [[Fraction(x) for x in row] for row in rows]
    pivots = []
    for j in range(columns):
        i = len(pivots)
        k = next((k for k in range(i, len(matrix)) if matrix[k][j]), None)
        if k is None:
            continue
        matrix[k], matrix[i] = matrix[i], matrix[k]
        pivot = matrix[i][j]
        matrix[i] = [entry / pivot for entry in matrix[i]]
        for k, row in enumerate(matrix):
            if k != i and row[j]:
                multiplier = row[j]
                matrix[k] = [entry - multiplier * retained
                             for entry, retained in zip(row, matrix[i])]
        pivots.append(j)
    basis = []
    for j in range(columns):
        if j in pivots:
            continue
        result = [Fraction(0)] * columns
        result[j] = Fraction(1)
        for i, pivot in enumerate(pivots):
            result[pivot] = -matrix[i][j]
        denominator = lcm(*(x.denominator for x in result))
        basis.append([int(x * denominator) for x in result])
    return basis


def lift(levels, parent, owner):
    root = next(iter(parent))
    names = list(parent)[1:]
    positions = {v: i for i, v in enumerate(names)}
    rows = []
    for name in names:
        row = [0] * len(names)
        row[positions[name]] += 1
        before = parent[name]
        if before != root:
            row[positions[before]] -= 1
        sigma = 1 if levels[name] > levels[before] else -1
        row[positions[owner[name]]] -= sigma
        if sum(c * levels[v] for c, v in zip(row, names)):
            raise ValueError("coarse assignment is outside the signed owner kernel")
        rows.append(row)
    basis = exact_basis(rows, len(names))
    last = defaultdict(list)
    for i, j in combinations(range(len(names)), 2):
        if levels[names[i]] != levels[names[j]]:
            continue
        difference = [column[i] - column[j] for column in basis]
        index = next((k for k in reversed(range(len(basis))) if difference[k]), None)
        if index is None:
            return {"dimension": len(basis), "equal_names": [names[i], names[j]]}
        last[index].append(difference)
    coefficients = []
    for k in range(len(basis)):
        defects = set()
        for difference in last[k]:
            constant = sum(coef * value for coef, value in zip(coefficients, difference))
            defects.add(Fraction(-constant, difference[k]))
        coefficients.append(next(t for t in range(len(defects) + 1) if t not in defects))
    z = {root: 0}
    for i, name in enumerate(names):
        z[name] = sum(coef * column[i] for coef, column in zip(coefficients, basis))
    labels = []
    for orientation in (1, -1):
        # Smallest integral lift scale preserving the complete ordering of unequal levels.
        scale = 1 + max([0] + [
            orientation * (z[u] - z[v]) // (levels[v] - levels[u])
            for u in parent for v in parent if levels[u] < levels[v]
        ])
        possible = {v: scale * levels[v] + orientation * z[v] for v in parent}
        divisor = reduce(gcd, possible.values())
        labels.append({v: n // divisor for v, n in possible.items()})
    return {"dimension": len(basis), "labels": min(labels, key=lambda h: max(h.values()))}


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


def completion(original, root, removed, seed):
    m = len(original["edges"])
    extra = sum(len(names) for host, names in removed.items() if host != root)
    H = max(seed.values())
    p = min(value for value in seed.values() if value > 0)
    if H > m or (extra and Fraction(H * (2 * (len(seed) - 1) + 2 * extra + 1), p) > m - H):
        return None
    scale = m // H if extra else 1
    h = {v: x * scale for v, x in seed.items()}
    used = set(h.values())
    for host, names in removed.items():
        if host == root:
            continue
        c = h[host]
        for first, second in zip(names[::2], names[1::2], strict=True):
            x = next(x for x in range(1, (c + 1) // 2) if x not in used and c - x not in used)
            h.update({first: x, second: c - x})
            used.update((x, c - x))
    final = sorted(set(range(m + 1)) - used)
    h.update(zip(removed.get(root, ()), final, strict=True))
    check = verify_certificate(original, h, graph_digest(original))
    if not check["valid"]:
        raise ValueError(f"completion failed original-target checker: {check}")
    return h


def search(graph, original, root, removed, cap, mode, budget):
    parent, depths = rooting(graph, root)
    names = list(parent)[1:]
    balance = [0] * (cap + 1)
    levels = {root: 0}
    record = {"coarse": None, "nonseparable": None, "lift": None,
              "status": "EXHAUSTED", "limit": None, "coarse_seen": 0}

    def try_owners():
        record["coarse_seen"] += 1
        if record["coarse"] is None:
            record["coarse"] = levels.copy()
        values = defaultdict(list)
        for name in names:
            values[levels[name]].append(name)
        choices = {v: ([v] if parent[v] == root else
                       values[abs(levels[v] - levels[parent[v]])]) for v in names}
        order = sorted(names, key=lambda v: (len(choices[v]), v))
        owner, occupied = {}, set()

        def bind(i):
            if i == len(order):
                budget.kernel()
                result = lift(levels, parent, owner)
                budget.check()
                if "labels" not in result:
                    if record["nonseparable"] is None:
                        record["nonseparable"] = {"levels": levels.copy(), "owner": owner.copy(),
                                                   **result}
                    return False
                h = result["labels"]
                if not verify_seed(graph, root, h, parent, owner, levels):
                    raise ValueError("separated lift violates a literal inventory or signed owner row")
                hi = max(h.values())
                lo = min(x for x in h.values() if x)
                weighted = sum(Fraction((len(vs) // 2) * hi, h[v])
                               for v, vs in removed.items() if v != root)
                record["lift"] = {"levels": levels.copy(), "owner": owner.copy(), **result,
                                  "height": hi, "minimum": lo, "ratio": str(Fraction(hi, lo)),
                                  "weighted_reciprocal_height": str(weighted),
                                  "d300_sufficient_height": (
                                      2 * hi * (ceil(Fraction(weighted, hi)) + 2)
                                      if weighted else hi),
                                  "sum_reciprocal_height": str(sum(
                                      Fraction(hi, h[v]) for v in names)),
                                  "original_labels": completion(original, root, removed, h)}
                return True
            v = order[i]
            for resource in choices[v]:
                budget.event()
                if resource not in occupied:
                    owner[v] = resource
                    occupied.add(resource)
                    if bind(i + 1):
                        return True
                    occupied.remove(resource)
                    del owner[v]
            return False

        return bind(0)

    def assign(i):
        if i == len(names):
            return try_owners()
        v = names[i]
        if mode == "unrestricted":
            choices = range(1, cap + 1)
        elif depths[v] % 2:
            choices = range(2, cap + 1)
        else:
            choices = (1,)
        before = levels[parent[v]]
        remaining = len(names) - i - 1
        for x in choices:
            budget.event()
            if x == before:
                continue
            difference = abs(x - before)
            balance[x] -= 1
            balance[difference] += 1
            if sum(max(0, y) for y in balance) <= remaining:
                levels[v] = x
                if assign(i + 1):
                    return True
                del levels[v]
            balance[difference] -= 1
            balance[x] += 1
        return False

    try:
        if assign(0):
            record["status"] = "FIRST_LIFT"
    except Incomplete as stop:
        record.update(status="INCOMPLETE", limit=str(stop))
    record.update(events=budget.events, kernels=budget.kernels)
    return record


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
        raise RuntimeError("D439's executed resource-control scope is Windows")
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


def frozen_attempt(frozen_path, admission_path, identity):
    frozen_sha = digest(frozen_path)
    frozen = json.loads(Path(frozen_path).read_text(encoding="utf-8"))
    admission = json.loads(Path(admission_path).read_text(encoding="utf-8"))
    if (admission["mode"] != "PROVISIONAL_DISCOVERY" or admission["allocation"] != "I"
            or admission["frozen_sha256"] != frozen_sha or admission["binding"] != binding()
            or frozen["binding"] != admission["binding"] or frozen["limits"] != LIMITS
            or not sys.flags.isolated or not sys.dont_write_bytecode):
        raise ValueError("actual source, environment or frozen admission identity differs")
    attempt = frozen["attempts"][identity]
    original = frozen["cases"][attempt["case"]]
    return attempt, original


def worker(args):
    native = native_limits()
    attempt, original = frozen_attempt(args.frozen, args.admission, args.id)
    budget = Budget()
    # Time since process creation also counts toward the ordinary software guard.
    budget.cpu_start = 0
    try:
        searched = search(attempt["base"], original["original"], attempt["root"], attempt["removed"],
                          attempt["cap"], attempt["mode"], budget)
    except MemoryError:
        searched = {"status": "INCOMPLETE", "limit": "memory", "events": budget.events,
                    "kernels": budget.kernels}
    result = {"id": args.id, "original_digest": original["original_digest"],
              "base_digest": attempt["base_digest"], "native": native,
              "elapsed_seconds": budget.elapsed(), "cpu_seconds": budget.cpu(), **searched}
    encoded = canonical(result)
    if len(encoded.encode("utf-8")) > 64 * 1024:
        raise ValueError("unexpected attempt record size")
    sys.stdout.buffer.write(encoded.encode("utf-8"))


def child_process(arguments, elapsed):
    return subprocess.run([sys.executable, "-I", "-B", str(HERE), *arguments],
                          capture_output=True, timeout=elapsed, check=False)


def supervisor(args):
    path = Path(args.out)
    if path.name != f"{args.id}.json":
        raise ValueError("output basename must be the frozen attempt ID")
    frozen_attempt(args.frozen, args.admission, args.id)
    admission = json.loads(Path(args.admission).read_text(encoding="utf-8"))
    if path.parent.resolve() != Path(admission["output_dir"]).resolve():
        raise ValueError("attempt is outside the single admitted result namespace")
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        start = time.monotonic()
        try:
            outcome = child_process(["worker", "--frozen", args.frozen,
                                     "--admission", args.admission, "--id", args.id],
                                    LIMITS["elapsed"] - 2)
            if outcome.returncode != 0:
                receipt = {"id": args.id, "status": "FAILED_WORKER",
                           "returncode": outcome.returncode,
                           "stderr": outcome.stderr[:4096].decode("utf-8", errors="replace"),
                           "stdout": outcome.stdout[:4096].decode("utf-8", errors="replace"),
                           "cpu_seconds": LIMITS["cpu"], "events": LIMITS["events"],
                           "kernels": LIMITS["kernels"]}
            else:
                receipt = json.loads(outcome.stdout)
                if receipt["id"] != args.id:
                    raise ValueError("worker returned wrong attempt identity")
        except subprocess.TimeoutExpired:
            receipt = {"id": args.id, "status": "INCOMPLETE", "limit": "elapsed",
                       "cpu_seconds": LIMITS["cpu"], "events": LIMITS["events"],
                       "kernels": LIMITS["kernels"], "charges": "conservative reservation"}
        elapsed = time.monotonic() - start
        receipt["worker_elapsed_seconds"] = receipt.get("elapsed_seconds")
        receipt["elapsed_seconds"] = elapsed
        if receipt["cpu_seconds"] > LIMITS["cpu"] or elapsed > LIMITS["elapsed"]:
            receipt.update(status="FAILED_WORKER", limit="finalization_overrun")
        stream.write(canonical(receipt))
    if receipt["status"] == "FAILED_WORKER":
        raise RuntimeError(f"contained worker failed for {args.id}")


def hierarchical_path(level_count):
    K = 2 ** (level_count - 2)
    A = level_count * (K - 1) + 1
    x = list(range(A, A + K))
    y = [0] * K
    remaining = len(y)
    interval = x
    for j in range(2, level_count):
        length = len(interval) // 2
        first = remaining - length
        for offset, i in enumerate(range(first, remaining)):
            y[i] = x[i] + interval[-2 * (offset + 1)]
        interval = sorted(y[first:remaining])
        if (len(set(interval)) != length or interval[-1] - interval[0] != length - 1
                or not (j * A <= interval[0] <= interval[-1] <= j * (A + K - 1))):
            raise AssertionError("invalid hierarchical interval")
        remaining = first
    y[0] = x[0] + (y[1] if K > 1 else A)
    return [0] + [z for pair in zip(y, x) for z in pair]


def controls():
    # Hand-fixed disposable graph, never a research case.
    graph = {"vertices": ["r", "a", "b", "c"],
             "edges": [["r", "a"], ["a", "b"], ["a", "c"]]}
    parents, _ = rooting(graph, "r")
    levels = {"r": 0, "a": 2, "b": 1, "c": 1}
    impossible = lift(levels, parents, {"a": "a", "b": "b", "c": "c"})
    if sorted(impossible["equal_names"]) != ["b", "c"]:
        raise AssertionError("forced equality missing")
    owner = {"a": "a", "b": "c", "c": "b"}
    direct = lift(levels, parents, owner)["labels"]
    if not verify_seed(graph, "r", direct, parents, owner, levels):
        raise AssertionError("valid separation failed")
    if verify_seed(graph, "r", levels):
        raise AssertionError("equal-level noninjective seed passed")
    bad = {"r": 0, "a": 2, "b": 3, "c": 1}
    if verify_certificate(graph, bad)["valid"]:
        raise AssertionError("adverse original inventory unexpectedly accepted")
    line = path_graph(3)
    result = search(line, line, "v00", {}, 2, "unrestricted", Budget())
    if result["status"] != "EXHAUSTED" or result["coarse"] is not None:
        raise AssertionError("hand-fixed impossible cap passed")
    result = search(line, line, "v00", {}, 3, "unrestricted", Budget())
    if result["status"] != "FIRST_LIFT":
        raise AssertionError("hand-fixed positive cap failed")
    result = search(graph, graph, "r", {}, 2, "restricted", Budget({**LIMITS, "events": 0}))
    if (result["status"], result["limit"], result["events"]) != ("INCOMPLETE", "events", 0):
        raise AssertionError("event cap misreported")
    result = search(graph, graph, "r", {}, 2, "restricted", Budget({**LIMITS, "kernels": 0}))
    if (result["status"], result["limit"], result["kernels"]) != ("INCOMPLETE", "kernels", 0):
        raise AssertionError("kernel cap misreported")
    try:
        child_process(["test-native-pause"], 2)
    except subprocess.TimeoutExpired as stopped:
        if b"CONTAINED\n" not in (stopped.output or b""):
            raise AssertionError("interruption child did not reach actual containment")
    else:
        raise AssertionError("interruption child unexpectedly exited")
    result = {}
    for count in (2, 4, 5, 6):
        values = hierarchical_path(count)
        g = path_graph(len(values) - 1)
        if not verify_seed(g, "v00", dict(zip(g["vertices"], values))):
            raise AssertionError("hierarchical control violated an inventory")
        if max(values) > count * ((count + 1) * (len(values) // 2 - 1) + 1):
            raise AssertionError("hierarchical control violated height bound")
        if not max(values) < (count + 1) * min(values[1:]):
            raise AssertionError("hierarchical control violated ratio guard")
        result[str(len(values) - 1)] = values
    if result["8"] != [0, 56, 13, 43, 14, 30, 15, 29, 16]:
        raise AssertionError("Director's named 8-edge control mismatch")
    return {"checks": "PASS", "controls": result, "positive_small_lift": direct,
            "nonseparable": impossible, "interruption_reaped": True}


def run_cli():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    freeze = sub.add_parser("freeze")
    freeze.add_argument("--out", required=True)
    sub.add_parser("controls")
    sub.add_parser("test-native")
    sub.add_parser("test-native-pause")
    for mode in ("attempt", "worker"):
        task = sub.add_parser(mode)
        task.add_argument("--frozen", required=True)
        task.add_argument("--admission", required=True)
        task.add_argument("--id", required=True)
        if mode == "attempt":
            task.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.action == "freeze":
        write_once(args.out, roster())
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
