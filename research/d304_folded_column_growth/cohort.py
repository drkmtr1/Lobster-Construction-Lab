"""Literal D304 cohort, fixed growth operands and independent source restrictions."""

from research.d302_transfer_renewal.cohort import core_data, seeds as source_sweeps
from research.d293_compact_spectrum.model import need


SPEC = (
    ("B", 3, (("v0", "a0"), ("v0", "a1"), ("v1", "b0"), ("v2", "c0")),
     (0, 1, 0, 2, 2, 2, 1), "c0", 128),
    ("D", 6, (("v1", "a0"), ("v1", "a1"), ("v4", "b0"), ("v3", "c0")),
     (1, 0, 0, 1, 0, 1, 2, 1, 1, 2), "v5", 176),
    ("E", 7, (("v1", "a"), ("v3", "b0"), ("v3", "b1"), ("v5", "c")),
     (1, 0, 1, 0, 0, 0, 1, 2, 1, 1, 2), "v6", 193),
    ("H", 8, (("v1", "a0"), ("v1", "a1"), ("v3", "b0"), ("v5", "c0"), ("v5", "c1"), ("v6", "d0")),
     (1, 0, 2, 0, 1, 0, 0, 2, 1, 2, 1, 2, 1, 2), "b0", 240),
)


def freeze(charge):
    rows = []
    for key, width, branches, q, anchor, expected in SPEC:
        size = width + len(branches) - 1
        B = size + 2
        m = 16 * B + (size + sum(q)) % 2
        names = [f"v{i}" for i in range(width)] + [v for _, v in branches]
        need(len(q) == len(names), "literal base quota width")
        n = names.index(anchor)
        extra = m - size - sum(q)
        need(m == expected and extra >= 0 and extra % 2 == 0 and q[n] > 0, "actual base anchor growth")
        quota = tuple(d + (extra if i == n else 0) for i, d in enumerate(q))
        row = core_data(key, width, branches, sum(quota), [("", quota)])
        charge(1 + 8 * (m + 1))
        rows.append(row | dict(B=B, anchor=anchor, seam=4 * B, minimum=list(q)))
    return rows


def compare_prior(originals, prior):
    old = {c["key"]: c for c in prior}
    for case in originals[:3]:
        need(all(case[x] == old[case["key"]][x] for x in ("core", "edges", "spine")), "retained actual D303 core only")


def seeds(case, charge):
    sources = {}
    n = len(case["core"])
    for source, full in source_sweeps(case, charge).items():
        h = full["coords"][:n]
        charge(n)
        if h not in sources.values():
            sources[source] = h
    return sources


def fixed_rows():
    def fixed(key, q):
        return core_data(key, 3, (), sum(q), [("", q)]) | dict(B=1, anchor="v2", seam=8)
    return [fixed("F31", (2, 2, 25)), fixed("F32", (2, 2, 26)),
            fixed("F43", (2, 6, 33)), fixed("F55", (6, 8, 39)), fixed("F50", (4, 10, 34)),
            core_data("P5zero", 3, (), 2, [("", (1, 0, 1))]),
            core_data("Singleton", 1, (), 0, [("", (0,))], require_nonleaf=False)]
