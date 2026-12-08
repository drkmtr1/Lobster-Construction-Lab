"""Exact D424 physical class allocation on sealed D423 operands."""
from collections import Counter, defaultdict
import sys

from d423_engine import charged_verify, difference_rows, make_test_tape, materialize, stretched, tests
from d424_inputs import GROUP_OPS, GROUP_STATES, require


class Cap(Exception):
    """A binding group counter or native stop."""


class Meter:
    def __init__(self, stop=None, limit=GROUP_OPS):
        self.stop = stop
        self.limit = limit
        self.count = 0
        self.next_poll = 0
        self.events = Counter()

    def tick(self, work):
        if self.count + work > self.limit:
            raise Cap("primitive transitions")
        if self.stop is not None and self.count + work >= self.next_poll:
            if self.stop.exists():
                raise Cap("native stop")
            self.next_poll = self.count + 512
        self.count += work

    def state(self):
        if self.events["memo_states"] >= GROUP_STATES:
            raise Cap("memo states")
        self.events["memo_states"] += 1


def inventory(edges, labels, maximum):
    used = 0
    for u, v in edges:
        d = abs(labels[u] - labels[v])
        if not 1 <= d <= maximum or used & (1 << d):
            return None
        used |= 1 << d
    return used


def prepare(row, group, meter):
    meter.tick(16 * len(row["Q"]["vertices"]) ** 2)
    h, a, s = (group[k] for k in ("h", "a", "s"))
    singleton = dict(group["singletons"])
    names = (set(h), set(singleton), set(group["g"]))
    require(len(singleton) == len(group["singletons"]) == len(group["pool"])
            and not (names[0]&names[1] or names[0]&names[2] or names[1]&names[2])
            and set.union(*names) == set(row["Q"]["vertices"]), "Wrong released original-name partition")
    old_edges = {frozenset(e) for e in row["Q"]["edges"]}
    for v, u in singleton.items():
        require(u in h and sum(v in e for e in old_edges) == 1 and frozenset((u, v)) in old_edges,
                "Invalid literal singleton attachment")
    owners = defaultdict(list)
    fixed_edges = []
    marked = set()
    for u, v in row.get("original", row["Q"])["edges"]:
        if u in singleton or v in singleton:
            require(not (u in singleton and v in singleton), "Two singleton variables on one edge")
            name, other = (u, v) if u in singleton else (v, u)
            owners[name].append(other)
            if other != singleton[name]:
                require(other in row.get("deleted", ()), "Nonpendant exterior name")
                marked.add(name)
        else:
            fixed_edges.append((u, v))
    pools = defaultdict(list)
    for v, u in singleton.items():
        pools[(u, v if v in marked else "")].append(v)
    classes = [(u, tuple(sorted(names)), tuple(sorted(owners[names[0]]))) for (u, _), names in sorted(pools.items())]
    for u, names, ns in classes:
        require(len(names) == 1 or ns == (u,), "A restored singleton was grouped")
    orientations = []
    c = group["component"]
    for sign in (-1, 1) if c else (0,):
        component = {}
        if c:
            host = h[c["host"]]
            y = host + group["d"] if host < a else host - group["d"]
            component = {v: y + sign * (r - group["d"]) for v, r in group["g"].items()}
        if all(a <= x < a + s for x in component.values()):
            orientations.append((sign, h | component, component))
    return classes, fixed_edges, orientations


