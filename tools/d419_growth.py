"""D419 unit-token growth, exact two-bank projection and common-order gluing."""

from collections import Counter
from heapq import heapify, heappop, heappush
from itertools import combinations_with_replacement

from lcl.model import graph_digest
from lcl.verify import verify_certificate


LANES = ("L1", "L2", "L3")
OPTION_CAP = 24
LANE_CAP = 100_000


class LaneStop(Exception):
    """A map/lane limit that does not terminate the remaining role."""


def difference_gap(host_rank, gap):
    return host_rank - gap + 1 if gap <= host_rank else gap - host_rank


def crossing_columns(edge_ranks, order):
    """Return old-weight-indexed crossing columns, in label-gap order."""
    return tuple(
        tuple(int(a < gap <= b) for a, b in edge_ranks)
        for gap in range(order + 1)
    )


def clean_threshold(column):
    """Old difference gap for a crossing suffix, or None for a nonclean cut."""
    gap = next((i for i, value in enumerate(column, 1) if value), len(column) + 1)
    return gap if all(column[gap - 1:]) else None


def clean_cycles(gaps, thresholds, host_rank, meter):
    """Walk the functional graph on difference gaps; keep only directed cycles."""
    meter("operations", 128 + 128 * len(gaps) ** 2)
    by_pay = {difference_gap(host_rank, gap): gap for gap in gaps}
    following = {
        pay: thresholds[gap]
        for pay, gap in by_pay.items()
        if thresholds[gap] is not None
    }
    seen = set()
    found = set()
    for start in sorted(following):
        trail = []
        before = {}
        node = start
        while node in following and node not in seen and node not in before:
            before[node] = len(trail)
            trail.append(node)
            node = following[node]
        if node in before:
            found.add(tuple(sorted(by_pay[v] for v in trail[before[node]:])))
        seen.update(trail)
    return found


def local_programs(edge_ranks, host_rank, meter, columns=None):
    """Enumerate exactly the registered local menus and keep origin flags."""
    order = len(edge_ranks) + 1
    meter("operations", 256 + 64 * (order + 1) ** 2)
    if columns is None:
        columns = crossing_columns(edge_ranks, order)
    thresholds = tuple(clean_threshold(column) for column in columns)
    sides = (range(host_rank + 1), range(host_rank + 1, order + 1))
    kernels = tuple(
        tuple(
            crossing - int(d >= difference_gap(host_rank, gap))
            for d, crossing in enumerate(column, 1)
        )
        for gap, column in enumerate(columns)
    )
    options = {}
    for side in sides:
        for gaps in clean_cycles(side, thresholds, host_rank, meter):
            meter("local_tests", 1)
            meter("operations", 128 + 32 * len(gaps))
            options.setdefault(gaps, set()).add("clean_cycle")
        for size in range(1, 5):
            for gaps in combinations_with_replacement(side, size):
                meter("local_tests", 1)
                meter("operations", 128 + 32 * size * order)
                clean = all(thresholds[gap] is not None for gap in gaps)
                if size > 2 and clean:
                    continue
                if all(sum(kernels[gap][i] for gap in gaps) == 0
                       for i in range(order - 1)):
                    flags = options.setdefault(gaps, set())
                    if size <= 2:
                        flags.add("one_two")
                    if not clean:
                        flags.add("nonclean")
    rows = []
    for gaps, origin in sorted(options.items(), key=lambda item: (len(item[0]), item[0])):
        rows.append({
            "gaps": gaps,
            "thresholds": [thresholds[p] for p in gaps],
            "payments": [difference_gap(host_rank, p) for p in gaps],
            "origin": sorted(origin),
        })
    return rows


def visible(row, lane):
    flags = row["origin"]
    if lane == "L1":
        return "one_two" in flags
    if lane == "L2":
        return "clean_cycle" in flags
    if lane == "L3":
        return "clean_cycle" in flags or "nonclean" in flags
    raise ValueError("unknown D419 growth lane")


def _tokens(bank, gaps):
    return tuple((gap, bank, serial) for serial, gap in enumerate(gaps))


def _pair_label_orders(left, right, charge):
    """Stable merge of the two supplied within-bank token words."""
    path = []

    def visit(i, j):
        # Partial and complete shuffles both reach the role operation counter.
        charge("operations", 48)
        if i == len(left):
            yield tuple(path) + right[j:]
            return
        if j == len(right):
            yield tuple(path) + left[i:]
            return
        if left[i][0] <= right[j][0]:
            path.append(left[i])
            yield from visit(i + 1, j)
            path.pop()
        if right[j][0] <= left[i][0]:
            path.append(right[j])
            yield from visit(i, j + 1)
            path.pop()

    yield from visit(0, 0)


