"""D368 deterministic independent scaffolds and scalar pendant allocation."""

from collections import deque
from math import prod


def original_frame(graph):
    names = tuple(sorted(graph["vertices"]))
    if not 3 <= len(names) <= 24 or len(set(names)) != len(names):
        raise ValueError("outside named original order envelope")
    neighbors = {name: set() for name in names}
    edges = tuple(map(tuple, graph["edges"]))
    for u, v in edges:
        if u == v or v in neighbors[u]:
            raise ValueError("loop or repeated actual edge")
        neighbors[u].add(v)
        neighbors[v].add(u)
    if len(edges) != len(names) - 1:
        raise ValueError("original edge inventory is not a tree size")
    core = tuple(name for name in names if len(neighbors[name]) >= 2)
    if not core:
        raise ValueError("missing actual nonleaf core")
    core_set = set(core)
    core_edges = tuple((u, v) for u, v in edges if u in core_set and v in core_set)
    if len(core_edges) != len(core) - 1:
        raise ValueError("wrong actual nonleaf core size")
    core_neighbors = {name: neighbors[name] & core_set for name in core}
    leaves = {name: tuple(sorted(neighbors[name] - core_set)) for name in core}
    leaf_count = len(names) - len(core)
    if sum(map(len, leaves.values())) != leaf_count or leaf_count > 12:
        raise ValueError("wrong named pendant inventory")
    spine = tuple(name for name in graph["spine"] if name in core_set)
    if not spine and len(core) == 1:
        spine = core
    if (not spine or len(set(spine)) != len(spine)
            or any(v not in core_neighbors[u] for u, v in zip(spine, spine[1:]))):
        raise ValueError("no supplied actual core spine")
    spine_set = set(spine)
    if any(len(core_neighbors[u]) != 1 or not core_neighbors[u] <= spine_set
           for u in core if u not in spine_set):
        raise ValueError("core spine does not witness a caterpillar")
    if spine[-1] < spine[0]:
        spine = spine[::-1]
    return names, edges, core, core_edges, core_neighbors, leaves, spine


def edge_total(labels, edges, meter):
    meter.charge("edges", len(edges))
    return sum(abs(labels[u] - labels[v]) for u, v in edges)


def sweep(spine, neighbors):
    """D293/D336 far-end sweep, actual off-path names in lexical order."""
    spine_set = set(spine)
    result = {spine[0]: 0}
    low, high = 1, len(neighbors) - 1
    for i, host in enumerate(spine):
        children = sorted(neighbors[host] - spine_set) + list(spine[i + 1:i + 2])
        for child in children:
            if low > high:
                raise ArithmeticError("sweep exhausted labels prematurely")
            if result[host] == low - 1:
                result[child] = high
                high -= 1
            elif result[host] == high + 1:
                result[child] = low
                low += 1
            else:
                raise ArithmeticError("sweep lost its active extreme")
    if low != high + 1 or len(result) != len(neighbors):
        raise ArithmeticError("sweep failed the core inventory")
    return result


def degree_extrema(core, neighbors):
    color = {core[0]: 0}
    pending = deque(core[:1])
    while pending:
        u = pending.popleft()
        for v in sorted(neighbors[u]):
            if v not in color:
                color[v] = 1 - color[u]
                pending.append(v)
            elif color[v] == color[u]:
                raise ValueError("core is not bipartite")
    if set(color) != set(core):
        raise ValueError("core is disconnected")
    banks = tuple(tuple(u for u in core if color[u] == b) for b in (0, 1))
    degree = {u: len(neighbors[u]) for u in core}
    # The total is the high degree dot product minus the low degree dot product.
    minimum = sorted(banks[0], key=lambda u: (degree[u], u))
    minimum += sorted(banks[1], key=lambda u: (-degree[u], u))
    maximum = sorted(banks[0], key=lambda u: (-degree[u], u))
    maximum += sorted(banks[1], key=lambda u: (degree[u], u))
    return tuple(minimum), tuple(maximum), banks, degree


def ranked(owners):
    return {u: i for i, u in enumerate(owners)}


