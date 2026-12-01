"""Exact dense shells and the registered short-width mark predicate."""

from research.d267_even_packets import construct as packet

HOSTS = packet.HOSTS
require = packet.require


def legal_parity(q):
    return (len(q) == 8 and all(type(v) is int and v > 0 for v in q)
            and sum(q) % 2 == sum(q[1::2]) % 2
            == sum((i//2-2)*v for i, v in enumerate(q)) % 2 == 0)


def prior_mask(n, s, c, outputs):
    require(3 <= c <= n-4, "short width has no uniform cut")
    before = {p for p in outputs if p[1] < c}
    occupied, vacant = ("L", "U") if s >= 0 else ("U", "L")
    pending = {(vacant, y) for y in range(c-abs(s), c)}
    scheduled = {(occupied, y) for y in range(c, c+abs(s))}
    if pending <= before and scheduled <= outputs:
        return (before - pending) | scheduled
    return None


def cuts(n, host):
    if host is None:
        return ((None, None),)
    s = 3-int(host[1:])
    _, outputs = packet.palettes(n)
    feasible = [(c, prior_mask(n, s, c, outputs)) for c in range(3, n-3)]
    return tuple((c, exact) for c, exact in feasible if exact is not None)


def emitter(r, normalized):
    return tuple((host, tag, x, y + (-r if tag[1] == "L" else r))
                 for host, tag, x, y in normalized)


def rotations():
    blocks = []
    for r in (-1, 0):
        blocks.append((r, emitter(r, (
            (f"L{r+2}", "LL", 0, 1), (f"L{r+4}", "LL", 1, 0),
            (f"L{r+3}", "UU", 0, 0), (f"L{r+3}", "UU", 1, 1)))))
    for d in (-2, -1, 0):
        k = d+3
        blocks.append((d, emitter(d, (
            (f"H{k}", "LU", 0, 0), (f"L{k+1}", "UU", 0, 1),
            (f"H{k+1}", "UL", 1, 0), (f"L{k}", "LL", 1, 1)))))
    return tuple(blocks)


BOTH_LOW = (-1, emitter(-1, (
    ("L1", "LL", 0, 1), ("L1", "LL", 1, 2), ("L4", "LL", 2, 0),
    ("L3", "UU", 0, 1), ("L1", "UU", 1, 0), ("L2", "UU", 2, 2))))


def bridge():
    # A two-column excursion from zero down to S_-1, then a nested
    # excursion from zero via S_1 to S_2 and back.
    down = packet.excursion("L4", "H3", descending=True)
    near = packet.excursion("L2", "H3")
    far = packet.excursion("L1", "H2")
    nested = tuple((h, tag, x+1, y+1) for h, tag, x, y in far)
    near = tuple((h, tag, x+2*(x == 1), y+2*(x == 1)) for h, tag, x, y in near)
    up = near[:1] + near[2:3] + nested + near[1:2] + near[3:]
    return down + tuple((h, tag, x+2, y+2) for h, tag, x, y in up)


def parity_vector(rows):
    return sum(1 << j for j, h in enumerate(HOSTS)
               if sum(h == row[0] for row in rows) % 2)


def correction(q):
    mask = sum((v % 2) << i for i, v in enumerate(q))
    basis = rotations()
    combinations = {0: ()}
    for item in basis:
        delta = parity_vector(item[1])
        combinations |= {score ^ delta: (*selection, item) for score, selection in combinations.items()}
    require(len(combinations) == 32 and mask in combinations, "full canonical binary basis")
    selected = combinations[mask]
    if basis[0] in selected and basis[1] in selected:
        return (BOTH_LOW, *selected[2:])
    return selected


def dense(q, charge):
    require(legal_parity(q), "canonical parity")
    rows = packet.corner(charge)
    cut = packet.marks(rows, charge)[0]
    rows = packet.splice(rows, cut, bridge(), charge)
    require(set(packet.marks(rows, charge)) == {-1, 0, 1, 2}, "complete bridge marks")
    for r, block in correction(q):
        rows = packet.splice(rows, packet.marks(rows, charge)[-r], block, charge)
    base = packet.quotas(rows)
    for h, target, old in zip(HOSTS, q, base, strict=True):
        increment = target-old
        require(increment >= 0 and increment % 2 == 0, "exact per-role dense cost vector")
        for _ in range(increment//2):
            rows = packet.splice(rows, packet.marks(rows, charge)[3-int(h[1:])], packet.loop(h), charge)
    packet.check(rows, charge, q)
    return rows, base
