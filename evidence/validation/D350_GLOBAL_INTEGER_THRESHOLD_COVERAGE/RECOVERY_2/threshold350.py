"""Exact integer-threshold existential projection with a streaming DAG trace."""

import json
from math import gcd


BITS = 4096
LIVE_NODES = 250_000
LIVE_BYTES = 8 * (1 << 20)
TRACE_BYTES = 8 * (1 << 20)
MAX_INTEGER = ((1 << (BITS - 1)) - 1) | (1 << (BITS - 1))


class ProjectionLimit(Exception):
    """Exact projection stopped before its next bounded operation."""


def need(condition, message):
    if not condition:
        raise ValueError(message)


def bit_integer(n):
    need(type(n) is int, "Arithmetic operands must be integers")
    if n.bit_length() > BITS:
        raise ProjectionLimit("integer_bits")
    return n


def plus(a, b):
    if a and b and (a > 0) == (b > 0) and max(a.bit_length(), b.bit_length()) == BITS:
        if abs(a) > MAX_INTEGER - abs(b):
            raise ProjectionLimit("integer_bits")
    return bit_integer(a + b)


def times(a, b):
    if a and b and a.bit_length() + b.bit_length() > BITS:
        if abs(a) > MAX_INTEGER // abs(b):
            raise ProjectionLimit("integer_bits")
    return bit_integer(a * b)


