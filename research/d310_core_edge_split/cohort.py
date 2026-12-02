"""Freeze literal originals, reversals and each actual edge contraction."""
from lcl.verify import verify_graph


def graph(vertices, edges):
    return {"vertices": list(vertices), "edges": [list(edge) for edge in edges]}


def identity(g):
    report = verify_graph(g)
    if not report["valid"]:
        raise ValueError(report)
    return report["graph_digest"]


def make_row(key, core, core_edges, quotas, spine):
    pools = {v: [f"leaf:{v}:{i}" for i in range(1, q + 1)]
             for v, q in zip(core, quotas, strict=True)}
    original = graph([*core, *(leaf for pool in pools.values() for leaf in pool)],
                     [*core_edges, *((v, x) for v in core for x in pools[v])])
    map_rev = {v: f"reverse:{len(original['vertices']) - 1 - i}"
               for i, v in enumerate(original["vertices"])}
    reverse = graph(reversed(list(map_rev.values())),
                    [(map_rev[v], map_rev[u]) for u, v in reversed(original["edges"])])
    streams = []
    for index, (u, v) in enumerate(core_edges, 1):
        w = f"merge:{index}"
        quotient_map = {x: w if x in (u, v) else x for x in original["vertices"]}
        remainder = [edge for edge in original["edges"] if set(edge) != {u, v}]
        quotient = graph(dict.fromkeys(quotient_map.values()),
                         [(quotient_map[a], quotient_map[b]) for a, b in remainder])
        streams.append({"id": f"{key}-e{index}", "hosts": [u, v], "w": w,
                        "map": quotient_map, "quotient": quotient,
                        "digest": identity(quotient),
                        "incidences": [edge for edge in remainder if u in edge or v in edge],
                        "merged_leaves": pools[u] + pools[v]})
    return {"id": key, "core": list(core), "core_edges": [list(e) for e in core_edges],
            "spine": list(spine), "quotas": list(quotas), "pools": pools,
            "original": original, "original_digest": identity(original),
            "reverse": reverse, "reverse_digest": identity(reverse),
            "reverse_map": map_rev, "streams": streams}


def roster():
    specs = (
        ("C1", ("p0", "a", "b", "c"), (("p0", "a"), ("p0", "b"), ("p0", "c")),
         ("p0",), ((0, 1, 1, 2), (1, 2, 1, 1))),
        ("C2", ("p0", "p1", "a", "b", "c", "d"),
         (("p0", "p1"), ("p0", "a"), ("p0", "b"), ("p1", "c"), ("p1", "d")),
         ("p0", "p1"), ((0, 0, 1, 1, 1, 1), (0, 1, 1, 2, 1, 1))),
        ("C3", ("p0", "p1", "p2", "a", "b", "c"),
         (("p0", "p1"), ("p1", "p2"), ("p0", "a"), ("p1", "b"), ("p2", "c")),
         ("p0", "p1", "p2"), ((0, 0, 0, 1, 1, 1), (1, 0, 2, 1, 2, 1))),
        ("C4", ("p0", "p1", "p2", "p3", "p4", "a", "b"),
         (("p0", "p1"), ("p1", "p2"), ("p2", "p3"), ("p3", "p4"), ("p1", "a"), ("p3", "b")),
         ("p0", "p1", "p2", "p3", "p4"), ((1, 0, 0, 0, 1, 1, 1), (1, 0, 1, 0, 2, 1, 2))),
    )
    return [make_row(f"{name}-{i}", core, edges, quotas, spine)
            for name, core, edges, spine, choices in specs
            for i, quotas in enumerate(choices, 1)]


def fixtures():
    short = make_row("Fshort", ("u", "v"), (("u", "v"),), (1, 1), ("u", "v"))
    path = make_row("Fpath", ("x1", "u", "v", "x2"),
                    (("x1", "u"), ("u", "v"), ("v", "x2")), (1, 0, 0, 1),
                    ("x1", "u", "v", "x2"))
    collision = make_row("Fcollision", ("b", "c", "u", "v"),
                         (("b", "c"), ("c", "u"), ("u", "v")), (1, 0, 0, 1),
                         ("b", "c", "u", "v"))
    zero = make_row("Fzero", ("u", "v", "z"), (("u", "v"), ("v", "z")),
                    (1, 0, 1), ("u", "v", "z"))
    return [short, path, collision, zero]