def parity_near(minimum, maximum, banks, degree, edges, meter):
    """D367 crossing and parity correction, with lower crossing ties."""
    n = len(minimum)
    target = n * (n - 1) // 2
    at = list(minimum)
    positions = ranked(at)
    total = edge_total(positions, edges, meter)
    upper = None
    previous = None
    low_size = len(banks[0])
    if total < target:
        for rank, u in enumerate(maximum):
            while positions[u] > rank and total < target:
                j = positions[u]
                v = at[j - 1]
                if (j < low_size) != (j - 1 < low_size):
                    raise ArithmeticError("degree sorter crossed banks")
                old_total = total
                gain = (degree[u] - degree[v]) * (1 if j < low_size else -1)
                if gain < 0:
                    raise ArithmeticError("degree sorter left monotone bracket")
                total += gain
                at[j - 1], at[j] = u, v
                positions[u], positions[v] = j - 1, j
                if total >= target:
                    upper = tuple(at)
                    previous = (old_total, j, v, u)
            if total >= target:
                break
    if total < target or (total > target and previous is None):
        raise ArithmeticError("degree extrema did not bracket the target")
    if total == target:
        return positions
    old_total, j, v, u = previous
    upper_total = total
    if target - old_total <= total - target:
        at[j - 1], at[j] = v, u
        total = old_total
    if (total - target) % 2:
        mixed = [i for i in range(n - 1) if i + 1 != low_size
                 and (degree[at[i]] - degree[at[i + 1]]) % 2]
        if mixed:
            index = mixed[0]
        else:
            if not upper or not 0 < low_size < n or (upper_total - target) % 2 == 0:
                raise ArithmeticError("missing opposite homogeneous boundary")
            at = list(upper)
            index = low_size - 1
        at[index], at[index + 1] = at[index + 1], at[index]
    answer = ranked(at)
    actual = edge_total(answer, edges, meter)
    if (actual - target) % 2 or abs(actual - target) > max(0, 2 * max(degree.values()) - 2):
        raise ArithmeticError("parity-correct scaffold lost its proved bound")
    return answer


def interval_choice(r, n, count, excess):
    """D367 exact size-count subset at the given sum offset."""
    if not 0 <= count <= n or not 0 <= excess <= count * (n - count):
        raise ValueError("outside interval subset reservoir")
    if count == 0:
        return ()
    shift, extra = divmod(excess, count)
    return tuple(r + i + shift + (i >= count - extra) for i in range(count))


def nearest_interval(target, minimum, maximum):
    if target <= minimum:
        return minimum
    if target >= maximum:
        return maximum
    return target - (target - minimum) % 2


def expand(labels, leaves, pools):
    named = dict(labels)
    for host, siblings in leaves.items():
        named.update(zip(siblings, pools[host], strict=True))
    return named


def bind_witness(names, edges, labels, target, meter):
    result = tuple(labels[u] for u in names)
    if sorted(result) != list(range(len(names))) or edge_total(labels, edges, meter) != target:
        raise ArithmeticError("wrong actual total or label inventory")
    return result