def vertex_positions(order, label_tokens):
    """Place the old singleton labels around the specified ordered growth tokens."""
    old = {}
    new = {}
    next_token = 0
    for gap in range(order + 1):
        while next_token < len(label_tokens) and label_tokens[next_token][0] == gap:
            new[label_tokens[next_token]] = gap + next_token
            next_token += 1
        if gap < order:
            old[gap] = gap + next_token
    if next_token != len(label_tokens):
        raise ValueError("invalid label-gap order")
    return old, new


def ordered_payment_tokens(order, host_ranks, label_tokens):
    """Candidate difference order at the positive point, with all constants fixed."""
    old, new = vertex_positions(order, label_tokens)
    return tuple(sorted(label_tokens, key=lambda token: (
        difference_gap(host_ranks[token[1]], token[0]),
        abs(old[host_ranks[token[1]]] - new[token]), token,
    )))


def _pendant_rows(order, host_ranks, label_tokens, pay_tokens):
    """Test all constant and variable coefficients of the new pendant rows."""
    old, new = vertex_positions(order, label_tokens)
    active = sorted({token[1] for token in label_tokens})
    owners = {new[token]: token[1] for token in label_tokens}
    prefix = {}
    for bank in active:
        row = [0]
        for pos in range(order + len(label_tokens)):
            row.append(row[-1] + int(owners.get(pos) == bank))
        prefix[bank] = row
    preceding = dict.fromkeys(active, 0)
    pay_gap = 0
    for token in pay_tokens:
        gap, bank, _ = token
        h = host_ranks[bank]
        constant = difference_gap(h, gap)
        if pay_gap > constant:
            return False
        pay_gap = constant
        lo, hi = sorted((old[h], new[token]))
        for other in active:
            row = prefix[other]
            if row[hi] - row[lo + 1] != preceding[other]:
                return False
        preceding[bank] += 1
    return True


def _shared_precedence(label_tokens, pay_tokens, host_ranks):
    def adjacent(tokens, gap_of):
        return tuple(
            (a, b) for a, b in zip(tokens, tokens[1:])
            if gap_of(a) == gap_of(b)
        )
    return (
        adjacent(label_tokens, lambda token: token[0]),
        adjacent(pay_tokens, lambda token: difference_gap(host_ranks[token[1]], token[0])),
    )


def pair_projections(order, host_ranks, i, gi, j, gj, charge):
    """Return literal precedence constraints of every compatible projection."""
    left, right = _tokens(i, gi), _tokens(j, gj)
    result = []
    for vt in _pair_label_orders(left, right, charge):
        charge("pair_attempts", 1)
        wt = ordered_payment_tokens(order, host_ranks, vt)
        if _pendant_rows(order, host_ranks, vt, wt):
            result.append(_shared_precedence(vt, wt, host_ranks))
    return tuple(result)


def precedence_order(vertices, comparisons, gap_of):
    """Deterministically topologically sort, with fixed increasing gap order."""
    pending = dict.fromkeys(vertices, 0)
    outgoing = {vertex: set() for vertex in vertices}
    for a, b in comparisons:
        if b not in outgoing[a]:
            outgoing[a].add(b)
            pending[b] += 1
    ready = [v for v in pending if not pending[v]]
    heapify(ready)
    ordered = []
    while ready:
        v = heappop(ready)
        ordered.append(v)
        for w in outgoing[v]:
            pending[w] -= 1
            if not pending[w]:
                heappush(ready, w)
    if len(ordered) != len(vertices):
        return None
    return tuple(sorted(ordered, key=gap_of))


def _own_precedence(programs, host_ranks):
    labels, payments, all_tokens = [], [], []
    for bank, gaps in enumerate(programs):
        if not gaps:
            continue
        tokens = _tokens(bank, gaps)
        all_tokens.extend(tokens)
        # A lower-side group reverses the ties; an upper-side group retains them.
        host = host_ranks[bank]
        pay_tokens = tuple(sorted(tokens, key=lambda token: (
            difference_gap(host, token[0]), -token[2] if token[0] <= host else token[2],
        )))
        a, b = _shared_precedence(tokens, pay_tokens, host_ranks)
        labels.extend(a)
        payments.extend(b)
    return all_tokens, tuple(labels), tuple(payments)


def _topo(programs, comparisons, host_ranks, charge):
    n = sum(len(gaps) for gaps in programs if gaps)
    e = len(comparisons[0]) + len(comparisons[1])
    charge("operations", 512 + 64 * n + 24 * e)
    vertices, lv, lp = _own_precedence(programs, host_ranks)
    vt = precedence_order(vertices, lv + comparisons[0], lambda token: token[0])
    if vt is None:
        return None
    wt = precedence_order(vertices, lp + comparisons[1],
                          lambda token: difference_gap(host_ranks[token[1]], token[0]))
    return (vt, wt) if wt is not None else None


