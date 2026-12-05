"""Independent integer pool count for operands admitted by the D357 worker."""


def count_pools(rows, differences, hosts, quotas, meter):
    """Return the exact allocation count and first host-index tuple, if any.

    Rows and differences are strictly increasing integer inventories. Hosts
    are actual core labels in the caller's frozen host-name order. Each
    remaining-quota proposal is charged even if its physical difference fails.
    The worker owns scope admission, cap handling, and literal reconstruction.
    """
    if not callable(meter):
        raise ValueError("D357 allocation meter required")
    if not all(type(values) in (list, tuple) for values in (rows, differences, hosts, quotas)):
        raise ValueError("D357 allocation operands must be finite ordered sequences")
    length = len(rows)
    host_count = len(hosts)
    meter("events", 55 + 22 * length + 12 * len(differences) + 24 * host_count + 8 * len(quotas))
    if len(differences) != length or len(quotas) != host_count:
        raise ValueError("D357 allocation inventory sizes do not agree")
    if (any(type(label) is not int or label < 0 for label in rows)
            or any(type(weight) is not int or weight < 1 for weight in differences)
            or any(type(label) is not int or label < 0 for label in hosts)
            or any(type(quota) is not int or quota < 0 for quota in quotas)):
        raise ValueError("D357 allocation operands require literal integer resources")
    if any(left >= right for left, right in zip(rows, rows[1:])):
        raise ValueError("D357 unused labels must be strictly increasing")
    if any(left >= right for left, right in zip(differences, differences[1:])):
        raise ValueError("D357 unused differences must be strictly increasing")
    if len(set(hosts)) != host_count or set(rows).intersection(hosts):
        raise ValueError("D357 physical host labels repeat or occupy a residual row")
    if sum(quotas) != length:
        raise ValueError("D357 quotas must assign every residual row exactly once")

    residual = set(differences)
    vacant = list(quotas)
    consumed = set()
    assignment = [0] * length
    count = 0
    first = None

    def visit(row_index):
        nonlocal count, first
        meter("events", 14)
        if row_index == length:
            meter("events", 16 + 6 * host_count + 7 * length)
            if consumed != residual or any(vacant):
                raise ArithmeticError("D357 complete pool did not exhaust its resources")
            count += 1
            if first is None:
                first = tuple(assignment)
            return

        label = rows[row_index]
        for host_index, host_label in enumerate(hosts):
            meter("events", 7)
            if not vacant[host_index]:
                continue
            meter("events", 22)
            meter("attempts", 1)
            weight = abs(label - host_label)
            if weight not in residual or weight in consumed:
                continue
            meter("events", 24)
            assignment[row_index] = host_index
            vacant[host_index] -= 1
            consumed.add(weight)
            visit(row_index + 1)
            consumed.remove(weight)
            vacant[host_index] += 1

    visit(0)
    return count, first
