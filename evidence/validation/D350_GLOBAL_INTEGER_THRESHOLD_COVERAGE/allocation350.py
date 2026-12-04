"""D348 chronological N selection, restricted to the six exact D346 skeletons.

A meter is called before each significant unit, including rejections. No
computation runs on import. The caller owns raw output, supervision and caps.
"""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations, product
from math import lcm


STAR3 = (("p", "a"), ("p", "b"), ("p", "c"))
SKELETONS = {
    "S1": (STAR3, {"a": 1, "b": 1, "c": 1}),
    "S2": (STAR3, {"a": 2, "b": 1, "c": 1}),
    "S3": (STAR3, {"p": 1, "a": 1, "b": 1, "c": 1}),
    "S4": ((("p", "z"), ("z", "a"), ("p", "b"), ("p", "c")),
           {"z": 1, "a": 1, "b": 1, "c": 1}),
    "S5": (STAR3 + (("p", "d"),), {"a": 1, "b": 1, "c": 1, "d": 1}),
    "S6": ((("p", "q"), ("p", "a"), ("p", "b"), ("q", "c"), ("q", "d")),
           {"a": 1, "b": 1, "c": 1, "d": 1}),
}
SECTORS = {
    "S1": ((0,), (1,), (2,)),
    "S2": ((0,), (1,), (2,)),
    "S3": ((0,), (1,), (2,)),
    "S4": ((2,), (3,)),
    "S5": ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)),
    "S6": ((1, 3), (1, 4), (2, 3), (2, 4)),
}


def _noop(*_args):
    pass


def _check(ident, lengths, sector=()):
    if ident not in SKELETONS:
        raise ValueError("unknown skeleton")
    edges, quota = SKELETONS[ident]
    if (len(lengths) != len(edges)
            or any(type(length) is not int or length < 1 for length in lengths)):
        raise ValueError("invalid length vector")
    if not any(all(lengths[i] == 1 for i in s) for s in SECTORS[ident]):
        raise ValueError("nonadmitted original")
    if sector and (tuple(sector) not in SECTORS[ident]
                   or any(lengths[i] != 1 for i in sector)):
        raise ValueError("wrong registered sector")
    return edges, quota


def _interior(edge, offset):
    return f"edge{edge}:{offset}"


def _pendant(host, serial):
    return f"leaf:{host}:{serial}"


def _chain(i, ends, length):
    return (ends[0], *(_interior(i, k) for k in range(1, length)), ends[1])


def named_graph(ident, lengths, meter=None):
    """Independent named incidence register, constructed before allocation."""
    meter = _noop if meter is None else meter
    edges, quota = _check(ident, lengths)
    order = 1 + sum(lengths) + sum(quota.values())
    if order > 256:
        raise ValueError("literal materialization exceeds 256")
    meter("events", 120 * order + 1000)
    original_edges = []
    for i, ends in enumerate(edges):
        chain = _chain(i, ends, lengths[i])
        original_edges.extend(zip(chain, chain[1:]))
    for host, count in sorted(quota.items()):
        original_edges.extend((host, _pendant(host, j))
                              for j in range(1, count + 1))
    names = sorted({x for edge in original_edges for x in edge})
    return {"vertices": names,
            "edges": [list(edge) for edge in original_edges]}


@dataclass(frozen=True)
class Line:
    """Rational affine form in z=ell−1. Symbolic only on retained branches."""

    c: Fraction
    a: tuple

    def __add__(self, other):
        if isinstance(other, Line):
            return Line(self.c + other.c,
                        tuple(a + b for a, b in zip(self.a, other.a)))
        return Line(self.c + other, self.a)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-1 * other)

    def __rsub__(self, other):
        return (-1 * self) + other

    def __mul__(self, factor):
        return Line(self.c * factor, tuple(a * factor for a in self.a))

    __rmul__ = __mul__

    def evaluate(self, z):
        return self.c + sum(a * v for a, v in zip(self.a, z))

    def packed(self):
        denominator = lcm(self.c.denominator,
                          *(coefficient.denominator for coefficient in self.a))
        values = (self.c, *self.a)
        nums = tuple(int(coefficient * denominator) for coefficient in values)
        if any(value.bit_length() > 4096 for value in (*nums, denominator)):
            raise ValueError("affine allocation exceeds integer envelope")
        return (denominator, nums[1:], nums[0])

    def half(self, parity):
        return (self - parity) * Fraction(1, 2)


