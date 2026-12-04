"""Registered native controls outside the six research originals."""

from hashlib import sha256
from itertools import permutations
from math import gcd
import time

from cycles345 import KEYS, Meter, classify, geometry, graph_data, greedy_signature, nested_edges, run_case, witness
from comparator345 import CAPS, ComparatorStop, compare_case
from fiber import read, require, save, signal, verifier

FIXTURES = ("elementary", "geometry", "affine", "packets", "literal", "cross", "inventory",
            "oracle", "prefix", "cap", "interrupt", "wall", "memory")


def fixture(name, core_edges, quota, spine=None):
    names = [str(i) for i in range(len(quota))]
    edges = [[str(a), str(b)] for a, b in core_edges]
    added = [[u, f"x:{u}:{j}"] for i, u in enumerate(names) for j in range(quota[i])]
    path = names if spine is None else [str(v) for v in spine]
    graph = {"vertices": names + [v for _, v in added], "edges": edges + added, "spine": path}
    return {"id": name, "core": names, "core_edges": edges, "quota": list(quota),
            "original": graph, "reverse": graph | {"spine": list(reversed(path))},
            "reversal": {v: v for v in graph["vertices"]}}


def rejects(fn, message):
    try:
        fn()
    except ValueError as error:
        require(message in str(error), "UNEXPECTED_ADVERSE")
    else:
        raise ValueError("ADVERSE_ACCEPTED " + message)


def fixed_case(row, coord, owners, expected, checked, *, max_pendants=5):
    names, edges, leaves, m = graph_data(row, checked, max_pendants=max_pendants)
    levels = sorted(coord)
    rank = tuple(levels.index(h) for h in coord)
    i = nested_edges(rank, edges)
    require(i is not None, "FIXED_CORE_RANK")
    free, cells, inverse = geometry(i, levels, m)
    require(len(owners) == len(free) and sorted(abs(x - coord[u]) for x, u in zip(free, owners))
            == sorted(inverse), "FIXED_LITERAL_INVENTORY")
    flag, cycles = classify(free, cells, inverse, coord, owners)
    require(flag == expected, "FIXED_CYCLE_FLAG")
    return witness(row, checked, names, leaves, coord, free, owners, cycles, {})


def affine_checks():
    def anchor_set(word, widths, bands):
        eps, offset = 1, 0
        saved = []
        for sign, delta in word:
            saved.append((eps, offset))
            eps, offset = sign * eps, sign * offset + delta
        good = []
        for candidate in range(1, widths[0] + 1):
            points = [(band, s * candidate + c) for band, (s, c) in zip(bands, saved)]
            if eps * candidate + offset == candidate and len(set(points)) == len(points) and all(
                    1 <= t <= w for (_, t), w in zip(points, widths)):
                good.append(candidate)
        return good

    require(anchor_set([(1, 2), (1, -2)], [5, 5], [0, 0]) == [1, 2, 3], "POSITIVE_CLOSURE")
    require(anchor_set([(-1, 6)], [5], [0]) == [3] and not anchor_set([(-1, 5)], [5], [0]),
            "NEGATIVE_CLOSURE_MIDPOINT")
    require(not anchor_set([(1, 0), (1, 0)], [5, 5], [0, 0]), "REPEATED_WORD_CELLS")
    require(anchor_set([(-1, 6), (-1, 6)], [5, 5], [0, 0]) == [1, 2, 4, 5],
            "OPPOSITE_SLOPE_COLLISION")
    return {"closures": 5}