def select_joint(order, host_ranks, selected, require_new, meter, cursor=None):
    """Select local programs and compatible pair projections, with lane-local limits."""
    counts = Counter()
    pairs = {}
    programs = [None] * len(host_ranks)
    assigned = []
    hit = None
    stopped_pair = None
    hosts = sorted(range(len(host_ranks)), key=lambda bank: (len(selected[bank]), bank))
    suffix_novelty = [False] * (len(hosts) + 1)
    for depth in range(len(hosts) - 1, -1, -1):
        suffix_novelty[depth] = suffix_novelty[depth + 1] or any(
            novel for _, novel in selected[hosts[depth]]
        )

    def charge(event, count):
        if event in ("pair_attempts", "global_nodes"):
            if counts[event] + count > LANE_CAP:
                raise LaneStop(event)
            counts[event] += count
        meter(event, count)

    def visit(depth, comparisons, has_new):
        nonlocal hit, stopped_pair
        charge("global_nodes", 1)
        if require_new and not (has_new or suffix_novelty[depth]):
            return False
        if depth == len(hosts):
            orders = _topo(programs, comparisons, host_ranks, charge)
            if orders is None:
                return False
            hit = (tuple(programs), *orders)
            return True
        i = hosts[depth]
        for gaps, is_new in selected[i]:
            charge("global_nodes", 1)
            programs[i] = gaps
            choices = []
            for j in assigned:
                key = i, gaps, j, programs[j]
                if key not in pairs:
                    try:
                        pairs[key] = pair_projections(order, host_ranks, *key, charge)
                    except LaneStop:
                        stopped_pair = key
                        raise
                projections = pairs[key]
                if not projections:
                    break
                choices.append(projections)
            else:
                def combine(index, current, *, charged=False):
                    if not charged:
                        charge("global_nodes", 1)
                    if _topo(programs, current, host_ranks, charge) is None:
                        return False
                    if index == len(choices):
                        assigned.append(i)
                        ready = visit(depth + 1, current, has_new or is_new)
                        assigned.pop()
                        return ready
                    for lv, lp in choices[index]:
                        # Reserve the expansion before copying its precedence words.
                        charge("global_nodes", 1)
                        if combine(index + 1, (current[0] + lv, current[1] + lp), charged=True):
                            return True
                    return False
                if combine(0, comparisons):
                    return True
            programs[i] = None
        return False

    if any(not rows for rows in selected):
        return hit, dict(counts), "LOCAL_EMPTY"
    if require_new and not suffix_novelty[0]:
        return hit, dict(counts), "COMPLETE_NO_ADDED_OPTION"
    try:
        visit(0, ((), ()), False)
    except LaneStop as exc:
        if cursor is not None:
            cursor.update(programs=tuple(programs), assigned=tuple(assigned), pair=stopped_pair)
        return hit, dict(counts), "INCOMPLETE_" + str(exc)
    return hit, dict(counts), ("FIRST_POSITIVE" if hit else "COMPLETE_SELECTED_MENU")


def _check_old_rows(edge_ranks, host_ranks, label_tokens, pay_tokens):
    for d, (a, b) in enumerate(edge_ranks, 1):
        span = Counter(token[1] for token in label_tokens if a < token[0] <= b)
        prefix = Counter(token[1] for token in pay_tokens
                         if difference_gap(host_ranks[token[1]], token[0]) <= d)
        if span != prefix:
            return False
    return True


def materialize(graph, labels, hosts, label_tokens, pay_tokens, meter):
    """Independently check each isolated bank and their simultaneous unit point."""
    order = len(labels)
    vertices = graph.get("vertices", graph.get("nodes"))
    edges = graph["edges"]
    old_names = set(vertices)
    new_names = {token: f"d419:g:{token[1]}:{token[2]}" for token in label_tokens}
    if old_names.intersection(new_names.values()):
        raise ValueError("growth names collide with the supplied actual names")

    def check(tokens, kind):
        if order + len(tokens) > 240:
            raise ValueError("materialized order exceeds the D419 ceiling")
        meter("checks", 1)
        meter("operations", 32768 + 2048 * (order + len(tokens)))
        old, new = vertex_positions(order, tokens)
        target = {
            "vertices": list(vertices) + [new_names[token] for token in tokens],
            "edges": list(edges) + [[hosts[token[1]], new_names[token]] for token in tokens],
        }
        if "spine" in graph:
            target["spine"] = list(graph["spine"])
        ranks = {u: old[r] for u, r in labels.items()}
        ranks.update({new_names[token]: rank for token, rank in new.items()})
        digest = graph_digest(target)
        if not verify_certificate(target, ranks, digest)["valid"]:
            raise ValueError("unchanged checker rejected growth certificate")
        # Physical difference ownership must agree with both the proved rows and checker.
        actual = sorted((abs(ranks[u] - ranks[v]), sorted((u, v))) for u, v in target["edges"])
        outer = [token for token in pay_tokens if token in new]
        pendant_owner = {
            new_names[token]: (ranks[new_names[token]], abs(ranks[hosts[token[1]]] - ranks[new_names[token]]))
            for token in outer
        }
        if [weight for _, weight in pendant_owner.values()] != sorted(weight for _, weight in pendant_owner.values()):
            raise ValueError("materialized difference order disagrees with affine certificate")
        return {"kind": kind, "graph_digest": digest, "labels": ranks, "differences": actual}

    checks = [check(tuple(token for token in label_tokens if token[1] == bank), host)
              for bank, host in enumerate(hosts)]
    checks.append(check(label_tokens, "simultaneous"))
    return checks


