"""Independent literal resource-permutation and color comparator for D345.

This module has no primary-implementation imports. The trace is an operand
checked against independently generated ranks, geometry, and host words.
"""
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from math import factorial
from struct import Struct


CAPS = {
    "frames": 21_056,
    "permutations": 506_000,
    "color_choices": 8_100_000,
    "color_states": 16_000_000,
    "observations": 12_000_000,
    "events": 20_000_000_000,
}
HEADER = Struct("<HHHB")
PREDICATES = (("N", 1), ("B", 2), ("K", 4), ("K_own", 8))
MAP_FLAGS = frozenset((0, 1, 3, 5, 15))


class ComparatorStop(ValueError):
    """The independent comparison stopped with an explicitly metered prefix."""

    def __init__(self, reason, counts):
        super().__init__(reason)
        self.counts = counts.copy()


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _physical_core(row):
    names = tuple(row["core"])
    core_idx = {name: idx for idx, name in enumerate(names)}
    original = row["original"]
    vertices = tuple(original["vertices"])
    nbrs = {v: set() for v in vertices}
    _require(1 <= len(names) <= 7 and len(core_idx) == len(names)
             and len(nbrs) == len(vertices) <= 12, "COMPARATOR_GRAPH_SIZE")
    for u, v in original["edges"]:
        _require(u in nbrs and v in nbrs and u != v and v not in nbrs[u],
                 "COMPARATOR_EDGE")
        nbrs[u].add(v)
        nbrs[v].add(u)
    _require(len(original["edges"]) == len(vertices) - 1,
             "COMPARATOR_ORIGINAL_EDGE_COUNT")
    known = {vertices[0]}
    while True:
        new = known.union(*(nbrs[v] for v in known))
        if new == known:
            break
        known = new
    _require(known == set(vertices), "COMPARATOR_ORIGINAL_CONNECTIVITY")
    _require(set(names) == {v for v in vertices if len(nbrs[v]) > 1},
             "COMPARATOR_CORE_NAMES")
    leaves = tuple(tuple(sorted(nbrs[u] - core_idx.keys())) for u in names)
    quota = tuple(map(len, leaves))
    _require(tuple(row["quota"]) == quota and sum(quota) <= 5 and
             len(names) + sum(quota) == len(vertices), "COMPARATOR_QUOTAS")
    edges = tuple((core_idx[u], core_idx[v]) for u, v in original["edges"]
                  if u in core_idx and v in core_idx)
    _require({frozenset((names[i], names[j])) for i, j in edges} ==
             {frozenset(edge) for edge in row["core_edges"]},
             "COMPARATOR_CORE_EDGES")
    return original, names, edges, leaves, quota


def _nested_intervals(coords, edges):
    domains = sorted((abs(coords[i] - coords[j]), min(coords[i], coords[j]),
                      max(coords[i], coords[j])) for i, j in edges)
    for (w0, l0, r0), (w1, l1, r1) in zip(domains, domains[1:]):
        if not (w0 < w1 and l1 <= l0 and r0 <= r1):
            return None
    return domains


def _resource_alphabet(coords, domains, m):
    """For every unused label, derive (baseline weight, band, orientation)."""
    placed = set(coords)
    free = tuple(x for x in range(m + 1) if x not in placed)
    by_label = {}
    if not domains:
        # Only the singleton-core star is in this comparison boundary.
        _require(len(coords) == 1 and coords[0] in (0, m),
                 "COMPARATOR_STAR_EXTREME")
        coord = coords[0]
        for x in free:
            by_label[x] = (abs(x - coord), 0, 1 if x > coord else -1)
    else:
        for j, (_, lo, hi) in enumerate(domains):
            if j == 0:
                left, right, host = lo, hi, lo
            else:
                _, l0, r0 = domains[j - 1]
                if lo == l0 and r0 < hi:
                    left, right, host = r0, hi, lo
                else:
                    _require(lo < l0 and r0 == hi, "COMPARATOR_NESTED_STEP")
                    left, right, host = lo, l0, hi
            for x in range(left + 1, right):
                _require(x not in placed and x not in by_label, "COMPARATOR_GAP")
                by_label[x] = (abs(x - host), j, 1 if x > host else -1)
        _, lo, hi = domains[-1]
        _require(lo == 0 or hi == m, "COMPARATOR_EXTERIOR")
        for x in free:
            if x < lo or x > hi:
                opposite = hi if x < lo else lo
                by_label[x] = (abs(x - opposite), len(domains),
                               1 if x > opposite else -1)
    weights, bands, orient = (tuple(by_label[x][k] for x in free)
                               for k in range(3))
    _require(set(by_label) == set(free) and len(set(weights)) == len(free) and
             set(weights) | {row[0] for row in domains} == set(range(1, m + 1)),
             "COMPARATOR_CANONICAL_PARTITION")
    return free, weights, bands, orient


