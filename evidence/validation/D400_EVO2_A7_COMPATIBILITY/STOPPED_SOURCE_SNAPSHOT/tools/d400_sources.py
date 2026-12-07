"""Exact, bounded D400 source-only V5 seed and rank batching.

These operations know only the literal smaller named tree Q and already
selected maps on Q. The native coordinator owns reserve, dispatch, commit
and interruption. In particular it must reserve a whole rank batch before
calling pack_ranks, including every rank whose score will arrive after the
fresh selection fills. The functions here neither open nor write a database.
"""

from dataclasses import dataclass
from functools import cache
import builtins
import hashlib
import json
from math import factorial
from pathlib import Path
import types

from lcl.verify import verify_certificate, verify_graph


APP = Path(r"C:\Users\Will\Projects\Lobster-Evidence-Collector-V5")
SOURCE_LIMIT = 16_384
SOURCE_SLOTS = 16
# D400's topology/source freeze has at most 252 distinct eligible archived
# maps in any actual log. Exclude even eligible maps outside its retained-16
# selection so a later proposal cannot be assigned false fresh provenance.
ARCHIVE_EXCLUSION_LIMIT = 252
CPU_PREFIX_UNITS = 512
MAX_BATCH = 4096
MAX_ORDER = 95
STOCK = {
    "engine_graph": "08ffb2a8fd5c4c888105c3b4a63cfd684460b94be7b9733e97160308a2fb5a92",
    "engine_search": "91fa4c7dbbe08155bd36e86bd07e26ba432d8248d84707f213614e716a1af012",
    "engine": "b89e66a8c42613bc13b335a93a1dec8e677c48d52a07162ad6f9eb40f110d2ec",
    "source_search": "54060d69c269dfc7c6aa8ebab8fd21465d796f772471e3949d78ccb3c0694801",
}
CPU_OPTIONS = {"gpu": False, "depth": 3, "beam": 8, "per_family": 32,
               "moves": ["swap", "neutral", "cycle3", "double-swap"], "batch": 1}
CPU_PREFIX_REASON = (
    "Installed V5 source propose advances one seed or repair/permutation at a time. "
    "Its repair scores already run on CPU and a singleton device request is unsuitable."
)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def literal_digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


@cache
def stock_source(app=APP):
    """Load actual pinned V5 source closure directly, without package bytecode."""
    app = app.resolve()
    modules = {}
    native_import = builtins.__import__

    def exact_import(name, globals=None, locals=None, fromlist=(), level=0):
        if level == 0 and name in STOCK:
            return modules[name]
        return native_import(name, globals, locals, fromlist, level)

    for name, identity in STOCK.items():
        path = app / f"{name}.py"
        body = path.read_bytes()
        if sha(body) != identity:
            raise ValueError(f"Installed V5 {name} differs from its reviewed source bytes")
        module = types.ModuleType(f"d400_pinned_{name}")
        module.__file__ = str(path)
        module.__dict__["__builtins__"] = {**vars(builtins), "__import__": exact_import}
        exec(compile(body, str(path), "exec"), module.__dict__)
        modules[name] = module
    return modules["source_search"]


def named_graph(graph):
    return {"vertices": graph["names"], "spine": graph["spine"], "edges": graph["edges"]}


def graph_info(graph):
    orig = named_graph(graph)
    check = verify_graph(orig)
    if not check["valid"] or not 1 <= check["n"] <= MAX_ORDER:
        raise ValueError(f"Frozen smaller graph is outside exact D400 scope: {check['errors']}")
    owners = {name: i for i, name in enumerate(orig["vertices"])}
    edges = bytes(owners[name] for edge in orig["edges"] for name in edge)
    # Runtime-bound identity keeps original V5 name order for rank unranking.
    key = literal_digest(orig)
    return orig, check["n"], edges, key, check["graph_digest"]


