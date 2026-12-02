"""Exact homogeneous kernels and metered rational feasibility for D307."""

from fractions import Fraction
from math import gcd

from research.d293_compact_spectrum.model import need


class LocalCap(Exception):
    """The current system is incomplete; its stream may yield to another."""


class Budget:
    def __init__(self, outer, limits):
        self.outer = outer
        self.limits = limits
        self.events = self.rows = self.peak = self.fixed_rows = 0

    def __call__(self, amount=1, kind=None):
        if self.events + amount > self.limits["events"]:
            raise LocalCap("system events")
        if kind == "rows" and self.rows == self.limits["rows"]:
            raise LocalCap("elimination rows")
        self.outer(amount, kind)
        self.events += amount
        self.rows += kind == "rows"

    def live(self, count):
        self()
        count += self.fixed_rows
        if count > self.limits["live"]:
            raise LocalCap("simultaneously live rows")
        self.peak = max(count, self.peak)

    def intcheck(self, x):
        if abs(x).bit_length() > self.limits["bits"]:
            raise LocalCap("rational bit size")
        return x

    def product(self, a, b):
        self(1 + (abs(a).bit_length() + abs(b).bit_length()) // 64)
        a, b = self.intcheck(a), self.intcheck(b)
        if a and b and abs(a).bit_length() + abs(b).bit_length() > self.limits["bits"]:
            raise LocalCap("rational bit size")
        return self.intcheck(a * b)

    def number(self, n, d=1):
        self(1 + (abs(n).bit_length() + abs(d).bit_length()) // 64)
        return Fraction(self.intcheck(n), self.intcheck(d))

    def add(self, a, b):
        p, q = self.product(a.numerator, b.denominator), self.product(b.numerator, a.denominator)
        if p and q and (p < 0) == (q < 0) and max(abs(p).bit_length(), abs(q).bit_length()) >= self.limits["bits"]:
            raise LocalCap("rational bit size")
        n = p + q
        return self.number(n, self.product(a.denominator, b.denominator))

    def mul(self, a, b):
        return self.number(self.product(a.numerator, b.numerator), self.product(a.denominator, b.denominator))

    def div(self, a, b):
        return self.number(self.product(a.numerator, b.denominator), self.product(a.denominator, b.numerator))

    def compare(self, a, b):
        p, q = self.product(a.numerator, b.denominator), self.product(b.numerator, a.denominator)
        return (p > q) - (p < q)

    def extreme(self, items, direction):
        out = None
        for a in items:
            self()
            if out is None or self.compare(a, out) * direction > 0:
                out = a
        return out

    def scale_add(self, a, b, q):
        return self.add(a, self.mul(b, q))

    def dot(self, a, b):
        result = Fraction(0)
        for x, y in zip(a, b, strict=True):
            self()
            if x and y:
                result = self.scale_add(result, x, y)
        return result

    def stamp(self):
        return dict(events=self.events, rows=self.rows, peak_rows=self.peak)


def kernel(rows, n, meter):
    """RREF homogeneous rows, then a column per actual free coordinate."""
    echelons = {}
    meter.live(len(rows) + 1)
    for row in rows:
        meter.live(len(rows) + len(echelons) + 2)
        meter(n + 1, "rows")
        vals = tuple(meter.number(x) for x in row)
        for i, p in sorted(echelons.items()):
            meter(n + 1)
            v = vals[i]
            if v:
                meter(n + 1, "rows")
                vals = tuple(meter.scale_add(a, b, -v) for a, b in zip(vals, p, strict=True))
        meter(n)
        pivot = next((j for j, x in enumerate(vals) if x), None)
        if pivot is not None:
            meter.live(len(rows) + len(echelons) + 3)
            d = vals[pivot]
            meter(n + 1, "rows")
            vect = tuple(meter.div(x, d) for x in vals)
            for j, old in echelons.items():
                meter()
                if old[pivot]:
                    meter(n + 1, "rows")
                    echelons[j] = tuple(meter.scale_add(x, y, -old[pivot])
                                        for x, y in zip(old, vect, strict=True))
            echelons[pivot] = vect
            meter.live(len(rows) + len(echelons) + 1)
    free = [j for j in range(n) if j not in echelons]
    meter.live(len(rows) + len(echelons) + n + 2)
    for _ in range(n):
        meter(1 + len(free), "rows")
    # Rows are coordinate functionals in the kernel basis. The root's functional is inserted by the caller.
    return [tuple((-echelons[j][i] if j in echelons else Fraction(int(i == j))) for i in free)
            for j in range(n)]


def feasibility(low, d, meter):
    """Exact Fourier–Motzkin with strongest-RHS deduplication and back-substitution."""
    live = {}
    history = []
    saved = 0

    def keep(target, a, rhs):
        meter(len(a) + 1)
        first = next((abs(x) for x in a if x), None)
        if first is None:
            return rhs <= 0
        a = tuple(meter.div(x, first) if x else x for x in a)
        rhs = meter.div(rhs, first)
        old = target.get(a)
        if old is None or meter.compare(rhs, old) > 0:
            target[a] = rhs
        return True

    for a in low:
        meter(1 + d, "rows")
        meter.live(len(live) + 2)
        if not keep(live, a, Fraction(1)):
            return None
    pending = set(range(d))
    while pending and live:
        meter(1 + 2 * len(live) * len(pending))
        def price(i):
            p = sum(row[i] > 0 for row in live)
            n = sum(row[i] < 0 for row in live)
            return p * n, i
        i = min(pending, key=price)
        pending.remove(i)
        pos, neg, zero = [], [], {}
        for a, b in live.items():
            meter()
            if a[i] > 0:
                pos.append((a, b))
            elif a[i] < 0:
                neg.append((a, b))
            else:
                zero[a] = b
        history.append((i, pos, neg))
        for a, b in pos:
            for aa, bb in neg:
                meter(1, "rows")
                meter.live(saved + len(live) + len(zero) + 2)
                x, y = a[i], -aa[i]
                row = tuple(meter.add(meter.div(p, x), meter.div(q, y))
                            for p, q in zip(a, aa, strict=True))
                rhs = meter.add(meter.div(b, x), meter.div(bb, y))
                if not keep(zero, row, rhs):
                    return None
        saved += len(pos) + len(neg)
        meter.live(saved + len(zero))
        live = zero
    x = [Fraction(0) for _ in range(d)]
    meter(d + 1)
    for i, pos, neg in reversed(history):
        def bounds(rows):
            for a, b in rows:
                meter()
                v = meter.add(b, -meter.dot(a, x))
                yield meter.div(v, a[i])
        lo = meter.extreme(bounds(pos), 1)
        hi = meter.extreme(bounds(neg), -1)
        need(lo is None or hi is None or meter.compare(lo, hi) <= 0, "exact FM reverse bounds")
        x[i] = lo if lo is not None else hi if hi is not None and hi < 0 else Fraction(0)
    need(all(meter.compare(meter.dot(a, x), Fraction(1)) >= 0 for a in low), "exact reconstructed low feasibility")
    return x


def operand(forms, slopes, meter):
    """Return the actual integer offset vector and exact feasibility diagnostics."""
    d = len(forms[0])
    pairs = []
    for v in range(len(slopes)):
        for w in range(v):
            meter()
            if slopes[v] == slopes[w]:
                test = tuple(meter.add(a, -b) for a, b in zip(forms[v], forms[w], strict=True))
                if not any(test):
                    return None, "forced collision"
                pairs.append(test)
    meter.fixed_rows += len(pairs)
    meter.live(0)
    low = [forms[v] for v in range(1, len(slopes)) if slopes[v] == 0]
    x = feasibility(low, d, meter)
    if x is None:
        return None, "positive lows infeasible"
    need(d > 0, "nonzero slope vector in kernel")
    z0 = [meter.dot(a, x) for a in forms]
    t = 0
    perturb = [Fraction(0)] * len(forms)
    delta = Fraction(0)
    if any(meter.dot(a, x) == 0 for a in pairs):
        for t in range(len(pairs) * (d - 1) + 1):
            power = [Fraction(1)]
            for _ in range(1, d):
                power.append(meter.mul(power[-1], Fraction(t)))
            if all(meter.dot(p, power) != 0 for p in pairs):
                perturb = [meter.dot(a, power) for a in forms]
                break
        else:
            raise ValueError("finite rational direction avoidance")
        V = meter.extreme(map(abs, perturb), 1)
        half = meter.div(Fraction(1), meter.mul(Fraction(2), meter.add(Fraction(1), V)))
        for i in range(1, len(pairs) + 2):
            eps = meter.div(half, Fraction(i))
            h = [meter.scale_add(a, b, eps) for a, b in zip(x, power, strict=True)]
            if all(meter.dot(a, h) != 0 for a in pairs):
                delta = eps
                break
        else:
            raise ValueError("finite rational perturbation avoidance")
    z = [meter.scale_add(a, b, delta) for a, b in zip(z0, perturb, strict=True)]
    high = meter.extreme((z[i] for i, k in enumerate(slopes) if k == 2), 1)
    shift = meter.div(max(high, Fraction(0)), Fraction(-2))
    z = [meter.scale_add(a, Fraction(k), shift) for k, a in zip(slopes, z, strict=True)]
    denom = 1
    for a in z:
        meter(1 + (denom.bit_length() + a.denominator.bit_length()) // 64)
        denom = meter.product(denom // gcd(denom, a.denominator), a.denominator)
    integers = [meter.product(a.numerator, denom // a.denominator) for a in z]
    common = 0
    for v in integers:
        meter(1 + (abs(v).bit_length() + common.bit_length()) // 64)
        common = gcd(common, v)
    removed = max(common, 1)
    integers = [v // removed for v in integers]
    rational = lambda p: [p.numerator, p.denominator]
    return integers, dict(dimension=d, kernel=[[rational(q) for q in row] for row in forms],
                          low_point=[rational(q) for q in x], direction_t=t,
                          epsilon=rational(delta), high_shift=rational(shift),
                          denominator=denom, common_factor=removed)