def _value(value, lengths):
    if isinstance(value, Line):
        out = value.evaluate(length - 1 for length in lengths)
        if out.denominator != 1:
            raise ValueError("nonintegral affine evaluation")
        return int(out)
    return value


def _half(value, parity):
    return value.half(parity) if isinstance(value, Line) else value // 2


def _constant(value, dimension):
    return Line(Fraction(value), (Fraction(0),) * dimension)


def _line(value, dimension):
    return value if isinstance(value, Line) else _constant(value, dimension)


@dataclass(frozen=True)
class Plan:
    spine: tuple
    leaves: tuple
    step_lengths: tuple


def _plan_data(ident, lengths, meter):
    edges, quota = _check(ident, lengths)
    degree = Counter(v for edge in edges for v in edge)
    core_leaves = {v for v in degree if degree[v] == 1}
    adjacency = {v: {} for v in degree}

    def connect(u, v, index, minus):
        adjacency[u][v] = (index, minus)
        adjacency[v][u] = (index, minus)

    for i, (u, v) in enumerate(edges):
        meter("allocation_partial_states", 1)
        meter("events", 80)
        if lengths[i] > 1 and (u in core_leaves or v in core_leaves):
            low_is_leaf = u in core_leaves
            inner = f"@{i}:{'L' if low_is_leaf else 'R'}"
            adjacency[inner] = {}
            leaf = u if low_is_leaf else v
            center = v if low_is_leaf else u
            connect(leaf, inner, None, 1)
            connect(inner, center, i, 1)
        else:
            connect(u, v, i, 0)

    names = sorted(adjacency)
    for start in names:
        # A tree has one route to each endpoint. Root it at the chosen start.
        parent = {start: None}
        todo = [start]
        for at in todo:
            meter("allocation_partial_states", 1)
            meter("events", 70)
            for neighbor in sorted(adjacency[at]):
                if neighbor != parent[at]:
                    parent[neighbor] = at
                    todo.append(neighbor)
        for end in names:
            meter("allocation_partial_states", 1)
            meter("events", 800)
            path = []
            at = end
            while at is not None:
                path.append(at)
                at = parent[at]
            path.reverse()
            inside = set(path)
            outside = set(names) - inside
            if any(leaf not in core_leaves
                   or not set(adjacency[leaf]).issubset(inside)
                   or any(i is not None and lengths[i] - m != 1
                          for i, m in adjacency[leaf].values())
                   for leaf in outside):
                continue
            leaves = [tuple(sorted(set(adjacency[v]) - inside)) for v in path]
            steps = tuple(adjacency[u][v] for u, v in zip(path, path[1:]))
            # The products are bounded by the factorial of at most four leaves.
            options = []
            for local in leaves:
                orders = []
                for order in permutations(local):
                    meter("allocation_partial_states", 1)
                    meter("events", 50)
                    orders.append(order)
                options.append(orders)
            for ordered_leaves in product(*options):
                meter("allocation_partial_states", 1)
                meter("events", 80)
                yield Plan(tuple(path), tuple(ordered_leaves), steps)


@dataclass(frozen=True)
class Piece:
    before: object
    count: object
    lower: object
    upper: object
    low: bool
    host: str | None


@dataclass(frozen=True)
class Sweep:
    pieces: tuple
    ranks: dict
    removed: dict
    edges: object
    start: str


