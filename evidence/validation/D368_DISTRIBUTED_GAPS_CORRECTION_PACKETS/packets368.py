"""D368 literal one- and two-transposition correction menus.

The caller owns admission, preselected starts, counters, output and independent
original-target checking. This module does not enumerate labels or graph inputs.
"""

from base64 import b64encode
from dataclasses import dataclass
from itertools import combinations
from math import comb
from struct import Struct

from support366 import LimitReached


# swap IDs (65535 for no second swap), actual total change, finite P,
# disposition, class, flags. A byte gives the number of two-byte union rows
# that follow, each (original edge index, simultaneous new weight).
MOVE_HEADER = Struct("<HHhHBBH")
SINGLE = 65535
CLASS_CODES = {"S": 0, "A": 1, "B": 2, "C": 3, "E": 4}
DISPOSITION = {"wrong_total": 0, "balanced_nonstrict": 1, "strict": 2}
FLAGS = {
    "separated": 1, "same_sign_overlap": 2, "opposing_overlap": 4,
    "left_initial_nonincrease": 8, "right_initial_nonincrease": 16,
    "left_then_right_nonincrease": 32, "right_then_left_nonincrease": 64,
    "requires_joint": 128, "additive_total_disagrees": 256,
    "additive_ramp_disagrees": 512,
}
BLOCK_RECORDS = 256


@dataclass(frozen=True, slots=True)
class Model:
    names: tuple
    edges: tuple
    incident: tuple
    target: int


@dataclass(frozen=True, slots=True)
class State:
    labels: tuple
    weights: tuple
    total: int
    lam: tuple
    potential: int


@dataclass(frozen=True, slots=True)
class Swap:
    ends: tuple
    rows: tuple
    mask: int
    total: int
    ramp: tuple
    potential: int
    positive: int
    negative: int


@dataclass(frozen=True, slots=True)
class Proposal:
    category: str
    total: int
    ramp: tuple
    potential: int
    flags: int
    union: tuple = ()


