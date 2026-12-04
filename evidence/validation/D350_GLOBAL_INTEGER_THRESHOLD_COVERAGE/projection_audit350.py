"""Read-only exact replay of a D350 projection trace; no projector imports."""

import json
from math import gcd


INTEGER_LIMIT = ((1 << 4095) - 1) | (1 << 4095)
MAX_RECORDS = 12_000_000
MAX_EVENTS = 10_000_000_000
MAX_ROWS = 250_000
MAX_TRACE_BYTES = 8 << 20


class AuditError(ValueError):
    """A trace or proof obligation failed."""


class AuditLimit(Exception):
    """Independent inspection reached a review envelope."""


def require(condition, detail):
    if not condition:
        raise AuditError(detail)


def integer(x):
    require(type(x) is int, "Expected exact integer")
    if x.bit_length() > 4096:
        raise AuditLimit("integer_bits")
    return x


def product(x, y):
    if y and abs(x) > INTEGER_LIMIT // abs(y):
        raise AuditLimit("integer_bits")
    return x * y


def total(x, y):
    if (y > 0 and x > INTEGER_LIMIT - y) or (y < 0 and x < -INTEGER_LIMIT - y):
        raise AuditLimit("integer_bits")
    return x + y


def schema(value, expected):
    if isinstance(expected, (tuple, list)):
        return isinstance(value, (tuple, list)) and len(value) == len(expected) and all(
            schema(x, y) for x, y in zip(value, expected))
    return type(value) is type(expected) and value == expected


class Budget:
    def __init__(self, meter):
        self.external = meter
        self.events = 0
        self.observations = 0

    def tick(self, n=1):
        if self.events + n > MAX_EVENTS:
            raise AuditLimit("review_event_limit")
        if self.external is not None:
            self.external("events", n)
        self.events += n

    def observe(self):
        self.tick(32)
        self.observations += 1