def _refine(plan, quota, lengths, symbolic=False):
    dimension = len(lengths)
    if symbolic:
        variables = [Line(Fraction(1), tuple(Fraction(i == j)
                     for j in range(dimension))) for i in range(dimension)]
    else:
        variables = lengths
    total = sum(variables)
    lower, upper, time, active_low = 0, total, 0, True
    pieces, ranks, removed = [], {}, {}

    def add_piece(count, low, host=None):
        nonlocal time, lower, upper
        steps = _value(count, lengths)
        if steps < 1:
            raise ValueError("empty piece")
        parity = steps % 2
        first = _half(count, parity) + parity
        second = _half(count, parity)
        if host is not None:
            if steps != 1:
                raise ValueError("marked departure not isolated")
            removed[host] = (len(pieces), low)
        pieces.append(Piece(time, count, lower, upper, low, host))
        lower += first if low else second
        upper -= second if low else first
        time += count

    for j, (vertex, local) in enumerate(zip(plan.spine, plan.leaves)):
        if vertex in quota:
            ranks[vertex] = lower if active_low else upper
        for leaf in local:
            ranks[leaf] = upper if active_low else lower
            add_piece(1, not active_low, leaf)
        if j == len(plan.step_lengths):
            continue
        index, minus = plan.step_lengths[j]
        count = minus if index is None else variables[index] - minus
        if vertex in quota:
            add_piece(1, active_low, vertex)
            count -= 1
            active_low = not active_low
        steps = _value(count, lengths)
        if steps:
            add_piece(count, active_low)
            if steps % 2:
                active_low = not active_low
    if (set(ranks) != set(quota) or _value(time, lengths) != sum(lengths)
            or _value(lower, lengths) != _value(upper, lengths)):
        raise ValueError("incomplete physical template")
    return Sweep(tuple(pieces), ranks, removed, total, plan.spine[0])


def _compositions(total, meter):
    meter("allocation_partial_states", 1)
    meter("events", 100)
    if total == 0:
        yield ()
    else:
        for first in range(1, total + 1):
            for rest in _compositions(total - first, meter):
                yield (first, *rest)


def _block_choices(sweep, remaining, meter, prefix=(), piece=0, first_offset=0):
    meter("allocation_partial_states", 1)
    meter("events", 120)
    if remaining == 0:
        yield prefix
        return
    for index in range(piece, len(sweep.pieces)):
        count = sweep.pieces[index].count
        low_offset = first_offset if index == piece else 0
        for parity in range(2):
            meter("allocation_partial_states", 1)
            meter("events", 70)
            minimum = low_offset + (parity - low_offset) % 2
            if minimum < count:
                yield from _block_choices(
                    sweep, remaining - 1, meter, (*prefix, (index, parity)),
                    index, minimum + 1)


def _colors(balance, meter, prefix=()):
    meter("allocation_partial_states", 1)
    meter("events", 100)
    if not any(balance.values()):
        yield prefix
        return
    for host in sorted(balance):
        meter("allocation_partial_states", 1)
        meter("events", 70)
        if balance[host]:
            balance[host] -= 1
            yield from _colors(balance, meter, (*prefix, host))
            balance[host] += 1


def _block_info(sweep, blocks, widths):
    detail = []
    for i, (piece_id, parity) in enumerate(blocks):
        piece = sweep.pieces[piece_id]
        low = piece.low != bool(parity)
        sigma = -1 if low else 1
        threshold = piece.lower + 1 if low else piece.upper
        # Offset k=2j+parity; g=(L+1)+j or U-j.
        beta = sweep.edges - piece.before - parity - 2 * sigma * threshold
        detail.append((i, low, sigma, threshold, beta))
    left = [i for i, low, *_ in detail if low]
    right = [i for i, low, *_ in reversed(detail) if not low]
    numeric = (*left, *right)
    tokens = []
    for group in numeric:
        for index in range(1, widths[group] + 1):
            tokens.append((group, sum(widths[group + 1:]) + index))
    before_host = {}
    shift = {}
    for host in sweep.ranks:
        removed = sweep.removed.get(host)
        applied = []
        for j, (piece_id, _) in enumerate(blocks):
            low = detail[j][1]
            if removed is None:
                passed = low
            elif removed[1]:
                passed = low and piece_id < removed[0]
            else:
                passed = low or piece_id >= removed[0]
            applied.append(passed)
        before_host[host] = tuple(applied)
        shift[host] = sum(width for width, passed in zip(widths, applied)
                          if passed)
    return detail, tuple(tokens), before_host, shift


