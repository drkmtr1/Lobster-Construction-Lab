"""Exact clamped registry and deterministic placement order."""

from itertools import combinations_with_replacement, permutations, product

PAIR = {"A": (1, 1), "B": (1, 3), "C": (1, 5), "D": (3, 3), "E": (3, 5), "F": (5, 5)}


def registry():
    for key in map("".join, combinations_with_replacement(PAIR, 4)):
        values = set(x for p in key for x in PAIR[p])
        if {1, 5} <= values:
            yield key


def retained_type(key):
    a, b, c, d, e, f = (key.count(s) for s in PAIR)
    if d + e + f == 0:
        # Includes CCCC by the separate four-partner shift word.
        return True
    if a == 3 and e + f == 1:
        return True
    if a == 2 and d + e + f == 2:
        return True
    if d == 0 and e + f == 1 and b + c >= 1:
        return True
    if a == 1 and f >= 1 and d + e + f >= 2:
        return True
    if a == 1 and e >= 2 and f == 0:
        return True
    return a == 0 and f >= 1 and e + f >= 2 and b + c >= 1


def placements(key):
    out = set()
    for order in set(permutations(key)):
        oriented = [(PAIR[p], PAIR[p][::-1]) if p in "BCE" else (PAIR[p],) for p in order]
        for pairs in product(*oriented):
            low, high = tuple(zip(*pairs, strict=True))
            out.add((low, high))
    return tuple(sorted(out))


def registered(config, poll):
    all_keys = tuple(registry())
    if len(all_keys) != config["initial_keys"]:
        raise ValueError("initial registry length mismatch")
    residual, initial_placements = [], 0
    for key in all_keys:
        poll()
        orders = placements(key)
        initial_placements += len(orders)
        if not retained_type(key):
            residual.append((key, orders))
    if (tuple(key for key, _ in residual) != tuple(config["residual"])
            or len(residual) != config["aggregate_keys"]
            or initial_placements != config["initial_placements"]
            or sum(len(orders) for _, orders in residual) != config["ordered_placements"]):
        raise ValueError("registered residual mismatch")
    return tuple(residual)
