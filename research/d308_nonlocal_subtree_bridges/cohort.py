"""Frozen D308 common-center faces, exact root/count variants, and disjoint controls."""

from research.d293_compact_spectrum.model import need
from research.d305_consistent_band_supply.cohort import literal
from research.d307_structural_affine_realizability.cohort import fixed_rows as prior_fixed_rows, literal_branch


FACES = (
    ("Y1", ("v0", "v1", "v2", "v3"),
     (("v0", "v1"), ("v1", "v2"), ("v2", "v3")), ("v0", "v1", "v2", "v3"),
     (1, 0, 2, 1), ("v0", "v2"), "v1", 2880),
    ("Y2", ("v0", "v1", "v2", "v3", "v4", "a", "b"),
     (("v0", "v1"), ("v1", "v2"), ("v2", "v3"), ("v3", "v4"), ("v1", "a"), ("v3", "b")),
     ("v0", "v1", "v2", "v3", "v4"), (1, 1, 0, 1, 1, 1, 1), ("v1", "v3"), "v2", 311040),
    ("Y3", ("x", "a", "b", "c", "d"), (("x", "a"), ("x", "b"), ("x", "c"), ("x", "d")),
     ("a", "x", "b"), (0, 1, 2, 1, 1), ("a", "b"), "x", 17280),
    ("Y4", ("x", "y", "z", "a", "b", "c", "d"),
     (("c", "y"), ("y", "x"), ("x", "z"), ("z", "d"), ("x", "a"), ("x", "b")),
     ("c", "y", "x", "z", "d"), (0, 1, 1, 1, 1, 1, 1), ("y", "a", "b"), "x", 886464),
)


def face(key, names, edges, spine, listed, G, center, charge):
    branches = []
    s = len(edges)
    m = 1024 + (s + sum(listed)) % 2
    for root in G:
        for extra in (None, *(v for v in G if v != root)):
            q = list(listed)
            if extra is not None:
                q[names.index(extra)] += 2
            variant = "base" if extra is None else "plus2-" + extra
            branch = literal_branch(key + "-" + root + "-" + variant, names, edges, spine, q, G, root, m, charge)
            branches.append(branch | dict(extra=extra, center=center, base_listed=list(listed)))
    charge(len(branches))
    patterns = sum((2**s) * (3**(a["retained"]["b"] - s)) for a in branches)
    return dict(key=key, branches=branches, total_raw_patterns=patterns)


def freeze(charge):
    rows = []
    for key, names, edges, spine, listed, G, center, count in FACES:
        row = face(key, names, edges, spine, listed, G, center, charge)
        need(row["total_raw_patterns"] == count, "registered raw type count")
        rows.append(row)
    return rows


def fixed_rows(charge):
    r = {}
    spine = ("r", "p", "x", "t")
    edges = tuple(zip(spine[:-1], spine[1:], strict=True))
    r["F128"] = literal_branch("F128", spine, edges, spine, (2, 0, 0, 3), ("r", "t"), "r", 128, charge)
    r["F166"] = literal("F166", spine, edges, spine, "r", (158, 0, 0, 5), 8, charge)
    spine = ("r", "p", "x", "y", "t")
    names = (*spine, "a")
    edges = (*tuple(zip(spine[:-1], spine[1:], strict=True)), ("x", "a"))
    r["F416"] = literal_branch("F416", names, edges, spine, (2, 0, 0, 0, 2, 1), ("r", "t"), "r", 416, charge)
    r["F538"] = literal("F538", names, edges, spine, "r", (526, 0, 0, 0, 6, 1), 25, charge)
    spine = ("r", "j", "p", "x", "y", "t")
    names = (*spine, "a", "b")
    edges = (*tuple(zip(spine[:-1], spine[1:], strict=True)), ("p", "a"), ("p", "b"))
    r["Prefix"] = literal_branch("Prefix", names, edges, spine, (1, 1, 0, 0, 0, 2, 1, 1),
                                 ("r", "t"), "r", 1025, charge)
    spine = ("r", "p", "u", "t")
    edges = tuple(zip(spine[:-1], spine[1:], strict=True))
    r["Lazy"] = face("FixedLazy", spine, edges, spine, (1, 0, 0, 2), ("r","t"), None, charge)
    return dict(bridge=r, prior=prior_fixed_rows(charge))