def checked_map(info, labels):
    orig, order, _, _, exact_graph_id = info
    if not verify_certificate(orig, labels, expected_graph_digest=exact_graph_id)["valid"]:
        raise ArithmeticError("Independent unchanged LCL checker rejected a purported smaller-source positive")
    return bytes(labels[name] for name in orig["vertices"])


class Selection:
    def __init__(self, info, excluded_maps, take):
        if (type(take) is not int or not 0 <= take <= SOURCE_SLOTS
                or not isinstance(excluded_maps, (list, tuple))
                or len(excluded_maps) > ARCHIVE_EXCLUSION_LIMIT + SOURCE_SLOTS):
            raise ValueError("Fresh source selection slots outside the registered bound")
        self.info = info
        self.take = take
        self.accepted = []
        self.known = set()
        self.redundant = 0
        self.unselected = 0
        for labels in excluded_maps:
            self.known.add(checked_map(info, labels))

    @property
    def filled(self):
        return len(self.accepted) == self.take

    def check_and_select(self, labels, lineage):
        packed = checked_map(self.info, labels)
        if packed in self.known:
            self.redundant += 1
            return "duplicate"
        # Keep identity in the scored prefix even when all selected slots
        # were already filled by earlier distinct positives.
        self.known.add(packed)
        if self.filled:
            self.unselected += 1
            return "above_fresh_selection"
        self.accepted.append({"source_id": literal_digest([self.info[3], packed.hex()]),
                              "labels": dict(labels), "q_identity": self.info[3],
                              "lineage": dict(lineage), "selected_before_restoration": True})
        return "selected"


def cpu_prefix(graph, excluded_maps, *, units=CPU_PREFIX_UNITS, take=SOURCE_SLOTS, app=APP):
    """Advance real V5 source-only calls at their native unit granularity.

    The caller precharges `units` before visiting the first proposal. This
    reports actual calls and the next unvisited lexical rank, including for
    seed-only outlets on short or structurally easy graphs.
    """
    if type(units) is not int or not 1 <= units <= CPU_PREFIX_UNITS:
        raise ValueError("CPU prefix exceeds the reviewed single-proposal lease")
    info = graph_info(graph)
    selection = Selection(info, excluded_maps, take)
    module = stock_source(app)
    state = None
    events = []
    calls = 0
    while calls < units and not selection.filled and not (state and state["done"]):
        state, raw, maps = module.propose(graph, state, CPU_OPTIONS)
        index = calls
        calls += 1
        positives = []
        for labels, origin in maps:
            status = selection.check_and_select(labels, {"backend": "CPU", **origin, "cpu_call": index})
            positives.append({"status": status, "type": origin["method"], "map_sha256": literal_digest(labels)})
        if raw or positives:
            events.append({"cpu_call": index, "raw": raw, "positives": positives})
    unfinished = sum(not seed["done"] for seed in state["seeds"]) if state else 0
    return {"units": calls, "reserved": units, "next_rank": state["permutation_rank"] if state else 0,
            "completed_stock_cursor": bool(state and state["done"]), "fresh": selection.accepted,
            "event_receipts": events, "duplicate_positives": selection.redundant,
            "unfinished_stock_repair_seeds": unfinished,
            "reason": CPU_PREFIX_REASON, "q_identity": info[3]}


@dataclass(frozen=True)
class RankBatch:
    q_identity: str
    order: int
    edges: bytes
    start: int
    count: int
    rows: bytes


def unrank(order, rank):
    # The installed source_search._permutation uses repeated factorial-place
    # divmod followed by removal from an increasing list. This is the same
    # ordinal mapping without constructing or sorting a named dictionary.
    alphabet = list(range(order))
    row = []
    for remaining in range(order - 1, -1, -1):
        index, rank = divmod(rank, factorial(remaining))
        row.append(alphabet.pop(index))
    return row


