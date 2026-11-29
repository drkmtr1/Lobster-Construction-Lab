"""Direct subset traversal and original endpoint audit, independent of R226."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json

from lcl.verify import verify_certificate, verify_graph


def named_original(profile):
    spine = [f"s:{i}" for i in range(len(profile))]
    roles = {v: {"kind": "spine", "section": i} for i, v in enumerate(spine)}
    edges = [list(edge) for edge in zip(spine, spine[1:])]
    for i, quotas in enumerate(profile):
        for j, q in enumerate(quotas):
            branch = f"b:{i}:{j}"
            roles[branch] = {"kind": "branch", "section": i, "branch": j}
            edges.append([spine[i], branch])
            for t in range(q):
                leaf = f"l:{i}:{j}:{t}"
                roles[leaf] = {"kind": "leaf", "section": i, "branch": j, "leaf": t}
                edges.append([branch, leaf])
    return {"vertices": list(roles), "edges": edges, "profile": profile, "spine": spine, "roles": roles}


def reconstruct(profile):
    if len(profile) != 4 or any(type(q) is not int or q < 1 or q % 2 == 0
                                for section in profile for q in section):
        raise ValueError("invalid D237 profile")
    original = named_original(profile)
    spine = ["A", "B"]
    genuine = {"A": ["s:0", "s:1"], "B": ["s:2", "s:3"]}
    extra = {}
    vertices, edges, unit = spine.copy(), [spine.copy()], [[], []]
    for v, role in original["roles"].items():
        if role["kind"] != "branch":
            continue
        i, j = role["section"], role["branch"]
        side = int(i >= 2)
        quota = profile[i][j]
        prefix = f"l:{i}:{j}:"
        genuine[v] = [v, prefix + "0"]
        vertices.append(v)
        edges.append([spine[side], v])
        if quota == 1:
            unit[side].append(v)
        for t in range((quota - 1) // 2):
            e = f"e:{i}:{j}:{t}"
            extra[e] = {"parent": v, "terminals": [prefix + str(2*t + 1), prefix + str(2*t + 2)]}
            vertices.append(e)
            edges.append([v, e])
    return {"schema": "lcl.d238.original.v1", "original": original,
            "reversal": named_original(profile[::-1]), "genuine": genuine, "extra": extra, "unit": unit,
            "auxiliary": {"vertices": vertices, "edges": edges, "spine": spine}}


def direct_search(frozen, charge):
    target = reconstruct(frozen["original"]["profile"])
    if target != frozen:
        raise ValueError("independent incidence reconstruction disagrees")
    auxiliary = target["auxiliary"]
    alphabet = set(range(len(auxiliary["vertices"])))
    m = len(target["original"]["edges"])
    left_parent, right_parent = "b:0:0", "b:3:0"
    left_extras = [e for e, pair in target["extra"].items() if pair["parent"] == left_parent]
    right_extras = [e for e, pair in target["extra"].items() if pair["parent"] == right_parent]
    left_unit, right_unit = target["unit"]
    hubs = auxiliary["spine"]
    core_names = set(auxiliary["vertices"]) - set(left_unit + right_unit)
    core_edges = [(u, v) for u, v in auxiliary["edges"] if u in core_names and v in core_names]
    full_weights = set(range(1, len(auxiliary["vertices"])))
    for a in sorted(alphabet):
        for b in sorted(alphabet - {a}):
            charge("independent", "parent")
            available = alphabet - {a, b}
            for left in combinations(sorted(available), 2):
                charge("independent", "left_subset")
                for right in combinations(sorted(available - set(left)), 2):
                    charge("independent", "extra_subset")
                    additions = left + right
                    sums = (a + left[0], a + left[1], b + right[0], b + right[1])
                    images = Counter(s // 2 if s % 2 == 0 else (m - s) // 2 for s in sums)
                    if images != Counter(additions):
                        continue
                    if len({abs(left[0] - a), abs(left[1] - a),
                            abs(right[0] - b), abs(right[1] - b)}) != 4:
                        continue
                    core = {left_parent: a, right_parent: b}
                    core.update(zip(left_extras + right_extras, additions))
                    unassigned = available - set(additions)
                    for x in sorted(unassigned):
                        for y in sorted(unassigned - {x}):
                            charge("independent", "hub")
                            fixed = core | {hubs[0]: x, hubs[1]: y}
                            used = {abs(fixed[u] - fixed[v]) for u, v in core_edges}
                            if len(used) != len(core_edges):
                                continue
                            leaves = unassigned - {x, y}
                            need = full_weights - used
                            for chosen in combinations(sorted(leaves), len(left_unit)):
                                charge("independent", "side_subset")
                                other = sorted(leaves - set(chosen))
                                weights = {abs(v - x) for v in chosen} | {abs(v - y) for v in other}
                                if weights == need:
                                    return fixed | dict(zip(left_unit, chosen)) | dict(zip(right_unit, other))
    return None


def endpoints(graph, labels):
    return [(u, v, abs(labels[u] - labels[v])) for u, v in graph["edges"]]


def indices_valid(graph, labels):
    return (isinstance(labels, dict) and set(labels) == set(graph["vertices"])
            and all(type(x) is int for x in labels.values())
            and set(labels.values()) == set(range(len(graph["vertices"]))))


def label_digest(graph, labels):
    body = {"labels": sorted(labels.items()), "edges": sorted(sorted(edge) for edge in graph["edges"])}
    return sha256(json.dumps(body, separators=(",", ":")).encode("ascii")).hexdigest()


def original_digest(graph):
    body = {"vertices": sorted(graph["vertices"]),
            "edges": sorted(sorted(edge) for edge in graph["edges"])}
    body.update({key: graph[key] for key in ("profile", "spine", "roles")})
    return sha256(json.dumps(body, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False).encode("utf-8")).hexdigest()


def reverse_name(name):
    kind, section, *rest = name.split(":")
    return ":".join([kind, str(3 - int(section)), *rest])


def audit_original(original, labels, expect_graceful):
    if not indices_valid(original, labels):
        raise ValueError("invalid actual original labels")
    base_identity = verify_graph(original)
    identity = original_digest(original)
    if not base_identity["valid"] or base_identity["graph_digest"] != identity:
        raise ValueError("protected checker rejected original topology")
    certificate = verify_certificate(original, labels, expected_graph_digest=identity)
    rows = endpoints(original, labels)
    graceful = sorted(w for _, _, w in rows) == list(range(1, len(rows) + 1))
    if graceful != expect_graceful or certificate["valid"] != expect_graceful:
        raise ValueError("actual original spectrum or protected checker differs from expectation")
    return {"labels": labels, "endpoints": rows, "graph_digest": base_identity["graph_digest"],
            "graph_and_label_digest": label_digest(original, labels), "protected_checker": certificate}


def audit_pair(target, g, expect_closed=True):
    rebuilt = reconstruct(target["original"]["profile"])
    if rebuilt != target:
        raise ValueError("original and auxiliary name map disagrees")
    aux, original = rebuilt["auxiliary"], rebuilt["original"]
    if not indices_valid(aux, g):
        raise ValueError("invalid auxiliary index permutation")
    aux_rows = endpoints(aux, g)
    n, m = len(aux_rows), len(original["edges"])
    if sorted(w for _, _, w in aux_rows) != list(range(1, n + 1)) or m != 2*n + 1:
        raise ValueError("invalid auxiliary spectrum or order")
    labels = {}
    # Genuine pair signs are propagated along actual retained original edges.
    match = {frozenset(pair) for pair in rebuilt["genuine"].values()}
    pair_indices = {v: g[key] for key, pair in rebuilt["genuine"].items() for v in pair}
    parity = {"s:0": 0}
    pending = ["s:0"]
    while pending:
        u = pending.pop()
        for u0, v0 in original["edges"]:
            v = v0 if u == u0 else u0 if u == v0 else None
            if v not in pair_indices:
                continue
            want = parity[u] ^ int(frozenset((u, v)) in match)
            if v not in parity:
                parity[v] = want
                pending.append(v)
            elif parity[v] != want:
                raise ValueError("inconsistent genuine parity graph")
    if set(parity) != set(pair_indices):
        raise ValueError("genuine parity propagation incomplete")
    for v, a in pair_indices.items():
        labels[v] = m - 2*a if parity[v] else 2*a
    restored = []
    for e, data in rebuilt["extra"].items():
        u, v = data["terminals"]
        a = g[e]
        labels[u], labels[v] = 2*a, m - 2*a
        parent = data["parent"]
        incident = [abs(labels[parent] - labels[w]) for w in (u, v)]
        odd = [w for w in incident if w % 2]
        if len(odd) != 1 or len(incident) != 2:
            raise ValueError("sibling lift parity failure")
        restored.extend(odd)
    if any(sum(labels[v] for v in pair) != m for pair in rebuilt["genuine"].values()):
        raise ValueError("genuine complementary labels disagree")
    actual = endpoints(original, labels)
    if sorted(w for _, _, w in actual if w % 2 == 0) != list(range(2, m, 2)):
        raise ValueError("actual even inventory disagrees")
    genuine_odd = Counter(w for u, v, w in actual if frozenset((u, v)) in match)
    missing = Counter(range(1, m + 1, 2)) - genuine_odd
    if (len(genuine_odd) != len(match)
            or genuine_odd + Counter(restored) != Counter(w for _, _, w in actual if w % 2)):
        raise ValueError("actual odd partition disagrees")
    if (Counter(restored) == missing) != expect_closed:
        raise ValueError("actual odd inventory did not have the expected closure")
    reversal = rebuilt["reversal"]
    reversed_labels = {reverse_name(v): label for v, label in labels.items()}
    if {frozenset(map(reverse_name, edge)) for edge in original["edges"]} != {
            frozenset(edge) for edge in reversal["edges"]}:
        raise ValueError("physical reversal edge map disagrees")
    return {"auxiliary_labels": g, "auxiliary_endpoints": aux_rows,
            "missing_odd_after_matching": sorted(missing.elements()), "restored_odd": sorted(restored),
            "original": audit_original(original, labels, expect_closed),
            "reversal": audit_original(reversal, reversed_labels, expect_closed)}
