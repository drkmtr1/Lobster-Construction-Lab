"""Frozen D366 named profiles, independent entry recipes, and bank path."""
from math import gcd

PROFILES = {
    "M1": [[1, 1] + [0] * 3, [2] + [0] * 2],
    "M2": [[1, 1, 1] + [0] * 6, [3] + [0] * 6],
    "M3": [[1, 2] + [0] * 5, [2, 1] + [0] * 5],
    "M4": [[1, 1] + [0] * 3, [2] + [0] * 2, [1, 1] + [0] * 3, [2] + [0] * 2],
    "U1": [[1, 2], [1]],
    "U2": [[1, 1], [], [2], [0, 1]],
    "U3": [[2, 1, 1], [1, 3], [0], [2]],
    "U4": [[1, 1, 1]],
}
ORDERS = (14, 24, 22, 28, 9, 14, 21, 7)


def named_graph(profile):
    """Build literal roles by incidence, independently of lcl.model.build_graph."""
    spine = [f"s:{i}" for i in range(len(profile))]
    roles = {}
    edges = [[left, right] for left, right in zip(spine, spine[1:])]
    for i, quotas in enumerate(profile):
        roles[spine[i]] = {"kind": "spine", "section": i}
        for j, count in enumerate(quotas):
            b = f"b:{i}:{j}"
            roles[b] = {"kind": "branch", "section": i, "branch": j}
            edges.append([spine[i], b])
            for h in range(count):
                l = f"l:{i}:{j}:{h}"
                roles[l] = {"kind": "leaf", "section": i, "branch": j, "leaf": h}
                edges.append([b, l])
    return {"schema_version": 1, "vertices": list(roles), "roles": roles,
            "edges": edges, "spine": spine, "profile": profile}


def verify_roster():
    from lcl.model import build_graph
    from lcl.verify import verify_graph
    entries = []
    for (case, profile), order in zip(PROFILES.items(), ORDERS, strict=True):
        graph = named_graph(profile)
        assert graph == build_graph(profile)
        review = verify_graph(graph)
        assert review["valid"] and len(graph["vertices"]) == order
        entries.append({"case": case, "graph": graph, "graph_digest": review["graph_digest"],
                        "order": order, "entry": "D365" if case.startswith("M") else "BRACKET"})
    return entries


def flat_sweep(graph):
    """Actual D330 flattening labels, with real graph incidences restored by caller."""
    low, high = 1, len(graph["vertices"]) - 1
    labels = {graph["spine"][0]: 0}
    banks = []
    for i, spine in enumerate(graph["spine"]):
        bank_names = sorted(n for n, role in graph["roles"].items()
                            if role["section"] == i and role["kind"] != "spine")
        bank_values = []
        for name in bank_names + graph["spine"][i+1:i+2]:
            if i % 2 == 0:
                labels[name] = high
                high -= 1
            else:
                labels[name] = low
                low += 1
            if name in bank_names:
                bank_values.append(labels[name])
        banks.append(tuple(sorted(bank_values)))
    assert low == high + 1
    return labels, tuple(banks)


def bank_names(graph, i):
    q = graph["profile"][i]
    centers = sorted((f"b:{i}:{j}", c) for j, c in enumerate(q) if c)
    direct = sorted(f"b:{i}:{j}" for j, c in enumerate(q) if not c)
    tails = [sorted(f"l:{i}:{c.split(':')[2]}:{k}" for k in range(t)) for c, t in centers]
    return centers, direct, tails


def d365_seed(case, graph):
    z, banks = flat_sweep(graph)
    cuts, logs = [], []
    for i in range(0, len(banks), 2):
        left, right = (bank_names(graph, j) for j in (i, i+1))
        a, b = (z[x] for x in graph["spine"][i:i+2])
        cuts.append(b - a)
        assert banks[i] == tuple(range(b+1, b+1+len(banks[i])))
        assert banks[i+1] == tuple(range(a+1, a+1+len(banks[i+1])))
        Q = sum(t for _, t in left[0])
        assert Q == sum(t for _, t in right[0])
        if case == "M2":
            assert Q == 3 and i == 0
            offsets = ((7, 11, 12), (10,))
            terminal = (1, 2, 5)
        else:
            M = Q * max(len(left[0]), len(right[0])) + 1
            offsets = tuple(tuple(M + Q*j - sum(h*t for h, (_, t) in enumerate(block[0]))
                                  for j in range(len(block[0]))) for block in (left, right))
            terminal = tuple(range(1, Q+1))
        pair = {"sections": [i, i+1], "a": a, "b": b, "cut": b-a,
                "terminal_indices": terminal, "center_offsets": offsets}
        for side, (block, box, base, opposite, ds) in enumerate(zip(
                (left, right), banks[i:i+2], (b, a), (a, b), offsets, strict=True)):
            centers, direct, tails = block
            assert len(ds) == len(set(ds)) == len(centers)
            center_vals = {base+d for d in ds}
            terminal_vals = {base+d for d in terminal}
            assert center_vals.isdisjoint(terminal_vals) and center_vals | terminal_vals <= set(box)
            for (name, _), d in zip(centers, ds, strict=True):
                z[name] = base + d
            free = sorted(set(box) - center_vals - terminal_vals)
            for name, rank in zip(direct, free, strict=True):
                z[name] = rank
            slots = [n for leaves in tails for n in leaves]
            if case == "M2" and side == 0:
                slots = [tails[1][0], tails[0][0], tails[2][0]]
            for name, v in zip(slots, terminal, strict=True):
                z[name] = opposite + v
        logs.append(pair)
    assert sorted(z.values()) == list(range(len(z)))
    return z, tuple(cuts), logs


def degree_extrema(model):
    """Root the deterministic low class at the first literal name."""
    adjacency = [[] for _ in model.names]
    for u, v in model.edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    color = {0: 0}
    todo = [0]
    for u in todo:
        for v in adjacency[u]:
            if v not in color:
                color[v] = 1 - color[u]
                todo.append(v)
            assert color[v] != color[u]
    assert len(color) == len(model.names)
    banks = [[u for u in range(len(model.names)) if color[u] == c] for c in (0, 1)]
    degrees = [len(a) for a in adjacency]

    def allocation(maximize):
        result = [0] * len(model.names)
        order = [sorted(bank, key=lambda u, c=c: ((1 if c == maximize else -1)*degrees[u], u))
                 for c, bank in enumerate(banks)]
        for rank, u in enumerate(order[0]+order[1]):
            result[u] = rank
        return tuple(result)

    residue = 0
    for bank in banks:
        for v in bank:
            residue = gcd(residue, abs(degrees[v]-degrees[bank[0]]))
    return allocation(False), allocation(True), tuple(map(tuple, banks)), residue


def adjacent_path(start, target):
    """Adjacent label swaps that stably place target names from low rank upward."""
    positions = list(start)
    at = sorted(range(len(start)), key=start.__getitem__)
    target_order = sorted(range(len(target)), key=target.__getitem__)
    for rank, u in enumerate(target_order):
        while positions[u] > rank:
            j = positions[u]
            v = at[j-1]
            yield (0, min(u, v), max(u, v))
            at[j-1], at[j] = u, v
            positions[u], positions[v] = j-1, j
    assert tuple(positions) == tuple(target)