class Formula:
    """Independent structural normal forms with semantic IDs."""

    def __init__(self, budget, dimension):
        self.budget = budget
        self.dimension = dimension
        self.rows = [False, True]
        self.keys = {False: 0, True: 1}

    def retain(self, row):
        self.budget.tick(20 + len(row))
        if row in self.keys:
            return self.keys[row]
        if len(self.rows) >= MAX_ROWS:
            raise AuditLimit("audit_live_nodes")
        i = len(self.rows)
        self.keys[row] = i
        self.rows.append(row)
        return i

    def atom(self, op, a, c, modulus=1):
        self.budget.tick(25 + 20 * len(a))
        require(len(a) == self.dimension, "Coefficient arity mismatch")
        a = tuple(integer(x) for x in a)
        c = integer(c)
        if op == "ge":
            common = gcd(*a)
            if common == 0:
                return int(c >= 0)
            off, _ = divmod(c, common)
            return self.retain(("ge", tuple(x // common for x in a), off))
        require(op == "div" and integer(modulus) >= 1, "Malformed divisibility")
        common = gcd(modulus, gcd(*a))
        off, leftover = divmod(c, common)
        if leftover:
            return 0
        divisor = modulus // common
        if divisor == 1:
            return 1

        def reduce(x):
            r = x % divisor
            return r - divisor if r > divisor - r else r

        return self.retain(("div", divisor, tuple(reduce(x // common) for x in a), reduce(off)))

    def boolean(self, op, args):
        if op == "not":
            i, = args
            if i < 2:
                return i ^ 1
            row = self.rows[i]
            if row[0] == "not":
                return row[1]
            return self.retain((op, i))
        require(op in ("and", "or"), "Unknown Boolean connective")
        identity = int(op == "and")
        terms = set()
        for i in args:
            self.budget.tick(9)
            if i == 1 - identity:
                return i
            if i == identity:
                continue
            row = self.rows[i]
            if row[0] == op:
                self.budget.tick(5 * len(row[1]))
                terms.update(row[1])
            else:
                terms.add(i)
        if not terms:
            return identity
        if len(terms) == 1:
            return min(terms)
        self.budget.tick(12 * len(terms) * len(terms).bit_length())
        return self.retain((op, tuple(sorted(terms))))

    def original(self, root):
        done = {}
        for node in bottom_up(root, self.budget):
            if type(node) is bool:
                key = int(node)
            elif node[0] == "ge":
                key = self.atom("ge", node[1], node[2])
            elif node[0] == "div":
                key = self.atom("div", node[2], node[3], node[1])
            else:
                key = self.boolean(node[0], (done[id(c)] for c in children(node)))
            done[id(node)] = key
        return done[id(root)]

    def topological(self, root):
        pending = [root]
        seen = set()
        while pending:
            self.budget.tick(14)
            i = pending.pop()
            if i not in seen:
                seen.add(i)
                row = self.rows[i]
                if type(row) is not bool:
                    if row[0] == "not":
                        pending.append(row[1])
                    elif row[0] in ("and", "or"):
                        self.budget.tick(4 * len(row[1]))
                        pending.extend(row[1])
        self.budget.tick(12 * len(seen) * len(seen).bit_length())
        return sorted(seen)

    def truth(self, root, values):
        truth = {}
        for i in self.topological(root):
            self.budget.tick(15)
            row = self.rows[i]
            if type(row) is bool:
                truth[i] = row
            elif row[0] in ("ge", "div"):
                self.budget.tick(25 * self.dimension)
                value = affine(row[-2], row[-1], values)
                truth[i] = value >= 0 if row[0] == "ge" else value % row[1] == 0
            elif row[0] == "not":
                truth[i] = not truth[row[1]]
            else:
                self.budget.tick(6 * len(row[1]))
                actual = (truth[x] for x in row[1])
                truth[i] = all(actual) if row[0] == "and" else any(actual)
        return truth[root]

    def lift(self, root, variable, numerator, denominator, guard):
        if guard == 0:
            return 0
        a, b = numerator
        image = {}
        for i in self.topological(root):
            self.budget.tick(20)
            row = self.rows[i]
            if type(row) is bool:
                image[i] = int(row)
            elif row[0] in ("ge", "div"):
                coefficient = row[-2][variable]
                if coefficient == 0:
                    image[i] = i
                    continue
                self.budget.tick(25 * self.dimension)
                independent = list(row[-2])
                independent[variable] = 0
                slopes = tuple(total(product(d, denominator), product(coefficient, c))
                               for d, c in zip(independent, a))
                intercept = total(product(row[-1], denominator), product(coefficient, b))
                modulus = 1 if row[0] == "ge" else product(row[1], denominator)
                image[i] = self.atom(row[0], slopes, intercept, modulus)
            else:
                operands = (row[1],) if row[0] == "not" else row[1]
                image[i] = self.boolean(row[0], (image[x] for x in operands))
        return self.boolean("and", (guard, image[root]))


def children(node):
    if type(node) is bool:
        return ()
    require(isinstance(node, (tuple, list)) and bool(node), "Malformed input expression")
    op = node[0]
    if op == "ge":
        require(len(node) == 3 and isinstance(node[1], (tuple, list)), "Malformed inequality")
        return ()
    if op == "div":
        require(len(node) == 4 and isinstance(node[2], (tuple, list)), "Malformed congruence")
        return ()
    require(len(node) == 2 and op in ("not", "and", "or"), "Malformed Boolean input")
    if op == "not":
        return (node[1],)
    require(isinstance(node[1], (tuple, list)), "Malformed children")
    return node[1]


def bottom_up(root, budget):
    seen = set()
    stack = [(root, False)]
    while stack:
        budget.tick(20)
        node, visited = stack.pop()
        if id(node) in seen:
            continue
        if visited:
            seen.add(id(node))
            yield node
        else:
            kids = children(node)
            budget.tick(6 * len(kids))
            stack.append((node, True))
            stack.extend((v, False) for v in reversed(kids))


def affine(a, b, valuation):
    value = b
    for coefficient, coordinate in zip(a, valuation):
        value = total(value, product(coefficient, coordinate))
    return value


def direct(formula, values, meter=None):
    """Verify the original pre-normalization formula at one exact assignment."""
    budget = Budget(meter)
    require(all(integer(x) >= 0 for x in values), "Negative witness coordinate")
    return direct_evaluate(formula, tuple(values), budget)


def direct_evaluate(formula, values, budget):
    truth = {}
    for n in bottom_up(formula, budget):
        if type(n) is bool:
            result = n
        elif n[0] in ("ge", "div"):
            c, b = n[-2:]
            require(len(c) == len(values), "Witness dimension differs")
            budget.tick(28 * len(c))
            v = affine(tuple(integer(i) for i in c), integer(b), values)
            if n[0] == "ge":
                result = v >= 0
            else:
                require(integer(n[1]) > 0, "Invalid modulus")
                result = v % n[1] == 0
        else:
            op = n[0]
            kids = children(n)
            budget.tick(6 * len(kids))
            if op == "not":
                result = not truth[id(kids[0])]
            else:
                result = (all if op == "and" else any)(truth[id(x)] for x in kids)
        truth[id(n)] = result
    return truth[id(formula)]


class Trace:
    def __init__(self, records, formula, budget):
        self.records = iter(records)
        self.formula = formula
        self.budget = budget
        self.raw = []
        self.names = []
        self.peeked = None

    def advance(self):
        if self.budget.observations >= MAX_RECORDS:
            raise AuditLimit("review_record_limit")
        record = next(self.records)
        self.budget.observe()
        return record

    def reference(self, i):
        require(type(i) is int and 0 <= i < len(self.names), "Invalid or forward node ID")
        return self.names[i]

    def ingest(self, record):
        require(set(record) == {"kind", "id", "row"}, "Malformed node event")
        i = record["id"]
        require(type(i) is int and i == len(self.names) and i < MAX_ROWS, "Nonsequential node ID")
        row = record["row"]
        kids = children(row)
        self.budget.tick(10 + len(kids))
        if type(row) is bool:
            key = int(row)
        elif row[0] == "ge":
            key = self.formula.atom("ge", row[1], row[2])
        elif row[0] == "div":
            key = self.formula.atom("div", row[2], row[3], row[1])
        else:
            key = self.formula.boolean(row[0], (self.reference(v) for v in kids))
        self.raw.append(row)
        self.names.append(key)

    def peek(self):
        if self.peeked is None:
            while True:
                record = self.advance()
                require(type(record) is dict and type(record.get("kind")) is str, "Invalid trace event")
                if record["kind"] == "node":
                    self.ingest(record)
                else:
                    self.peeked = record
                    break
        return self.peeked

    def pop(self):
        row = self.peek()
        self.peeked = None
        return row

    def expect(self, kind, **fields):
        row = self.pop()
        check(row, kind, **fields)
        return row

    def active_atoms(self, root):
        self.reference(root)
        pending = [root]
        visited = set()
        atoms = set()
        while pending:
            self.budget.tick(15)
            i = pending.pop()
            if i not in visited:
                visited.add(i)
                row = self.raw[i]
                if type(row) is not bool and row[0] in ("ge", "div"):
                    atoms.add(i)
                else:
                    kids = children(row)
                    self.budget.tick(6 * len(kids))
                    pending.extend(kids)
        self.budget.tick(12 * len(atoms) * len(atoms).bit_length())
        return sorted(atoms)


def check(record, kind, **fields):
    expected = {"kind": kind, **fields}
    require(set(record) == set(expected) and all(schema(record[k], v) for k, v in expected.items()),
            f"Unexpected {kind} record")


def thresholds(trace, root, x, dimension):
    period = 1
    boundaries = []
    for atom in trace.active_atoms(root):
        trace.budget.tick(30 + 10 * dimension)
        row = trace.raw[atom]
        coeff, const = row[-2:]
        a = coeff[x]
        if not a:
            continue
        if row[0] == "div":
            m = row[1]
            reduction = gcd(a, m)
            individual = m // reduction
            common = gcd(individual, period)
            combined = product(individual, period // common)
            trace.expect("modular_period", atom=atom, coefficient=a, modulus=m,
                         gcd=reduction, individual=individual, prior=period,
                         lcm_gcd=common, combined=combined)
            period = combined
        else:
            denominator = abs(a)
            # floor((B)/D) form of the first integer on the new side
            # of the atom, choosing its rising or falling orientation.
            numerator = tuple(0 if j == x else (-v if a > 0 else v) for j, v in enumerate(coeff))
            constant = total(-const, denominator - 1) if a > 0 else total(const, denominator)
            trace.expect("transition", atom=atom, coefficient=a, numerator=numerator,
                         constant=constant, denominator=denominator)
            boundaries.append((atom, numerator, constant, denominator))
    trace.expect("candidate_range", period=period, transitions=len(boundaries),
                 residue_rule="0 <= remainder < denominator; 0 <= offset < period")
    return period, boundaries


def candidates(period, boundaries, dimension):
    zero = (0,) * dimension
    for j in range(period):
        yield None, 0, j, zero, 0, 1
    for atom, slopes, intercept, divisor in boundaries:
        for r in range(divisor):
            for j in range(period):
                yield atom, r, j, slopes, intercept, divisor


def projection(trace, root, x, dimension, position):
    formula = trace.formula
    trace.expect("projection_begin", input=root, variable=x)
    period, boundaries = thresholds(trace, root, x, dimension)
    order = candidates(period, boundaries, dimension)
    active = trace.reference(root)
    initial = (0,) * dimension
    retained = {}
    last = None
    ordinal = 0
    guard_input = None
    while trace.peek()["kind"] == "substitution":
        record = trace.pop()
        ordinal += 1
        position.update({"phase": "substitution", "variable": x, "ordinal": ordinal,
                         "last_completed": ordinal - 1})
        step = next(order, None)
        require(step is not None, "Extra threshold candidate")
        atom, r, j, slopes, constant, divisor = step
        if atom is None:
            guard, base = 1, 0
        else:
            base = total(constant, -r)
            if guard_input != (atom, r):
                guard = formula.boolean("and", (formula.atom("div", slopes, base, divisor),
                                                formula.atom("ge", slopes, base)))
                guard_input = atom, r
        guard_id, result_id = record.get("guard"), record.get("result")
        check(record, "substitution", ordinal=ordinal, atom=atom, remainder=r, offset=j,
              guard=guard_id, result=result_id)
        require(trace.reference(guard_id) == guard, "Substitution guard differs")
        num = total(base, product(divisor, j)) if guard else 0
        projected = formula.lift(active, x, (slopes, num), divisor, guard)
        require(trace.reference(result_id) == projected, "Substituted Boolean formula differs")
        if projected:
            retained.setdefault(result_id, (atom, r, j, slopes, num, divisor))
        last = result_id
        position["last_completed"] = ordinal
    record = trace.pop()
    if record["kind"] == "projection_witness_prefix":
        require(last is not None and last in retained, "Prefix has no generated positive candidate")
        check(record, "projection_witness_prefix", input=root, variable=x,
              all_other_coordinates=0, true_candidate=last, last_completed=ordinal,
              projection_complete=False)
        require(formula.truth(trace.reference(last), initial), "Invalid prefix candidate")
        return last, retained, True
    require(next(order, None) is None, "Incomplete threshold or residue coverage falsely closed")
    output = record.get("output")
    check(record, "projection_complete", input=root, variable=x, candidates=ordinal, output=output)
    exact = formula.boolean("or", (trace.reference(x) for x in retained))
    require(trace.reference(output) == exact, "Projected disjunction differs")
    return output, retained, False


def audit(formula, order, records, meter=None, *, allow_incomplete=False, dimension=None):
    """Check an exact witness or a complete empty projection; cap is INCOMPLETE.

    Input records are bare dictionaries. Review counters charge "events" on the
    optional monitor; the returned count also reports retained observations.
    A caller must separately bind the original frozen query and its exact trace.
    """
    budget = Budget(meter)
    position = {"phase": "input"}
    stages = []
    order = tuple(order)
    try:
        dims = set()
        used = set()
        for n in bottom_up(formula, budget):
            if type(n) is not bool and n[0] in ("ge", "div"):
                dims.add(len(n[-2]))
                used.update(i for i, v in enumerate(n[-2]) if integer(v))
        require(len(dims) <= 1 and (dimension is None or not dims or dims == {dimension}),
                "Inconsistent original dimensions")
        if dimension is None:
            dimension = next(iter(dims), max(order, default=-1) + 1)
        require(type(dimension) is int and dimension >= 0
                and all(type(x) is int and 0 <= x < dimension for x in order)
                and len(set(order)) == len(order) and used <= set(order), "Invalid elimination scope")
        bank = Formula(budget, dimension)
        original = bank.original(formula)
        trace = Trace(records, bank, budget)
        row = trace.pop()
        initial = row.get("input")
        check(row, "solve_begin", input=initial, order=order, nonnegative_coordinates=True)
        require(trace.reference(initial) == original, "Trace input differs from exact frozen query")
        current = initial
        early = False
        for x in order:
            position = {"phase": "projection", "variable": x, "last_completed": None}
            next_root, retained, early = projection(trace, current, x, dimension, position)
            stages.append((x, current, retained))
            current = next_root
            if early:
                break
        zero = [0] * dimension
        if not early and trace.reference(current) == 0:
            trace.expect("decision", status="complete_infeasible", output=current)
            result = {"status": "COMPLETE_INFEASIBLE", "witness": None, "projection_complete": True}
        else:
            assignment = zero
            for x, old, retained in reversed(stages):
                position = {"phase": "back_substitution", "variable": x}
                row = trace.pop()
                candidate = row.get("candidate")
                require(type(candidate) is int and candidate in retained, "Unretained replay candidate")
                atom, r, j, slopes, num, divisor = retained[candidate]
                require(bank.truth(trace.reference(candidate), assignment), "False replay candidate")
                base = affine(slopes, num, assignment)
                value, rem = divmod(base, divisor)
                require(value >= 0 and not rem, "Noninteger or negative replay coordinate")
                check(row, "back_substitution", variable=x, candidate=candidate,
                      atom=atom, remainder=r, offset=j, denominator=divisor, value=value, input=old)
                assignment[x] = value
                require(bank.truth(trace.reference(old), assignment), "Replay failed projected ancestor")
            trace.expect("decision", status="witness", assignment=assignment, input=initial)
            require(direct_evaluate(formula, assignment, budget), "Returned vector fails original query")
            result = {"status": "WITNESS", "witness": tuple(assignment), "projection_complete": not early}
        try:
            trace.advance()
        except StopIteration:
            pass
        else:
            raise AuditError("Unexpected records after terminal decision")
        return result | {"events": budget.events, "observations": budget.observations}
    except AuditLimit as exc:
        return {"status": "INCOMPLETE", "reason": str(exc), "cursor": position,
                "events": budget.events, "observations": budget.observations}
    except StopIteration as exc:
        if not allow_incomplete:
            raise AuditError("Trace ended without an exact terminal decision") from exc
        return {"status": "INCOMPLETE", "reason": "upstream_trace_prefix", "cursor": position,
                "events": budget.events, "observations": budget.observations}


def json_lines(path, limit=MAX_TRACE_BYTES, meter=None):
    """Read bounded exact JSON-lines records; duplicate keys are invalid."""
    def unique(pairs):
        result = {}
        for k, v in pairs:
            require(k not in result, "Duplicate JSON record field")
            result[k] = v
        return result

    with path.open("rb") as stream:
        used = 0
        while True:
            line = stream.readline(limit - used + 1)
            if not line:
                return
            used += len(line)
            if used > limit:
                raise AuditLimit("proof_trace_bytes")
            require(line.endswith(b"\n"), "Truncated trace line")
            if meter is not None:
                meter("events", 24 + 8 * len(line))
            yield json.loads(line, object_pairs_hook=unique)
