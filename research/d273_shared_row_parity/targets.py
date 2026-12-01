"""The two independently specified named originals and outgoing donor pins."""

from collections import Counter
from hashlib import sha256

from research.d242_binary_interior_kernel.originals import canonical, identity, original
from research.d268_parity_skeleton import construct as exchange

PROFILES = {
    "A": [[2], [1] * 8, [1] * 9, [2]],
    "B": [[2], [1, 1, 1, 1, 2, 1, 1, 2], [2, 1, 1, 1, 1, 1, 1, 2, 1], [2]],
}
PINS = {
    "A": (("L2", "H1", 9, 10), ("H1", "L8", 12, 7)),
    "B": (("L2", "H1", 11, 12), ("H1", "L8", 14, 9),
          ("L3", "H8", 8, 8), ("L9", "H4", 13, 7)),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def join(host, index):
    return f"l:{host[2:]}:{index}"


def obeys(role, i, w, width):
    shift = int(role[1:])
    return w-i == 3-shift if role[0] == "L" else i+w == width-1-shift


def freeze_transfer(quotas, ports, pins, width):
    """Allocate names from the target before inspecting any donor labels."""
    require(width % 2 == 1 and sum(quotas.values()) == width, "odd width")
    require(all(type(q) is int and q > 0 for q in quotas.values()), "positive target quotas")
    require(set(ports) == set(quotas) and len(set(ports.values())) == len(ports), "role/name bijection")
    require(len({i for _, _, i, _ in pins}) == len(pins), "shared input collision")
    require(len({w for _, _, _, w in pins}) == len(pins), "shared output collision")
    for donor, recipient, i, w in pins:
        require(donor in quotas and recipient in quotas and donor[0] != recipient[0]
                and type(i) is int and type(w) is int and 0 <= i < width and 0 <= w < width
                and obeys(donor, i, w, width) and obeys(recipient, i, w, width),
                "exact shared row")
    arrivals = Counter(recipient for _, recipient, *_ in pins)
    departures = Counter(donor for donor, *_ in pins)
    keep = {role: q-arrivals[role] for role, q in quotas.items()}
    require(min(keep.values()) >= 0, "incoming capacity")
    donor_counts = {role: q+departures[role] for role, q in keep.items()}
    require(all(q > 0 and q % 2 for q in donor_counts.values()), "positive odd donor counts")
    assigned = Counter()
    names = []
    for donor, recipient, i, w in pins:
        leaf = join(ports[recipient], keep[recipient]+assigned[recipient])
        names.append({"source": donor, "target": recipient, "i": i, "w": w, "leaf": leaf})
        assigned[recipient] += 1
    return keep, donor_counts, names


def roster():
    entries = []
    for case, profile in PROFILES.items():
        ports, ends = exchange.marked_ports(profile, 2, 0, (1, 3, 4))
        require(ends == ("H6", "L10") and exchange.parity(profile, ports, ends) == 0,
                "specified parity-admitted skeleton")
        width = sum(map(sum, profile))
        quotas = {role: exchange.quota(profile, name) for role, name in ports.items()}
        keep, donor_counts, pins = freeze_transfer(quotas, ports, PINS[case], width)
        original_graph = original(profile)
        attached = {p["leaf"]: (ports[p["target"]], ports[p["source"]]) for p in pins}
        donor_edges = []
        found = set()
        for v, w in original_graph["edges"]:
            if w in attached:
                require(v == attached[w][0] and w not in found, "actual frozen original attachment")
                found.add(w)
                v = attached[w][1]
            donor_edges.append([v, w])
        require(found == set(attached), "every moved original name present")
        donor = {"vertices": original_graph["vertices"], "edges": donor_edges}
        donor_identity = {"vertices": sorted(donor["vertices"]),
                          "edges": sorted(sorted(edge) for edge in donor["edges"])}
        entries.append({"id": case, "profile": profile, "ports": ports, "ends": list(ends),
                        "graphs": [identity(original_graph), identity(original(profile[::-1]))],
                        "donor": donor, "donor_graph": sha256(canonical(donor_identity)).hexdigest(), "width": width,
                        "counts": quotas, "keep": keep, "donor_counts": donor_counts, "pins": pins})
    return {"schema": "lcl.d273.originals.v1", "entries": entries}