def allocate(group, prepared, orientation, meter, cuts=None, order=None, reverse=False):
    """Select an exact class word for one fixed component and optional D355 cell."""
    classes, fixed_edges, _ = prepared
    sign, fixed, part = orientation
    a, s, pool = (group[k] for k in ("a", "s", "pool"))
    n = len(fixed) + len(pool)
    meter.tick(16 * (n + 2) ** 2)
    meter.events["queries"] += 1
    occupied = sum(1 << (t - a) for t in part.values())
    targets = 0
    local = None
    if cuts is not None:
        p, q = cuts
        shift = [x + (x >= p) + (x >= q) for x in range(n)]
        local = {v: shift[x] for v, x in fixed.items()}
        local.update({v: c + i for i, (v, c) in enumerate(zip(order, cuts))})
        targets = inventory(fixed_edges, local, n + 1)
        if targets is None:
            return None
    quotas = tuple(len(names) for _, names, _ in classes)
    offsets = []
    shift_bits = 0
    for quota in quotas:
        offsets.append(shift_bits)
        shift_bits += quota.bit_length()
    original_quota = sum(q << off for q, off in zip(quotas, offsets))
    quota_masks = [(1 << q.bit_length()) - 1 for q in quotas]
    direction = reversed(range(len(classes))) if reverse else range(len(classes))
    indices = tuple(direction)
    options = []
    for w in pool:
        layer = []
        for cidx in indices:
            u, _, neighbors = classes[cidx]
            t = fixed[u] + (w if fixed[u] < a else -w)
            if not a <= t < a + s or occupied & (1 << (t - a)):
                continue
            flags = 0
            if local is not None:
                for v in neighbors:
                    d = abs(shift[t] - local[v])
                    if not 1 <= d <= n + 1 or (flags | targets) & (1 << d):
                        break
                    flags |= 1 << d
                else:
                    layer.append((cidx, t, 1 << (t - a), flags))
                continue
            layer.append((cidx, t, 1 << (t - a), 0))
        options.append(layer)
    dead = set()
    word = []

    def visit(idx, positions, weights, quota):
        meter.tick(8)
        if idx == len(pool):
            return True
        key = quota | (positions << shift_bits) | (weights << (shift_bits + s))
        if key in dead:
            return False
        meter.state()
        for cidx, t, xbit, wbits in options[idx]:
            meter.tick(12)
            off = offsets[cidx]
            if not ((quota >> off) & quota_masks[cidx]) or (positions & xbit) or (weights & wbits):
                continue
            word.append((cidx, t))
            if visit(idx + 1, positions | xbit, weights | wbits, quota - (1 << off)):
                return True
            word.pop()
        # Bound a potential resize plus simultaneously retained Python integers.
        if 6 * sys.getsizeof(dead) + 128 * (len(dead) + 1) > 256 * 2**20:
            raise Cap("memo storage")
        dead.add(key)
        return False

    if not visit(0, occupied, targets, original_quota):
        return None
    meter.tick(10 * n)
    labels = fixed.copy()
    allocated = []
    used = Counter()
    for w, (cidx, t) in zip(pool, word):
        u, names, _ = classes[cidx]
        v = names[used[cidx]]
        used[cidx] += 1
        labels[v] = t
        allocated.append((w, v, u, t))
    return dict(labels=labels, orientation=sign, word=[i for i, _ in word], allocated=allocated)


def describe_prior(group, prepared):
    prior = group["prior"]
    if prior is None:
        return None
    labels = prior["labels"]
    classes = {v: idx for idx, (_, names, _) in enumerate(prepared[0]) for v in names}
    for sign, fixed, _ in prepared[2]:
        if any(labels[v] != val for v, val in fixed.items()):
            continue
        assigned = sorted((abs(labels[u] - labels[v]), v, u, labels[v]) for v, u in group["singletons"])
        require([item[0] for item in assigned] == group["pool"], "Prior positive outside released pool")
        return dict(labels=labels, orientation=sign, word=[classes[v] for _, v, _, _ in assigned],
                    allocated=assigned, prior_alias=prior["alias"])
    raise ValueError("Prior source positive is outside the fixed orientation domain")


