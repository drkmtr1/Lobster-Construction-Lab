"""Literal D305 original graphs and disjoint fixed inputs."""

from research.d293_compact_spectrum.model import graph_row, need


ROSTER = (
    ("J", ("x", "a", "b", "c", "d"), (("x", "a"), ("x", "b"), ("x", "c"), ("x", "d")),
     ("a", "x", "b"), "a", (0, 2, 2, 2, 2), 96),
    ("K", ("x", "y", "a", "b", "c", "d"),
     (("x", "a"), ("x", "b"), ("x", "c"), ("x", "y"), ("y", "d")),
     ("d", "y", "x", "a"), "d", (0, 0, 1, 2, 1, 2), 113),
    ("L", ("x", "y", "a0", "a1", "a2", "b0", "b1", "b2"),
     (("x", "y"), ("x", "a0"), ("x", "a1"), ("x", "a2"),
      ("y", "b0"), ("y", "b1"), ("y", "b2")),
     ("a0", "x", "y", "b0"), "a0", (0, 0, 1, 2, 1, 2, 1, 2), 144),
    ("M", ("v0", "v1", "v2", "v3", "v4", "a0", "a1", "b0", "b1"),
     (("v0", "v1"), ("v1", "v2"), ("v2", "v3"), ("v3", "v4"),
      ("v1", "a0"), ("v1", "a1"), ("v3", "b0"), ("v3", "b1")),
     ("v0", "v1", "v2", "v3", "v4"), "v0", (2, 0, 0, 0, 1, 2, 1, 2, 1), 161),
)


def literal(key, names, edges, spine, root, quotas, B, charge):
    s, m = len(edges), len(edges) + sum(quotas)
    charge(1 + 10 * (m + 1))
    pools = {u: [f"leaf:{u}:{j}" for j in range(1, q + 1)]
             for u, q in zip(names, quotas, strict=True)}
    vertices = [*names, *(leaf for u in names for leaf in pools[u])]
    actual = [list(e) for e in edges] + [[u, leaf] for u in names for leaf in pools[u]]
    row = graph_row(key, dict(vertices=vertices, edges=actual), spine)
    need(row["order"] == m + 1 and row["core"] == list(names) and row["core_edges"] == actual[:s],
         "literal original and actual retained core")
    return dict(key=key, core=list(names), edges=actual[:s], spine=list(spine), root=root,
                B=B, seam=4 * B, goals=[dict(row=row, quota=list(quotas), pools=pools)])


def freeze(charge):
    rows = []
    for key, names, edges, spine, root, minimum, expected_m in ROSTER:
        s = len(edges)
        m = 16 * (s + 2) + (s + sum(minimum)) % 2
        q = [m - s - (sum(minimum) - minimum[i]) if u == root else minimum[i]
             for i, u in enumerate(names)]
        need(m == expected_m and q[names.index(root)] >= minimum[names.index(root)], "registered size and root")
        rows.append(literal(key, names, edges, spine, root, q, s + 2, charge) | {"minimum": list(minimum)})
    return rows


def fixed_rows(charge):
    names, edges, spine = ("r", "p", "a", "b"), (("r", "p"), ("p", "a"), ("p", "b")), ("r", "p", "a")
    return [
        literal("F96", names, edges, spine, "r", (91, 0, 1, 1), 5, charge),
        literal("F97", names, edges, spine, "r", (92, 0, 1, 1), 5, charge),
        literal("P3adverse", ("x", "y", "z"), (("x", "y"), ("y", "z")),
                ("x", "y", "z"), "x", (3, 0, 1), 1, charge),
        literal("Fsmall", ("r", "p"), (("r", "p"),), ("r", "p"), "r", (95, 1), 6, charge),
        literal("FPair", names, edges, spine, "r", (86, 0, 2, 2), 5, charge),
        literal("Singleton", ("x",), (), ("x",), "x", (0,), 1, charge),
    ]