def _rows(sweep, detail, tokens, before_host, shift, colors, assignment):
    rows = []
    for a, (host, target) in enumerate(zip(colors, assignment), 1):
        source_group, _ = tokens[a - 1]
        target_group, rho = tokens[target]
        _, _, sigma, _, beta = detail[target_group]
        sign = -1 if before_host[host][source_group] else 1
        constant = sweep.ranks[host] + shift[host] + 1 - a + sign * (beta - 1 + rho)
        rows.append((source_group, target_group, 2 * sign * sigma, constant))
    return tuple(rows)


def _chosen_rows(rows, count):
    chosen = [None] * count
    for index, (source, *_rest) in enumerate(rows):
        if chosen[source] is None:
            chosen[source] = index
    if any(index is None for index in chosen):
        raise ValueError("missing functional row")
    return tuple(chosen)


def _solve_numeric(rows, count):
    selected = tuple(rows[i] for i in _chosen_rows(rows, count))
    answers = {}

    def visit(start):
        chain = []
        at = start
        while at not in answers and at not in chain:
            chain.append(at)
            at = selected[at][1]
        if at not in answers:
            product_a, constant = 1, 0
            for i in chain[chain.index(at):]:
                _, _, a, c = selected[i]
                constant += product_a * c
                product_a *= a
            quotient, remainder = divmod(constant, 1 - product_a)
            if remainder:
                return False
            answers[at] = quotient
        for i in reversed(chain):
            if i not in answers:
                _, target, a, c = selected[i]
                answers[i] = a * answers[target] + c
        return True

    for i in range(count):
        if i not in answers and not visit(i):
            return "fractional", None
    if any(answers[i] != a * answers[j] + c for i, j, a, c in rows):
        return "unused_row", None
    return "candidate", tuple(answers[i] for i in range(count))


def _offsets(detail, blocks, gaps):
    return tuple(2 * (gap - threshold if low else threshold - gap) + parity
                 for gap, (_, low, _, threshold, _), (_, parity)
                 in zip(gaps, detail, blocks))


def _placement_valid(sweep, blocks, offsets):
    for k, ((piece_id, _), at) in enumerate(zip(blocks, offsets)):
        if not 0 <= at < sweep.pieces[piece_id].count:
            return False
        if k and blocks[k - 1][0] == piece_id and offsets[k - 1] >= at:
            return False
    return True


def _gauss(rows, count, dimension):
    """Direct exact rational elimination, independently of cycle recurrence."""
    chosen = _chosen_rows(rows, count)
    matrix = []
    for index in chosen:
        i, j, alpha, c = rows[index]
        lhs = [Fraction((i == k) - alpha * (j == k)) for k in range(count)]
        c = _line(c, dimension)
        matrix.append([*lhs, c.c, *c.a])
    for k in range(count):
        pivot = next(i for i in range(k, count) if matrix[i][k])
        matrix[pivot], matrix[k] = matrix[k], matrix[pivot]
        value = matrix[k][k]
        matrix[k] = [x / value for x in matrix[k]]
        for i, row in enumerate(matrix):
            if i != k and row[k]:
                matrix[i] = [a - row[k] * b
                             for a, b in zip(row, matrix[k])]
    return tuple(Line(row[count], tuple(row[count + 1:])) for row in matrix)


def _linear_guard(form, dimension):
    _, coeff, constant = _line(form, dimension).packed()
    return ("ge", coeff, constant)


def _equality_guards(form, dimension):
    return (_linear_guard(form, dimension), _linear_guard(-1 * form, dimension))


