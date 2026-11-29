"""Complete bounded D235 traversal of the exact tagged, growth-marked frontier."""

from itertools import product
from sys import getsizeof

HOSTS = ("L1", "L2", "L3", "L4", "H1", "H2", "H3", "H4", "L7", "L8")
STATES = {
    1: ((1 << 7) | (1 << 9), (1 << 0) | (1 << 2)),  # S2
    2: (1 << 9, 1),                                # S1
    3: (0, 0),                                     # S0
    4: (1 << 8, 2),                                # S-1
}


def problem(placement):
    low, high = placement
    n, remainder = divmod(sum(low) + sum(high), 2)
    if remainder or not 8 <= n <= 15:
        raise ValueError("unregistered half-width")
    inputs = [set(range(n)) - {2} | {n + 2}, set(range(-2, n - 2))]
    outputs = [set(range(n - 4)) - {1} | {n - 3}, set(range(-2, n + 2))]
    limits = list(low + high) + [1, 1]
    limits[2] -= 1
    limits[3] -= 1
    required = sum(1 << k for k in range(4) if 5 in (low[k], high[k]))
    return n, inputs, outputs, tuple(limits), required


def transition_column(column, mask_in, mask_out, free, scheduled, counts, limits, budget):
    due = scheduled & 3
    if due & ~mask_out:
        return
    available = free | ((mask_out ^ due) << 10)
    reserved = scheduled ^ due
    lanes = [i for i in range(2) if (1 << i) & mask_in]
    choices = tuple(i for i, (a, b) in enumerate(zip(counts, limits, strict=True)) if a < b)
    for selection in product(choices, repeat=len(lanes)):
        budget.charge()
        spare, future, tally = available, reserved, list(counts)
        rows = []
        for lane, host in zip(lanes, selection, strict=True):
            tally[host] += 1
            if tally[host] > limits[host]:
                break
            tag = HOSTS[host]
            high = tag[0] == "H"
            dest = lane ^ high
            shift = (3 - int(tag[1:])) * (1 if dest == 0 else -1)
            if shift <= 0:
                mask = 1 << (2 * (shift + 5) + dest)
                if not spare & mask:
                    break
                spare ^= mask
            else:
                mask = 1 << (2 * shift + dest)
                if future & mask:
                    break
                future |= mask
            rows.append((tag, lane, column, dest, column + shift))
        else:
            if not (spare & 3):
                yield spare >> 2, future >> 2, tuple(tally), tuple(rows)


def key_of(column, free, scheduled, counts, seen):
    key = column + 2
    key = (key << 10) | free
    key = (key << 10) | scheduled
    key = (key << 4) | seen
    for count in counts:
        key = (key << 3) | count
    return key


def solve(placement, budget):
    from research.d231_unequal_pair_kernel.driver import PlacementLimit

    n, inputs, outputs, limits, required = problem(placement)
    dead = set()
    path = []

    def visit(column, free, scheduled, counts, seen):
        budget.charge()
        if 3 <= column <= n - 4:
            for k, state in STATES.items():
                if (free, scheduled) == state:
                    seen |= required & (1 << (k - 1))
        if column > n - 4 and seen != required:
            return None
        if column == n + 3:
            if not free and not scheduled and counts == limits:
                return tuple(path)
            return None

        key = key_of(column, free, scheduled, counts, seen)
        if key in dead:
            return None
        mask_in = sum(1 << t for t in range(2) if column in inputs[t])
        mask_out = sum(1 << t for t in range(2) if column in outputs[t])
        for f, p, q, rows in transition_column(column, mask_in, mask_out, free, scheduled, counts, limits, budget):
            before = len(path)
            path.extend(rows)
            result = visit(column + 1, f, p, q, seen)
            if result is not None:
                return result
            del path[before:]
        if len(dead) >= budget.limits["max_states_per_placement"]:
            raise PlacementLimit("PRIMARY_STATES")
        dead.add(key)
        if getsizeof(dead) + len(dead) * getsizeof((1 << 59) - 1) > budget.limits["max_memo_bytes"]:
            raise PlacementLimit("PRIMARY_MEMO_BYTES")
        return None

    return visit(-2, 0, 0, (0,) * len(HOSTS), 0)