def growth(graph, labels, hosts, meter, emit=None):
    """Compare all registered local lanes on one unchanged named graceful source."""
    vertices = graph.get("vertices", graph.get("nodes"))
    source = dict(graph, vertices=list(vertices))
    meter("checks", 1)
    meter("operations", 32768 + 2048 * len(vertices))
    if (set(hosts) - set(vertices) or len(set(hosts)) != len(hosts)
            or not verify_certificate(source, labels, graph_digest(source))["valid"]):
        raise ValueError("source map or physical growth hosts are invalid")
    edge_ranks = sorted((tuple(sorted((labels[u], labels[v]))) for u, v in source["edges"]),
                        key=lambda p: p[1] - p[0])
    order = len(labels)
    meter("operations", 512 + 128 * (order + 1) ** 2)
    columns = crossing_columns(edge_ranks, order)
    host_ranks = tuple(labels[u] for u in hosts)
    options = [local_programs(edge_ranks, h, meter, columns) for h in host_ranks]
    option_record = {"hosts": list(hosts), "host_ranks": host_ranks, "options": options}
    if emit is not None:
        emit({"stage": "local", **option_record})
    output = dict(option_record, lanes={})
    witnesses = {}
    for i, lane in enumerate(LANES):
        eligible = [[row for row in rows if visible(row, lane)] for rows in options]
        previous = LANES[i - 1] if i else None
        prefixes = [rows[:OPTION_CAP] for rows in eligible]
        admitted = [{row["gaps"] for row in rows} for rows in prefixes]
        inherited = next((
            old_lane for old_lane, old in reversed(tuple(witnesses.items()))
            if all(gaps in menu for gaps, menu in zip(old["programs"], admitted, strict=True))
        ), None)
        # A carried short nonclean witness already answers nonclean compatibility;
        # retain a separate discriminator for additional longer nonclean directions.
        short_nonclean_inherited = lane == "L3" and inherited == "L1" and any(
            not visible(next(row for row in rows if row["gaps"] == gaps), "L2")
            for gaps, rows in zip(witnesses[inherited]["programs"], prefixes, strict=True)
        )
        chosen = []
        for rows in prefixes:
            candidates = [
                (row["gaps"], previous is not None and not visible(row, previous)
                 and (not short_nonclean_inherited or len(row["gaps"]) > 2))
                for row in rows
            ]
            # This orders the search, after the literal length/gap prefix is frozen.
            chosen.append(sorted(candidates, key=lambda item: not item[1]))
        cursor = {}
        hit, charges, status = select_joint(order, host_ranks, chosen, inherited is not None, meter, cursor)
        lane_data = {
            "status": status,
            "scope": ("nonclean length above two required after matching short nonclean positive"
                      if short_nonclean_inherited else "new option required with inherited positive"
                      if inherited else "all selected options"),
            "inherited": inherited,
            "eligible_counts": [len(rows) for rows in eligible],
            "unselected_counts": [max(0, len(rows)-OPTION_CAP) for rows in eligible],
            "charges": charges,
        }
        if cursor:
            lane_data["stop_cursor"] = cursor
        if hit is not None:
            programs, vt, wt = hit
            k = len(vt)
            meter("operations", 512 + 128 * (order + k*k + order*k))
            if not (_check_old_rows(edge_ranks, host_ranks, vt, wt)
                    and _pendant_rows(order, host_ranks, vt, wt)):
                raise ValueError("pair precedence certificate failed full affine row check")
            lane_data["certificate"] = {
                "programs": programs,
                "steps": [len(gaps) for gaps in programs],
                "label_tokens": vt,
                "difference_tokens": wt,
                "checks": materialize(source, labels, hosts, vt, wt, meter),
            }
            witnesses[lane] = lane_data["certificate"]
        output["lanes"][lane] = lane_data
        if emit is not None:
            emit({"stage": "lane", "lane": lane, **lane_data})
    return output