def _make_region(ident, lengths, sector, plan, e, widths, blocks, colors,
                 assignment, numeric_gaps, meter):
    meter("events", 100_000)
    dimension = len(lengths)
    _, quota = SKELETONS[ident]
    sweep = _refine(plan, quota, lengths, symbolic=True)
    detail, tokens, before_host, shift = _block_info(sweep, blocks, widths)
    rows = _rows(sweep, detail, tokens, before_host, shift, colors, assignment)
    gaps = _gauss(rows, len(widths), dimension)
    checked = tuple(_value(gap, lengths) for gap in gaps)
    if checked != numeric_gaps:
        raise ValueError("direct rational and selected functional solutions differ")
    guards = []
    variable = [Line(Fraction(0), tuple(Fraction(i == j)
                for j in range(dimension))) for i in range(dimension)]
    for i, (length, value) in enumerate(zip(lengths, variable)):
        guards.append(_linear_guard(value, dimension))
        if length <= 2 or i in sector:
            guards.extend(_equality_guards(value - (length - 1), dimension))
        else:
            guards.append(_linear_guard(value - 2, dimension))
        _, a, b = (value - (length - 1) % 2).packed()
        guards.append(("div", 2, a, b))
    offsets = _offsets(detail, blocks, gaps)
    for i, ((piece_id, parity), gap, at) in enumerate(zip(blocks, gaps, offsets)):
        piece = sweep.pieces[piece_id]
        guards.append(_linear_guard(at, dimension))
        guards.append(_linear_guard(piece.count - 1 - at, dimension))
        den, a, b = gap.packed()
        if den > 1:
            guards.append(("div", den, a, b))
        den, a, b = _line(at - parity, dimension).packed()
        guards.append(("div", 2 * den, a, b))
        if i and blocks[i - 1][0] == piece_id:
            guards.append(_linear_guard(at - offsets[i - 1] - 1, dimension))
    for i, j, sign, c in rows:
        guards.extend(_equality_guards(gaps[i] - sign * gaps[j] - c, dimension))
    # Explicit signed positivity protects the literal recovered incidence.
    for a, (host, target) in enumerate(zip(colors, assignment), 1):
        source_group, _ = tokens[a - 1]
        target_group, rho = tokens[target]
        _, _, sigma, _, beta = detail[target_group]
        sign = -1 if before_host[host][source_group] else 1
        x = gaps[source_group] - 1 + a
        y = 2 * sigma * gaps[target_group] + beta - 1 + rho
        h = sweep.ranks[host] + shift[host]
        guards.extend(_equality_guards(x - h - sign * y, dimension))
        guards.append(_linear_guard(y - 1, dimension))
    region = ("and", tuple(dict.fromkeys(guards)))
    if not region_holds(region, lengths):
        raise ValueError("retained guard rejects the chosen vector")
    return {
        "region": region, "skeleton": ident, "lengths": tuple(lengths),
        "sector": tuple(sector), "spine": plan.spine, "leaves": plan.leaves,
        "step_lengths": plan.step_lengths,
        "pieces": tuple({
            "before": _line(p.before, dimension).packed(),
            "count": _line(p.count, dimension).packed(),
            "lower": _line(p.lower, dimension).packed(),
            "upper": _line(p.upper, dimension).packed(),
            "low": p.low,
            "removed_host": p.host,
        } for p in sweep.pieces),
        "widths": widths, "blocks": blocks, "colors": colors,
        "assignment": assignment, "exterior": e, "tokens": tokens,
        "rows": tuple((i, j, alpha, _line(c, dimension).packed())
                      for i, j, alpha, c in rows),
        "retained_rows": _chosen_rows(rows, len(widths)),
        "gap_forms": tuple(g.packed() for g in gaps),
        "offset_forms": tuple(_line(k, dimension).packed() for k in offsets),
        "gaps": numeric_gaps,
        "actual_offsets": tuple(_value(at, lengths) for at in offsets),
        "host_ranks": {v: _line(x, dimension).packed() for v, x in sweep.ranks.items()},
        "removed_events": sweep.removed,
        "host_shifts": shift,
    }


