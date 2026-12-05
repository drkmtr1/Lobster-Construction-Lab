"""Lazy exact Cooper feasibility on nonnegative integer coordinates.

The solver never builds the disjunction of projected branches. It retains one
guarded substitution and its ancestors. The final coordinate uses numeric
inequality transitions and CRT to avoid symbolic remainder expansion. A
witness is checked against the original Boolean formula. A negative is returned
only after all relevant representatives have been exhausted.
"""
from math import gcd


def require(condition, message):
    if not condition:
        raise ValueError(message)


def negate(formula):
    if type(formula) is bool:
        return not formula
    return formula[1] if formula[0] == "not" else ("not", formula)


def join(op, children):
    identity = op == "and"
    seen = {}
    for child in children:
        if type(child) is bool:
            if child != identity:
                return child
        elif negate(child) in seen:
            return not identity
        else:
            seen[child] = None
    if not seen:
        return identity
    if len(seen) == 1:
        return next(iter(seen))
    return op, tuple(seen)


def inequality(a, b):
    divisor = gcd(*a)
    if divisor == 0:
        return b >= 0
    return "ge", tuple(x // divisor for x in a), b // divisor


def divisible(modulus, a, b):
    common = gcd(modulus, *a)
    if b % common:
        return False
    modulus //= common
    if modulus == 1:
        return True
    half = modulus // 2

    def representative(x):
        return ((x // common + half) % modulus) - half

    return "div", modulus, tuple(map(representative, a)), representative(b)


def period_for(atoms, variable, charge):
    period = 1
    for atom in atoms:
        if atom[0] != "div":
            continue
        modulus, coeffs, _ = atom[1:]
        coefficient = coeffs[variable]
        charge(32, period, modulus, coefficient)
        part = modulus // gcd(modulus, coefficient)
        period = (period // gcd(period, part)) * part
    return period


def threshold(a, b):
    return -(b // a) if a > 0 else b // (-a) + 1


class Stream:
    def __init__(self, dimension, meter, emit):
        self.dimension = dimension
        self.meter = meter
        self.emit = emit
        self.zeros = (0,) * dimension
        self.counts = {"frames": 0, "substitutions": 0, "numeric_candidates": 0,
                       "generated_states": 0, "max_branch_path_formula_nodes": 0}
        self.path = []
        self.cursor = {"stage": "input"}
        self.root_profile = None

    def charge(self, base, *operands):
        # Exact integer operations remain explicitly charged as operands grow.
        limbs = 1 + max((abs(x).bit_length() for x in operands), default=0) // 30
        self.meter("events", base * limbs * limbs)

    def generated(self, amount=1):
        self.meter("nodes", amount)
        self.counts["generated_states"] += amount

    def transform(self, root, atom_transform):
        """Check or substitute each distinct reached node, with a local cache."""
        done = {}
        stack = [(root, False)]
        while stack:
            node, visited = stack.pop()
            self.meter("events", 64)
            ident = id(node)
            if ident in done:
                continue
            if type(node) is bool:
                done[ident] = node
                self.generated()
                continue
            require(type(node) is tuple and node, "invalid Boolean node")
            op = node[0]
            if op in ("ge", "div"):
                done[ident] = atom_transform(node)
                self.generated()
                continue
            require(len(node) == 2 and op in ("not", "and", "or"), "invalid Boolean node")
            children = (node[1],) if op == "not" else node[1]
            require(type(children) is tuple, "Boolean children must be a tuple")
            self.meter("events", 48 * len(children))
            if not visited:
                stack.append((node, True))
                stack.extend((child, False) for child in reversed(children))
            else:
                result = (negate(done[id(children[0])]) if op == "not" else
                          join(op, (done[id(child)] for child in children)))
                done[ident] = result
                self.generated()
        return done[id(root)]

    def normalize_atom(self, atom):
        op = atom[0]
        require(len(atom) == (3 if op == "ge" else 4), "invalid atom shape")
        a, b = atom[-2:]
        require(type(a) is tuple and len(a) == self.dimension and type(b) is int
                and all(type(x) is int for x in a), "invalid affine operands")
        modulus = atom[1] if op == "div" else 1
        require(type(modulus) is int and modulus >= 1, "divisor must be positive")
        self.charge(80 + 24 * self.dimension, *a, b, modulus)
        return inequality(a, b) if op == "ge" else divisible(modulus, a, b)

    def evaluate(self, root, point):
        # Recursion here follows Boolean nesting only, while coordinate
        # elimination keeps one explicit parent branch per free variable.
        def value(node):
            self.meter("events", 24)
            if type(node) is bool:
                return node
            op = node[0]
            if op == "not":
                return not value(node[1])
            if op in ("and", "or"):
                accept = all if op == "and" else any
                return accept(value(c) for c in node[1])
            a, b = node[-2:]
            self.charge(32 + 12 * self.dimension, *a, b, *point)
            affine = b + sum(c * x for c, x in zip(a, point, strict=True))
            if op == "ge":
                return affine >= 0
            self.charge(8, affine, node[1])
            return affine % node[1] == 0
        return value(root)

    def profile(self, formula):
        seen = set()
        atoms = {}
        stack = [formula]
        while stack:
            node = stack.pop()
            self.meter("events", 48)
            ident = id(node)
            if ident in seen:
                continue
            seen.add(ident)
            if type(node) is bool:
                continue
            op = node[0]
            if op == "not":
                stack.append(node[1])
            elif op in ("or", "and"):
                self.meter("events", 8 * len(node[1]))
                stack.extend(reversed(node[1]))
            else:
                atoms[node] = None
        return tuple(atoms), len(seen)

    def marks(self, **fields):
        self.cursor = fields | {"ancestors": list(self.path)}

    def put(self, record):
        # The enclosing recorder meters actual serialized byte length.
        self.meter("events", 128 + 64 * (len(self.path) + self.dimension))
        self.emit(record)

    def solve_line(self, root, atoms, variable, period):
        """Search exact integer sign chambers on a necessary CRT progression."""
        low, high = 0, None
        residue, stride = 0, 1
        top = root[1] if root[0] == "and" else (root,)
        for lit in top:
            self.meter("events", 24)
            inverse = lit[0] == "not"
            atom = lit[1] if inverse else lit
            if atom[0] == "ge":
                a, b = atom[1][variable], atom[2]
                if inverse:
                    a, b = -a, -b - 1
                self.charge(24, a, b)
                if a > 0:
                    low = max(low, -(b // a))
                elif a < 0:
                    bound = b // (-a)
                    high = bound if high is None else min(high, bound)
            elif atom[0] == "div" and not inverse:
                modulus, a, b = atom[1], atom[2][variable], atom[3]
                self.charge(160, modulus, a, b, stride)
                g = gcd(a, modulus)
                if b % g:
                    return None
                modulus //= g
                if modulus == 1:
                    continue
                required = (-(b // g) * pow(a // g, -1, modulus)) % modulus
                g = gcd(stride, modulus)
                delta = required - residue
                if delta % g:
                    return None
                factor = modulus // g
                if factor != 1:
                    step = (delta // g) * pow(stride // g, -1, factor) % factor
                    residue = residue + stride * step
                    stride *= factor
        if high is not None and high < low:
            return None
        marks = {low}
        for atom in atoms:
            a, b = atom[-2][variable], atom[-1]
            self.charge(24, a, b)
            if atom[0] == "ge" and a:
                t = threshold(a, b)
                if low < t and (high is None or t <= high):
                    marks.add(t)
        self.meter("events", 24 * len(marks) * len(marks).bit_length())
        bounds = sorted(marks)
        bounds.append(None if high is None else high + 1)
        line_period = period // gcd(period, stride)
        trial = list(self.zeros)
        for start, end in zip(bounds, bounds[1:]):
            self.charge(40, start, stride, residue, line_period)
            base = start + (residue - start) % stride
            amount = line_period
            if end is not None:
                amount = min(amount, max(0, (end - 1 - base) // stride + 1))
            self.meter("events", 32)
            x = base
            for step in range(amount):
                self.marks(stage="integer_chamber", variable=variable, interval=(start, end),
                           residue=residue, stride=stride, period=line_period, offset=step,
                           candidate=x)
                self.generated()
                self.counts["numeric_candidates"] += 1
                trial[variable] = x
                if self.evaluate(root, trial):
                    return trial
                self.charge(8, x, stride)
                x += stride
        return None

    def substitution(self, root, variable, n, b, denominator, guard):
        def apply(atom):
            a, c = atom[-2:]
            leg = a[variable]
            if not leg:
                return atom
            modulus = atom[1] if atom[0] == "div" else 1
            self.charge(80 + 32 * self.dimension, *a, *n, b, c, denominator, modulus)
            coeffs = tuple(0 if j == variable else leg * u + denominator * v
                           for j, (u, v) in enumerate(zip(n, a, strict=True)))
            constant = leg * b + denominator * c
            if atom[0] == "ge":
                return inequality(coeffs, constant)
            return divisible(denominator * modulus, coeffs, constant)
        self.generated()
        return join("and", (guard, self.transform(root, apply)))

    def branch_plan(self, atoms, variable):
        """Return symbolic threshold numerators and all exact denominator ranges."""
        seen = {}
        for atom in atoms:
            a, b = atom[-2:]
            c = a[variable]
            self.charge(20 + 12 * self.dimension, *a, b)
            if atom[0] != "ge" or not c:
                continue
            self.generated()
            n = tuple(0 if j == variable else (-w if c > 0 else w) for j, w in enumerate(a))
            constant = -b + c - 1 if c > 0 else b - c
            seen[n, constant, abs(c)] = None
        return tuple(seen)

    def offset_range(self, marks, variable, first, stop):
        yield from ((self.zeros, offset, 1, True, None, 0, offset) for offset in range(first, stop))
        for atom_index, (n, constant, denominator) in enumerate(marks):
            self.marks(stage="threshold_base", variable=variable, threshold=atom_index)
            self.charge(32 + self.dimension, constant, denominator)
            if n == self.zeros:
                quotient, remainder = divmod(constant, denominator)
                if quotient < 0:
                    continue
                remainders = (remainder,)
            else:
                remainders = range(denominator)
            for remainder in remainders:
                self.marks(stage="threshold_remainder", variable=variable, threshold=atom_index,
                           remainder=remainder)
                self.generated(4)
                self.charge(68 + 24 * self.dimension, *n, constant, remainder, denominator)
                base = constant - remainder
                guard = join("and", (inequality(n, base), divisible(denominator, n, base)))
                if guard is False:
                    continue
                for offset in range(first, stop):
                    self.charge(12, base, denominator, offset)
                    yield n, base + denominator * offset, denominator, guard, atom_index, remainder, offset

    def representatives(self, marks, variable, period):
        """Prefer exact sign-boundary points, then all other periodic offsets."""
        yield from self.offset_range(marks, variable, 0, 1)
        if period > 1:
            yield from self.offset_range(marks, variable, 1, period)

    def search(self, formula, ancestor_formula_nodes=0):
        self.counts["frames"] += 1
        self.marks(stage="frame")
        self.generated()
        atoms, size = self.profile(formula)
        combined = ancestor_formula_nodes + size
        peak = "max_branch_path_formula_nodes"
        self.counts[peak] = max(self.counts[peak], combined)
        active = sorted({i for a in atoms for i, c in enumerate(a[-2]) if c})
        self.meter("events", 20 * (1 + len(atoms)) * (1 + self.dimension))
        plans = [(period_for(atoms, i, self.charge), i) for i in active]
        if self.root_profile is None:
            self.root_profile = {"nodes": size, "atoms": len(atoms),
                                 "active_variables": active, "coordinate_periods": plans}
            self.put({"kind": "stream_input", **self.root_profile})
        if self.evaluate(formula, self.zeros):
            return list(self.zeros)
        if not active:
            return None
        if len(active) == 1:
            period, variable = plans[0]
            return self.solve_line(formula, atoms, variable, period)
        best = None
        for period, variable in plans:
            marks = self.branch_plan(atoms, variable)
            self.charge(28 + len(marks), period, *(row[2] for row in marks))
            estimated = period * (1 + sum(x[2] for x in marks))
            if best is None or estimated < best[0]:
                best = estimated, variable, period, marks
        _, variable, period, marks = best
        for n, b, d, guard, atom, remainder, offset in self.representatives(marks, variable, period):
            cursor = {"stage": "substitution", "variable": variable, "threshold": atom,
                      "numerator": n, "constant": b, "denominator": d, "period": period,
                      "remainder": remainder, "offset": offset}
            self.marks(**cursor)
            self.generated()
            self.counts["substitutions"] += 1
            branch = self.substitution(formula, variable, n, b, d, guard)
            self.path.append(cursor)
            point = self.search(branch, combined)
            if point is not None:
                # Retain the full successful back-substitution chain for audit.
                self.charge(30 + 12 * self.dimension, *n, b, d, *point)
                numerator = b + sum(a * x for a, x in zip(n, point, strict=True))
                quotient, residual = divmod(numerator, d)
                require(not residual and quotient >= 0, "invalid guarded back-substitution")
                point[variable] = quotient
                require(self.evaluate(formula, point), "branch reconstruction failed")
                return point
            self.path.pop()
        return None


def solve(formula, dimension, meter, emit):
    """Return an exact witness or None after complete traversal; limits propagate."""
    require(type(dimension) is int and dimension >= 0, "invalid free-coordinate count")
    stream = Stream(dimension, meter, emit)
    try:
        normalized = stream.transform(formula, stream.normalize_atom)
        point = stream.search(normalized)
        if point is None:
            stream.put({"kind": "stream_terminal", "status": "complete_infeasible",
                        "counts": stream.counts})
            return None
        require(all(type(x) is int and x >= 0 for x in point) and stream.evaluate(formula, point),
                "witness fails original input")
        stream.put({"kind": "stream_terminal", "status": "witness", "point": point,
                    "path": stream.path, "cursor": stream.cursor, "counts": stream.counts})
        return tuple(point)
    except Exception as exc:
        exc.projection_cursor = dict(stream.cursor)
        exc.feasibility_counts = dict(stream.counts)
        raise
