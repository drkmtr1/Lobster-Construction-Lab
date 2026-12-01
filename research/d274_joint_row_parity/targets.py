"""Specify actual donor and receiver names before reading any allocation rows."""

from collections import Counter
from hashlib import sha256

from research.d242_binary_interior_kernel.originals import canonical, identity, original
from research.d268_parity_skeleton import construct as exchange
from research.d273_shared_row_parity.targets import join, obeys, require


PROFILES = {
    "shell-B": [[3], [1, 1, 1, 1, 2, 1, 2, 2], [2, 1, 1, 1, 1, 1, 1, 2, 1], [2]],
    "C": [[2], [1, 2, 2, 2, 2, 1, 2, 1], [1, 2, 2, 2, 1, 2, 1, 2, 1], [2]],
}
# Each block binds recipient roles to raw input identities. The outputs are
# determined by the two source equations, then exchanged by the consumer.
BLOCKS = {
    "shell-B": (("L3", "L2", "L4", 16, 17),),
    "C": (("L3", "L2", "L4", 29, 30), ("L7", "L6", "L8", 15, 16),
          ("L6", "L1", "L11", 12, 17), ("L4", "L3", "L5", 27, 28),
          ("L8", "L7", "L9", 6, 7)),
}
SHARED = {
    "shell-B": (("L2", "H1", 12, 13), ("H1", "L8", 15, 10),
                ("L3", "H8", 9, 9), ("L9", "H4", 14, 8)),
    "C": (("L12", "H1", 19, 10),),
}


def output(role, i, width):
    k = int(role[1:])
    return i+3-k if role.startswith("L") else width-1-i-k


def selection(counts, width, blocks, shared):
    require(width % 2 and width == sum(counts.values()), "odd exact terminal width")
    moves = []
    for midpoint, first, second, i, j in blocks:
        require({midpoint, first, second} <= counts.keys(), "inactive midpoint or endpoint")
        require(type(i) is type(j) is int and i < j and first != second
                and midpoint[0] == first[0] == second[0], "same-type two-row block")
        a, b = output(midpoint, i, width), output(midpoint, j, width)
        require(obeys(first, i, b, width) and obeys(second, j, a, width), "exchanged output equation")
        moves.extend(((midpoint, first, i, a, b), (midpoint, second, j, b, a)))
    for donor, recipient, i, w in shared:
        require({donor, recipient} <= counts.keys() and donor[0] != recipient[0]
                and type(i) is type(w) is int and obeys(donor, i, w, width)
                and obeys(recipient, i, w, width), "exact shared row")
        moves.append((donor, recipient, i, w, w))
    require(all(0 <= i < width and 0 <= w < width for _, _, i, w, _ in moves), "selected row domain")
    require(len({i for _, _, i, _, _ in moves}) == len(moves), "selected input collision")
    require(len({w for _, _, _, w, _ in moves}) == len(moves), "selected output collision")
    owed = Counter(destination for _, destination, *_ in moves)
    sent = Counter(source for source, *_ in moves)
    keep = {role: q - owed[role] for role, q in counts.items()}
    require(min(keep.values()) >= 0, "incoming capacity")
    donor = {role: keep[role] + sent[role] for role in counts}
    require(sum(donor.values()) == width and all(q > 0 and q % 2 for q in donor.values()),
            "positive odd donor counts")
    return keep, donor, moves


def roster():
    entries = []
    for case, profile in PROFILES.items():
        ports, ends = exchange.marked_ports(profile, 2, 0, (1, 3, 4))
        require(ends == ("H6", "L10") and exchange.parity(profile, ports, ends) == 0,
                "fixed parity-admitted exchange")
        width = sum(map(sum, profile))
        counts = {role: exchange.quota(profile, name) for role, name in ports.items()}
        keep, donor_counts, moves = selection(counts, width, BLOCKS[case], SHARED[case])
        offset = Counter()
        pins = []
        for source, recipient, i, old, new in moves:
            leaf = join(ports[recipient], keep[recipient] + offset[recipient])
            offset[recipient] += 1
            pins.append({"source": source, "target": recipient, "i": i, "w": old, "new": new,
                         "leaf": leaf})
        target = original(profile)
        attached = {p["leaf"]: (ports[p["target"]], ports[p["source"]]) for p in pins}
        require(len(attached) == len(pins), "distinct selected terminal identities")
        donor_edges = []
        found = set()
        for v, w in target["edges"]:
            if w in attached:
                require(v == attached[w][0] and w not in found, "actual frozen original attachment")
                found.add(w)
                v = attached[w][1]
            donor_edges.append([v, w])
        require(found == attached.keys(), "all recipient names present")
        donor = {"vertices": target["vertices"], "edges": donor_edges}
        graph = {"vertices": sorted(donor["vertices"]),
                 "edges": sorted(sorted(edge) for edge in donor["edges"])}
        entries.append({"id": case, "profile": profile, "ports": ports, "ends": list(ends),
                        "graphs": [identity(target), identity(original(profile[::-1]))],
                        "donor": donor, "donor_graph": sha256(canonical(graph)).hexdigest(), "width": width,
                        "counts": counts, "keep": keep, "donor_counts": donor_counts, "pins": pins,
                        "blocks": [list(block) for block in BLOCKS[case]]})
    return {"schema": "lcl.d274.originals.v1", "entries": entries}
