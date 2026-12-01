"""Exact physical census and canonical joint-mark mask registration."""

from collections import Counter, defaultdict
from itertools import product

from research.d275_mixed_packets import targets
from research.d275_mixed_packets.construct import HOSTS, legal_parity, packet, require

KINDS = tuple(targets.TYPES)
WANTED = dict(zip(KINDS, (35, 89, 34, 59), strict=True))
FIXTURE = (1,4,4,1,1,4,4,1)
LIFT_FIXTURE = (1,4,4,1,3,6,4,1)


def physical(q):
    return ",".join(sorted("".join(map(str, sorted(q[j:j+2]))) for j in range(0, 8, 2)))


def parity_word(q):
    return tuple(2-v%2 for v in q)


def group(q):
    base = parity_word(q)
    return targets.TYPE_LOOKUP.get(tuple(sorted(tuple(sorted(base[j:j+2])) for j in range(0, 8, 2))))


def required(q):
    return tuple(sorted({2-j//2 for j, v in enumerate(q) if v > 2}))


def placements():
    by_type = defaultdict(list)
    for b in product((1, 2), repeat=8):
        if group(b) is None or not legal_parity(b):
            continue
        for mask in range(255):
            q = tuple(v+2*((mask>>j)&1) for j, v in enumerate(b))
            by_type[physical(q)].append(q)
    require(sum(map(len, by_type.values())) == 6630
            and Counter(group(v[0]) for v in by_type.values()) == WANTED, "exact physical census")
    require(Counter(group(v[0]) for v in by_type.values()
                    if sum(any(c in p for c in "34") for p in physical(v[0]).split(",")) <= 1)
            == dict(zip(KINDS, (5, 8, 4, 6), strict=True)), "exact one-distinguished-pair census")
    return dict(sorted(by_type.items()))


def mask_table(n):
    inputs, outputs = packet.palettes(n)
    result = {}
    for s in (-1, 0, 1, 2):
        result[s] = {}
        for c in range(3, n-3-max(s, 0)):
            past = frozenset((b, y) for b, y in outputs if y < c+(s if b == "L" else -s))
            require(len(past) == sum(x<c for _, x in inputs), "exact mask balance")
            result[s][c] = past
    return result


def true_marks(rows, charge):
    table = mask_table(len(rows)//2)
    result = {}
    for s, candidates in table.items():
        for c, wanted in candidates.items():
            charge(len(rows))
            if {(tag[1], y) for _, tag, x, y in rows if x < c} == wanted:
                result.setdefault(s, []).append(c)
    return result


def encode(q):
    return "".join(map(str, q))


def freeze(charge):
    physical_types = placements()
    by_type = {}
    entries = {}
    for key, qs in physical_types.items():
        by_type[key] = [encode(q) for q in qs]
        for q in qs:
            token = encode(q)
            entry = targets.entry(token, q, None, group(q))
            entries[token] = {"digests":entry["graphs"], "required":list(required(q))}
            charge(2)
    masks = {}
    for n in range(6,15):
        ins, outs = packet.palettes(n)
        masks[str(n)] = [sorted(map(list, ins)), sorted(map(list, outs)),
                         {str(s): {str(c): sorted(map(list, p)) for c, p in at.items()}
                          for s, at in mask_table(n).items()}]
    fixtures = {name:targets.entry(name,q,None,"dense") for name,q in
                (("joint-fixed",FIXTURE),("lift-fixed",LIFT_FIXTURE))}
    return {"schema": "lcl.d276.originals.v1", "physical": by_type, "graphs": entries,
            "masks": masks, "fixtures":fixtures}


def entry(q, original_registry):
    token = encode(q)
    value = targets.entry(token, q, None, group(q))
    require(original_registry["graphs"][token] == {"digests":value["graphs"],"required":list(required(q))},
            "frozen named original, reversal and required marks")
    require(value["masks"] == original_registry["masks"][str(value["n"])][:2], "frozen exact two palettes")
    return value
