"""Audit both allocations and their actual named edge differences."""

from collections import Counter

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import original
from research.d268_parity_skeleton import construct as exchange
from research.d271_parity_shells.controls import verify_ends
from research.d273_shared_row_parity.audit import audit_rows
from research.d273_shared_row_parity.targets import join, obeys, require


def validate_selected(entry, rows, charge):
    width = entry["width"]
    target = original(entry["profile"])
    parents = {v: u for u, v in target["edges"] if v.startswith("l:")}
    audit_rows(rows, entry["donor_counts"], width, charge)
    pins = {p["i"]: p for p in entry["pins"]}
    leaves = {p["leaf"] for p in entry["pins"]}
    require(len(pins) == len(leaves) == len(entry["pins"]), "duplicate selected identity or input")
    require(len(pins) == width-sum(entry["keep"].values()) and leaves <= parents.keys(),
            "missing selected terminal identity")
    require(all(parents[p["leaf"]] == entry["ports"][p["target"]] for p in pins.values()),
            "actual selected recipient parent")
    swapped = {i: j for _, _, _, left, right in entry["blocks"]
               for i, j in ((left, right), (right, left))}
    require(swapped.keys() <= pins.keys(), "missing two-row identity")
    require(all(rows[i] == (p["source"], p["w"]) for i, p in pins.items()),
            "exact selected source row")
    require(all(obeys(p["target"], i, p["new"], width)
                and p["new"] == rows[swapped.get(i, i)][1] for i, p in pins.items()),
            "exact exchanged or retained weight")
    return target, parents, pins


def audit_original(entry, rows, meter):
    target, original_parent, pins = validate_selected(entry, rows, meter.charge)
    ports, width = entry["ports"], entry["width"]
    donor_parent = {v: u for u, v in entry["donor"]["edges"] if v.startswith("l:")}
    labels = exchange.skeleton(entry["profile"], ports, entry["ends"])
    base = exchange.height(entry["profile"]) + 3
    require(len(target["vertices"]) <= 64, "named order reservation")
    seen = Counter()
    final_rows = []
    trace = []
    for i, (source, old) in enumerate(rows):
        if i in pins:
            pin = pins[i]
            leaf, destination, new = pin["leaf"], pin["target"], pin["new"]
        else:
            leaf = join(ports[source], seen[source])
            seen[source] += 1
            destination, new = source, old
        require(leaf not in labels, "one input per actual terminal identity")
        labels[leaf] = base+i
        require(donor_parent[leaf] == ports[source] and original_parent[leaf] == ports[destination],
                "exact donor and target named incidences")
        require(abs(labels[leaf]-labels[ports[source]]) == base-3+old
                and abs(labels[leaf]-labels[ports[destination]]) == base-3+new,
                "independently calculated actual donor and receiver edge weights")
        meter.charge(8)
        final_rows.append((destination, new))
        trace.append({"leaf": leaf, "i": i, "source": source, "w": old, "target": destination, "new": new})
    require(dict(seen) == {role: q for role, q in entry["keep"].items() if q}, "exact retained quotas")
    audit_rows(final_rows, entry["counts"], width, meter.charge)
    meter.named += 1
    require(meter.named <= meter.limits["named_evaluations"], "protected call ceiling")
    donor = verify_certificate(entry["donor"], labels, expected_graph_digest=entry["donor_graph"])
    require(donor["valid"], "protected named donor")
    return {"schema": "lcl.d274.certificate.v1", "frozen": entry, "trace": trace,
            "donor": donor, "labelings": verify_ends(entry | {"spec": {"kind": "exchange"}}, labels, meter)}