def select(ident, lengths, meter, emit, sector=()):
    """Deterministic exact selector at a vector, returning a guarded region.

    A None result follows only from completed generation. Limits/interruptions
    from meter or emit propagate and never masquerade as exhaustive negatives.
    Completed attempts include every losslessly reconstructible decision index.
    """
    cursor = {"last_committed": -1, "pending": None, "stage": "input"}
    try:
        return _select(ident, lengths, meter, emit, sector, cursor)
    except Exception as error:
        if hasattr(error, "__dict__"):
            error.allocation_cursor = cursor.copy()
        raise


def _select(ident, lengths, meter, emit, sector, cursor):
    _, quota = _check(ident, lengths, sector)
    if any(length.bit_length() > 128 for length in lengths):
        raise ValueError("returned-vector allocation exceeds length bit envelope")
    total = sum(quota.values())
    emit({"type": "allocation_input", "skeleton": ident, "lengths": lengths,
          "sector": sector})
    serial = 0
    cursor["stage"] = "templates"
    for plan_number, plan in enumerate(_plan_data(ident, lengths, meter)):
        cursor.update(stage="template", template=plan_number)
        meter("events", 5000)
        sweep = _refine(plan, quota, lengths)
        emit({"type": "allocation_template", "index": plan_number,
              "spine": plan.spine, "leaves": plan.leaves, "steps": plan.step_lengths})
        for e in range(quota.get(sweep.start, 0), -1, -1):
            cursor.update(stage="exterior", exterior=e)
            meter("allocation_partial_states", 1)
            meter("events", 200)
            balance = dict(quota)
            if e:
                balance[sweep.start] -= e
            for widths in _compositions(total - e, meter):
                cursor.update(stage="blocks", widths=widths)
                count = len(widths)
                for blocks in _block_choices(sweep, count, meter):
                    cursor.update(stage="colors", blocks=blocks)
                    meter("events", 4000)
                    detail, tokens, before_host, shift = _block_info(sweep, blocks, widths)
                    for colors in _colors(balance, meter):
                        for assignment in permutations(range(total - e)):
                            identity = (plan_number, e, widths, blocks, colors, assignment)
                            cursor.update(stage="one_attempt", pending=(serial, identity))
                            meter("allocation_branches", 1)
                            meter("events", 4000)
                            rows = _rows(sweep, detail, tokens, before_host, shift,
                                         colors, assignment)
                            status, gaps = _solve_numeric(rows, count)
                            if gaps is not None:
                                offsets = _offsets(detail, blocks, gaps)
                                status = ("positive" if _placement_valid(sweep, blocks, offsets)
                                          else "outside_piece")
                            emit({"type": "allocation_attempt", "serial": serial,
                                  "id": identity,
                                  "outcome": status})
                            cursor.update(stage="after_attempt", last_committed=serial, pending=None)
                            serial += 1
                            if status == "positive":
                                cursor["stage"] = "positive_region"
                                return _make_region(ident, lengths, sector, plan, e,
                                                    widths, blocks, colors, assignment,
                                                    gaps, meter)
                    cursor["stage"] = "blocks"
                cursor["stage"] = "widths"
            cursor["stage"] = "exterior"
        cursor["stage"] = "templates"
    cursor["stage"] = "completed_generation"
    emit({"type": "allocation_exhausted", "branches": serial})
    return None


def region_holds(region, lengths):
    """Evaluate a retained conjunction at literal lengths, not normalized input."""
    z = tuple(length - 1 for length in lengths)
    if region[0] != "and":
        raise ValueError("branch region is not a conjunction")
    for guard in region[1]:
        a, c = guard[-2:]
        if len(a) != len(z) or guard[0] not in {"ge", "div"}:
            raise ValueError("malformed retained guard")
        value = c + sum(x * y for x, y in zip(a, z))
        if ((guard[0] == "ge" and value < 0)
                or (guard[0] == "div" and value % guard[1])):
            return False
    return True


def _unpack(form, lengths):
    denominator, coefficients, constant = form
    if type(denominator) is not int or denominator < 1:
        raise ValueError("bad affine denominator")
    ans = constant + sum(c * (length - 1)
                         for c, length in zip(coefficients, lengths))
    value, remainder = divmod(ans, denominator)
    if remainder:
        raise ValueError("noninteger reconstruction")
    return value


