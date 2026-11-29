"""Signed-cycle core traversal with the retained R226 auxiliary consumer."""
from itertools import permutations, product
from math import prod

from lcl.allocation import complete_two_host


def signed_indices(parents, successors, signs, m):
    """Return one exact index tuple for the signed permutation, or None."""
    constants = [b if sign == 1 else m - b for b, sign in zip(parents, signs)]
    indices = {}
    for start in range(len(parents)):
        if start in indices:
            continue
        cycle = [start]
        while successors[cycle[-1]] != start:
            cycle.append(successors[cycle[-1]])
        numerator, scale = 0, 1
        for i in cycle:
            numerator = signs[i] * numerator + constants[i] * scale
            scale *= 2
        first, tail = divmod(numerator, scale - prod(signs[i] for i in cycle))
        if tail:
            return None
        value = first
        for i in cycle:
            if not 0 <= value <= m // 2 or value == parents[i]:
                return None
            if (value + parents[i]) % 2 != (signs[i] == -1):
                return None
            indices[i] = value
            value, tail = divmod(signs[i] * value + constants[i], 2)
            if tail:
                return None
        if value != first:
            raise ArithmeticError("signed-cycle consistency failure")
    return tuple(indices[i] for i in range(len(parents)))


def closure(extra, labels, m):
    supplied = sorted(labels[e] for e in extra)
    images = []
    for e, pair in extra.items():
        total = labels[e] + labels[pair["parent"]]
        images.append((m - total if total % 2 else total) // 2)
    return sorted(images) == supplied


def core_consumer(auxiliary, core):
    host_names = tuple(auxiliary["spine"])
    result = complete_two_host(auxiliary, core, host_names)
    status = result["status"]
    if status == "SAT" and isinstance(result["labels"], dict):
        if any(result["labels"].get(v) != label for v, label in core.items()):
            raise ArithmeticError("R226 moved a fixed core label")
        return result["labels"]
    if status == "RESTRICTED_INFEASIBLE" and result["labels"] is None:
        return None
    raise ArithmeticError(f"unexpected R226 status: {status}")


def search(target, charge):
    auxiliary = target["auxiliary"]
    extras = tuple(sorted(target["extra"]))
    parent_names = tuple(target["extra"][e]["parent"] for e in extras)
    distinct_parents = tuple(dict.fromkeys(parent_names))
    hubs = tuple(auxiliary["spine"])
    alphabet = set(range(len(auxiliary["vertices"])))
    m = len(target["original"]["edges"])
    core_names = set(extras + parent_names + hubs)
    core_edges = [(x, y) for x, y in auxiliary["edges"] if {x, y} <= core_names]
    for ordered in permutations(sorted(alphabet), 2):
        charge("primary", "parent")
        fixed = dict(zip(distinct_parents, ordered))
        parents = tuple(fixed[name] for name in parent_names)
        for successors in permutations(range(len(extras))):
            charge("primary", "permutation")
            for signs in product((1, -1), repeat=len(extras)):
                charge("primary", "signed_key")
                extra_values = signed_indices(parents, successors, signs, m)
                if extra_values is None or len(set(extra_values) | set(ordered)) != 6:
                    continue
                if len({abs(x - y) for x, y in zip(extra_values, parents)}) != 4:
                    continue
                core = fixed | dict(zip(extras, extra_values))
                if not closure(target["extra"], core, m):
                    raise ArithmeticError("signed key violated the direct closure guard")
                for hub_values in permutations(sorted(alphabet - set(core.values())), 2):
                    charge("primary", "hub")
                    assignment = core | dict(zip(hubs, hub_values))
                    if len({abs(assignment[x] - assignment[y]) for x, y in core_edges}) != len(core_edges):
                        continue
                    charge("primary", "r226")
                    witness = core_consumer(auxiliary, assignment)
                    if witness is not None:
                        return witness
    return None
