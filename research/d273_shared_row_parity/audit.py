"""Deterministic row and actual-original checks, with no allocation search."""

from collections import Counter, defaultdict

from lcl.verify import verify_certificate
from research.d242_binary_interior_kernel.originals import original
from research.d268_parity_skeleton import construct as exchange
from research.d271_parity_shells.controls import verify_ends
from research.d273_shared_row_parity import targets

require = targets.require


def audit_rows(rows, counts, width, charge):
    require(len(rows) == width and all(type(w) is int for _, w in rows)
            and sorted(w for _, w in rows) == list(range(width)), "exact raw output permutation")
    require(Counter(role for role, _ in rows) == counts, "exact raw host counts")
    for i, (role, w) in enumerate(rows):
        charge()
        require(targets.obeys(role, i, w, width), "raw host equation")


def audit_original(entry, rows, meter):
    width = entry["width"]
    audit_rows(rows, entry["donor_counts"], width, meter.charge)
    ports = entry["ports"]
    donor_roles = defaultdict(int)
    target_rows = list(rows)
    trace = []
    pins = {p["i"]: p for p in entry["pins"]}
    labels = exchange.skeleton(entry["profile"], ports, entry["ends"])
    base = exchange.height(entry["profile"]) + 3
    retained = Counter()
    for i, (role, w) in enumerate(rows):
        if i in pins:
            pin = pins[i]
            require((role, w) == (pin["source"], pin["w"]), "exact outgoing donor pin")
            require(targets.obeys(pin["target"], i, w, width), "exact receiving row")
            leaf = pin["leaf"]
            target_rows[i] = (pin["target"], w)
        else:
            leaf = targets.join(ports[role], retained[role])
            retained[role] += 1
        require(leaf not in labels, "one original identity per terminal")
        labels[leaf] = base + i
        trace.append((i, w, leaf, role, target_rows[i][0]))
        donor_roles[ports[role]] += 1
        meter.charge(4)
    require(all(retained[role] == q for role, q in entry["keep"].items()), "exact retained quotas")
    require(donor_roles == {ports[role]: q for role, q in entry["donor_counts"].items()},
            "exact actual donor host degrees")
    require(len(labels) <= 64, "fixed named order cap")

    target = original(entry["profile"])
    actual_parent = {v: u for u, v in target["edges"] if v.startswith("l:")}
    donor_parent = {v: u for u, v in entry["donor"]["edges"] if v.startswith("l:")}
    for i, w, leaf, source, destination in trace:
        require(donor_parent.get(leaf) == ports[source] and actual_parent.get(leaf) == ports[destination],
                "exact original versus donor named incidence")
        expect = base - 3 + w
        require(abs(labels[leaf]-labels[ports[source]]) == expect
                == abs(labels[leaf]-labels[ports[destination]]), "independent actual edge difference")
        meter.charge(5)
    audit_rows(target_rows, entry["counts"], width, meter.charge)
    meter.named += 1
    require(meter.named <= meter.limits["named_evaluations"], "fixed protected checker cap")
    donor_check = verify_certificate(entry["donor"], labels, expected_graph_digest=entry["donor_graph"])
    require(donor_check["valid"], "protected named donor")
    case = entry | {"spec": {"kind": "exchange"}}
    return {"frozen": entry, "trace": trace, "donor": donor_check,
            "labelings": verify_ends(case, labels, meter)}