def _packet_shape(steps):
    # An actual color has one translation in an own-band packet. Generate
    # the declared deterministic word independently from its multiset.
    rotating = [(color, disp) for color, disp in sorted(steps)]
    visited = []
    pos = 0
    while rotating:
        for ix, (color, disp) in enumerate(rotating):
            if (disp > 0) == (pos <= 0):
                visited.append((pos, color))
                pos += disp
                rotating.pop(ix)
                break
        else:
            raise ValueError("COMPARATOR_GREEDY_AVAILABILITY")
    _require(pos == 0, "COMPARATOR_PACKET_CLOSURE")
    origin = min(x for x, _ in visited)
    return sorted((x - origin, color) for x, color in visited)


def _classify(free, weights, bands, orient, coords, perm, word):
    own = all(bands[i] == bands[j] for i, j in enumerate(perm))
    unseen = set(range(len(perm)))
    keep = True
    while unseen:
        start = min(unseen)
        cycle = []
        i = start
        while i in unseen:
            cycle.append(i)
            unseen.remove(i)
            i = perm[i]
        _require(i == start, "COMPARATOR_CYCLE")
        if len(cycle) <= 3:
            continue
        if any(bands[i] != bands[start] or
               (1 if free[i] > coords[word[i]] else -1) != orient[i]
               or weights[perm[i]] == weights[i] for i in cycle):
            keep = False
            break
        steps = [(word[i], weights[perm[i]] - weights[i]) for i in cycle]
        displacements = [d for _, d in steps]
        if sum(displacements) or any(
                sum(part) == 0 for size in range(1, len(steps))
                for part in combinations(displacements, size)):
            keep = False
            break
        low = min(weights[i] for i in cycle)
        actual = sorted((weights[i] - low, word[i]) for i in cycle)
        if _packet_shape(steps) != actual:
            keep = False
            break
    return 1 | (2 if own else 0) | (4 if keep else 0) | (8 if own and keep else 0)


def _word_ordinal(word, quota, fact):
    remaining = list(quota)
    rank = 0
    for idx, color in enumerate(word):
        tail = len(word) - idx - 1
        for c in range(color):
            if remaining[c]:
                remaining[c] -= 1
                divisor = 1
                for n in remaining:
                    divisor *= fact[n]
                rank += fact[tail] // divisor
                remaining[c] += 1
        remaining[color] -= 1
    return rank


