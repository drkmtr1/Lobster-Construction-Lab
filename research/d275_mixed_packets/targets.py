"""Freeze ordered quota keys, canonical masks, and actual graph identities."""

from collections import Counter
from itertools import product

from research.d242_binary_interior_kernel.originals import identity, original
from research.d268_parity_skeleton import construct as exchange
from research.d275_mixed_packets.construct import HOSTS, cuts, legal_parity, packet, require

TYPES = {"OO-OO-EE-EE": (1, 1, 2, 2, 1, 1, 2, 2),
         "OO-EE-OE-OE": (1, 1, 1, 2, 1, 2, 2, 2),
         "OE-OE-OE-OE": (1, 2)*4,
         "EE-EE-OE-OE": (1, 2, 1, 2, 2, 2, 2, 2)}
TYPE_LOOKUP = {tuple(sorted(tuple(sorted(q[i:i+2])) for i in range(0, 8, 2))): name
               for name, q in TYPES.items()}
DENSE = (12, 12, 11, 11, 12, 12, 11, 11)


def entry(identifier, q, mark, group):
    profile = [[1], [1, 1], [1]*23, [1]]
    ports, ends = exchange.marked_ports(profile, 2, 0, ())
    require(ends == ("H10", "L14"), "exact final reserves")
    used = {}
    for h, demand in zip(HOSTS, q, strict=True):
        branch = ports[f"{h[0]}{int(h[1:])+4}"]
        _, side, index = branch.split(":")
        require(side == "2" and len({*used.values(), branch}) == len(used)+1, "distinct right actual packet roles")
        used[h] = branch
        profile[int(side)][int(index)] = demand
    n = sum(q)//2
    inputs, outputs = packet.palettes(n)
    boundaries = cuts(n, mark)
    return {"id": identifier, "class": group, "profile": profile, "quota": list(q),
            "mark": mark, "cuts": [c for c, _ in boundaries],
            "prefix_masks": [sorted(map(list, slots)) if slots is not None else None for _, slots in boundaries],
            "packet_ports": used,
            "spec": {"kind": "exchange", "mark": [2, 0]}, "n": n,
            "masks": [sorted(map(list, inputs)), sorted(map(list, outputs))],
            "graphs": [identity(original(p)) for p in (profile, profile[::-1])]}


def roster():
    cases = []
    census = Counter()
    for q in product((1, 2), repeat=8):
        group = TYPE_LOOKUP.get(tuple(sorted(tuple(sorted(q[i:i+2])) for i in range(0, 8, 2))))
        if group is None or not legal_parity(q):
            continue
        census[group] += 1
        key = "".join(map(str, q))
        cases.append(entry(key, q, None, group))
        for j, h in enumerate(HOSTS):
            grown = tuple(v+2*(i == j) for i, v in enumerate(q))
            cases.append(entry(f"{key}-{h}", grown, h, group))
    require(census == dict(zip(TYPES, (6, 8, 8, 4), strict=True)) and len(cases) == 234,
            "exact four-type census and 234-key slice")
    require(sum(not case["cuts"] for case in cases) == 96, "short-width mask dispositions")
    return {"schema": "lcl.d275.originals.v1", "cases": cases,
            "fixed": [entry("dense", DENSE, None, "dense")], "census": dict(census)}
