"""Literal graph-only roster, naming and each frozen augmentation."""
from collections import Counter
from math import factorial

from research.d310_core_edge_split.cohort import graph, identity
from research.d320_direct_classes.cohort import need, verify_named


PROFILES = {
    "G1": ((1, 1), (), (1, 1), ()),
    "G2": ((1, 2, 0), (), (1,)),
    "G3": ((1,), (1, 1), (), (1,)),
    "G4": ((2,), (0, 1), (1,)),
}
ORDERS = {"G1": 12, "G2": 11, "G3": 12, "G4": 11}


def build_profile(sections):
    spine = [f"spine:{i}" for i in range(len(sections))]
    names = list(spine)
    edges = list(zip(spine, spine[1:]))
    for i, section in enumerate(sections):
        for j, quota in enumerate(section):
            if quota == 0:
                name = f"direct:{i}:{j}"
                names.append(name)
                edges.append((spine[i], name))
                continue
            name = f"center:{i}:{j}"
            leaves = [f"terminal:{i}:{j}:{k}" for k in range(quota)]
            names.extend([name, *leaves])
            edges.append((spine[i], name))
            edges.extend((name, leaf) for leaf in leaves)
    return graph(names, edges)


def binding(original, reverse, mapping):
    return dict(original=original, reverse=reverse, reverse_map=mapping,
                original_digest=identity(original), reverse_digest=identity(reverse))


def named_record(key, original, reverse, mapping, sections=None):
    adj = adjacency(original)
    hosts = {}
    for host in original["vertices"]:
        leaves = [name for name in adj[host] if len(adj[name]) == 1]
        if not leaves:
            continue
        new = "augmentation:" + host
        renamed = "augmentation:" + mapping[host]
        aug = graph([*original["vertices"], new], [*original["edges"], (host, new)])
        rev = graph([*reverse["vertices"], renamed],
                    [*reverse["edges"], (mapping[host], renamed)])
        hosts[host] = dict(leaves=leaves, fresh=new,
                           **binding(aug, rev, mapping | {new: renamed}))
    return dict(id=key, sections=sections, hosts=hosts,
                **binding(original, reverse, mapping))


def roster():
    rows = []
    for key, sections in PROFILES.items():
        original = build_profile(sections)
        reverse = build_profile(sections[::-1])
        mapping = {}
        for name in original["vertices"]:
            kind, section, *suffix = name.split(":")
            mapping[name] = ":".join([kind, str(len(sections)-1-int(section)), *suffix])
        rows.append(named_record(key, original, reverse, mapping,
                                 [list(section) for section in sections]))
    return {"rows": rows}


def path_record(key, order):
    names = [f"p{i}" for i in range(order)]
    original = graph(names, zip(names, names[1:]))
    mapping = dict(zip(names, names[::-1], strict=True))
    return named_record(key, original, original, mapping)


def adjacency(data):
    result = {name: [] for name in data["vertices"]}
    for u, v in data["edges"]:
        result[u].append(v)
        result[v].append(u)
    return {name: tuple(sorted(neighbors)) for name,neighbors in result.items()}


def bounds(order):
    values = order-2
    return {"anchors": order-1, "full": (order-1)*factorial(values),
            "states": (order-1)*sum(factorial(values)//factorial(values-j)
                                   for j in range(values+1))}


def inspect_roster(data, charge):
    # Independent naming and actual adjacency checks against the declared profile.
    need([row["id"] for row in data["rows"]] == list(PROFILES), "registered four-case order")
    for row in data["rows"]:
        key = row["id"]
        original = row["original"]
        sections = row["sections"]
        m = ORDERS[key]-1
        charge(1200*m*m)
        spine = [f"spine:{i}" for i in range(len(sections))]
        expected = {frozenset((left,right)) for left,right in zip(spine,spine[1:])}
        for pos, quotas in enumerate(PROFILES[key]):
            for slot, count in enumerate(quotas):
                branch = f"{pos}:{slot}"
                if count:
                    host = "center:" + branch
                    expected.add(frozenset((spine[pos],host)))
                    expected.update(frozenset((host,f"terminal:{branch}:{i}")) for i in range(count))
                else:
                    expected.add(frozenset((spine[pos],"direct:"+branch)))
        names = set().union(*expected)
        need(sections == [list(x) for x in PROFILES[key]]
             and len(names) == m+1 and len(expected) == m
             and set(original["vertices"]) == names
             and len(original["vertices"]) == m+1
             and set(map(frozenset,original["edges"])) == expected
             and len(original["edges"]) == m, "literal declared spine and branch incidence")
        inspect_binding(row, expected)
        adj = adjacency(original)
        all_hosts = {name:[leaf for leaf in neighbors if len(adj[leaf])==1]
                     for name,neighbors in adj.items()}
        need(set(row["hosts"]) == {name for name in all_hosts if all_hosts[name]},
             "every actual pendant host exactly once")
        for host, record in row["hosts"].items():
            fresh = record["fresh"]
            need(record["leaves"] == all_hosts[host] and fresh not in names,
                 "all literal pendant choices and one fresh named leaf")
            need(len(record["original"]["vertices"]) == m+2
                 and record["reverse_map"] == row["reverse_map"] |
                     {fresh:"augmentation:"+row["reverse_map"][host]},
                 "independently frozen actual augmentation and reversal")
            inspect_binding(record, expected | {frozenset((host,fresh))})
    exact = {r["id"]: bounds(len(r["original"]["vertices"])) for r in data["rows"]}
    need(sum(v["full"] for v in exact.values()) == 87_091_200
         and sum(v["states"] for v in exact.values()) == 236_738_422,
         "exact maximum-edge traversal bounds")
    return exact


def inspect_binding(data, expected):
    original, reverse, mapping = (data[k] for k in ("original","reverse","reverse_map"))
    need(set(original["vertices"]) == set(mapping)
         and len(original["vertices"]) == len(mapping)
         and len(reverse["vertices"]) == len(mapping)
         and set(reverse["vertices"]) == set(mapping.values())
         and set(map(frozenset,original["edges"])) == expected
         and len(original["edges"]) == len(reverse["edges"]) == len(expected)
         and {frozenset(mapping[n] for n in edge) for edge in expected}
             == set(map(frozenset,reverse["edges"]))
         and identity(original) == data["original_digest"]
         and identity(reverse) == data["reverse_digest"], "literal graph/reversal binding")

