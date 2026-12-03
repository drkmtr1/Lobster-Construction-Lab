"""Declared actual originals, their literal reversals and pre-label C sources."""
from collections import Counter

from research.d310_core_edge_split.cohort import graph
from research.d325_separator_ownership.cohort import adjacency, binding, bounds, build_profile, inspect_binding
from research.d320_direct_classes.cohort import need
from .model import references


PROFILES = {
    "W1": ((1, 1), (), (2,), ()),
    "W2": ((1,), (1, 0), (), (1,)),
    "W3": ((1,), (), (2,), (), (1,)),
    "W4": ((1, 1), (), (), (1, 1)),
}
ORDERS = {"W1": 11, "W2": 11, "W3": 12, "W4": 12}


def make_row(key, original, reversal, mapping, charge, sections=None):
    return dict(id=key, sections=sections, roots=references(adjacency(original), charge),
                **binding(original, reversal, mapping))


def roster(charge):
    rows = []
    for key, sections in PROFILES.items():
        original = build_profile(sections)
        reversal = build_profile(sections[::-1])
        mapping = {}
        for name in original["vertices"]:
            role, section, *suffix = name.split(":")
            mapping[name] = ":".join([role, str(len(sections)-1-int(section)), *suffix])
        rows.append(make_row(key, original, reversal, mapping, charge, [list(x) for x in sections]))
    return {"rows": rows}


def path_row(key, n, charge):
    names = [f"p{i}" for i in range(n)]
    p = graph(names, zip(names, names[1:]))
    return make_row(key, p, p, dict(zip(names, reversed(names), strict=True)), charge)


def inspect_roster(data, charge):
    need([row["id"] for row in data["rows"]] == list(PROFILES), "actual four-case roster order")
    result = {}
    for row in data["rows"]:
        key = row["id"]
        graph_ = row["original"]
        spine = [f"spine:{i}" for i in range(len(PROFILES[key]))]
        edges = {frozenset(edge) for edge in zip(spine, spine[1:])}
        for i, section in enumerate(PROFILES[key]):
            for j, quota in enumerate(section):
                if not quota:
                    edges.add(frozenset((spine[i], f"direct:{i}:{j}")))
                    continue
                center = f"center:{i}:{j}"
                edges.add(frozenset((spine[i], center)))
                edges.update(frozenset((center, f"terminal:{i}:{j}:{k}")) for k in range(quota))
        need(len(graph_["vertices"]) == ORDERS[key] and len(edges) == ORDERS[key] - 1
             and set(graph_["vertices"]) == set().union(*edges), "exact independent graph and incidence")
        for v, w in row["reverse_map"].items():
            vt = v.split(":")
            wt = w.split(":")
            need(vt[0] == wt[0] and vt[2:] == wt[2:]
                 and int(vt[1])+int(wt[1]) == len(spine)-1, "physical section reversal")
        inspect_binding(row, edges)
        adj = adjacency(graph_)
        need(set(row["roots"]) == {v for v in adj if len(adj[v]) > 1},
             "all actual nonleaf roots independently frozen")
        for root, branches in row["roots"].items():
            names = [v for branch in branches for v in branch["parents"]]
            need(Counter(names) == Counter(set(adj) - {root}), "actual rooted branch partition")
            need([branch["first"] for branch in branches] == list(adj[root]),
                 "every actual root incidence")
            for branch in branches:
                charge(240 + 12 * len(adj) ** 2)
                labels = branch["parents"]
                need(all(p in adj[v] for v, p in labels.items())
                     and [v for v, p in labels.items() if p == root] == [branch["first"]],
                     "literal rooted parents and branch start")
        result[key] = bounds(ORDERS[key])
    need(sum(x["full"] for x in result.values()) == 87_091_200 and
         sum(x["states"] for x in result.values()) == 236_738_422, "packet integer traversal bounds")
    return result
