"""Exact original D303 roster and independent D302 sweep restrictions."""

from research.d293_compact_spectrum.model import need
from research.d302_transfer_renewal.cohort import core_data, seeds as auxiliary_seeds


SPECIFICATIONS = (
    ("A", "23", 4, (("v1", "a"), ("v2", "b")), (2, 0, 0, 1, 2, 3)),
    ("B", "23", 3, (("v0", "a0"), ("v0", "a1"), ("v1", "b0"), ("v2", "c0")),
     (0, 1, 0, 2, 2, 2, 3)),
    ("C", "30", 5, (("v1", "a0"), ("v1", "a1"), ("v3", "b0"), ("v3", "b1")),
     (3, 1, 0, 1, 1, 1, 1, 1, 1)),
    ("D", "", 6, (("v1", "a0"), ("v1", "a1"), ("v4", "b0"), ("v3", "c0")),
     (1, 0, 0, 1, 0, 1, 2, 3, 1, 2)),
    ("E", "", 7, (("v1", "a"), ("v3", "b0"), ("v3", "b1"), ("v5", "c")),
     (1, 0, 1, 0, 0, 0, 1, 2, 1, 3, 2)),
)


def freeze(charge):
    originals = []
    for key, suffix, spine, branches, quotas in SPECIFICATIONS:
        entry = core_data(key, spine, branches, sum(quotas), [(suffix, quotas)])
        charge(1 + 4 * entry["goals"][0]["row"]["order"])
        originals.append(entry)
    return originals


def crosswalk(originals, previous):
    for current, old, suffix in zip(originals[:3], previous, ("23", "23", "30"), strict=True):
        goal = next(g for g in old["goals"] if g["row"]["case"] == old["key"] + suffix)
        need(current == old | {"goals": [goal]}, "literal D302 original and reversal identity")


def seeds(case, charge):
    n = len(case["core"])
    results = {}
    for source, full in auxiliary_seeds(case, charge).items():
        coordinates = full["coords"][:n]
        charge(n)
        if coordinates not in results.values():
            results[source] = coordinates
    return results


def fixed_fixtures():
    return [
        core_data("P4", 2, (), 2, [("", (1, 1))]),
        core_data("P3core", 3, (), 3, [("", (1, 0, 2))]),
        core_data("A12fixed", 4, (("v1", "a"), ("v2", "b")), 6, [("", (2, 0, 0, 1, 1, 2))]),
        core_data("P5root", 3, (), 2, [("", (1, 0, 1))]),
        core_data("Star", 1, (), 3, [("", (3,))]),
        core_data("Edge", 2, (), 0, [("", (0, 0))], require_nonleaf=False),
        core_data("Singleton", 1, (), 0, [("", (0,))], require_nonleaf=False),
    ]
