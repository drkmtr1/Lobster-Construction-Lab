"""D366 finite, literal-map beam engine. The caller owns admission and containment."""

from bisect import bisect_left
from dataclasses import dataclass, field
from itertools import combinations


SWAP = 0
CYCLE_FORWARD = 1
CYCLE_REVERSE = 2
ADJACENT_PAIR = 3
_MOVE_ARITY = (2, 3, 3, 4)

WRONG_TOTAL = 0
SCORE_INCREASE = 1
ALREADY_SEEN = 2
BEAM_CONSIDERED = 3
HIT = 4

WIDTH = 8
LEVELS = 8
EXPANSIONS = 64


@dataclass(frozen=True, slots=True)
class Model:
    names: tuple
    edges: tuple
    leaves: tuple
    cuts: tuple
    incident: tuple = field(init=False, repr=False)
    target: int = field(init=False)

    def __post_init__(self):
        n = len(self.names)
        if (not self.names or any(type(name) is not str for name in self.names)
                or tuple(sorted(set(self.names))) != self.names):
            raise ValueError("names must be unique and in canonical order")
        if len(self.edges) != n - 1:
            raise ValueError("original must have order minus one edges")
        incident = [[] for _ in self.names]
        pairs = set()
        for i, (u, v) in enumerate(self.edges):
            if any(type(w) is not int or not 0 <= w < n for w in (u, v)) or u == v:
                raise ValueError("invalid actual incidence index")
            pair = (min(u, v), max(u, v))
            if pair in pairs:
                raise ValueError("duplicate undirected actual incidence")
            pairs.add(pair)
            incident[u].append(i)
            incident[v].append(i)
        visited, queue = {0}, [0]
        for u in queue:
            for edge in incident[u]:
                left, right = self.edges[edge]
                v = right if u == left else left
                if v not in visited:
                    visited.add(v)
                    queue.append(v)
        if len(visited) != n:
            raise ValueError("original incidence list is disconnected")
        if (any(type(i) is not int for i in self.leaves)
                or self.leaves != tuple(i for i, row in enumerate(incident) if len(row) == 1)):
            raise ValueError("leaf mask differs from actual degree-one vertices")
        if any(type(c) is not int or not 0 <= c < n for c in self.cuts):
            raise ValueError("a fixed numerical cut is out of bounds")
        object.__setattr__(self, "incident", tuple(map(tuple, incident)))
        object.__setattr__(self, "target", n * (n - 1) // 2)


@dataclass(frozen=True, slots=True)
class State:
    labels: tuple
    weights: tuple
    counts: tuple
    S: int
    P: int
    B: int
    kappa: int
    lam: tuple


@dataclass(frozen=True, slots=True)
class Evaluation:
    state: State
    affected: tuple
    changes: tuple


def _state(model, labels, weights, counts, total):
    lam = [0] * len(labels)
    slope = 0
    p = kappa = 0
    for j in range(1, len(labels)):
        p += abs(lam[j])
        count = counts[j]
        kappa += count == 0
        slope += count - 1
        if j + 1 < len(labels):
            lam[j + 1] = lam[j] + slope
    # Record the finite vectors also in ENTRY. Only S participates in ENTRY scoring.
    b = sum(abs(lam[k]) for k in model.cuts)
    return State(labels, tuple(weights), tuple(counts), total, p, b, kappa, tuple(lam))


def analyze(model, labels, meter=None):
    """Evaluate one actual seed map. ENTRY must use only |S−K| in selection."""
    labels = tuple(labels)
    if (len(labels) != len(model.names) or any(type(x) is not int for x in labels)
            or sorted(labels) != list(range(len(labels)))):
        raise ValueError("label tuple is not an original-alphabet bijection")
    if meter is not None:
        meter.charge(candidates=1, edges=len(model.edges))
    weights = [abs(labels[u] - labels[v]) for u, v in model.edges]
    counts = [0] * len(labels)
    for value in weights:
        counts[value] += 1
    return _state(model, labels, weights, counts, sum(weights))


def _replacements(labels, move):
    kind, *vs = move
    if (type(kind) is not int or not 0 <= kind < len(_MOVE_ARITY) or _MOVE_ARITY[kind] != len(vs)
            or any(type(v) is not int or not 0 <= v < len(labels) for v in vs)
            or len(set(vs)) != len(vs)):
        raise ValueError("invalid move tuple")
    if kind == SWAP:
        (a, b) = vs
        return {a: labels[b], b: labels[a]}
    if kind == ADJACENT_PAIR:
        (a, b, c, d) = vs
        if abs(labels[a] - labels[b]) != 1 or abs(labels[c] - labels[d]) != 1:
            raise ValueError("a paired transposition is not adjacent in numerical rank")
        return {a: labels[b], b: labels[a], c: labels[d], d: labels[c]}
    (a, b, c) = vs
    if kind == CYCLE_FORWARD:
        return {a: labels[c], b: labels[a], c: labels[b]}
    return {a: labels[b], b: labels[c], c: labels[a]}


def apply_move(labels, move):
    """Apply a simultaneous move without inspecting any graph edges."""
    values = list(labels)
    for u, value in _replacements(labels, move).items():
        values[u] = value
    return tuple(values)


def evaluate(model, state, move, meter=None, entry=False):
    """Recompute the union of affected actual edges once, never one copy per endpoint."""
    replacements = _replacements(state.labels, move)
    affected = sorted({edge for u in replacements for edge in model.incident[u]})
    if meter is not None:
        meter.charge(candidates=1, edges=len(affected))
    labels = list(state.labels)
    for u, value in replacements.items():
        labels[u] = value
    labels = tuple(labels)
    weights = list(state.weights)
    counts = list(state.counts)
    total = state.S
    rows = []
    for edge in affected:
        u, v = model.edges[edge]
        old = state.weights[edge]
        new = abs(labels[u] - labels[v])
        rows.append((edge, old, new))
        weights[edge] = new
        counts[old] -= 1
        counts[new] += 1
        total += new - old
    # The state metrics are recorded in both arms; the entry score function sees S alone.
    result = _state(model, labels, weights, counts, total)
    return Evaluation(result, tuple(rows), tuple(sorted(replacements.items())))


def moves(model, labels, arm):
    """Fixed order: lexicographic vertices, then the two cycle directions, then ranks."""
    if arm not in {"ENTRY", "L", "C", "C-B"}:
        raise ValueError("unknown D366 arm")
    vertices = model.leaves if arm == "L" else range(len(model.names))
    for a, b in combinations(vertices, 2):
        yield SWAP, a, b
    for a, b, c in combinations(vertices, 3):
        yield CYCLE_FORWARD, a, b, c
        yield CYCLE_REVERSE, a, b, c
    if arm != "L":
        at_rank = [0] * len(labels)
        for vertex, rank in enumerate(labels):
            at_rank[rank] = vertex
        for lo in range(len(labels) - 1):
            for hi in range(lo + 2, len(labels) - 1):
                yield ADJACENT_PAIR, at_rank[lo], at_rank[lo + 1], at_rank[hi], at_rank[hi + 1]


def _score(model, arm, state):
    if arm == "ENTRY":
        return (abs(state.S - model.target),)
    if arm == "C-B":
        return state.B, state.P
    return state.P, state.B


def _fields(state):
    return {
        "labels": state.labels,
        "weights": state.weights,
        "histogram": state.counts,
        "S": state.S,
        "P": state.P,
        "B": state.B,
        "kappa": state.kappa,
        "lambda": state.lam,
    }


def _difference(before, result):
    delta = tuple(new - old for old, new in zip(before.lam, result.state.lam, strict=True))
    return {
        "affected": result.affected,
        "changes": result.changes,
        "delta_s": result.state.S - before.S,
        "delta_lambda": delta,
    }


def run_arm(model, starts, arm, meter, sink):
    """Run the issued 8-level beam and stream receipts, with exact-map-only deduplication.

    Candidate disposition BEAM_CONSIDERED means the map was score-admissible and
    offered to the beam. Actual retained parents are recorded by separate map events.
    A resource exception is propagated so the caller can seal it as INCOMPLETE.
    """
    if arm not in {"ENTRY", "L", "C", "C-B"}:
        raise ValueError("unknown D366 arm")
    if not 1 <= len(starts) <= (3 if arm == "ENTRY" else 1):
        raise ValueError("wrong number of declared start maps")
    next_id = 0
    expansions = 0
    proposals = 0
    first = set()
    seen = set()
    frontier = []
    is_entry = arm == "ENTRY"

    def retained(state, depth, parent=None, move=None, difference=None):
        nonlocal next_id
        ident = next_id
        next_id += 1
        seen.add(state.labels)
        sink.event({
            "event": "retained", "id": ident, "depth": depth, "parent": parent,
            "move": move, "difference": difference, **_fields(state),
        })
        return ident, state

    def done(status, ident, best, depth, terminal_reason):
        return {
            "status": status, "arm": arm, "depth": depth, "best_id": ident,
            "expansions": expansions, "proposals": proposals, "retained": next_id,
            "terminal_reason": terminal_reason, **_fields(best),
        }

    best = None
    for labels in starts:
        if tuple(labels) in seen:
            continue
        state = analyze(model, labels, meter)
        if not is_entry and state.S != model.target:
            raise ValueError("repair arm given a wrong-total start")
        ident, state = retained(state, 0)
        frontier.append((ident, state))
        if state.S == model.target and (is_entry or state.P == 0):
            status = "ENTRY_HIT" if is_entry else "ZERO"
            return done(status, ident, state, 0, "exact_start")
        key = _score(model, arm, state), state.labels
        if best is None or key < best[0]:
            best = key, ident, state
    frontier.sort(key=lambda item: (_score(model, arm, item[1]), item[1].labels))
    for level in range(LEVELS):
        keys = []
        items = []
        next_seen = set()
        for parent_id, parent in frontier:
            if expansions == EXPANSIONS:
                break
            meter.charge(expansions=1)
            expansions += 1
            parent_score = _score(model, arm, parent)
            sink.event({"event": "expanded", "id": parent_id, "depth": level})
            balanced = score_admissible = considered = decreased = 0
            for move in moves(model, parent.labels, arm):
                evaluation = evaluate(model, parent, move, meter, entry=is_entry)
                proposals += 1
                state = evaluation.state
                score = _score(model, arm, state)
                if not is_entry and state.S != model.target:
                    disposition = WRONG_TOTAL
                elif not is_entry and score > parent_score:
                    disposition = SCORE_INCREASE
                elif state.S == model.target and (is_entry or state.P == 0):
                    disposition = HIT
                elif state.labels in seen or state.labels in next_seen:
                    disposition = ALREADY_SEEN
                else:
                    disposition = BEAM_CONSIDERED
                sink.candidate(parent_id, move, state.S, state.P, state.B, state.kappa, disposition)
                if disposition == HIT:
                    ident, kept = retained(state, level + 1, parent_id, move,
                                            _difference(parent, evaluation))
                    status = "ENTRY_HIT" if is_entry else "ZERO"
                    return done(status, ident, kept, level + 1, "exact_candidate")
                balanced += state.S == model.target
                score_admissible += disposition not in {WRONG_TOTAL, SCORE_INCREASE}
                if not is_entry and state.S == model.target:
                    for flag, eligible in (
                        ("strict_p", state.P < parent.P),
                        ("strict_b", state.B < parent.B),
                        ("b_down_p_up", state.B < parent.B and state.P > parent.P),
                        ("strict_nonleaf", score < parent_score and any(
                            u not in model.leaves for u in move[1:])),
                        ("strict_paired", score < parent_score and move[0] == ADJACENT_PAIR),
                    ):
                        if eligible and flag not in first:
                            first.add(flag)
                            sink.event({
                                "event": "contrast", "flag": flag, "parent": parent_id,
                                "depth": level + 1, "move": move,
                                "disposition": disposition,
                                "difference": _difference(parent, evaluation), **_fields(state),
                            })
                if disposition != BEAM_CONSIDERED:
                    continue
                considered += 1
                decreased += score < parent_score
                key = (score, state.labels)
                i = bisect_left(keys, key)
                if i < WIDTH:
                    keys.insert(i, key)
                    items.insert(i, (parent_id, parent, move, evaluation))
                    next_seen.add(state.labels)
                    if len(items) > WIDTH:
                        keys.pop()
                        next_seen.remove(items.pop()[3].state.labels)
            sink.event({
                "event": "expanded_menu", "id": parent_id, "depth": level,
                "balanced_receipts": balanced, "score_admissible_receipts": score_admissible,
                "novel_considered_receipts": considered, "strict_receipts": decreased,
            })
        if not items:
            status = "NO_BALANCED_ENTRY_WITHIN_BEAM" if is_entry else "BOUNDED_NO_ZERO"
            return done(status, best[1], best[2], level, "empty_next_beam")
        frontier = []
        for key, (parent_id, parent, move, evaluation) in zip(keys, items, strict=True):
            ident, state = retained(evaluation.state, level + 1, parent_id, move,
                                    _difference(parent, evaluation))
            frontier.append((ident, state))
            if key < best[0]:
                best = key, ident, state
    status = "NO_BALANCED_ENTRY_WITHIN_BEAM" if is_entry else "BOUNDED_NO_ZERO"
    return done(status, best[1], best[2], LEVELS, "declared_depth")