def independent_plan(group, orientation):
    """Quota-only top-continuation sectors. Inputs have no target labels or cuts."""
    _, fixed, part = orientation
    a, s, d = (group[k] for k in ("a", "s", "d"))
    ell = s - d
    if sorted(part.values()) != list(range(a + ell, a + s)):
        return None
    low, high = [], []
    for v, u in group["singletons"]:
        h = fixed[u]
        if h < a:
            low.append((a - 1 - h, v))
        else:
            high.append((h - a - s, v))
    nonzero = sorted((p, v) for p, v in high if p)
    zeros = sorted(v for p, v in high if not p)
    C = ell + 1 - d
    assignment = {}
    mechanism = None
    if not low and not nonzero:
        mechanism = "UPPER_IDENTITY"
    elif len(low) == 1:
        beta, delta = C + low[0][0], sum(p for p, _ in nonzero)
        t, y = (beta - delta) // 2, (beta + delta) // 2
        if (beta - delta) % 2 == 0 and 1 <= t <= y <= ell:
            mechanism = "ONE_LOWER"
            assignment[t] = low[0][1]
            for dec, v in nonzero:
                assignment[y] = v
                y -= dec
            require(y == t, "Independent one-lower displacement mismatch")
    elif len(low) == 2 and all(p == 1 for p, _ in nonzero):
        (q, backward), (p, forward) = sorted(low)
        L = 2 + len(nonzero)
        t = (q + C - 1) // 2
        if (q + C - 1) % 2 == 0 and p - q == L - 2 and 1 <= t <= ell - L + 1:
            mechanism = "TWO_LOWER_INTERVAL"
            assignment[t] = forward
            for i, (_, v) in enumerate(nonzero):
                assignment[t + L - 1 - i] = v
            assignment[t + 1] = backward
    if mechanism is None:
        return None
    remaining = sorted(set(range(1, ell + 1)) - assignment.keys())
    require(len(zeros) == len(remaining), "Independent quota cycle did not account for the remainder")
    assignment.update(zip(remaining, zeros))
    return dict(mechanism=mechanism, names_by_weight=[assignment[i] for i in range(1, ell + 1)])


def source_receipt(row, group, prepared, source, meter):
    labels = source["labels"]
    charged_verify(row["Q"], labels, meter)
    meter.tick(24 * len(labels) ** 2)
    orientation = next(value for value in prepared[2] if value[0] == source["orientation"])
    a, s, d = (group[k] for k in ("a", "s", "d"))
    block_start = min(orientation[2].values(), default=a+s)-a+1
    ell = s - d
    owners = []
    graph = {}
    for w, v, u, t in source["allocated"]:
        x = t - a + 1
        i = w - d
        shift = d if x < block_start else 0
        j = s + 1 - x - shift
        lower = labels[u] < a
        eta = a - 1 - labels[u] if lower else labels[u] - (a + s)
        sign, intercept = (-1, ell + 1 + eta - shift) if lower else (1, d - eta - shift)
        require(j == sign*i+intercept, "Incorrect affine port projection")
        graph[i] = (j, sign, intercept)
        owners.append(dict(weight=w, singleton=v, host=u, position=x, offset=eta, side="L" if lower else "H",
                           input=i, output=j, sign=sign, intercept=intercept))
    require(sorted(y for y, _, _ in graph.values()) == list(range(1, ell + 1)), "Bad released permutation")
    visited = set()
    cycles = []
    for start in graph:
        if start in visited:
            continue
        cursor, A, B = start, 1, 0
        literal = []
        while cursor not in visited:
            literal.append(cursor)
            visited.add(cursor)
            cursor, sign, intercept = graph[cursor]
            A, B = sign*A, sign*B+intercept
        require(cursor == start and A*start+B == start, "Affine cycle did not close")
        cycles.append(dict(indices=literal, A=A, B=B))
    plan = independent_plan(group, orientation)
    independent = plan is not None and plan["names_by_weight"] == [v for _, v, _, _ in source["allocated"]]
    return source | dict(owners=owners, cycles=cycles, independent_plan=plan, exact_plan=independent,
                         source_differences=difference_rows(row["Q"], labels), source_checker="PASS")


def target_receipt(row, source, cuts, order, meter):
    receipt = materialize(row, {"clauses": []}, source["labels"], None, cuts, order, meter)
    del receipt["bits"], receipt["source_formula_sha"]
    return receipt