def scalar_dp(free, hosts, quota, labels, target, meter, emit, frame_id):
    """Exact all-sum recurrence with replayable selected witness pointers."""
    if (sum(quota) != len(free) or len(hosts) != len(quota)
            or len(set(free)) != len(free) or len(set(hosts)) != len(hosts)
            or any(type(q) is not int or q <= 0 for q in quota)):
        raise ValueError("invalid physical capacity frame")
    envelope = prod(q + 1 for q in quota)
    if envelope > 4096:
        raise ValueError("capacity state envelope exceeded")
    distances = []
    for x in free:
        meter.charge("edges", len(hosts))
        distances.append(tuple(abs(x - labels[u]) for u in hosts))
    zero = (0,) * len(hosts)
    layers = [{zero: 1}]
    state_count = 1

    def receipt(i, states):
        emit({"event": "dp_layer", "frame": frame_id, "layer": i,
              "states": [[a, format(bits, "x")] for a, bits in sorted(states.items())]})

    receipt(0, layers[0])
    for i, row in enumerate(distances):
        following = {}
        for a, bits in layers[-1].items():
            meter.charge("dp_states")
            for j, cap in enumerate(quota):
                if a[j] == cap:
                    continue
                meter.charge("dp_steps")
                b = a[:j] + (a[j] + 1,) + a[j + 1:]
                following[b] = following.get(b, 0) | (bits << row[j])
        state_count += len(following)
        if state_count > envelope:
            raise ArithmeticError("state inventory exceeds the declared envelope")
        layers.append(following)
        receipt(i + 1, following)
    meter.charge("dp_states")
    complete = layers[-1][quota]
    reachable = tuple(j for j in range(complete.bit_length()) if (complete >> j) & 1)
    if complete.bit_length() > len(free) * (len(free) + len(labels) - 1) + 1:
        raise ArithmeticError("bitset exceeded original numeric edge bound")
    pool = None
    pointers = []
    if target >= 0 and (complete >> target) & 1:
        pool = {u: [] for u in hosts}
        a, residual = quota, target
        for i in range(len(free) - 1, -1, -1):
            for j, u in enumerate(hosts):
                if a[j] == 0:
                    continue
                meter.charge("dp_steps")
                b = a[:j] + (a[j] - 1,) + a[j + 1:]
                pred = residual - distances[i][j]
                if pred >= 0 and (layers[i].get(b, 0) >> pred) & 1:
                    pointers.append([i + 1, a, residual, j, b, pred])
                    pool[u].append(free[i])
                    a, residual = b, pred
                    break
            else:
                raise ArithmeticError("missing exact predecessor pointer")
        if a != zero or residual:
            raise ArithmeticError("wrong backtrack termination")
        for p in pool.values():
            p.reverse()
    return reachable, pool, pointers, state_count


