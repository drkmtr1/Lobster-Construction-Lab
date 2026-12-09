"""D430 exact face traversal with D431 physical colored-order receipts."""

from bisect import bisect_right
from collections import Counter

import d430_faces


prepare = d430_faces.prepare


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _intervals(counts):
    intervals = {}
    cursor = 0
    for key, size in sorted(counts.items()):
        intervals[key] = (cursor, cursor + size)
        cursor += size
    return intervals


def colored_order(face, program, demand, charge):
    """Check the selected matching against its occupied gaps and exact colors."""
    vertices = program["vertex_order"]
    spectra = program["edge_order"]
    raw = program["tokens"]
    size = len(raw)
    charge(192 + 100 * (size + 1) ** 2 + 48 * (size + 1) * len(face["one"]))
    tokens = {token["id"]: token for token in raw}
    _require(len(tokens) == len(vertices) == len(spectra) == size and
             set(vertices) == set(spectra) == set(tokens), "Colored order changed literal token inventory")
    by_host = Counter(token["host"] for token in raw)
    _require(by_host == Counter({h: n for h, n in demand.items() if n}) and set(by_host) <= set(face["core"]),
             "Colored order changed actual physical quotas")

    color_counts = Counter()
    spectral_counts = Counter()
    vertex_counts = Counter()
    color_spectrum = {}
    n = len(face["object_order"])
    for token in raw:
        h, p, j = token["host"], token["vertex_gap"], token["edge_gap"]
        _require(type(p) is int and type(j) is int and 0 <= p <= n and 0 <= j < n,
                 "Colored order changed an eligible retained gap")
        host_index = face["index"][h]
        before, after = (p, host_index) if p <= host_index else (host_index + 1, p)
        prefix = face["vertex_prefix"]
        inside = tuple(b - a for a, b in zip(prefix[before], prefix[after]))
        formal = tuple(a + b for a, b in zip(face["one"], inside))
        _require(inside == face["edge_prefix"][j] and tuple(token["formal_start"]) == formal,
                 "Colored token's full retained vector start differs")
        color = (h, p)
        expected = color_spectrum.setdefault(color, j)
        _require(expected == j, "A physical color has inconsistent spectral gaps")
        color_counts[color] += 1
        spectral_counts[j] += 1
        vertex_counts[p] += 1

    slot_bands = _intervals(vertex_counts)
    span_bands = _intervals(spectral_counts)
    all_slots = sorted(tokens[v]["vertex_gap"] for v in vertices)
    host_positions = {h: bisect_right(all_slots, face["index"][h]) for h in by_host}
    rank = {v: s for s, v in enumerate(spectra)}
    matching = []
    for a, v in enumerate(vertices):
        token = tokens[v]
        h, p, j = token["host"], token["vertex_gap"], token["edge_gap"]
        begin, end = slot_bands[p]
        _require(begin <= a < end, "Colored order places a token outside its label gap")
        H = host_positions[h]
        span = H - 1 - a if a < H else a - H
        lo, hi = span_bands[j]
        _require(lo <= span < hi and rank[v] == span, "Colored order violates a forced spectral rank band")
        matching.append(dict(token=v, position=a, host=h, vertex_gap=p, edge_gap=j, span=span))

    actual_gaps = {h: sorted(token["vertex_gap"] for token in raw if token["host"] == h)
                   for h in by_host}
    _require(actual_gaps == {h: list(group) for h, group in program["host_gaps"].items()},
             "Colored order changed the selected host occupation")
    return dict(size=size, rank_bands=[dict(edge_gap=j, begin=a, end_exclusive=b)
                                       for j, (a, b) in span_bands.items()],
                position_bands=[dict(vertex_gap=p, begin=a, end_exclusive=b)
                                for p, (a, b) in slot_bands.items()],
                colors=[dict(host=h, vertex_gap=p, demand=count) for (h, p), count in sorted(color_counts.items())],
                matching=matching)


def extensions(face, demand, charge, *, cap_type=(), progress=None, **options):
    """Preserve the D430 search prefix and bind each yielded colored matching.

    D430 already enumerates all names/canonical orders for each exact occupation.
    Its duplicate-span and order tests are equivalent to the forced bands.
    The added certificate check never generates another scientific traversal.
    """
    report = {} if progress is None else progress
    checked = 0
    generated = d430_faces.extensions(face, demand, charge, cap_type=cap_type,
                                       progress=report, **options)
    try:
        for program in generated:
            old_cursor = report["cursor"]
            report["cursor"] = dict(action="colored_order_check", prior_cursor=old_cursor, completed=checked)
            receipt = colored_order(face, program, demand, charge)
            checked += 1
            report["colored_order_checks"] = checked
            report["cursor"] = old_cursor
            yield dict(program, colored_order=receipt)
    except cap_type as exc:
        report.update(status="INCOMPLETE", reason=str(exc))
    finally:
        generated.close()
        report["colored_order_checks"] = checked