def next_permutation(row):
    # The longest decreasing suffix is already maximal at the old prefix.
    # Increase its pivot by the least feasible amount, then minimize suffix.
    pivot = len(row) - 2
    while pivot >= 0 and row[pivot] > row[pivot + 1]:
        pivot -= 1
    if pivot < 0:
        raise ValueError("Rank batch tried to pass the last permutation")
    successor = len(row) - 1
    while row[successor] < row[pivot]:
        successor -= 1
    row[pivot], row[successor] = row[successor], row[pivot]
    row[pivot + 1:] = reversed(row[pivot + 1:])


def pack_ranks(graph, start, count):
    """Pack one externally precharged half-open real V5 rank interval."""
    _, order, edges, key, _ = graph_info(graph)
    if (type(start) is not int or type(count) is not int or not 1 <= count <= MAX_BATCH
            or start < 0 or start + count > min(factorial(order), SOURCE_LIMIT)):
        raise ValueError("Malformed, overlapping-scope, or out-of-budget rank interval")
    row = unrank(order, start)
    packed = bytearray(row)
    for _ in range(count - 1):
        next_permutation(row)
        packed.extend(row)
    return RankBatch(key, order, edges, start, count, bytes(packed))


def cpu_rank_scores(batch):
    """Exact same packed scoring as the qualified V5 CPU bitset path."""
    pairs = tuple(zip(batch.edges[::2], batch.edges[1::2], strict=True))
    scores = bytearray()
    for offset in range(0, batch.order * batch.count, batch.order):
        present = 0
        for a, b in pairs:
            present |= 1 << abs(batch.rows[offset + a] - batch.rows[offset + b])
        scores.append(batch.order - 1 - present.bit_count())
    return bytes(scores)


def collect_rank_scores(graph, batch, scores, excluded_maps, *, take=SOURCE_SLOTS, backend, cpu_reason=None):
    """Independently verify every score-zero operand and select exact slots."""
    info = graph_info(graph)
    if (info[3], info[1], info[2]) != (batch.q_identity, batch.order, batch.edges):
        raise ValueError("Rank lease is detached from its actual frozen smaller graph")
    if (type(batch.start) is not int or type(batch.count) is not int or not 1 <= batch.count <= MAX_BATCH
            or batch.start < 0 or batch.start + batch.count > min(factorial(batch.order), SOURCE_LIMIT)
            or type(batch.rows) is not bytes or len(batch.rows) != batch.order * batch.count):
        raise ValueError("Malformed or out-of-budget rank lease")
    if type(scores) is not bytes or len(scores) != batch.count or any(v >= batch.order for v in scores):
        raise ValueError("Malformed device/CPU score receipt")
    if backend not in ("OpenCL", "CPU") or (backend == "CPU" and
                                            (not isinstance(cpu_reason, str) or not cpu_reason.strip())):
        raise ValueError("Every CPU rank dispatch needs an explicit in-scope rationale")
    if backend == "OpenCL" and cpu_reason is not None:
        raise ValueError("Device result cannot silently declare a CPU fallback")
    selection = Selection(info, excluded_maps, take)
    names = info[0]["vertices"]
    positives = []
    for i, score in enumerate(scores):
        if score:
            continue
        rank = batch.start + i
        lo = i * batch.order
        labels = dict(zip(names, batch.rows[lo:lo + batch.order], strict=True))
        event = {"method": "lexicographic-permutation", "backend": backend, "rank": rank}
        positive = selection.check_and_select(labels, event)
        positives.append([rank, positive])
    return {"q_identity": batch.q_identity, "start_rank": batch.start, "end_rank": batch.start + batch.count,
            "units": batch.count, "fresh": selection.accepted, "exact_positive_ranks": positives,
            "duplicates": selection.redundant, "unselected_due_to_slots": selection.unselected,
            "candidate_rows_sha256": sha(batch.rows), "score_sha256": sha(scores),
            "scores_hex": scores.hex(), "backend": backend, "cpu_reason": cpu_reason}