def _expand_port(name, lengths):
    if not name.startswith("@"):
        return name
    index, side = name[1:].split(":")
    i = int(index)
    return _interior(i, 1 if side == "L" else lengths[i] - 1)


def materialize(ident, lengths, witness, meter=None):
    """Expand a selected compatible branch and transport its literal reversal."""
    meter = _noop if meter is None else meter
    edges, quota = _check(ident, lengths, witness["sector"])
    if witness["skeleton"] != ident:
        raise ValueError("wrong branch skeleton")
    meter("events", 4000)
    if not region_holds(witness["region"], lengths):
        raise ValueError("literal lengths rejected by branch guards")
    graph = named_graph(ident, lengths, meter)
    meter("events", 2000 + 220 * len(graph["vertices"]))
    core = {}
    for i, ends in enumerate(edges):
        path = _chain(i, ends, lengths[i])
        for u, v in zip(path, path[1:]):
            core.setdefault(u, set()).add(v)
            core.setdefault(v, set()).add(u)
    start = _expand_port(witness["spine"][0], lengths)
    end = _expand_port(witness["spine"][-1], lengths)
    todo = [start]
    parent = {start: None}
    for here in todo:
        for neighbor in sorted(core[here]):
            if neighbor not in parent:
                parent[neighbor] = here
                todo.append(neighbor)
    path = []
    at = end
    while at is not None:
        path.append(at)
        at = parent[at]
    path.reverse()
    expected_order = [_expand_port(v, lengths) for v in witness["spine"]]
    if [v for v in path if v in expected_order] != expected_order:
        raise ValueError("actual spine disagrees with compressed template")
    leaves = {v: [] for v in path}
    for v, order in zip(expected_order, witness["leaves"]):
        leaves[v] = list(order)
    if any(set(leaves[v]) != core[v] - set(path) for v in path):
        raise ValueError("actual leaf assignments disagree with template")
    raw_ranks = {}
    low, high, active_low = 0, sum(lengths), True
    for index, vertex in enumerate(path):
        raw_ranks[vertex] = low if active_low else high
        for leaf in leaves[vertex]:
            raw_ranks[leaf] = high if active_low else low
            if active_low:
                high -= 1
            else:
                low += 1
        if index < len(path) - 1:
            if active_low:
                low += 1
            else:
                high -= 1
            active_low = not active_low
    if (set(raw_ranks) != set(core)
            or any(raw_ranks[v] != _unpack(form, lengths)
                   for v, form in witness["host_ranks"].items())):
        raise ValueError("expanded and compressed rank inventories differ")
    gap_values = tuple(_unpack(form, lengths) for form in witness["gap_forms"])
    actual_holes = sorted(g for g, width in zip(gap_values, witness["widths"])
                          for _ in range(width))
    labels = {v: rank + sum(g <= rank for g in actual_holes)
              for v, rank in raw_ranks.items()}
    taken = Counter()
    for a, (g, host) in enumerate(zip(actual_holes, witness["colors"]), 1):
        taken[host] += 1
        labels[_pendant(host, taken[host])] = g - 1 + a
    tail = sum(lengths) + len(actual_holes)
    for step in range(1, witness["exterior"] + 1):
        taken[start] += 1
        labels[_pendant(start, taken[start])] = tail + step
    if taken != Counter(quota):
        raise ValueError("wrong named host quotas")
    if set(labels) != set(graph["vertices"]) or set(labels.values()) != set(range(len(labels))):
        raise ValueError("wrong literal label inventory")
    if {abs(labels[u] - labels[v]) for u, v in graph["edges"]} != set(range(1, len(labels))):
        raise ValueError("wrong literal difference inventory")
    reverse = {"vertices": [f"rev:{v}" for v in graph["vertices"]],
               "edges": [[f"rev:{u}", f"rev:{v}"] for u, v in graph["edges"]]}
    return {"graph": graph, "labels": labels,
            "reversal": {"graph": reverse, "labels": {f"rev:{v}": label
                                                     for v, label in labels.items()}}}