def _model(graph):
    declared = tuple(graph["vertices"])
    if not declared or any(type(name) is not str for name in declared) or len(set(declared)) != len(declared):
        raise ValueError("correction requires distinct actual names")
    names = tuple(sorted(declared))
    indices = {name: i for i, name in enumerate(names)}
    edges = tuple((indices[a], indices[b]) for a, b in graph["edges"])
    incident = [[] for _ in names]
    seen = set()
    for i, (a, b) in enumerate(edges):
        pair = (min(a, b), max(a, b))
        if a == b or pair in seen:
            raise ValueError("invalid literal tree edge")
        incident[a].append(i)
        incident[b].append(i)
        seen.add(pair)
    reachable, queue = {0}, [0]
    for vertex in queue:
        for edge in incident[vertex]:
            a, b = edges[edge]
            other = b if vertex == a else a
            if other not in reachable:
                reachable.add(other)
                queue.append(other)
    if len(reachable) != len(names) or len(edges) != len(names) - 1:
        raise ValueError("correction requires the entire actual tree")
    return Model(names, edges, tuple(map(tuple, incident)), len(names) * len(edges) // 2)


def _integrate(histogram):
    """Exact cut values k=0 through k=m from a weight or histogram delta."""
    lam = [0] * len(histogram)
    position = slope = 0
    for weight in range(1, len(histogram) - 1):
        slope += histogram[weight]
        position += slope
        lam[weight + 1] = position
    return tuple(lam)


def _state(model, labels, meter):
    if (len(labels) != len(model.names) or any(type(value) is not int for value in labels)
            or sorted(labels) != list(range(len(labels)))):
        raise ValueError("seed does not preserve the literal original alphabet")
    meter.charge("edges", len(model.edges))
    weights = tuple(abs(labels[a] - labels[b]) for a, b in model.edges)
    histogram = [0] + [-1] * len(weights)
    for weight in weights:
        histogram[weight] += 1
    lam = _integrate(histogram)
    return State(labels, weights, sum(weights), lam, sum(map(abs, lam)))


def _rows(model, state, moves, affected, meter):
    """Each actual affected edge is evaluated exactly once at the endpoint."""
    meter.charge("edges", len(affected))
    labels = state.labels
    updated = {}
    for a, b in moves:
        updated[a], updated[b] = labels[b], labels[a]
    rows = []
    histogram = [0] * len(labels)
    total = 0
    for edge in affected:
        a, b = model.edges[edge]
        old = state.weights[edge]
        new = abs(updated.get(a, labels[a]) - updated.get(b, labels[b]))
        rows.append((edge, old, new))
        if old != new:
            histogram[old] -= 1
            histogram[new] += 1
            total += new - old
    return tuple(rows), total, _integrate(histogram)


def _potential(lam, ramp):
    return sum(abs(x + y) for x, y in zip(lam, ramp, strict=True))


def _swap(model, state, ends, meter):
    a, b = ends
    affected = sorted(set(model.incident[a]).union(model.incident[b]))
    rows, total, ramp = _rows(model, state, (ends,), affected, meter)
    mask = sum(1 << edge for edge in affected)
    positive = sum(1 << k for k, value in enumerate(ramp) if value > 0)
    negative = sum(1 << k for k, value in enumerate(ramp) if value < 0)
    return Swap(ends, rows, mask, total, ramp, _potential(state.lam, ramp), positive, negative)


def _a_flags(state, left, right, potential):
    overlap = (left.positive | left.negative) & (right.positive | right.negative)
    disagree = (left.positive & right.negative) | (left.negative & right.positive)
    if disagree:
        flags = FLAGS["opposing_overlap"]
    elif overlap:
        flags = FLAGS["same_sign_overlap"]
    else:
        flags = FLAGS["separated"]
    if left.potential <= state.potential:
        flags |= FLAGS["left_initial_nonincrease"]
        if potential <= left.potential:
            flags |= FLAGS["left_then_right_nonincrease"]
    if right.potential <= state.potential:
        flags |= FLAGS["right_initial_nonincrease"]
        if potential <= right.potential:
            flags |= FLAGS["right_then_left_nonincrease"]
    if not flags & (FLAGS["left_then_right_nonincrease"] | FLAGS["right_then_left_nonincrease"]):
        flags |= FLAGS["requires_joint"]
    return flags


def _proposal(model, state, left, right, meter):
    if right is None:
        return Proposal("S", left.total, left.ramp, left.potential, 0)
    predicted_total = left.total + right.total
    predicted_ramp = tuple(x + y for x, y in zip(left.ramp, right.ramp, strict=True))
    if left.mask & right.mask:
        indices = [i for i in range(len(model.edges)) if (left.mask | right.mask) & (1 << i)]
        union, total, ramp = _rows(model, state, (left.ends, right.ends), indices, meter)
        flags = FLAG_C_TOTAL if predicted_total != total else 0
        if predicted_ramp != ramp:
            flags |= FLAG_C_RAMP
        return Proposal("C", total, ramp, _potential(state.lam, ramp), flags, union)
    potential = _potential(state.lam, predicted_ramp)
    if predicted_total:
        return Proposal("E", predicted_total, predicted_ramp, potential, 0)
    if left.total or right.total:
        return Proposal("B", 0, predicted_ramp, potential, 0)
    return Proposal("A", 0, predicted_ramp, potential, _a_flags(state, left, right, potential))


FLAG_C_TOTAL = FLAGS["additive_total_disagrees"]
FLAG_C_RAMP = FLAGS["additive_ramp_disagrees"]


def _permuted(labels, moves):
    endpoint = list(labels)
    for a, b in moves:
        endpoint[a], endpoint[b] = labels[b], labels[a]
    return tuple(endpoint)


def _swap_payload(swap):
    return {
        "move": swap.ends, "affected": swap.rows, "delta_s": swap.total,
        "delta_lambda": swap.ramp, "P": swap.potential,
    }


def _describe(state, left, right, proposal, identifiers, labels):
    constituents = (left,) if right is None else (left, right)
    return {
        "swaps": identifiers, "moves": tuple(swap.ends for swap in constituents),
        "labels": labels, "S": state.total + proposal.total,
        "P": proposal.potential, "class": proposal.category, "flags": proposal.flags,
        "delta_s": proposal.total, "delta_lambda": proposal.ramp,
        "lambda": tuple(x + y for x, y in zip(state.lam, proposal.ramp, strict=True)),
        "union": proposal.union if proposal.category == "C" else tuple(
            row for swap in constituents for row in swap.rows),
        "predicted_delta_s": sum(swap.total for swap in constituents),
        "predicted_delta_lambda": tuple(sum(column) for column in zip(
            *(swap.ramp for swap in constituents), strict=True)),
    }


def fixed_packet(graph, labels, swaps, meter):
    """Execute one explicitly supplied support arithmetic control, without a menu."""
    model = _model(graph)
    state = _state(model, tuple(labels), meter)
    swaps = tuple(tuple(ends) for ends in swaps)
    if (len(swaps) not in (1, 2) or any(len(ends) != 2 for ends in swaps)
            or any(type(v) is not int or not 0 <= v < len(model.names) for ends in swaps for v in ends)
            or len({v for ends in swaps for v in ends}) != 2 * len(swaps)):
        raise ValueError("control requires distinct endpoints for one swap or a disjoint pair")
    pieces = tuple(_swap(model, state, ends, meter) for ends in swaps)
    left = pieces[0]
    right = pieces[1] if len(pieces) == 2 else None
    proposal = _proposal(model, state, left, right, meter)
    endpoint = _permuted(state.labels, swaps)
    return {
        "parent_S": state.total, "parent_P": state.potential, "parent_lambda": state.lam,
        "constituents": [_swap_payload(swap) for swap in pieces],
        **_describe(state, left, right, proposal, tuple(range(len(pieces))), endpoint),
    }


def _menu(order, lookup):
    for index in range(len(lookup)):
        yield index, SINGLE
    for a, b, c, d in combinations(range(order), 4):
        yield lookup[a, b], lookup[c, d]
        yield lookup[a, c], lookup[b, d]
        yield lookup[a, d], lookup[b, c]


def _expand(model, labels, ident, origin, meter, emit, zero, emit_terminal):
    state = _state(model, labels, meter)
    if state.total != model.target:
        raise ValueError("correction start does not satisfy exact total")
    meter.charge("expansions")
    emit({
        "event": "correction_state", "id": ident, "origin": origin,
        "labels": labels, "weights": state.weights, "lambda": state.lam,
        "S": state.total, "P": state.potential,
    })
    zeroes = 0
    if state.potential == 0:
        receipt = zero(labels)
        emit({"event": "correction_zero", "parent": ident, "swaps": [], "labels": labels, "checker": receipt})
        zeroes += 1
    lookup = {pair: index for index, pair in enumerate(combinations(range(len(labels)), 2))}
    swaps = tuple(_swap(model, state, pair, meter) for pair in lookup)
    emit({"event": "correction_constituents", "id": ident,
          "swaps": tuple(_swap_payload(swap) for swap in swaps)})
    best = {}
    counts = {key: [0, 0, 0] for key in CLASS_CODES}
    contrasts = {}
    block = bytearray()
    first_record = records = 0

    def flush(writer):
        nonlocal first_record
        if block:
            document = {"event": "correction_move_block", "id": ident, "first": first_record,
                        "count": records - first_record, "packed": b64encode(block).decode("ascii")}
            block.clear()
            try:
                writer(document)
            except LimitReached:
                # The ordinary writer charges before it writes. Hence this
                # exception cannot have emitted any bytes of this block.
                if writer is emit and emit_terminal is not None:
                    emit_terminal(document)
                raise
            first_record = records

    try:
        for left_id, right_id in _menu(len(labels), lookup):
            meter.charge("moves")
            left = swaps[left_id]
            right = None if right_id == SINGLE else swaps[right_id]
            proposal = _proposal(model, state, left, right, meter)
            disposition = (DISPOSITION["wrong_total"] if proposal.total else
                           DISPOSITION["strict"] if proposal.potential < state.potential else
                           DISPOSITION["balanced_nonstrict"])
            counts[proposal.category][disposition] += 1
            block.extend(MOVE_HEADER.pack(left_id, right_id, proposal.total, proposal.potential,
                                          disposition, CLASS_CODES[proposal.category], proposal.flags))
            block.append(len(proposal.union))
            for edge, _, new in proposal.union:
                block.extend((edge, new))
            records += 1
            if records - first_record == BLOCK_RECORDS:
                flush(emit)
            if disposition != DISPOSITION["strict"]:
                continue
            moves = (left.ends,) if right is None else (left.ends, right.ends)
            endpoint = _permuted(labels, moves)
            key = (proposal.potential, endpoint)
            identifiers = (left_id,) if right is None else (left_id, right_id)
            if proposal.category not in best or key < best[proposal.category][0]:
                best[proposal.category] = key, _describe(state, left, right, proposal, identifiers, endpoint)
            contrast = (proposal.category, proposal.flags)
            if contrast not in contrasts:
                contrasts[contrast] = _describe(state, left, right, proposal, identifiers, endpoint)
            if proposal.potential == 0:
                receipt = zero(endpoint)
                emit({"event": "correction_zero", "parent": ident, "swaps": identifiers,
                      "labels": endpoint, "checker": receipt})
                zeroes += 1
    except BaseException:
        flush(emit_terminal or emit)
        raise
    else:
        flush(emit)

    order = len(labels)
    expected = comb(order, 2) + 3 * comb(order, 4)
    if records != expected:
        raise RuntimeError("correction menu did not cover its exact declared first/second move count")
    summary = {
        "id": ident, "start_P": state.potential, "proposals": records, "counts": counts,
        "zero_occurrences": zeroes, "best": {key: value[1] for key, value in best.items()},
    }
    emit({"event": "correction_menu_complete", **summary, "contrasts": tuple(contrasts.values())})
    return summary


def correction(graph, seeds, meter, emit, zero, emit_terminal=None):
    """Compare a supplied seed and its distinct selected nonzero successors once."""
    model = _model(graph)
    if len(model.names) > 24 or len(seeds) > 3:
        raise ValueError("correction exceeds the declared scope")
    emit({"event": "correction_codec", "header": MOVE_HEADER.format, "single": SINGLE,
          "union_row": ["edge", "new"], "union_count": "unsigned one-byte row count",
          "classes": CLASS_CODES, "flags": FLAGS, "dispositions": DISPOSITION})
    expanded = {}
    outcomes = []
    seed_maps = set()

    def get(labels, origin):
        if labels not in expanded:
            expanded[labels] = _expand(model, labels, len(expanded), origin, meter, emit, zero,
                                       emit_terminal)
        else:
            emit({"event": "correction_reuse", "id": expanded[labels]["id"], "origin": origin})
        return expanded[labels]

    for tag, labels in seeds:
        labels = tuple(labels)
        if labels in seed_maps:
            emit({"event": "correction_seed_duplicate", "seed": tag, "prior": expanded[labels]["id"]})
            continue
        seed_maps.add(labels)
        start = get(labels, {"seed": tag, "depth": 0})
        followup = {}
        for cls in ("S", "A", "B", "C"):
            candidate = start["best"].get(cls)
            if candidate is None:
                followup[cls] = {"status": "no_strict_first"}
            elif candidate["P"] == 0:
                followup[cls] = {"status": "checked_zero", "first": candidate}
            else:
                next_menu = get(candidate["labels"], {"seed": tag, "depth": 1, "first": cls})
                followup[cls] = {"status": "complete_second_menu", "first": candidate,
                                 "id": next_menu["id"], "strict": bool(next_menu["best"]),
                                 "best": next_menu["best"], "counts": next_menu["counts"]}
        outcomes.append({"seed": tag, "first_menu": start, "successors": followup})
        emit({"event": "correction_seed_complete", **outcomes[-1]})
    return {"status": "completed", "distinct_expansions": len(expanded), "seeds": outcomes}
