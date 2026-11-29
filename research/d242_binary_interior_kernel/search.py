"""D229 unused-resource MRV, using one immutable row pool and integer masks."""
def ones(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def solve(problem, charge):
    host_id = {host: i for i, host in enumerate(problem.demands)}
    input_id = {v: i for i, v in enumerate(problem.inputs)}
    weight_id = {v: i for i, v in enumerate(problem.weights)}
    demand = list(problem.demands.values())
    host_masks = [0] * len(host_id)
    input_masks = [0] * len(input_id)
    weight_masks = [0] * len(weight_id)
    indexed = []
    if len(problem.rows) > 4096 or len(problem.inputs) + 1 > 64:
        raise ValueError("model/frame bound")
    for j, (host, i, w) in enumerate(problem.rows):
        charge(1)
        a, b, c = host_id[host], input_id[i], weight_id[w]
        bit = 1 << j
        host_masks[a] |= bit
        input_masks[b] |= bit
        weight_masks[c] |= bit
        indexed.append((a, b, c))
    path = []

    def visit(inputs, weights, active):
        charge(1)
        if not inputs:
            if not weights and not any(demand):
                return problem.fixed + tuple(problem.rows[j] for j in path)
            return None
        charge(len(demand))
        if any(q > (host_masks[k] & active).bit_count()
               for k, q in enumerate(demand) if q):
            return None
        best, bound = 0, len(problem.rows) + 1
        for mask, columns in ((inputs, input_masks), (weights, weight_masks)):
            for k in ones(mask):
                charge(1)
                current = columns[k] & active
                size = current.bit_count()
                if size < bound:
                    best, bound = current, size
                    if not bound:
                        return None
        for j in ones(best):
            charge(1)
            a, b, c = indexed[j]
            demand[a] -= 1
            removed = input_masks[b] | weight_masks[c]
            if not demand[a]:
                removed |= host_masks[a]
            path.append(j)
            found = visit(inputs ^ (1 << b), weights ^ (1 << c), active & ~removed)
            if found is not None:
                return found
            path.pop()
            demand[a] += 1
        return None

    return visit((1 << len(input_id))-1, (1 << len(weight_id))-1, (1 << len(indexed))-1)