def packet_checks():
    def capacity(p, q, w):
        g = gcd(p, q)
        length = (p + q) // g
        return sum(len(range(r, w + 1, g)) // length for r in range(1, g + 1))

    require([capacity(4, 6, w) for w in (8, 9, 10, 18, 19, 20)] == [0, 1, 2, 2, 3, 4],
            "UNEQUAL_RESIDUE_BOUNDARY")
    require(capacity(2, 2, 3) == 1 and capacity(2, 2, 4) == 2, "EQUAL_SHIFTS")
    steps = ((2, 0), (2, 0), (2, 0), (-3, 1), (-3, 1))
    require(tuple(d for d, _ in greedy_signature(steps)) == (2, -3, 2, -3, 2), "GREEDY_ROTATION")
    require(greedy_signature(((2, 0), (3, 1), (-1, 2), (-4, 3))) is not None,
            "MULTIPLE_COLORS")
    require(greedy_signature(((1, 0), (-1, 1), (3, 2), (-3, 3))) is None, "NONMINIMAL_PACKET")
    require(capacity(4, 6, 9) * 5 != 9 and capacity(4, 6, 10) * 5 == 10,
            "NO_IDENTITY_DIVISIBILITY")
    return {"residue_boundaries": 6, "packet_controls": 5}


def control(key, out, limits):
    checked = verifier()
    row = fixture(key, [(0, 1)], [1, 1])
    if key in ("oracle", "prefix", "cap", "interrupt", "wall"):
        if key in ("interrupt", "wall"):
            signal(out / "exercising.json", {"fixed": True})
            until = time.monotonic() + 10
            while not (out / "stop.request").exists():
                require(time.monotonic() < until, "STOP_FIXTURE_TIMEOUT")
                time.sleep(.015)
        use = limits | ({"maps": 1} if key == "cap" else {})
        result = run_case(row, out, checked, Meter(use, out), mode="fixture",
                          fixture_prefix=1 if key == "prefix" else None)
        if key == "oracle":
            g = row["original"]
            hits = 0
            for p in permutations(range(4)):
                h = dict(zip(g["vertices"], p))
                hits += sorted(abs(h[u] - h[v]) for u, v in g["edges"]) == [1, 2, 3]
            trace = (out / "primary.bin").read_bytes()
            ranks = (out / "ranks.bin").read_bytes()
            independent = compare_case(row, trace, ranks)
            require(hits == sum(v for k, v in result["classification"].items() if k)
                    == sum(independent["positive_named_by_flag"].values()), "FIXED_LITERAL_ORACLE")
            rejects(lambda: compare_case(row, trace[:-1], ranks), "COMPARATOR_SHORT_FRAME")
            try:
                compare_case(row, trace, ranks, limits=CAPS | {"events": 1})
            except ComparatorStop as error:
                require(str(error) == "events" and not any(error.counts.values()), "SETUP_CAP_CHARGED_PAST_LIMIT")
            else:
                raise ValueError("COMPARATOR_SETUP_CAP_NOT_ENFORCED")
            save(out / "oracle.json", {"literal_attempts": 24, "hits": hits, "comparator": independent})
        return
    if key == "elementary":
        for n in (1, 2, 5):
            g = {"vertices": list(map(str, range(n))), "edges": [["0", str(i)] for i in range(1, n)],
                 "spine": ["0"]}
            require(checked.verify_certificate(g, {str(i): i for i in range(n)})["valid"], "ELEMENTARY")
        detail = {"orders": [1, 2, 5]}
    elif key == "geometry":
        require(nested_edges((0, 1, 2), [(0, 1), (1, 2)]) is None, "NONNESTED")
        require(sum(nested_edges(r, [(0, 1), (0, 2), (0, 3)]) is not None
                    for r in permutations(range(4))) == 12, "NESTED_ORDER_COUNT")
        free, cells, inverse = geometry([(0, 1), (0, 2)], (0, 1, 2), 3)
        require(free == [3] and cells[3][:2] == (2, 0) and inverse == {3: 3}, "EMPTY_EXTERIOR")
        g = fixture("alternate-loop", [(0, 1)], [2, 1])
        detail = fixed_case(g, (0, 4), [0, 1, 0], 15, checked)
        require(any(x == y and host == "1" for word in detail["cycles"] for x, y, host, *_ in word),
                "ALT_COLOR_LOOP")
    elif key == "affine":
        detail = affine_checks()
    elif key == "packets":
        detail = packet_checks()
    elif key == "literal":
        g = fixture("long-rotation", [(0, 1), (1, 2), (2, 3), (3, 4)], [1, 2, 0, 0, 3])
        rejects(lambda: graph_data(g, checked), "ACTUAL_QUOTAS")
        long = fixed_case(g, (4, 5, 1, 10, 0), [1, 1, 4, 4, 4, 0], 15, checked, max_pendants=6)
        require(any(len(word) == 4 for word in long["cycles"]), "LONG_ROTATION")
        g = fixture("reflected-long", [(0, 1), (1, 2)], [3, 1, 1])
        reflected = fixed_case(g, (1, 0, 7), [2, 0, 0, 0, 1], 3, checked)
        g = fixture("multiple-packets", [(0, 1), (1, 2), (2, 3), (3, 4)], [2, 0, 0, 0, 2])
        many = fixed_case(g, (2, 3, 1, 8, 0), [4, 0, 4, 0], 15, checked)
        detail = {"long": long, "reflected": reflected, "multiple": many}
    elif key == "cross":
        g = fixture("cross-only", [(0, 1), (0, 2), (0, 3)], [2, 1, 1, 1], [0])
        detail = fixed_case(g, (0, 4, 6, 8), [1, 0, 3, 2, 0], 5, checked)
    elif key == "inventory":
        rejects(lambda: graph_data(row | {"quota": [0, 2]}, checked), "ACTUAL_QUOTAS")
        rejects(lambda: graph_data(row | {"reversal": {}}, checked), "LITERAL_REVERSAL")
        require(not checked.verify_certificate(row["original"], dict.fromkeys(row["original"]["vertices"], 0))["valid"],
                "BAD_LABELS")
        rejects(lambda: run_case(row, out, checked, Meter(limits, out), fixture_prefix=1), "FIXTURE_PREFIX_SCIENCE")
        detail = {"rejections": 4}
    elif key == "memory":
        try:
            block = bytearray(220 << 20)
            del block
        except MemoryError:
            detail = {"memory_rejected": True}
        else:
            raise ValueError("MEMORY_LIMIT_NOT_ENFORCED")
    else:
        raise ValueError("UNREGISTERED_CONTROL")
    counts = dict.fromkeys(KEYS, 0)
    counts["events"] = 25000
    if key == "geometry":
        counts["ranks"] = 24
    save(out / "result.json", {"id": key, "status": "PASS", "counts": counts, "details": detail,
                               "trace_bytes": 0, "trace_sha256": sha256(b"").hexdigest()})
