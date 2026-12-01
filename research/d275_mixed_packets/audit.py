"""Reconstruct from the retained original and audit both raw vacancies and endpoints."""

from collections import Counter

from research.d242_binary_interior_kernel.originals import original
from research.d253_size_six_cap import named
from research.d267_even_packets.audit import packet as independent_raw
from research.d268_parity_skeleton import construct as exchange
from research.d271_parity_shells.controls import verify_ends
from research.d275_mixed_packets.construct import HOSTS, packet, require


def designation(old, replacements, rows, width):
    reserved = {(role, 0) for role in ("L7", "L8")}
    require({(h, j) for h, _, _, j in replacements} == reserved and len(replacements) == 2,
            "actual inherited replacement identity")
    ordinary = {(named.shift(h, 4), i+width, w+width-4, j) for h, i, w, j in old
                if (h, j) not in {("L3", 0), ("L4", 0)}}
    require(ordinary <= set(rows) and set(replacements) <= set(rows), "exact indices on every ordinary and reserved carry")


def certificate(entry, operand, meter):
    profile = entry["profile"]
    charge = meter.charge
    n = entry["n"]
    require(len(operand) == 2*n, "exact retained row count")
    expected = dict(zip(HOSTS, entry["quota"], strict=True))
    marks = packet.marks(operand, charge)
    if entry["mark"]:
        s = 3-int(entry["mark"][1:])
        require(s in marks and marks[s] in entry["cuts"], "frozen genuine growth mark")
    incoming = exchange.source(6, (2, 0), 1, charge)
    independent_raw(operand, n, expected, marks, charge, len(incoming))
    # The independent raw audit has no dependency on the solver's row table.
    new, replacements = packet.attach(incoming, operand, charge, mixed=True)
    designation(incoming, replacements, new, n)
    final, cap = exchange.terminal_cap(new, 4, charge)
    ports, reserves = exchange.marked_ports(profile, 2, 0, ())
    require({r: ports[named.shift(r, 4)] for r in HOSTS} == entry["packet_ports"],
            "frozen actual right packet roles")
    require(Counter(h for h, *_ in final) == {r: exchange.quota(profile, v) for r, v in ports.items()},
            "literal original host multiplicities")
    graph = original(profile)
    require(len(graph["vertices"]) <= (256 if entry["class"] == "dense" else 72),
            "declared exact original order")
    labels = exchange.skeleton(profile, ports, reserves)
    parents = {b: a for a, b in graph["edges"] if b.startswith("l:")}
    for h, i, w, j in final:
        parent = ports[h]
        leaf = f"l:{parent[2:]}:{j}"
        require(leaf not in labels and parents.get(leaf) == parent, "actual frozen terminal parent and index")
        label = 17+i
        require(abs(label-labels[parent]) == 14+w, "actual original terminal difference")
        labels[leaf] = label
        charge()
    return {"id": entry["id"], "reflected": operand, "marks": marks, "return_replacements": replacements,
            "cap_replacements": cap, "incoming": incoming, "returned": new, "final": final,
            "labelings": verify_ends(entry, labels, meter)}