def compare_case(row, primary_bytes, rank_bytes, *, limits=None, should_stop=None):
    """Compare a complete sealed primary case with an independent traversal.

    The caller may supply narrower remaining review caps and a native-stop
    poll. There is no pruning based on primary outcomes or partial quotas.
    """
    caps = CAPS.copy()
    if limits is not None:
        _require(set(limits) == set(CAPS) and
                 all(type(x) is int and 0 <= x <= CAPS[k] for k, x in limits.items()),
                 "COMPARATOR_BAD_CAP")
        caps = limits.copy()
    counts = dict.fromkeys(CAPS, 0)

    def charge(key, amount, events):
        if counts[key] + amount > caps[key]:
            raise ComparatorStop(key, counts)
        if counts["events"] + events > caps["events"]:
            raise ComparatorStop("events", counts)
        counts[key] += amount
        counts["events"] += events

    def poll():
        if should_stop is not None and should_stop():
            raise ComparatorStop("native_stop", counts)

    original, names, edges, leaves, quota = _physical_core(row)
    m = len(original["vertices"]) - 1
    q = sum(quota)
    fact = tuple(map(factorial, range(q + 1)))
    siblings = 1
    for c in quota:
        siblings *= fact[c]
    maps_per_frame = fact[q] // siblings
    _require(len(rank_bytes) == factorial(len(names)), "COMPARATOR_RANK_LENGTH")
    coords_pool = tuple(c for c in combinations(range(m + 1), len(names))
                        if c[0] == 0 or c[-1] == m)
    raw_input = memoryview(primary_bytes)
    high = Counter()
    frame_any = Counter()
    cursor = 0
    verified = sha256()
    setup_events = 2_048 + 40 * len(coords_pool)
    if setup_events > caps["events"]:
        raise ComparatorStop("events", counts)
    counts["events"] = setup_events
    for rank_id, rank in enumerate(permutations(range(len(names)))):
        charge("observations", 1, 350)
        nested = _nested_intervals(rank, edges) is not None
        _require(rank_bytes[rank_id] == int(nested), "COMPARATOR_RANK_FLAG")
        if not nested:
            continue
        for frame_id, values in enumerate(coords_pool):
            poll()
            charge("frames", 1, 1_400)
            charge("observations", 1 + maps_per_frame, 2 * maps_per_frame)
            _require(cursor + HEADER.size + maps_per_frame <= len(raw_input),
                     "COMPARATOR_SHORT_FRAME")
            rid, fid, nwords, frame_flag = HEADER.unpack_from(raw_input, cursor)
            _require((rid, fid, nwords) == (rank_id, frame_id, maps_per_frame)
                     and not frame_flag & 128, "COMPARATOR_FRAME_BINDING")
            cursor += HEADER.size
            supplied = raw_input[cursor:cursor + nwords]
            cursor += nwords
            coords = tuple(values[i] for i in rank)
            domains = _nested_intervals(coords, edges)
            _require(domains is not None, "COMPARATOR_STRETCH")
            free, weights, bands, orient = _resource_alphabet(coords, domains, m)
            color_at = {h: i for i, h in enumerate(coords) if quota[i]}
            color_rows = [
                [tuple(sorted(color_at[y] for y in (x - d, x + d)
                              if y in color_at)) for d in weights]
                for x in free
            ]
            checked = {}
            state_word = [0] * q

            def colors(rows, perm, depth):
                charge("color_states", 1, 45)
                if depth == q:
                    charge("color_choices", 1, 32)
                    literal_word = tuple(state_word)
                    if tuple(literal_word.count(c) for c in range(len(names))) != quota:
                        return
                    charge("observations", 0, 3_000)
                    full_labels = dict(zip(names, coords))
                    used = [0] * len(names)
                    for x, i in zip(free, literal_word):
                        full_labels[leaves[i][used[i]]] = x
                        used[i] += 1
                    _require(len(full_labels) == m + 1 and
                             set(full_labels.values()) == set(range(m + 1)) and
                             sorted(abs(full_labels[u] - full_labels[v]) for u, v
                                    in original["edges"]) == list(range(1, m + 1)),
                             "COMPARATOR_LITERAL_SPECTRUM")
                    flag = _classify(free, weights, bands, orient, coords, perm, literal_word)
                    index = _word_ordinal(literal_word, quota, fact)
                    _require(index not in checked and 0 <= index < nwords,
                             "COMPARATOR_REPEATED_MAP")
                    checked[index] = flag
                    return
                for c in rows[depth]:
                    state_word[depth] = c
                    colors(rows, perm, depth + 1)

            for perm in permutations(range(q)):
                charge("permutations", 1, 96)
                choices = tuple(color_rows[i][j] for i, j in enumerate(perm))
                colors(choices, perm, 0)
            flags = 0
            for i, recorded in enumerate(supplied):
                derived = checked.get(i, 0)
                _require(derived == recorded and recorded in MAP_FLAGS,
                         f"COMPARATOR_MAP_FLAG {row['id']} {rank_id} {frame_id} {i}")
                flags |= derived
                high[derived] += 1
            _require(flags == frame_flag, "COMPARATOR_FRAME_FLAG")
            for key, bit in PREDICATES:
                if flags & bit:
                    frame_any[key] += 1
            verified.update(HEADER.pack(rank_id, frame_id, nwords, flags))
            verified.update(bytes(checked.get(i, 0) for i in range(nwords)))
            charge("observations", 0, 80 + 40 * nwords)
    _require(cursor == len(raw_input), "COMPARATOR_TRAILING_BYTES")
    return {
        "id": row["id"], "counts": counts, "attempted_ranks": len(rank_bytes),
        "host_maps_by_flag": dict(sorted(high.items())),
        "positive_named_by_flag": {flag: count * siblings for flag, count in sorted(high.items()) if flag},
        "sibling_multiplier": siblings, "frame_any": dict(frame_any),
        "verified_trace_sha256": verified.hexdigest(),
    }

