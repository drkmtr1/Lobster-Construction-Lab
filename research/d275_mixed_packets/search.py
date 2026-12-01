"""Two exhaustive canonical row enumerators. No state merging or quotient."""

from research.d275_mixed_packets.construct import HOSTS, cuts, legal_parity, packet, require


class NodeCap(Exception):
    pass


class Work:
    def __init__(self, cap, charge):
        self.cap = cap
        self.charge = charge
        self.nodes = 0

    def node(self):
        if self.nodes == self.cap:
            raise NodeCap
        self.nodes += 1
        self.charge()


def demands(q):
    return {h: v-int(h in {"L3", "L4"}) for h, v in zip(HOSTS, q, strict=True)} | {"L7": 1, "L8": 1}


def primary(q, mark, budget, maximum=16):
    """Pick the cheapest eligible remaining input after exact row generation."""
    require(legal_parity(q), "canonical parity")
    n = sum(q)//2
    inputs, outputs = packet.palettes(n)
    require(len(inputs) == len(outputs) == 2*n <= maximum, "bound on actual residual row/frame count")
    needs = demands(q)
    for c, before in cuts(n, mark):
        choices = {}
        for a, x in sorted(inputs):
            rows = []
            for h in needs:
                budget.charge()
                b = a if h[0] == "L" else ("U" if a == "L" else "L")
                s = 3-int(h[1:])
                y = x + (s if b == "L" else -s)
                if (b, y) in outputs and (c is None or (x < c) == ((b, y) in before)):
                    rows.append((h, a+b, x, y))
            choices[(a, x)] = tuple(rows)

        def solve(remaining, free, counts):
            budget.node()
            if not remaining:
                return () if not free and not any(counts.values()) else None
            selected = None
            for i in sorted(remaining):
                budget.charge(1+len(choices[i]))
                eligible = [row for row in choices[i] if counts[row[0]] > 0 and (row[1][1], row[3]) in free]
                if not eligible:
                    return None
                if selected is None or len(eligible) < len(options):
                    selected, options = i, eligible
            for h, tag, x, y in options:
                counts[h] -= 1
                tail = solve(remaining-{selected}, free-{(tag[1], y)}, counts)
                counts[h] += 1
                if tail is not None:
                    return ((h, tag, x, y), *tail)
            return None

        answer = solve(inputs, outputs, needs.copy())
        if answer is not None:
            return answer
    return None


def corroborate(q, mark, budget, maximum=16):
    """Independent output-first traversal with a raw arithmetic eligibility test."""
    require(legal_parity(q), "canonical parity")
    n = sum(q)//2
    li = [x for x in range(n) if x != 2] + [n+2]
    lw = [w for w in range(n-4) if w != 1] + ([n-3] if n-3 != 1 else [])
    ins = [(0, x) for x in li] + [(1, x) for x in range(-2, n-2)]
    outs = [(0, y) for y in lw] + [(1, y) for y in range(-2, n+2)]
    require(len(ins) == len(outs) == 2*n <= maximum, "independent residual bound")
    counts = list(q) + [1, 1]
    counts[4] -= 1
    counts[6] -= 1
    hs = HOSTS + ("L7", "L8")
    if mark is None:
        admissions = [(None, None)]
    else:
        s = 3-int(mark[1:])
        admissions = []
        for c in range(3, n-3):
            a = 0 if s >= 0 else 1
            earlier = {(1-a, j) for j in range(c-abs(s), c)}
            later = {(a, j) for j in range(c, c+abs(s))}
            raw_past = {(b, y) for b, y in outs if y < c}
            if earlier <= raw_past and later <= set(outs):
                admissions.append((c, (raw_past-earlier) | later))
    # A fixed incoming width nine suffices for converting the canonical
    # equations to exact raw equations. The reflected model is independent of F.
    top = 8+2*n
    reflect = top-3
    for c, old in admissions:
        options = []
        for b, y in outs:
            candidates = []
            w = reflect-y if b else y
            for j, (a, x) in enumerate(ins):
                budget.charge()
                if c is not None and (x < c) != ((b, y) in old):
                    continue
                i = reflect-x if a else x
                low = a == b
                offset = 3-w+i if low else top-i-w
                role = ("L" if low else "H")+str(offset)
                if role in hs:
                    candidates.append((j, hs.index(role), (role, "LU"[a]+"LU"[b], x, y)))
            options.append(candidates)
        order = sorted(range(len(outs)), key=lambda i: (len(options[i]), i))

        def solve(level, used):
            budget.node()
            if level == len(order):
                return () if not any(counts) else None
            choices = options[order[level]]
            budget.charge(1+len(choices))
            for j, role, row in choices:
                if counts[role] and not ((1 << j) & used):
                    counts[role] -= 1
                    rest = solve(level+1, used | (1 << j))
                    counts[role] += 1
                    if rest is not None:
                        return (row, *rest)
            return None

        answer = solve(0, 0)
        if answer is not None:
            return answer
    return None