def ge(coefficients, constant):
    """Canonical integer inequality, allowing exact gcd rounding."""
    c = tuple(bit_integer(a) for a in coefficients)
    b = bit_integer(constant)
    d = gcd(*c)
    if not d:
        return b >= 0
    return "ge", tuple(a // d for a in c), b // d


def div(modulus, coefficients, constant):
    """Canonical integer divisibility, retaining its exact meaning."""
    m = bit_integer(modulus)
    need(m > 0, "Divisibility modulus must be positive")
    c = tuple(bit_integer(a) for a in coefficients)
    b = bit_integer(constant)
    d = gcd(m, *c)
    if b % d:
        return False
    m //= d
    if m == 1:
        return True

    def representative(a):
        r = (a // d) % m
        return r - m if r > m // 2 else r

    return "div", m, tuple(representative(a) for a in c), representative(b)


def neg(node):
    if type(node) is bool:
        return not node
    if node[0] == "not":
        return node[1]
    return "not", node


def join(kind, nodes):
    want = kind == "and"
    kept = {}
    for n in nodes:
        if type(n) is bool:
            if n != want:
                return not want
            continue
        if n[0] == kind:
            kept.update(dict.fromkeys(n[1]))
        else:
            kept[n] = None
    if not kept:
        return want
    if len(kept) == 1:
        return next(iter(kept))
    return kind, tuple(kept)


def conj(nodes):
    return join("and", nodes)


def disj(nodes):
    return join("or", nodes)


def from_json(node):
    """Restore the exact structural tuple representation after JSON readback."""
    if type(node) is bool:
        return node
    need(isinstance(node, (tuple, list)) and bool(node), "Invalid formula node")
    kind = node[0]
    if kind == "ge" and len(node) == 3:
        return kind, tuple(node[1]), node[2]
    if kind == "div" and len(node) == 4:
        return kind, node[1], tuple(node[2]), node[3]
    if kind == "not" and len(node) == 2:
        return kind, from_json(node[1])
    if kind in ("and", "or") and len(node) == 2:
        return kind, tuple(from_json(a) for a in node[1])
    raise ValueError("Invalid formula shape")


def value_at(coefficients, constant, assignment):
    need(len(coefficients) == len(assignment), "Formula/assignment arity mismatch")
    value = bit_integer(constant)
    for a, x in zip(coefficients, assignment):
        value = plus(value, times(a, x))
    return value


def evaluate(node, assignment):
    """Independent direct evaluation of the public formula representation."""
    assignment = tuple(bit_integer(v) for v in assignment)

    def test(n):
        if type(n) is bool:
            return n
        kind = n[0]
        if kind == "ge":
            return value_at(n[1], n[2], assignment) >= 0
        if kind == "div":
            need(type(n[1]) is int and n[1] > 0, "Invalid modulus")
            return value_at(n[2], n[3], assignment) % n[1] == 0
        if kind == "not":
            return not test(n[1])
        if kind == "and":
            return all(test(c) for c in n[1])
        if kind == "or":
            return any(test(c) for c in n[1])
        raise ValueError("Invalid formula operator")

    return test(node)


class Arena:
    """Interned proof nodes. Node references always point backward."""

    def __init__(self, meter, emit):
        self.meter = meter
        self.sink = emit
        self.rows = []
        self.zero = []
        self.ids = {}
        self.bytes = 0
        self.trace_bytes = 0
        self.cursor = {"phase": "input", "last_completed": None}
        self.make(False)
        self.make(True)

    def write(self, record, size=None):
        # Use the compact JSON-lines record size. The enclosing writer must
        # separately account for its actual receipt, framing, and archive bytes.
        if size is None:
            size = len(json.dumps(record, separators=(",", ":")).encode("ascii")) + 1
        self.meter("events", 64 + 8 * size)
        if self.trace_bytes + size > TRACE_BYTES:
            raise ProjectionLimit("projection_trace_bytes")
        self.sink(record)
        self.trace_bytes += size

    def make(self, row):
        self.meter("nodes", 1)
        self.meter("events", 32)
        old = self.ids.get(row)
        if old is not None:
            return old
        if len(self.rows) >= LIVE_NODES:
            raise ProjectionLimit("live_dag_nodes")
        if type(row) is bool:
            z = row
        elif row[0] == "ge":
            z = row[2] >= 0
        elif row[0] == "div":
            z = row[3] % row[1] == 0
        elif row[0] == "not":
            z = not self.zero[row[1]]
        else:
            kind, children = row
            self.meter("events", 8 * len(children))
            z = (all if kind == "and" else any)(self.zero[x] for x in children)
        n = len(self.rows)
        record = {"kind": "node", "id": n, "row": row}
        size = len(json.dumps(record, separators=(",", ":")).encode("ascii")) + 1
        self.meter("events", 4 * size)
        if self.bytes + size > LIVE_BYTES:
            raise ProjectionLimit("live_dag_bytes")
        self.write(record, size)
        self.bytes += size
        self.rows.append(row)
        self.zero.append(z)
        self.ids[row] = n
        return n

    def inequality(self, c, b):
        self.meter("events", 32 + 16 * len(c))
        return self.make(ge(c, b))

    def divides(self, m, c, b):
        self.meter("events", 40 + 22 * len(c))
        return self.make(div(m, c, b))

    def join(self, kind, children):
        want = int(kind == "and")
        seen = set()
        for i in children:
            self.meter("events", 8)
            if i == 1 - want:
                return 1 - want
            if i == want:
                continue
            row = self.rows[i]
            if row[0] == kind:
                self.meter("events", 4 * len(row[1]))
                seen.update(row[1])
            else:
                seen.add(i)
        if not seen:
            return want
        if len(seen) == 1:
            return next(iter(seen))
        self.meter("events", 12 * len(seen) * len(seen).bit_length())
        return self.make((kind, tuple(sorted(seen))))

    def negate(self, i):
        self.meter("events", 8)
        if i in (0, 1):
            return 1 - i
        row = self.rows[i]
        if row[0] == "not":
            return row[1]
        return self.make(("not", i))

    def import_root(self, root, dimension):
        done = {}
        stack = [(root, False)]
        while stack:
            self.meter("events", 24)
            value, visited = stack.pop()
            ident = id(value)
            if ident in done:
                continue
            if type(value) is bool:
                done[ident] = int(value)
                continue
            need(type(value) is tuple and len(value) >= 2, "Invalid internal formula node")
            kind = value[0]
            if kind in ("ge", "div"):
                need(len(value) == (3 if kind == "ge" else 4), "Invalid atom arity")
                c = value[-2]
                need(type(c) is tuple and len(c) == dimension, "Invalid coefficient vector")
                if kind == "ge":
                    done[ident] = self.inequality(c, value[-1])
                else:
                    done[ident] = self.divides(value[1], c, value[-1])
                continue
            need(kind in ("not", "and", "or") and len(value) == 2, "Invalid Boolean form")
            children = (value[1],) if kind == "not" else value[1]
            need(type(children) is tuple, "Invalid Boolean inputs")
            if not visited:
                self.meter("events", 8 * len(children))
                stack.append((value, True))
                stack.extend((child, False) for child in reversed(children))
            elif kind == "not":
                done[ident] = self.negate(done[id(children[0])])
            else:
                done[ident] = self.join(kind, (done[id(c)] for c in children))
        return done[id(root)]

    def closure(self, root):
        seen = set()
        stack = [root]
        while stack:
            self.meter("events", 16)
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            row = self.rows[i]
            if type(row) is bool:
                continue
            if row[0] == "not":
                stack.append(row[1])
            elif row[0] in ("and", "or"):
                self.meter("events", 4 * len(row[1]))
                stack.extend(row[1])
        self.meter("events", 12 * len(seen) * len(seen).bit_length())
        return sorted(seen)

    def truth(self, root, assignment):
        tested = {}
        for i in self.closure(root):
            self.meter("events", 16)
            row = self.rows[i]
            if type(row) is bool:
                tested[i] = row
            elif row[0] in ("ge", "div"):
                self.meter("events", 24 * len(assignment))
                n = value_at(row[-2], row[-1], assignment)
                tested[i] = n >= 0 if row[0] == "ge" else n % row[1] == 0
            elif row[0] == "not":
                tested[i] = not tested[row[1]]
            else:
                self.meter("events", 8 * len(row[1]))
                tested[i] = (all if row[0] == "and" else any)(tested[v] for v in row[1])
        return tested[root]

    def substitute(self, live, formula, x, n, b, d, guard):
        result = {}
        for i in live:
            self.meter("events", 18)
            row = self.rows[i]
            if type(row) is bool:
                result[i] = i
            elif row[0] in ("ge", "div"):
                c, k = row[-2:]
                a = c[x]
                if not a:
                    # Independent atoms may be reused under the denominator guard.
                    result[i] = i
                    continue
                self.meter("events", 22 * len(c))
                out = tuple(0 if j == x else plus(times(a, n[j]), times(d, v))
                            for j, v in enumerate(c))
                const = plus(times(a, b), times(d, k))
                if row[0] == "ge":
                    result[i] = self.inequality(out, const)
                else:
                    result[i] = self.divides(times(d, row[1]), out, const)
            elif row[0] == "not":
                result[i] = self.negate(result[row[1]])
            else:
                result[i] = self.join(row[0], (result[v] for v in row[1]))
        return self.join("and", (guard, result[formula]))

    def project(self, formula, x, dimension):
        live = self.closure(formula)
        thresholds = []
        period = 1
        self.write({"kind": "projection_begin", "input": formula, "variable": x})
        for i in live:
            self.meter("events", 16 + 8 * dimension)
            row = self.rows[i]
            if type(row) is bool or row[0] not in ("ge", "div"):
                continue
            c, b = row[-2:]
            a = c[x]
            if not a:
                continue
            if row[0] == "div":
                divisor = gcd(row[1], a)
                p = row[1] // divisor
                common = gcd(period, p)
                old = period
                period = times(period // common, p)
                self.write({"kind": "modular_period", "atom": i, "coefficient": a,
                            "modulus": row[1], "gcd": divisor, "individual": p,
                            "prior": old, "lcm_gcd": common, "combined": period})
                continue
            denominator = abs(a)
            n = tuple(0 if j == x else (-v if a > 0 else v) for j, v in enumerate(c))
            constant = plus(-b, a - 1) if a > 0 else plus(b, denominator)
            thresholds.append((i, n, constant, denominator))
            self.write({"kind": "transition", "atom": i, "coefficient": a,
                        "numerator": n, "constant": constant, "denominator": denominator})
        self.write({"kind": "candidate_range", "period": period, "transitions": len(thresholds),
                    "residue_rule": "0 <= remainder < denominator; 0 <= offset < period"})

        candidates = {}
        attempt = 0

        def branch(atom, n, base, d, residue, offset, guard):
            nonlocal attempt
            attempt += 1
            self.cursor.update({"phase": "substitution", "variable": x, "atom": atom,
                                "remainder": residue, "offset": offset, "ordinal": attempt})
            self.meter("substitutions", 1)
            self.meter("events", 40 + 6 * dimension)
            if guard == 0:
                result = 0
            else:
                b = plus(base, times(d, offset))
                result = self.substitute(live, formula, x, n, b, d, guard)
            self.write({"kind": "substitution", "ordinal": attempt, "atom": atom,
                        "remainder": residue, "offset": offset, "guard": guard, "result": result})
            self.cursor["last_completed"] = attempt
            if result and result not in candidates:
                candidates[result] = (n, b, d, atom, residue, offset)
            return result

        zeros = (0,) * dimension
        for offset in range(period):
            result = branch(None, zeros, 0, 1, 0, offset, 1)
            if self.zero[result]:
                return self.early_projection(formula, x, candidates, result)
        for atom, n, const, d in thresholds:
            for residue in range(d):
                self.cursor.update({"phase": "remainder", "variable": x, "atom": atom,
                                    "remainder": residue, "offset": 0, "ordinal": attempt})
                self.meter("events", 36 + 8 * dimension)
                base = plus(const, -residue)
                guard = self.join("and", (self.divides(d, n, base), self.inequality(n, base)))
                for offset in range(period):
                    result = branch(atom, n, base, d, residue, offset, guard)
                    if self.zero[result]:
                        return self.early_projection(formula, x, candidates, result)
        projected = self.join("or", candidates)
        self.write({"kind": "projection_complete", "input": formula, "variable": x,
                    "candidates": attempt, "output": projected})
        return projected, candidates, False

    def early_projection(self, formula, x, candidates, found):
        self.write({"kind": "projection_witness_prefix", "input": formula, "variable": x,
                    "all_other_coordinates": 0, "true_candidate": found,
                    "last_completed": self.cursor["last_completed"],
                    "projection_complete": False})
        return found, candidates, True


def solve(formula, order, meter, emit):
    """Return a witness or None. None requires complete elimination to False.

    An early positive is the exact zero extension of one generated projection
    candidate. The trace labels it a witness prefix rather than a full projection.
    Initial and intermediate formulas use the same coefficient coordinate order.
    """
    order = tuple(order)
    dimension = len(order)
    need(all(type(x) is int for x in order) and set(order) == set(range(dimension)),
         "Elimination order must permute all coordinate indices")
    arena = None
    try:
        arena = Arena(meter, emit)
        root = arena.import_root(formula, dimension)
        arena.write({"kind": "solve_begin", "input": root, "order": order,
                     "nonnegative_coordinates": True})
        assignment = [0] * dimension
        stages = []
        current = root
        for x in order:
            arena.cursor = {"phase": "projection", "variable": x, "last_completed": None}
            output, candidates, early = arena.project(current, x, dimension)
            stages.append((x, current, candidates))
            current = output
            if early:
                break
        if not arena.truth(current, assignment):
            need(current == 0 and len(stages) == dimension, "Infeasibility without full projection")
            arena.write({"kind": "decision", "status": "complete_infeasible", "output": current})
            return None
        for x, old, candidates in reversed(stages):
            arena.cursor.update({"phase": "back_substitution", "variable": x})
            selected = next((i for i in candidates if arena.truth(i, assignment)), None)
            need(selected is not None, "No eligible back-substitution candidate")
            n, b, d, atom, residue, offset = candidates[selected]
            whole, remainder = divmod(value_at(n, b, assignment), d)
            need(remainder == 0 and whole >= 0, "Invalid candidate back-substitution")
            assignment[x] = whole
            need(arena.truth(old, assignment), "Original stage formula failed reconstruction")
            arena.write({"kind": "back_substitution", "variable": x, "candidate": selected,
                         "atom": atom, "remainder": residue, "offset": offset,
                         "denominator": d, "value": whole, "input": old})
        need(all(n >= 0 for n in assignment) and arena.truth(root, assignment),
             "Witness fails original formula")
        arena.write({"kind": "decision", "status": "witness", "assignment": assignment,
                     "input": root})
        return tuple(assignment)
    except Exception as exc:
        # Preserve the exact next operation for the caller's terminal receipt.
        exc.projection_cursor = dict(arena.cursor) if arena is not None else {"phase": "input"}
        raise
