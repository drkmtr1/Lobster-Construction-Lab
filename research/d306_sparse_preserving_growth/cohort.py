"""Literal face registry and disjoint fixed named originals."""

from research.d293_compact_spectrum.model import need
from research.d305_consistent_band_supply.cohort import literal


FACES = (
    ("N1", 6, ("a", "b"), ((2, "a"), (3, "b")),
     (1, 0, 1, 0, 0, 2, 1, 2), ("v0", "v5"), 256),
    ("N2", 7, ("a0", "a1", "b"), ((2, "a0"), (2, "a1"), (4, "b")),
     (2, 0, 0, 1, 0, 0, 1, 2, 1, 1), ("v0", "v6"), 321),
    ("N3", 8, ("a0", "a1", "b0"), ((2, "a0"), (2, "a1"), (5, "b0")),
     (2, 0, 0, 1, 0, 0, 0, 1, 2, 1, 2), ("v0", "v7", "a0"), 353),
    ("N4", 7, ("a0", "a1", "b0", "b1"), ((2, "a0"), (2, "a1"), (4, "b0"), (4, "b1")),
     (1, 0, 0, 2, 0, 0, 2, 1, 1, 2, 3), ("v0", "v6", "a0", "b0"), 352),
)


def face(key, names, edges, spine, listed, roots, B, m, charge):
    branches = []
    for root in roots:
        q = list(listed)
        q[names.index(root)] += m - len(edges) - sum(q)
        need(q[names.index(root)] >= listed[names.index(root)], "nonnegative anchor remainder")
        branches.append(literal(key + "-" + root, names, edges, spine, root, q, B, charge)
                        | {"growing": list(roots)})
    return dict(key=key, listed=list(listed), growing=list(roots), branches=branches)


def freeze(charge):
    rows = []
    for key, length, leaves, extra, listed, roots, expected in FACES:
        charge(4 + length + len(extra))
        spine = tuple(f"v{i}" for i in range(length))
        edges = tuple(zip(spine[:-1], spine[1:], strict=True)) + tuple((spine[i], v) for i, v in extra)
        s = len(edges)
        B = 2 * s + 2
        m = 16 * B + (s + sum(listed)) % 2
        need(m == expected, "registered face size")
        rows.append(face(key, spine + leaves, edges, spine, listed, roots, B, m, charge))
    return rows


FIXED_GROWTH = {
    "F96": ((0, 96, 92), ((1, 4), (2, 46)), (120, 1, 1), (1, 0, 2)),
    "F97": ((0, 96, 92), ((1, 4), (2, 46)), (123, 1, 1), (0, 0, 1)),
    "F112": ((0, 112, 108, 2), ((1, 4), (2, 106), (3, 1)), (150, 1, 15, 1), (2, 0, 1, 3)),
}


def fixed_rows(charge):
    rows = {}
    for key, n, q, B, growing in (
        ("F96", ("r", "p", "w"), (92, 1, 1), 5, ("r", "w")),
        ("F97", ("r", "p", "w"), (93, 1, 1), 5, ("r", "w")),
        ("F112", ("r", "p", "w", "z"), (106, 1, 1, 1), 7, ("r", "w", "z")),
    ):
        edges = tuple(zip(n[:-1], n[1:], strict=True))
        rows[key] = literal(key, n, edges, n, "r", q, B, charge) | {"growing": list(growing)}
        _, _, threshold, increments = FIXED_GROWTH[key]
        new = tuple(q0 + 2 * t for q0, t in zip(threshold, increments, strict=True))
        rows[key + "-grown"] = literal(key + "-grown", n, edges, n, "r", new, B, charge) | {
            "growing": list(growing)}
    n = ("r", "v", "a", "b", "t")
    rows["Unmarked"] = literal("Unmarked", n, (("r", "v"), ("v", "a"), ("v", "b"), ("b", "t")),
                               ("r", "v", "b", "t"), "r", (2, 0, 1, 0, 2), 6, charge)
    rows["Fsmall"] = face("Fsmall", ("r", "w"), (("r", "w"),), ("r", "w"),
                          (1, 1), ("r", "w"), 6, 97, charge)
    rows["Singleton"] = literal("Singleton", ("r",), (), ("r",), "r", (0,), 1, charge)
    return rows