def entry(graph, meter, emit):
    names, edges, core, core_edges, neighbors, leaves, spine = original_frame(graph)
    s, n = len(core_edges), len(names) - len(core)
    target = len(edges) * len(names) // 2
    minimum, maximum, banks, degree = degree_extrema(core, neighbors)
    planned = [
        ("D336_FIRST", sweep(spine, neighbors)),
        ("D336_OTHER", sweep(spine[::-1], neighbors)),
        ("D366_MIN", ranked(minimum)),
        ("D366_MAX", ranked(maximum)),
        ("D367_NEAR", parity_near(minimum, maximum, banks, degree, core_edges, meter)),
    ]
    scaffolds = []
    seen = set()
    for method, g in planned:
        key = tuple(g[u] for u in core)
        if sorted(key) != list(range(s + 1)):
            raise ArithmeticError("core scaffold lost its label inventory")
        if key not in seen:
            scaffolds.append((method, g))
            seen.add(key)
    emit({"event": "entry_scope", "names": names, "core": core, "core_edges": core_edges,
          "pendants": leaves, "core_path": spine, "goal": target,
          "planned_scaffolds": [[method, [g[u] for u in core]] for method, g in planned],
          "distinct_scaffolds": [method for method, g in scaffolds]})
    seeds = {"one": None, "two": None}
    frames = []
    for i, (method, g) in enumerate(scaffolds):
        sg = edge_total(g, core_edges, meter)
        cuts = []
        for r in range(s + 2):
            meter.charge("single")
            meter.charge("edges", len(core_edges))
            crossing = sum((g[u] < r) != (g[v] < r) for u, v in core_edges)
            cuts.append(crossing)
            lower = tuple(u for u in core if g[u] < r)
            upper = tuple(u for u in core if g[u] >= r)
            c = sum(len(leaves[u]) for u in lower)
            v = n - c
            h_term = sum(len(leaves[u]) * (r - 1 - g[u]) for u in lower)
            h_term += sum(len(leaves[u]) * (g[u] - r) for u in upper)
            delta = sg - s * (s + 1) // 2 + n * (crossing - s) + h_term
            radius = c * v
            least, most = target + delta - radius, target + delta + radius
            nearest = nearest_interval(target, least, most)
            exact = abs(delta) <= radius and (delta - radius) % 2 == 0
            if exact != (nearest == target):
                raise ArithmeticError("radius/residue disagrees with total interval")
            frame = {"event": "single", "scaffold": i, "method": method, "primary": r,
                     "c": c, "v": v, "S_core_g": sg, "C_r": crossing, "H_r": h_term,
                     "delta": delta, "radius": radius, "parity": least % 2,
                     "extrema": [least, most], "nearest": nearest, "deficit": target - nearest,
                     "radius_failure": abs(delta) > radius, "residue_failure": (delta - radius) % 2 != 0,
                     "exact": exact, "selected": False}
            if exact and seeds["one"] is None:
                x = interval_choice(r, n, c, (target - least) // 2)
                y = tuple(t for t in range(r, r + n) if t not in x)
                pools = {}
                for side, available in ((lower, x), (upper, y)):
                    offset = 0
                    for u in side:
                        q = len(leaves[u])
                        pools[u] = available[offset:offset + q]
                        offset += q
                h = {u: g[u] + n * (g[u] >= r) for u in core}
                f = expand(h, leaves, pools)
                seeds["one"] = bind_witness(names, edges, f, target, meter)
                frame.update({"selected": True, "witness": seeds["one"], "low_subset": x})
            emit(frame)
            frames.append((abs(frame["deficit"]), i, r, sg, cuts))
    selected_primaries = sorted(frames, key=lambda f: f[:3])[:2]
    frame_menu = []
    for _, i, r, sg, cuts in selected_primaries:
        farther = 0 if r >= s + 1 - r else s + 1
        secondary = dict.fromkeys(t for t in (r - 1, r + 1, farther) if 0 <= t <= s + 1 and t != r)
        for z in secondary:
            for move in dict.fromkeys((1, n // 2)):
                if 0 < move < n:
                    frame_menu.append((i, r, z, move, sg, cuts))
    emit({"event": "entry_two_menu", "primaries": [f[:3] for f in selected_primaries],
          "frames": [f[:4] for f in frame_menu]})
    hosts = tuple(u for u in core if leaves[u])
    quota = tuple(len(leaves[u]) for u in hosts)
    for frame_id, (i, r, z, move, sg, cuts) in enumerate(frame_menu):
        meter.charge("twogap")
        _, g = scaffolds[i]
        h = {u: g[u] + (n - move) * (g[u] >= r) + move * (g[u] >= z) for u in core}
        free = tuple(x for x in range(len(names)) if x not in h.values())
        total = sg + (n - move) * cuts[r] + move * cuts[z]
        if len(free) != n or total != edge_total(h, core_edges, meter):
            raise ArithmeticError("multiple cuts lost literal geometry")
        request = target - total
        emit({"event": "two_begin", "frame": frame_id, "scaffold": i, "primary": r,
              "secondary": z, "moved": move, "core_total": total, "target_pendant": request,
              "core_labels": [h[u] for u in core], "free": free, "hosts": hosts, "quota": quota})
        reachable, pool, pointers, count = scalar_dp(free, hosts, quota, h, request, meter, emit, frame_id)
        nearest = min(reachable, key=lambda t: (abs(t - request), t))
        chosen = pool is not None and seeds["two"] is None
        witnessed = None
        if pool is not None:
            witnessed = bind_witness(names, edges, expand(h, leaves, {u: pool.get(u, []) for u in core}),
                                     target, meter)
            if chosen:
                seeds["two"] = witnessed
        emit({"event": "two_done", "frame": frame_id, "exact": pool is not None, "selected": chosen,
              "state_count": count, "nearest": nearest + total, "deficit": request - nearest,
              "extrema": [reachable[0] + total, reachable[-1] + total],
              "total_parities": sorted({(total + t) % 2 for t in reachable}),
              "pointers": pointers, "witness": witnessed})
    emit({"event": "entry_complete", "single_frames": len(frames), "two_frames": len(frame_menu),
          "one_exact": seeds["one"] is not None, "two_exact": seeds["two"] is not None})
    return seeds
