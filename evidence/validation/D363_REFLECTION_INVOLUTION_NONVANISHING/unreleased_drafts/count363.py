"""Literal integer grade counts for an admitted D363 residual frame.

The caller binds the physical core, exact inventories, admission and meter.
This recurrence counts all actual host words, including cancelling pairs.
"""


def count_grades(core_labels: dict, quota: dict, R: tuple, D: tuple, charge):
    """Return dense integer counts and a dictionary of first words by grade.

    R and D must be strictly increasing tuples of positive integers. A host
    omitted from quota has no receipts. The returned words are ordered by R
    and use lexicographic order of original host names for ties.

    charge(attempts, events) is called before work. A caller's cap exception
    propagates and this routine then returns no count.
    """
    if not callable(charge):
        raise ValueError("D363 literal comparator requires a charge callback")
    if type(core_labels) is not dict or type(quota) is not dict:
        raise ValueError("D363 core and quota must be literal dictionaries")
    if type(R) is not tuple or type(D) is not tuple:
        raise ValueError("D363 residual resources must be ordered tuples")

    size = len(R)
    host_bound = len(core_labels) + len(quota)
    charge(1, 96 + 48 * (size + len(D) + host_bound) + 8 * host_bound ** 2)
    if any(type(name) is not str or not name for name in core_labels):
        raise ValueError("D363 comparator requires actual nonempty string names")
    if any(type(label) is not int or label < 0 for label in core_labels.values()):
        raise ValueError("D363 comparator requires literal nonnegative core labels")
    if any(type(name) is not str or name not in core_labels for name in quota):
        raise ValueError("D363 quota refers to an absent physical host")
    if any(type(receipts) is not int or receipts < 0 for receipts in quota.values()):
        raise ValueError("D363 comparator requires exact nonnegative quotas")
    if size != len(D) or sum(quota.values()) != size:
        raise ValueError("D363 integer comparator inventory sizes disagree")
    for inventory in (R, D):
        if any(type(number) is not int or number < 1 for number in inventory):
            raise ValueError("D363 residual resources must be literal positive integers")
        if any(left >= right for left, right in zip(inventory, inventory[1:])):
            raise ValueError("D363 residual inventory repeats or is unordered")
    used_core_labels = set(core_labels.values())
    if len(used_core_labels) != len(core_labels) or used_core_labels.intersection(R):
        raise ValueError("D363 literal frame reuses a core coordinate")

    hosts = tuple(sorted(name for name in quota if quota[name]))
    host_labels = tuple(core_labels[name] for name in hosts)
    remaining = [quota[name] for name in hosts]
    available = set(D)
    word = [""] * size
    counts = [0] * (size + 1)
    first = {}

    def visit(row_index, grade):
        charge(0, 16)
        if row_index == size:
            charge(0, 24 + 5 * (size + len(hosts)))
            if available or any(remaining):
                raise ArithmeticError("D363 completed word left unspent resources")
            counts[grade] += 1
            if grade not in first:
                first[grade] = tuple(word)
            return

        label = R[row_index]
        for index, host_label in enumerate(host_labels):
            charge(1, 28)
            if remaining[index] == 0:
                continue
            signed = label - host_label
            weight = abs(signed)
            if weight not in available:
                continue

            charge(0, 36)
            word[row_index] = hosts[index]
            remaining[index] -= 1
            available.remove(weight)
            next_grade = grade + int(host_label > 0 and signed > 0)
            visit(row_index + 1, next_grade)
            available.add(weight)
            remaining[index] += 1

    visit(0, 0)
    charge(0, 16 + 4 * (size + 1))
    return tuple(counts), first