def run_group(row, group, meter, freeze):
    result = dict(group=group["digest"], source="UNENTERED", I="UNENTERED", J="UNENTERED", D="UNENTERED",
                  bank_sha=None, D_positive=None, I_positive=None, J_positive=None)
    sequences, deltas = defaultdict(list), defaultdict(list)
    stage = "source"
    before = meter.count
    bank = []
    cursor = None
    try:
        prepared = prepare(row, group, meter)
        orientations = prepared[2]
        for reverse in (False, True) if row["route"] == "IJ" else (False,):
            for frame in reversed(orientations) if reverse else orientations:
                source = allocate(group, prepared, frame, meter, reverse=reverse)
                if source is not None:
                    if all(x["labels"] != source["labels"] for x in bank):
                        bank.append(source_receipt(row, group, prepared, source, meter))
                    break
            if not bank:
                break
        meter.tick(40 * len(row["Q"]["vertices"]))
        if bank and row["route"] == "IJ":
            prior = describe_prior(group, prepared)
            if prior and all(x["labels"] != prior["labels"] for x in bank):
                bank.append(source_receipt(row, group, prepared, prior, meter))
        require(bool(bank) or group["prior"] is None, "Released negative conflicts with prior source")
        result["bank_sha"] = freeze(bank)
        result["source"] = "SAT" if bank else "UNSAT"
        if row["route"] == "D":
            result["D"] = "POSITIVE" if bank else "EXHAUSTED"
            result["D_positive"] = bank[0] if bank else None
        elif not bank:
            result["I"] = result["J"] = "SOURCE_UNSAT"
        else:
            stage = "I"
            for idx, source in enumerate(bank):
                for cuts, order in tests(len(source["labels"]), row["deleted"]):
                    before = meter.count
                    cursor = dict(bank_index=idx, cuts=cuts, order=order, entered=False)
                    meter.tick(12 * len(row["original"]["vertices"]))
                    meter.events["I_checks"] += 1
                    cursor["entered"] = True
                    target = stretched(source["labels"], cuts, order)
                    positive = inventory(row["original"]["edges"], target, len(target)-1) is not None
                    if positive:
                        material = target_receipt(row, source, cuts, order, meter)
                        result["I_positive"] = material | dict(bank_index=idx)
                    sequences["I"].append("+" if positive else "-")
                    deltas["I"].append(meter.count - before)
                    if positive:
                        break
                if result["I_positive"]:
                    break
            result["I"] = "POSITIVE" if result["I_positive"] else "EXHAUSTED"
            stage = "J"
            for cuts, order in tests(len(row["Q"]["vertices"]), row["deleted"]):
                before = meter.count
                cursor = dict(cuts=cuts, order=order, entered=False)
                meter.tick(12)
                cursor["entered"] = True
                meter.events["J_cuts"] += 1
                for frame in orientations:
                    source = allocate(group, prepared, frame, meter, cuts, order)
                    if source is not None:
                        rec = source_receipt(row, group, prepared, source, meter)
                        material = target_receipt(row, source, cuts, order, meter)
                        result["J_positive"] = material | dict(released=rec, outside_bank=all(
                            b["labels"] != source["labels"] for b in bank))
                        break
                positive = result["J_positive"] is not None
                sequences["J"].append("+" if positive else "-")
                deltas["J"].append(meter.count - before)
                if positive:
                    break
            result["J"] = "POSITIVE" if result["J_positive"] else "EXHAUSTED"
            require(not result["I_positive"] or result["J_positive"], "Joint exhaustion conflicts with I")
    except Cap as err:
        result[stage] = "INCOMPLETE"
        if stage == "source" and bank:
            result["bank_sha"] = freeze(bank)
        result["cap"] = dict(stage=stage, reason=str(err), unsealed_cell_ops=meter.count-before, cursor=cursor)
    result["tapes"] = {lane:make_test_tape(sequences[lane], deltas[lane]) for lane in sequences}
    result["counts"] = dict(meter.events)
    result["ops"] = meter.count
    return result
